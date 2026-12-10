"""
Formularios de la plataforma. Cada formulario valida los datos ANTES de
guardarlos y devuelve mensajes de error concretos para el usuario.
"""
import re
from django import forms

from tienda.models import Producto, Usuario, Rol

# Política de contraseña pedida por el cliente (RF03):
# mínimo 8 caracteres, 1 mayúscula, 1 minúscula, 1 número y 1 símbolo.
ERRORES_PASSWORD = [
    (r'[A-Z]', 'una letra MAYÚSCULA'),
    (r'[a-z]', 'una letra minúscula'),
    (r'[0-9]', 'un número'),
    (r'[^A-Za-z0-9]', 'un símbolo (por ejemplo ! # $ %)'),
]


def validar_password_fuerte(password):
    """Devuelve un mensaje de error si la contraseña no cumple la política RF03."""
    if len(password) < 8:
        return 'La contraseña debe tener al menos 8 caracteres.'
    for patron, requisito in ERRORES_PASSWORD:
        if not re.search(patron, password):
            return f'La contraseña debe contener {requisito}.'
    return None


class RegistroForm(forms.Form):
    """Registro de clientes (RF02 + RF03): todos los datos son obligatorios."""
    nombre = forms.CharField(label='Nombre completo', max_length=100)
    carnet_identidad = forms.CharField(label='Carnet de identidad', max_length=20)
    telefono = forms.CharField(label='Número de móvil (8 dígitos)', max_length=8)
    direccion = forms.CharField(label='Dirección', max_length=200,
                                widget=forms.Textarea(attrs={'rows': 2}))
    password = forms.CharField(label='Contraseña', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirmar contraseña', widget=forms.PasswordInput)

    def clean_telefono(self):
        tel = self.cleaned_data['telefono'].strip()
        if not tel.isdigit() or len(tel) != 8:
            raise forms.ValidationError('El teléfono debe tener exactamente 8 dígitos.')
        if Usuario.objects.filter(telefono=tel).exists():
            # flujo alterno 4b del CU #1 (CP02)
            raise forms.ValidationError('Este teléfono ya está registrado. ¿Quieres iniciar sesión?')
        return tel

    def clean_carnet_identidad(self):
        ci = self.cleaned_data['carnet_identidad'].strip()
        if not ci.isdigit():
            raise forms.ValidationError('El carnet de identidad solo debe contener dígitos.')
        if Usuario.objects.filter(carnet_identidad=ci).exists():
            raise forms.ValidationError('Este carnet de identidad ya está registrado.')
        return ci

    def clean(self):
        datos = super().clean()
        error = validar_password_fuerte(datos.get('password', ''))
        if error:
            self.add_error('password', error)   # flujo alterno 4d del CU #1 (CP01)
        elif datos.get('password') != datos.get('password2'):
            self.add_error('password2', 'Las contraseñas no coinciden.')  # flujo alterno 4c
        return datos


class LoginForm(forms.Form):
    """Inicio de sesión con número de teléfono (RF04, RF11)."""
    telefono = forms.CharField(label='Número de teléfono', max_length=8)
    password = forms.CharField(label='Contraseña', widget=forms.PasswordInput)


class SolicitarCodigoForm(forms.Form):
    """Paso 1 de «¿Olvidaste tu contraseña?» (RF12)."""
    telefono = forms.CharField(label='Tu número de teléfono', max_length=8)


class NuevaPasswordForm(forms.Form):
    """Paso 3 de la recuperación: código + nueva contraseña con política RF03."""
    codigo = forms.CharField(label='Código recibido por SMS', max_length=6)
    password = forms.CharField(label='Nueva contraseña', widget=forms.PasswordInput)
    password2 = forms.CharField(label='Confirmar nueva contraseña', widget=forms.PasswordInput)

    def clean(self):
        datos = super().clean()
        error = validar_password_fuerte(datos.get('password', ''))
        if error:
            self.add_error('password', error)
        elif datos.get('password') != datos.get('password2'):
            self.add_error('password2', 'Las contraseñas no coinciden.')
        return datos


class ProductoForm(forms.ModelForm):
    """Alta y edición de productos del panel del administrador (RF08)."""
    class Meta:
        model = Producto
        fields = ['nombre', 'descripcion', 'precio', 'stock', 'foto']
        widgets = {
            'descripcion': forms.Textarea(attrs={'rows': 2}),
        }

    def clean_precio(self):
        precio = self.cleaned_data['precio']
        if precio <= 0:
            raise forms.ValidationError('El precio debe ser mayor que 0.')
        return precio


class UsuarioAdminForm(forms.Form):
    """CRUD de usuarios desde el panel (RF09)."""
    nombre = forms.CharField(label='Nombre completo', max_length=100)
    carnet_identidad = forms.CharField(label='Carnet de identidad', max_length=20)
    telefono = forms.CharField(label='Teléfono (8 dígitos)', max_length=8)
    direccion = forms.CharField(label='Dirección', max_length=200,
                                widget=forms.Textarea(attrs={'rows': 2}))
    id_rol = forms.ModelChoiceField(label='Rol', queryset=Rol.objects.all())
    password = forms.CharField(label='Contraseña (déjalo vacío para no cambiarla)',
                               widget=forms.PasswordInput, required=False)
    activo = forms.BooleanField(label='Cuenta activa', required=False, initial=True)

    def clean_telefono(self):
        tel = self.cleaned_data['telefono'].strip()
        if not tel.isdigit() or len(tel) != 8:
            raise forms.ValidationError('El teléfono debe tener exactamente 8 dígitos.')
        return tel


class CheckoutForm(forms.Form):
    """
    Datos del pago (RF06): obliga a elegir el tipo de entrega ANTES de
    confirmar. Si la entrega es a domicilio se exige la dirección (CP09).
    """
    tipo_entrega = forms.ChoiceField(choices=[('', '— elige una opción —'),
                                              ('Local', 'Recogida en local'),
                                              ('Domicilio', 'Entrega a domicilio')])
    direccion_envio = forms.CharField(label='Dirección de envío', max_length=200, required=False)
    metodo_pago = forms.ChoiceField(choices=[('Efectivo', 'Efectivo al recibir/recoger'),
                                             ('Tarjeta', 'Tarjeta (pago anticipado)')])
    numero_tarjeta = forms.CharField(label='Número de tarjeta', max_length=19, required=False)
    vencimiento = forms.CharField(label='Vencimiento (MM/AA)', max_length=5, required=False)
    cvv = forms.CharField(label='CVV', max_length=4, required=False)

    def clean(self):
        datos = super().clean()
        entrega = datos.get('tipo_entrega')
        if not entrega:
            self.add_error('tipo_entrega', 'Debes elegir «Recogida en local» o «Domicilio» antes de continuar.')
        elif entrega == 'Domicilio' and not datos.get('direccion_envio', '').strip():
            self.add_error('direccion_envio', 'Si eliges domicilio, debes confirmar la dirección de envío.')
        if datos.get('metodo_pago') == 'Tarjeta':
            venc = (datos.get('vencimiento') or '').split('/')
            valida, error = None, 'Datos de tarjeta incompletos.'
            from tienda.services import validar_tarjeta
            valida, error = validar_tarjeta(datos.get('numero_tarjeta'),
                                            venc[0] if venc else '',
                                            venc[1] if len(venc) > 1 else '',
                                            datos.get('cvv'))
            if not valida:
                self.add_error('numero_tarjeta', error)   # CP08
        return datos


class CantidadForm(forms.Form):
    """Actualiza la cantidad de un producto dentro del carrito (RF05)."""
    cantidad = forms.IntegerField(min_value=0, max_value=99)
