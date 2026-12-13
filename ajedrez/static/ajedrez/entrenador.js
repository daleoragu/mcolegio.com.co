/* Entrenador de ajedrez de mcolegio. Las reglas las pone chess.js; el tablero y las piezas son propios. */
import { Chess } from './chess.js';

const $ = (s, r) => (r || document).querySelector(s);
const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
const raiz = $('#aj');
const R = window.REPERTORIO_AJEDREZ;
const csrf = $('[name=csrfmiddlewaretoken]', raiz).value;
const HOY = raiz.dataset.hoy;
const INTERVALOS = [0, 1, 3, 7, 14, 30];
const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));

// --- Piezas (dibujo propio, caja de 100 × 100) ------------------------------------------------------------------
const BASE = 'M24 80h52a4 4 0 0 1 4 4v4a4 4 0 0 1-4 4H24a4 4 0 0 1-4-4v-4a4 4 0 0 1 4-4z';
const FORMAS = {
    p: [BASE, 'M36 78c0-14 5-24 14-28-6-3-9-8-9-14a9 9 0 0 1 18 0c0 6-3 11-9 14 9 4 14 14 14 28z'],
    r: [BASE, 'M33 78l3-36h28l3 36z', 'M29 42V22h9v7h7v-7h10v7h7v-7h9v20z'],
    b: [BASE, 'M36 78c-1-12 3-20 8-24h12c5 4 9 12 8 24z', 'M50 16c-11 9-15 22-8 36h16c7-14 3-27-8-36z', 'M50 6a5 5 0 1 1 0 10a5 5 0 0 1 0-10z'],
    q: [BASE, 'M30 78L22 36l15 20 13-28 13 28 15-20-8 42z', 'M22 26a5 5 0 1 1 0 10a5 5 0 0 1 0-10zM50 18a5 5 0 1 1 0 10a5 5 0 0 1 0-10zM78 26a5 5 0 1 1 0 10a5 5 0 0 1 0-10z'],
    k: [BASE, 'M32 78c-6-18-2-30 8-33 6-2 14-2 20 0 10 3 14 15 8 33z', 'M46 10h8v8h8v8h-8v14h-8V26h-8v-8h8z'],
    n: [BASE, 'M33 78c0-15 9-21 12-29-7 2-14 6-18 1-4-5 2-13 8-19 7-8 15-13 23-15l2-7 4 8c11 6 14 22 10 38-2 9-3 16-3 23z'],
};
const DETALLE = {b: 'M55 26l-9 12', n: 'M52 28a3 3 0 1 0 0.1 0z', k: '', q: '', r: 'M37 46h26', p: ''};
function svgPieza(tipo, color) {
    const relleno = color === 'w' ? '#ffffff' : '#1f2937', trazo = color === 'w' ? '#1f2937' : '#0b1220';
    const linea = color === 'w' ? '#1f2937' : '#e2e8f0';
    return `<svg viewBox="0 0 100 100" aria-hidden="true">${FORMAS[tipo].map(d => `<path d="${d}" fill="${relleno}" stroke="${trazo}" stroke-width="3.5" stroke-linejoin="round"/>`).join('')}` +
        (DETALLE[tipo] ? `<path d="${DETALLE[tipo]}" fill="${tipo === 'n' ? linea : 'none'}" stroke="${linea}" stroke-width="3" stroke-linecap="round"/>` : '') + '</svg>';
}
const NOMBRE_PIEZA = {p: 'peón', n: 'caballo', b: 'alfil', r: 'torre', q: 'dama', k: 'rey'};

