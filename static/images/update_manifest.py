import os, json

IMAGES_DIR = "static/images"
MANIFEST_PATH = os.path.join(IMAGES_DIR, "manifest.json")
VALID_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".gif"}

# 1. Listar archivos válidos
try:
    files = [
        f for f in os.listdir(IMAGES_DIR) 
        if os.path.splitext(f)[1].lower() in VALID_EXTENSIONS
    ]
    files.sort()  # Orden alfabético (puedes quitarlo si prefieres orden por fecha)

    # 2. Sobrescribir manifest.json
    with open(MANIFEST_PATH, "w", encoding="utf-8") as f:
        json.dump(files, f, indent=2)

    print(f"✅ manifest.json actualizado con {len(files)} imágenes.")
except FileNotFoundError:
    print("❌ Error: La carpeta 'static/images/' no existe.")
except Exception as e:
    print(f"❌ Error inesperado: {e}")