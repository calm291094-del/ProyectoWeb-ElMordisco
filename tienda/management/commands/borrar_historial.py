"""Nombre corto de la orden: python manage.py borrar_historial (RF07)."""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import timedelta

from tienda.models import Pedido


class Command(BaseCommand):
    help = 'Elimina los pedidos de más de 30 días (RF07). Configurar en el servidor como tarea diaria.'

    def handle(self, *args, **options):
        limite = timezone.now() - timedelta(days=30)
        viejos = Pedido.objects.filter(fecha__lt=limite)
        cantidad = viejos.count()
        viejos.delete()     # borra en cascada los DetallePedido
        self.stdout.write(self.style.SUCCESS(
            f'{cantidad} pedido(s) de más de 30 días eliminado(s).'))
