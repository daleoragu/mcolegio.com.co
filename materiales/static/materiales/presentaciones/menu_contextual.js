/* Menú de clic derecho con submenús (también con el dedo: se deja oprimido). Lo usa el editor de presentaciones.
   MenuContextual.abrir(x, y, [ {t, i, ac, sub, marca, atajo, peligro, apagado, titulo, img} | '-' ]) */
(function () {
    'use strict';
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]));
    let niveles = [], espera = null, alCerrar = null, abiertoEn = 0;
    const abierto = () => niveles.length > 0;
    const lista = x => (typeof x === 'function' ? x() : x || []).filter(Boolean);

    function cerrarDesde(n) { while (niveles.length > n) niveles.pop().nodo.remove(); }
    function cerrar() {
        clearTimeout(espera);
        if (!abierto()) return;
        cerrarDesde(0);
        document.removeEventListener('keydown', teclas, true); document.removeEventListener('pointerdown', fuera, true);
        const f = alCerrar; alCerrar = null;
        if (f) f();
    }
    function fuera(ev) { if (!ev.target.closest || !ev.target.closest('.mc')) cerrar(); }

    function armar(items, volver) {
        const d = document.createElement('div');
        d.className = 'mc'; d.setAttribute('role', 'menu');
        let hubo = false;
        d.innerHTML = (volver ? '<button type="button" class="mc-it mc-volver" role="menuitem"><i class="fas fa-chevron-left mc-i"></i><span class="mc-t">Volver</span></button><div class="mc-sep"></div>' : '') +
            items.map((it, k) => {
                if (it === '-') { const s = hubo ? '<div class="mc-sep" role="separator"></div>' : ''; hubo = false; return s; }
                hubo = true;
                if (it.titulo) return `<div class="mc-tit">${esc(it.t)}</div>`;
                const ic = it.marca ? '<i class="fas fa-check mc-i"></i>' : it.img ? `<img class="mc-img" src="${esc(it.img)}" alt="">` : it.color ? `<span class="mc-color" style="background:${esc(it.color)}"></span>` : `<i class="${it.i ? (/\s/.test(it.i) ? it.i : 'fas ' + it.i) : ''} mc-i"></i>`;
                return `<button type="button" class="mc-it${it.peligro ? ' peligro' : ''}${it.marca ? ' marcado' : ''}" role="menuitem" data-k="${k}"${it.sub ? ' aria-haspopup="true"' : ''}${it.apagado ? ' disabled' : ''}>` +
                    `${ic}<span class="mc-t">${esc(it.t)}</span>${it.atajo ? `<kbd>${esc(it.atajo)}</kbd>` : ''}${it.sub ? '<i class="fas fa-chevron-right mc-flecha"></i>' : ''}</button>`;
            }).join('');
        d.addEventListener('contextmenu', ev => ev.preventDefault());
        document.body.appendChild(d);
        return d;
    }
    function poner(nodo, x, y, junto) {
        const r = nodo.getBoundingClientRect();
        let px = x, py = y;
        if (junto) {                                    // submenú: a la derecha del renglón o, si no cabe, a la izquierda
            px = junto.right - 4; py = junto.top - 5;
            if (px + r.width > innerWidth - 6) px = Math.max(6, junto.left - r.width + 4);
        } else if (px + r.width > innerWidth - 6) px = Math.max(6, x - r.width);
        nodo.style.left = Math.max(6, Math.min(px, innerWidth - r.width - 6)) + 'px';
        nodo.style.top = Math.max(6, Math.min(py, innerHeight - r.height - 6)) + 'px';
    }
    function abrirNivel(items, x, y, junto, boton) {
        const n = {items, nodo: armar(items), foco: -1, boton};
        niveles.push(n); poner(n.nodo, x, y, junto); escuchar(n, niveles.length - 1);
        return n;
    }
    function abrirSub(n, k, boton) {
        const prof = niveles.indexOf(n);
        if (prof < 0) return null;
        if (niveles[prof + 1] && niveles[prof + 1].boton === boton) return niveles[prof + 1];
        cerrarDesde(prof + 1);
        n.nodo.querySelectorAll('.abierto').forEach(b => b.classList.remove('abierto'));
        const it = n.items[k];
        if (!it || !it.sub || it.apagado) return null;
        if (innerWidth < 560) {                         // pantalla pequeña: el submenú reemplaza al menú
            const r = n.nodo.getBoundingClientRect(), items = lista(it.sub), nodo = armar(items, true), anterior = n.nodo;
            anterior.style.display = 'none';
            const m = {items, nodo, foco: -1, boton};
            niveles.push(m); poner(nodo, r.left, r.top); escuchar(m, niveles.length - 1);
            nodo.querySelector('.mc-volver').addEventListener('click', ev => { ev.stopPropagation(); cerrarDesde(niveles.indexOf(m)); anterior.style.display = ''; });
            return m;
        }
        boton.classList.add('abierto');
        return abrirNivel(lista(it.sub), 0, 0, boton.getBoundingClientRect(), boton);
    }
    function usar(it) { cerrar(); if (it.ac) it.ac(); }
    function escuchar(n, prof) {
        n.nodo.addEventListener('click', ev => {
            const b = ev.target.closest('[data-k]');
            if (!b || Date.now() - abiertoEn < 60) return;
            const it = n.items[+b.dataset.k];
            if (it.sub) { clearTimeout(espera); abrirSub(n, +b.dataset.k, b); } else usar(it);
        });
        n.nodo.addEventListener('pointerover', ev => {
            if (ev.pointerType !== 'mouse') return;
            const b = ev.target.closest('[data-k]');
            clearTimeout(espera);
            if (!b) return;
            espera = setTimeout(() => {
                if (n.items[+b.dataset.k].sub) abrirSub(n, +b.dataset.k, b);
                else { cerrarDesde(prof + 1); n.nodo.querySelectorAll('.abierto').forEach(x => x.classList.remove('abierto')); }
            }, 130);
        });
    }
    function teclas(ev) {
        if (!abierto()) return;
        const n = niveles[niveles.length - 1], bs = Array.from(n.nodo.querySelectorAll('.mc-it:not(:disabled)'));
        const ir = k => { if (!bs.length) return; n.foco = (k + bs.length) % bs.length; bs[n.foco].focus(); };
        const k = ev.key;
        if (!['ArrowDown', 'ArrowUp', 'ArrowRight', 'ArrowLeft', 'Enter', 'Escape', ' ', 'Tab'].includes(k)) { if (k !== 'Shift' && k !== 'Control' && k !== 'Alt' && k !== 'Meta') cerrar(); return; }
        ev.preventDefault(); ev.stopPropagation();
        if (k === 'ArrowDown' || k === 'Tab') ir(n.foco + 1);
        else if (k === 'ArrowUp') ir(n.foco < 0 ? bs.length - 1 : n.foco - 1);
        else if (k === 'Escape') { if (niveles.length > 1) volverUno(); else cerrar(); }
        else if (k === 'ArrowLeft') { if (niveles.length > 1) volverUno(); }
        else {
            const b = bs[n.foco];
            if (!b) return;
            if (b.classList.contains('mc-volver')) { b.click(); return; }
            const it = n.items[+b.dataset.k];
            if (it.sub) { const m = abrirSub(n, +b.dataset.k, b); if (m) { const p = m.nodo.querySelector('.mc-it[data-k]:not(:disabled)'); if (p) { m.foco = Array.from(m.nodo.querySelectorAll('.mc-it:not(:disabled)')).indexOf(p); p.focus(); } } }
            else if (k !== 'ArrowRight') usar(it);
        }
    }
    function volverUno() {
        const u = niveles[niveles.length - 1], padre = niveles[niveles.length - 2];
        cerrarDesde(niveles.length - 1);
        padre.nodo.style.display = '';
        if (u.boton) { u.boton.classList.remove('abierto'); u.boton.focus(); }
    }

    window.MenuContextual = {
        abrir(x, y, items, op) {
            cerrar();
            items = lista(items);
            if (!items.length) return;
            abiertoEn = Date.now(); alCerrar = (op && op.alCerrar) || null;
            abrirNivel(items, x, y);
            document.addEventListener('keydown', teclas, true); document.addEventListener('pointerdown', fuera, true);
        },
        cerrar, abierto,
        // Clic derecho o, con el dedo, dejar oprimido medio segundo. alAbrir(evento) recibe clientX, clientY y target.
        escuchar(nodo, alAbrir, alOprimir) {
            let t = null, p0 = null;
            const quitar = () => { clearTimeout(t); t = null; };
            nodo.addEventListener('contextmenu', ev => {
                if (ev.target.closest && ev.target.closest('input,textarea')) return;
                ev.preventDefault(); quitar();
                if (abierto() && Date.now() - abiertoEn < 700) return;
                alAbrir(ev);
            });
            nodo.addEventListener('pointerdown', ev => {
                if (ev.pointerType === 'mouse') return;
                p0 = {clientX: ev.clientX, clientY: ev.clientY, target: ev.target}; quitar();
                t = setTimeout(() => {
                    t = null; if (alOprimir) alOprimir();
                    if (!p0.target.isConnected || !p0.target.offsetParent) p0.target = document.elementFromPoint(p0.clientX, p0.clientY) || nodo;    // se volvió a pintar mientras oprimía
                    alAbrir(p0);
                }, 560);
            }, true);
            nodo.addEventListener('pointermove', ev => { if (t && Math.hypot(ev.clientX - p0.clientX, ev.clientY - p0.clientY) > 9) quitar(); }, true);
            ['pointerup', 'pointercancel'].forEach(q => nodo.addEventListener(q, quitar, true));
        },
    };
    window.addEventListener('blur', cerrar); window.addEventListener('resize', cerrar);
})();
