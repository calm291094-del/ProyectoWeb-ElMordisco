"""
Modelos de datos de la plataforma «El Mordisco».

Cada clase representa UNA tabla de la base de datos (sección 8 del trabajo)
y cada atributo, una columna. Django crea las tablas automáticamente
con `python manage.py migrate` (eso es el ORM, ver glosario del trabajo).
"""
from django.db import models
from django.contrib.auth.hashers import make_password, check_password
from django.utils import timezone
from datetime import timedelta


class Rol(models.Model):
    """Tabla Rol: define los tipos de usuario (Cliente, Administrador)."""
    nombre_rol = models.CharField(max_length=30, unique=True)

    class Meta:
        verbose_name = 'Rol'
        verbose_name_plural = 'Roles'

    def __str__(self):
        return self.nombre_rol


class Usuario(models.Model):
    """
    Tabla Usuario (RF02, RF04, RNF1, RNF2).

    El número de teléfono es el identificador único de la cuenta (el cliente
    pidió login por teléfono, no por correo). La contraseña NUNCA se guarda
    en texto plano: se guarda su hash bcrypt (RNF1).
    """
    nombre = models.CharField('nombre completo', max_length=100)
    carnet_identidad = models.CharField('carnet de identidad', max_length=20, unique=True)
    telefono = models.CharField('número de móvil', max_length=8, unique=True)  # UNIQUE = índice único (sección 8)
    direccion = models.CharField('dirección', max_length=200)
    password_hash = models.CharField('hash de la contraseña', max_length=128)
    intentos_fallidos = models.PositiveIntegerField(default=0)          # contador de RF04
    bloqueado_hasta = models.DateTimeField(null=True, blank=True)       # marca de tiempo de RF04
    id_rol = models.ForeignKey(Rol, on_delete=models.PROTECT, db_column='id_rol')
    fecha_registro = models.DateTimeField(auto_now_add=True)
    activo = models.BooleanField(default=True)

    class Meta:
        db_table = 'Usuario'
        verbose_name = 'Usuario'
        verbose_name_plural = 'Usuarios'

    # ---------- operaciones con la contraseña (RNF1) ----------
    def fijar_password(self, password_plano):
        """Genera el hash bcrypt y lo guarda. La contraseña original se descarta."""
        self.password_hash = make_password(password_plano)

    def verificar_password(self, password_plano):
        """Compara la contraseña escrita contra el hash guardado (RF11)."""
        return check_password(password_plano, self.password_hash)

    # ---------- bloqueo por fuerza bruta (RF04, RNF2) ----------
    def registrar_fallo_login(self):
        """Suma 1 al contador y, al tercer fallo, bloquea la cuenta 1 hora."""
        self.intentos_fallidos += 1
        if self.intentos_fallidos >= 3:
            self.bloqueado_hasta = timezone.now() + timedelta(hours=1)
            self.intentos_fallidos = 0      # el contador se reinicia tras el bloqueo
        self.save()

    def cuenta_bloqueada(self):
        """Devuelve los minutos que faltan para desbloquear, o 0 si está libre."""
        if self.bloqueado_hasta and self.bloqueado_hasta > timezone.now():
            return int((self.bloqueado_hasta - timezone.now()).total_seconds() // 60) + 1
        if self.bloqueado_hasta:
            # el castigo ya venció: limpiar el bloqueo
            self.bloqueado_hasta = None
            self.intentos_fallidos = 0
            self.save()
        return 0

    def es_administrador(self):
        return self.id_rol.nombre_rol.lower() == 'administrador'

    def __str__(self):
        return f'{self.nombre} ({self.telefono})'


class Producto(models.Model):
    """
    Tabla Producto (RF08). El «estado visual» (agotado o normal) NO se guarda:
    el backend lo calcula según el stock, tal como dice la sección 8 del trabajo.
    """
    nombre = models.CharField(max_length=100)
    descripcion = models.TextField('descripción corta', blank=True)
    precio = models.DecimalField(max_digits=8, decimal_places=2)
    stock = models.PositiveIntegerField(default=0)
    foto = models.ImageField(upload_to='productos/', blank=True, null=True)

    class Meta:
        db_table = 'Producto'
        verbose_name = 'Producto'
        verbose_name_plural = 'Productos'

    @property
    def agotado(self):
        """Estado visual calculado: IF(stock = 0, 'agotado', 'normal')."""
        return self.stock == 0

    def __str__(self):
        return self.nombre


class Pedido(models.Model):
    """
    Tabla Pedido (RF06, RF07, RF10, RF15). Cada compra confirmada es un Pedido.
    Los pedidos se registran 24/7 pero se PROCESAN en horario comercial (RNF6).
    """
    ESTADOS = [
        ('Pendiente', 'Pendiente'),
        ('En preparación', 'En preparación'),
        ('Listo', 'Listo'),
        ('Entregado', 'Entregado'),
        ('Cancelado', 'Cancelado'),
    ]
    METODOS_PAGO = [('Efectivo', 'Efectivo'), ('Tarjeta', 'Tarjeta')]

    fecha = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    estado = models.CharField(max_length=20, choices=ESTADOS, default='Pendiente')
    tipo_entrega = models.CharField(max_length=20, choices=[('Local', 'Recogida en local'), ('Domicilio', 'Domicilio')])
    metodo_pago = models.CharField(max_length=10, choices=METODOS_PAGO, default='Efectivo')
    direccion_envio = models.CharField(max_length=200, blank=True)
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE, db_column='id_usuario')

    class Meta:
        db_table = 'Pedido'
        verbose_name = 'Pedido'
        verbose_name_plural = 'Pedidos'
        ordering = ['-fecha']

    @property
    def cancelable(self):
        """El cliente solo puede cancelar mientras el pedido no se está preparando (RF15)."""
        return self.estado == 'Pendiente'

    def __str__(self):
        return f'Pedido #{self.pk:05d} — {self.id_usuario.nombre}'


