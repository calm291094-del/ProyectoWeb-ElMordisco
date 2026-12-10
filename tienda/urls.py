"""Rutas de la plataforma: cada path se conecta con una vista (página o acción)."""
from django.urls import path

from tienda import views

urlpatterns = [
    # público (RF01)
    path('', views.home, name='home'),
    path('catalogo/', views.catalogo, name='catalogo'),

    # seguridad de acceso (RF02–RF04, RF11, RF12)
    path('registro/', views.registro, name='registro'),
    path('login/', views.login, name='login'),
    path('logout/', views.logout, name='logout'),
    path('recuperar/', views.recuperar, name='recuperar'),
    path('recuperar/codigo/', views.recuperar_codigo, name='recuperar_codigo'),

    # carrito (RF05)
    path('carrito/', views.carrito, name='carrito'),
    path('carrito/agregar/<int:producto_id>/', views.carrito_agregar, name='carrito_agregar'),
    path('carrito/cantidad/<int:producto_id>/', views.carrito_cantidad, name='carrito_cantidad'),
    path('carrito/eliminar/<int:producto_id>/', views.carrito_eliminar, name='carrito_eliminar'),
    path('carrito/vaciar/', views.carrito_vaciar, name='carrito_vaciar'),

    # pedido (RF06, RF10, RF15)
    path('checkout/', views.checkout, name='checkout'),
    path('pedido/<int:pedido_id>/', views.pedido_confirmado, name='pedido_confirmado'),
    path('pedido/<int:pedido_id>/cancelar/', views.pedido_cancelar, name='pedido_cancelar'),
    path('historial/', views.historial, name='historial'),

    # panel del administrador (RF08, RF09, RF13, RF14)
    path('panel/', views.panel, name='panel'),
    path('panel/productos/', views.admin_productos, name='admin_productos'),
    path('panel/productos/nuevo/', views.admin_producto_nuevo, name='admin_producto_nuevo'),
    path('panel/productos/<int:producto_id>/editar/', views.admin_producto_editar, name='admin_producto_editar'),
    path('panel/productos/<int:producto_id>/eliminar/', views.admin_producto_eliminar, name='admin_producto_eliminar'),
    path('panel/usuarios/', views.admin_usuarios, name='admin_usuarios'),
    path('panel/usuarios/nuevo/', views.admin_usuario_nuevo, name='admin_usuario_nuevo'),
    path('panel/usuarios/<int:usuario_id>/editar/', views.admin_usuario_editar, name='admin_usuario_editar'),
    path('panel/usuarios/<int:usuario_id>/eliminar/', views.admin_usuario_eliminar, name='admin_usuario_eliminar'),
    path('panel/pedidos/', views.admin_pedidos, name='admin_pedidos'),
    path('panel/pedidos/<int:pedido_id>/estado/', views.admin_pedido_estado, name='admin_pedido_estado'),
    path('panel/reportes/', views.admin_reportes, name='admin_reportes'),
    path('panel/sms/', views.admin_sms, name='admin_sms'),
]
