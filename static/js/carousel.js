document.addEventListener('DOMContentLoaded', () => {
    const track = document.getElementById('carouselTrack');
    const dotsContainer = document.getElementById('carouselDots');
    const prevBtn = document.querySelector('.carousel-btn-prev');
    const nextBtn = document.querySelector('.carousel-btn-next');
    const container = document.querySelector('.carousel-container');
    const imgPath = 'static/images/';
    const manifestPath = 'static/images/manifest.json';

    let currentIndex = 0;
    let autoSlideInterval;
    let images = [];
    let dots = [];
    let validCount = 0;

    // 🔄 ARRAY DE RESPALDO: Si manifest.json falla, carga estas por defecto
    const fallbackImages = ['1.jpg', '2.jpg', '3.jpg'];

    // Mostrar estado de carga
    const loadingMsg = document.createElement('p');
    loadingMsg.textContent = '⏳ Cargando galería...';
    loadingMsg.style.cssText = 'padding:2rem;text-align:center;color:#6b7280;';
    track.appendChild(loadingMsg);

    function loadCarousel(imageFiles) {
        // Limpiar mensaje de carga
        track.innerHTML = '';
        dotsContainer.innerHTML = '';

        if (!Array.isArray(imageFiles) || imageFiles.length === 0) {
            track.innerHTML = '<p style="padding:2rem;text-align:center;">No hay imágenes disponibles.</p>';
            hideControls();
            return;
        }

        console.log('📦 Cargando:', imageFiles);

        // Crear elementos
        imageFiles.forEach((file, index) => {
            const img = document.createElement('img');
            img.src = `${imgPath}${file}`;
            img.alt = `Imagen ${index + 1}`;
            img.style.display = 'none'; // Ocultar hasta que cargue
            track.appendChild(img);

            const dot = document.createElement('span');
            dot.classList.add('dot');
            if (index === 0) dot.classList.add('active');
            dotsContainer.appendChild(dot);
        });

        // Esperar a que todas las imágenes terminen (carguen o fallen)
        let finished = 0;
        imageFiles.forEach((_, idx) => {
            const img = track.children[idx];
            const dot = dotsContainer.children[idx];

            const finish = (success) => {
                finished++;
                if (success) img.style.display = 'block';
                else img.remove();
                if (!success && dot) dot.remove();

                if (finished === imageFiles.length) initCarousel();
            };

            img.onload = () => finish(true);
            img.onerror = () => finish(false);
        });
    }

    function initCarousel() {
        images = Array.from(track.querySelectorAll('img'));
        dots = Array.from(dotsContainer.querySelectorAll('.dot'));
        validCount = images.length;

        if (validCount === 0) {
            track.innerHTML = '<p style="padding:2rem;text-align:center;">No se encontraron imágenes válidas.</p>';
            hideControls();
            return;
        }

        if (validCount === 1) {
            hideControls();
        } else {
            showControls();
            startAutoSlide();
        }
        updateCarousel();
    }

    function showControls() {
        if (prevBtn) prevBtn.style.display = 'flex';
        if (nextBtn) nextBtn.style.display = 'flex';
        dotsContainer.style.display = 'flex';
    }

    function hideControls() {
        if (prevBtn) prevBtn.style.display = 'none';
        if (nextBtn) nextBtn.style.display = 'none';
        dotsContainer.style.display = 'none';
    }

    function updateCarousel() {
        track.style.transform = `translateX(-${currentIndex * 100}%)`;
        dots.forEach((d, i) => d.classList.toggle('active', i === currentIndex));
    }

    function goToSlide(index) {
        if (validCount === 0) return;
        currentIndex = (index + validCount) % validCount;
        updateCarousel();
        resetAutoSlide();
    }

    function nextSlide() { goToSlide(currentIndex + 1); }
    function prevSlide() { goToSlide(currentIndex - 1); }

    function startAutoSlide() {
        clearInterval(autoSlideInterval);
        autoSlideInterval = setInterval(nextSlide, 4000);
    }

    function resetAutoSlide() {
        clearInterval(autoSlideInterval);
        startAutoSlide();
    }

    // Event Listeners seguros
    prevBtn?.addEventListener('click', prevSlide);
    nextBtn?.addEventListener('click', nextSlide);
    container?.addEventListener('mouseenter', () => clearInterval(autoSlideInterval));
    container?.addEventListener('mouseleave', startAutoSlide);

    // 🌐 INTENTAR CARGAR MANIFEST, SI FALLA USA EL FALLBACK
    fetch(manifestPath)
        .then(res => {
            if (!res.ok) throw new Error(`HTTP ${res.status}`);
            return res.json();
        })
        .then(files => loadCarousel(files))
        .catch(err => {
            console.warn('⚠️ manifest.json no accesible, usando respaldo:', err.message);
            loadCarousel(fallbackImages);
        });
});