"""Procesador de contexto: pasa el usuario conectado y el tamaño del carrito a todas las plantillas."""
from tienda.views import usuario_actual, carrito_de


def usuario_en_sesion(request):
    u = usuario_actual(request)
    carrito = carrito_de(request) if u else {}
    return {
        'mi_usuario': u,
        'carrito_cantidad': sum(int(v) for v in carrito.values()),
    }
