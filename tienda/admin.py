"""Registro de los modelos en el panel general de Django (django-admin/)."""
from django.contrib import admin

from tienda.models import Rol, Usuario, Producto, Pedido, DetallePedido, NotificacionSMS


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    list_display = ('nombre_rol',)


@admin.register(Usuario)
class UsuarioAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'telefono', 'id_rol', 'intentos_fallidos', 'bloqueado_hasta', 'activo')
    search_fields = ('nombre', 'telefono')
    list_filter = ('id_rol', 'activo')


@admin.register(Producto)
class ProductoAdmin(admin.ModelAdmin):
    list_display = ('nombre', 'precio', 'stock', 'foto')
    search_fields = ('nombre',)


class DetallePedidoInline(admin.TabularInline):
    model = DetallePedido
    extra = 0


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    list_display = ('id', 'id_usuario', 'fecha', 'total', 'estado', 'tipo_entrega', 'metodo_pago')
    list_filter = ('estado', 'tipo_entrega')
    inlines = [DetallePedidoInline]


@admin.register(NotificacionSMS)
class SmsAdmin(admin.ModelAdmin):
    list_display = ('telefono', 'fecha', 'mensaje')
