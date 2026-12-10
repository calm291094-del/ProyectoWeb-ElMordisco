"""Rutas principales del proyecto: delegan en las rutas de la app «tienda»."""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.conf.urls.static import static

urlpatterns = [
    path('django-admin/', admin.site.urls),   # panel de respaldo de Django
    path('', include('tienda.urls')),         # toda la plataforma vive aquí
]

# sirve las fotos de productos en desarrollo
if settings.DEBUG:
    urlpatterns += static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
