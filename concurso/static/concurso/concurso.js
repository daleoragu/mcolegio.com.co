// Concurso docente: práctica por componentes, simulacro con tiempo, repaso espaciado de lo fallado y estadísticas.
(function () {
    'use strict';
    const raiz = document.getElementById('cd');
    if (!raiz) return;
    const $ = s => raiz.querySelector(s);
    const esc = t => String(t == null ? '' : t).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
    // Texto con saltos de línea; las líneas que empiezan con «|» se dibujan como tabla (la fila «|---|» separa el encabezado).
    const texto = t => {
        const lin = String(t || '').split('\n'), out = [];
        for (let i = 0; i < lin.length; i++) {
            if (!/^\s*\|/.test(lin[i])) { out.push(esc(lin[i]) + (i < lin.length - 1 ? '<br>' : '')); continue; }
            const filas = [];
            while (i < lin.length && /^\s*\|/.test(lin[i])) filas.push(lin[i++]);
            i--;
            const celdas = f => f.trim().replace(/^\||\|$/g, '').split('|').map(c => esc(c.trim()));
            const sep = filas.length > 1 && /^[\s|:-]+$/.test(filas[1]);
            const cab = sep ? '<thead><tr>' + celdas(filas[0]).map(c => `<th>${c}</th>`).join('') + '</tr></thead>' : '';
            const cuerpo = (sep ? filas.slice(2) : filas).map(f => '<tr>' + celdas(f).map(c => `<td>${c}</td>`).join('') + '</tr>').join('');
            out.push(`<table class="table table-sm table-bordered w-auto my-2 cd-ctx-tabla">${cab}<tbody>${cuerpo}</tbody></table>`);
        }
        return out.join('').replace(/(<br>)+(<table)/g, '$2');
    };
    const HOY = raiz.dataset.hoy;
    // Dibujos de mcolegio: k = por su clave, u = de cada unidad, r = de cada capacitación. Son adornos (alt vacío).
    const DIB = JSON.parse((document.getElementById('cd-dibujos') || {}).textContent || 'null') || {k: {}, u: {}, r: {}};
    const img = (u, px, cl) => u ? `<img class="dib flex-shrink-0 ${cl || ''}" src="${esc(u)}" alt="" width="${px}" height="${px}" decoding="async">` : '';
    const dib = (k, px, cl) => img(DIB.k[k], px, cl);
    // Lo que se aprende en cada paso o en cada pestaña del material, con su dibujo (lo demás conserva su ícono).
    const DIB_IC = {'fa-person-chalkboard': 'pro-diapositivas', 'fa-atom': 'pro-orbita', 'fa-book-open': 'cap-guias', 'fa-play': 'cap-video',
        'fa-bolt': 'pru-reto', 'fa-scale-balanced': 'cap-normativa', 'fa-landmark': 'esc-colegio', 'fa-folder-open': 'con-carpeta'};
    const icono = (ic, px) => dib(DIB_IC[ic], px) || `<i class="fas ${ic}"></i>`;
    const RUTAS = JSON.parse(document.getElementById('cd-rutas-datos').textContent);
    const GUIAS = JSON.parse((document.getElementById('cd-guias') || {}).textContent || '{}');
    const NORMAS_U = JSON.parse((document.getElementById('cd-normas-unidad') || {}).textContent || '{}');
    const MEN_U = JSON.parse((document.getElementById('cd-men-unidad') || {}).textContent || '{}');
    const LEC = JSON.parse((document.getElementById('cd-lecciones') || {}).textContent || 'null') || {tema: {}, unidad: {}, fichas: {}};
    const MAT = JSON.parse((document.getElementById('cd-material-datos') || {}).textContent || 'null') || {guias: {}, docs: []};
    const guiaDe = q => q && q.t && GUIAS[q.c + '|' + q.t] ? GUIAS[q.c + '|' + q.t].u : null;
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

    // --- Dominio por tema (como Khan Academy) ------------------------------------------------------------------------
    // Cada reto del tema deja su porcentaje en prog.t["comp|tema"].h (últimos 6). El nivel sale de los dos últimos.
    const NIVELES = [
        {id: 'n0', nombre: 'Sin empezar', icono: 'fa-circle'},
        {id: 'n1', nombre: 'Intentado', icono: 'fa-circle-half-stroke'},
        {id: 'n2', nombre: 'Familiar', icono: 'fa-star-half-stroke'},
        {id: 'n3', nombre: 'Competente', icono: 'fa-star'},
        {id: 'n4', nombre: 'Dominado', icono: 'fa-crown'},
    ];
    const PUNTOS = [0, 0, 50, 80, 100];
    prog.t = prog.t || {}; prog.seg = prog.seg || {}; prog.v = prog.v || {};
    prog.meta = prog.meta || 20;
    prog.g = prog.g || {}; prog.x = prog.x || {}; prog.pr = prog.pr || {}; prog.u = prog.u || {};
    function nivel(k) {
        const h = (prog.t[k] || {}).h || [];
        if (!h.length) return 0;
        const u = h[h.length - 1], a = h[h.length - 2];
        if (u >= 90 && a >= 80) return 4;
        return u >= 80 ? 3 : u >= 70 ? 2 : 1;
    }
    function anotarTema(k, pct) {
        const t = prog.t[k] = prog.t[k] || {h: [], f: ''};
        t.h = t.h.concat([Math.round(pct)]).slice(-6); t.f = HOY;
    }
    const temasDe = r => { const l = []; for (const c of r.componentes) for (const t of c.temas || []) l.push({c: c.id, t, k: c.id + '|' + t}); return l; };
    function dominio(r) {
        const ts = temasDe(r), cuenta = [0, 0, 0, 0, 0];
        let pts = 0;
        for (const x of ts) { const n = nivel(x.k); cuenta[n]++; pts += PUNTOS[n]; }
        return {ts, cuenta, pct: ts.length ? Math.round(pts / ts.length) : 0};
    }

    // --- Tiempo de estudio, meta diaria y racha ------------------------------------------------------------------------
    const CONSEJOS = [
        'Estudie poco pero todos los días: 20 minutos diarios rinden más que 3 horas el domingo.',
        'Primero la guía, después el video y al final el reto. Si falla, vuelva a la guía antes de repetir.',
        'Lea la pregunta completa antes de mirar las opciones: muchas veces la clave está en el contexto.',
        'En las preguntas de situación, busque la respuesta que dialoga, documenta y sigue el debido proceso.',
        'Descarte primero las opciones extremas («siempre», «nunca», «sancionar de inmediato»).',
        'Haga un simulacro con tiempo cada semana: así entrena el ritmo de la prueba real.',
        'Repase las preguntas falladas el día que toca: el repaso espaciado fija lo aprendido.',
        'La prueba de aptitudes es eliminatoria: no deje para el final lectura crítica ni razonamiento cuantitativo.',
        'Explique en voz alta lo que acaba de estudiar, como si se lo enseñara a un colega.',
        'Duerma bien la semana de la prueba: el cansancio baja más puntos que un tema sin estudiar.',
        'Anote en una libreta los errores que más repite y léala antes de cada simulacro.',
        'Estudie con alguien: comparar por qué eligieron una opción ayuda a entender la lógica de la prueba.',
        'Revise la convocatoria y el calendario de la CNSC en la pestaña Documentos para no perder fechas.',
        'Cuando llegue a «Dominado», no se detenga: un reto de repaso cada semana mantiene el nivel.',
    ];
    let consejo = Math.floor(new Date(HOY + 'T12:00:00').getTime() / 86400000) % CONSEJOS.length;
    const segHoy = () => (prog.seg[HOY] || 0) + (window.CDTiempo ? window.CDTiempo.sesion() : 0);
    const minDia = f => Math.floor((f === HOY ? segHoy() : prog.seg[f] || 0) / 60);
    function racha() {
        const estudio = f => prog.dias[f] || (f === HOY ? segHoy() : prog.seg[f] || 0) >= 300;
        let n = 0, f = HOY;
        if (!estudio(f)) f = sumarDias(f, -1);
        while (estudio(f)) { n++; f = sumarDias(f, -1); }
        return n;
    }
    function pintarHoy() {
        const caja = $('#cd-hoy'); if (!caja) return;
        const meta = prog.meta, min = minDia(HOY), fr = Math.min(1, min / meta), R = 34, C = 2 * Math.PI * R;
        const dias = []; for (let i = 6; i >= 0; i--) dias.push(sumarDias(HOY, -i));
        const maxMin = Math.max(meta, ...dias.map(minDia));
        const nombres = ['D', 'L', 'M', 'X', 'J', 'V', 'S'];
        const semana = dias.reduce((s, f) => s + minDia(f), 0), r = racha();
        caja.innerHTML = `<div class="cd-anillo ${fr >= 1 ? 'listo' : ''}" title="${min} de ${meta} minutos hoy">
              <svg viewBox="0 0 80 80" aria-hidden="true"><circle cx="40" cy="40" r="${R}" class="fondo"/><circle cx="40" cy="40" r="${R}" class="avance" stroke-dasharray="${C}" stroke-dashoffset="${C * (1 - fr)}"/></svg>
              <div class="cd-anillo-txt"><b>${min}</b><small>de ${meta} min</small></div></div>
            <div class="cd-hoy-info">
              <div class="fw-bold">${fr >= 1 ? '<i class="fas fa-circle-check text-success me-1"></i>¡Cumplió la meta de hoy!' : 'Mi estudio de hoy'}</div>
              <div class="small text-muted">Meta diaria
                <select class="form-select form-select-sm d-inline-block w-auto py-0 ms-1" id="cd-meta" aria-label="Meta diaria en minutos">
                  ${[10, 15, 20, 30, 45, 60, 90, 120].map(m => `<option value="${m}" ${m === meta ? 'selected' : ''}>${m} min</option>`).join('')}</select></div>
              <div class="cd-hoy-datos"><span>${dib('pru-racha', 24, 'me-1')}<b>${r}</b> ${r === 1 ? 'día' : 'días'} de racha</span><span>${dib('pru-meta', 24, 'me-1')}<b>${semana}</b> min esta semana</span></div>
            </div>
            <div class="cd-semana" aria-label="Minutos de estudio de los últimos 7 días">${dias.map(f => {
                const m = minDia(f), h = Math.round(m / maxMin * 100);
                return `<div class="${f === HOY ? 'hoy' : ''} ${m >= meta ? 'meta' : ''}" title="${f.split('-').reverse().join('/')}: ${m} min"><span style="height:${Math.max(h, m ? 6 : 2)}%"></span><small>${nombres[new Date(f + 'T12:00:00').getDay()]}</small></div>`;
            }).join('')}<i class="cd-semana-meta" style="bottom:calc(${Math.round(meta / maxMin * 100)}% * .78 + 16px)"></i></div>
            <div class="cd-consejo"><i class="fas fa-lightbulb"></i><span>${esc(CONSEJOS[consejo])}</span>
              <button class="btn btn-link btn-sm p-0" data-accion="consejo" title="Otro consejo" aria-label="Otro consejo"><i class="fas fa-rotate"></i></button></div>`;
    }

    // --- Plan de cuestionarios progresivo ------------------------------------------------------------------------------
    // Plan sugerido: semanas 1 y 2, 10 preguntas diarias y 30 el día 6 (cuestionario largo con tiempo); el día 7 es de
    // descanso. Cada dos semanas las cantidades se multiplican por 1,5. Cada persona puede programar el suyo.
    prog.plan = prog.plan || {};
    const SUGERIDO = {base: 10, f: 1.5, cada: 2, dl: 6, xl: 3, des: 7, sl: 120, tope: 0};
    const conDef = pl => Object.assign({}, SUGERIDO, pl);
    const difDias = (a, b) => Math.round((new Date(b + 'T12:00:00') - new Date(a + 'T12:00:00')) / 86400000);
    const fechaCorta = f => f.split('-').reverse().slice(0, 2).join('/');
    const coma = v => String(v).replace('.', ',');
    function planDia(pl, fecha, max) {
        pl = conDef(pl);
        const d = difDias(pl.ini, fecha);
        if (d < 0) return null;
        const sem = Math.floor(d / 7), dia = d % 7 + 1, etapa = Math.floor(sem / pl.cada), m = Math.pow(pl.f, etapa);
        const descanso = dia === pl.des, largo = !descanso && dia === pl.dl;
        let n = descanso ? 0 : Math.round(pl.base * (largo ? pl.xl : 1) * m);
        if (pl.tope) n = Math.min(n, pl.tope);
        if (max) n = Math.min(n, max);
        return {d, sem: sem + 1, dia, etapa, n, largo, descanso};
    }
    function etapasPlan(pl, max) {
        pl = conDef(pl);
        const l = [], tope = x => Math.min(pl.tope || Infinity, max || Infinity, x);
        for (let e = 0; e < 6; e++) {
            const m = Math.pow(pl.f, e);
            l.push({e, desde: e * pl.cada + 1, hasta: (e + 1) * pl.cada, a: tope(Math.round(pl.base * m)), b: tope(Math.round(pl.base * pl.xl * m))});
            if (pl.f === 1) break;
        }
        return l;
    }
    const semanasTxt = e => e.desde === e.hasta ? `Semana ${e.desde}` : `Semanas ${e.desde} ${e.hasta - e.desde === 1 ? 'y' : 'a'} ${e.hasta}`;
    function resumenPlan(pl) {
        pl = conDef(pl);
        const et = etapasPlan(pl), e0 = et[0];
        return `${semanasTxt(e0)}: <b>${e0.a} preguntas</b> cada día${pl.dl ? ` y <b>${e0.b}</b> el día ${pl.dl}${pl.sl ? ' (con tiempo, como la prueba)' : ''}` : ''}.`
            + (pl.f > 1 ? ` Cada ${pl.cada === 1 ? 'semana' : pl.cada + ' semanas'} la cantidad se multiplica por <b>${coma(pl.f)}</b>${et[1] ? `: ${et[1].a}${pl.dl ? ' y ' + et[1].b : ''}` : ''}${et[2] ? `, luego ${et[2].a}${pl.dl ? ' y ' + et[2].b : ''}…` : '.'}` : ' La cantidad no cambia.')
            + (pl.des ? ` El día ${pl.des} es de descanso.` : '');
    }
    function rachaPlan(pl) {   // días de cuestionario cumplidos seguidos (el descanso no corta la racha)
        let n = 0, f = pl.h[HOY] ? HOY : sumarDias(HOY, -1);
        while (difDias(pl.ini, f) >= 0) {
            if (planDia(pl, f).descanso) { f = sumarDias(f, -1); continue; }
            if (!pl.h[f]) break;
            n++; f = sumarDias(f, -1);
        }
        return n;
    }
    // Nivel de complejidad (por módulo): sube solo con las preguntas distintas respondidas y el porcentaje de aciertos.
    // En «Experto» salen sobre todo preguntas cuyas opciones se parecen y cambia una palabra clave.
    prog.niv = prog.niv || {};
    const NIV_C = [
        {n: 1, nombre: 'Básico', maxD: 2, pref: [1, 2], frac: 0, acc: 0, txt: 'Preguntas fáciles y medias para conocer cada tema.'},
        {n: 2, nombre: 'Intermedio', maxD: 3, pref: [2, 3], frac: 0.12, acc: 60, txt: 'Entran las difíciles: situaciones con más datos.'},
        {n: 3, nombre: 'Avanzado', maxD: 4, pref: [3, 4], frac: 0.35, acc: 70, txt: 'Sobre todo difíciles y las primeras de experto.'},
        {n: 4, nombre: 'Experto', maxD: 4, pref: [4], frac: 0.65, acc: 75, txt: 'Opciones casi iguales: cambia un verbo, un plazo o un órgano. Comprensión al máximo.'},
    ];
    let nivelAct = NIV_C[0];
    function estadNivel(qs) {
        let vistas = 0, a = 0, i = 0;
        for (const q of qs) { const s = prog.p[q.id]; if (s && s.i) { vistas++; a += s.a; i += s.i; } }
        const acc = i ? Math.round(a / i * 100) : 0;
        const req = NIV_C.map(x => ({x, min: Math.round(x.frac * qs.length)}));
        let auto = NIV_C[0];
        for (const r of req) if (vistas >= r.min && acc >= r.acc) auto = r.x;
        const elegido = NIV_C.find(x => x.n === prog.niv[ruta]);
        return {vistas, acc, auto, act: elegido || auto, req, manual: !!elegido};
    }
    const rangoD = q => { const d = q.d || 2; return d > nivelAct.maxD ? 2 : nivelAct.pref.includes(d) ? 0 : 1; };
    const priorizarQs = l => mezclar(l).map(q => { const s = prog.p[q.id]; return {q, v: rangoD(q) + (s && s.i ? 1 + s.a / s.i : 0)}; })
        .sort((x, y) => x.v - y.v).map(x => x.q);
    function pintarNivel(qs) {
        const caja = $('#cd-nivelc'); if (!caja) return;
        const E = estadNivel(qs); nivelAct = E.act;
        const sig = E.req.find(r => r.x.n === E.auto.n + 1);
        const falta = sig ? Math.max(0, sig.min - E.vistas) : 0;
        caja.innerHTML = `<div class="d-flex flex-wrap align-items-center gap-2"><b class="small"><i class="fas fa-signal me-1"></i>Nivel de complejidad</b>
              <select class="form-select form-select-sm w-auto ms-auto" id="cd-nivel-sel" aria-label="Nivel de complejidad">
                <option value="0" ${E.manual ? '' : 'selected'}>Automático (va en ${E.auto.nombre})</option>
                ${NIV_C.map(x => `<option value="${x.n}" ${E.manual && E.act.n === x.n ? 'selected' : ''}>${x.nombre}</option>`).join('')}</select></div>
            <div class="cd-nivelc-pasos">${NIV_C.map(x => `<div class="${x.n < E.act.n ? 'pasado' : x.n === E.act.n ? 'actual' : ''}" title="${esc(x.txt)}"><span>${x.n}</span><b>${x.nombre}</b></div>`).join('')}</div>
            <div class="small text-muted">${esc(E.act.txt)} ${sig && !E.manual ? `Para subir a <b>${sig.x.nombre}</b>: ${falta ? `responda ${falta} preguntas distintas más` : 'ya tiene las preguntas'}${E.acc < sig.x.acc ? `${falta ? ' y' : ''} llegue a ${sig.x.acc}% de aciertos (va en ${E.acc}%)` : ''}.` : ''}</div>`;
    }
    function seleccionPlan(qs, n) {
        // Hasta un 30 % son repasos que tocan hoy; el resto, equilibrado entre componentes y primero lo no visto o fallado.
        n = Math.min(n, qs.length);
        const toca = mezclar(qs.filter(q => { const s = prog.p[q.id]; return s && s.c < 5 && s.n && s.n <= HOY && s.a < s.i; })).slice(0, Math.round(n * 0.3));
        const usadas = new Set(toca.map(q => q.id)), porC = {};
        priorizarQs(qs.filter(q => !usadas.has(q.id))).forEach(q => (porC[q.c] = porC[q.c] || []).push(q));
        const sel = toca.slice(), cs = Object.keys(porC);
        while (sel.length < n && cs.some(c => porC[c].length)) for (const c of cs) { if (porC[c].length && sel.length < n) sel.push(porC[c].shift()); }
        return mezclar(sel);
    }
    const opciones = (lista, actual, txt) => lista.map(v => `<option value="${v}" ${v === actual ? 'selected' : ''}>${txt(v)}</option>`).join('');
    function formPlan(pl, nuevo) {
        pl = conDef(pl);
        const dias = [1, 2, 3, 4, 5, 6, 7];
        return `<div class="cd-plan-form" id="cd-plan-form">
              <label>${nuevo ? 'Empieza' : 'Empezó'} <input type="date" class="form-control form-control-sm" id="cd-plan-ini" value="${pl.ini || HOY}"></label>
              <label>Preguntas diarias <input type="number" class="form-control form-control-sm" id="cd-plan-base" min="1" max="100" value="${pl.base}"></label>
              <label>Cuestionario largo <select class="form-select form-select-sm" id="cd-plan-dl">${opciones([0, ...dias], pl.dl, v => v ? 'El día ' + v : 'Ninguno')}</select></label>
              <label>Largo = diarias × <select class="form-select form-select-sm" id="cd-plan-xl">${opciones([2, 3, 4, 5], pl.xl, v => v)}</select></label>
              <label>Tiempo en el largo <select class="form-select form-select-sm" id="cd-plan-sl">${opciones([0, 90, 120, 180], pl.sl, v => v ? coma(v / 60) + ' min por pregunta' : 'Sin tiempo')}</select></label>
              <label>Descanso <select class="form-select form-select-sm" id="cd-plan-des">${opciones([0, ...dias], pl.des, v => v ? 'El día ' + v : 'Sin descanso')}</select></label>
              <label>Aumenta cada <select class="form-select form-select-sm" id="cd-plan-cada">${opciones([1, 2, 3, 4], pl.cada, v => v === 1 ? '1 semana' : v + ' semanas')}</select></label>
              <label>Multiplicar por <select class="form-select form-select-sm" id="cd-plan-f">${opciones([1, 1.25, 1.5, 2], pl.f, v => v === 1 ? '1 (no aumenta)' : coma(v))}</select></label>
              <label>Máximo por día <select class="form-select form-select-sm" id="cd-plan-tope">${opciones([0, 30, 50, 80, 100, 150], pl.tope, v => v ? v + ' preguntas' : 'Sin máximo')}</select></label>
              <div class="cd-plan-form-acc">
                <button class="btn btn-success btn-sm" data-accion="plan-guardar"><i class="fas fa-floppy-disk me-1"></i>${nuevo ? 'Empezar con mi programación' : 'Guardar mi programación'}</button>
                <button class="btn btn-outline-secondary btn-sm" data-accion="plan-sugerido"><i class="fas fa-wand-magic-sparkles me-1"></i>${nuevo ? 'Ver el sugerido' : 'Volver al plan sugerido'}</button>
                ${nuevo ? '' : '<button class="btn btn-link btn-sm text-danger" data-accion="plan-quitar">Quitar el plan</button>'}
              </div>
            </div>`;
    }
    let planProgramando = false;
    function pintarPlan(qs) {
        const caja = $('#cd-plan'); if (!caja) return;
        const pl0 = prog.plan[ruta], r = rutaAct(), max = qs.length;
        if (!pl0) {
            caja.innerHTML = `<div class="cd-plan-cab"><span class="cd-plan-ic"><i class="fas fa-calendar-check"></i></span><div class="flex-grow-1">
                  <b>Plan de cuestionarios</b> <span class="badge text-bg-success">Sugerido</span>
                  <div class="small text-muted">${resumenPlan(SUGERIDO)}</div></div></div>
                <div class="cd-plan-form-acc mt-2">
                  <button class="btn btn-success btn-sm" data-accion="plan-usar-sugerido"><i class="fas fa-play me-1"></i>Usar el plan sugerido desde hoy</button>
                  <button class="btn btn-outline-primary btn-sm" data-accion="plan-programar"><i class="fas fa-sliders me-1"></i>Programar mi plan</button>
                </div>
                ${planProgramando ? formPlan(SUGERIDO, true) : ''}`;
            return;
        }
        const pl = conDef(pl0), x = planDia(pl, HOY, max), et = etapasPlan(pl, max);
        const esSugerido = Object.keys(SUGERIDO).every(k => pl[k] === SUGERIDO[k]);
        let hoy;
        if (!x) hoy = `<div class="cd-plan-hoy"><div><b>Su plan empieza el ${fechaCorta(pl.ini)}.</b><div class="small text-muted">Ese día: ${planDia(pl, pl.ini, max).n} preguntas.</div></div></div>`;
        else if (x.descanso) hoy = `<div class="cd-plan-hoy descanso"><div><b><i class="fas fa-mug-hot me-1"></i>Semana ${x.sem} · Día ${x.dia}: descanso</b><div class="small text-muted">Si quiere, repase las preguntas falladas.</div></div>
                <button class="btn btn-outline-warning btn-sm" data-accion="repaso"><i class="fas fa-rotate me-1"></i>Repasar falladas</button></div>`;
        else {
            const h = pl.h[HOY];
            hoy = `<div class="cd-plan-hoy ${h ? 'hecho' : ''} ${x.largo ? 'largo' : ''}"><div>
                  <b>${h ? '<i class="fas fa-circle-check me-1"></i>' : ''}Semana ${x.sem} · Día ${x.dia}: ${x.largo ? 'cuestionario largo de' : 'cuestionario de'} ${x.n} preguntas</b>
                  <div class="small text-muted">${h ? `Hecho: ${h[0]} de ${h[1]} correctas (${Math.round(h[0] / h[1] * 100)}%). Puede repetirlo para mejorar.`
                    : x.largo && pl.sl ? `Con tiempo: ${coma(pl.sl / 60)} min por pregunta (${Math.round(x.n * pl.sl / 60)} min). Las respuestas se ven al final, como en la prueba.`
                    : x.largo ? 'Las respuestas se ven al final, como en la prueba.' : 'Con la respuesta y la explicación después de cada pregunta.'}</div></div>
                <button class="btn ${h ? 'btn-outline-primary' : x.largo ? 'btn-success' : 'btn-primary'} btn-sm" data-accion="plan-hoy" ${x.n ? '' : 'disabled'}><i class="fas ${x.largo ? 'fa-stopwatch' : 'fa-list-check'} me-1"></i>${h ? 'Repetir' : 'Hacer el cuestionario de hoy'}</button></div>`;
        }
        // La semana del plan: siete casillas con lo que toca cada día y si se hizo.
        let semana = '';
        if (x) {
            const ini = sumarDias(HOY, -(x.dia - 1));
            semana = `<div class="cd-plan-semana">${[0, 1, 2, 3, 4, 5, 6].map(i => {
                const f = sumarDias(ini, i), px = planDia(pl, f, max), h = pl.h[f];
                const est = px.descanso ? 'descanso' : h ? 'hecho' : f < HOY ? 'perdido' : f === HOY ? 'hoy' : '';
                return `<div class="${est} ${f === HOY ? 'es-hoy' : ''} ${px.largo ? 'largo' : ''}" title="${fechaCorta(f)}${px.descanso ? ' · descanso' : ` · ${px.n} preguntas${h ? ` · ${h[0]}/${h[1]}` : ''}`}">
                    <small>Día ${px.dia}</small><b>${px.descanso ? '<i class="fas fa-mug-hot"></i>' : h ? '<i class="fas fa-check"></i>' : est === 'perdido' ? '<i class="fas fa-xmark"></i>' : px.n}</b><small>${fechaCorta(f)}</small></div>`;
            }).join('')}</div>`;
        }
        const pasados = [];
        for (let f = pl.ini; f <= HOY && pasados.length < 400; f = sumarDias(f, 1)) { const px = planDia(pl, f); if (!px.descanso && (f < HOY || pl.h[f])) pasados.push(f); }
        const cumplidos = pasados.filter(f => pl.h[f]).length;
        const resp = Object.values(pl.h).reduce((s, v) => s + v[1], 0);
        caja.innerHTML = `<div class="cd-plan-cab"><span class="cd-plan-ic"><i class="fas fa-calendar-check"></i></span>
              <div class="flex-grow-1"><b>Mi plan de cuestionarios · ${esc(r.nombre)}</b> <span class="badge ${esSugerido ? 'text-bg-success' : 'text-bg-primary'}">${esSugerido ? 'Sugerido' : 'Programado por mí'}</span>
                <div class="cd-plan-datos"><span><i class="fas fa-fire"></i><b>${rachaPlan(pl)}</b> ${rachaPlan(pl) === 1 ? 'día seguido' : 'días seguidos'}</span><span><i class="fas fa-calendar-day"></i><b>${cumplidos}</b> de ${pasados.length} días cumplidos</span><span><i class="fas fa-circle-question"></i><b>${resp}</b> preguntas respondidas</span></div></div>
              <button class="btn btn-sm btn-outline-primary" data-accion="plan-programar" title="Programar mi plan"><i class="fas fa-sliders"></i><span class="d-none d-sm-inline ms-1">Programar</span></button></div>
            ${hoy}${semana}
            <details class="cd-plan-mas"><summary><i class="fas fa-chart-line me-1"></i>Cómo crece mi plan</summary>
              <table class="table table-sm cd-plan-etapas"><thead><tr><th>Semanas</th><th>Cada día</th>${pl.dl ? `<th>Día ${pl.dl} (largo)</th>` : ''}</tr></thead><tbody>
                ${et.map(e => `<tr class="${x && x.etapa === e.e ? 'actual' : ''}"><td>${semanasTxt(e).replace(/^Semanas? /, '')}</td><td>${e.a} preguntas</td>${pl.dl ? `<td>${e.b} preguntas</td>` : ''}</tr>`).join('')}
                <tr><td colspan="3" class="small text-muted">${pl.f > 1 ? `Y así sucesivamente: cada ${pl.cada === 1 ? 'semana' : pl.cada + ' semanas'} × ${coma(pl.f)}${pl.tope ? `, hasta ${pl.tope} por día` : ''}. ` : ''}Nunca más de las ${max} preguntas del banco de este módulo.</td></tr></tbody></table>
            </details>
            ${planProgramando ? formPlan(pl, false) : ''}`;
    }
    function leerPlanForm(pl) {
        const v = id => (raiz.querySelector('#' + id) || {}).value, num = (id, lista, def) => lista.includes(+v(id)) ? +v(id) : def;
        const ini = /^\d{4}-\d{2}-\d{2}$/.test(v('cd-plan-ini') || '') ? v('cd-plan-ini') : HOY;
        const dias = [0, 1, 2, 3, 4, 5, 6, 7];
        return Object.assign(pl, {ini, base: Math.max(1, Math.min(100, Math.round(+v('cd-plan-base') || 10))),
            f: num('cd-plan-f', [1, 1.25, 1.5, 2], 1.5), cada: num('cd-plan-cada', [1, 2, 3, 4], 2), dl: num('cd-plan-dl', dias, 6),
            xl: num('cd-plan-xl', [2, 3, 4, 5], 3), des: num('cd-plan-des', dias, 7), sl: num('cd-plan-sl', [0, 90, 120, 180], 120),
            tope: num('cd-plan-tope', [0, 30, 50, 80, 100, 150], 0)});
    }

    // --- Curso, unidades y barra lateral (diseño como Khan Academy) -------------------------------------------------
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
    const insignia = (n, chica) => `<span class="cd-nivel ${NIVELES[n].id}${chica ? ' chica' : ''}" title="${NIVELES[n].nombre}"><i class="fas ${NIVELES[n].icono}"></i>${chica ? '' : NIVELES[n].nombre}</span>`;
    const temasC = c => (c.temas || []).map(t => ({c: c.id, t, k: c.id + '|' + t}));
    const pctComp = c => { const ts = temasC(c); return ts.length ? Math.round(ts.reduce((s, y) => s + PUNTOS[nivel(y.k)], 0) / ts.length) : 0; };
    const ultimo = l => l && l.length ? l[l.length - 1] : null;
    // Cada capacitación tiene su enlace propio: /concurso/curso/<ruta>/.
    const urlCurso = () => raiz.dataset.urlCurso.replace('RUTA', ruta);
    // Unidad sin material todavía (la unidad propia de un área o cargo nuevo): se muestra «En preparación».
    const enPrep = c => !(c.temas || []).length && !c.n;
    // Un cuadro por tema, del color de su nivel: al hacer clic empieza el reto del tema.
    function cuadro(x) {
        const n = nivel(x.k), h = ultimo((prog.t[x.k] || {}).h);
        return `<button type="button" class="cd-cu ${NIVELES[n].id}" data-accion="reto" data-comp="${esc(x.c)}" data-tema="${esc(x.t)}" title="${esc(x.t)} · ${NIVELES[n].nombre}${h !== null ? ' · ' + h + '%' : ''}" aria-label="Reto de ${esc(x.t)}: ${NIVELES[n].nombre}"></button>`;
    }
    // La estrella de la unidad: gris sin hacer, borde si la intentó y dorada con 80 % o más.
    function estrella(c, nq) {
        const u = ultimo(prog.u[c.id]);
        return `<button type="button" class="cd-estrella ${u === null ? '' : u >= 80 ? 'hecha' : 'intento'}" data-accion="comp" data-comp="${esc(c.id)}" ${nq ? '' : 'disabled'} title="Prueba de la unidad${u !== null ? ' · último ' + u + '%' : ''}" aria-label="Prueba de la unidad${u !== null ? ': último resultado ' + u + '%' : ''}"><i class="fas fa-star"></i></button>`;
    }
    const leyenda = () => `<div class="cd-ley">${[4, 3, 2, 1, 0].map(n => `<span><i class="cd-cu ${NIVELES[n].id}"></i>${NIVELES[n].nombre}</span>`).join('')}<span><i class="fas fa-star cd-ley-est"></i>Prueba de la unidad</span></div>`;
    // Cuántas debe acertar en el próximo reto para subir de nivel (los umbrales de nivel()).
    function metaReto(k, nq) {
        const n = nivel(k), m = Math.min(5, nq);
        if (!m) return 'Este tema todavía no tiene preguntas.';
        if (n === 4) return '¡Dominado! Un reto de repaso de vez en cuando mantiene el nivel.';
        const [umbral, sube] = n <= 1 ? [0.7, 2] : n === 2 ? [0.8, 3] : [0.9, 4];
        return `Acierte ${Math.ceil(umbral * m - 1e-9)} de ${m} para subir a ${NIVELES[sube].nombre}.`;
    }
    // Un paso (guía, video, presentación, texto o reto) como enlace, botón o apagado.
    function enlacePaso(p, cl, dentro) {
        if (p.nd) return `<li class="${cl} nd"><span title="${esc(p.det)}">${dentro}</span></li>`;
        if (p.reto) return `<li class="${cl}"><button type="button" data-accion="reto" data-comp="${esc(p.c)}" data-tema="${esc(p.t)}">${dentro}</button></li>`;
        return `<li class="${cl}"><a href="${esc(p.href)}"${p.ext ? ' target="_blank" rel="noopener"' : ''}>${dentro}</a></li>`;
    }
    const iconoPaso = (p, cl) => p.reto ? `<span class="cd-cu ${NIVELES[p.n].id}"><i class="fas ${NIVELES[p.n].icono}"></i></span>`
        : `<span class="${cl} ${p.hecho ? 'hecho' : ''}${p.nd ? ' nd' : ''}">${icono(p.ic, 28)}${p.hecho ? '<i class="fas fa-check cd-listo"></i>' : ''}</span>`;
    const ladoPaso = (p, activo) => enlacePaso(p, activo ? 'activa' : '',
        `${iconoPaso(p, 'cd-lado-pic')}<span class="cd-lado-txt"><span>${esc(p.nom)}${p.sub ? ': ' + esc(p.sub) : ''}</span><small>${esc(p.det)}</small></span>`);

    // Barra lateral: el curso con sus unidades; en un reto o en la prueba de la unidad, la lección con sus pasos.
    let ladoAbierto = false;
    function pintarLado() {
        const caja = $('#cd-lado'); if (!caja) return;
        const r = rutaAct(), P = prueba, qs = banco[ruta] || [];
        const ci = P && P.comp ? r.componentes.findIndex(c => c.id === P.comp) : -1;
        const migas = c => `<div class="cd-lado-migas"><a href="${urlCurso()}" data-accion="modulo">Curso: ${esc(r.nombre)}</a><i class="fas fa-chevron-right"></i><a href="${urlUnidad(c.id)}" data-unidad="${esc(c.id)}">Unidad ${ci + 1}</a></div>`;
        let etq, cuerpo;
        if (P && P.reto && ci >= 0) {
            const comp = r.componentes[ci], tema = P.reto.slice(comp.id.length + 1), ts = comp.temas || [], j = ts.indexOf(tema);
            const flecha = (t, ic, txt) => `<button type="button" data-accion="reto" data-comp="${esc(comp.id)}" data-tema="${esc(t || '')}" ${t ? '' : 'disabled'} aria-label="${txt}" title="${t ? esc(txt + ': ' + t) : txt}"><i class="fas ${ic}"></i></button>`;
            etq = `Lección ${j + 1}: ${tema}`;
            cuerpo = `<div class="cd-lado-lec">${migas(comp)}
                <div class="cd-lado-lecnav">${flecha(ts[j - 1], 'fa-chevron-left', 'Lección anterior')}<b>Lección ${j + 1}: ${esc(tema)}</b>${flecha(ts[j + 1], 'fa-chevron-right', 'Lección siguiente')}</div></div>
              <ul class="cd-lado-pasos">${pasosTema({c: comp.id, t: tema, k: P.reto}, qs).map(p => ladoPaso(p, p.reto)).join('')}</ul>`;
        } else if (P && P.dominio === 'unidad' && ci >= 0) {
            const comp = r.componentes[ci], u = ultimo(prog.u[comp.id]);
            etq = `Unidad ${ci + 1}: prueba de la unidad`;
            cuerpo = `<div class="cd-lado-lec">${migas(comp)}<div class="cd-lado-lecnav"><b>Unidad ${ci + 1}: ${esc(comp.nombre)}</b></div></div>
              <ul class="cd-lado-pasos">${temasC(comp).map((x, j) => { const n = nivel(x.k), h = ultimo((prog.t[x.k] || {}).h);
                  return ladoPaso({reto: true, c: x.c, t: x.t, n, nom: `Lección ${j + 1}`, sub: x.t, det: NIVELES[n].nombre + (h !== null ? ` · ${h}%` : '')}, false); }).join('')}
                <li class="activa"><span><span class="cd-lado-pic estrella ${u !== null && u >= 80 ? 'hecho' : ''}"><i class="fas fa-star"></i></span><span class="cd-lado-txt"><span>Prueba de la unidad</span><small>${u !== null ? 'Último resultado: ' + u + '%' : '10 preguntas de toda la unidad'}</small></span></span></li></ul>`;
        } else {
            const iu = r.componentes.findIndex(c => c.id === unidad), sim = P && P.modo === 'simulacro';
            etq = iu >= 0 ? `Unidad ${iu + 1}: ${r.componentes[iu].nombre}` : crear ? 'Crear simulacro' : 'Unidades del curso';
            cuerpo = `<nav class="cd-lado-lista" aria-label="Unidades del curso">
                <a href="${urlCurso()}" data-accion="modulo" class="cd-lado-u ${!P && iu < 0 && !crear ? 'activa' : ''}"><small>Curso</small><span>Resumen y dominio del curso</span></a>
                ${r.componentes.map((c, i) => `<a href="${urlUnidad(c.id)}" data-unidad="${esc(c.id)}" class="cd-lado-u ${i === iu && !sim ? 'activa' : ''}"><small>Unidad ${i + 1}</small><span>${esc(c.nombre)}</span>${enPrep(c) ? '<span class="cd-lado-prep"><i class="fas fa-person-digging me-1"></i>En preparación</span>' : `<i class="cd-lado-barra" title="${pctComp(c)}% de dominio"><b style="width:${pctComp(c)}%"></b></i>`}</a>`).join('')}
                <a href="${urlCurso()}#cd-desafio" data-accion="ir-sim" class="cd-lado-u ${sim && !crear ? 'activa' : ''}"><small>Desafío del curso</small><span>${dib('pru-simulacro', 22, 'me-1')}Simulacro con tiempo</span></a>
                <a href="${urlCurso()}#crear" data-accion="crear" class="cd-lado-u ${crear && !P ? 'activa' : ''}"><small>A su medida</small><span>${dib('pru-crear-simulacro', 22, 'me-1')}Crear simulacro</span></a></nav>`;
        }
        caja.classList.toggle('abierto', ladoAbierto);
        caja.innerHTML = `<button type="button" class="cd-lado-abrir" data-accion="lado-movil" aria-expanded="${ladoAbierto}"><i class="fas fa-bars"></i><span>${esc(etq)}</span><i class="fas fa-chevron-down"></i></button>
            <div class="cd-lado-cuerpo">
              <div class="cd-lado-cab"><span class="cd-lado-ic">${img(DIB.r[r.id], 44)}</span>
                <div class="cd-lado-cab-txt"><a href="${urlCurso()}" data-accion="modulo">${esc(r.nombre)}</a><small>${r.componentes.length} unidades · ${dominio(r).pct}% de dominio</small></div></div>
              ${cuerpo}</div>`;
    }
    // Franja de arriba: racha, minutos de hoy y preguntas respondidas hoy.
    function pintarTira() {
        const caja = $('#cd-tira'); if (!caja) return;
        const r = racha(), n = prog.dias[HOY] || 0;
        caja.innerHTML = `<span title="Días seguidos estudiando">${dib('pru-racha', 24)}<b>${r}</b> ${r === 1 ? 'día' : 'días'} de racha</span>
            <span title="Minutos de estudio hoy y su meta diaria">${dib('pru-meta', 24)}<b>${minDia(HOY)}</b> de ${prog.meta} min hoy</span>
            <span title="Preguntas respondidas hoy">${dib('pru-preguntas', 24)}<b>${n}</b> ${n === 1 ? 'pregunta' : 'preguntas'} hoy</span>`;
    }

    // «Arme su simulacro»: unidades y temas a escoger, cantidad, tiempo y cuándo ver las respuestas.
    function pintarArmar(r, qs) {
        const caja = $('#cd-armar');
        if (!caja) return;
        const temas = {};
        qs.forEach(q => { (temas[q.c] = temas[q.c] || {})[q.t] = (temas[q.c][q.t] || 0) + 1; });
        const unidades = r.componentes.filter(c => temas[c.id]);
        caja.innerHTML = `<div class="cd-armar-unidades">${unidades.map(c => `<div class="cd-armar-u">
              <label class="fw-semibold"><input type="checkbox" class="form-check-input me-1" name="armar-c" value="${esc(c.id)}" checked>${esc(c.nombre)}</label>
              <div class="cd-armar-temas" data-temas-de="${esc(c.id)}"><small class="text-muted d-block">Temas (si no marca ninguno, entran todos):</small>
                ${Object.keys(temas[c.id]).sort().map(t => `<label class="cd-armar-chip"><input type="checkbox" name="armar-t" value="${esc(c.id + '|' + t)}">${insignia(nivel(c.id + '|' + t), true)}${esc(t)} <span class="text-muted">(${temas[c.id][t]})</span></label>`).join('')}</div>
            </div>`).join('')}</div>
            <div class="cd-armar-paso mt-3"><span class="cd-n">2</span>Cantidad, tiempo y respuestas</div>
            <div class="cd-sim">
              <label class="cd-armar-opc">Preguntas<select class="form-select form-select-sm" id="cd-armar-n"><option value="10">10</option><option value="20" selected>20</option><option value="30">30</option><option value="40">40</option><option value="60">60</option><option value="80">80</option><option value="100">100</option></select></label>
              <label class="cd-armar-opc">Tiempo<select class="form-select form-select-sm" id="cd-armar-t"><option value="0">Sin tiempo</option><option value="60">1 min por pregunta</option><option value="90">1,5 min por pregunta</option><option value="120" selected>2 min por pregunta</option><option value="180">3 min por pregunta</option></select></label>
              <label class="cd-armar-opc">Respuestas<select class="form-select form-select-sm" id="cd-armar-r"><option value="final" selected>Al final, como en la prueba</option><option value="cada">Después de cada pregunta</option></select></label>
            </div>
            <button class="btn btn-success mt-3" data-accion="armar"><i class="fas fa-play me-1"></i>Crear y empezar</button>`;
    }
    // --- Crear simulacro (como los ensayos de los preuniversitarios): ensayos listos, a su medida y sus resultados ------
    function irCrear() {
        if (prueba && prueba.reloj) clearInterval(prueba.reloj);
        prueba = null; unidad = null; crear = true;
        history.pushState({c: 1}, '', urlCurso() + '#crear');
        window.scrollTo(0, 0);
        return mostrar();
    }
    // Reparte n preguntas por igual entre los grupos (ronda a ronda), priorizando las no vistas o falladas.
    function repartir(grupos, n) {
        const gs = grupos.map(g => priorizarQs(g)), sel = [];
        for (let i = 0; sel.length < n && gs.some(g => g.length); i++) { const g = gs[i % gs.length]; if (g.length) sel.push(g.shift()); }
        return sel;
    }
    function ensayo(qs, d) {
        const comps = (d.comps || '').split(',').filter(Boolean), temas = (d.temas || '').split(',').filter(Boolean);
        const grupos = temas.length ? temas.map(k => qs.filter(q => q.c + '|' + q.t === k))
            : comps.map(c => qs.filter(q => q.c === c));
        const sel = repartir(grupos.filter(g => g.length), +d.n || 20);
        if (!sel.length) { alert('No hay preguntas para este ensayo.'); return; }
        const orden = rutaAct().componentes.map(c => c.id);
        sel.sort((x, y) => orden.indexOf(x.c) - orden.indexOf(y.c));
        if (d.retro === 'cada') empezar('practica', mezclar(sel), {titulo: d.titulo || 'Ensayo'});
        else empezar('simulacro', sel, {seg: +d.t || 0, titulo: d.titulo || 'Ensayo'});
    }
    async function pintarCrear() {
        const r = rutaAct(), caja = $('#cd-crear');
        caja.innerHTML = '<div class="text-muted small"><i class="fas fa-spinner fa-spin me-1"></i>Cargando preguntas…</div>';
        const qs = await cargar(ruta);
        pintarLado();
        const con = r.componentes.filter(c => qs.some(q => q.c === c.id));
        const todos = con.map(c => c.id).join(',');
        // Temas sin dominar (Sin empezar, Intentado o Familiar) que tienen preguntas.
        const debiles = con.flatMap(c => temasC(c)).filter(x => nivel(x.k) <= 2 && qs.some(q => q.c === x.c && q.t === x.t));
        const sims = prog.sim.filter(s => s.r === ruta), pcts = sims.map(s => Math.round(s.a / s.n * 100));
        const prom = pcts.length ? Math.round(pcts.slice(-5).reduce((a, b) => a + b, 0) / Math.min(5, pcts.length)) : null;
        const tarjeta = (ic, tit, det, attrs, pri, clase) => `<article class="cd-ens ${clase || ''}">${ic}
            <div><b>${tit}</b><small>${det}</small></div>
            <button type="button" class="btn ${pri ? 'btn-primary' : 'btn-outline-primary'} btn-sm" ${attrs}>Empezar</button></article>`;
        const nTotal = Math.min(40, qs.length);
        caja.innerHTML = `<nav class="cd-k-migas" aria-label="Ubicación"><a href="${urlCurso()}" data-accion="modulo">Concurso docente: ${esc(r.nombre)}</a><i class="fas fa-chevron-right"></i><span>Crear simulacro</span></nav>
            <h2 class="cd-k-h">${dib('pru-crear-simulacro', 44, 'me-2')}Crear simulacro</h2>
            <p class="text-muted">Arme su propio ensayo: escoja las unidades y los temas, cuántas preguntas, cuánto tiempo y cuándo ver las respuestas. O empiece con un ensayo listo.</p>
            <h3 class="cd-k-sub mt-0">Ensayos listos</h3>
            <div class="cd-ens-grid">
              ${tarjeta(dib('pru-simulacro', 44), 'Tipo prueba escrita · Modelo 2026', `Bloques en el orden de la prueba y, al final, si alcanzaría el mínimo eliminatorio. ${nTotal} preguntas · 2 min por pregunta.`,
                  `data-accion="sim-cnsc" data-modelo="2026" data-n="${nTotal}" data-t="120"`, true, 'full')}
              ${tarjeta(dib('pro-capacitaciones', 44), 'Ensayo completo del curso', `Todas las unidades por igual. ${nTotal} preguntas · 2 min por pregunta · respuestas al final.`,
                  `data-accion="ensayo" data-comps="${esc(todos)}" data-n="${nTotal}" data-t="120" data-retro="final" data-titulo="Ensayo completo del curso"`, true)}
              ${debiles.length ? tarjeta(dib('pru-repasar', 44), 'Refuerce lo que más le cuesta', `${debiles.length} ${debiles.length === 1 ? 'tema' : 'temas'} sin dominar todavía. 20 preguntas · respuesta después de cada una.`,
                  `data-accion="ensayo" data-temas="${esc(debiles.map(x => x.k).join(','))}" data-n="20" data-retro="cada" data-titulo="Refuerzo de lo que más le cuesta"`, false, 'debil') : ''}
              ${tarjeta(dib('pru-reto', 44), 'Ensayo exprés', '10 preguntas de todo el curso · 1,5 min por pregunta · respuestas al final.',
                  `data-accion="ensayo" data-comps="${esc(todos)}" data-n="10" data-t="90" data-retro="final" data-titulo="Ensayo exprés"`)}
              ${con.map(c => { const k = qs.filter(q => q.c === c.id).length, i = r.componentes.indexOf(c);
                  return tarjeta(img(DIB.u[c.id], 44), `Ensayo de la unidad ${i + 1}`, `${esc(c.nombre)} · ${Math.min(15, k)} preguntas · 2 min por pregunta`,
                      `data-accion="ensayo" data-comps="${esc(c.id)}" data-n="15" data-t="120" data-retro="final" data-titulo="${esc('Ensayo · ' + c.nombre)}"`); }).join('')}
            </div>
            <h3 class="cd-k-sub">Arme el suyo</h3>
            <div class="cd-armar-pasos"><div class="cd-armar-paso"><span class="cd-n">1</span>Unidades y temas</div><div id="cd-armar"></div></div>
            <h3 class="cd-k-sub">Mis simulacros</h3>
            ${sims.length ? `<div class="cd-tarjetas mb-2">${[[sims.length, 'simulacros hechos'], [pcts[pcts.length - 1] + '<small>%</small>', 'en el último'],
                [Math.max(...pcts) + '<small>%</small>', 'el mejor'], [prom + '<small>%</small>', 'promedio de los últimos ' + Math.min(5, pcts.length)]]
                .map(([c, t]) => `<div class="cd-tarjeta"><div class="cifra">${c}</div><div class="txt">${t}</div></div>`).join('')}</div>
              <div class="cd-sim-linea" aria-label="Evolución de los resultados">${pcts.slice(-12).map(p => `<span title="${p}%"><b style="height:${Math.max(4, p)}%" class="${p >= 70 ? 'bien' : p >= 60 ? 'medio' : 'bajo'}"></b><small>${p}</small></span>`).join('')}</div>
              <table class="table table-sm cd-hist"><thead><tr><th>Fecha</th><th>Resultado</th><th>Tiempo</th><th>Por unidad</th></tr></thead><tbody>${sims.slice(-12).reverse().map(s =>
                `<tr><td>${s.f.split('-').reverse().join('/')}</td><td><b>${s.a}/${s.n}</b> (${Math.round(s.a / s.n * 100)}%)</td><td>${Math.round(s.s / 60)} min</td><td>${Object.entries(s.comp).map(([c, [a, n]]) => `<span class="cd-chip" title="${esc(nombreComp(c))}">${esc(nombreComp(c).replace('Competencias básicas: ', ''))} ${Math.round(a / n * 100)}%</span>`).join(' ')}</td></tr>`).join('')}</tbody></table>`
              : '<p class="text-muted">Aún no ha hecho simulacros en este curso. Empiece con un ensayo listo o arme el suyo.</p>'}
            <p class="small text-muted"><i class="fas fa-circle-info me-1"></i>Las preguntas son propias de mcolegio y siguen los ejes de las convocatorias; no son preguntas de la CNSC ni del ICFES.</p>`;
        pintarArmar(r, qs);
    }
    function armarSimulacro(qs) {
        const comps = [...raiz.querySelectorAll('[name="armar-c"]:checked')].map(x => x.value);
        const temas = [...raiz.querySelectorAll('[name="armar-t"]:checked')].map(x => x.value);
        if (!comps.length) { alert('Escoja al menos una unidad.'); return; }
        const n = +$('#cd-armar-n').value, t = +$('#cd-armar-t').value, cada = $('#cd-armar-r').value === 'cada';
        // Por unidad, solo los temas marcados de esa unidad (o todos si no marcó ninguno); luego se reparte por igual.
        const grupos = comps.map(c => {
            const ts = temas.filter(x => x.startsWith(c + '|')).map(x => x.slice(c.length + 1));
            return mezclar(qs.filter(q => q.c === c && (!ts.length || ts.includes(q.t))));
        });
        const sel = [];
        for (let i = 0; sel.length < n && grupos.some(g => g.length); i++) { const g = grupos[i % grupos.length]; if (g.length) sel.push(g.shift()); }
        if (!sel.length) { alert('No hay preguntas con esa selección.'); return; }
        sel.sort((a, b) => comps.indexOf(a.c) - comps.indexOf(b.c));
        if (cada) empezar('practica', sel, {titulo: 'Mi simulacro (con respuesta en cada pregunta)'});
        else empezar('simulacro', sel, {seg: t, titulo: 'Mi simulacro'});
    }
    async function pintarPanel() {
        raiz.querySelectorAll('[data-ruta]').forEach(b => b.classList.toggle('activa', b.dataset.ruta === ruta));
        RUTAS.forEach(x => { const e = raiz.querySelector(`[data-ruta-pct="${x.id}"]`); if (e) e.textContent = dominio(x).pct + '%'; });
        pintarHoy(); pintarTira();
        const r = rutaAct();
        $('#cd-curso-tit').textContent = r.nombre;
        const cc = $('#cd-cuad-curso'); if (cc) cc.href = raiz.dataset.urlCuadernilloCurso.replace('RUTA', ruta);
        $('#cd-comps').innerHTML = '<div class="text-muted small"><i class="fas fa-spinner fa-spin me-1"></i>Cargando preguntas…</div>';
        const qs = await cargar(ruta), e = estad(qs), D = dominio(r);
        pintarLado(); pintarNivel(qs); pintarPlan(qs);
        const sims = prog.sim.filter(s => s.r === ruta), ult = sims[sims.length - 1];
        $('#cd-dom-pct').innerHTML = `Dominio del curso: <b>${D.pct}%</b> <span class="text-muted">· ${D.cuenta[4]} de ${D.ts.length} temas dominados</span>`;
        $('#cd-leyenda').innerHTML = leyenda();
        $('#cd-material').innerHTML = materialCurso(r);
        // «A continuación para usted»: la primera unidad, en orden, que aún no está dominada.
        const rec = r.componentes.find(c => temasC(c).length && pctComp(c) < 100);
        $('#cd-comps').innerHTML = r.componentes.map((c, i) => {
            const ts = temasC(c), x = e.porComp[c.id] || {total: 0}, esRec = c === rec;
            return `<div class="cd-uk${esRec ? ' rec' : ''}">
                ${esRec ? '<div class="cd-uk-rec"><i class="fas fa-location-arrow me-1"></i>¡A continuación para usted!</div>' : ''}
                <a class="cd-uk-tit" href="${urlUnidad(c.id)}" data-unidad="${esc(c.id)}">${img(DIB.u[c.id], 46)}<div><b>Unidad ${i + 1}</b><span>${esc(c.nombre)}</span></div></a>
                ${enPrep(c) ? '<div class="cd-uk-prep"><i class="fas fa-person-digging"></i><span><b>En preparación.</b> Pronto tendrá guías, videos y preguntas.</span></div>'
                    : `<div class="cd-uk-fila">${ts.map(cuadro).join('')}${estrella(c, x.total)}</div>
                <small class="text-muted">${pctComp(c)}% de dominio · ${ts.length} ${ts.length === 1 ? 'tema' : 'temas'} · ${x.total} preguntas</small>`}
                ${esRec ? `<a class="btn btn-primary btn-sm" href="${urlUnidad(c.id)}" data-unidad="${esc(c.id)}">Ir a la unidad<i class="fas fa-chevron-right ms-1"></i></a>` : ''}
              </div>`;
        }).join('');
        $('#cd-sim-ult').innerHTML = ult ? `Último simulacro: <b>${Math.round(ult.a / ult.n * 100)}%</b> (${ult.a} de ${ult.n}) el ${fechaCorta(ult.f)}.` : '<span class="text-muted">Aún no ha hecho simulacros en este curso.</span>';
        // Temas a practicar: los intentados más bajos primero, luego los que no ha empezado.
        const orden = D.ts.map(x => ({x, n: nivel(x.k), h: ultimo((prog.t[x.k] || {}).h) || 0}))
            .filter(o => o.n < 4).sort((a, b) => (a.n === 0) - (b.n === 0) || a.n - b.n || a.h - b.h).slice(0, 4);
        $('#cd-practicar-ya').innerHTML = orden.length ? `<div class="cd-ya"><b class="small">${dib('cap-conozca', 24, 'me-1')}Temas a practicar</b>
            <div class="cd-ya-lista">${orden.map(o => `<button data-accion="reto" data-comp="${esc(o.x.c)}" data-tema="${esc(o.x.t)}">${insignia(o.n, true)}<span>${esc(o.x.t)}</span><i class="fas fa-bolt"></i></button>`).join('')}</div></div>`
            : (D.ts.length ? '<div class="cd-fb bien mt-0"><i class="fas fa-crown me-1"></i><b>¡Dominó todos los temas del curso!</b> Haga un simulacro para mantenerse.</div>' : '');
        $('#cd-tarjetas').innerHTML = [
            [D.cuenta[4] + '<small> / ' + D.ts.length + '</small>', 'temas dominados'],
            [e.vistas + '<small> / ' + qs.length + '</small>', 'preguntas practicadas'],
            [e.pct === null ? '—' : e.pct + '<small>%</small>', 'de aciertos al practicar'],
            [ult ? Math.round(ult.a / ult.n * 100) + '<small>%</small>' : '—', 'en el último simulacro'],
        ].map(([c, t]) => `<div class="cd-tarjeta"><div class="cifra">${c}</div><div class="txt">${t}</div></div>`).join('');
        $('#cd-btn-repaso').innerHTML = `<i class="fas fa-rotate me-1"></i>Repasar falladas${e.repasar ? ` <span class="badge text-bg-light">${e.repasar}</span>` : ''}`;
        $('#cd-btn-repaso').disabled = !e.repasar;
        $('#cd-historial').innerHTML = sims.length ? `<table class="table table-sm cd-hist"><thead><tr><th>Fecha</th><th>Resultado</th><th>Tiempo</th><th>Por componente</th></tr></thead><tbody>${sims.slice(-8).reverse().map(s =>
            `<tr><td>${s.f.split('-').reverse().join('/')}</td><td><b>${s.a}/${s.n}</b> (${Math.round(s.a / s.n * 100)}%)</td><td>${Math.round(s.s / 60)} min</td><td>${Object.entries(s.comp).map(([c, [a, n]]) => `<span class="cd-chip" title="${esc(nombreComp(c))}">${esc(nombreComp(c).replace('Competencias básicas: ', ''))} ${Math.round(a / n * 100)}%</span>`).join(' ')}</td></tr>`).join('')}</tbody></table>`
            : '<div class="text-muted">Todavía no ha hecho simulacros en este curso.</div>';
    }

    // --- Página de la unidad: cada lección con «Aprende» (guía, video, presentación, texto) y «Practica» (reto) -------
    let unidad = raiz.dataset.unidadIni || null, sigPaso = null;
    let crear = !unidad && location.hash === '#crear';   // página «Crear simulacro» del curso
    const urlUnidad = c => raiz.dataset.urlUnidad.replace('RUTA', ruta).replace('COMP', c);
    function pasosFicha(k) {
        const f = LEC.fichas[k], l = [];
        if (!f) return l;
        if (f.p) l.push({ic: 'fa-person-chalkboard', nom: 'Presentación', sub: f.t, href: f.p, hecho: k in prog.pr, det: k in prog.pr ? `Hecha · ${prog.pr[k]}%` : 'Interactiva'});
        if (f.p) l.push({ic: 'fa-atom', nom: 'Presentación Órbita', sub: f.t, href: orbitaDe(f.p), opcional: true, det: 'Estilo Prezi: la cámara vuela entre las ideas'});
        return l;
    }
    function pasosTexto(k) {
        const f = LEC.fichas[k];
        if (!f) return [];
        return [f.pdf ? {ic: 'fa-file-pdf', nom: 'Documento oficial', sub: f.t, href: f.x, ext: true, opcional: true, det: 'PDF del MEN'}
            : {ic: 'fa-scroll', nom: 'Texto oficial', sub: f.t, href: f.x, hecho: !!prog.x[f.s], det: prog.x[f.s] ? 'Leído' : 'Leer'}];
    }
    function pasosTema(x, qs) {
        const g = GUIAS[x.k], nq = qs.filter(q => q.c === x.c && q.t === x.t).length, n = nivel(x.k), h = (prog.t[x.k] || {}).h || [];
        const ks = LEC.tema[x.t] || [], l = [];
        l.push(g ? {ic: 'fa-book-open', nom: 'Guía de estudio', href: g.u, hecho: !!prog.g[g.id], det: prog.g[g.id] ? 'Leída' : 'Leer'}
            : {ic: 'fa-book-open', nom: 'Guía de estudio', nd: true, det: 'En preparación'});
        l.push(g && g.v ? {ic: 'fa-play', nom: 'Video', href: g.u + '#cd-ver', hecho: !!prog.v[g.id], det: prog.v[g.id] ? 'Visto' : 'Con preguntas'}
            : {ic: 'fa-play', nom: 'Video', nd: true, det: 'En preparación'});
        ks.forEach(k => l.push(...pasosFicha(k)));
        ks.forEach(k => l.push(...pasosTexto(k)));
        l.push({ic: 'fa-bolt', nom: 'Reto del tema', reto: true, c: x.c, t: x.t, n, nq, nd: !nq, hecho: n >= 3,
            det: !nq ? 'Sin preguntas aún' : h.length ? `${NIVELES[n].nombre} · ${h[h.length - 1]}%` : `${NIVELES[n].nombre} · ${Math.min(5, nq)} pregunta${Math.min(5, nq) === 1 ? '' : 's'}`});
        return l;
    }
    const cuenta = p => !p.nd && !p.opcional;
    function orbitaDe(u) { return String(u).replace(/presentacion\/$/, 'orbita/'); }
    const apHtml = p => enlacePaso(p, p === sigPaso ? 'sig' : '',
        `${iconoPaso(p, 'cd-ap-ic')}<span class="cd-ap-txt"><b>${esc(p.nom)}</b>${p.sub ? `<small class="sub">${esc(p.sub)}</small>` : ''}<small>${p.hecho ? '<i class="fas fa-circle-check text-success me-1"></i>' : ''}${esc(p.det)}</small></span>`);
    function lecHtml(l, j) {
        const aprende = l.pasos.filter(p => !p.reto), reto = l.pasos.find(p => p.reto);
        const cs = l.pasos.filter(cuenta), hechos = cs.filter(p => p.hecho).length;
        const practica = reto ? `<div class="cd-pk${reto === sigPaso ? ' sig' : ''}">
              <div class="cd-pk-fila"><span class="cd-cu ${NIVELES[l.n].id}"><i class="fas ${NIVELES[l.n].icono}"></i></span>
                <div class="min-w-0"><b>Reto: ${esc(l.titulo)}</b><small>${NIVELES[l.n].nombre}${l.h.length ? ` · último ${l.h[l.h.length - 1]}%` : ''}</small></div></div>
              <p class="small text-muted mb-2">${esc(metaReto(l.x.k, reto.nq))}</p>
              <button type="button" class="btn btn-sm ${reto === sigPaso ? 'btn-primary' : 'btn-outline-primary'}" data-accion="reto" data-comp="${esc(l.x.c)}" data-tema="${esc(l.x.t)}" ${reto.nq ? '' : 'disabled'}><i class="fas fa-bolt me-1"></i>${l.h.length ? 'Practicar otra vez' : 'Practicar'}</button></div>` : '';
        return `<section class="cd-lk${l.extra ? ' extra' : ''}" id="cd-lec-${j}">
            <header class="cd-lk-cab"><div class="min-w-0"><small class="cd-k-etq">${l.extra ? 'Lecturas de la unidad' : 'Lección ' + (j + 1)}</small><h3>${esc(l.titulo)}</h3></div>
              ${l.extra ? '' : insignia(l.n)}<span class="cd-lec-cuenta ${cs.length && hechos === cs.length ? 'lista' : ''}" title="Pasos hechos">${hechos}/${cs.length}</span></header>
            <div class="cd-lk-cols${reto ? '' : ' una'}">
              <div class="cd-lk-col"><h4>Aprende</h4><ul class="cd-ap">${aprende.map(apHtml).join('')}</ul></div>
              ${reto ? `<div class="cd-lk-col"><h4>Practica</h4>${practica}</div>` : ''}
            </div></section>`;
    }
    // --- Material al inicio del curso y de cada unidad: guías de estudio, normas y documentos del MEN, convocatoria ---
    const matTabs = {};
    const conRuta = u => { const [b, h] = String(u).split('#'); return b + (b.includes('?') ? '&' : '?') + 'ruta=' + encodeURIComponent(ruta) + (h ? '#' + h : ''); };
    const deRuta = l => (l || []).filter(x => (x.rutas || []).includes(ruta));
    const fichaDe = {};
    Object.entries(LEC.fichas || {}).forEach(([k, f]) => { if (f.p) fichaDe[f.p] = k; });
    const abre = o => o.ext ? ' target="_blank" rel="noopener"' : '';
    const matItem = (o, extra) => `<li${extra ? ' class="extra"' : ''}><a class="cd-mat-a" href="${esc(o.href)}"${abre(o)}><span class="cd-mat-ic${o.hecho ? ' hecho' : ''}">${icono(o.ic, 30)}${o.hecho ? '<i class="fas fa-check cd-listo"></i>' : ''}</span>
          <span class="cd-mat-txt"><b>${esc(o.t)}</b>${o.sub ? `<small>${esc(o.sub)}</small>` : ''}${o.r ? `<small class="r">${esc(o.r)}</small>` : ''}</span></a>
        ${(o.extras || []).map(x => `<a class="cd-mat-2" href="${esc(x.href)}"${abre(x)} title="${esc(x.t + ': ' + o.t)}"><i class="fas ${x.ic}"></i><span>${esc(x.t)}</span></a>`).join('')}</li>`;
    const VISIBLES = 6;   // en listas largas se ven las primeras y un botón muestra el resto
    const matLista = (items, desde) => `<ul class="cd-mat-lista">${items.map((o, j) => matItem(o, desde + j >= VISIBLES)).join('')}</ul>`;
    function matPanel(p) {
        let k = 0;
        const cuerpo = p.grupos.map(g => { const h = (p.grupos.length > 1 ? `<h4>${esc(g.nom)}</h4>` : '') + matLista(g.items, k); k += g.items.length; return h; }).join('');
        const largo = p.n > VISIBLES + 2;
        return `<div class="${largo ? 'cd-mat-corto' : ''}">${cuerpo}</div>
            <div class="cd-mat-pie">${largo ? `<button type="button" class="btn btn-sm btn-outline-primary" data-accion="mat-todo" aria-expanded="false"><i class="fas fa-chevron-down me-1"></i>Mostrar las ${p.n}</button>` : ''}
              <a class="cd-mat-mas" href="${esc(p.mas.href)}">${esc(p.mas.t)}<i class="fas fa-arrow-right ms-1"></i></a></div>`;
    }
    function matHtml(clave, titulo, intro, pestanas) {
        const ps = pestanas.filter(p => p.n);
        if (!ps.length) return '';
        const act = ps.find(p => p.id === matTabs[clave]) || ps[0];
        return `<section class="cd-mat" aria-label="${esc(titulo)}">
            <div class="cd-mat-cab"><div class="min-w-0"><h3>${dib('con-carpeta', 30)}${esc(titulo)}</h3><small>${esc(intro)}</small></div>
              <div class="cd-mat-tabs" role="tablist" aria-label="${esc(titulo)}">${ps.map(p => `<button type="button" role="tab" id="cd-mt-${clave}-${p.id}" aria-controls="cd-mp-${clave}-${p.id}" aria-selected="${p === act}" data-accion="mat-tab" data-mat="${clave}" data-tab="${p.id}">${icono(p.ic, 20)}<span>${esc(p.nom)}</span><b>${p.n}</b></button>`).join('')}</div></div>
            ${ps.map(p => `<div class="cd-mat-panel" role="tabpanel" id="cd-mp-${clave}-${p.id}" aria-labelledby="cd-mt-${clave}-${p.id}"${p === act ? '' : ' hidden'}>${matPanel(p)}</div>`).join('')}
          </section>`;
    }
    function guiasMat(secciones, temas) {
        const orden = (temas || []).map(x => x.t), pos = g => { const i = orden.indexOf(g.tema); return i < 0 ? 999 : i; };
        return secciones.flatMap(s => deRuta(MAT.guias[s])).map((g, k) => ({g, k})).sort((a, b) => pos(a.g) - pos(b.g) || a.k - b.k)
            .map(({g}) => { const i = orden.indexOf(g.tema), leida = !!prog.g[g.id];
                return {href: conRuta(g.u), ic: 'fa-book-open', t: g.t, hecho: leida, r: g.r,
                    sub: [i >= 0 ? `Lección ${i + 1}` : (temas ? 'Lectura de la unidad' : ''), leida ? 'Leída' : ''].filter(Boolean).join(' · ')}; });
    }
    function normasMat(comps) {
        const vistos = new Set(), normas = [], men = [];
        const poner = (lista, n, ic, oficial) => {
            if (vistos.has(n.p)) return;
            vistos.add(n.p);
            const k = fichaDe[n.p], hecha = !!(k && k in prog.pr);
            lista.push({href: n.p, ic, t: n.t, sub: n.n + (hecha ? ` · Presentación hecha (${prog.pr[k]}%)` : ''), hecho: hecha,
                extras: [{href: orbitaDe(n.p), ic: 'fa-atom', t: 'Órbita'}, oficial]});
        };
        comps.forEach(c => (NORMAS_U[c] || []).forEach(n => poner(normas, n, 'fa-scale-balanced', {href: n.x, ic: 'fa-scroll', t: 'Texto oficial'})));
        comps.forEach(c => (MEN_U[c] || []).forEach(n => poner(men, n, 'fa-landmark', {href: n.x, ic: 'fa-file-pdf', t: 'PDF oficial', ext: true})));
        return [{nom: 'Normas (presentación interactiva y texto oficial)', items: normas}, {nom: 'Documentos del MEN (presentación y PDF oficial)', items: men}].filter(g => g.items.length);
    }
    function docsMat() {
        const grupos = [];
        deRuta(MAT.docs).forEach(d => {
            let g = grupos.find(x => x.nom === d.cat);
            if (!g) grupos.push(g = {nom: d.cat, items: []});
            g.items.push({href: conRuta(d.u), ic: 'fa-file-lines', t: d.t, sub: 'Con explicación en palabras sencillas'});
        });
        return grupos;
    }
    function pestanasMat(guias, comps, guiasMas) {
        const n = gs => gs.reduce((a, g) => a + g.items.length, 0), gN = normasMat(comps), gD = docsMat();
        return [
            {id: 'guias', nom: 'Guías de estudio', ic: 'fa-book-open', n: guias.length, grupos: [{nom: '', items: guias}], mas: guiasMas},
            {id: 'normas', nom: 'Normas y MEN', ic: 'fa-scale-balanced', n: n(gN), grupos: gN, mas: {href: conRuta(raiz.dataset.urlNormas), t: 'Ver todas las normas del curso'}},
            {id: 'docs', nom: 'Documentos y manuales', ic: 'fa-folder-open', n: n(gD), grupos: gD, mas: {href: conRuta(raiz.dataset.urlDocumentos), t: 'Ver todos los documentos con su explicación'}},
        ];
    }
    const materialUnidad = c => matHtml(c.id, 'Material de la unidad', 'Las guías de estudio, las normas y los documentos de esta unidad, a la mano antes de empezar.',
        pestanasMat(guiasMat([c.id], temasC(c)), [c.id], {href: conRuta(raiz.dataset.urlGuias) + '#sec-' + c.id, t: 'Ver todas las guías del curso'}));
    const materialCurso = r => matHtml('curso', 'Material del curso', 'Cómo es el concurso, las normas de todas las unidades y los documentos de la convocatoria.',
        pestanasMat(guiasMat(['general']), r.componentes.map(c => c.id), {href: conRuta(raiz.dataset.urlGuias), t: 'Ver las guías de todas las unidades'}));

    async function pintarUnidad() {
        const r = rutaAct(), i = r.componentes.findIndex(c => c.id === unidad), caja = $('#cd-unidad');
        if (i < 0) { unidad = null; return mostrar(); }
        const c = r.componentes[i];
        caja.innerHTML = '<div class="text-muted small"><i class="fas fa-spinner fa-spin me-1"></i>Cargando la unidad…</div>';
        const qs = await cargar(ruta);
        nivelAct = estadNivel(qs).act;
        const ts = temasC(c);
        const lecs = ts.map(x => ({x, titulo: x.t, n: nivel(x.k), h: (prog.t[x.k] || {}).h || [], pasos: pasosTema(x, qs)}));
        const usados = new Set(ts.flatMap(x => LEC.tema[x.t] || []));
        const extra = (LEC.unidad[c.id] || []).filter(k => !usados.has(k));
        if (extra.length) lecs.push({extra: true, titulo: 'Normas y documentos del MEN de esta unidad', pasos: extra.flatMap(k => [...pasosFicha(k), ...pasosTexto(k)])});
        const todos = lecs.flatMap(l => l.pasos.filter(cuenta).map(p => ({p, l})));
        const hechos = todos.filter(o => o.p.hecho).length;
        const sig = todos.find(o => !o.p.hecho);
        sigPaso = sig ? sig.p : null;
        const nqU = qs.filter(q => q.c === c.id).length, hu = prog.u[c.id] || [], u = ultimo(hu);
        const ant = r.componentes[i - 1], sigU = r.componentes[i + 1];
        const sigAnt = `<div class="cd-u-sigant">
              ${ant ? `<a class="btn btn-outline-secondary btn-sm" href="${urlUnidad(ant.id)}" data-unidad="${esc(ant.id)}"><i class="fas fa-chevron-left me-1"></i>Unidad ${i}: ${esc(ant.nombre)}</a>` : '<span></span>'}
              ${sigU ? `<a class="btn btn-outline-secondary btn-sm" href="${urlUnidad(sigU.id)}" data-unidad="${esc(sigU.id)}">Unidad ${i + 2}: ${esc(sigU.nombre)}<i class="fas fa-chevron-right ms-1"></i></a>` : ''}
            </div>`;
        pintarLado();
        if (!lecs.length && !nqU) {
            const otra = r.componentes.find(x => !enPrep(x));
            caja.innerHTML = `<nav class="cd-k-migas" aria-label="Ubicación"><a href="${urlCurso()}" data-accion="modulo">Concurso docente: ${esc(r.nombre)}</a><i class="fas fa-chevron-right"></i><span>Unidad ${i + 1}</span></nav>
                <h2 class="cd-k-h">${img(DIB.u[c.id], 44, 'me-2')}Unidad ${i + 1}: ${esc(c.nombre)}</h2>
                ${materialUnidad(c)}
                <div class="cd-u-prep"><i class="fas fa-person-digging"></i><div><h3>Esta unidad está en preparación</h3>
                  <p>Estamos escribiendo sus guías, videos y preguntas. Mientras tanto, avance en las demás unidades de su capacitación: razonamiento cuantitativo, lectura crítica, normas y juicio situacional son comunes a todos los cargos y también cuentan en la prueba escrita.</p>
                  ${otra ? `<a class="btn btn-primary btn-sm" href="${urlUnidad(otra.id)}" data-unidad="${esc(otra.id)}">Ir a la unidad ${r.componentes.indexOf(otra) + 1}: ${esc(otra.nombre)}<i class="fas fa-chevron-right ms-1"></i></a>` : ''}
                  <a class="btn btn-outline-secondary btn-sm" href="${urlCurso()}" data-accion="modulo">Volver al curso</a></div></div>
                ${sigAnt}`;
            return;
        }
        caja.innerHTML = `<nav class="cd-k-migas" aria-label="Ubicación"><a href="${urlCurso()}" data-accion="modulo">Concurso docente: ${esc(r.nombre)}</a><i class="fas fa-chevron-right"></i><span>Unidad ${i + 1}</span></nav>
            <div class="cd-u-tit"><h2 class="cd-k-h">${img(DIB.u[c.id], 44, 'me-2')}Unidad ${i + 1}: ${esc(c.nombre)}</h2>
              <a class="btn btn-outline-primary btn-sm" href="${raiz.dataset.urlCuadernillo.replace('RUTA', ruta).replace('COMP', c.id)}" target="_blank" rel="noopener" title="Guías, práctica y clave de la unidad para imprimir o guardar en PDF"><i class="fas fa-print me-1"></i>Cuadernillo</a></div>
            <div class="cd-k-dom">Dominio de la unidad: <b>${pctComp(c)}%</b> <span class="text-muted">· ${hechos} de ${todos.length} pasos hechos · ${nqU} preguntas</span></div>
            ${c.nota ? `<div class="cd-u-nota"><i class="fas fa-circle-info mt-1"></i><span>${esc(c.nota)}</span></div>` : ''}
            ${materialUnidad(c)}
            ${leyenda()}
            <div class="cd-uk-fila grande">${ts.map(cuadro).join('')}${estrella(c, nqU)}</div>
            ${sig ? `<div class="cd-sigk"><span class="cd-sigk-ic">${icono(sig.p.ic, 38)}</span>
                <div class="flex-grow-1 min-w-0"><small class="cd-k-etq">A continuación para usted</small><b>${esc(sig.p.nom)}${sig.p.sub ? ': ' + esc(sig.p.sub) : ''}</b>
                  <small class="d-block text-muted">${sig.l.extra ? esc(sig.l.titulo) : `Lección ${lecs.indexOf(sig.l) + 1}: ${esc(sig.l.titulo)}`}</small></div>
                <button type="button" class="btn btn-primary" data-accion="continuar">Continuar<i class="fas fa-chevron-right ms-1"></i></button></div>`
              : `<div class="cd-sigk listo"><span class="cd-sigk-ic"><i class="fas fa-crown"></i></span>
                <div class="flex-grow-1 min-w-0"><b>¡Completó todos los pasos de la unidad!</b><small class="d-block text-muted">Haga la prueba de la unidad para ganar la estrella.</small></div>
                <button type="button" class="btn btn-primary" data-accion="comp" data-comp="${esc(c.id)}" ${nqU ? '' : 'disabled'}><i class="fas fa-star me-1"></i>Prueba de la unidad</button></div>`}
            ${lecs.map(lecHtml).join('')}
            <section class="cd-lk prueba" id="cd-lec-prueba">
              <header class="cd-lk-cab"><span class="cd-estrella grande ${u === null ? '' : u >= 80 ? 'hecha' : 'intento'}" aria-hidden="true"><i class="fas fa-star"></i></span>
                <div class="min-w-0 flex-grow-1"><small class="cd-k-etq">Para cerrar la unidad</small><h3>Prueba de la unidad</h3>
                  <small class="text-muted">10 preguntas de toda la unidad. Con 80% o más gana la estrella; cuenta para el dominio de cada tema con 2 o más preguntas.</small></div></header>
              <div class="cd-lk-pie">${hu.length ? `<div class="cd-u-hist mb-2">Mis resultados: ${hu.map(x => `<span class="cd-chip ${x >= 80 ? 'bien' : x >= 60 ? 'medio' : 'bajo'}">${x}%</span>`).join(' ')}</div>` : ''}
                <button type="button" class="btn btn-primary" data-accion="comp" data-comp="${esc(c.id)}" ${nqU ? '' : 'disabled'}><i class="fas fa-star me-1"></i>${hu.length ? 'Hacer otra vez' : 'Empezar la prueba'}</button></div>
            </section>
            ${sigAnt}`;
    }
    function mostrar() {
        raiz.classList.toggle('en-unidad', !!unidad);
        const act = $('#cd-exp-actual'); if (act) act.textContent = rutaAct().nombre;
        ponerFoco(false);
        $('#cd-prueba').classList.add('d-none');
        $('#cd-panel').classList.toggle('d-none', !!unidad || crear);
        $('#cd-unidad').classList.toggle('d-none', !unidad);
        $('#cd-crear').classList.toggle('d-none', !crear || !!unidad);
        ladoAbierto = false;
        pintarLado(); pintarTira();
        return unidad ? pintarUnidad() : crear ? pintarCrear() : pintarPanel();
    }
    function irA(u) {
        if (prueba && prueba.reloj) clearInterval(prueba.reloj);
        prueba = null; unidad = u; crear = false;
        history.pushState({u}, '', u ? urlUnidad(u) : urlCurso());
        window.scrollTo(0, 0);
        return mostrar();
    }
    window.addEventListener('popstate', () => {
        const m = location.pathname.match(/\/unidad\/([^/]+)\/([^/]+)\/?$/);
        if (prueba && prueba.reloj) clearInterval(prueba.reloj);
        prueba = null;
        const mc = location.pathname.match(/\/curso\/([^/]+)\/?$/);
        if (m && RUTAS.some(x => x.id === m[1])) { ruta = m[1]; unidad = decodeURIComponent(m[2]); } else unidad = null;
        crear = !unidad && location.hash === '#crear';
        if (mc && RUTAS.some(x => x.id === mc[1])) ruta = mc[1];
        mostrar();
    });
    // Menú «Escoja qué capacitación quiere tomar» y barra lateral plegable.
    const menuExp = () => $('#cd-explorar-menu'), botonExp = () => $('[data-accion="explorar"]');
    function activarGrupo(id) {
        raiz.querySelectorAll('[data-grupo]').forEach(x => { const si = x.dataset.grupo === id; x.classList.toggle('activa', si); x.setAttribute('aria-selected', String(si)); });
        raiz.querySelectorAll('[data-grupo-cuerpo]').forEach(x => { x.hidden = x.dataset.grupoCuerpo !== id; });
    }
    function cerrarExplorar() { const m = menuExp(); if (m && !m.hidden) { m.hidden = true; botonExp().setAttribute('aria-expanded', 'false'); } }
    let plegado = false;
    try { plegado = localStorage.getItem('cd-lado-plegado') === '1'; } catch (e) { plegado = false; }
    raiz.classList.toggle('lado-plegado', plegado);

    // --- Prueba (práctica, repaso o simulacro) -----------------------------------------------------------------------
    // Toda práctica empieza con una portada («¿Todo listo para practicar?» y el botón «Vamos»); el reloj corre desde «Vamos».
    function empezar(modo, qs, opc = {}) {
        if (!qs.length) return;
        if (prueba && prueba.reloj) clearInterval(prueba.reloj);
        prueba = {modo, idx: 0, inicio: 0, hasta: 0, seg: opc.seg || 0, listo: false, titulo: opc.titulo || '',
            reto: opc.reto || '', comp: opc.comp || '', plan: !!opc.plan, cnsc: opc.cnsc || '', dominio: opc.dominio || (opc.reto ? 'reto' : modo === 'simulacro' ? 'sim' : ''),
            items: qs.map(q => ({q, orden: mezclar([0, 1, 2, 3]), resp: null}))};
        $('#cd-panel').classList.add('d-none'); $('#cd-unidad').classList.add('d-none'); $('#cd-crear').classList.add('d-none'); $('#cd-prueba').classList.remove('d-none');
        ladoAbierto = false; ponerFoco(false); if (piz) piz.limpiar();
        pintarLado(); pintarPortada();
        $('.cd-k').scrollIntoView({behavior: 'smooth', block: 'start'});
    }
    async function empezarReto(comp, tema) {
        const qs = banco[ruta] || await cargar(ruta), sel = priorizarQs(qs.filter(q => q.c === comp && q.t === tema)).slice(0, 5);
        if (sel.length) empezar('practica', sel, {titulo: 'Reto · ' + tema, reto: comp + '|' + tema, comp});
    }
    const PERSONAJE = {matematicas: 'docente-matematicas', coordinador: 'coordinadora', rector: 'rector'};
    function pintarPortada() {
        const P = prueba, n = P.items.length, sim = P.modo === 'simulacro';
        let titulo = P.titulo, aviso = '', h3 = '¿Todo listo para practicar?', sub = '¡Vamos, demuestre lo que sabe!', expr = 'explica';
        if (P.reto) {
            const nv = nivel(P.reto);
            titulo = P.items[0].q.t;
            aviso = nv === 4 ? 'Ya tiene el dominio de este tema: este reto es de repaso y le ayuda a mantener el nivel.'
                : `Va en «${NIVELES[nv].nombre}». ${metaReto(P.reto, n)}`;
            if (nv === 4) expr = 'sorpresa';
        } else if (P.dominio === 'unidad') {
            titulo = 'Prueba de la unidad: ' + nombreComp(P.comp);
            h3 = '¿Todo listo para la prueba de la unidad?'; sub = 'Preguntas de todos los temas de la unidad.';
            aviso = 'Con 80% o más gana la estrella de la unidad. Cuenta para el dominio de cada tema con 2 o más preguntas.';
        } else if (sim) {
            h3 = '¿Todo listo para el simulacro?'; expr = 'piensa';
            sub = P.seg ? `Tiene ${Math.round(P.seg * n / 60)} minutos (${coma(P.seg / 60)} min por pregunta), como en la prueba escrita.` : 'Sin tiempo: tómese el que necesite.';
            aviso = 'Las respuestas y el porqué de cada opción se ven al final, como en la prueba real.';
        } else if (P.plan) aviso = 'Es el cuestionario de su plan: al terminar queda marcado el día.';
        const pj = rutaAct().personaje || PERSONAJE[ruta];
        $('#cd-prueba').innerHTML = `<div class="cd-portada">
            <div class="cd-portada-cab"><button type="button" class="btn btn-sm btn-outline-secondary" data-accion="salir"><i class="fas fa-arrow-left me-1"></i>Volver</button><h2>${esc(titulo)}</h2></div>
            <div class="cd-portada-azul">
              ${aviso ? `<div class="cd-portada-aviso"><i class="fas fa-circle-info"></i><span>${esc(aviso)}</span></div>` : ''}
              <h3>${h3}</h3><p>${esc(sub)}</p>
              <div class="cd-portada-n">${n} ${n === 1 ? 'pregunta' : 'preguntas'}</div>
              <div class="cd-portada-arte" aria-hidden="true"><span class="f1"></span><span class="f2"></span><span class="f3"></span><em class="s1">π</em><em class="s2">√</em><em class="s3">%</em><em class="s4">∑</em>
                ${pj && raiz.dataset.personajes ? `<img src="${raiz.dataset.personajes}personaje-${pj}-${expr}.webp" alt="">` : ''}</div>
            </div>
            <div class="cd-portada-pie"><span class="small text-muted">${sim ? 'Sin pistas, como en la prueba real.' : 'Puede pedir pistas en cada pregunta; si usa una, esa pregunta no suma al dominio (como en Khan Academy).'}</span>
              <button type="button" class="btn btn-primary btn-lg px-4" data-accion="vamos">Vamos</button></div>
          </div>`;
        const b = $('[data-accion="vamos"]'); if (b) b.focus({preventScroll: true});
    }
    function vamos() {
        const P = prueba; if (!P || !P.items || P.listo) return;
        P.listo = true; P.inicio = Date.now();
        if (P.seg) { P.hasta = Date.now() + P.seg * 1000 * P.items.length; P.reloj = setInterval(() => { if (Date.now() >= P.hasta) terminar(); else pintarReloj(); }, 1000); }
        pintarPrueba();
    }
    const fmt = ms => { const s = Math.max(0, Math.round(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
    function pintarReloj() { const r = $('#cd-reloj'); if (r && prueba) { const q = prueba.hasta - Date.now(); r.textContent = fmt(q); r.classList.toggle('poco', q < 300000); } }
    // Pistas como en Khan Academy: primero las escritas para la pregunta y luego se descartan dos opciones incorrectas
    // con su razón. Como en Khan Academy, responder bien con pista no suma al dominio y no sube la caja de repaso.
    function pistasDe(it) {
        if (it.pistas) return it.pistas;
        const q = it.q, letras = 'ABCD', l = (q.pi || []).map(x => ({t: x}));
        const malas = mezclar(it.orden.filter(o => o !== q.k && q.pq && q.pq[o])).slice(0, 2);
        malas.forEach(o => l.push({t: `Descarte la ${letras[it.orden.indexOf(o)]}: ${q.pq[o]}`, descarta: o}));
        return (it.pistas = l);
    }
    function partesEx(q) {
        const ex = q.ex || '', i = ex.search(/\n\s*\nFuente:/);
        return i < 0 ? {razon: ex, fuente: ''} : {razon: ex.slice(0, i).trim(), fuente: ex.slice(i).trim()};
    }
    // Después de responder: por qué la elegida es (o no es) la correcta, por qué la correcta sí y por qué no las otras.
    function porqueHtml(it) {
        const q = it.q, letras = 'ABCD', {razon, fuente} = partesEx(q);
        const fila = o => {
            const i = it.orden.indexOf(o), ok = o === q.k, mia = it.resp === o, propia = q.pq && q.pq[o];
            const r = ok ? [propia, razon].filter((x, j, l) => x && l.indexOf(x) === j).join(' ') : propia;
            return `<div class="cd-pq ${ok ? 'ok' : 'no'} ${mia ? 'mia' : ''}"><span class="l">${letras[i]}</span><div><b>${ok ? (mia ? 'Su respuesta es la correcta' : 'Esta es la correcta') : (mia ? 'Su respuesta no es la correcta' : 'No es la correcta')}</b>${r ? ' · ' + texto(r) : ''}</div></div>`;
        };
        if (!q.pq || !q.pq.length) return `${razon ? `<div class="mt-1">${texto(razon)}</div>` : ''}${fuente ? `<div class="cd-pq-fuente">${texto(fuente)}</div>` : ''}`;
        const primero = it.resp !== null && it.resp !== q.k ? [it.resp, q.k] : [q.k];
        const otras = it.orden.filter(o => !primero.includes(o));
        return `<div class="cd-porque">${primero.map(fila).join('')}
            <details class="cd-pq-otras"${it.resp === null ? ' open' : ''}><summary>Por qué no las otras (${otras.length})</summary>${otras.map(fila).join('')}</details>
            ${fuente ? `<div class="cd-pq-fuente">${texto(fuente)}</div>` : ''}</div>`;
    }

    // --- Modo foco: la pregunta ocupa toda la pantalla, sin menús; arriba salir y el avance, abajo los botones. ---------
    const caja = () => $('#cd-prueba');
    const PANTALLA = !!(document.fullscreenEnabled && document.documentElement.requestFullscreen);
    let piz = null;
    function ponerFoco(si) {
        const c = caja();
        c.classList.toggle('cm-juego', si); c.classList.toggle('cm-foco', si); c.classList.toggle('cd-foco', si);
        document.body.classList.toggle('cm-foco-on', si);
        if (!si) {
            c.classList.remove('piz-on');
            if (piz) { piz.abierta = false; piz.el.remove(); }
            if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
        }
    }
    // Pizarra para hacer cuentas: razonamiento cuantitativo y los saberes de matemáticas, física, química y naturales.
    const CON_CUENTAS = ['matematicas', 'fisica', 'quimica', 'naturales'];
    const conPizarra = q => !!q && (q.c === 'basicas' || (CON_CUENTAS.includes(ruta) && q.c === 'disciplinar'));
    function pizarra(abrirla) {
        if (!window.PizarraMano) return;
        if (!piz) { piz = window.PizarraMano.crear(); piz.idx = prueba ? prueba.idx : 0; }
        piz.abierta = abrirla == null ? !piz.abierta : abrirla;
        const c = caja();
        if (piz.abierta && !piz.el.isConnected) c.appendChild(piz.el);
        if (!piz.abierta) piz.el.remove();  // al cerrar se quita (los trazos se guardan hasta la siguiente pregunta)
        c.classList.toggle('piz-on', piz.abierta);
        const b = c.querySelector('.cm-f-cab [data-accion=pizarra]'); if (b) b.classList.toggle('activo', piz.abierta);
        if (piz.abierta) requestAnimationFrame(ajustarPizarra);
    }
    function ajustarPizarra() {
        const cab = caja().querySelector('.cm-f-cab');
        if (cab) piz.el.style.top = cab.offsetHeight + 'px';
        piz.redibujar();
    }
    document.addEventListener('fullscreenchange', () => {
        const i = caja() && caja().querySelector('[data-accion=pantalla] i');
        if (i) i.className = 'fas ' + (document.fullscreenElement ? 'fa-compress' : 'fa-expand');
    });
    // Un segmento por pregunta: verde, amarillo (con pista) o rojo; en el simulacro solo marca las respondidas.
    function segmentos(P, fin) {
        const sim = P.modo === 'simulacro' && !fin;
        return P.items.map((x, i) => {
            let m = '';
            if (x.resp !== null || fin) m = sim ? 'hecha' : x.resp !== x.q.k ? 'mal' : x.pv ? 'pista' : 'bien';
            if (i === P.idx && !fin) m += ' actual';
            return sim ? `<button type="button" class="${m}" data-ir="${i}" aria-label="Ir a la pregunta ${i + 1}"></button>` : `<span class="${m}"></span>`;
        }).join('');
    }
    function cabFoco(P, q, fin) {
        return `<header class="cm-f-cab">
            <button type="button" class="cm-f-ico" data-accion="salir" aria-label="Salir" title="Salir"><i class="fas fa-xmark"></i></button>
            <div class="cm-f-prog">${segmentos(P, fin)}</div>
            ${fin ? '' : `<span class="cm-j-n">${P.idx + 1}/${P.items.length}</span>`}
            ${!fin && P.hasta ? '<span class="cd-reloj" id="cd-reloj"></span>' : ''}
            ${!fin && conPizarra(q) && window.PizarraMano ? `<button type="button" class="cm-f-piz${piz && piz.abierta ? ' activo' : ''}" data-accion="pizarra" title="Abrir una pizarra para hacer procesos a mano">${dib('pru-pizarra-mano', 26) || '<i class="fas fa-pen-ruler"></i>'}<span>Pizarra</span></button>` : ''}
            ${PANTALLA ? `<button type="button" class="cm-f-ico" data-accion="pantalla" aria-label="Pantalla completa" title="Pantalla completa"><i class="fas ${document.fullscreenElement ? 'fa-compress' : 'fa-expand'}"></i></button>` : ''}
          </header>`;
    }

    function pintarPrueba() {
        const P = prueba, it = P.items[P.idx], q = it.q, sim = P.modo === 'simulacro';
        const resp = it.resp !== null, letras = 'ABCD';
        const opciones = it.orden.map((o, i) => {
            let cl = '';
            const descartada = !sim && !resp && (it.pistas || []).slice(0, it.pv || 0).some(p => p.descarta === o);
            if (sim) cl = it.resp === o ? 'elegida' : '';
            else if (resp) cl = o === q.k ? 'correcta' : it.resp === o ? 'mal' : 'apagada';
            else if (descartada) cl = 'descartada';
            return `<button class="cd-op ${cl}" data-op="${o}" ${(!sim && resp) || descartada ? 'disabled' : ''}><span class="l">${letras[i]}</span><span>${texto(q.o[o])}</span></button>`;
        }).join('');
        const respondidas = P.items.filter(x => x.resp !== null).length;
        const ps = sim ? [] : pistasDe(it), pv = it.pv || 0;
        const fb = !sim && resp ? `<div class="cd-fb ${it.resp === q.k ? 'bien' : 'mal'}"><b>${it.resp === q.k ? `<i class="fas fa-check me-1"></i>¡Correcto${pv ? ', con ayuda de ' + (pv === 1 ? 'una pista' : pv + ' pistas') : ''}!${pv ? '<small class="d-block fw-normal">Con pista no suma al dominio: cuando la responda sin ayuda, sí contará.</small>' : ''}` : `<i class="fas fa-xmark me-1"></i>La respuesta es la ${letras[it.orden.indexOf(q.k)]}.`}</b>${porqueHtml(it)}${guiaDe(q) ? `<a class="cd-fb-guia" href="${guiaDe(q)}" target="_blank" rel="noopener"><i class="fas fa-book-open me-1"></i>Estudiar la guía de ${esc(q.t)}</a>` : ''}</div>` : '';
        const pistaBtn = !sim && !resp && pv < ps.length ? `<button class="btn btn-outline-warning cd-f-pista" data-accion="pista">${dib('pru-pista', 24, 'me-1')}${pv ? 'Otra pista' : 'Pedir una pista'} (${pv + 1} de ${ps.length})</button>` : '';
        const pistasHtml = !sim && pv ? `<div class="cd-pistas">${ps.slice(0, pv).map((p, i) => `<div class="cd-pista">${dib('pru-pista', 26, 'me-1')}<b>Pista ${i + 1}.</b> ${texto(p.t)}</div>`).join('')}</div>` : '';
        const ultima = P.idx >= P.items.length - 1;
        ponerFoco(true);
        caja().innerHTML = `${cabFoco(P, q)}
          <div class="cm-f-cuerpo"><article class="cm-f-hoja cd-preg">
            <div class="cm-f-tema"><span class="cm-f-chip">${esc(P.titulo || nombreComp(q.c))}</span>
              <span>${esc(nombreComp(q.c))}${q.t ? ' · ' + esc(q.t) : ''} · ${q.d === 4 ? '<span class="cd-experto"><i class="fas fa-crown me-1"></i>experto</span>' : ['', 'fácil', 'media', 'difícil'][q.d] || ''}</span></div>
            ${q.x ? `<div class="cd-contexto">${texto(q.x)}</div>` : ''}
            <div class="cd-enunciado">${texto(q.e)}</div>
            <div class="cd-ops">${opciones}</div>${pistasHtml}${fb}
            ${sim ? `<div class="cd-mapa">${P.items.map((x, i) => `<button data-ir="${i}" class="${x.resp !== null ? 'hecha' : ''} ${i === P.idx ? 'actual' : ''}">${i + 1}</button>`).join('')}</div>` : ''}
          </article></div>
          <footer class="cm-f-pie ${!sim && resp ? (it.resp === q.k ? 'bien' : 'mal') : ''}">
            <div class="cm-acciones">
              ${pistaBtn}
              <button class="btn btn-outline-secondary cd-f-ant" data-accion="ant" ${P.idx ? '' : 'disabled'} aria-label="Anterior"><i class="fas fa-chevron-left"></i></button>
              ${sim ? `<button class="btn btn-outline-success" data-accion="terminar">Terminar (${respondidas}/${P.items.length})</button>` : ''}
              ${!ultima ? `<button class="btn btn-primary cd-f-sig" data-accion="sig" ${!sim && !resp ? 'disabled' : ''}>Siguiente <i class="fas fa-arrow-right ms-1"></i></button>`
                : `<button class="btn btn-success cd-f-sig" data-accion="terminar" ${!sim && !resp ? 'disabled' : ''}>Ver resultados <i class="fas fa-flag-checkered ms-1"></i></button>`}
            </div>
          </footer>`;
        // La pizarra se limpia en cada pregunta y sigue abierta si la estaba usando (solo donde hay cuentas).
        if (piz) {
            if (P.idx !== piz.idx) { piz.limpiar(); piz.idx = P.idx; }
            if (piz.abierta && conPizarra(q)) { caja().appendChild(piz.el); caja().classList.add('piz-on'); requestAnimationFrame(ajustarPizarra); }
            else caja().classList.remove('piz-on');
        }
        if (P.idx !== P.vista) { P.vista = P.idx; caja().querySelector('.cm-f-cuerpo').scrollTop = 0; }
        else if (!sim && resp) { const f = caja().querySelector('.cd-fb'); if (f) f.scrollIntoView({block: 'nearest'}); }
        pintarReloj();
    }
    function anotar(q, bien, conPista) {
        const s = prog.p[q.id] = prog.p[q.id] || {c: 0, n: '', a: 0, i: 0};
        s.i++;
        if (bien && conPista) { s.n = sumarDias(HOY, 1); prog.dias[HOY] = (prog.dias[HOY] || 0) + 1; return; }   // con pista: se repasa mañana
        if (bien) s.a++;
        s.c = bien ? Math.min(5, s.c + 1) : 0;
        s.n = sumarDias(HOY, bien ? DIAS_CAJA[s.c] || 30 : 1);
        prog.dias[HOY] = (prog.dias[HOY] || 0) + 1;
    }
    function responder(o) {
        const it = prueba.items[prueba.idx];
        if (prueba.modo === 'simulacro') { it.resp = o; pintarPrueba(); return; }
        if (it.resp !== null) return;
        it.resp = o; anotar(it.q, o === it.q.k, (it.pv || 0) > 0); guardar(); pintarPrueba();
    }
    // Modelos de prueba escrita por convocatoria. 2026: Anexo Técnico (numeral 2.1). 2016: Decreto 915 de 2016,
    // art. 2.4.1.1.11 (mínimo 70 docentes y 80 directivos). 2009: guía de orientación CNSC-ICFES (aptitudes, saberes del área
    // y psicotécnica; la guía no fija aquí un mínimo). Las preguntas son siempre las propias de mcolegio.
    const blandas = c => c === 'situacional' || c === 'convivencia';
    const MODELOS_CNSC = {
        '2026': {id: '2026', corto: 'modelo 2026', nombre: 'Convocatoria 2026 (Anexo Técnico)', min: [60, 70],
                 bloques: ['Lectura crítica', 'Razonamiento cuantitativo', 'Competencias blandas', 'Saberes disciplinares y pedagógicos'],
                 de: c => c === 'lectura' ? 0 : c === 'basicas' ? 1 : blandas(c) ? 2 : 3},
        '2016': {id: '2016', corto: 'modelo 2016', nombre: 'Convocatorias 339 a 425 de 2016 (Decreto 915 de 2016)', min: [70, 80],
                 bloques: ['Lectura crítica', 'Razonamiento cuantitativo', 'Competencias blandas: liderazgo, ética, trabajo en equipo y ciudadanía', 'Competencias pedagógicas y saberes de la disciplina'],
                 de: c => c === 'lectura' ? 0 : c === 'basicas' ? 1 : blandas(c) ? 2 : 3},
        '2009': {id: '2009', corto: 'modelo 2009', nombre: 'Concurso 2009 (guía CNSC-ICFES)', min: null,
                 bloques: ['Aptitud numérica', 'Aptitud verbal', 'Pruebas básicas del área', 'Psicotécnica (juicio situacional)'],
                 de: c => c === 'basicas' ? 0 : c === 'lectura' ? 1 : blandas(c) ? 3 : 2},
    };
    const DIRECTIVOS = ['coordinador', 'rector', 'rural'];
    function cnscHtml(P) {
        const M = MODELOS_CNSC[P.cnsc] || MODELOS_CNSC['2026'];
        const b = M.bloques.map(() => [0, 0]);
        P.items.forEach(it => { const x = b[M.de(it.q.c)]; x[1]++; if (it.resp === it.q.k) x[0]++; });
        const bien = b.reduce((s, x) => s + x[0], 0), pct = Math.round(bien / P.items.length * 100);
        const dir = DIRECTIVOS.includes(ruta), minimo = M.min ? M.min[dir ? 1 : 0] : 0, ok = !M.min || pct >= minimo;
        const cab = M.min
            ? `<b><i class="fas ${ok ? 'fa-circle-check' : 'fa-triangle-exclamation'} me-1"></i>${ok ? 'Alcanzaría' : 'Todavía no alcanzaría'} el mínimo de la prueba eliminatoria</b>
               del ${esc(M.corto)} (${minimo}/100 para ${dir ? 'directivos docentes' : 'docentes'}): su resultado fue ${pct}/100${ok ? '' : `, le faltan ${minimo - pct} puntos`}.`
            : `<b><i class="fas fa-clipboard-list me-1"></i>${esc(M.nombre)}</b>: su resultado fue ${pct}/100. Aquí no se fija un mínimo para ese modelo: mire sus resultados por bloque.`;
        return `<div class="cd-cnsc ${ok ? 'bien' : 'bajo'}">
            <div>${cab}</div>
            <table class="table table-sm mb-1 mt-2"><tbody>${M.bloques.map((nom, i) => b[i][1] ? `<tr><td>${i + 1}. ${nom}</td><td class="text-end"><b>${b[i][0]}/${b[i][1]}</b></td><td style="width:35%"><div class="cd-barra"><span style="width:${Math.round(b[i][0] / b[i][1] * 100)}%"></span></div></td></tr>` : '').join('')}</tbody></table>
            <small class="text-muted">Es una estimación con preguntas de mcolegio: la CNSC califica con su propia escala y su propia prueba.</small></div>`;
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
        // Dominio: el reto cuenta para su tema; la prueba de la unidad y el simulacro, para cada tema con 2 o más preguntas.
        const cambios = [];
        if (P.dominio) {
            const porT = {};
            for (const it of P.items) if (it.q.t) { const k = it.q.c + '|' + it.q.t, x = porT[k] = porT[k] || [0, 0, it.q.t]; x[1]++; if (it.resp === it.q.k && !it.pv) x[0] += 1; }
            for (const [k, [a, n, t]] of Object.entries(porT)) {
                if (P.dominio === 'reto' ? k !== P.reto : n < 2) continue;
                const antes = nivel(k); anotarTema(k, a / n * 100); cambios.push({t, antes, despues: nivel(k)});
            }
        }
        const pct = Math.round(bien / P.items.length * 100);
        if (P.dominio === 'unidad' && P.comp) prog.u[P.comp] = (prog.u[P.comp] || []).concat([pct]).slice(-6);
        // Plan de cuestionarios: queda el mejor resultado del día.
        if (P.plan && prog.plan[ruta]) {
            const h = prog.plan[ruta].h = prog.plan[ruta].h || {}, antes = h[HOY];
            if (!antes || bien / P.items.length >= antes[0] / antes[1]) h[HOY] = [bien, P.items.length];
        }
        guardar();
        const malas = P.items.filter(x => x.resp !== x.q.k);
        const letras = 'ABCD';
        const debil = Object.entries(comp).filter(([, [a, n]]) => n >= 3).sort((x, y) => x[1][0] / x[1][1] - y[1][0] / y[1][1])[0];
        caja().classList.remove('piz-on'); if (piz) { piz.abierta = false; piz.el.remove(); }
        caja().innerHTML = `${cabFoco(P, null, true)}<div class="cm-f-cuerpo"><div class="cm-f-hoja"><div class="cd-resultado">
            <div class="cd-res-cifra ${pct >= 80 ? 'bien' : pct >= 60 ? 'medio' : 'bajo'}">${pct}%</div>
            <div class="fw-bold">${bien} de ${P.items.length} correctas${sim ? ` · ${Math.round(seg / 60)} min` : ''}${P.items.some(x => x.pv && x.resp === x.q.k) ? ` <span class="small text-muted">(${P.items.filter(x => x.pv && x.resp === x.q.k).length} con pista: no suman al dominio)</span>` : ''}</div>
            ${P.cnsc ? cnscHtml(P) : ''}
            ${cambios.length ? `<div class="cd-cambios">${cambios.map(c => `<div class="${c.despues > c.antes ? 'sube' : c.despues < c.antes ? 'baja' : ''}"><span>${esc(c.t)}</span>${insignia(c.antes, true)}<i class="fas fa-arrow-right"></i>${insignia(c.despues)}${c.despues > c.antes && c.despues >= 2 ? '<b class="ms-1">¡Subió de nivel!</b>' : ''}</div>`).join('')}</div>` : ''}
            ${P.dominio === 'reto' && cambios.length && cambios[0].despues < 4 ? `<div class="small text-muted mt-1">${cambios[0].despues >= 3 ? 'Para «Dominado» necesita 90% o más en el próximo reto.' : 'Repase la guía del tema y vuelva a intentarlo: cada reto trae preguntas en otro orden.'}</div>` : ''}
            ${debil && !P.reto && debil[1][0] / debil[1][1] < 0.8 ? `<div class="small mt-1">Para reforzar: <b>${esc(nombreComp(debil[0]))}</b> (${Math.round(debil[1][0] / debil[1][1] * 100)}%).</div>` : ''}
            <table class="table table-sm mt-2 cd-res-tabla"><tbody>${Object.entries(comp).map(([c, [a, n]]) => `<tr><td>${esc(nombreComp(c))}</td><td class="text-end"><b>${a}/${n}</b></td><td style="width:40%"><div class="cd-barra"><span style="width:${Math.round(a / n * 100)}%"></span></div></td></tr>`).join('')}</tbody></table>
            <div class="d-flex flex-wrap gap-2 justify-content-center mt-2"><button class="btn btn-primary" data-accion="volver"><i class="fas ${unidad ? 'fa-list-check' : 'fa-house'} me-1"></i>${unidad ? 'Volver a la unidad' : 'Volver al inicio'}</button>
              ${P.reto ? `${guiaDe(P.items[0].q) ? `<a class="btn btn-outline-primary" href="${guiaDe(P.items[0].q)}"><i class="fas fa-book-open me-1"></i>Ver la guía</a>` : ''}<button class="btn btn-outline-success" data-accion="reto" data-comp="${esc(P.items[0].q.c)}" data-tema="${esc(P.items[0].q.t)}"><i class="fas fa-bolt me-1"></i>Otro reto</button>` : ''}
              ${malas.length ? `<button class="btn btn-warning" data-accion="rehacer"><i class="fas fa-rotate me-1"></i>${malas.length === 1 ? 'Practicar la que fallé' : `Practicar las ${malas.length} que fallé`}</button>` : ''}</div>
          </div>
          ${malas.length ? `<h3 class="h6 fw-bold mt-3">Revise las que falló</h3>${malas.map(it => `<div class="cd-revisa">
              ${it.q.x ? `<div class="cd-contexto small">${texto(it.q.x)}</div>` : ''}<div class="fw-semibold">${texto(it.q.e)}</div>
              <div class="small mt-1">${it.resp === null ? '<span class="text-muted">Sin responder.</span>' : `<span class="text-danger"><i class="fas fa-xmark me-1"></i>Usted (${'ABCD'[it.orden.indexOf(it.resp)]}): ${texto(it.q.o[it.resp])}</span>`}<br><span class="text-success"><i class="fas fa-check me-1"></i>Correcta (${'ABCD'[it.orden.indexOf(it.q.k)]}): ${texto(it.q.o[it.q.k])}</span></div>
              <div class="small">${porqueHtml(it)}</div>${guiaDe(it.q) ? `<a class="small" href="${guiaDe(it.q)}" target="_blank" rel="noopener"><i class="fas fa-book-open me-1"></i>Guía: ${esc(it.q.t)}</a>` : ''}</div>`).join('')}` : ''}
          </div></div>`;
        prueba = {modo: 'fin', malas: malas.map(x => x.q), reto: P.reto, comp: P.comp, dominio: P.dominio};
        pintarLado(); pintarTira();
    }
    function salir() {
        if (prueba && prueba.reloj) clearInterval(prueba.reloj);
        if (prueba && prueba.modo === 'simulacro' && prueba.listo && !confirm('¿Salir del simulacro? No se guardará.')) return;
        prueba = null;
        mostrar();
    }

    raiz.addEventListener('click', async e => {
        const gr = e.target.closest('[data-grupo]');
        if (gr) {
            activarGrupo(gr.dataset.grupo);
            return;
        }
        const un = e.target.closest('[data-unidad]');
        if (un && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); return irA(un.dataset.unidad); }
        const r = e.target.closest('[data-ruta]');
        // Escoger una capacitación: con Ctrl, Cmd o Mayús el enlace se abre en otra pestaña, como cualquier enlace.
        if (r) {
            if (e.ctrlKey || e.metaKey || e.shiftKey) return;
            e.preventDefault(); cerrarExplorar();
            const el = $('#cd-elegir'); if (el) el.remove();
            raiz.classList.remove('sin-elegir');
            ruta = r.dataset.ruta; prog.ruta = ruta; guardar(); return irA(null);
        }
        const op = e.target.closest('[data-op]');
        if (op && prueba && prueba.items) return responder(+op.dataset.op);
        const ir = e.target.closest('[data-ir]');
        if (ir && prueba && prueba.items) { prueba.idx = +ir.dataset.ir; return pintarPrueba(); }
        const b = e.target.closest('[data-accion]');
        if (!b) return;
        if (b.dataset.accion === 'explorar') {
            const m = menuExp(), abrir = m.hidden;
            m.hidden = !abrir; b.setAttribute('aria-expanded', String(abrir));
            // Abre en el cargo de la capacitación que está tomando (p. ej. «Directivos docentes»).
            const cu = abrir && m.querySelector(`[data-ruta="${ruta}"]`), gc = cu && cu.closest('[data-grupo-cuerpo]');
            if (gc) activarGrupo(gc.dataset.grupoCuerpo);
            return;
        }
        if (b.dataset.accion === 'plegar') {
            plegado = !plegado; raiz.classList.toggle('lado-plegado', plegado);
            try { localStorage.setItem('cd-lado-plegado', plegado ? '1' : '0'); } catch (err) { /* sin almacenamiento: solo por esta visita */ }
            return;
        }
        if (b.dataset.accion === 'lado-movil') {
            ladoAbierto = !ladoAbierto; $('#cd-lado').classList.toggle('abierto', ladoAbierto); b.setAttribute('aria-expanded', String(ladoAbierto));
            return;
        }
        if (b.dataset.accion === 'vamos') return vamos();
        if (b.dataset.accion === 'consejo') { consejo = (consejo + 1) % CONSEJOS.length; return pintarHoy(); }
        if (b.dataset.accion === 'modulo') { e.preventDefault(); return irA(null); }
        if (b.dataset.accion === 'crear') { e.preventDefault(); return irCrear(); }
        if (b.dataset.accion === 'ir-sim') {
            e.preventDefault();
            if (unidad || prueba) await irA(null);
            const d = $('#cd-desafio'); if (d) d.scrollIntoView({behavior: 'smooth', block: 'center'});
            return;
        }
        if (b.dataset.accion === 'mat-tab') {
            const caja = b.closest('.cd-mat');
            matTabs[b.dataset.mat] = b.dataset.tab;
            caja.querySelectorAll('[role=tab]').forEach(t => t.setAttribute('aria-selected', String(t === b)));
            caja.querySelectorAll('[role=tabpanel]').forEach(p => { p.hidden = p.id !== b.getAttribute('aria-controls'); });
            return;
        }
        if (b.dataset.accion === 'mat-todo') {
            const caja = b.closest('.cd-mat-panel').firstElementChild, abrir = caja.classList.contains('cd-mat-corto');
            caja.classList.toggle('cd-mat-corto', !abrir);
            b.setAttribute('aria-expanded', String(abrir));
            b.innerHTML = abrir ? '<i class="fas fa-chevron-up me-1"></i>Mostrar menos' : `<i class="fas fa-chevron-down me-1"></i>Mostrar las ${caja.querySelectorAll('li').length}`;
            return;
        }
        if (b.dataset.accion === 'continuar' && sigPaso) {
            if (sigPaso.reto) return empezarReto(sigPaso.c, sigPaso.t);
            if (sigPaso.ext) window.open(sigPaso.href, '_blank', 'noopener'); else location.href = sigPaso.href;
            return;
        }
        if (b.dataset.accion === 'pizarra') return pizarra();
        if (b.dataset.accion === 'pantalla') {
            if (document.fullscreenElement) document.exitFullscreen().catch(() => {}); else caja().requestFullscreen().catch(() => {});
            return;
        }
        const a = b.dataset.accion, qs = banco[ruta] || await cargar(ruta);
        // Se prefieren las que aún no ha visto o que falló; luego las demás.
        const priorizar = priorizarQs;
        if (a === 'plan-programar') { planProgramando = !planProgramando; pintarPlan(qs); const fm = $('#cd-plan-form'); if (fm) fm.scrollIntoView({behavior: 'smooth', block: 'nearest'}); return; }
        if (a === 'plan-usar-sugerido') { prog.plan[ruta] = Object.assign({}, SUGERIDO, {ini: HOY, h: {}}); planProgramando = false; guardar(); return pintarPanel(); }
        if (a === 'plan-guardar') { prog.plan[ruta] = leerPlanForm(prog.plan[ruta] || {h: {}}); planProgramando = false; guardar(); return pintarPanel(); }
        if (a === 'plan-sugerido') {
            if (!prog.plan[ruta]) { planProgramando = false; return pintarPlan(qs); }
            prog.plan[ruta] = Object.assign(prog.plan[ruta], SUGERIDO); planProgramando = false; guardar(); return pintarPanel();
        }
        if (a === 'plan-quitar') {
            if (!confirm('¿Quitar el plan de cuestionarios de este módulo? Se borra el registro de días cumplidos.')) return;
            delete prog.plan[ruta]; guardar(); return pintarPanel();
        }
        if (a === 'plan-hoy') {
            const pl = prog.plan[ruta], x = pl && planDia(pl, HOY, qs.length);
            if (!x || !x.n) return;
            const sel = seleccionPlan(qs, x.n), tit = `Plan · Semana ${x.sem} · Día ${x.dia}`;
            if (x.largo) empezar('simulacro', sel, {seg: conDef(pl).sl, titulo: tit + ' (largo)', plan: true});
            else empezar('practica', sel, {titulo: tit, plan: true, dominio: 'plan'});
            return;
        }
        if (a === 'mixta') empezar('practica', priorizar(qs).slice(0, 10), {titulo: 'Práctica rápida'});
        else if (a === 'reto') empezarReto(b.dataset.comp, b.dataset.tema);
        else if (a === 'comp') empezar('practica', priorizar(qs.filter(q => q.c === b.dataset.comp)).slice(0, 10), {titulo: 'Prueba de la unidad · ' + nombreComp(b.dataset.comp), dominio: 'unidad', comp: b.dataset.comp});
        else if (a === 'tema') empezar('practica', priorizar(qs.filter(q => q.c === b.dataset.comp && q.t === b.dataset.tema)).slice(0, 10), {titulo: b.dataset.tema});
        else if (a === 'repaso') empezar('practica', mezclar(qs.filter(q => { const s = prog.p[q.id]; return s && s.c < 5 && s.n && s.n <= HOY && s.a < s.i; })).slice(0, 20), {titulo: 'Repaso de falladas'});
        else if (a === 'armar') armarSimulacro(qs);
        else if (a === 'ensayo') ensayo(qs, b.dataset);
        else if (a === 'sim-cnsc') {
            // Simulacro tipo prueba escrita: los cuatro componentes del Anexo Técnico, en bloques y en ese orden.
            const n = Math.min(+(b.dataset.n || $('#cd-sim-n').value) || qs.length, qs.length), t = +(b.dataset.t || $('#cd-sim-t').value);
            const M = MODELOS_CNSC[b.dataset.modelo || ($('#cd-sim-modelo') ? $('#cd-sim-modelo').value : '2026')] || MODELOS_CNSC['2026'];
            const grupos = M.bloques.map(() => []);
            mezclar(qs).forEach(q => grupos[M.de(q.c)].push(q));
            const cuota = grupos.map((g, i) => Math.floor(n / 4) + (i < n % 4 ? 1 : 0));
            let sobra = 0;
            grupos.forEach((g, i) => { if (g.length < cuota[i]) { sobra += cuota[i] - g.length; cuota[i] = g.length; } });
            grupos.forEach((g, i) => { const extra = Math.min(sobra, g.length - cuota[i]); cuota[i] += extra; sobra -= extra; });
            const sel = [].concat(...grupos.map((g, i) => g.slice(0, cuota[i])));
            empezar('simulacro', sel, {seg: t, titulo: 'Simulacro tipo prueba escrita · ' + M.corto, cnsc: M.id});
        }
        else if (a === 'simulacro') {
            const n = +$('#cd-sim-n').value || qs.length, t = +$('#cd-sim-t').value;
            // Simulacro equilibrado: preguntas de todos los componentes en proporción a lo que hay en el banco.
            const porC = {}; mezclar(qs).forEach(q => (porC[q.c] = porC[q.c] || []).push(q));
            const sel = [], cs = Object.keys(porC);
            while (sel.length < Math.min(n, qs.length)) for (const c of cs) { if (porC[c].length && sel.length < n) sel.push(porC[c].shift()); }
            empezar('simulacro', mezclar(sel), {seg: t, titulo: 'Simulacro'});
        }
        else if (a === 'pista' && prueba && prueba.items) { const it = prueba.items[prueba.idx]; it.pv = Math.min(pistasDe(it).length, (it.pv || 0) + 1); pintarPrueba(); }
        else if (a === 'sig') { prueba.idx++; pintarPrueba(); }
        else if (a === 'ant') { prueba.idx--; pintarPrueba(); }
        else if (a === 'terminar') terminar();
        else if (a === 'salir' || a === 'volver') salir();
        else if (a === 'rehacer' && prueba && prueba.malas) empezar('practica', mezclar(prueba.malas), {titulo: 'Las que falló'});
    });
    document.addEventListener('click', e => { if (!e.target.closest('.cd-explorar')) cerrarExplorar(); });
    document.addEventListener('keydown', e => {
        if (e.key === 'Escape') { const m = menuExp(); if (m && !m.hidden) { cerrarExplorar(); botonExp().focus(); return; } }
        if (!prueba || !prueba.items || /input|select|textarea/i.test(e.target.tagName) || e.ctrlKey || e.metaKey || e.altKey) return;
        if (e.key === 'Escape' && piz && piz.abierta) { pizarra(false); return; }
        if (!prueba.listo) { if (e.key === 'Enter' && !/^(button|a)$/i.test(e.target.tagName)) { e.preventDefault(); vamos(); } return; }
        const n = 'abcd'.indexOf(e.key.toLowerCase());
        if (n >= 0) { const b = raiz.querySelectorAll('.cd-op')[n]; if (b && !b.disabled) b.click(); }
        else if ((e.key === 'Enter' && !/^(button|a)$/i.test(e.target.tagName)) || e.key === 'ArrowRight') { const b = raiz.querySelector('.cd-f-sig:not([disabled])'); if (b) { e.preventDefault(); b.click(); } }
    });
    raiz.addEventListener('change', e => {
        const uc = e.target.closest('[name="armar-c"]');
        if (uc) { const box = raiz.querySelector(`[data-temas-de="${CSS.escape(uc.value)}"]`); if (box) box.hidden = !uc.checked; return; }
        if (e.target.id === 'cd-meta') { prog.meta = +e.target.value || 20; guardar(); pintarHoy(); }
        if (e.target.id === 'cd-nivel-sel') { const v = +e.target.value; if (v) prog.niv[ruta] = v; else delete prog.niv[ruta]; guardar(); pintarNivel(banco[ruta] || []); }
    });
    // El anillo de hoy se actualiza solo mientras estudia.
    let ultimoMin = -1;
    if (window.CDTiempo) window.CDTiempo.alCambiar(() => { const m = minDia(HOY); if (m !== ultimoMin) { ultimoMin = m; pintarTira(); if (!prueba) pintarHoy(); } });

    // Desde una guía: ?reto=<componente>&tema=<tema>&ruta=<ruta> abre el reto del tema (?practicar= hace 10 preguntas).
    const pedido = new URLSearchParams(location.search);
    const pr = raiz.dataset.rutaIni || pedido.get('ruta');
    if (pr && RUTAS.some(x => x.id === pr)) { ruta = pr; prog.ruta = ruta; }
    const comp = pedido.get('reto') || pedido.get('practicar');
    if (comp) {
        (async () => {
            const tema = pedido.get('tema') || '', esReto = !!pedido.get('reto');
            const r = RUTAS.find(x => x.id === ruta && x.componentes.some(c => c.id === comp)) || RUTAS.find(x => x.componentes.some(c => c.id === comp));
            if (r && r.id !== ruta) { ruta = r.id; prog.ruta = ruta; }
            // Al terminar el reto se vuelve a la página de la unidad del tema.
            if (r) { unidad = comp; history.replaceState({u: comp}, '', urlUnidad(comp)); }
            await mostrar();
            const qs = await cargar(ruta), sel = qs.filter(q => q.c === comp && (!tema || q.t === tema));
            if (!sel.length) return;
            if (esReto && tema) empezar('practica', mezclar(sel).slice(0, 5), {titulo: 'Reto · ' + tema, reto: comp + '|' + tema, comp});
            else empezar('practica', mezclar(sel).slice(0, 10), {titulo: tema || nombreComp(comp)});
        })();
    } else mostrar();
})();
