"""Interfaz WSGI para el servidor de producción (Nginx + Gunicorn, sección 9.5.6)."""
import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'el_mordisco.settings')

application = get_wsgi_application()