class DetallePedido(models.Model):
    """Tabla DetallePedido: las líneas del pedido (qué producto y cuántos)."""
    cantidad = models.PositiveIntegerField()
    precio_unitario = models.DecimalField(max_digits=8, decimal_places=2)
    id_pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, db_column='id_pedido', related_name='detalles')
    id_producto = models.ForeignKey(Producto, on_delete=models.PROTECT, db_column='id_producto')

    class Meta:
        db_table = 'DetallePedido'
        verbose_name = 'Detalle de pedido'
        verbose_name_plural = 'Detalles de pedido'

    @property
    def subtotal(self):
        return self.cantidad * self.precio_unitario

    def __str__(self):
        return f'{self.cantidad} × {self.id_producto.nombre}'


class CodigoRecuperacion(models.Model):
    """Guarda el código temporal para «¿Olvidaste tu contraseña?» (RF12)."""
    id_usuario = models.ForeignKey(Usuario, on_delete=models.CASCADE)
    codigo = models.CharField(max_length=6)
    creada = models.DateTimeField(auto_now_add=True)

    EXPIRACION = timedelta(minutes=10)   # el código dura 10 minutos

    @property
    def expirada(self):
        return timezone.now() > self.creada + self.EXPIRACION

    def __str__(self):
        return f'Código de {self.id_usuario.telefono}: {self.codigo}'


class NotificacionSMS(models.Model):
    """
    Registro de los SMS enviados (RF10). En esta versión el «envío» es
    simulado: el mensaje se guarda aquí y se imprime en la consola del
    servidor. En producción se conectaría con un proveedor de SMS real.
    """
    telefono = models.CharField(max_length=8)
    mensaje = models.TextField()
    fecha = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-fecha']
        verbose_name = 'SMS enviado'
        verbose_name_plural = 'SMS enviados'

    def __str__(self):
        return f'SMS a {self.telefono}: {self.mensaje[:40]}…'
