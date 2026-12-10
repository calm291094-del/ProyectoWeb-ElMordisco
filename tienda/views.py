"""
Vistas de la plataforma «El Mordisco».

Cada función corresponde a una página o acción y está marcada con los
requisitos del trabajo que implementa (RF/RNF y casos de prueba CP).
"""
from datetime import timedelta

from django.contrib import messages
from django.db.models import Sum
from django.http import HttpResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.utils import timezone
from functools import wraps

from tienda.forms import (RegistroForm, LoginForm, SolicitarCodigoForm, NuevaPasswordForm,
                          ProductoForm, UsuarioAdminForm, CheckoutForm, CantidadForm)
from tienda.models import (Usuario, Rol, Producto, Pedido, DetallePedido,
                           CodigoRecuperacion, NotificacionSMS)
from tienda.services import enviar_sms, pedido_fuera_de_horario
import secrets

# ---------------------------------------------------------------------------
# Utilidades de sesión: el carrito y el usuario conectado (RF05)
# ---------------------------------------------------------------------------
CARRITO_SESSION = 'carrito'


def usuario_actual(request):
    """Devuelve el Usuario conectado a partir de la sesión, o None."""
    uid = request.session.get('usuario_id')
    if uid:
        return Usuario.objects.filter(pk=uid, activo=True).first()
    return None


def solo_clientes(vista):
    """Decorador: exige sesión iniciada (el sistema no muestra datos sin registro)."""
    @wraps(vista)
    def wrapper(request, *args, **kwargs):
        if usuario_actual(request) is None:
            messages.warning(request, 'Inicia sesión para continuar.')
            return redirect('login')
        return vista(request, *args, **kwargs)
    return wrapper


def solo_admin(vista):
    """Decorador: exige rol Administrador (flujo alterno Xa del CU #4)."""
    @wraps(vista)
    def wrapper(request, *args, **kwargs):
        u = usuario_actual(request)
        if u is None:
            return redirect('login')
        if not u.es_administrador():
            messages.error(request, 'Acceso denegado. No tienes permisos para ver esta página.')
            return redirect('home')
        return vista(request, *args, **kwargs)
    return wrapper


def carrito_de(request):
    """Carrito guardado en la sesión: {id_producto: cantidad} (RF05)."""
    return request.session.setdefault(CARRITO_SESSION, {})


def carrito_con_productos(request):
    """Junta los ids del carrito con los productos reales y calcula el total."""
    carrito = carrito_de(request)
    items, total = [], 0
    for pid, cantidad in carrito.items():
        p = Producto.objects.filter(pk=int(pid)).first()
        if p and cantidad > 0:
            subtotal = float(p.precio) * cantidad
            items.append({'producto': p, 'cantidad': cantidad, 'subtotal': subtotal})
            total += subtotal
    return items, round(total, 2)


# ---------------------------------------------------------------------------
# Página pública e inicio (RF01)
# ---------------------------------------------------------------------------
def home(request):
    """Portada pública: logotipo, carrusel de productos, horario, dirección y teléfono."""
    destacados = list(Producto.objects.filter(stock__gt=0)[:5])
    productos_totales = Producto.objects.count()
    return render(request, 'tienda/home.html', {
        'destacados': destacados,
        'productos_totales': productos_totales,
        'horario': 'Todos los días de 7:00 AM a 7:00 PM',
        'direccion': 'Calle 45 #12-10, entre 3ra y 4ta — punto de referencia: frente al parque central',
        'telefono': '+53 5 123 4567',
    })


def catalogo(request):
    """Catálogo público (RF01). Los productos agotados se ven atenuados (RF08)."""
    productos = Producto.objects.all().order_by('nombre')
    return render(request, 'tienda/catalogo.html', {'productos': productos})


