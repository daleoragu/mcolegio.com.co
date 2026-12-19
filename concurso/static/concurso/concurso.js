// Concurso docente: práctica por componentes, simulacro con tiempo, repaso espaciado de lo fallado y estadísticas.
(function () {
    'use strict';
    const raiz = document.getElementById('cd');
    if (!raiz) return;
    const $ = s => raiz.querySelector(s);
    const esc = t => String(t == null ? '' : t).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
    const texto = t => esc(t).replace(/\n/g, '<br>');
    const HOY = raiz.dataset.hoy;
    const RUTAS = JSON.parse(document.getElementById('cd-rutas-datos').textContent);
    const GUIAS = JSON.parse((document.getElementById('cd-guias') || {}).textContent || '{}');
    const guiaDe = q => q && q.t ? GUIAS[q.c + '|' + q.t] : null;
    const prog = JSON.parse(document.getElementById('cd-progreso').textContent || '{}');
    prog.p = prog.p || {}; prog.sim = prog.sim || []; prog.dias = prog.dias || {};
    const DIAS_CAJA = [0, 1, 3, 7, 15, 30];   // repaso espaciado: días hasta volver a ver la pregunta según su caja
    let ruta = prog.ruta && RUTAS.some(r => r.id === prog.ruta) ? prog.ruta : RUTAS[0].id;
    const banco = {};   // ruta -> preguntas
    let prueba = null;  // {modo, items:[{q, orden, resp}], idx, hasta, inicio, comp}

    const sumarDias = (f, n) => { const d = new Date(f + 'T12:00:00'); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10); };
    const nombreComp = c => { for (const r of RUTAS) for (const x of r.componentes) if (x.id === c) return x.nombre; return c; };
    const rutaAct = () => RUTAS.find(r => r.id === ruta);
    let guardando = null;
    function guardar() {
        clearTimeout(guardando);
        guardando = setTimeout(() => {
            fetch(raiz.dataset.guardar, {method: 'POST', headers: {'Content-Type': 'application/json', 'X-CSRFToken': raiz.querySelector('[name=csrfmiddlewaretoken]').value}, body: JSON.stringify(prog)}).catch(() => {});
        }, 600);
    }
    async function cargar(r) {
        if (banco[r]) return banco[r];
        const res = await fetch(raiz.dataset.preguntas.replace('RUTA', r));
        banco[r] = (await res.json()).preguntas;
        return banco[r];
    }
    const mezclar = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };

    // --- Panel de inicio ---------------------------------------------------------------------------------------------
    function estad(qs) {
        const porComp = {};
        let vistas = 0, bien = 0, intentos = 0, repasar = 0;
        for (const q of qs) {
            const s = prog.p[q.id], c = porComp[q.c] = porComp[q.c] || {total: 0, vistas: 0, a: 0, i: 0};
            c.total++;
            if (!s || !s.i) continue;
            c.vistas++; c.a += s.a; c.i += s.i; vistas++; bien += s.a; intentos += s.i;
            if (s.c < 5 && s.n && s.n <= HOY && s.a < s.i) repasar++;
        }
        return {porComp, vistas, pct: intentos ? Math.round(bien / intentos * 100) : null, repasar};
    }
    function racha() {
        let n = 0, f = HOY;
        if (!prog.dias[f]) f = sumarDias(f, -1);
        while (prog.dias[f]) { n++; f = sumarDias(f, -1); }
        return n;
    }
    async function pintarPanel() {
        raiz.querySelectorAll('.cd-ruta').forEach(b => { b.classList.toggle('activa', b.dataset.ruta === ruta); b.setAttribute('aria-selected', b.dataset.ruta === ruta); });
        $('#cd-comps').innerHTML = '<div class="text-muted small"><i class="fas fa-spinner fa-spin me-1"></i>Cargando preguntas…</div>';
        const qs = await cargar(ruta), e = estad(qs), r = rutaAct();
        const sims = prog.sim.filter(s => s.r === ruta), ult = sims[sims.length - 1];
        $('#cd-tarjetas').innerHTML = [
            [e.vistas + '<small> / ' + qs.length + '</small>', 'preguntas practicadas'],
            [e.pct === null ? '—' : e.pct + '<small>%</small>', 'de aciertos al practicar'],
            [ult ? Math.round(ult.a / ult.n * 100) + '<small>%</small>' : '—', 'en el último simulacro'],
            [racha() + '<small> días</small>', 'seguidos estudiando'],
        ].map(([c, t]) => `<div class="cd-tarjeta"><div class="cifra">${c}</div><div class="txt">${t}</div></div>`).join('');
        $('#cd-btn-repaso').innerHTML = `<i class="fas fa-rotate me-1"></i>Repasar falladas${e.repasar ? ` <span class="badge text-bg-light">${e.repasar}</span>` : ''}`;
        $('#cd-btn-repaso').disabled = !e.repasar;
        $('#cd-comps').innerHTML = r.componentes.map(c => {
            const x = e.porComp[c.id] || {total: 0, vistas: 0, a: 0, i: 0};
            const pct = x.i ? Math.round(x.a / x.i * 100) : null;
            const nivel = pct === null ? '' : pct >= 80 ? 'bien' : pct >= 60 ? 'medio' : 'bajo';
            const temas = [...new Set(qs.filter(q => q.c === c.id && q.t).map(q => q.t))];
            return `<div class="cd-comp ${nivel}">
                <div class="d-flex align-items-start gap-2"><div class="flex-grow-1"><b>${esc(c.nombre)}</b>
                  <div class="small text-muted">${x.total} preguntas · practicadas ${x.vistas}${pct === null ? '' : ` · ${pct}% de aciertos`}</div></div>
                  <button class="btn btn-sm btn-outline-primary" data-accion="comp" data-comp="${c.id}" ${x.total ? '' : 'disabled'}>Practicar</button></div>
                <div class="cd-barra"><span style="width:${x.total ? Math.round(x.vistas / x.total * 100) : 0}%"></span></div>
                ${temas.length ? `<div class="cd-temas">${temas.map(t => `<button data-accion="tema" data-comp="${c.id}" data-tema="${esc(t)}">${esc(t)}</button>${GUIAS[c.id + '|' + t] ? `<a class="cd-tema-guia" href="${GUIAS[c.id + '|' + t]}" title="Guía de ${esc(t)}" aria-label="Guía de ${esc(t)}"><i class="fas fa-book-open"></i></a>` : ''}`).join('')}</div>` : ''}
              </div>`;
        }).join('');
        $('#cd-historial').innerHTML = sims.length ? `<table class="table table-sm cd-hist"><thead><tr><th>Fecha</th><th>Resultado</th><th>Tiempo</th><th>Por componente</th></tr></thead><tbody>${sims.slice(-8).reverse().map(s =>
            `<tr><td>${s.f.split('-').reverse().join('/')}</td><td><b>${s.a}/${s.n}</b> (${Math.round(s.a / s.n * 100)}%)</td><td>${Math.round(s.s / 60)} min</td><td>${Object.entries(s.comp).map(([c, [a, n]]) => `<span class="cd-chip" title="${esc(nombreComp(c))}">${esc(nombreComp(c).replace('Competencias básicas: ', ''))} ${Math.round(a / n * 100)}%</span>`).join(' ')}</td></tr>`).join('')}</tbody></table>`
            : '<div class="text-muted">Todavía no ha hecho simulacros en esta ruta.</div>';
    }

    // --- Prueba (práctica, repaso o simulacro) -----------------------------------------------------------------------
    function empezar(modo, qs, opc = {}) {
        if (!qs.length) return;
        prueba = {modo, idx: 0, inicio: Date.now(), hasta: opc.seg ? Date.now() + opc.seg * 1000 * qs.length : 0, titulo: opc.titulo || '',
            items: qs.map(q => ({q, orden: mezclar([0, 1, 2, 3]), resp: null}))};
        $('#cd-panel').classList.add('d-none'); $('#cd-prueba').classList.remove('d-none');
        if (prueba.hasta) prueba.reloj = setInterval(() => { if (Date.now() >= prueba.hasta) terminar(); else pintarReloj(); }, 1000);
        pintarPrueba(); raiz.scrollIntoView({behavior: 'smooth', block: 'start'});
    }
    const fmt = ms => { const s = Math.max(0, Math.round(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
    function pintarReloj() { const r = $('#cd-reloj'); if (r && prueba) { const q = prueba.hasta - Date.now(); r.textContent = fmt(q); r.classList.toggle('poco', q < 300000); } }
    function pintarPrueba() {
        const P = prueba, it = P.items[P.idx], q = it.q, sim = P.modo === 'simulacro';
        const resp = it.resp !== null, letras = 'ABCD';
        const opciones = it.orden.map((o, i) => {
            let cl = '';
            if (sim) cl = it.resp === o ? 'elegida' : '';
            else if (resp) cl = o === q.k ? 'correcta' : it.resp === o ? 'mal' : 'apagada';
            return `<button class="cd-op ${cl}" data-op="${o}" ${!sim && resp ? 'disabled' : ''}><span class="l">${letras[i]}</span><span>${texto(q.o[o])}</span></button>`;
        }).join('');
        const respondidas = P.items.filter(x => x.resp !== null).length;
        const fb = !sim && resp ? `<div class="cd-fb ${it.resp === q.k ? 'bien' : 'mal'}"><b>${it.resp === q.k ? '<i class="fas fa-check me-1"></i>¡Correcto!' : `<i class="fas fa-xmark me-1"></i>La respuesta es la ${letras[it.orden.indexOf(q.k)]}.`}</b>${q.ex ? `<div class="mt-1">${texto(q.ex)}</div>` : ''}${guiaDe(q) ? `<a class="cd-fb-guia" href="${guiaDe(q)}" target="_blank" rel="noopener"><i class="fas fa-book-open me-1"></i>Estudiar la guía de ${esc(q.t)}</a>` : ''}</div>` : '';
        $('#cd-prueba').innerHTML = `<div class="cd-barra-prueba">
            <button class="btn btn-sm btn-outline-secondary" data-accion="salir"><i class="fas fa-arrow-left me-1"></i>Salir</button>
            <span class="flex-grow-1 small fw-semibold">${esc(P.titulo)} · Pregunta ${P.idx + 1} de ${P.items.length}</span>
            ${P.hasta ? '<span class="cd-reloj" id="cd-reloj"></span>' : ''}
            ${sim ? `<button class="btn btn-sm btn-success" data-accion="terminar">Terminar (${respondidas}/${P.items.length})</button>` : ''}</div>
          <div class="cd-progreso"><span style="width:${Math.round((sim ? respondidas : P.idx + (resp ? 1 : 0)) / P.items.length * 100)}%"></span></div>
          <div class="cd-preg">
            <div class="cd-etq">${esc(nombreComp(q.c))}${q.t ? ' · ' + esc(q.t) : ''} · ${['', 'fácil', 'media', 'difícil'][q.d] || ''}</div>
            ${q.x ? `<div class="cd-contexto">${texto(q.x)}</div>` : ''}
            <div class="cd-enunciado">${texto(q.e)}</div>
            <div class="cd-ops">${opciones}</div>${fb}
            <div class="cd-nav">
              <button class="btn btn-outline-secondary" data-accion="ant" ${P.idx ? '' : 'disabled'}><i class="fas fa-chevron-left"></i></button>
              ${P.idx < P.items.length - 1 ? `<button class="btn btn-primary" data-accion="sig" ${!sim && !resp ? 'disabled' : ''}>Siguiente <i class="fas fa-chevron-right ms-1"></i></button>`
                : `<button class="btn btn-success" data-accion="terminar" ${!sim && !resp ? 'disabled' : ''}>Ver resultados</button>`}
            </div>
            ${sim ? `<div class="cd-mapa">${P.items.map((x, i) => `<button data-ir="${i}" class="${x.resp !== null ? 'hecha' : ''} ${i === P.idx ? 'actual' : ''}">${i + 1}</button>`).join('')}</div>` : ''}
          </div>`;
        pintarReloj();
    }
    function anotar(q, bien) {
        const s = prog.p[q.id] = prog.p[q.id] || {c: 0, n: '', a: 0, i: 0};
        s.i++; if (bien) s.a++;
        s.c = bien ? Math.min(5, s.c + 1) : 0;
        s.n = sumarDias(HOY, bien ? DIAS_CAJA[s.c] || 30 : 1);
        prog.dias[HOY] = (prog.dias[HOY] || 0) + 1;
    }
    function responder(o) {
        const it = prueba.items[prueba.idx];
        if (prueba.modo === 'simulacro') { it.resp = o; pintarPrueba(); return; }
        if (it.resp !== null) return;
        it.resp = o; anotar(it.q, o === it.q.k); guardar(); pintarPrueba();
    }
    function terminar() {
        const P = prueba; if (!P) return;
        clearInterval(P.reloj);
        const sim = P.modo === 'simulacro';
        const sinResp = P.items.filter(x => x.resp === null).length;
        if (sim && sinResp && (!P.hasta || Date.now() < P.hasta - 500)) {
            if (!confirm(`Le faltan ${sinResp} preguntas por responder. ¿Terminar de todos modos?`)) { if (P.hasta) P.reloj = setInterval(() => { if (Date.now() >= P.hasta) terminar(); else pintarReloj(); }, 1000); return; }
        }
        const comp = {};
        let bien = 0;
        for (const it of P.items) {
            const ok = it.resp === it.q.k;
            if (ok) bien++;
            const c = comp[it.q.c] = comp[it.q.c] || [0, 0]; c[1]++; if (ok) c[0]++;
            if (sim && it.resp !== null) anotar(it.q, ok);
        }
        const seg = Math.round((Date.now() - P.inicio) / 1000);
        if (sim) { prog.sim.push({f: HOY, r: ruta, n: P.items.length, a: bien, s: seg, comp}); prog.sim = prog.sim.slice(-60); }
        guardar();
        const pct = Math.round(bien / P.items.length * 100);
        const malas = P.items.filter(x => x.resp !== x.q.k);
        const letras = 'ABCD';
        const debil = Object.entries(comp).filter(([, [a, n]]) => n >= 3).sort((x, y) => x[1][0] / x[1][1] - y[1][0] / y[1][1])[0];
        $('#cd-prueba').innerHTML = `<div class="cd-resultado">
            <div class="cd-res-cifra ${pct >= 80 ? 'bien' : pct >= 60 ? 'medio' : 'bajo'}">${pct}%</div>
            <div class="fw-bold">${bien} de ${P.items.length} correctas${sim ? ` · ${Math.round(seg / 60)} min` : ''}</div>
            ${debil && debil[1][0] / debil[1][1] < 0.8 ? `<div class="small mt-1">Para reforzar: <b>${esc(nombreComp(debil[0]))}</b> (${Math.round(debil[1][0] / debil[1][1] * 100)}%).</div>` : ''}
            <table class="table table-sm mt-2 cd-res-tabla"><tbody>${Object.entries(comp).map(([c, [a, n]]) => `<tr><td>${esc(nombreComp(c))}</td><td class="text-end"><b>${a}/${n}</b></td><td style="width:40%"><div class="cd-barra"><span style="width:${Math.round(a / n * 100)}%"></span></div></td></tr>`).join('')}</tbody></table>
            <div class="d-flex flex-wrap gap-2 justify-content-center"><button class="btn btn-primary" data-accion="volver"><i class="fas fa-house me-1"></i>Volver al inicio</button>
              ${malas.length ? `<button class="btn btn-warning" data-accion="rehacer"><i class="fas fa-rotate me-1"></i>Practicar las ${malas.length} que fallé</button>` : ''}</div>
          </div>
          ${malas.length ? `<h3 class="h6 fw-bold mt-3">Revise las que falló</h3>${malas.map(it => `<div class="cd-revisa">
              ${it.q.x ? `<div class="cd-contexto small">${texto(it.q.x)}</div>` : ''}<div class="fw-semibold">${texto(it.q.e)}</div>
              <div class="small mt-1">${it.resp === null ? '<span class="text-muted">Sin responder.</span>' : `<span class="text-danger"><i class="fas fa-xmark me-1"></i>Usted: ${texto(it.q.o[it.resp])}</span>`}<br><span class="text-success"><i class="fas fa-check me-1"></i>Correcta: ${texto(it.q.o[it.q.k])}</span></div>
              ${it.q.ex ? `<div class="small text-muted mt-1">${texto(it.q.ex)}</div>` : ''}${guiaDe(it.q) ? `<a class="small" href="${guiaDe(it.q)}" target="_blank" rel="noopener"><i class="fas fa-book-open me-1"></i>Guía: ${esc(it.q.t)}</a>` : ''}</div>`).join('')}` : ''}`;
        prueba = {modo: 'fin', malas: malas.map(x => x.q)};
    }
    function salir() {
        if (prueba && prueba.reloj) clearInterval(prueba.reloj);
        if (prueba && prueba.modo === 'simulacro' && !confirm('¿Salir del simulacro? No se guardará.')) return;
        prueba = null;
        $('#cd-prueba').classList.add('d-none'); $('#cd-panel').classList.remove('d-none');
        pintarPanel();
    }

    raiz.addEventListener('click', async e => {
        const r = e.target.closest('[data-ruta]');
        if (r) { ruta = r.dataset.ruta; prog.ruta = ruta; guardar(); return pintarPanel(); }
        const op = e.target.closest('[data-op]');
        if (op && prueba && prueba.items) return responder(+op.dataset.op);
        const ir = e.target.closest('[data-ir]');
        if (ir && prueba && prueba.items) { prueba.idx = +ir.dataset.ir; return pintarPrueba(); }
        const b = e.target.closest('[data-accion]');
        if (!b) return;
        const a = b.dataset.accion, qs = banco[ruta] || await cargar(ruta);
        // Se prefieren las que aún no ha visto o que falló; luego las demás.
        const priorizar = l => mezclar(l).sort((x, y) => { const sx = prog.p[x.id], sy = prog.p[y.id]; return (sx ? sx.a / sx.i + 1 : 0) - (sy ? sy.a / sy.i + 1 : 0); });
        if (a === 'mixta') empezar('practica', priorizar(qs).slice(0, 10), {titulo: 'Práctica rápida'});
        else if (a === 'comp') empezar('practica', priorizar(qs.filter(q => q.c === b.dataset.comp)).slice(0, 10), {titulo: nombreComp(b.dataset.comp)});
        else if (a === 'tema') empezar('practica', priorizar(qs.filter(q => q.c === b.dataset.comp && q.t === b.dataset.tema)).slice(0, 10), {titulo: b.dataset.tema});
        else if (a === 'repaso') empezar('practica', mezclar(qs.filter(q => { const s = prog.p[q.id]; return s && s.c < 5 && s.n && s.n <= HOY && s.a < s.i; })).slice(0, 20), {titulo: 'Repaso de falladas'});
        else if (a === 'simulacro') {
            const n = +$('#cd-sim-n').value || qs.length, t = +$('#cd-sim-t').value;
            // Simulacro equilibrado: preguntas de todos los componentes en proporción a lo que hay en el banco.
            const porC = {}; mezclar(qs).forEach(q => (porC[q.c] = porC[q.c] || []).push(q));
            const sel = [], cs = Object.keys(porC);
            while (sel.length < Math.min(n, qs.length)) for (const c of cs) { if (porC[c].length && sel.length < n) sel.push(porC[c].shift()); }
            empezar('simulacro', mezclar(sel), {seg: t, titulo: 'Simulacro'});
        }
        else if (a === 'sig') { prueba.idx++; pintarPrueba(); }
        else if (a === 'ant') { prueba.idx--; pintarPrueba(); }
        else if (a === 'terminar') terminar();
        else if (a === 'salir' || a === 'volver') salir();
        else if (a === 'rehacer' && prueba && prueba.malas) empezar('practica', mezclar(prueba.malas), {titulo: 'Las que falló'});
    });
    document.addEventListener('keydown', e => {
        if (!prueba || !prueba.items || /input|select|textarea/i.test(e.target.tagName)) return;
        const n = 'abcd'.indexOf(e.key.toLowerCase());
        if (n >= 0) { const b = raiz.querySelectorAll('.cd-op')[n]; if (b && !b.disabled) b.click(); }
        else if (e.key === 'Enter' || e.key === 'ArrowRight') { const b = raiz.querySelector('[data-accion="sig"]:not([disabled]),.cd-nav [data-accion="terminar"]:not([disabled])'); if (b) b.click(); }
    });
    // Desde una guía: ?practicar=<componente>&tema=<tema> abre la práctica de ese tema.
    const pedido = new URLSearchParams(location.search);
    if (pedido.get('practicar')) {
        (async () => {
            const comp = pedido.get('practicar'), tema = pedido.get('tema') || '';
            let r = RUTAS.find(x => x.id === ruta && x.componentes.some(c => c.id === comp)) || RUTAS.find(x => x.componentes.some(c => c.id === comp));
            if (r && r.id !== ruta) { ruta = r.id; prog.ruta = ruta; }
            await pintarPanel();
            const qs = await cargar(ruta), sel = qs.filter(q => q.c === comp && (!tema || q.t === tema));
            history.replaceState(null, '', location.pathname);
            if (sel.length) empezar('practica', mezclar(sel).slice(0, 10), {titulo: tema || nombreComp(comp)});
        })();
    } else pintarPanel();
})();
