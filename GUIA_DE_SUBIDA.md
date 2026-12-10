# ¿Cómo monto esto en mi repo y cómo VEYO la página?

Guía rápida en 3 partes: ver la página en tu computadora, subirla a tu repositorio de GitHub
y publicarla gratis 24/7 en internet.

---

## 1) Ver la página AHORA en tu computadora (2 minutos)

Esta es la forma que debes usar para la defensa. Necesitas Python 3.10+ instalado
(descárgalo de python.org y marca «Add Python to PATH»).

Abre la terminal **dentro de esta carpeta** (donde está `manage.py`) y ejecuta:

```bash
# Windows                                  # Linux / Mac
python -m venv venv                        python3 -m venv venv
venv\Scripts\activate                      source venv/bin/activate
pip install -r requirements.txt            pip install -r requirements.txt
python manage.py migrate                   python manage.py migrate
python manage.py sembrar_datos             python manage.py sembrar_datos
python manage.py runserver                 python manage.py runserver
```

Después abre **http://127.0.0.1:8000/** en el navegador. Esa es la página.

- Administrador: teléfono `50000000`, contraseña `Admin2024!`
- Trabajador: teléfono `52000000`, contraseña `Trabaj2025!`
- Cliente de prueba: teléfono `51111111`, contraseña `Cliente2026!` (o regístrate con otro número)

💡 **Forma aún más fácil (sin terminal):** descomprime el ZIP, entra a la carpeta y haz
**doble clic en `MONTAR.bat`** (Windows). Se hace todo solo: crea el entorno, instala,
prepara la base de datos y abre tu navegador. En Mac/Linux: doble clic en `MONTAR_MAC.sh`.

---

## 2) Subir el proyecto a tu repositorio de GitHub

> Importante: GitHub **solo guarda el código**. Tu página NO se puede ver en GitHub ni en
> GitHub Pages, porque necesita un servidor Python corriendo (es el backend del trabajo).
> Para VERLA usa la sección 1 (local) o la 3 (internet gratis).

### Opción A — con Git desde la terminal (recomendada)

```bash
cd carpeta-del-proyecto
git init                          # si la carpeta todavía no es un repositorio
git add .
git commit -m "Plataforma El Mordisco: implementa RF01-RF16 y RNF1-RNF10"
git branch -M main
git remote add origin https://github.com/calm291094-del/ProyectoWeb-ElMordisco.git
git push -u origin main
```

Si el repo ya tiene archivos y GitHub lo rechaza, trae primero lo que haya:

```bash
git pull origin main --allow-unrelated-histories
git push -u origin main
```

**Sobre la contraseña de GitHub**: ya no acepta contraseñas al hacer `push`.
Pide usuario + un **Personal Access Token**: en GitHub → Settings → Developer settings →
Personal access tokens (classic) → Generate new token, marca el permiso `repo`,
copia el token y pégalo cuando Git lo pida. O usa SSH si ya lo tienes configurado.

### Opción B — sin terminal (GitHub Desktop o la web)

- **GitHub Desktop**: File → Add local repository → selecciona la carpeta → Publish repository.
- **Por la web**: entra al repo en github.com → botón **Add file → Upload files** →
  arrastra el contenido de la carpeta (el ZIP de ~500 KB, no la carpeta con `venv/`) → Commit.

### Qué NO debe subirse (ya está en `.gitignore`)

`venv/`, `__pycache__/`, `media/` (las fotos se generan con `sembrar_datos`),
`db.sqlite3` y `backups/`. Subes el código; la base de datos se crea con `migrate`.

---

## 3) Publicarla gratis 24/7 en internet (PythonAnywhere)

PythonAnywhere tiene un plan gratuito pensado justo para Django — la opción más simple
para un estudiante. La página queda con HTTPS automático (RNF7 ✓).

1. Crea cuenta gratuita en **pythonanywhere.com** (plan Beginner).
2. Pestaña **Files → Upload**: sube `ProyectoWeb-ElMordisco.zip` y, en la consola Bash,
   descomprímelo: `unzip ProyectoWeb-ElMordisco.zip`
3. Pestaña **Consoles → Bash**:

   ```bash
   cd ~/ProyectoWeb-ElMordisco
   mkvirtualenv mordisco --python=python3.10
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py sembrar_datos
   ```

4. Pestaña **Web → Add a new web app → Manual configuration → Python 3.10**.
5. En **Web → Code**: pon *Source code* en `/home/TU_USUARIO/ProyectoWeb-ElMordisco` y
   edita el archivo WSGI (`/var/www/TU_USUARIO_pythonanywhere_com_wsgi.py`) para que diga:

   ```python
   import os, sys
   path = '/home/TU_USUARIO/ProyectoWeb-ElMordisco'
   if path not in sys.path:
       sys.path.insert(0, path)
   os.environ['DJANGO_SETTINGS_MODULE'] = 'el_mordisco.settings'
   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```

6. En **Web → Virtualenv**: escribe `~/.virtualenvs/mordisco`.
7. Botón verde **Reload** → tu página queda en `https://TU_USUARIO.pythonanywhere.com`.

> Si da error 500 al cargar: revisa el enlace **Web → Error log (50x backing)**; casi siempre
> es la ruta `path` del WSGI o el virtualenv mal escrito.

Alternativas parecidas: **Render.com** (free) o **Railway.app** — ambas usan un
`requirements.txt` + comando `gunicorn el_mordisco.wsgi` en `settings` de build.
(Estas plataformas reinician su disco: para producción real con PostgreSQL, usa el
bloque comentado de PostgreSQL en `el_mordisco/settings.py`.)

---

## Resumen de comandos

| Qué | Comando |
|---|---|
| Ver la página local | `python manage.py runserver` |
| Crear admin y productos | `python manage.py sembrar_datos` |
| Correr el plan de pruebas (CP01–CP09) | `python manage.py test tienda` |
| Borrar historial > 30 días (RF07) | `python manage.py borrar_historial` |
| Respaldo de la BD (RNF8) | `python manage.py respaldar_bd` |
| Subir a GitHub | `git add . && git commit -m "..." && git push` |