# ---------------------------------------------------------------------------
# Registro (CU #1: RF02 + RF03)
# ---------------------------------------------------------------------------
def registro(request):
    form = RegistroForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        rol_cliente = Rol.objects.get_or_create(nombre_rol='Cliente')[0]
        u = Usuario(
            nombre=form.cleaned_data['nombre'],
            carnet_identidad=form.cleaned_data['carnet_identidad'],
            telefono=form.cleaned_data['telefono'],
            direccion=form.cleaned_data['direccion'],
            id_rol=rol_cliente,
        )
        u.fijar_password(form.cleaned_data['password'])   # hash bcrypt (RNF1)
        u.save()
        messages.success(request, 'Registro completado. Ahora puede iniciar sesión.')
        return redirect('login')
    return render(request, 'tienda/registro.html', {'form': form})


# ---------------------------------------------------------------------------
# Iniciar sesión (CU #2: RF04 + RF11 + RNF2)
# ---------------------------------------------------------------------------
def login(request):
    form = LoginForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        tel = form.cleaned_data['telefono'].strip()
        u = Usuario.objects.filter(telefono=tel, activo=True).first()

        # Flujo alterno 4a: el teléfono no existe (no se incrementa el contador)
        if u is None:
            form.add_error('telefono', 'Teléfono no registrado. ¿Quieres registrarte?')
            return render(request, 'tienda/login.html', {'form': form})

        # Flujo alterno 6a: la cuenta ya está bloqueada
        minutos = u.cuenta_bloqueada()
        if minutos:
            form.add_error(None, f'Tu cuenta está bloqueada. Espera {minutos} minuto(s) restantes.')
            return render(request, 'tienda/login.html', {'form': form})

        # Validar credenciales contra el hash (RF11)
        if u.verificar_password(form.cleaned_data['password']):
            u.intentos_fallidos = 0          # el contador se reinicia al entrar (pos-condición CU #2)
            u.bloqueado_hasta = None
            u.save()
            request.session['usuario_id'] = u.pk
            request.session[CARRITO_SESSION] = {}
            messages.success(request, f'Hola, {u.nombre}. ¡Bienvenido a El Mordisco!')
            return redirect('panel' if u.es_administrador() else 'catalogo')

        # Flujo alterno 5a/5b: contraseña incorrecta (RF04)
        u.registrar_fallo_login()
        minutos = u.cuenta_bloqueada()
        if minutos:
            form.add_error(None, 'Demasiados intentos fallidos. Tu cuenta ha sido bloqueada por 1 hora.')
        else:
            restantes = 3 - u.intentos_fallidos
            form.add_error(None, f'Contraseña incorrecta. Te quedan {restantes} intento(s) '
                                 'antes de que tu cuenta sea bloqueada por 1 hora.')
    return render(request, 'tienda/login.html', {'form': form})


def logout(request):
    request.session.flush()
    messages.info(request, 'Sesión cerrada.')
    return redirect('home')


# ---------------------------------------------------------------------------
# Recuperar contraseña (RF12): código temporal por SMS, expira a los 10 min
# ---------------------------------------------------------------------------
def recuperar(request):
    """Paso 1: pedir el teléfono y enviar el código por SMS."""
    form = SolicitarCodigoForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        tel = form.cleaned_data['telefono'].strip()
        u = Usuario.objects.filter(telefono=tel, activo=True).first()
        if u:
            codigo = f'{secrets.randbelow(1000000):06d}'     # código de 6 dígitos
            CodigoRecuperacion.objects.create(id_usuario=u, codigo=codigo)
            enviar_sms(tel, f'El Mordisco: tu código para recuperar la contraseña es {codigo}. '
                            'Expira en 10 minutos.')
            request.session['recup_usuario_id'] = u.pk
            messages.success(request, 'Enviamos un SMS con tu código. (En modo pruebas lo ves en '
                                      'Panel admin → SMS enviados o en la consola del servidor).')
            return redirect('recuperar_codigo')
        form.add_error('telefono', 'Teléfono no registrado.')
    return render(request, 'tienda/recuperar.html', {'form': form})


