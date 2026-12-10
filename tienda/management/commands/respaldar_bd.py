"""Respaldo diario de la base de datos (RNF8)."""
import shutil
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand
from django.utils import timezone


class Command(BaseCommand):
    help = 'Copia la base de datos de desarrollo a la carpeta backups/ (RNF8).'

    def handle(self, *args, **options):
        origen = Path(settings.BASE_DIR) / 'db.sqlite3'
        carpeta = Path(settings.BASE_DIR) / 'backups'
        carpeta.mkdir(exist_ok=True)
        destino = carpeta / f'respaldo-{timezone.localtime().strftime("%Y%m%d-%H%M")}.sqlite3'
        shutil.copy2(origen, destino)
        self.stdout.write(self.style.SUCCESS(f'Respaldo creado: {destino}'))
