"""
Datos iniciales de demostración: python manage.py sembrar_datos

Crea el rol Administrador, la cuenta del dueño, 6 productos de cafetería
(con imágenes generadas automáticamente) y un pedido de ejemplo.
"""
from PIL import Image, ImageDraw, ImageFont
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand

from tienda.models import Usuario, Rol, Producto
from tienda.views import enviar_sms

PRODUCTOS = [
    ('Café Espresso', 'Café intenso de la casa, 30 ml.', 1.50, 50, (91, 58, 34), (247, 239, 224)),
    ('Capuchino', 'Espresso con leche espumosa y cacao.', 2.50, 40, (139, 90, 43), (247, 239, 224)),
    ('Latte', 'Café con leche cremoso, 300 ml.', 2.80, 35, (168, 120, 74), (247, 239, 224)),
    ('Croissant', 'Horneado cada mañana, mantequilla pura.', 1.20, 24, (214, 158, 46), (255, 248, 233)),
    ('Torta de Chocolate', 'Porción generosa con cobertura.', 3.00, 12, (84, 48, 29), (250, 240, 235)),
    ('Jugo Natural', 'Naranja recién exprimido, 250 ml.', 1.80, 0, (232, 140, 36), (255, 249, 235)),
]


class Command(BaseCommand):
    help = 'Siembra roles, administrador, productos con fotos y un pedido de ejemplo.'

    def handle(self, *args, **options):
        rol_admin, _ = Rol.objects.get_or_create(nombre_rol='Administrador')
        rol_cliente, _ = Rol.objects.get_or_create(nombre_rol='Cliente')
        rol_trabajador, _ = Rol.objects.get_or_create(nombre_rol='Trabajador')

        if not Usuario.objects.filter(telefono='50000000').exists():
            admin = Usuario(nombre='Leosvaldo (dueño)', carnet_identidad='00000000000',
                            telefono='50000000', direccion='Cafetería El Mordisco',
                            id_rol=rol_admin)
            admin.fijar_password('Admin2024!')
            admin.save()
            self.stdout.write(self.style.SUCCESS('Administrador creado — teléfono: 50000000, '
                                                 'contraseña: Admin2024!'))

        if not Usuario.objects.filter(telefono='52000000').exists():
            trab = Usuario(nombre='Trabajador de prueba', carnet_identidad='00000000001',
                           telefono='52000000', direccion='Cafetería El Mordisco',
                           id_rol=rol_trabajador)
            trab.fijar_password('Trabaj2025!')
            trab.save()
            self.stdout.write(self.style.SUCCESS('Trabajador creado — teléfono: 52000000, '
                                                 'contraseña: Trabaj2025!'))

        if not Usuario.objects.filter(telefono='51111111').exists():
            cli = Usuario(nombre='Cliente de Prueba', carnet_identidad='00000000002',
                          telefono='51111111', direccion='Calle 23 #456, Vedado',
                          id_rol=rol_cliente)
            cli.fijar_password('Cliente2026!')
            cli.save()
            self.stdout.write(self.style.SUCCESS('Cliente de prueba creado — teléfono: 51111111, '
                                                 'contraseña: Cliente2026!'))

        media = Path(settings.MEDIA_ROOT) / 'productos'
        media.mkdir(parents=True, exist_ok=True)
        try:
            fuente = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', 22)
            fuente_small = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf', 14)
        except OSError:
            fuente = fuente_small = ImageFont.load_default()

        for nombre, desc, precio, stock, fondo, claro in PRODUCTOS:
            if Producto.objects.filter(nombre=nombre).exists():
                continue
            slug = nombre.lower().replace(' ', '-').replace('á', 'a').replace('é', 'e')
            ruta = media / f'{slug}.jpg'
            if not ruta.exists():
                im = Image.new('RGB', (480, 360), claro)
                d = ImageDraw.Draw(im)
                d.ellipse((140, 80, 340, 280), fill=fondo)
                d.ellipse((160, 100, 320, 260), outline=claro, width=6)
                d.text((240, 180), nombre[:16], fill=(255, 255, 255),
                       font=fuente, anchor='mm')
                d.text((240, 330), 'El Mordisco', fill=(93, 64, 55),
                       font=fuente_small, anchor='mm')
                im.save(ruta, quality=80)
            Producto.objects.create(nombre=nombre, descripcion=desc,
                                    precio=precio, stock=stock,
                                    foto=f'productos/{slug}.jpg')
        self.stdout.write(self.style.SUCCESS('Productos sembrados con imágenes.'))

        self.stdout.write(self.style.SUCCESS('Datos de demostración listos:'))
        self.stdout.write('  Admin      → teléfono 50000000 / contraseña Admin2024!')
        self.stdout.write('  Trabajador → teléfono 52000000 / contraseña Trabaj2025!')
        self.stdout.write('  Cliente    → teléfono 51111111 / contraseña Cliente2026!')