// --- Tablero ------------------------------------------------------------------------------------------------------
class Tablero {
    constructor(nodo) {
        this.nodo = nodo; this.orient = 'w'; this.ch = new Chess(); this.alMover = null; this.sel = null; this.ultima = null; this.marcas = [];
        this.flechas = [];
        nodo.addEventListener('pointerdown', e => this.bajar(e));
        nodo.addEventListener('pointermove', e => this.mover(e));
        nodo.addEventListener('pointerup', e => this.subir(e));
        nodo.addEventListener('pointercancel', () => { this.arrastre = null; this.pintar(); });
    }
    casillas() {
        const filas = this.orient === 'w' ? [8, 7, 6, 5, 4, 3, 2, 1] : [1, 2, 3, 4, 5, 6, 7, 8];
        const cols = this.orient === 'w' ? 'abcdefgh' : 'hgfedcba';
        const res = [];
        filas.forEach((f, i) => [...cols].forEach((c, j) => res.push({sq: c + f, i, j, oscura: ('abcdefgh'.indexOf(c) + f) % 2 === 1})));
        return res;
    }
    pintar() {
        const ch = this.ch, enJaque = ch.inCheck() ? ch.turn() : null;
        const destinos = new Set(this.sel ? ch.moves({square: this.sel, verbose: true}).map(m => m.to) : []);
        this.nodo.innerHTML = this.casillas().map(({sq, i, j, oscura}) => {
            const p = ch.get(sq), cl = ['aj-casilla'];
            if (oscura) cl.push('os');
            if (this.ultima && (this.ultima.from === sq || this.ultima.to === sq)) cl.push('ultima');
            if (this.sel === sq) cl.push('sel');
            if (this.marcas.includes(sq)) cl.push('pista');
            if (destinos.has(sq)) cl.push('destino', p ? 'ocupada' : '');
            if (p && p.type === 'k' && p.color === enJaque) cl.push('jaque');
            const coord = (j === 0 ? `<span class="coord f">${sq[1]}</span>` : '') + (i === 7 ? `<span class="coord c">${sq[0]}</span>` : '');
            const pieza = p ? `<div class="aj-pieza" data-sq="${sq}" title="${NOMBRE_PIEZA[p.type]}">${svgPieza(p.type, p.color)}</div>` : '';
            return `<div class="${cl.filter(Boolean).join(' ')}" data-sq="${sq}">${coord}${pieza}</div>`;
        }).join('') + this.svgFlechas();
    }
    centro(sq) {
        const cols = this.orient === 'w' ? 'abcdefgh' : 'hgfedcba', filas = this.orient === 'w' ? '87654321' : '12345678';
        return [cols.indexOf(sq[0]) * 12.5 + 6.25, filas.indexOf(sq[1]) * 12.5 + 6.25];
    }
    svgFlechas() {
        if (!this.flechas.length) return '';
        return '<svg class="aj-flechas" viewBox="0 0 100 100"><defs><marker id="aj-punta" markerUnits="userSpaceOnUse" markerWidth="5" markerHeight="5" refX="1" refY="2.5" orient="auto"><path d="M0 0L5 2.5L0 5z" fill="rgba(234,88,12,.85)"/></marker></defs>' +
            this.flechas.map(([a, b]) => { const [x1, y1] = this.centro(a), [x2, y2] = this.centro(b), d = Math.hypot(x2 - x1, y2 - y1), k = (d - 5) / d;
                return `<line x1="${x1}" y1="${y1}" x2="${x1 + (x2 - x1) * k}" y2="${y1 + (y2 - y1) * k}" stroke="rgba(234,88,12,.8)" stroke-width="2.2" stroke-linecap="round" marker-end="url(#aj-punta)"/>`; }).join('') + '</svg>';
    }
    casillaEn(e) {
        const r = this.nodo.getBoundingClientRect();
        const j = Math.floor((e.clientX - r.left) / r.width * 8), i = Math.floor((e.clientY - r.top) / r.height * 8);
        if (i < 0 || i > 7 || j < 0 || j > 7) return null;
        const cols = this.orient === 'w' ? 'abcdefgh' : 'hgfedcba', filas = this.orient === 'w' ? '87654321' : '12345678';
        return cols[j] + filas[i];
    }
    puedeMover(sq) { const p = this.ch.get(sq); return this.alMover && p && p.color === this.ch.turn() && (!this.soloColor || p.color === this.soloColor); }
    bajar(e) {
        const sq = this.casillaEn(e);
        if (!sq || !this.alMover) return;
        if (this.sel && sq !== this.sel && this.intentar(this.sel, sq)) return;
        if (this.puedeMover(sq)) {
            this.sel = sq; this.pintar();
            const pieza = this.nodo.querySelector(`.aj-pieza[data-sq="${sq}"]`);
            if (pieza) { this.arrastre = {pieza, x: e.clientX, y: e.clientY, sq, movido: false}; this.nodo.setPointerCapture(e.pointerId); }
        } else { this.sel = null; this.pintar(); }
    }
    mover(e) {
        const a = this.arrastre;
        if (!a) return;
        const dx = e.clientX - a.x, dy = e.clientY - a.y;
        if (!a.movido && Math.hypot(dx, dy) < 4) return;
        a.movido = true;
        a.pieza.classList.add('arrastrando');
        a.pieza.style.transform = `translate(${dx}px,${dy}px)`;
    }
    subir(e) {
        const a = this.arrastre;
        this.arrastre = null;
        if (!a || !a.movido) return;
        const sq = this.casillaEn(e);
        if (!sq || sq === a.sq || !this.intentar(a.sq, sq)) this.pintar();
    }
    intentar(desde, hasta) {
        const legales = this.ch.moves({square: desde, verbose: true}).filter(m => m.to === hasta);
        if (!legales.length) return false;
        const m = legales.find(x => !x.promotion || x.promotion === 'q') || legales[0];
        this.sel = null; this.marcas = [];
        this.alMover({from: m.from, to: m.to, promotion: m.promotion});
        return true;
    }
    jugar(m) { const r = this.ch.move(m); this.ultima = {from: r.from, to: r.to}; this.pintar(); return r; }
    error() { this.nodo.classList.remove('error'); void this.nodo.offsetWidth; this.nodo.classList.add('error'); }
}

