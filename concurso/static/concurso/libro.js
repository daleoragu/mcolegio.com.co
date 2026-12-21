// Guías como libro: índice que se abre en el celular, pasar página con flechas o deslizando, tamaño de letra,
// fondo de lectura, «Marcar como leída» y «Seguir leyendo» en el estante (recordado solo en este navegador).
(function () {
    'use strict';
    const guardar = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* sin almacenamiento */ } };
    const leer = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };

    // --- Estante: botón «Seguir leyendo» ---
    const seguir = document.getElementById('lb-seguir');
    if (seguir) {
        let ult = null;
        try { ult = JSON.parse(leer('cd-libro-ult-' + seguir.dataset.ruta) || 'null'); } catch (e) { ult = null; }
        if (ult && typeof ult.url === 'string' && ult.url.startsWith('/concurso/guias/')) {
            seguir.href = ult.url;
            seguir.querySelector('small').textContent = String(ult.titulo || '').slice(0, 120);
            seguir.hidden = false;
        }
    }

    // Al llegar con #sec-… (desde una unidad) se abre el contenido de ese libro.
    if (/^#sec-[\w-]+$/.test(location.hash)) {
        const libro = document.getElementById(location.hash.slice(1));
        const det = libro && libro.querySelector('details');
        if (det) { det.open = true; libro.classList.add('lb-destacado'); }
    }

    // --- Lector ---
    const lector = document.querySelector('[data-libro]');
    if (!lector) return;
    const hoja = lector.querySelector('.lb-hoja');
    guardar('cd-libro-ult-' + lector.dataset.ruta, JSON.stringify({url: lector.dataset.url, titulo: lector.dataset.titulo}));

    // Animación al llegar desde «Siguiente» o «Anterior».
    const dir = (() => { try { return sessionStorage.getItem('cd-libro-dir'); } catch (e) { return null; } })();
    if (dir && hoja) {
        hoja.style.setProperty('--lb-dx', dir === 'prev' ? '-24px' : '24px');
        hoja.classList.add('lb-entra');
        try { sessionStorage.removeItem('cd-libro-dir'); } catch (e) { /* nada */ }
    }
    function ir(cual) {
        const url = lector.dataset[cual === 'prev' ? 'anterior' : 'siguiente'];
        if (!url) return;
        try { sessionStorage.setItem('cd-libro-dir', cual); } catch (e) { /* nada */ }
        location.href = url;
    }
    lector.querySelectorAll('.lb-pasar a[rel]').forEach(a => a.addEventListener('click', () => {
        try { sessionStorage.setItem('cd-libro-dir', a.rel); } catch (e) { /* nada */ }
    }));

    // Índice (cajón en pantallas pequeñas).
    const fondo = lector.querySelector('.lb-fondo');
    function indice(abrir) {
        lector.classList.toggle('indice-abierto', abrir);
        if (fondo) fondo.hidden = !abrir;
        if (abrir) { const a = lector.querySelector('.lb-lista .actual a'); if (a) a.focus(); }
    }
    lector.querySelectorAll('[data-lb-indice]').forEach(b => b.addEventListener('click', () => indice(b.dataset.lbIndice === 'abrir')));
    lector.querySelectorAll('.lb-apartados a').forEach(a => a.addEventListener('click', () => indice(false)));

    // Teclado: flechas para pasar página, Escape cierra el índice.
    document.addEventListener('keydown', e => {
        if (e.key === 'Escape') return indice(false);
        if (e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
        const t = e.target;
        if (t && (t.isContentEditable || /^(INPUT|TEXTAREA|SELECT|VIDEO|IFRAME)$/.test(t.tagName))) return;
        if (document.querySelector('.cd-video-capa:not([hidden])')) return;
        if (e.key === 'ArrowRight') ir('next');
        else if (e.key === 'ArrowLeft') ir('prev');
    });

    // Deslizar en pantallas táctiles (gesto claramente horizontal sobre la hoja).
    let x0 = null, y0 = 0;
    if (hoja) {
        hoja.addEventListener('touchstart', e => {
            if (e.target.closest('table, pre, .cd-video-caja, input, textarea')) { x0 = null; return; }
            x0 = e.touches[0].clientX; y0 = e.touches[0].clientY;
        }, {passive: true});
        hoja.addEventListener('touchend', e => {
            if (x0 === null) return;
            const dx = e.changedTouches[0].clientX - x0, dy = e.changedTouches[0].clientY - y0;
            x0 = null;
            if (Math.abs(dx) > 90 && Math.abs(dx) > 2.5 * Math.abs(dy)) ir(dx < 0 ? 'next' : 'prev');
        }, {passive: true});
    }

    // Tamaño de letra y fondo de lectura (preferencias de este navegador).
    let letra = parseFloat(leer('cd-libro-letra')) || 1;
    const TEMAS = ['claro', 'sepia', 'oscuro'];
    let tema = TEMAS.includes(leer('cd-libro-tema')) ? leer('cd-libro-tema') : 'claro';
    function aplicar() {
        letra = Math.min(1.4, Math.max(0.85, Math.round(letra * 100) / 100));
        hoja && hoja.style.setProperty('--lb-letra', letra);
        lector.dataset.tema = tema;
    }
    aplicar();
    lector.querySelectorAll('[data-lb-letra]').forEach(b => b.addEventListener('click', () => {
        letra += 0.1 * +b.dataset.lbLetra; aplicar(); guardar('cd-libro-letra', letra);
    }));
    const btnTema = lector.querySelector('[data-lb-tema]');
    btnTema && btnTema.addEventListener('click', () => {
        tema = TEMAS[(TEMAS.indexOf(tema) + 1) % TEMAS.length]; aplicar(); guardar('cd-libro-tema', tema);
        btnTema.title = 'Fondo: ' + tema;
    });

    // Marcar como leída (lo guarda el servidor junto con el progreso de estudio).
    const btnLeida = lector.querySelector('[data-lb-leida]');
    btnLeida && btnLeida.addEventListener('click', () => {
        if (btnLeida.classList.contains('hecha')) return;
        const listo = () => {
            btnLeida.classList.add('hecha'); btnLeida.setAttribute('aria-pressed', 'true');
            btnLeida.querySelector('i').className = 'fas fa-circle-check me-1';
            btnLeida.querySelector('span').textContent = 'Leída';
            const li = lector.querySelector('.lb-lista .actual');
            if (li) { li.classList.add('leida'); li.querySelector('.lb-num').innerHTML = '<i class="fas fa-check"></i>'; }
        };
        if (window.CDTiempo) {
            Promise.resolve(window.CDTiempo.enviar({guia: +lector.dataset.guia})).then(listo, () => {
                btnLeida.querySelector('span').textContent = 'No se pudo guardar; intente de nuevo';
            });
        } else listo();
    });

    // Resalta en el índice el apartado que se está leyendo.
    const enlaces = [...lector.querySelectorAll('.lb-apartados a')];
    if (enlaces.length && 'IntersectionObserver' in window) {
        const obs = new IntersectionObserver(es => es.forEach(en => {
            if (!en.isIntersecting) return;
            enlaces.forEach(a => a.classList.toggle('visto', a.getAttribute('href') === '#' + en.target.id));
        }), {rootMargin: '-20% 0px -70% 0px'});
        enlaces.forEach(a => { const h = document.getElementById(a.getAttribute('href').slice(1)); if (h) obs.observe(h); });
    }
})();
