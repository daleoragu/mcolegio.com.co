// Presentación interactiva de una norma: los puntos aparecen uno a uno, «Complete la norma» con la cita textual,
// preguntas con puntaje, narración en voz alta (modo automático) y un cierre con el resultado.
(function () {
    const D = JSON.parse(document.getElementById('np-datos').textContent);
    const url = JSON.parse(document.getElementById('np-url').textContent);
    const queEl = document.getElementById('np-que'), que = queEl ? JSON.parse(queEl.textContent) : 'la norma';
    const externo = /^https?:/.test(url), leer = externo ? 'Abrir el documento oficial' : 'Leer el texto oficial';
    const esc = s => String(s || '').replace(/[&<>"]/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;'}[c]));
    const sin = s => s.normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
    const L = 'ABCD', escena = document.getElementById('np-escena');
    const ancla = a => '#art-' + String(a).replace(/[^0-9A-Za-z]+/g, '-');
    const mezclar = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

    // «Complete la norma»: en las citas cortas se oculta la palabra más larga y se dan otras de la misma norma.
    const palabras = t => (t.match(/[A-Za-zÁÉÍÓÚÑáéíóúñü]{7,}/g) || []);
    const todas = [...new Set(D.flatMap(d => d.cita ? palabras(d.cita) : []).map(w => w.toLowerCase()))];
    D.forEach(d => {
        if (d.tipo !== 'idea' || !d.cita || d.cita.length > 480) return;
        const ws = palabras(d.cita);
        if (!ws.length) return;
        const w = ws.reduce((a, b) => b.length > a.length ? b : a);
        const otras = mezclar(todas.filter(x => sin(x) !== sin(w))).slice(0, 3);
        if (otras.length < 3) return;
        d.cloze = {w, ops: mezclar([w.toLowerCase(), ...otras])};
    });
    D.push({tipo: 'final'});

    const puntaje = {bien: 0, total: D.filter(d => d.tipo === 'pregunta' || d.cloze).length, hechas: {}};
    let k = 0, paso = 0, voz = false;

    function citaHtml(d, conCloze) {
        if (!d.cita) return '';
        const ref = d.ref ? `<b>Así lo dice ${esc(que)} · <a href="${esc(d.href)}" target="_blank" rel="noopener">${esc(d.ref)}</a></b>`
            : `<b>Así lo dice ${esc(que)} · <a href="${url}${ancla(d.art)}" target="_blank" rel="noopener">Art. ${esc(d.art)}</a></b>`;
        if (conCloze && d.cloze && !puntaje.hechas[k]) {
            const i = d.cita.indexOf(d.cloze.w);
            return `<div class="np-cita" id="np-cita">${ref}«${esc(d.cita.slice(0, i))}<span class="np-hueco">?</span>${esc(d.cita.slice(i + d.cloze.w.length))}»
                <div class="np-cloze"><span><i class="fas fa-puzzle-piece me-1"></i>Complete la cita:</span>${d.cloze.ops.map(o => `<button type="button" data-w="${esc(o)}">${esc(o)}</button>`).join('')}</div></div>`;
        }
        return `<div class="np-cita">${ref}«${esc(d.cita)}»</div>`;
    }
    const pasos = d => d.tipo === 'idea' ? (d.p || []).length + (d.cita ? 1 : 0) : 0;

    function pintar() {
        const d = D[k];
        let h;
        if (d.tipo === 'portada') {
            h = `<div class="np-diapo np-portada"><h1><i class="fas fa-scale-balanced"></i>${esc(d.t)}</h1><p>${esc(d.p[0])}</p>
                <p style="font-size:.95rem;margin-top:1.5em;opacity:.8">Toque la diapositiva o use → para avanzar · <i class="fas fa-volume-high"></i> Narrar para verla sola</p></div>`;
        } else if (d.tipo === 'idea') {
            const n = (d.p || []).length;
            h = `<div class="np-diapo"><h1><i class="fas ${esc(d.i || 'fa-lightbulb')}"></i>${esc(d.t)}</h1>
                <ul>${(d.p || []).map((x, i) => `<li class="${i < paso ? '' : 'oculto'}">${esc(x)}</li>`).join('')}</ul>
                ${paso > n ? citaHtml(d, true) : ''}
                ${paso < pasos(d) ? '<div class="np-pista"><i class="fas fa-hand-pointer me-1"></i>Toque para ver el siguiente punto</div>' : ''}</div>`;
        } else if (d.tipo === 'pregunta') {
            h = `<div class="np-diapo"><h1><i class="fas fa-circle-question"></i>Póngase a prueba</h1><p class="np-q">${esc(d.q)}</p>
                <div class="np-opc">${d.o.map((o, i) => `<button type="button" data-i="${i}"><b>${L[i]}.</b><span>${esc(o)}</span></button>`).join('')}</div><div class="np-fb" id="np-fb"></div></div>`;
        } else {
            const pct = puntaje.total ? Math.round(puntaje.bien / puntaje.total * 100) : 0;
            // Deja el puntaje en el avance del concurso (la página de la unidad marca la presentación como hecha).
            const cl = document.getElementById('np-clave');
            if (cl && window.CDTiempo && !puntaje.enviado) { puntaje.enviado = true; window.CDTiempo.enviar({pres: JSON.parse(cl.textContent), pct}); }
            const estrellas = pct >= 90 ? 3 : pct >= 60 ? 2 : pct > 0 ? 1 : 0;
            h = `<div class="np-diapo np-final"><h1 style="justify-content:center"><i class="fas fa-flag-checkered"></i>¡Terminó!</h1>
                <div class="grande">${puntaje.bien} / ${puntaje.total}</div>
                <div style="font-size:1.8rem;color:#f59e0b">${'<i class="fas fa-star"></i>'.repeat(estrellas)}${'<i class="far fa-star"></i>'.repeat(3 - estrellas)}</div>
                <p class="mb-0">${pct >= 90 ? 'Domina este tema.' : pct >= 60 ? 'Va bien: repase las ideas donde dudó.' : (externo ? 'Vuelva a verla y lea en el documento oficial las páginas citadas.' : 'Vuelva a verla y lea el texto oficial de los artículos citados.')}</p>
                <div class="acc"><button type="button" id="np-repetir" class="sec"><i class="fas fa-rotate-left"></i> Repetir</button>
                <a href="${url}"${externo ? ' target="_blank" rel="noopener"' : ''}><i class="fas ${externo ? 'fa-file-pdf' : 'fa-scroll'}"></i> ${leer}</a></div></div>`;
        }
        escena.innerHTML = h;
        enlazar(d);
        document.getElementById('np-cont').textContent = `${k + 1} / ${D.length}`;
        document.getElementById('np-marcador').innerHTML = `<i class="fas fa-star me-1"></i>${puntaje.bien}/${puntaje.total}`;
        document.getElementById('np-puntos').innerHTML = D.map((x, i) => `<span class="${i === k ? 'act' : ''}" data-i="${i}" title="Diapositiva ${i + 1}"></span>`).join('');
    }

    function anotar(bien) {
        if (puntaje.hechas[k]) return;
        puntaje.hechas[k] = true;
        if (bien) puntaje.bien++;
        document.getElementById('np-marcador').innerHTML = `<i class="fas fa-star me-1"></i>${puntaje.bien}/${puntaje.total}`;
    }

    function enlazar(d) {
        escena.querySelectorAll('.np-opc button').forEach(b => b.addEventListener('click', e => {
            e.stopPropagation();
            const i = +b.dataset.i;
            escena.querySelectorAll('.np-opc button').forEach(x => { x.disabled = true; if (+x.dataset.i === d.r) x.classList.add('bien'); });
            if (i !== d.r) b.classList.add('mal');
            anotar(i === d.r);
            document.getElementById('np-fb').innerHTML = `<b>${i === d.r ? '¡Correcto!' : 'La respuesta es la ' + L[d.r] + '.'}</b> ${esc(d.e)}` + citaHtml(d, false);
            if (voz) decir((i === d.r ? 'Correcto. ' : 'La respuesta es la ' + L[d.r] + '. ') + d.e, () => setTimeout(() => voz && avanzar(), 1200));
        }));
        escena.querySelectorAll('.np-cloze button').forEach(b => b.addEventListener('click', e => {
            e.stopPropagation();
            const bien = sin(b.dataset.w) === sin(d.cloze.w);
            escena.querySelectorAll('.np-cloze button').forEach(x => { x.disabled = true; if (sin(x.dataset.w) === sin(d.cloze.w)) x.classList.add('bien'); });
            if (!bien) b.classList.add('mal');
            const hueco = escena.querySelector('.np-hueco');
            if (hueco) { hueco.textContent = d.cloze.w; hueco.style.color = bien ? '#16a34a' : '#dc2626'; }
            anotar(bien);
            if (voz) decir((bien ? 'Correcto: ' : 'La palabra era: ') + d.cloze.w, () => setTimeout(() => voz && avanzar(), 1200));
        }));
        const rep = document.getElementById('np-repetir');
        if (rep) rep.addEventListener('click', e => { e.stopPropagation(); puntaje.bien = 0; puntaje.hechas = {}; puntaje.enviado = false; ir(0); });
        escena.querySelectorAll('a').forEach(a => a.addEventListener('click', e => e.stopPropagation()));
    }

    function ir(n, completo) {
        k = Math.max(0, Math.min(D.length - 1, n));
        paso = completo ? pasos(D[k]) : 0;
        pintar();
        if (voz) narrar();
    }
    function avanzar() {
        const d = D[k];
        if (paso < pasos(d)) { paso++; pintar(); return true; }
        if (k < D.length - 1) { ir(k + 1); return true; }
        return false;
    }

    // --- Voz: lee el título y cada punto (mostrándolo) y pasa sola a la siguiente -------------------------------------
    const sintesis = window.speechSynthesis;
    let vozEs = null;
    function elegirVoz() {
        const vs = sintesis ? sintesis.getVoices() : [];
        vozEs = vs.find(v => /es[-_]CO/i.test(v.lang)) || vs.find(v => /es[-_](419|MX|US)/i.test(v.lang)) || vs.find(v => /^es/i.test(v.lang)) || null;
    }
    if (sintesis) { elegirVoz(); sintesis.onvoiceschanged = elegirVoz; }
    function decir(texto, luego) {
        if (!sintesis) { if (luego) luego(); return; }
        const u = new SpeechSynthesisUtterance(texto);
        u.lang = vozEs ? vozEs.lang : 'es-CO'; if (vozEs) u.voice = vozEs; u.rate = 1;
        u.onend = () => { if (voz && luego) luego(); };
        sintesis.speak(u);
    }
    function narrar() {
        if (!sintesis) return;
        sintesis.cancel();
        const d = D[k], mia = k;
        const sigue = () => setTimeout(() => { if (voz && k === mia) avanzar(); }, 900);
        if (d.tipo === 'portada') decir(`${d.t}. ${d.p[0]}.`, sigue);
        else if (d.tipo === 'idea') decir(d.t, () => narrarPaso());
        else if (d.tipo === 'pregunta') decir('Póngase a prueba. ' + d.q + ' ' + d.o.map((o, i) => `${L[i]}: ${o}.`).join(' '));
        else decir(`Terminó. Obtuvo ${puntaje.bien} de ${puntaje.total}.`);
    }
    function narrarPaso() {
        const d = D[k], mia = k;
        if (d.tipo !== 'idea') return;
        if (paso < (d.p || []).length) {
            paso++; pintar();
            decir(d.p[paso - 1], () => k === mia && narrarPaso());
        } else if (d.cita && paso === (d.p || []).length) {
            paso++; pintar();
            if (d.cloze) decir('Complete la cita: ¿qué palabra falta?');
            else decir('Así lo dice ' + que + ': ' + d.cita, () => setTimeout(() => voz && k === mia && ir(k + 1), 900));
        } else setTimeout(() => voz && k === mia && ir(k + 1), 900);
    }
    const bVoz = document.getElementById('np-voz');
    if (!sintesis) bVoz.style.display = 'none';
    bVoz.addEventListener('click', () => {
        voz = !voz;
        bVoz.classList.toggle('activa', voz);
        bVoz.querySelector('span').textContent = voz ? 'Detener' : 'Narrar';
        if (voz) narrar(); else sintesis.cancel();
    });

    // --- Navegación --------------------------------------------------------------------------------------------------
    document.getElementById('np-ant').onclick = () => ir(k - 1, true);
    document.getElementById('np-sig').onclick = () => avanzar();
    escena.addEventListener('click', e => { if (!e.target.closest('button,a')) avanzar(); });
    document.getElementById('np-puntos').onclick = e => { if (e.target.dataset.i) ir(+e.target.dataset.i, true); };
    document.addEventListener('keydown', e => {
        if (document.getElementById('np-dialogo').open) return;
        if (['ArrowRight', 'PageDown', ' ', 'Enter'].includes(e.key)) { e.preventDefault(); avanzar(); }
        if (['ArrowLeft', 'PageUp'].includes(e.key)) { e.preventDefault(); ir(k - 1, true); }
        const n = '1234'.indexOf(e.key);
        if (n >= 0 && D[k].tipo === 'pregunta') { const b = escena.querySelector(`.np-opc button[data-i="${n}"]`); if (b && !b.disabled) b.click(); }
    });
    let x0 = null;
    escena.addEventListener('touchstart', e => { x0 = e.touches[0].clientX; }, {passive: true});
    escena.addEventListener('touchend', e => {
        if (x0 === null) return;
        const dx = e.changedTouches[0].clientX - x0;
        if (Math.abs(dx) > 50) { e.preventDefault(); dx < 0 ? avanzar() : ir(k - 1, true); }
        x0 = null;
    });
    document.getElementById('np-pantalla').onclick = () => document.fullscreenElement ? document.exitFullscreen()
        : document.documentElement.requestFullscreen && document.documentElement.requestFullscreen();
    const dlg = document.getElementById('np-dialogo');
    document.getElementById('np-copiar').onclick = () => { voz = false; if (sintesis) sintesis.cancel(); dlg.showModal(); };
    document.getElementById('np-cancelar').onclick = () => dlg.close();
    pintar();
})();
