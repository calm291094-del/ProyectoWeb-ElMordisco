#!/usr/bin/env bash
# EL MORDISCO - montar la pagina (Mac / Linux)
# Doble clic (Mac) o: bash MONTAR_MAC.sh   |  Cierra la terminal para apagar.
cd "$(dirname "$0")"

if ! command -v python3 >/dev/null 2>&1; then
  echo "No encuentro python3. Instala Python desde https://www.python.org/downloads/ y prueba otra vez."
  exit 1
fi

if [ ! -d venv ]; then
  echo "[1/4] Creando el entorno de Python (solo la primera vez)..."
  python3 -m venv venv || { echo "Fallo al crear el entorno."; exit 1; }
fi
source venv/bin/activate

if [ ! -f venv/.instalado ]; then
  echo "[2/4] Instalando y preparando todo (1-2 minutos la primera vez)..."
  pip install --quiet -r requirements.txt || { echo "Fallo al instalar."; exit 1; }
  python manage.py migrate || { echo "Fallo al preparar la base de datos."; exit 1; }
  python manage.py sembrar_datos
  touch venv/.instalado
fi

echo "[3/4] Abriendo el navegador..."
( open http://127.0.0.1:8000/ 2>/dev/null || xdg-open http://127.0.0.1:8000/ 2>/dev/null ) &

echo ""
echo "  =================================================="
echo "  [4/4] LA PAGINA ESTA FUNCIONANDO:  http://127.0.0.1:8000"
echo "  Admin: 50000000 / Admin2024!   Cliente: 51111111 / Cliente2026!"
echo "  Para APAGAR la pagina, cierra esta terminal (Ctrl+C)."
echo "  =================================================="
python manage.py runserver