const tablero = new Tablero($('#aj-tablero'));
// Al abrir algo, que el tablero quede a la vista (debajo de la barra superior).
function mostrarTablero() {
    const r = $('#aj-tablero').getBoundingClientRect();
    if (r.top < 70 || r.bottom > innerHeight) scrollTo({top: Math.max(0, scrollY + r.top - 80), behavior: 'smooth'});
}
const mensaje = (t, tipo) => { const m = $('#aj-mensaje'); m.textContent = t || ''; m.className = 'aj-mensaje' + (tipo ? ' ' + tipo : ''); };
const controles = html => { $('#aj-controles').innerHTML = html || ''; };
const despues = (ms, fn) => { const id = setTimeout(fn, ms); temporizadores.push(id); };
let temporizadores = [];
function limpiarTiempos() { temporizadores.forEach(clearTimeout); temporizadores = []; }

// --- Progreso -----------------------------------------------------------------------------------------------------
const progreso = JSON.parse($('#aj-progreso-datos').textContent || '{}');
progreso.lineas = progreso.lineas || {}; progreso.ejercicios = progreso.ejercicios || {};
let tGuardar = null;
function guardar() {
    clearTimeout(tGuardar);
    tGuardar = setTimeout(() => fetch(raiz.dataset.guardar, {method: 'POST', headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
        body: JSON.stringify(progreso)}).catch(() => {}), 600);
}
function sumarDias(fecha, n) { const d = new Date(fecha + 'T12:00:00'); d.setDate(d.getDate() + n); return d.toISOString().slice(0, 10); }
const toca = id => { const l = progreso.lineas[id]; return l && l.caja > 0 && l.proxima && l.proxima <= HOY; };

// --- Aperturas ----------------------------------------------------------------------------------------------------
let ap = null, idx = 0, modo = 'ver', practica = null;
const ladoTexto = l => l === 'w' ? 'Usted juega con blancas' : 'Usted juega con negras';
function nivelHtml(id) { const c = (progreso.lineas[id] || {}).caja || 0; return `<span class="aj-nivel" title="Nivel ${c} de 5">${[1, 2, 3, 4, 5].map(k => `<i class="${k <= c ? 'si' : ''}"></i>`).join('')}</span>`; }

function listaAperturas() {
    const grupos = {};
    R.aperturas.forEach(a => (grupos[a.grupo] = grupos[a.grupo] || []).push(a));
    $('#aj-lista-aperturas').innerHTML = Object.entries(grupos).map(([g, items]) => `<div class="aj-grupo-tit">${esc(g)}</div>` + items.map(a =>
        `<button class="aj-item" data-ap="${a.id}"><span class="aj-icono">${svgPieza('n', a.lado)}</span><span><span class="nombre d-block">${esc(a.nombre)}</span><span class="detalle">${'★'.repeat(a.nivel)}${'☆'.repeat(3 - a.nivel)} · ${Math.ceil(a.jugadas.length / 2)} jugadas</span></span><span class="estado">${toca(a.id) ? '<span class="badge text-bg-warning me-1">Repasar</span>' : ''}${nivelHtml(a.id)}</span></button>`).join('')).join('');
    const pendientes = R.aperturas.filter(a => toca(a.id));
    $('#aj-repasar').innerHTML = pendientes.length ? `<div class="alert alert-warning py-2 px-3 small mb-2"><i class="fas fa-calendar-check me-1"></i>Para repasar hoy: ${pendientes.map(a => `<a href="#" data-repasar="${a.id}">${esc(a.nombre)}</a>`).join(', ')}.</div>` : '';
}
$('#aj-lista-aperturas').addEventListener('click', e => { const b = e.target.closest('[data-ap]'); if (b) abrirApertura(b.dataset.ap, 'ver'); });
$('#aj-repasar').addEventListener('click', e => { const a = e.target.closest('[data-repasar]'); if (a) { e.preventDefault(); abrirApertura(a.dataset.repasar, 'practicar'); } });
$('#aj-volver-lista').addEventListener('click', () => { ap = null; limpiarTiempos(); $('#aj-apertura').classList.add('d-none'); $('#aj-lista-aperturas').classList.remove('d-none'); $('#aj-repasar').classList.remove('d-none'); listaAperturas(); posicionLibre(); });
$$('[name=aj-modo]').forEach(r => r.addEventListener('change', () => { if (ap) abrirApertura(ap.id, r.value); }));

function abrirApertura(id, m) {
    limpiarTiempos();
    ap = R.aperturas.find(a => a.id === id); modo = m; idx = 0;
    $('#aj-modo-' + m).checked = true;
    $('#aj-lista-aperturas').classList.add('d-none'); $('#aj-repasar').classList.add('d-none'); $('#aj-apertura').classList.remove('d-none');
    $('#aj-ap-nombre').textContent = ap.nombre;
    $('#aj-ap-lado').innerHTML = `${ladoTexto(ap.lado)} · ${nivelHtml(ap.id)}`;
    $('#aj-ap-resumen').textContent = ap.resumen;
    $('#aj-ap-plan').textContent = ap.plan;
    tablero.orient = ap.lado; tablero.flechas = []; tablero.soloColor = null;
    if (m === 'ver') verEn(0); else empezarPractica();
    mostrarTablero();
}

