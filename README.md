# ProyectoWeb-ElMordisco

Plataforma web para la cafetería **El Mordisco** — Trabajo Final de Ingeniería de Software.
Implementa los requisitos RF01–RF16 y RNF1–RNF10 definidos en el documento de análisis y diseño.

## Puesta en marcha (paso a paso)

1. Instalar Python 3.10+ (python.org) y clonar/copiar esta carpeta.
2. Abrir una terminal en la carpeta del proyecto y crear el entorno virtual:
   ```
   python -m venv venv
   ```
3. Activar el entorno:
   - Windows: `venv\Scripts\activate`
   - Linux/Mac: `source venv/bin/activate`
4. Instalar dependencias:
   ```
   pip install -r requirements.txt
   ```
5. Crear la base de datos y las tablas:
   ```
   python manage.py migrate
   ```
6. Cargar datos de demostración (dueño + 6 productos con fotos):
   ```
   python manage.py sembrar_datos
   ```
7. Levantar el servidor:
   ```
   python manage.py runserver
   ```
8. Abrir http://127.0.0.1:8000/ en el navegador.

**Cuentas de prueba**
- Administrador: teléfono `50000000`, contraseña `Admin2024!`
- Cliente: registrarse desde la página con un teléfono cualquiera (8 dígitos).

## Tareas programadas (servidor)

| Tarea | Comando | Requisito | Frecuencia |
|---|---|---|---|
| Borrar historial > 30 días | `python manage.py borrar_historial` | RF07 | diaria |
| Respaldo de la base de datos | `python manage.py respaldar_bd` | RNF8 | diaria |

En Linux (crontab): `0 3 * * * cd /ruta/proyecto && python manage.py borrar_historial`
En Windows: Programador de tareas → acción `python manage.py borrar_historial` (carpeta del proyecto).

## Pruebas automatizadas (plan de pruebas CP01–CP09)

```
python manage.py test tienda
```

## Estructura del código

```
el_mordisco/  → configuración global (settings, urls)
tienda/
  models.py   → tablas: Usuario, Rol, Producto, Pedido, DetallePedido, SMS…
  views.py    → páginas y acciones (carrito, pedidos, panel admin, reportes)
  forms.py    → validaciones (registro, política de contraseña, pago)
  services.py → SMS simulado (RF10), validación de tarjeta, horario (RNF6)
  templates/  → HTML de cada página
  static/     → CSS (paleta de colores), JS del carrusel, logo
  management/commands/ → tareas programadas y datos de demostración
  tests.py    → plan de pruebas automatizado
media/        → fotos de productos subidas por el administrador
```

## Seguridad

- Contraseñas con hash bcrypt (nunca texto plano) — RNF1.
- Bloqueo de la cuenta (1 hora) tras 3 intentos fallidos, por cuenta y no por IP — RF04, RNF2.
- Protección CSRF y contra inyección SQL integradas en Django.
- En producción: HTTPS obligatorio (descomentar `SECURE_SSL_REDIRECT` en settings.py) — RNF7.
