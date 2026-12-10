/* Carrusel de la página de inicio (RF01).
   JavaScript sencillo y estándar: funciona igual en Chrome, Firefox,
   Safari y Edge (RNF5), sin librerías externas para cargar rápido (RNF4). */
(function () {
    var carrusel = document.getElementById('carrusel');
    if (!carrusel) return;

    var diapositivas = carrusel.querySelectorAll('.diapositiva');
    var actual = 0;

    // crea un punto por cada diapositiva
    var puntos = document.getElementById('puntos');
    diapositivas.forEach(function (_d, i) {
        var punto = document.createElement('span');
        punto.addEventListener('click', function () { mostrar(i); });
        puntos.appendChild(punto);
    });

    function mostrar(i) {
        actual = (i + diapositivas.length) % diapositivas.length;
        diapositivas.forEach(function (d, j) {
            d.classList.toggle('visible', j === actual);
        });
        puntos.querySelectorAll('span').forEach(function (p, j) {
            p.classList.toggle('actual', j === actual);
        });
    }

    function mover(paso) { mostrar(actual + paso); }

    carrusel.querySelectorAll('.flecha').forEach(function (boton) {
        boton.addEventListener('click', function () {
            mover(parseInt(boton.dataset.mover, 10));
        });
    });

    // gira automáticamente cada 4 segundos
    setInterval(function () { mover(1); }, 4000);
    mostrar(0);
})();