function listaJugadas(hasta, ocultarDesde) {
    $('#aj-jugadas').innerHTML = ap.jugadas.map(([san], k) => (k % 2 === 0 ? `<span class="num">${k / 2 + 1}.</span>` : '') +
        `<button data-k="${k + 1}" class="${k + 1 === hasta ? 'actual' : ''} ${ocultarDesde != null && k >= ocultarDesde ? 'oculta' : ''}">${ocultarDesde != null && k >= ocultarDesde ? '…' : san}</button>`).join(' ');
}
$('#aj-jugadas').addEventListener('click', e => { const b = e.target.closest('[data-k]'); if (b && modo === 'ver') verEn(+b.dataset.k); });

function verEn(k) {
    idx = Math.max(0, Math.min(ap.jugadas.length, k));
    const ch = new Chess(); let ultima = null;
    for (let j = 0; j < idx; j++) { const r = ch.move(ap.jugadas[j][0]); ultima = {from: r.from, to: r.to}; }
    tablero.ch = ch; tablero.ultima = ultima; tablero.marcas = []; tablero.sel = null;
    // En «Aprender» también puede jugar la siguiente jugada en el tablero.
    tablero.alMover = mov => {
        const sig = ap.jugadas[idx];
        const prueba = new Chess(ch.fen()); const r = prueba.move(mov);
        if (sig && r.san === sig[0]) verEn(idx + 1); else { tablero.error(); mensaje('Esa no es la jugada de la línea. Use → para verla.', 'mal'); tablero.pintar(); }
    };
    tablero.pintar();
    const n = idx === 0 ? null : ap.jugadas[idx - 1];
    $('#aj-explicacion').innerHTML = n ? `<span class="jug">${Math.ceil(idx / 2)}.${idx % 2 === 0 ? '..' : ''} ${esc(n[0])}</span> <span class="small text-muted">(${idx % 2 === 1 ? 'blancas' : 'negras'})</span><div>${esc(n[1])}</div>`
        : '<div class="text-muted">Posición inicial. Avance con → o toque una jugada de la lista.</div>';
    listaJugadas(idx);
    mensaje(idx === ap.jugadas.length ? '¡Fin de la línea! Ahora pruebe en «Practicar».' : '', idx === ap.jugadas.length ? 'bien' : '');
    controles(`<button class="btn btn-sm btn-outline-secondary" data-c="ini" title="Al principio"><i class="fas fa-backward-fast"></i></button>
      <button class="btn btn-sm btn-outline-secondary" data-c="ant" title="Anterior (←)"><i class="fas fa-chevron-left"></i></button>
      <button class="btn btn-sm btn-primary" data-c="sig" title="Siguiente (→)"><i class="fas fa-chevron-right"></i></button>
      <button class="btn btn-sm btn-outline-secondary" data-c="fin" title="Al final"><i class="fas fa-forward-fast"></i></button>
      <button class="btn btn-sm btn-outline-secondary ms-auto" data-c="girar" title="Girar el tablero"><i class="fas fa-retweet"></i></button>`);
}

