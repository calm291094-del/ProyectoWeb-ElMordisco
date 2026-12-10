"""
Servicios auxiliares: envío de SMS (RF10), validación de tarjeta
(CP08) y validación del horario comercial (RNF6).
"""
from django.utils import timezone
from datetime import datetime

from tienda.models import NotificacionSMS

HORA_APERTURA = 7    # 7:00 AM
HORA_CIERRE = 19     # 7:00 PM


def enviar_sms(telefono, mensaje):
    """
    Envía un SMS «simulado» (RF10): guarda el mensaje en la base de datos
    y lo imprime en la consola del servidor. Para usar un proveedor real
    solo hay que reemplazar el cuerpo de esta función.
    """
    NotificacionSMS.objects.create(telefono=telefono, mensaje=mensaje)
    print(f'[SMS simulado] → {telefono}: {mensaje}')


def validar_tarjeta(numero, vencimiento_mes, vencimiento_anio, cvv):
    """
    Valida los datos de una tarjeta de crédito (flujo alterno 7a / CP08).

    Comprueba tres cosas: que el número pase el algoritmo de Luhn, que la
    fecha de vencimiento sea futura y que el CVV tenga 3 o 4 dígitos.
    Devuelve (es_valida, mensaje_de_error).
    """
    numero = str(numero).replace(' ', '')
    if not numero.isdigit() or not 13 <= len(numero) <= 19:
        return False, 'El número de tarjeta debe tener entre 13 y 19 dígitos.'

    # Algoritmo de Luhn: suma los dígitos alternando y el total debe ser múltiplo de 10.
    suma = 0
    invertido = numero[::-1]
    for i, digito in enumerate(invertido):
        n = int(digito)
        if i % 2 == 1:            # dígitos en posiciones impares se duplican
            n *= 2
            if n > 9:
                n -= 9
        suma += n
    if suma % 10 != 0:
        return False, 'El número de tarjeta no es válido.'

    # Vencimiento: mes 1-12 y fecha futura.
    try:
        mes, anio = int(vencimiento_mes), int(vencimiento_anio)
    except (TypeError, ValueError):
        return False, 'El vencimiento debe tener el formato MM/AA.'
    if not 1 <= mes <= 12:
        return False, 'El mes de vencimiento no es válido.'
    ahora = datetime.now()
    if anio < 100:
        anio += 2000
    if (anio, mes) < (ahora.year, ahora.month):
        return False, 'La tarjeta está vencida.'

    # CVV: 3 o 4 dígitos.
    if not str(cvv).isdigit() or len(str(cvv)) not in (3, 4):
        return False, 'El código de seguridad (CVV) debe tener 3 o 4 dígitos.'

    return True, ''


def pedido_fuera_de_horario():
    """
    RNF6: el sistema está disponible 24/7 pero los pedidos se PROCESAN
    de 7:00 AM a 7:00 PM. Devuelve un aviso si se confirma fuera de horario.
    """
    hora = timezone.localtime().hour
    if HORA_APERTURA <= hora < HORA_CIERRE:
        return None
    return ('Tu pedido fue registrado correctamente y se PROCESARÁ al abrir el '
            f'local, a las {HORA_APERTURA}:00 AM (horario comercial de 7:00 AM a 7:00 PM).')
