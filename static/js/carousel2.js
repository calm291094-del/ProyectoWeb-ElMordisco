document.addEventListener('DOMContentLoaded', () => {
    const track = document.getElementById('carouselTrack');
    const dotsContainer = document.getElementById('carouselDots');
    const prevBtn = document.querySelector('.carousel-btn-prev');
    const nextBtn = document.querySelector('.carousel-btn-next');

    // 📌 CONFIGURACIÓN: Solo modifica este array. 
    // El script cargará automáticamente las imágenes y creará los controles.
    const imageFiles = ['1.jpg', '2.jpg', '3.jpg', 'banner.jpg'];
    const imgPath = 'static/images/';
    let currentIndex = 0;
    let autoSlideInterval;
    const totalImages = imageFiles.length;

    // Generar elementos en el DOM
    imageFiles.forEach((file, index) => {
        // Imagen
        const img = document.createElement('img');
        img.src = imgPath + file;
        img.alt = `Producto Cafetería El Mordisco ${index + 1}`;
        // Si la imagen no existe, se elimina silenciosamente
        img.onerror = () => img.remove(); 
        track.appendChild(img);

        // Punto indicador
        const dot = document.createElement('span');
        dot.classList.add('dot');
        if (index === 0) dot.classList.add('active');
        dot.addEventListener('click', () => goToSlide(index));
        dotsContainer.appendChild(dot);
    });

    // Re-capturar elementos tras posible eliminación por onerror
    const images = track.querySelectorAll('img');
    const dots = dotsContainer.querySelectorAll('.dot');
    const validCount = images.length;

    // Ocultar controles si hay 0 o 1 imagen válida
    if (validCount <= 1) {
        prevBtn.style.display = 'none';
        nextBtn.style.display = 'none';
        dotsContainer.style.display = 'none';
        return;
    }

    function updateCarousel() {
        track.style.transform = `translateX(-${currentIndex * 100}%)`;
        dots.forEach((d, i) => d.classList.toggle('active', i === currentIndex));
    }

    function goToSlide(index) {
        if (index < 0) currentIndex = validCount - 1;
        else if (index >= validCount) currentIndex = 0;
        else currentIndex = index;
        
        updateCarousel();
        resetAutoSlide(); // Reinicia el temporizador al interactuar manualmente
    }

    function nextSlide() { goToSlide(currentIndex + 1); }
    function prevSlide() { goToSlide(currentIndex - 1); }

    function startAutoSlide() {
        autoSlideInterval = setInterval(nextSlide, 4000); // Cambia cada 4s
    }

    function resetAutoSlide() {
        clearInterval(autoSlideInterval);
        startAutoSlide();
    }

    // Event Listeners
    nextBtn.addEventListener('click', nextSlide);
    prevBtn.addEventListener('click', prevSlide);

    // Pausar auto-slide al pasar el mouse (mejora UX)
    const container = document.querySelector('.carousel-container');
    container.addEventListener('mouseenter', () => clearInterval(autoSlideInterval));
    container.addEventListener('mouseleave', startAutoSlide);

    // Iniciar
    startAutoSlide();
});