function empezarPractica() {
    practica = {errores: 0, fallosAqui: 0, ayudado: false};
    tablero.ch = new Chess(); tablero.ultima = null; tablero.marcas = []; tablero.sel = null; tablero.soloColor = ap.lado;
    idx = 0;
    $('#aj-explicacion').innerHTML = `<div>${ladoTexto(ap.lado)}. Juegue las jugadas de la línea; el tablero responde por el rival.</div>`;
    listaJugadas(0, 0);
    controles(`<button class="btn btn-sm btn-outline-warning" data-c="pista-linea"><i class="far fa-lightbulb me-1"></i>Pista</button>
      <button class="btn btn-sm btn-outline-secondary" data-c="reiniciar"><i class="fas fa-rotate-left me-1"></i>Empezar otra vez</button>`);
    mensaje('');
    tablero.alMover = mov => intentoPractica(mov);
    tablero.pintar();
    turnoRival();
}
function turnoRival() {
    if (idx >= ap.jugadas.length) return terminarPractica();
    const lado = idx % 2 === 0 ? 'w' : 'b';
    if (lado !== ap.lado) {
        tablero.alMover = null;
        despues(450, () => {
            tablero.jugar(ap.jugadas[idx][0]);
            idx++; listaJugadas(idx, idx);
            tablero.alMover = mov => intentoPractica(mov);
            turnoRival();
        });
    }
}
function intentoPractica(mov) {
    const esperada = ap.jugadas[idx];
    const prueba = new Chess(tablero.ch.fen()), r = prueba.move(mov);
    if (r.san === esperada[0]) {
        tablero.jugar(mov);
        idx++; practica.fallosAqui = 0;
        $('#aj-explicacion').innerHTML = `<span class="jug">${esc(r.san)}</span> <span class="text-success fw-bold">✓</span><div>${esc(esperada[1])}</div>`;
        mensaje('¡Bien!', 'bien');
        listaJugadas(idx, idx);
        turnoRival();
    } else {
        practica.errores++; practica.fallosAqui++;
        tablero.error(); tablero.pintar();
        if (practica.fallosAqui >= 3) {
            mensaje(`La jugada era ${esperada[0]}. Mírela y siga.`, 'mal');
            practica.ayudado = true;
            tablero.alMover = null;
            despues(900, () => { tablero.jugar(esperada[0]); idx++; practica.fallosAqui = 0; listaJugadas(idx, idx); tablero.alMover = m => intentoPractica(m); turnoRival(); });
        } else if (practica.fallosAqui === 2) {
            const m = new Chess(tablero.ch.fen()).move(esperada[0]);
            tablero.marcas = [m.from]; tablero.pintar();
            mensaje(`No es esa. Pista: mueva ${NOMBRE_PIEZA[m.piece] === 'dama' || NOMBRE_PIEZA[m.piece] === 'torre' ? 'la' : 'el'} ${NOMBRE_PIEZA[m.piece]} que está marcado.`, 'mal');
        } else mensaje(`${r.san} es legal, pero no es la jugada de esta línea. Intente otra vez.`, 'mal');
    }
}
function terminarPractica() {
    const l = progreso.lineas[ap.id] || {caja: 0, aciertos: 0, intentos: 0};
    l.intentos++;
    if (practica.errores === 0) { l.aciertos++; l.caja = Math.min(5, l.caja + 1); } else l.caja = practica.errores <= 1 && !practica.ayudado ? Math.max(1, l.caja) : 1;
    l.proxima = sumarDias(HOY, INTERVALOS[l.caja]);
    progreso.lineas[ap.id] = l; guardar();
    $('#aj-ap-lado').innerHTML = `${ladoTexto(ap.lado)} · ${nivelHtml(ap.id)}`;
    const cuando = INTERVALOS[l.caja] === 1 ? 'mañana' : `en ${INTERVALOS[l.caja]} días`;
    mensaje(practica.errores === 0 ? `¡Perfecto, sin errores! Sube al nivel ${l.caja}. Repásela ${cuando}.` : `Terminó con ${practica.errores} ${practica.errores === 1 ? 'error' : 'errores'}. Vuelva a intentarlo: cuando la haga sin errores, sube de nivel.`, practica.errores === 0 ? 'bien' : 'mal');
    tablero.alMover = null;
    listaJugadas(idx);
}

// --- Ejercicios -----------------------------------------------------------------------------------------------------
let ej = null, paso = 0, ejFallos = 0;
function listaEjercicios() {
    const grupos = {};
    R.ejercicios.forEach(e => (grupos[e.tema] = grupos[e.tema] || []).push(e));
    const hechos = R.ejercicios.filter(e => (progreso.ejercicios[e.id] || {}).resuelto).length;
    $('#aj-lista-ejercicios').innerHTML = `<div class="small mb-1">Resueltos: <b>${hechos}</b> de ${R.ejercicios.length}</div>` +
        `<div class="progress mb-2" style="height:8px"><div class="progress-bar bg-success" style="width:${100 * hechos / R.ejercicios.length}%"></div></div>` +
        Object.entries(grupos).map(([g, items]) => `<div class="aj-grupo-tit">${esc(g)}</div>` + items.map(e => {
            const pr = progreso.ejercicios[e.id] || {};
            const turno = e.fen.split(' ')[1];
            return `<button class="aj-item" data-ej="${e.id}"><span class="aj-icono">${svgPieza('k', turno)}</span><span><span class="nombre d-block">${esc(e.titulo)}</span><span class="detalle">Juegan las ${turno === 'w' ? 'blancas' : 'negras'}</span></span><span class="estado">${pr.resuelto ? '<i class="fas fa-circle-check text-success fs-5"></i>' : ''}</span></button>`;
        }).join('')).join('');
}
$('#aj-lista-ejercicios').addEventListener('click', e => { const b = e.target.closest('[data-ej]'); if (b) abrirEjercicio(b.dataset.ej); });
$('#aj-volver-ejercicios').addEventListener('click', () => { ej = null; limpiarTiempos(); $('#aj-ejercicio').classList.add('d-none'); $('#aj-lista-ejercicios').classList.remove('d-none'); listaEjercicios(); posicionLibre(); });

