@echo off
rem ============================================================
rem  EL MORDISCO - MONTAR LA PAGINA (Windows)
 rem  Solo haz doble clic en este archivo. Cierra la ventana para apagar.
rem ============================================================
chcp 65001 >nul
cd /d "%~dp0"
set PY=
where py >nul 2>nul && set PY=py
if defined PY goto tiene
where python >nul 2>nul && set PY=python
if defined PY goto tiene

echo.
echo  ============================================
echo   NO ENCONTRE PYTHON EN ESTA COMPUTADORA
echo  ============================================
echo.
echo  1) Entra en:  https://www.python.org/downloads/
echo  2) Descarga e instala Python.
echo  3) MUY IMPORTANTE: en la primera pantalla marca la casilla
echo     "Add python.exe to PATH" y luego pulsa Install Now.
echo  4) Cuando termine, haz doble clic de nuevo en MONTAR.bat
echo.
pause
exit /b

:tiene
if exist venv\Scripts\activate.bat goto listo_venv
echo [1/4] Creando el entorno de Python (solo la primera vez)...
%PY% -m venv venv
if errorlevel 1 goto fallo
:listo_venv
call venv\Scripts\activate.bat
if exist venv\.instalado goto listo_inst
echo [2/4] Instalando y preparando todo (1-2 minutos la primera vez)...
python -m pip install --quiet -r requirements.txt
if errorlevel 1 goto fallo
python manage.py migrate
if errorlevel 1 goto fallo
python manage.py sembrar_datos
type nul > venv\.instalado
:listo_inst
echo [3/4] Abriendo tu navegador...
start "" http://127.0.0.1:8000/
echo.
echo  ==================================================
echo   [4/4] LA PAGINA ESTA FUNCIONANDO: 127.0.0.1:8000
echo.
echo   Admin:      telefono 50000000   clave Admin2024!
echo   Trabajador: telefono 52000000   clave Trabaj2025!
echo   Cliente:    telefono 51111111   clave Cliente2026!
echo.
echo   Para APAGAR la pagina, cierra esta ventana.
echo  ==================================================
echo.
python manage.py runserver
exit /b

:fallo
echo.
echo Algo fallo. Cierra esta ventana y vuelve a hacer doble clic en MONTAR.bat.
echo Si falla dos veces, borra la carpeta "venv" y prueba otra vez.
pause
exit /b
