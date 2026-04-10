document.addEventListener('DOMContentLoaded', () => {
    const track = document.getElementById('carouselTrack');
    const dotsContainer = document.getElementById('carouselDots');
    const prevBtn = document.querySelector('.carousel-btn-prev');
    const nextBtn = document.querySelector('.carousel-btn-next');
    const container = document.querySelector('.carousel-container');
    const imgPath = 'static/images/';

    let currentIndex = 0;
    let autoSlideInterval;
    let images = [];
    let dots = [];
    let validCount = 0;

    // Estado inicial: controles semi-transparentes hasta cargar
    prevBtn.style.opacity = '0.4';
    nextBtn.style.opacity = '0.4';
    dotsContainer.style.opacity = '0.4';

    // 1. Cargar manifest dinámicamente
    fetch('static/images/manifest.json')
        .then(res => {
            if (!res.ok) throw new Error('No se encontró manifest.json');
            return res.json();
        })
        .then(imageFiles => {
            // 2. Generar elementos en el DOM
            imageFiles.forEach((file, index) => {
                const img = document.createElement('img');
                img.src = `${imgPath}${file}`;
                img.alt = `Imagen ${index + 1}`;
                // Si la imagen no existe, se elimina silenciosamente
                img.onerror = () => {
                    img.remove();
                    // Eliminar dot correspondiente si existe
                    if (dotsContainer.children[index]) dotsContainer.children[index].remove();
                };
                track.appendChild(img);

                const dot = document.createElement('span');
                dot.classList.add('dot');
                if (index === 0) dot.classList.add('active');
                dot.addEventListener('click', () => goToSlide(index));
                dotsContainer.appendChild(dot);
            });

            // 3. Recalcular elementos válidos tras posibles onerror
            images = track.querySelectorAll('img');
            dots = dotsContainer.querySelectorAll('.dot');
            validCount = images.length;

            // 4. Habilitar controles si hay suficientes imágenes
            if (validCount <= 1) {
                prevBtn.style.display = 'none';
                nextBtn.style.display = 'none';
                dotsContainer.style.display = 'none';
            } else {
                prevBtn.style.opacity = '1';
                nextBtn.style.opacity = '1';
                dotsContainer.style.opacity = '1';
                startAutoSlide();
            }
        })
        .catch(err => {
            console.error('⚠️ Error al cargar el carrusel:', err);
            container.innerHTML = '<p style="padding:2rem; text-align:center; color:#d32f2f;">No se pudieron cargar las imágenes. Asegúrate de usar un servidor local.</p>';
        });

    // Funciones de control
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

    // Event Listeners
    nextBtn.addEventListener('click', nextSlide);
    prevBtn.addEventListener('click', prevSlide);
    container.addEventListener('mouseenter', () => clearInterval(autoSlideInterval));
    container.addEventListener('mouseleave', startAutoSlide);
});