function abrirEjercicio(id) {
    limpiarTiempos();
    ej = R.ejercicios.find(e => e.id === id); paso = 0; ejFallos = 0;
    $('#aj-lista-ejercicios').classList.add('d-none'); $('#aj-ejercicio').classList.remove('d-none');
    $('#aj-ej-tema').textContent = ej.tema; $('#aj-ej-titulo').textContent = ej.titulo; $('#aj-ej-pista').textContent = '';
    const turno = ej.fen.split(' ')[1];
    $('#aj-ej-turno').innerHTML = `Juegan las <b>${turno === 'w' ? 'blancas' : 'negras'}</b>. ${/^Mate/.test(ej.tema) ? 'Encuentre el mate.' : 'Encuentre la mejor jugada.'}`;
    tablero.ch = new Chess(ej.fen); tablero.orient = turno; tablero.ultima = null; tablero.marcas = []; tablero.flechas = []; tablero.soloColor = turno;
    tablero.alMover = mov => intentoEjercicio(mov);
    controles(''); mensaje('');
    tablero.pintar();
    mostrarTablero();
}
function intentoEjercicio(mov) {
    const prueba = new Chess(tablero.ch.fen()), r = prueba.move(mov);
    const esperada = ej.sol[paso];
    const final = paso === ej.sol.length - 1;
    const valeOtra = paso === 0 && (ej.otras || []).some(o => new Chess(ej.fen).move(o).san === r.san);
    const valeMate = final && /^Mate/.test(ej.tema) && prueba.isCheckmate();
    if (r.san === esperada || valeOtra || valeMate) {
        tablero.jugar(mov);
        if (final || valeOtra) return resuelto(valeOtra);
        mensaje('¡Bien! Ahora responde el rival…', 'bien');
        tablero.alMover = null;
        despues(600, () => { tablero.jugar(ej.sol[paso + 1]); paso += 2; mensaje('Siga: ¿cuál es la siguiente?', ''); tablero.alMover = m => intentoEjercicio(m); });
    } else {
        ejFallos++;
        tablero.error(); tablero.pintar();
        mensaje(prueba.isCheckmate() ? '¡Eso también es mate!' : 'No es esa. Piense en jaques, capturas y amenazas.', 'mal');
        if (prueba.isCheckmate()) return resuelto(true);
    }
}
function resuelto(otraSolucion) {
    tablero.alMover = null;
    const pr = progreso.ejercicios[ej.id] || {resuelto: false, intentos: 0};
    pr.intentos++; pr.resuelto = true; pr.fecha = HOY;
    progreso.ejercicios[ej.id] = pr; guardar();
    mensaje(ejFallos === 0 ? (otraSolucion ? '¡Resuelto! Esa también sirve.' : '¡Resuelto a la primera!') : '¡Resuelto!', 'bien');
}
$('#aj-pista').addEventListener('click', () => {
    if (!ej) return;
    $('#aj-ej-pista').textContent = ej.pista;
    const m = new Chess(tablero.ch.fen()).move(ej.sol[paso]);
    tablero.marcas = [m.from]; tablero.pintar();
});
$('#aj-solucion').addEventListener('click', () => {
    if (!ej) return;
    limpiarTiempos(); abrirEjercicio(ej.id); tablero.alMover = null;
    mensaje('Solución: ' + ej.sol.join(' '), '');
    ej.sol.forEach((m, k) => despues(700 * (k + 1), () => tablero.jugar(m)));
});
$('#aj-reintentar').addEventListener('click', () => ej && abrirEjercicio(ej.id));
$('#aj-siguiente-ej').addEventListener('click', () => {
    if (!ej) return;
    const k = R.ejercicios.findIndex(e => e.id === ej.id);
    const pendiente = R.ejercicios.slice(k + 1).concat(R.ejercicios.slice(0, k)).find(e => !(progreso.ejercicios[e.id] || {}).resuelto);
    abrirEjercicio((pendiente || R.ejercicios[(k + 1) % R.ejercicios.length]).id);
});

// --- Principios -----------------------------------------------------------------------------------------------------
function listaPrincipios() {
    $('#aj-principios').innerHTML = R.principios.map((p, k) => `<button class="aj-principio" data-pr="${k}"><h3>${k + 1}. ${esc(p.titulo)}</h3><p>${esc(p.texto)}</p></button>`).join('');
}
$('#aj-principios').addEventListener('click', e => {
    const b = e.target.closest('[data-pr]');
    if (!b) return;
    $$('.aj-principio').forEach(x => x.classList.toggle('activo', x === b));
    const p = R.principios[+b.dataset.pr];
    limpiarTiempos();
    tablero.ch = new Chess(p.fen); tablero.orient = 'w'; tablero.ultima = null; tablero.marcas = []; tablero.flechas = p.flechas; tablero.alMover = null;
    controles(''); mensaje(p.titulo);
    tablero.pintar();
});

