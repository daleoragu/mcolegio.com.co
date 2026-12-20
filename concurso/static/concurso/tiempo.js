// Contador de tiempo de estudio: suma los segundos en que la página está visible y la persona está activa
// (tocó, escribió, movió el mouse o vio video en el último minuto). Cada 30 s los envía al servidor.
// Uso: <script src="tiempo.js" data-url="/concurso/tiempo/" data-csrf="..."></script>
// Expone window.CDTiempo = {pendiente(), enviar(extra), activo(), alCambiar(fn)}.
(function () {
    'use strict';
    const yo = document.currentScript;
    const URL_T = yo.dataset.url, CSRF = yo.dataset.csrf;
    let ultimo = Date.now(), pendiente = 0, total = 0, viendoVideo = false;
    const oyentes = [];
    ['pointerdown', 'pointermove', 'keydown', 'scroll', 'touchstart'].forEach(ev =>
        window.addEventListener(ev, () => { ultimo = Date.now(); }, {passive: true}));
    const activo = () => !document.hidden && (viendoVideo || Date.now() - ultimo < 60000);
    // data-marca='{"guia": 12}' y data-marca-seg="45": tras esos segundos de lectura activa marca la lección como hecha.
    let marca = null;
    try { marca = yo.dataset.marca ? JSON.parse(yo.dataset.marca) : null; } catch (e) { marca = null; }
    const marcaSeg = +(yo.dataset.marcaSeg || 45);
    setInterval(() => {
        if (!activo()) return;
        pendiente++; total++;
        oyentes.forEach(f => f(total));
        if (marca && total >= marcaSeg) { const m = marca; marca = null; enviar(m); }
    }, 1000);
    function enviar(extra, alSalir) {
        const seg = Math.min(120, pendiente);
        if (!seg && !extra) return Promise.resolve(null);
        pendiente -= seg;
        return fetch(URL_T, {method: 'POST', credentials: 'same-origin', keepalive: !!alSalir,
            headers: {'Content-Type': 'application/json', 'X-CSRFToken': CSRF},
            body: JSON.stringify(Object.assign({seg}, extra || {}))})
            .then(r => r.ok ? r.json() : null).catch(() => { pendiente += seg; return null; });
    }
    setInterval(() => enviar(), 30000);
    document.addEventListener('visibilitychange', () => { if (document.hidden) enviar(null, true); });
    window.addEventListener('pagehide', () => enviar(null, true));
    window.CDTiempo = {
        enviar, activo,
        sesion: () => total,
        video: v => { viendoVideo = !!v; ultimo = Date.now(); },
        alCambiar: f => oyentes.push(f),
    };
})();
