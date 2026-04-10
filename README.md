# ☕ Plataforma Web - Cafetería "El Mordisco"
Proyecto final de la asignatura **Ingeniería de Software**.  
Desarrollado por: Leily Sánchez, Katherine Serrano, Kirenia Finalé y Carlos Lorenzo.  
📅 Abril 2026 | 👨‍🏫 Prof. Eduardo

## 📁 Estructura del Proyecto
proyecto/
├── index.html
├── update_manifest.py
└── static/
    ├── css/          # all.min.css (FontAwesome local), style.css
    ├── js/           # carousel.js
    ├── logo/         # logo.png
    ├── images/       # Fotos del carrusel + manifest.json (autogenerado)
    └── webfont/      # Tipografías locales


## 🚀 Cómo Ejecutarlo
⚠️ **IMPORTANTE:** No abras `index.html` con doble clic (`file://`). El carrusel utiliza `fetch()` para leer `manifest.json` y los navegadores bloquean esta petición por políticas CORS.

### ✅ Opción 1: Python (Recomendada)
```bash
cd ruta/al/proyecto
python -m http.server 8000

Abre en tu navegador: http://localhost:8000
✅ Opción 2: VS Code Live Server

    Instala la extensión Live Server.
    Click derecho en index.html → Open with Live Server.

✅ Opción 3: Node.js
npx serve .

    Refresca el navegador (F5). El carrusel se reconstruirá automáticamente sin tocar HTML ni JS.

📦 Requisitos Previos

    Python 3.6+ (para el servidor local y el script de actualización)
    Navegador moderno (Chrome, Firefox, Edge, Safari)
    Sin dependencias externas: Íconos, fuentes e imágenes se cargan localmente. No requiere internet.

📜 Alcance Académico
Este entregable documenta la fase de análisis y diseño siguiendo las metodologías de Pressman y Sommerville. Incluye:

    Entrevista y levantamiento de requisitos funcionales/no funcionales
    Historias de Usuario y priorización RUP
    Modelado UML (Diagramas de Casos de Uso, Actividades y Clases)
    Diseño de Base de Datos relacional (3FN)
    Prototipo frontend responsive y autónomo

Desarrollado para la Facultad de Informática y Matemática - 3er Año Ingeniería Informática (CPE).


### 💡 Tips para la entrega:
1. Si lo subes a GitHub/GitLab, se renderizará automáticamente con formato limpio.
2. Si el profesor pide abrirlo rápido, la opción de Python (`python -m http.server 8000`) es la más compatible y académicamente aceptada.

¿Necesitas que te genere también un `.gitignore` para evitar subir archivos temporales o el `manifest.json` vacío inicial?