// --- Plan de entrenamiento ---------------------------------------------------------------------------------------------
const P = window.PLAN_AJEDREZ || {etapas: [], lecturas: []};
progreso.plan = progreso.plan || {};
let principioPedido = null;
const irA = sel => { const b = $(`.aj-pestanas [data-bs-target="${sel}"]`); if (b) b.click(); };
function actividadHtml(a) {
    if (a.ap) {
        const x = R.aperturas.find(y => y.id === a.ap);
        return x ? `<button class="aj-act" data-plan-ap="${x.id}"><i class="fas fa-chess-knight"></i><span><b>${esc(x.nombre)}</b> ${nivelHtml(x.id)}</span></button>` : '';
    }
    if (a.ej) {
        const lista = R.ejercicios.filter(e => e.tema === a.ej);
        if (!lista.length) return '';
        const hechos = lista.filter(e => (progreso.ejercicios[e.id] || {}).resuelto).length;
        return `<button class="aj-act" data-plan-ej="${esc(a.ej)}"><i class="fas fa-puzzle-piece"></i><span><b>Ejercicios: ${esc(a.ej)}</b> <small class="${hechos === lista.length ? 'text-success' : 'text-muted'}">${hechos}/${lista.length}</small></span></button>`;
    }
    if (a.pr) {
        const k = R.principios.findIndex(y => y.titulo === a.pr);
        return k < 0 ? '' : `<button class="aj-act" data-plan-pr="${k}"><i class="fas fa-lightbulb"></i><span><b>${esc(a.pr)}</b></span></button>`;
    }
    return `<div class="aj-act tarea"><i class="fas fa-pencil"></i><span>${esc(a.t)}</span></div>`;
}
function listaPlan() {
    const todas = P.etapas.flatMap(e => e.sesiones);
    const hechas = todas.filter(s => progreso.plan[s.id]).length;
    const siguiente = todas.find(s => !progreso.plan[s.id]);
    $('#aj-plan').innerHTML = `<div class="aj-plan-cabeza"><div><b>${hechas}</b> de ${todas.length} sesiones hechas</div>
        <div class="progress" style="height:8px"><div class="progress-bar bg-success" style="width:${todas.length ? 100 * hechas / todas.length : 0}%"></div></div>
        <div class="small text-muted mt-1">Dos o tres sesiones por semana, de 30 a 45 minutos. Marque cada sesión cuando la termine.</div></div>` +
        P.etapas.map(et => {
            const n = et.sesiones.filter(s => progreso.plan[s.id]).length;
            const abierta = et.sesiones.includes(siguiente) || (!siguiente && et === P.etapas[P.etapas.length - 1]);
            return `<details class="aj-etapa" style="--etapa:${et.color}" ${abierta ? 'open' : ''}><summary><span class="nombre">${esc(et.nombre)}</span><span class="cuenta">${n}/${et.sesiones.length}</span></summary>
                <p class="meta">${esc(et.meta)}</p>` +
                et.sesiones.map(s => `<div class="aj-sesion ${progreso.plan[s.id] ? 'hecha' : ''} ${s === siguiente ? 'siguiente' : ''}" id="aj-ses-${s.id}">
                    <div class="d-flex align-items-start gap-2"><div class="flex-grow-1"><div class="tit">${esc(s.titulo)}${s === siguiente ? ' <span class="badge text-bg-primary">Sigue</span>' : ''}</div>
                    <div class="obj">${esc(s.objetivo)}</div></div>
                    <label class="aj-hecha"><input type="checkbox" data-plan-hecha="${s.id}" ${progreso.plan[s.id] ? 'checked' : ''}> Hecha</label></div>
                    <div class="aj-acts">${s.actividades.map(actividadHtml).join('')}</div></div>`).join('') + '</details>';
        }).join('') +
        (P.lecturas.length ? `<div class="aj-lecturas"><div class="fw-bold small mb-1"><i class="fas fa-book me-1"></i>Para leer y seguir practicando</div>${P.lecturas.map(l => `<a href="${esc(l.url)}" target="_blank" rel="noopener">${esc(l.titulo)}</a>`).join('')}</div>` : '');
}
$('#aj-plan').addEventListener('change', e => {
    const c = e.target.closest('[data-plan-hecha]');
    if (!c) return;
    if (c.checked) progreso.plan[c.dataset.planHecha] = HOY; else delete progreso.plan[c.dataset.planHecha];
    guardar(); listaPlan();
});
$('#aj-plan').addEventListener('click', e => {
    const b = e.target.closest('[data-plan-ap],[data-plan-ej],[data-plan-pr]');
    if (!b) return;
    if (b.dataset.planAp) { abrirApertura(b.dataset.planAp, 'ver'); irA('#aj-p-aperturas'); }
    else if (b.dataset.planEj) {
        const lista = R.ejercicios.filter(x => x.tema === b.dataset.planEj);
        const e1 = lista.find(x => !(progreso.ejercicios[x.id] || {}).resuelto) || lista[0];
        abrirEjercicio(e1.id); irA('#aj-p-ejercicios');
    } else { principioPedido = +b.dataset.planPr; irA('#aj-p-principios'); }
});

