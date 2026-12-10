#!/usr/bin/env python
"""Utilidad de línea de comandos de Django para este proyecto.

El archivo más importante para arrancar la aplicación:
    python manage.py runserver
"""
import os
import sys


def main():
    """Punto de entrada: configura el entorno y ejecuta la orden pedida."""
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'el_mordisco.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            'No se encontró Django. Instala las dependencias con:\n'
            '    pip install -r requirements.txt'
        ) from exc
    execute_from_command_line(sys.argv)


if __name__ == '__main__':
    main()
