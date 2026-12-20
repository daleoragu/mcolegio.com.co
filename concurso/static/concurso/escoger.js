// «Escoja qué capacitación quiere tomar»: pestañas por cargo, buscador por cargo o área y selectores que se envían
// solos. Sin JavaScript todo queda visible y los enlaces funcionan igual.
(function () {
    'use strict';
    const sinTildes = s => (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

    document.querySelectorAll('[data-escoger]').forEach(caja => {
        const tabs = [...caja.querySelectorAll('[data-esc-cargo]')];
        const paneles = [...caja.querySelectorAll('[data-esc-panel]')];
        const buscar = caja.querySelector('[data-esc-buscar]');
        const nada = caja.querySelector('[data-esc-nada]');
        const enPagina = !caja.closest('#cd');   // en /concurso/capacitaciones/ la pestaña queda en la dirección (#aula)
        function elegir(id, foco) {
            tabs.forEach(t => { const si = t.dataset.escCargo === id; t.setAttribute('aria-selected', String(si)); t.classList.toggle('activa', si); t.tabIndex = si ? 0 : -1; });
            paneles.forEach(p => { p.hidden = p.dataset.escPanel !== id; });
            if (foco) { const t = tabs.find(x => x.dataset.escCargo === id); if (t) t.focus(); }
            if (enPagina && history.replaceState) history.replaceState(null, '', '#' + id);
        }
        // Pestaña inicial: la de la dirección (#directivos), la de la capacitación que está tomando o la primera.
        const hash = location.hash.slice(1);
        const delActual = caja.dataset.actual && paneles.find(p => p.querySelector(`[data-ruta="${caja.dataset.actual}"]`));
        const ini = tabs.some(t => t.dataset.escCargo === hash) ? hash : (delActual ? delActual.dataset.escPanel : (tabs[0] && tabs[0].dataset.escCargo));
        if (ini) elegir(ini, false);
        caja.classList.add('con-js');

        caja.addEventListener('click', e => {
            const t = e.target.closest('[data-esc-cargo]');
            if (!t) return;
            if (buscar && buscar.value) { buscar.value = ''; filtrar(); }
            elegir(t.dataset.escCargo, false);
            const p = caja.querySelector(`[data-esc-panel="${t.dataset.escCargo}"]`);
            if (p && window.innerWidth < 768) p.scrollIntoView({behavior: 'smooth', block: 'start'});
        });
        caja.addEventListener('keydown', e => {
            const t = e.target.closest('[data-esc-cargo]');
            if (!t || !['ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Home', 'End'].includes(e.key)) return;
            e.preventDefault();
            let i = tabs.indexOf(t);
            if (e.key === 'Home') i = 0; else if (e.key === 'End') i = tabs.length - 1;
            else i = (i + (e.key === 'ArrowLeft' || e.key === 'ArrowUp' ? -1 : 1) + tabs.length) % tabs.length;
            elegir(tabs[i].dataset.escCargo, true);
        });

        // Buscador: muestra lo que coincide en todos los cargos a la vez.
        function filtrar() {
            const q = sinTildes(buscar.value).trim().split(/\s+/).filter(Boolean);
            caja.classList.toggle('buscando', q.length > 0);
            let total = 0;
            paneles.forEach(p => {
                let enPanel = 0;
                p.querySelectorAll('[data-esc-sub]').forEach(s => {
                    let enSub = 0;
                    s.querySelectorAll('[data-esc-item]').forEach(it => {
                        const texto = sinTildes(it.dataset.buscar);
                        const si = !q.length || q.every(w => texto.includes(w));
                        it.hidden = !si; if (si) enSub++;
                    });
                    s.hidden = q.length > 0 && !enSub; enPanel += enSub;
                });
                if (q.length) p.hidden = !enPanel;
                total += enPanel;
            });
            if (!q.length) { const a = tabs.find(t => t.getAttribute('aria-selected') === 'true'); if (a) elegir(a.dataset.escCargo, false); }
            if (nada) nada.hidden = !q.length || total > 0;
        }
        if (buscar) buscar.addEventListener('input', filtrar);
    });

    // Selectores de capacitación en guías, documentos y normas: al cambiar, se abre la escogida.
    document.querySelectorAll('form[data-auto-enviar] select').forEach(s => s.addEventListener('change', () => s.form.submit()));
})();
