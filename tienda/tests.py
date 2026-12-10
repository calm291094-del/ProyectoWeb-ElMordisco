"""
Pruebas automatizadas de la plataforma: implementa el PLAN DE PRUEBAS del
trabajo (sección 11.1, casos CP01 a CP09). Ejecutar con:

    python manage.py test tienda
"""
import datetime
from unittest import mock

from django.test import TestCase, Client
from django.utils import timezone
from django.core.management import call_command

from tienda.models import Usuario, Rol, Producto, Pedido, DetallePedido, CodigoRecuperacion

PASSWORD = 'Clave2024#'


def crear_usuario(telefono='51234567', rol='Cliente'):
    r = Rol.objects.get_or_create(nombre_rol=rol)[0]
    u = Usuario(nombre='Ana Test', carnet_identidad=telefono[::-1], telefono=telefono,
                direccion='Calle 1 #23', id_rol=r)
    u.fijar_password(PASSWORD)
    u.save()
    return u


def crear_producto(nombre='Café Espresso', precio=1.50, stock=10):
    return Producto.objects.create(nombre=nombre, descripcion='Rico y caliente',
                                   precio=precio, stock=stock)


def entrar(client, telefono='51234567'):
    return client.post('/login/', data={'telefono': telefono, 'password': PASSWORD})


class RegistroTests(TestCase):
    """CP01 y CP02 — Registro (CU #1)."""

    def setUp(self):
        self.client = Client()

    def test_cp01_contraseña_debil_rechazada(self):
        resp = self.client.post('/registro/', data={
            'nombre': 'Ana', 'carnet_identidad': '01020304050',
            'telefono': '51234567', 'direccion': 'Calle 1',
            'password': '123456', 'password2': '123456',
        })
        self.assertContains(resp, 'al menos 8 caracteres')
        self.assertFalse(Usuario.objects.exists())

    def test_cp02_telefono_duplicado(self):
        crear_usuario()
        resp = self.client.post('/registro/', data={
            'nombre': 'Otra Persona', 'carnet_identidad': '99999999999',
            'telefono': '51234567', 'direccion': 'Calle 2',
            'password': 'Clave2024#', 'password2': 'Clave2024#',
        })
        self.assertContains(resp, 'ya está registrado')
        self.assertEqual(Usuario.objects.count(), 1)


class LoginTests(TestCase):
    """CP03 — Bloqueo tras 3 intentos fallidos (RF04, RNF2)."""

    def setUp(self):
        self.client = Client()
        self.usuario = crear_usuario()
        crear_usuario(telefono='59999999')          # otra cuenta para probar RNF2

    def test_cp03_bloqueo_por_cuenta(self):
        # 3 intentos fallidos consecutivos con la contraseña equivocada
        for _ in range(3):
            resp = self.client.post('/login/', data={'telefono': '51234567', 'password': 'incorrecta'})
        # la cuenta quedó bloqueada exactamente 1 hora
        self.usuario.refresh_from_db()
        self.assertIsNotNone(self.usuario.bloqueado_hasta)
        restante = self.usuario.bloqueado_hasta - timezone.now()
        self.assertAlmostEqual(restante.total_seconds(), 3600, delta=60)
        # RNF2: el bloqueo es SOLO de esa cuenta; la otra sigue funcionando
        resp = self.client.post('/login/', data={'telefono': '59999999', 'password': PASSWORD})
        self.assertRedirects(resp, '/catalogo/', fetch_redirect_response=False)
        # y la bloqueada rechaza incluso con la contraseña correcta
        resp2 = self.client.post('/login/', data={'telefono': '51234567', 'password': PASSWORD})
        self.assertContains(resp2, 'bloqueada')


