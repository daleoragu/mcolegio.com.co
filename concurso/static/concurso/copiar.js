// Botones «Copiar enlace» (data-copiar="/concurso/curso/…/"): copian el enlace completo de la capacitación.
(function () {
    'use strict';
    function avisar(b, ok) {
        const s = b.querySelector('span'), i = b.querySelector('i');
        const antes = {s: s ? s.textContent : '', i: i ? i.className : '', t: b.title};
        if (s) s.textContent = ok ? '¡Copiado!' : 'No se pudo copiar';
        if (i) i.className = antes.i.replace(/\bfa-(copy|link)\b/, ok ? 'fa-check' : 'fa-triangle-exclamation');
        b.title = ok ? '¡Enlace copiado!' : 'No se pudo copiar: abra la capacitación y copie la dirección del navegador';
        b.classList.add(ok ? 'copiado' : 'no-copiado');
        setTimeout(() => {
            if (s) s.textContent = antes.s;
            if (i) i.className = antes.i;
            b.title = antes.t; b.classList.remove('copiado', 'no-copiado');
        }, 1800);
    }
    function aMano(texto) {
        const t = document.createElement('textarea');
        t.value = texto; t.setAttribute('readonly', ''); t.style.position = 'fixed'; t.style.opacity = '0';
        document.body.appendChild(t); t.select();
        let ok = false;
        try { ok = document.execCommand('copy'); } catch (e) { ok = false; }
        t.remove();
        return ok;
    }
    document.addEventListener('click', e => {
        const b = e.target.closest('[data-copiar]');
        if (!b) return;
        e.preventDefault(); e.stopPropagation();
        const url = new URL(b.dataset.copiar, location.href).href;
        if (navigator.clipboard && window.isSecureContext) {
            navigator.clipboard.writeText(url).then(() => avisar(b, true), () => avisar(b, aMano(url)));
        } else avisar(b, aMano(url));
    });
})();