// --- Mi progreso ----------------------------------------------------------------------------------------------------
function panelProgreso() {
    const lineas = R.aperturas.map(a => ({a, l: progreso.lineas[a.id]}));
    const sabidas = lineas.filter(x => x.l && x.l.caja >= 3).length, empezadas = lineas.filter(x => x.l).length;
    const resueltos = R.ejercicios.filter(e => (progreso.ejercicios[e.id] || {}).resuelto).length;
    const pendientes = lineas.filter(x => toca(x.a.id)).length;
    $('#aj-progreso').innerHTML = `<div class="aj-tarjetas mb-3">
        <div class="aj-tarjeta"><div class="cifra">${empezadas}<span class="fs-6 text-muted">/${R.aperturas.length}</span></div><div class="texto">líneas practicadas</div></div>
        <div class="aj-tarjeta"><div class="cifra text-success">${sabidas}</div><div class="texto">líneas bien aprendidas (nivel 3 o más)</div></div>
        <div class="aj-tarjeta"><div class="cifra">${resueltos}<span class="fs-6 text-muted">/${R.ejercicios.length}</span></div><div class="texto">ejercicios resueltos</div></div>
        <div class="aj-tarjeta"><div class="cifra text-warning">${pendientes}</div><div class="texto">para repasar hoy</div></div></div>` +
        '<div class="table-responsive"><table class="table table-sm align-middle small"><thead><tr><th>Línea</th><th>Nivel</th><th>Próximo repaso</th><th>Sin errores</th></tr></thead><tbody>' +
        lineas.map(({a, l}) => `<tr><td>${esc(a.nombre)}</td><td>${nivelHtml(a.id)}</td><td>${l && l.proxima ? (l.proxima <= HOY ? '<span class="badge text-bg-warning">Hoy</span>' : l.proxima.split('-').reverse().join('/')) : '<span class="text-muted">—</span>'}</td><td>${l ? `${l.aciertos} de ${l.intentos}` : '—'}</td></tr>`).join('') +
        '</tbody></table></div>';
}

// --- General --------------------------------------------------------------------------------------------------------
function posicionLibre() {
    limpiarTiempos();
    tablero.ch = new Chess(); tablero.orient = 'w'; tablero.ultima = null; tablero.marcas = []; tablero.flechas = []; tablero.soloColor = null;
    tablero.alMover = mov => { tablero.jugar(mov); mensaje(tablero.ch.isCheckmate() ? '¡Jaque mate!' : ''); };
    controles('<button class="btn btn-sm btn-outline-secondary" data-c="nueva"><i class="fas fa-chess-board me-1"></i>Tablero nuevo</button><button class="btn btn-sm btn-outline-secondary" data-c="atras"><i class="fas fa-rotate-left me-1"></i>Deshacer</button><button class="btn btn-sm btn-outline-secondary ms-auto" data-c="girar" title="Girar el tablero"><i class="fas fa-retweet"></i></button>');
    mensaje('Tablero libre: mueva las piezas como quiera, o escoja una apertura.');
    tablero.pintar();
}
$('#aj-controles').addEventListener('click', e => {
    const b = e.target.closest('[data-c]');
    if (!b) return;
    const c = b.dataset.c;
    if (c === 'ini') verEn(0); else if (c === 'ant') verEn(idx - 1); else if (c === 'sig') verEn(idx + 1); else if (c === 'fin') verEn(ap.jugadas.length);
    else if (c === 'girar') { tablero.orient = tablero.orient === 'w' ? 'b' : 'w'; tablero.pintar(); }
    else if (c === 'reiniciar') empezarPractica();
    else if (c === 'pista-linea' && ap && idx < ap.jugadas.length) { const m = new Chess(tablero.ch.fen()).move(ap.jugadas[idx][0]); tablero.marcas = [m.from]; practica.ayudado = true; tablero.pintar(); }
    else if (c === 'nueva') posicionLibre();
    else if (c === 'atras') { tablero.ch.undo(); tablero.ultima = null; tablero.pintar(); }
});
document.addEventListener('keydown', e => {
    if (!ap || modo !== 'ver' || e.target.closest('input,textarea,select')) return;
    if (e.key === 'ArrowRight') { e.preventDefault(); verEn(idx + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); verEn(idx - 1); }
});
$$('.aj-pestanas [data-bs-toggle]').forEach(b => b.addEventListener('shown.bs.tab', () => {
    const destino = b.dataset.bsTarget;
    if (destino === '#aj-p-progreso') panelProgreso();
    if (destino === '#aj-p-ejercicios' && !ej) { listaEjercicios(); posicionLibre(); }
    if (destino === '#aj-p-aperturas') { if (ap) abrirApertura(ap.id, modo); else { listaAperturas(); posicionLibre(); } }
    if (destino === '#aj-p-principios') {
        listaPrincipios();
        const p = principioPedido != null ? $(`.aj-principio[data-pr="${principioPedido}"]`) : $('.aj-principio');
        principioPedido = null;
        if (p) { p.click(); p.scrollIntoView({block: 'nearest'}); }
    }
    if (destino === '#aj-p-plan') { listaPlan(); posicionLibre(); }
}));

listaPlan(); listaAperturas(); listaEjercicios(); listaPrincipios();
posicionLibre();
const pedido = new URLSearchParams(location.search).get('repasar');
if (pedido && R.aperturas.some(a => a.id === pedido)) abrirApertura(pedido, 'practicar');