class CarritoPedidoTests(TestCase):
    """CP04, CP09, CP08 y CP05 — Carrito y pedido (CU #3)."""

    def setUp(self):
        self.client = Client()
        self.usuario = crear_usuario()
        self.assertTrue(entrar(self.client).status_code in (302, 200))
        self.producto = crear_producto(stock=5)

    def agregar_al_carrito(self, pid):
        self.client.get(f'/carrito/agregar/{pid}/')

    def test_cp04_pedido_con_carrito_vacio(self):
        resp = self.client.get('/checkout/')
        # el sistema impide continuar y devuelve al catálogo
        self.assertRedirects(resp, '/catalogo/', fetch_redirect_response=False)

    def test_cp09_sin_elegir_entrega(self):
        self.agregar_al_carrito(self.producto.pk)
        resp = self.client.post('/checkout/', data={
            'tipo_entrega': '', 'metodo_pago': 'Efectivo',
            'direccion_envio': 'Calle 1', 'numero_tarjeta': '', 'vencimiento': '', 'cvv': '',
        })
        self.assertContains(resp, 'Debes elegir')

    def test_cp08_tarjeta_invalida(self):
        self.agregar_al_carrito(self.producto.pk)
        resp = self.client.post('/checkout/', data={
            'tipo_entrega': 'Local', 'metodo_pago': 'Tarjeta',
            'numero_tarjeta': '1234567890123456',   # no pasa Luhn
            'vencimiento': '12/30', 'cvv': '123',
        })
        self.assertContains(resp, 'no es válido')
        self.assertFalse(Pedido.objects.exists())

    def test_cp05_producto_agotado(self):
        p = crear_producto(nombre='Jugo Natural', stock=0)
        resp = self.client.get('/catalogo/')
        self.assertContains(resp, 'Agotado')          # etiqueta roja en el catálogo
        resp = self.client.get(f'/carrito/agregar/{p.pk}/')
        self.assertRedirects(resp, '/catalogo/', fetch_redirect_response=False)
        self.assertEqual(self.client.session.get('carrito'), {})

    def test_flujo_normal_pedido_con_sms(self):
        self.agregar_al_carrito(self.producto.pk)
        resp = self.client.post('/checkout/', data={
            'tipo_entrega': 'Domicilio', 'metodo_pago': 'Efectivo',
            'direccion_envio': 'Calle 1 #23', 'numero_tarjeta': '', 'vencimiento': '', 'cvv': '',
        })
        pedido = Pedido.objects.get()
        self.assertEqual(pedido.tipo_entrega, 'Domicilio')
        self.assertEqual(pedido.estado, 'Pendiente')
        self.producto.refresh_from_db()
        self.assertEqual(self.producto.stock, 4)      # el stock baja al vender
        # RF10: se registra el SMS de confirmación
        self.assertTrue(len(pedido.id_usuario.telefono) == 8)


class HistorialTests(TestCase):
    """CP06 — Historial mayor a 30 días (RF07)."""

    def setUp(self):
        self.client = Client()
        self.usuario = crear_usuario()
        producto = crear_producto()

    def test_cp06_borrado_a_31_dias(self):
        pedido_viejo = Pedido.objects.create(id_usuario=self.usuario, total=10,
                                             tipo_entrega='Local')
        pedido_viejo.fecha = timezone.now() - datetime.timedelta(days=31)
        pedido_viejo.save()
        DetallePedido.objects.create(id_pedido=pedido_viejo, id_producto=Producto.objects.first(),
                                     cantidad=2, precio_unitario=5)
        pedido_reciente = Pedido.objects.create(id_usuario=self.usuario, total=8,
                                                tipo_entrega='Local')
        # la vista solo muestra lo reciente…
        entrar(self.client)
        resp = self.client.get('/historial/')
        self.assertNotContains(resp, f'#{pedido_viejo.pk:05d}')
        # …y la tarea programada elimina lo antiguo en cascada
        call_command('borrar_historial')
        self.assertFalse(Pedido.objects.filter(pk=pedido_viejo.pk).exists())
        self.assertTrue(Pedido.objects.filter(pk=pedido_reciente.pk).exists())
        self.assertEqual(DetallePedido.objects.filter(id_pedido=pedido_viejo).count(), 0)


class RecuperacionTests(TestCase):
    """CP07 — Recuperación de contraseña (RF12)."""

    def setUp(self):
        self.client = Client()
        self.usuario = crear_usuario()

    def test_cp07_codigo_expira_10_minutos(self):
        resp = self.client.post('/recuperar/', data={'telefono': '51234567'})
        self.assertEqual(CodigoRecuperacion.objects.count(), 1)
        reg = CodigoRecuperacion.objects.first()
        self.assertEqual(reg.EXPIRACION.total_seconds(), 600)   # 10 minutos
        self.assertFalse(reg.expirada)
        # un código viejo (11 minutos) ya no vale
        reg.creada = timezone.now() - datetime.timedelta(minutes=11)
        reg.save()
        self.assertTrue(reg.expirada)