def recuperar_codigo(request):
    """Paso 2: validar el código y fijar la nueva contraseña (misma política RF03)."""
    uid = request.session.get('recup_usuario_id')
    if not uid:
        return redirect('recuperar')
    u = Usuario.objects.filter(pk=uid).first()
    if not u:
        return redirect('recuperar')
    form = NuevaPasswordForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        codigo = form.cleaned_data['codigo'].strip()
        reg = CodigoRecuperacion.objects.filter(id_usuario=u, codigo=codigo).order_by('-creada').first()
        if reg is None or reg.expirada:
            form.add_error('codigo', 'El código es incorrecto o ya expiró (dura 10 minutos).')
        else:
            u.fijar_password(form.cleaned_data['password'])
            u.intentos_fallidos = 0
            u.bloqueado_hasta = None
            u.save()
            CodigoRecuperacion.objects.filter(id_usuario=u).delete()   # el código ya no sirve
            request.session.pop('recup_usuario_id', None)
            messages.success(request, 'Contraseña actualizada. Ya puedes iniciar sesión.')
            return redirect('login')
    return render(request, 'tienda/recuperar_codigo.html', {'form': form, 'usuario': u})


# ---------------------------------------------------------------------------
# Carrito de compras (CU carrito: RF05)
# ---------------------------------------------------------------------------
@solo_clientes
def carrito(request):
    items, total = carrito_con_productos(request)
    return render(request, 'tienda/carrito.html', {'items': items, 'total': total})


@solo_clientes
def carrito_agregar(request, producto_id):
    """Añade un producto al carrito; no permite más unidades que el stock (CP05)."""
    p = get_object_or_404(Producto, pk=producto_id)
    if p.agotado:
        messages.error(request, f'«{p.nombre}» está agotado y no puede añadirse al carrito.')
        return redirect('catalogo')
    carrito = carrito_de(request)
    actual = carrito.get(str(p.pk), 0)
    if actual + 1 > p.stock:
        messages.warning(request, f'Solo quedan {p.stock} unidad(es) de «{p.nombre}».')
        return redirect('catalogo')
    carrito[str(p.pk)] = actual + 1
    request.session.modified = True
    messages.success(request, f'«{p.nombre}» añadido al carrito.')
    return redirect('carrito')


@solo_clientes
def carrito_cantidad(request, producto_id):
    """Modifica la cantidad de un producto (0 lo elimina) — RF05."""
    form = CantidadForm(request.POST or None)
    carrito = carrito_de(request)
    if form.is_valid():
        cantidad = form.cleaned_data['cantidad']
        p = Producto.objects.filter(pk=producto_id).first()
        if p and cantidad > p.stock:
            messages.warning(request, f'Solo hay {p.stock} unidad(es) disponibles.')
        elif cantidad == 0:
            carrito.pop(str(producto_id), None)
        else:
            carrito[str(producto_id)] = cantidad
        request.session.modified = True
    return redirect('carrito')


@solo_clientes
def carrito_eliminar(request, producto_id):
    """Elimina un producto del carrito — RF05."""
    carrito_de(request).pop(str(producto_id), None)
    request.session.modified = True
    return redirect('carrito')


@solo_clientes
def carrito_vaciar(request):
    """Vacía todo el carrito — RF05."""
    request.session[CARRITO_SESSION] = {}
    messages.info(request, 'Tu carrito está vacío.')
    return redirect('carrito')


