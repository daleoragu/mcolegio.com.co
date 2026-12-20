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
    const NORMAS_U = JSON.parse((document.getElementById('cd-normas-unidad') || {}).textContent || '{}');
    const MEN_U = JSON.parse((document.getElementById('cd-men-unidad') || {}).textContent || '{}');
    const LEC = JSON.parse((document.getElementById('cd-lecciones') || {}).textContent || 'null') || {tema: {}, unidad: {}, fichas: {}};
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
              <div class="cd-hoy-datos"><span><i class="fas fa-fire"></i><b>${r}</b> ${r === 1 ? 'día' : 'días'} de racha</span><span><i class="fas fa-clock"></i><b>${semana}</b> min esta semana</span></div>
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
    const insignia = (n, chica) => `<span class="cd-nivel ${NIVELES[n].id}${chica ? ' chica' : ''}" title="${NIVELES[n].nombre}"><i class="fas ${NIVELES[n].icono}"></i>${chica ? '' : NIVELES[n].nombre}</span>`;
    function filaTema(x, qs) {
        const n = nivel(x.k), g = GUIAS[x.k], nq = qs.filter(q => q.c === x.c && q.t === x.t).length;
        const h = (prog.t[x.k] || {}).h || [];
        return `<div class="cd-tema-fila">
            ${insignia(n, true)}
            <div class="cd-tema-nombre"><b>${esc(x.t)}</b><small>${NIVELES[n].nombre}${h.length ? ` · último reto ${h[h.length - 1]}%` : ''}</small></div>
            <div class="cd-tema-acc">
              ${g ? `<a href="${g.u}" class="cd-mini" title="Guía de ${esc(x.t)}"><i class="fas fa-book-open"></i><span>Guía</span></a>` : '<span class="cd-mini apagado" title="Guía en preparación"><i class="fas fa-book-open"></i><span>Guía</span></span>'}
              ${g && g.v ? `<a href="${g.u}#cd-ver" class="cd-mini ${prog.v[g.id] ? 'visto' : ''}" title="${prog.v[g.id] ? 'Video visto' : 'Ver el video'}"><i class="fas ${prog.v[g.id] ? 'fa-circle-check' : 'fa-circle-play'}"></i><span>Video</span></a>` : '<span class="cd-mini apagado" title="Video en preparación"><i class="fas fa-circle-play"></i><span>Video</span></span>'}
              <button class="cd-mini reto" data-accion="reto" data-comp="${x.c}" data-tema="${esc(x.t)}" ${nq ? '' : 'disabled'} title="Reto de ${Math.min(5, nq)} preguntas"><i class="fas fa-bolt"></i><span>Reto</span></button>
            </div></div>`;
    }
    function filasMen(comp) {
        const ns = MEN_U[comp] || [];
        if (!ns.length) return '';
        return `<details class="cd-lecciones men"><summary class="cd-lecciones-tit"><i class="fas fa-book-open me-1"></i>Referentes del MEN (${ns.length})</summary>` +
            ns.map(n => `<div class="cd-tema-fila norma">
            <span class="cd-nivel chica" title="Documento del MEN"><i class="fas fa-book-open"></i></span>
            <div class="cd-tema-nombre"><b>${esc(n.t)}</b><small>${esc(n.n)}</small></div>
            <div class="cd-tema-acc">
              <a href="${n.p}" class="cd-mini" title="Presentación de ${esc(n.t)}"><i class="fas fa-person-chalkboard"></i><span>Presentación</span></a>
              <a href="${esc(n.x)}" class="cd-mini" target="_blank" rel="noopener" title="Documento oficial (PDF)"><i class="fas fa-file-pdf"></i><span>PDF</span></a>
            </div></div>`).join('') + '</details>';
    }
    function filasNormas(comp) {
        const ns = NORMAS_U[comp] || [];
        if (!ns.length) return '';
        return `<details class="cd-lecciones"${comp === 'normativa' ? ' open' : ''}><summary class="cd-lecciones-tit"><i class="fas fa-scale-balanced me-1"></i>Lecciones de normas (${ns.length})</summary>` +
            ns.map(n => `<div class="cd-tema-fila norma">
            <span class="cd-nivel chica" title="Norma"><i class="fas fa-scale-balanced"></i></span>
            <div class="cd-tema-nombre"><b>${esc(n.t)}</b><small>${esc(n.n)}</small></div>
            <div class="cd-tema-acc">
              <a href="${n.p}" class="cd-mini" title="Presentación de ${esc(n.t)}"><i class="fas fa-person-chalkboard"></i><span>Presentación</span></a>
              <a href="${n.x}" class="cd-mini" title="Texto oficial de ${esc(n.t)}"><i class="fas fa-scroll"></i><span>Texto</span></a>
            </div></div>`).join('') + '</details>';
    }
    async function pintarPanel() {
        raiz.querySelectorAll('.cd-ruta').forEach(b => { b.classList.toggle('activa', b.dataset.ruta === ruta); b.setAttribute('aria-selected', b.dataset.ruta === ruta); });
        RUTAS.forEach(x => { const e = raiz.querySelector(`[data-ruta-pct="${x.id}"]`); if (e) e.textContent = dominio(x).pct + '%'; });
        pintarHoy();
        $('#cd-comps').innerHTML = '<div class="text-muted small"><i class="fas fa-spinner fa-spin me-1"></i>Cargando preguntas…</div>';
        const qs = await cargar(ruta), e = estad(qs), r = rutaAct(), D = dominio(r);
        pintarNivel(qs);
        pintarPlan(qs);
        const sims = prog.sim.filter(s => s.r === ruta), ult = sims[sims.length - 1];
        // Barra de dominio: un segmento por tema, del color de su nivel.
        $('#cd-dom-titulo').textContent = 'Dominio del módulo: ' + r.nombre;
        $('#cd-dom-pct').innerHTML = `<b>${D.pct}%</b> de dominio`;
        $('#cd-segmentos').innerHTML = D.ts.map(x => `<span class="${NIVELES[nivel(x.k)].id}" title="${esc(x.t)} · ${NIVELES[nivel(x.k)].nombre}"></span>`).join('');
        $('#cd-leyenda').innerHTML = NIVELES.slice().reverse().map((nv, i) => { const n = 4 - i; return `<span><i class="cd-punto ${nv.id}"></i>${nv.nombre} <b>${D.cuenta[n]}</b></span>`; }).join('');
        // Temas a practicar: los intentados más bajos primero, luego los que no ha empezado.
        const orden = D.ts.map(x => ({x, n: nivel(x.k), h: ((prog.t[x.k] || {}).h || []).slice(-1)[0] || 0}))
            .filter(o => o.n < 4).sort((a, b) => (a.n === 0) - (b.n === 0) || a.n - b.n || a.h - b.h).slice(0, 4);
        $('#cd-practicar-ya').innerHTML = orden.length ? `<div class="cd-ya"><b class="small"><i class="fas fa-bullseye me-1"></i>Temas a practicar</b>
            <div class="cd-ya-lista">${orden.map(o => `<button data-accion="reto" data-comp="${o.x.c}" data-tema="${esc(o.x.t)}">${insignia(o.n, true)}<span>${esc(o.x.t)}</span><i class="fas fa-bolt"></i></button>`).join('')}</div></div>`
            : (D.ts.length ? '<div class="cd-fb bien mt-2"><i class="fas fa-crown me-1"></i><b>¡Dominó todos los temas del módulo!</b> Haga un simulacro para mantenerse.</div>' : '');
        $('#cd-tarjetas').innerHTML = [
            [D.cuenta[4] + '<small> / ' + D.ts.length + '</small>', 'temas dominados'],
            [e.vistas + '<small> / ' + qs.length + '</small>', 'preguntas practicadas'],
            [e.pct === null ? '—' : e.pct + '<small>%</small>', 'de aciertos al practicar'],
            [ult ? Math.round(ult.a / ult.n * 100) + '<small>%</small>' : '—', 'en el último simulacro'],
        ].map(([c, t]) => `<div class="cd-tarjeta"><div class="cifra">${c}</div><div class="txt">${t}</div></div>`).join('');
        $('#cd-btn-repaso').innerHTML = `<i class="fas fa-rotate me-1"></i>Repasar falladas${e.repasar ? ` <span class="badge text-bg-light">${e.repasar}</span>` : ''}`;
        $('#cd-btn-repaso').disabled = !e.repasar;
        $('#cd-comps').innerHTML = r.componentes.map((c, i) => {
            const x = e.porComp[c.id] || {total: 0};
            const ts = (c.temas || []).map(t => ({c: c.id, t, k: c.id + '|' + t}));
            const pts = ts.reduce((s, y) => s + PUNTOS[nivel(y.k)], 0), pct = ts.length ? Math.round(pts / ts.length) : 0;
            return `<div class="cd-unidad">
                <div class="cd-unidad-cab"><span class="cd-unidad-n">Unidad ${i + 1}</span>
                  <div class="flex-grow-1"><a class="cd-unidad-link" href="${urlUnidad(c.id)}" data-unidad="${c.id}" title="Abrir la unidad con sus lecciones en orden"><b>${esc(c.nombre)}</b><i class="fas fa-chevron-right ms-1"></i></a><div class="small text-muted">${ts.length} temas · ${x.total} preguntas · ${pct}% de dominio</div></div>
                  <button class="btn btn-sm btn-outline-primary" data-accion="comp" data-comp="${c.id}" ${x.total ? '' : 'disabled'} title="10 preguntas de toda la unidad"><i class="fas fa-flag-checkered me-1"></i>Prueba de la unidad</button></div>
                <div class="cd-segmentos chico">${ts.map(y => `<span class="${NIVELES[nivel(y.k)].id}"></span>`).join('')}</div>
                ${ts.map(y => filaTema(y, qs)).join('')}
                ${filasNormas(c.id)}
                ${filasMen(c.id)}
              </div>`;
        }).join('');
        $('#cd-historial').innerHTML = sims.length ? `<table class="table table-sm cd-hist"><thead><tr><th>Fecha</th><th>Resultado</th><th>Tiempo</th><th>Por componente</th></tr></thead><tbody>${sims.slice(-8).reverse().map(s =>
            `<tr><td>${s.f.split('-').reverse().join('/')}</td><td><b>${s.a}/${s.n}</b> (${Math.round(s.a / s.n * 100)}%)</td><td>${Math.round(s.s / 60)} min</td><td>${Object.entries(s.comp).map(([c, [a, n]]) => `<span class="cd-chip" title="${esc(nombreComp(c))}">${esc(nombreComp(c).replace('Competencias básicas: ', ''))} ${Math.round(a / n * 100)}%</span>`).join(' ')}</td></tr>`).join('')}</tbody></table>`
            : '<div class="text-muted">Todavía no ha hecho simulacros en este módulo.</div>';
    }

    // --- Página de la unidad (como Khan Academy): lecciones en orden Guía → Video → Presentación → Texto → Reto -------
    let unidad = raiz.dataset.unidadIni || null, sigPaso = null;
    const urlUnidad = c => raiz.dataset.urlUnidad.replace('RUTA', ruta).replace('COMP', c);
    function pasosFicha(k) {
        const f = LEC.fichas[k], l = [];
        if (!f) return l;
        if (f.p) l.push({ic: 'fa-person-chalkboard', nom: 'Presentación', sub: f.t, href: f.p, hecho: k in prog.pr, det: k in prog.pr ? `Hecha · ${prog.pr[k]}%` : 'Interactiva'});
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
        l.push(g ? {ic: 'fa-book-open', nom: 'Guía', href: g.u, hecho: !!prog.g[g.id], det: prog.g[g.id] ? 'Leída' : 'Leer'}
            : {ic: 'fa-book-open', nom: 'Guía', nd: true, det: 'En preparación'});
        l.push(g && g.v ? {ic: 'fa-circle-play', nom: 'Video', href: g.u + '#cd-ver', hecho: !!prog.v[g.id], det: prog.v[g.id] ? 'Visto' : 'Con preguntas'}
            : {ic: 'fa-circle-play', nom: 'Video', nd: true, det: 'En preparación'});
        ks.forEach(k => l.push(...pasosFicha(k)));
        ks.forEach(k => l.push(...pasosTexto(k)));
        l.push({ic: 'fa-bolt', nom: 'Reto', reto: true, c: x.c, t: x.t, nd: !nq, hecho: n >= 3,
            det: !nq ? 'Sin preguntas aún' : h.length ? `${h[h.length - 1]}% · ${NIVELES[n].nombre}` : `${Math.min(5, nq)} pregunta${Math.min(5, nq) === 1 ? '' : 's'}`});
        return l;
    }
    const cuenta = p => !p.nd && !p.opcional;
    function pasoHtml(p) {
        const dentro = `<span class="cd-paso-ic"><i class="fas ${p.hecho ? 'fa-check' : p.ic}"></i></span>
            <span class="cd-paso-txt"><b>${esc(p.nom)}</b>${p.sub ? `<small class="sub">${esc(p.sub)}</small>` : ''}<small>${esc(p.det)}</small></span>`;
        const cl = [p.nd ? 'nd' : p.hecho ? 'hecho' : '', p.reto ? 'reto' : '', p === sigPaso ? 'sig' : ''].join(' ');
        if (p.nd) return `<li class="${cl}"><span title="${esc(p.det)}">${dentro}</span></li>`;
        if (p.reto) return `<li class="${cl}"><button type="button" data-accion="reto" data-comp="${esc(p.c)}" data-tema="${esc(p.t)}">${dentro}</button></li>`;
        return `<li class="${cl}"><a href="${esc(p.href)}"${p.ext ? ' target="_blank" rel="noopener"' : ''}>${dentro}</a></li>`;
    }
    async function pintarUnidad() {
        const r = rutaAct(), i = r.componentes.findIndex(c => c.id === unidad), caja = $('#cd-unidad');
        if (i < 0) { unidad = null; return mostrar(); }
        const c = r.componentes[i];
        caja.innerHTML = '<div class="text-muted small"><i class="fas fa-spinner fa-spin me-1"></i>Cargando la unidad…</div>';
        const qs = await cargar(ruta);
        nivelAct = estadNivel(qs).act;
        const ts = (c.temas || []).map(t => ({c: c.id, t, k: c.id + '|' + t}));
        const lecs = ts.map(x => ({x, titulo: x.t, n: nivel(x.k), h: (prog.t[x.k] || {}).h || [], pasos: pasosTema(x, qs)}));
        const usados = new Set(ts.flatMap(x => LEC.tema[x.t] || []));
        const extra = (LEC.unidad[c.id] || []).filter(k => !usados.has(k));
        if (extra.length) lecs.push({extra: true, titulo: 'Más lecciones de la unidad', pasos: extra.flatMap(k => [...pasosFicha(k), ...pasosTexto(k)])});
        const todos = lecs.flatMap(l => l.pasos.filter(cuenta).map(p => ({p, l})));
        const hechos = todos.filter(o => o.p.hecho).length;
        const sig = todos.find(o => !o.p.hecho);
        sigPaso = sig ? sig.p : null;
        const pts = ts.reduce((s, y) => s + PUNTOS[nivel(y.k)], 0), pct = ts.length ? Math.round(pts / ts.length) : 0;
        const cuentaN = [0, 0, 0, 0, 0]; ts.forEach(y => cuentaN[nivel(y.k)]++);
        const nqU = qs.filter(q => q.c === c.id).length, hu = prog.u[c.id] || [];
        const ant = r.componentes[i - 1], sigU = r.componentes[i + 1];
        caja.innerHTML = `<nav class="cd-u-migas" aria-label="Ubicación">
              <a href="${raiz.dataset.urlInicio}?ruta=${ruta}" data-accion="modulo"><i class="fas fa-arrow-left me-1"></i>${esc(r.nombre)}</a>
              <span class="text-muted">/</span><span>Unidad ${i + 1} de ${r.componentes.length}</span></nav>
            <header class="cd-u-cab">
              <div class="cd-u-tit"><span class="cd-unidad-n">Unidad ${i + 1}</span><h2>${esc(c.nombre)}</h2>
                <div class="small text-muted">${ts.length} lecciones · ${nqU} preguntas${extra.length ? ` · ${extra.length} lecturas más` : ''}</div></div>
              <div class="cd-u-dom">
                <div class="d-flex justify-content-between align-items-baseline mb-1"><span class="cd-dom-pct"><b>${pct}%</b> de dominio</span>
                  <small class="text-muted">${hechos} de ${todos.length} pasos hechos</small></div>
                <div class="cd-segmentos">${ts.map(y => `<span class="${NIVELES[nivel(y.k)].id}" title="${esc(y.t)} · ${NIVELES[nivel(y.k)].nombre}"></span>`).join('')}</div>
                <div class="cd-u-pasos-barra" title="Pasos hechos"><span style="width:${todos.length ? Math.round(hechos / todos.length * 100) : 0}%"></span></div>
                <div class="cd-leyenda">${NIVELES.slice().reverse().map((nv, j) => `<span><i class="cd-punto ${nv.id}"></i>${nv.nombre} <b>${cuentaN[4 - j]}</b></span>`).join('')}</div>
              </div>
              <div class="cd-u-acc">
                ${sig ? `<button class="btn btn-primary" data-accion="continuar"><i class="fas fa-play me-1"></i>Continuar: ${esc(sig.p.nom)} · ${esc(sig.l.titulo)}</button>`
                    : '<span class="cd-fb bien m-0 py-1"><i class="fas fa-crown me-1"></i>¡Completó todos los pasos de la unidad!</span>'}
                <button class="btn btn-outline-primary" data-accion="comp" data-comp="${c.id}" ${nqU ? '' : 'disabled'}><i class="fas fa-flag-checkered me-1"></i>Prueba de la unidad</button>
              </div>
            </header>
            <div class="cd-u-cuerpo">
              <aside class="cd-u-indice" aria-label="Lecciones de la unidad">
                ${lecs.map((l, j) => { const cs = l.pasos.filter(cuenta); return `<a href="#cd-lec-${j}">${l.extra ? '<span class="cd-nivel chica"><i class="fas fa-book-open"></i></span>' : insignia(l.n, true)}<span>${esc(l.titulo)}</span><small>${cs.filter(p => p.hecho).length}/${cs.length}</small></a>`; }).join('')}
                <a href="#cd-lec-prueba"><span class="cd-nivel chica"><i class="fas fa-flag-checkered"></i></span><span>Prueba de la unidad</span><small>${hu.length ? hu[hu.length - 1] + '%' : ''}</small></a>
              </aside>
              <div class="cd-u-lecs">
                ${lecs.map((l, j) => { const cs = l.pasos.filter(cuenta); return `<section class="cd-lec${l.extra ? ' extra' : ''}" id="cd-lec-${j}">
                  <div class="cd-lec-cab">${l.extra ? '<span class="cd-nivel chica"><i class="fas fa-book-open"></i></span>' : insignia(l.n, true)}
                    <div class="tit"><span class="cd-lec-n">${l.extra ? 'Normas y documentos del MEN de esta unidad' : 'Lección ' + (j + 1)}</span><b>${esc(l.titulo)}</b>
                      ${l.extra ? '' : `<small>${NIVELES[l.n].nombre}${l.h.length ? ` · último reto ${l.h[l.h.length - 1]}%` : ''}</small>`}</div>
                    <span class="cd-lec-cuenta ${cs.length && cs.every(p => p.hecho) ? 'lista' : ''}">${cs.filter(p => p.hecho).length}/${cs.length}</span></div>
                  <ol class="cd-pasos-l">${l.pasos.map(pasoHtml).join('')}</ol></section>`; }).join('')}
                <section class="cd-lec prueba" id="cd-lec-prueba">
                  <div class="cd-lec-cab"><span class="cd-nivel chica"><i class="fas fa-flag-checkered"></i></span>
                    <div class="tit"><span class="cd-lec-n">Para cerrar</span><b>Prueba de la unidad</b><small>10 preguntas de toda la unidad. Cuenta para el dominio de cada tema con 2 o más preguntas.</small></div></div>
                  ${hu.length ? `<div class="cd-u-hist">Mis resultados: ${hu.map(x => `<span class="cd-chip ${x >= 80 ? 'bien' : x >= 60 ? 'medio' : 'bajo'}">${x}%</span>`).join(' ')}</div>` : ''}
                  <button class="btn btn-primary mt-2" data-accion="comp" data-comp="${c.id}" ${nqU ? '' : 'disabled'}><i class="fas fa-flag-checkered me-1"></i>${hu.length ? 'Hacer otra vez' : 'Empezar la prueba'}</button>
                </section>
                <div class="cd-u-sigant">
                  ${ant ? `<a class="btn btn-outline-secondary btn-sm" href="${urlUnidad(ant.id)}" data-unidad="${ant.id}"><i class="fas fa-chevron-left me-1"></i>Unidad ${i}: ${esc(ant.nombre)}</a>` : '<span></span>'}
                  ${sigU ? `<a class="btn btn-outline-secondary btn-sm" href="${urlUnidad(sigU.id)}" data-unidad="${sigU.id}">Unidad ${i + 2}: ${esc(sigU.nombre)}<i class="fas fa-chevron-right ms-1"></i></a>` : ''}
                </div>
              </div>
            </div>`;
    }
    function mostrar() {
        raiz.classList.toggle('en-unidad', !!unidad);
        $('#cd-prueba').classList.add('d-none');
        $('#cd-panel').classList.toggle('d-none', !!unidad);
        $('#cd-unidad').classList.toggle('d-none', !unidad);
        return unidad ? pintarUnidad() : pintarPanel();
    }
    function irA(u) {
        if (prueba && prueba.reloj) clearInterval(prueba.reloj);
        prueba = null; unidad = u;
        history.pushState({u}, '', u ? urlUnidad(u) : raiz.dataset.urlInicio + '?ruta=' + ruta);
        window.scrollTo(0, 0);
        return mostrar();
    }
    window.addEventListener('popstate', () => {
        const m = location.pathname.match(/\/unidad\/([^/]+)\/([^/]+)\/?$/);
        if (prueba && prueba.reloj) clearInterval(prueba.reloj);
        prueba = null;
        if (m && RUTAS.some(x => x.id === m[1])) { ruta = m[1]; unidad = decodeURIComponent(m[2]); } else unidad = null;
        mostrar();
    });

    // --- Prueba (práctica, repaso o simulacro) -----------------------------------------------------------------------
    function empezar(modo, qs, opc = {}) {
        if (!qs.length) return;
        prueba = {modo, idx: 0, inicio: Date.now(), hasta: opc.seg ? Date.now() + opc.seg * 1000 * qs.length : 0, titulo: opc.titulo || '',
            reto: opc.reto || '', comp: opc.comp || '', plan: !!opc.plan, dominio: opc.dominio || (opc.reto ? 'reto' : modo === 'simulacro' ? 'sim' : ''),
            items: qs.map(q => ({q, orden: mezclar([0, 1, 2, 3]), resp: null}))};
        $('#cd-panel').classList.add('d-none'); $('#cd-unidad').classList.add('d-none'); $('#cd-prueba').classList.remove('d-none');
        if (prueba.hasta) prueba.reloj = setInterval(() => { if (Date.now() >= prueba.hasta) terminar(); else pintarReloj(); }, 1000);
        pintarPrueba(); raiz.scrollIntoView({behavior: 'smooth', block: 'start'});
    }
    const fmt = ms => { const s = Math.max(0, Math.round(ms / 1000)); return `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}`; };
    function pintarReloj() { const r = $('#cd-reloj'); if (r && prueba) { const q = prueba.hasta - Date.now(); r.textContent = fmt(q); r.classList.toggle('poco', q < 300000); } }
    // Pistas como en Khan Academy: primero las escritas para la pregunta y luego se descartan dos opciones incorrectas
    // con su razón. Responder bien con pista cuenta como medio acierto en el reto y no sube la caja de repaso.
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
        const pistasHtml = !sim && ps.length ? `<div class="cd-pistas">${ps.slice(0, pv).map((p, i) => `<div class="cd-pista"><i class="fas fa-lightbulb me-1"></i><b>Pista ${i + 1}.</b> ${texto(p.t)}</div>`).join('')}
            ${!resp && pv < ps.length ? `<button class="btn btn-sm btn-outline-warning" data-accion="pista"><i class="fas fa-lightbulb me-1"></i>${pv ? 'Otra pista' : 'Pedir una pista'} (${pv + 1} de ${ps.length})</button>` : ''}</div>` : '';
        const fb = !sim && resp ? `<div class="cd-fb ${it.resp === q.k ? 'bien' : 'mal'}"><b>${it.resp === q.k ? `<i class="fas fa-check me-1"></i>¡Correcto${pv ? ', con ayuda de ' + (pv === 1 ? 'una pista' : pv + ' pistas') : ''}!` : `<i class="fas fa-xmark me-1"></i>La respuesta es la ${letras[it.orden.indexOf(q.k)]}.`}</b>${porqueHtml(it)}${guiaDe(q) ? `<a class="cd-fb-guia" href="${guiaDe(q)}" target="_blank" rel="noopener"><i class="fas fa-book-open me-1"></i>Estudiar la guía de ${esc(q.t)}</a>` : ''}</div>` : '';
        $('#cd-prueba').innerHTML = `<div class="cd-barra-prueba">
            <button class="btn btn-sm btn-outline-secondary" data-accion="salir"><i class="fas fa-arrow-left me-1"></i>Salir</button>
            <span class="flex-grow-1 small fw-semibold">${esc(P.titulo)} · Pregunta ${P.idx + 1} de ${P.items.length}</span>
            ${P.hasta ? '<span class="cd-reloj" id="cd-reloj"></span>' : ''}
            ${sim ? `<button class="btn btn-sm btn-success" data-accion="terminar">Terminar (${respondidas}/${P.items.length})</button>` : ''}</div>
          <div class="cd-progreso"><span style="width:${Math.round((sim ? respondidas : P.idx + (resp ? 1 : 0)) / P.items.length * 100)}%"></span></div>
          <div class="cd-preg">
            <div class="cd-etq">${esc(nombreComp(q.c))}${q.t ? ' · ' + esc(q.t) : ''} · ${q.d === 4 ? '<span class="cd-experto"><i class="fas fa-crown me-1"></i>experto</span>' : ['', 'fácil', 'media', 'difícil'][q.d] || ''}</div>
            ${q.x ? `<div class="cd-contexto">${texto(q.x)}</div>` : ''}
            <div class="cd-enunciado">${texto(q.e)}</div>
            <div class="cd-ops">${opciones}</div>${pistasHtml}${fb}
            <div class="cd-nav">
              <button class="btn btn-outline-secondary" data-accion="ant" ${P.idx ? '' : 'disabled'}><i class="fas fa-chevron-left"></i></button>
              ${P.idx < P.items.length - 1 ? `<button class="btn btn-primary" data-accion="sig" ${!sim && !resp ? 'disabled' : ''}>Siguiente <i class="fas fa-chevron-right ms-1"></i></button>`
                : `<button class="btn btn-success" data-accion="terminar" ${!sim && !resp ? 'disabled' : ''}>Ver resultados</button>`}
            </div>
            ${sim ? `<div class="cd-mapa">${P.items.map((x, i) => `<button data-ir="${i}" class="${x.resp !== null ? 'hecha' : ''} ${i === P.idx ? 'actual' : ''}">${i + 1}</button>`).join('')}</div>` : ''}
          </div>`;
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
            for (const it of P.items) if (it.q.t) { const k = it.q.c + '|' + it.q.t, x = porT[k] = porT[k] || [0, 0, it.q.t]; x[1]++; if (it.resp === it.q.k) x[0] += it.pv ? 0.5 : 1; }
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
        $('#cd-prueba').innerHTML = `<div class="cd-resultado">
            <div class="cd-res-cifra ${pct >= 80 ? 'bien' : pct >= 60 ? 'medio' : 'bajo'}">${pct}%</div>
            <div class="fw-bold">${bien} de ${P.items.length} correctas${sim ? ` · ${Math.round(seg / 60)} min` : ''}${P.items.some(x => x.pv && x.resp === x.q.k) ? ` <span class="small text-muted">(${P.items.filter(x => x.pv && x.resp === x.q.k).length} con pista)</span>` : ''}</div>
            ${cambios.length ? `<div class="cd-cambios">${cambios.map(c => `<div class="${c.despues > c.antes ? 'sube' : c.despues < c.antes ? 'baja' : ''}"><span>${esc(c.t)}</span>${insignia(c.antes, true)}<i class="fas fa-arrow-right"></i>${insignia(c.despues)}${c.despues > c.antes && c.despues >= 2 ? '<b class="ms-1">¡Subió de nivel!</b>' : ''}</div>`).join('')}</div>` : ''}
            ${P.dominio === 'reto' && cambios.length && cambios[0].despues < 4 ? `<div class="small text-muted mt-1">${cambios[0].despues >= 3 ? 'Para «Dominado» necesita 90% o más en el próximo reto.' : 'Repase la guía del tema y vuelva a intentarlo: cada reto trae preguntas en otro orden.'}</div>` : ''}
            ${debil && !P.reto && debil[1][0] / debil[1][1] < 0.8 ? `<div class="small mt-1">Para reforzar: <b>${esc(nombreComp(debil[0]))}</b> (${Math.round(debil[1][0] / debil[1][1] * 100)}%).</div>` : ''}
            <table class="table table-sm mt-2 cd-res-tabla"><tbody>${Object.entries(comp).map(([c, [a, n]]) => `<tr><td>${esc(nombreComp(c))}</td><td class="text-end"><b>${a}/${n}</b></td><td style="width:40%"><div class="cd-barra"><span style="width:${Math.round(a / n * 100)}%"></span></div></td></tr>`).join('')}</tbody></table>
            <div class="d-flex flex-wrap gap-2 justify-content-center mt-2"><button class="btn btn-primary" data-accion="volver"><i class="fas ${unidad ? 'fa-list-check' : 'fa-house'} me-1"></i>${unidad ? 'Volver a la unidad' : 'Volver al inicio'}</button>
              ${P.reto ? `${guiaDe(P.items[0].q) ? `<a class="btn btn-outline-primary" href="${guiaDe(P.items[0].q)}"><i class="fas fa-book-open me-1"></i>Ver la guía</a>` : ''}<button class="btn btn-outline-success" data-accion="reto" data-comp="${esc(P.items[0].q.c)}" data-tema="${esc(P.items[0].q.t)}"><i class="fas fa-bolt me-1"></i>Otro reto</button>` : ''}
              ${malas.length ? `<button class="btn btn-warning" data-accion="rehacer"><i class="fas fa-rotate me-1"></i>Practicar las ${malas.length} que fallé</button>` : ''}</div>
          </div>
          ${malas.length ? `<h3 class="h6 fw-bold mt-3">Revise las que falló</h3>${malas.map(it => `<div class="cd-revisa">
              ${it.q.x ? `<div class="cd-contexto small">${texto(it.q.x)}</div>` : ''}<div class="fw-semibold">${texto(it.q.e)}</div>
              <div class="small mt-1">${it.resp === null ? '<span class="text-muted">Sin responder.</span>' : `<span class="text-danger"><i class="fas fa-xmark me-1"></i>Usted (${'ABCD'[it.orden.indexOf(it.resp)]}): ${texto(it.q.o[it.resp])}</span>`}<br><span class="text-success"><i class="fas fa-check me-1"></i>Correcta (${'ABCD'[it.orden.indexOf(it.q.k)]}): ${texto(it.q.o[it.q.k])}</span></div>
              <div class="small">${porqueHtml(it)}</div>${guiaDe(it.q) ? `<a class="small" href="${guiaDe(it.q)}" target="_blank" rel="noopener"><i class="fas fa-book-open me-1"></i>Guía: ${esc(it.q.t)}</a>` : ''}</div>`).join('')}` : ''}`;
        prueba = {modo: 'fin', malas: malas.map(x => x.q)};
    }
    function salir() {
        if (prueba && prueba.reloj) clearInterval(prueba.reloj);
        if (prueba && prueba.modo === 'simulacro' && !confirm('¿Salir del simulacro? No se guardará.')) return;
        prueba = null;
        mostrar();
    }

    raiz.addEventListener('click', async e => {
        const gr = e.target.closest('[data-grupo]');
        if (gr) {
            raiz.querySelectorAll('[data-grupo]').forEach(x => { x.classList.toggle('activa', x === gr); x.setAttribute('aria-selected', x === gr); });
            raiz.querySelectorAll('[data-grupo-cuerpo]').forEach(x => { x.hidden = x.dataset.grupoCuerpo !== gr.dataset.grupo; });
            $('#cd-panel').classList.toggle('d-none', !raiz.querySelector(`[data-grupo-cuerpo="${gr.dataset.grupo}"] .cd-ruta`));
            return;
        }
        const un = e.target.closest('[data-unidad]');
        if (un && !e.ctrlKey && !e.metaKey && !e.shiftKey) { e.preventDefault(); return irA(un.dataset.unidad); }
        const r = e.target.closest('[data-ruta]');
        if (r) { ruta = r.dataset.ruta; prog.ruta = ruta; guardar(); return pintarPanel(); }
        const op = e.target.closest('[data-op]');
        if (op && prueba && prueba.items) return responder(+op.dataset.op);
        const ir = e.target.closest('[data-ir]');
        if (ir && prueba && prueba.items) { prueba.idx = +ir.dataset.ir; return pintarPrueba(); }
        const b = e.target.closest('[data-accion]');
        if (!b) return;
        if (b.dataset.accion === 'consejo') { consejo = (consejo + 1) % CONSEJOS.length; return pintarHoy(); }
        if (b.dataset.accion === 'modulo') { e.preventDefault(); return irA(null); }
        if (b.dataset.accion === 'continuar' && sigPaso) {
            if (sigPaso.reto) { const x = raiz.querySelector('.cd-pasos-l li.sig button'); if (x) x.click(); return; }
            if (sigPaso.ext) window.open(sigPaso.href, '_blank', 'noopener'); else location.href = sigPaso.href;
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
        else if (a === 'reto') {
            const comp = b.dataset.comp, tema = b.dataset.tema;
            empezar('practica', priorizar(qs.filter(q => q.c === comp && q.t === tema)).slice(0, 5), {titulo: 'Reto · ' + tema, reto: comp + '|' + tema});
        }
        else if (a === 'comp') empezar('practica', priorizar(qs.filter(q => q.c === b.dataset.comp)).slice(0, 10), {titulo: 'Prueba de la unidad · ' + nombreComp(b.dataset.comp), dominio: 'unidad', comp: b.dataset.comp});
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
        else if (a === 'pista' && prueba && prueba.items) { const it = prueba.items[prueba.idx]; it.pv = Math.min(pistasDe(it).length, (it.pv || 0) + 1); pintarPrueba(); }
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
    raiz.addEventListener('change', e => {
        if (e.target.id === 'cd-meta') { prog.meta = +e.target.value || 20; guardar(); pintarHoy(); }
        if (e.target.id === 'cd-nivel-sel') { const v = +e.target.value; if (v) prog.niv[ruta] = v; else delete prog.niv[ruta]; guardar(); pintarNivel(banco[ruta] || []); }
    });
    // El anillo de hoy se actualiza solo mientras estudia.
    let ultimoMin = -1;
    if (window.CDTiempo) window.CDTiempo.alCambiar(() => { const m = minDia(HOY); if (m !== ultimoMin && !prueba) { ultimoMin = m; pintarHoy(); } });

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
            if (esReto && tema) empezar('practica', mezclar(sel).slice(0, 5), {titulo: 'Reto · ' + tema, reto: comp + '|' + tema});
            else empezar('practica', mezclar(sel).slice(0, 10), {titulo: tema || nombreComp(comp)});
        })();
    } else mostrar();
})();
