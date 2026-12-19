// Texto oficial de una norma: buscar (sin importar tildes ni mayúsculas), resaltar y saltar entre resultados.
(function () {
    const caja = document.getElementById('cd-buscar-norma'), res = document.getElementById('cd-buscar-res');
    const texto = document.getElementById('cd-norma-texto');
    if (!caja || !texto) return;
    const parrafos = Array.from(texto.querySelectorAll('p'));
    const sin = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
    const esc = s => s.replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
    parrafos.forEach(p => { p._orig = p.innerText; p._norm = sin(p._orig); });
    let marcas = [], actual = -1, espera;

    function pintar(p, q) {
        const t = p._orig, n = p._norm;
        let html = '', i = 0, j;
        while (q && (j = n.indexOf(q, i)) >= 0) {
            html += esc(t.slice(i, j)) + '<mark>' + esc(t.slice(j, j + q.length)) + '</mark>';
            i = j + q.length;
        }
        html += esc(t.slice(i));
        p.innerHTML = html.replace(/\n/g, '<br>');
    }
    function buscar() {
        const q = sin(caja.value.trim());
        marcas = []; actual = -1;
        parrafos.forEach(p => {
            const tiene = q.length >= 3 && p._norm.includes(q);
            if (tiene || p._marcado) { pintar(p, tiene ? q : ''); p._marcado = tiene; }
        });
        if (q.length < 3) { res.textContent = q ? 'Escriba al menos 3 letras.' : ''; return; }
        marcas = Array.from(texto.querySelectorAll('mark'));
        res.textContent = marcas.length ? `${marcas.length} resultado${marcas.length > 1 ? 's' : ''} · Enter para el siguiente` : 'Sin resultados.';
        if (marcas.length) ir(0);
    }
    function ir(k) {
        if (!marcas.length) return;
        if (actual >= 0) marcas[actual].classList.remove('actual');
        actual = (k + marcas.length) % marcas.length;
        marcas[actual].classList.add('actual');
        marcas[actual].scrollIntoView({block: 'center', behavior: 'smooth'});
    }
    caja.addEventListener('input', () => { clearTimeout(espera); espera = setTimeout(buscar, 250); });
    caja.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); ir(actual + (e.shiftKey ? -1 : 1)); } });
    // El índice marca el artículo que se está leyendo.
    const enlaces = Array.from(document.querySelectorAll('.cd-norma-indice nav a'));
    if ('IntersectionObserver' in window && enlaces.length) {
        const porId = Object.fromEntries(enlaces.map(a => [a.getAttribute('href').slice(1), a]));
        const obs = new IntersectionObserver(es => es.forEach(e => {
            if (e.isIntersecting && porId[e.target.id]) {
                enlaces.forEach(a => a.classList.remove('activo'));
                porId[e.target.id].classList.add('activo');
                const a = porId[e.target.id], nav = a.parentElement;
                if (a.offsetTop < nav.scrollTop || a.offsetTop > nav.scrollTop + nav.clientHeight - 30) nav.scrollTop = a.offsetTop - nav.clientHeight / 2;
            }
        }), {rootMargin: '0px 0px -70% 0px'});
        texto.querySelectorAll('p.art').forEach(p => obs.observe(p));
    }
})();