# ---------------------------------------------------------------------------
# Realizar pedido (CU #3: RF06, RF10, RNF6, CP04, CP08, CP09)
# ---------------------------------------------------------------------------
@solo_clientes
def checkout(request):
    items, total = carrito_con_productos(request)

    # Pre-condición del CU #3: el carrito no puede estar vacío (CP04)
    if not items:
        messages.warning(request, 'Tu carrito está vacío. Añade productos antes de proceder al pago.')
        return redirect('catalogo')

    u = usuario_actual(request)
    form = CheckoutForm(request.POST or None, initial={'direccion_envio': u.direccion})
    if request.method == 'POST' and form.is_valid():
        datos = form.cleaned_data

        # Verificar stock una última vez antes de guardar (flujo normal paso 8)
        for it in items:
            if it['cantidad'] > it['producto'].stock:
                messages.error(request, f'Quedan {it["producto"].stock} unidad(es) de '
                                        f'«{it["producto"].nombre}». Revisa tu carrito.')
                return redirect('carrito')

        pedido = Pedido.objects.create(
            id_usuario=u,
            total=total,
            tipo_entrega=datos['tipo_entrega'],
            metodo_pago=datos['metodo_pago'],
            direccion_envio=datos['direccion_envio'] if datos['tipo_entrega'] == 'Domicilio' else '',
        )
        for it in items:
            DetallePedido.objects.create(id_pedido=pedido, id_producto=it['producto'],
                                         cantidad=it['cantidad'], precio_unitario=it['producto'].precio)
            it['producto'].stock -= it['cantidad']       # el stock baja al vender
            it['producto'].save()

        request.session[CARRITO_SESSION] = {}            # pos-condición: el carrito se vacía
        request.session.modified = True

        # RF10: SMS de confirmación al teléfono del cliente
        enviar_sms(u.telefono, f'El Mordisco: tu pedido #{pedido.pk:05d} ha sido confirmado. '
                               f'Total: ${total}. '
                               + ('Te lo llevamos a tu domicilio.' if pedido.tipo_entrega == 'Domicilio'
                                  else 'Pasa a recogerlo al local.'))
        aviso = pedido_fuera_de_horario()                # RNF6
        if aviso:
            messages.info(request, aviso)
        messages.success(request, f'¡Pedido #{pedido.pk:05d} confirmado! Recibirás un SMS con los detalles.')
        return redirect('pedido_confirmado', pedido.pk)

    return render(request, 'tienda/checkout.html', {'form': form, 'items': items, 'total': total})


@solo_clientes
def pedido_confirmado(request, pedido_id):
    """Pantalla final del pedido con el detalle y el SMS enviado."""
    pedido = get_object_or_404(Pedido, pk=pedido_id, id_usuario=usuario_actual(request))
    sms = NotificacionSMS.objects.filter(telefono=pedido.id_usuario.telefono).first()
    return render(request, 'tienda/pedido_confirmado.html', {'pedido': pedido, 'sms': sms})


# ---------------------------------------------------------------------------
# Historial de pedidos (RF07: solo 30 días) y cancelación (RF15)
# ---------------------------------------------------------------------------
@solo_clientes
def historial(request):
    u = usuario_actual(request)
    limite = timezone.now() - timedelta(days=30)
    pedidos = (Pedido.objects.filter(id_usuario=u, fecha__gte=limite)
               .prefetch_related('detalles__id_producto'))
    return render(request, 'tienda/historial.html', {
        'pedidos': pedidos,
        'dias': 30,
        'nota': 'El historial guarda los pedidos de los últimos 30 días. '
                'Lo más antiguo se elimina automáticamente (tarea programada «borrar_historial»).',
    })


@solo_clientes
def pedido_cancelar(request, pedido_id):
    """El cliente cancela un pedido mientras esté Pendiente (RF15)."""
    pedido = get_object_or_404(Pedido, pk=pedido_id, id_usuario=usuario_actual(request))
    if pedido.cancelable:
        pedido.estado = 'Cancelado'
        pedido.save()
        # el stock vuelve al inventario
        for d in pedido.detalles.all():
            d.id_producto.stock += d.cantidad
            d.id_producto.save()
        messages.success(request, f'El pedido #{pedido.pk:05d} fue cancelado.')
    else:
        messages.error(request, 'Este pedido ya no puede cancelarse porque está en preparación.')
    return redirect('historial')


# ---------------------------------------------------------------------------
# Panel del administrador (RF08, RF09, RF13, RF14)
# ---------------------------------------------------------------------------
@solo_admin
def panel(request):
    datos = {
        'productos': Producto.objects.count(),
        'agotados': Producto.objects.filter(stock=0).count(),
        'usuarios': Usuario.objects.count(),
        'pedidos_pendientes': Pedido.objects.filter(estado='Pendiente').count(),
        'sms': NotificacionSMS.objects.count(),
    }
    return render(request, 'tienda/panel.html', datos)


# ------------------------- gestión de productos (RF08) -------------------------
@solo_admin
def admin_productos(request):
    return render(request, 'tienda/admin_productos.html',
                  {'productos': Producto.objects.all().order_by('nombre')})


@solo_admin
def admin_producto_nuevo(request):
    form = ProductoForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Producto «{form.cleaned_data["nombre"]}» añadido correctamente.')
        return redirect('admin_productos')
    return render(request, 'tienda/admin_producto_form.html', {'form': form, 'titulo': 'Añadir nuevo producto'})


@solo_admin
def admin_producto_editar(request, producto_id):
    p = get_object_or_404(Producto, pk=producto_id)
    form = ProductoForm(request.POST or None, request.FILES or None, instance=p)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, f'Producto «{p.nombre}» actualizado correctamente.')
        return redirect('admin_productos')
    return render(request, 'tienda/admin_producto_form.html', {'form': form, 'titulo': f'Editar: {p.nombre}'})


@solo_admin
def admin_producto_eliminar(request, producto_id):
    p = get_object_or_404(Producto, pk=producto_id)
    if request.method == 'POST':
        nombre = p.nombre
        p.delete()
        messages.success(request, f'Producto «{nombre}» eliminado correctamente.')
    return redirect('admin_productos')


# ------------------------- gestión de usuarios (RF09) -------------------------
@solo_admin
def admin_usuarios(request):
    return render(request, 'tienda/admin_usuarios.html',
                  {'usuarios': Usuario.objects.select_related('id_rol').order_by('nombre')})


@solo_admin
def admin_usuario_nuevo(request):
    form = UsuarioAdminForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        d = form.cleaned_data
        u = Usuario(nombre=d['nombre'], carnet_identidad=d['carnet_identidad'],
                    telefono=d['telefono'], direccion=d['direccion'],
                    id_rol=d['id_rol'], activo=d['activo'])
        if not d['password'] or validar_password_admin(d['password']):
            if d['password']:
                u.fijar_password(d['password'])
            else:
                u.fijar_password('Temporal2024!')       # contraseña inicial sugerida
                messages.info(request, 'Se asignó la contraseña provisional «Temporal2024!». '
                                       'Cámbiala desde la recuperación de contraseña.')
            u.save()
            messages.success(request, f'Usuario «{u.nombre}» creado.')
            return redirect('admin_usuarios')
        form.add_error('password', validar_password_admin(d['password']))
    return render(request, 'tienda/admin_usuario_form.html', {'form': form, 'titulo': 'Agregar nuevo usuario'})


def validar_password_admin(password):
    """La contraseña que el administrador asigna también debe ser fuerte (RF03)."""
    from tienda.forms import validar_password_fuerte
    return validar_password_fuerte(password)


@solo_admin
def admin_usuario_editar(request, usuario_id):
    u = get_object_or_404(Usuario, pk=usuario_id)
    inicial = {'nombre': u.nombre, 'carnet_identidad': u.carnet_identidad, 'telefono': u.telefono,
               'direccion': u.direccion, 'id_rol': u.id_rol, 'activo': u.activo}
    form = UsuarioAdminForm(request.POST or None, initial=inicial)
    if request.method == 'POST' and form.is_valid():
        d = form.cleaned_data
        if Usuario.objects.filter(telefono=d['telefono']).exclude(pk=u.pk).exists():
            form.add_error('telefono', 'Este teléfono ya está registrado en otra cuenta.')
        elif Usuario.objects.filter(carnet_identidad=d['carnet_identidad']).exclude(pk=u.pk).exists():
            form.add_error('carnet_identidad', 'Este carnet ya está registrado en otra cuenta.')
        else:
            u.nombre, u.carnet_identidad = d['nombre'], d['carnet_identidad']
            u.telefono, u.direccion = d['telefono'], d['direccion']
            u.id_rol, u.activo = d['id_rol'], d['activo']
            if d['password']:
                error = validar_password_admin(d['password'])
                if error:
                    form.add_error('password', error)
                else:
                    u.fijar_password(d['password'])
            if not form.errors:
                u.save()
                messages.success(request, f'Usuario «{u.nombre}» actualizado correctamente.')
                return redirect('admin_usuarios')
    return render(request, 'tienda/admin_usuario_form.html', {'form': form, 'titulo': f'Editar usuario: {u.nombre}'})


@solo_admin
def admin_usuario_eliminar(request, usuario_id):
    """Eliminar usuario con protección: no eliminarse a sí mismo ni al último administrador."""
    u = get_object_or_404(Usuario, pk=usuario_id)
    actual = usuario_actual(request)
    if u.pk == actual.pk:
        messages.error(request, 'No puedes eliminar tu propia cuenta.')
    elif u.es_administrador() and Usuario.objects.filter(id_rol__nombre_rol__iexact='administrador').count() <= 1:
        messages.error(request, 'No puedes eliminar al único administrador del sistema.')
    elif request.method == 'POST':
        nombre = u.nombre
        u.delete()
        messages.success(request, f'Usuario «{nombre}» eliminado.')
    return redirect('admin_usuarios')


# ------------------------- gestión de pedidos (RF13) -------------------------
@solo_admin
def admin_pedidos(request):
    pedidos = Pedido.objects.all().prefetch_related('detalles__id_producto', 'id_usuario')[:100]
    return render(request, 'tienda/admin_pedidos.html', {'pedidos': pedidos, 'estados': Pedido.ESTADOS})


@solo_admin
def admin_pedido_estado(request, pedido_id):
    """Actualiza el estado y notifica al cliente por SMS (RF13, RF10)."""
    pedido = get_object_or_404(Pedido, pk=pedido_id)
    if request.method == 'POST':
        nuevo = request.POST.get('estado')
        if nuevo in dict(Pedido.ESTADOS):
            pedido.estado = nuevo
            pedido.save()
            sms_extra = ''
            if nuevo == 'Listo':
                sms_extra = (' Te esperamos en el local.' if pedido.tipo_entrega == 'Local'
                             else ' El repartidor saldrá hacia tu domicilio.')
            enviar_sms(pedido.id_usuario.telefono,
                       f'El Mordisco: tu pedido #{pedido.pk:05d} cambió de estado a «{nuevo}».{sms_extra}')
            messages.success(request, f'Estado del pedido #{pedido.pk:05d} actualizado a «{nuevo}» y cliente notificado.')
    return redirect('admin_pedidos')


# ------------------------- reportes mensuales (RF14) -------------------------
@solo_admin
def admin_reportes(request):
    hoy = timezone.localtime()
    mes_str = request.GET.get('mes') or hoy.strftime('%Y-%m')
    try:
        anio, mes = (int(x) for x in mes_str.split('-'))
    except ValueError:
        anio, mes = hoy.year, hoy.month

    pedidos = Pedido.objects.filter(fecha__year=anio, fecha__month=mes).exclude(estado='Cancelado')
    total_pedidos = pedidos.count()
    ingresos = pedidos.aggregate(s=Sum('total'))['s'] or 0

    # producto más vendido del mes: sumamos cantidades por producto en los detalles
    top = (DetallePedido.objects.filter(id_pedido__in=pedidos)
           .values('id_producto__nombre')
           .annotate(unidades=Sum('cantidad'))
           .order_by('-unidades').first())

    # opciones de meses para el selector (últimos 12 meses)
    opciones, cursor = [], hoy
    for _ in range(12):
        opciones.append({'valor': cursor.strftime('%Y-%m'),
                         'texto': cursor.strftime('%B de %Y').capitalize()})
        cursor = (cursor.replace(day=1) - timedelta(days=1)).replace(day=1)

    return render(request, 'tienda/admin_reportes.html', {
        'mes': mes_str, 'opciones': opciones,
        'total_pedidos': total_pedidos, 'ingresos': ingresos,
        'top_nombre': top['id_producto__nombre'] if top else '—',
        'top_unidades': top['unidades'] if top else 0,
    })


# ------------------------- registro de SMS (RF10) -------------------------
@solo_admin
def admin_sms(request):
    return render(request, 'tienda/admin_sms.html', {'sms': NotificacionSMS.objects.all()[:100]})
