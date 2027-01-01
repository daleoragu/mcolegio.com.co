/* Entrenador de ajedrez de mcolegio. Las reglas las pone chess.js; el tablero y las piezas son propios. */
import { Chess } from './chess.js';
import { Sonidos } from './sonidos.js';
import { Voz, ENTRENADORES, vocesEspanol, jugadaEnPalabras } from './voz.js';
import { Maestros } from './maestros.js';
import { balance, porQue, queGana, origenVentaja, MOTIVOS, mapaCasillas, esBrillante } from './posicion.js';
import { Motor, CLASES, clasificar, precision, textoEval, cpBlancas, ganar, nivelMotor, analizarLinea } from './analisis.js';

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

// --- Estilo del tablero: colores de las casillas y juego de piezas (se guarda en progreso.juego.estilo) ------------
const PIEZAS_URLS = JSON.parse(($('#aj-piezas-urls') || {}).textContent || '{}');
const JUEGOS_PIEZAS = [['clasicas', 'Clásicas'], ['merida', 'Staunton (Mérida)'], ['chessnut', 'Chessnut'], ['plano', 'Planas'], ['madera', 'Madera'], ['marmol', 'Mármol'], ['caricatura', 'Caricatura'], ['animales', 'Animales']];
const COLORES = {verde: ['Verde', '#eef2e3', '#7a9a6b'], caoba: ['Caoba (con vetas)', '#ebd2a6', '#b3542c'], madera: ['Madera', '#f0d9b5', '#b58863'], azul: ['Azul', '#dee3e6', '#8ca2ad'], gris: ['Gris', '#e8e8e8', '#a0a0a0'],
    morado: ['Morado', '#efe6f7', '#9a7bb8'], coral: ['Coral', '#fbe7dc', '#d98a6c'], noche: ['Noche', '#9aa5b1', '#3f4b5a']};
function estiloTablero() {
    const p = JSON.parse($('#aj-progreso-datos').textContent || '{}');
    return Object.assign({casillas: 'verde', piezas: 'clasicas', coords: true, destinos: true, sonido: true, sonido_jaque: true, sonido_entreno: true, sonido_juego: 'madera', volumen: 70, silencio: false, voz: false, entrenador: 'ana', voz_nombre: '', voz_vel: 100, voz_jugadas: false, ultima: true, celebrar: true}, (p.juego || {}).estilo || {});
}
let estilo = estiloTablero();
function htmlPieza(tipo, color) {
    const u = estilo.piezas !== 'clasicas' && (PIEZAS_URLS[estilo.piezas] || {})[color + tipo];
    return u ? `<img src="${u}" alt="" draggable="false">` : svgPieza(tipo, color);
}
function aplicarColores() {
    const [, claro, oscuro] = estilo.casillas === 'propio' ? [0, estilo.claro, estilo.oscuro] : COLORES[estilo.casillas] || COLORES.verde;
    const r = $('#aj');
    r.style.setProperty('--claro', claro); r.style.setProperty('--oscuro', oscuro);
    r.classList.toggle('pz-imagen', estilo.piezas !== 'clasicas');
    r.classList.toggle('tablero-caoba', estilo.casillas === 'caoba');
}
aplicarColores();
Sonidos.configurar(estilo); Voz.configurar(estilo);

// --- Tablero ------------------------------------------------------------------------------------------------------
var verMapa = false;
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
        const mapa = verMapa ? mapaCasillas(ch.fen()) : null;
        const destinos = new Set(this.sel ? ch.moves({square: this.sel, verbose: true}).map(m => m.to) : []);
        this.nodo.innerHTML = this.casillas().map(({sq, i, j, oscura}) => {
            const p = ch.get(sq), cl = ['aj-casilla'];
            if (oscura) cl.push('os');
            if (estilo.ultima && this.ultima && (this.ultima.from === sq || this.ultima.to === sq)) cl.push('ultima');
            if (this.sel === sq) cl.push('sel');
            if (this.marcas.includes(sq)) cl.push('pista');
            if (estilo.destinos && destinos.has(sq)) cl.push('destino', p ? 'ocupada' : '');
            if (p && p.type === 'k' && p.color === enJaque) cl.push('jaque');
            if (mapa) { const m = mapa[sq]; if (m.ctrl) cl.push('m' + (m.ctrl > 0 ? 'w' : 'b') + Math.abs(m.ctrl)); if (m.colgada) cl.push('m-colgada'); if (m.puesto) cl.push('m-puesto'); }
            const coord = !estilo.coords ? '' : (j === 0 ? `<span class="coord f">${sq[1]}</span>` : '') + (i === 7 ? `<span class="coord c">${sq[0]}</span>` : '');
            const pieza = p ? `<div class="aj-pieza" data-sq="${sq}" title="${NOMBRE_PIEZA[p.type]}">${htmlPieza(p.type, p.color)}</div>` : '';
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
        if (sq && this.alEditar) { this.alEditar(sq); return; }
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
    jugar(m) { const r = this.ch.move(m); this.ultima = {from: r.from, to: r.to}; this.pintar(); Sonidos.jugada(r, this.ch); return r; }
    error() { Sonidos.tocar('error'); this.nodo.classList.remove('error'); void this.nodo.offsetWidth; this.nodo.classList.add('error'); }
}

const tablero = new Tablero($('#aj-tablero'));
// Al abrir algo, que el tablero quede a la vista (debajo de la barra superior).
function mostrarTablero() {
    if (matchMedia('(max-width:900px)').matches || raiz.classList.contains('completa')) return;
    const r = $('#aj-tablero').getBoundingClientRect();
    if (r.top < 70 || r.bottom > innerHeight) scrollTo({top: Math.max(0, scrollY + r.top - 80), behavior: 'smooth'});
}
const mensaje = (t, tipo) => {
    // Sonido del entrenamiento: «bien», «resuelto» y «error» (un poco después del golpe de la pieza).
    if (t && (tipo === 'bien' || tipo === 'mal')) { const s = tipo === 'mal' ? 'error' : /Resuelto|Perfecto|Ganó/.test(t) ? 'logro' : 'bien'; setTimeout(() => Sonidos.tocar(s), 110); }
    // El entrenador con voz lo dice (después de lo que estaba explicando).
    if (t && (tipo === 'bien' || tipo === 'mal')) Voz.reaccion(tipo === 'mal' ? 'mal' : /Resuelto|Perfecto|Ganó/.test(t) ? 'logro' : 'bien', t);
    else if (t && t !== mensaje.dicho) Voz.decir(t, {cola: true});
    mensaje.dicho = t;
    const m = $('#aj-mensaje'); m.textContent = t || ''; m.className = 'aj-mensaje' + (tipo ? ' ' + tipo : ''); };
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
    const item = a => `<button class="aj-item" data-ap="${a.id}"><span class="aj-icono">${svgPieza('n', a.lado)}</span><span><span class="nombre d-block">${esc(a.nombre)}</span><span class="detalle">${a.trampa ? '<span class="badge text-bg-danger-subtle text-danger-emphasis me-1">Trampa</span>' : ''}${a.variante ? 'Variante · ' : a.repertorio && !a.nivel ? '' : '★'.repeat(a.nivel || 1) + '☆'.repeat(3 - (a.nivel || 1)) + ' · '}${Math.ceil(a.jugadas.length / 2)} jugadas</span></span><span class="estado">${toca(a.id) ? '<span class="badge text-bg-warning me-1">Repasar</span>' : ''}${nivelHtml(a.id)}</span></button>`;
    const repHtml = (titulo, items, rep) => {
        const hoy = items.filter(a => toca(a.id)).length, sabidas = items.filter(a => (progreso.lineas[a.id] || {}).caja >= 3).length;
        return `<details class="aj-rep" ${repAbierto === rep ? 'open' : ''}><summary><span class="aj-grupo-tit d-inline">${esc(titulo)}</span>
          <span class="small text-muted ms-1">${items.length} ramas · ${sabidas} bien sabidas${hoy ? ` · <b class="text-warning-emphasis">${hoy} para hoy</b>` : ''}</span>
          <button class="btn btn-sm btn-primary py-0 ms-2" data-rep-practicar="${esc(rep)}"><i class="fas fa-dumbbell me-1"></i>Practicar este repertorio</button></summary>${items.map(item).join('')}</details>`;
    };
    $('#aj-lista-aperturas').innerHTML = Object.entries(grupos).map(([g, items]) => {
        // Dentro de cada sección, las aperturas con variantes se agrupan en un desplegable.
        const partes = [], porRep = {};
        items.forEach(a => {
            if (!a.repertorio) return partes.push(a);
            if (!porRep[a.repertorio]) { porRep[a.repertorio] = []; partes.push(porRep[a.repertorio]); }
            porRep[a.repertorio].push(a);
        });
        if (partes.length === 1 && Array.isArray(partes[0]))
            return repHtml(g, partes[0], partes[0][0].repertorio).replace('<details class="aj-rep" ', `<details class="aj-rep" ${partes[0].length <= 6 ? 'open' : ''} `);
        return `<div class="aj-grupo-tit">${esc(g)}</div>` + partes.map(x => !Array.isArray(x) ? item(x) : x.length === 1 ? item(x[0])
            : repHtml(x[0].nombreRep || x[0].nombre, x, x[0].repertorio)).join('');
    }).join('');
    const pendientes = R.aperturas.filter(a => toca(a.id));
    $('#aj-repasar').innerHTML = pendientes.length ? `<div class="alert alert-warning py-2 px-3 small mb-2"><i class="fas fa-calendar-check me-1"></i>Para repasar hoy: ${pendientes.map(a => `<a href="#" data-repasar="${a.id}">${esc(a.nombre)}</a>`).join(', ')}.</div>` : '';
}
$('#aj-lista-aperturas').addEventListener('click', e => {
    const r = e.target.closest('[data-rep-practicar]');
    if (r) { e.preventDefault(); practicarRepertorio(r.dataset.repPracticar); return; }
    const b = e.target.closest('[data-ap]'); if (b) abrirApertura(b.dataset.ap, 'ver');
});
var repAbierto = '';
// Repertorio: primero las ramas que tocan hoy, luego las que nunca practicó y luego las de nivel más bajo.
function practicarRepertorio(rep, menos) {
    const ramas = R.aperturas.filter(a => a.repertorio === rep && a.id !== menos);
    if (!ramas.length) return;
    const caja = a => (progreso.lineas[a.id] || {}).caja || 0;
    const peso = a => toca(a.id) ? 0 : !progreso.lineas[a.id] ? 1 : 2 + caja(a);
    const min = Math.min(...ramas.map(peso)), elegibles = ramas.filter(a => peso(a) === min);
    repAbierto = rep;
    abrirApertura(elegibles[Math.floor(Math.random() * elegibles.length)].id, 'practicar');
}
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
    $('#aj-ap-editar').innerHTML = ''; $('#aj-ap-ramas').innerHTML = '';
    if (m === 'ver') verEn(0); else empezarPractica();
    mostrarTablero();
}

// Número y color de la jugada k (0 = la primera), también cuando la partida empieza en otra posición.
const esNegra = k => (k + (ap.fen && ap.fen.split(' ')[1] === 'b' ? 1 : 0)) % 2 === 1;
const numero = k => (ap.fen ? +ap.fen.split(' ')[5] || 1 : 1) + Math.floor((k + (ap.fen && ap.fen.split(' ')[1] === 'b' ? 1 : 0)) / 2);
function listaJugadas(hasta, ocultarDesde) {
    $('#aj-jugadas').innerHTML = ap.jugadas.map(([san], k) => (!esNegra(k) ? `<span class="num">${numero(k)}.</span>` : k === 0 ? `<span class="num">${numero(0)}…</span>` : '') +
        `<button data-k="${k + 1}" class="${k + 1 === hasta ? 'actual' : ''} ${ocultarDesde != null && k >= ocultarDesde ? 'oculta' : ''}">${ocultarDesde != null && k >= ocultarDesde ? '…' : san}</button>`).join(' ');
}
$('#aj-jugadas').addEventListener('click', e => { const b = e.target.closest('[data-k]'); if (b && modo === 'ver') verEn(+b.dataset.k); });

function verEn(k) {
    idx = Math.max(0, Math.min(ap.jugadas.length, k));
    const ch = new Chess(ap.fen || undefined); let ultima = null;
    for (let j = 0; j < idx; j++) { const r = ch.move(ap.jugadas[j][0]); ultima = {from: r.from, to: r.to}; }
    tablero.ch = ch; tablero.ultima = ultima; tablero.marcas = []; tablero.sel = null;
    // En «Aprender» también puede jugar la siguiente jugada en el tablero.
    tablero.alMover = mov => {
        const sig = ap.jugadas[idx];
        const prueba = new Chess(ch.fen()); const r = prueba.move(mov);
        if (sig && r.san === sig[0]) return verEn(idx + 1);
        const otra = ramasDesde(idx).find(a => a.jugadas[idx][0] === r.san);
        if (otra) { const k = idx; abrirApertura(otra.id, 'ver'); verEn(k + 1); mensaje(`Pasó a la rama «${otra.nombre}».`, 'bien'); return; }
        if (ap.propio && !sig) return agregarJugada(r.san);
        if (ap.propio) { tablero.pintar(); return ofrecerRama(r.san); }
        tablero.error(); mensaje('Esa no es la jugada de la línea. Use → para verla.', 'mal'); tablero.pintar();
    };
    tablero.pintar();
    const n = idx === 0 ? null : ap.jugadas[idx - 1];
    $('#aj-explicacion').innerHTML = n ? `<span class="jug">${numero(idx - 1)}.${esNegra(idx - 1) ? '..' : ''} ${esc(n[0])}</span> <span class="small text-muted">(${esNegra(idx - 1) ? 'negras' : 'blancas'})</span><div>${esc(n[1])}</div>`
        : '<div class="text-muted">Posición inicial. Avance con → o toque una jugada de la lista.</div>';
    if (n) Voz.decir(jugadaEnPalabras(n[0]) + '. ' + (n[1] || ''), {espanol: true});
    listaJugadas(idx);
    mensaje(idx === ap.jugadas.length ? '¡Fin de la línea! Ahora pruebe en «Practicar».' : '', idx === ap.jugadas.length ? 'bien' : '');
    pintarRamas(); pintarEditar(); pintarApMaestros(ch.fen(), ap.jugadas[idx] && ap.jugadas[idx][0]);
    controles(`<button class="btn btn-sm btn-outline-secondary" data-c="ini" title="Al principio"><i class="fas fa-backward-fast"></i></button>
      <button class="btn btn-sm btn-outline-secondary" data-c="ant" title="Devolver una jugada (←)"><i class="fas fa-chevron-left me-1"></i>Devolver</button>
      <button class="btn btn-sm btn-primary" data-c="sig" title="Siguiente jugada (→)">Adelante<i class="fas fa-chevron-right ms-1"></i></button>
      <button class="btn btn-sm btn-outline-secondary" data-c="fin" title="Al final"><i class="fas fa-forward-fast"></i></button>
      <button class="btn btn-sm btn-outline-secondary ms-auto" data-c="girar" title="Girar el tablero"><i class="fas fa-retweet"></i></button>`);
}

// --- Repertorio con variantes: ramas que se separan en la jugada k y edición de las líneas propias ----------------------
function ramasDesde(k) {
    if (!ap || !ap.repertorio) return [];
    return R.aperturas.filter(a => a.repertorio === ap.repertorio && a.id !== ap.id && a.jugadas.length > k &&
        (a.fen || '') === (ap.fen || '') && a.jugadas.slice(0, k).every((j, i) => j[0] === ap.jugadas[i][0]) && (!ap.jugadas[k] || a.jugadas[k][0] !== ap.jugadas[k][0]));
}
function pintarRamas() {
    const caja = $('#aj-ap-ramas');
    if (!ap || !ap.repertorio || modo !== 'ver') { caja.innerHTML = ''; return; }
    const otras = ramasDesde(idx), porJugada = {};
    otras.forEach(a => (porJugada[a.jugadas[idx][0]] = porJugada[a.jugadas[idx][0]] || []).push(a));
    const quien = esNegra(idx) ? 'negras' : 'blancas', propia = (ap.lado === 'w') === !esNegra(idx);
    caja.innerHTML = Object.keys(porJugada).length ? `<div class="fw-semibold mt-2">${propia ? 'Otras jugadas suyas aquí' : `Si las ${quien} juegan otra cosa`}:</div>` +
        Object.entries(porJugada).map(([san, l]) => `<button class="btn btn-sm btn-outline-secondary py-0 me-1 mt-1" data-rama="${l[0].id}"><b>${numero(idx)}.${esNegra(idx) ? '..' : ''}${esc(san)}</b>${l.length > 1 ? ` · ${l.length} ramas` : l[0].nombre.includes(san) ? '' : ` · ${esc(l[0].nombre)}`}</button>`).join('') : '';
}
$('#aj-ap-ramas').addEventListener('click', e => {
    const b = e.target.closest('[data-rama]');
    if (!b) return;
    const k = idx; abrirApertura(b.dataset.rama, 'ver'); verEn(k + 1);
});
const propioDe = a => progreso.propios.find(p => p.id === (a || ap).id);
function pintarEditar() {
    const caja = $('#aj-ap-editar');
    if (!ap || !ap.propio || modo !== 'ver') { caja.innerHTML = ''; return; }
    caja.innerHTML = `<div class="d-flex flex-wrap gap-1 mt-2">
        ${idx > 0 ? '<button class="btn btn-sm btn-outline-secondary py-0" data-ed="nota"><i class="far fa-comment me-1"></i>Consejo de esta jugada</button>' : ''}
        ${idx < ap.jugadas.length ? '<button class="btn btn-sm btn-outline-danger py-0" data-ed="cortar"><i class="fas fa-scissors me-1"></i>Borrar desde aquí</button>' : ''}
      </div><div class="text-muted mt-1">${idx === ap.jugadas.length ? 'Mueva una pieza en el tablero para alargar esta línea.' : 'Mueva otra pieza en el tablero para crear una rama nueva desde aquí.'}</div>`;
}
$('#aj-ap-editar').addEventListener('click', e => {
    const b = e.target.closest('[data-ed]');
    if (!b || !ap) return;
    const p = propioDe();
    if (!p) return;
    if (b.dataset.ed === 'nota') {
        $('#aj-ap-editar').innerHTML = `<div class="mt-2"><textarea class="form-control form-control-sm" id="aj-ed-nota" rows="2" maxlength="300" placeholder="Idea, trampa o consejo para esta jugada">${esc(p.jugadas[idx - 1][1] || '')}</textarea>
          <div class="d-flex gap-1 mt-1"><button class="btn btn-sm btn-success py-0" data-ed="nota-ok">Guardar consejo</button><button class="btn btn-sm btn-outline-secondary py-0" data-ed="nota-no">Cancelar</button></div></div>`;
        $('#aj-ed-nota').focus();
    } else if (b.dataset.ed === 'nota-ok') {
        p.jugadas[idx - 1][1] = $('#aj-ed-nota').value.trim().slice(0, 300);
        guardar(); verEn(idx);
    } else if (b.dataset.ed === 'nota-no') pintarEditar();
    else if (b.dataset.ed === 'cortar') {
        if (idx === 0) return;
        if (!confirm(`¿Borrar las jugadas desde ${numero(idx)}.${esNegra(idx) ? '..' : ''}${ap.jugadas[idx][0]} hasta el final de esta línea?`)) return;
        p.jugadas.length = idx; ap.jugadas = p.jugadas;
        guardar(); verEn(idx);
    } else if (b.dataset.ed === 'rama') crearRama(b.dataset.san);
});
function agregarJugada(san) {
    const p = propioDe();
    if (!p || p.jugadas.length >= 400) return;
    p.jugadas.push([san, '']); ap.jugadas = p.jugadas;
    guardar(); verEn(idx + 1);
    mensaje(`${san} agregada a la línea.`, 'bien');
}
function ofrecerRama(san) {
    mensaje(`${san} no está en esta línea.`, '');
    $('#aj-ap-editar').innerHTML = `<div class="mt-2"><button class="btn btn-sm btn-success py-0" data-ed="rama" data-san="${esc(san)}"><i class="fas fa-code-branch me-1"></i>Crear rama nueva con ${esc(san)}</button>
      <button class="btn btn-sm btn-outline-secondary py-0" data-ed="nota-no">Cancelar</button></div>`;
}
function crearRama(san) {
    const p = propioDe();
    if (!p) return;
    if (progreso.propios.length >= MAX_MIOS) { mensaje(`Ya tiene ${MAX_MIOS} guardados.`, 'mal'); return; }
    if (!p.grupo) { p.grupo = p.titulo.slice(0, 60); p.rama = 'Línea principal'; }
    const nombre = `${numero(idx)}.${esNegra(idx) ? '..' : ''}${san}`;
    const nueva = {id: idNuevo(), tipo: 'partida', titulo: (p.grupo + ' · ' + nombre).slice(0, 80), grupo: p.grupo, rama: nombre, fen: p.fen || '', lado: p.lado,
        jugadas: p.jugadas.slice(0, idx).map(j => [j[0], j[1]]).concat([[san, '']]), sol: [], mate: false, nota: ''};
    progreso.propios.push(nueva);
    const k = idx;
    guardar(); mezclarPropios(); abrirApertura(nueva.id, 'ver'); verEn(k + 1);
    mensaje(`Rama nueva «${nombre}». Siga moviendo para alargarla.`, 'bien');
}

function empezarPractica() {
    $('#aj-ap-editar').innerHTML = ''; $('#aj-ap-ramas').innerHTML = ''; $('#aj-ap-maestros').innerHTML = '';
    practica = {errores: 0, fallosAqui: 0, ayudado: false};
    tablero.ch = new Chess(ap.fen || undefined); tablero.ultima = null; tablero.marcas = []; tablero.sel = null; tablero.soloColor = ap.lado;
    idx = 0;
    $('#aj-explicacion').innerHTML = `<div>${ladoTexto(ap.lado)}. Juegue las jugadas de la línea; el tablero responde por el rival.</div>`;
    listaJugadas(0, 0);
    controlesPractica();
    mensaje('');
    tablero.alMover = mov => intentoPractica(mov);
    tablero.pintar();
    turnoRival();
}
function controlesPractica() {
    controles(`<button class="btn btn-sm btn-outline-secondary" data-c="devolver" title="Devolver su última jugada"><i class="fas fa-rotate-left me-1"></i>Devolver</button>
      <button class="btn btn-sm btn-outline-warning" data-c="pista-linea"><i class="far fa-lightbulb me-1"></i>Pista</button>
      <button class="btn btn-sm btn-outline-secondary" data-c="reiniciar"><i class="fas fa-arrows-rotate me-1"></i>Empezar otra vez</button>`);
}
// Devuelve hasta antes de la última jugada suya (y la respuesta del rival, si ya la hizo).
const colorDe = k => esNegra(k) ? 'b' : 'w';
function devolverPractica() {
    if (!ap || !practica) return;
    let k = idx;
    while (k > 0 && colorDe(k - 1) !== ap.lado) k--;
    if (k === 0) { mensaje('Todavía no ha jugado nada para devolver.', ''); return; }
    k--;
    limpiarTiempos();
    const ch = new Chess(ap.fen || undefined); let ultima = null;
    for (let j = 0; j < k; j++) { const r = ch.move(ap.jugadas[j][0]); ultima = {from: r.from, to: r.to}; }
    tablero.ch = ch; tablero.ultima = ultima; tablero.marcas = []; tablero.sel = null;
    idx = k; practica.fallosAqui = 0;
    $('#aj-explicacion').innerHTML = '<div class="text-muted">Jugada devuelta. Inténtelo otra vez.</div>';
    listaJugadas(idx, idx); controlesPractica(); mensaje('');
    tablero.alMover = mov => intentoPractica(mov);
    tablero.pintar();
    turnoRival();
}
function turnoRival() {
    if (idx >= ap.jugadas.length) return terminarPractica();
    const lado = tablero.ch.turn();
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
        if (esperada[1]) Voz.decir(esperada[1], {espanol: true});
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
    progreso.lineas[ap.id] = l; anotar('l'); guardar();
    $('#aj-ap-lado').innerHTML = `${ladoTexto(ap.lado)} · ${nivelHtml(ap.id)}`;
    const cuando = INTERVALOS[l.caja] === 1 ? 'mañana' : `en ${INTERVALOS[l.caja]} días`;
    mensaje(practica.errores === 0 ? `¡Perfecto, sin errores! Sube al nivel ${l.caja}. Repásela ${cuando}.` : `Terminó con ${practica.errores} ${practica.errores === 1 ? 'error' : 'errores'}. Vuelva a intentarlo: cuando la haga sin errores, sube de nivel.`, practica.errores === 0 ? 'bien' : 'mal');
    tablero.alMover = null;
    listaJugadas(idx);
    if (ap.repertorio && R.aperturas.filter(a => a.repertorio === ap.repertorio).length > 1)
        controles(`<button class="btn btn-sm btn-primary" data-c="otra-rama"><i class="fas fa-code-branch me-1"></i>Otra rama del repertorio</button>
          <button class="btn btn-sm btn-outline-secondary" data-c="reiniciar"><i class="fas fa-rotate-left me-1"></i>Repetir esta</button>`);
    else controles(`<button class="btn btn-sm btn-outline-secondary" data-c="reiniciar"><i class="fas fa-rotate-left me-1"></i>Repetir esta</button>`);
}

// --- Ejercicios -----------------------------------------------------------------------------------------------------
let ej = null, paso = 0, ejFallos = 0, ejPista = false;
// Mates que se le escaparon en sus partidas: se repasan con fechas (como el repertorio) hasta que salgan solos.
var MATES_ESC = 'Mates que se me escaparon', ERRORES_REP = 'Mis errores para repasar', REPASO = new Set([MATES_ESC, ERRORES_REP]);
const MOTIVO_CORTO = {t: 'táctica', m: 'movilidad', c: 'centro', s: 'espacio', d: 'desarrollo', r: 'rey', e: 'peones', a: 'actividad', x: 'cálculo'};
const tocaMate = e => { const pr = progreso.ejercicios[e.id]; return !pr || !pr.proxima || pr.proxima <= HOY; };
const matesHoy = () => R.ejercicios.filter(e => e.tema === MATES_ESC && tocaMate(e));
const erroresHoy = () => R.ejercicios.filter(e => e.tema === ERRORES_REP && tocaMate(e));
const hoyDe = tema => tema === MATES_ESC ? matesHoy() : erroresHoy();
function repasoMate(acierto) {
    const pr = progreso.ejercicios[ej.id] = progreso.ejercicios[ej.id] || {resuelto: false, intentos: 0};
    pr.caja = acierto ? Math.min(5, (pr.caja || 0) + 1) : 1;
    pr.proxima = sumarDias(HOY, INTERVALOS[pr.caja]);
    return INTERVALOS[pr.caja] === 1 ? 'mañana' : `en ${INTERVALOS[pr.caja]} días`;
}
function listaEjercicios() {
    const grupos = {};
    R.ejercicios.forEach(e => (grupos[e.tema] = grupos[e.tema] || []).push(e));
    const hechos = R.ejercicios.filter(e => (progreso.ejercicios[e.id] || {}).resuelto).length;
    $('#aj-lista-ejercicios').innerHTML = `<div class="small mb-1">Resueltos: <b>${hechos}</b> de ${R.ejercicios.length}</div>` +
        `<div class="progress mb-2" style="height:8px"><div class="progress-bar bg-success" style="width:${100 * hechos / R.ejercicios.length}%"></div></div>` +
        Object.entries(grupos).sort(([a], [b]) => (b === MATES_ESC) - (a === MATES_ESC)).map(([g, items]) => `<div class="aj-grupo-tit">${esc(g)}</div>` +
            (g === MATES_ESC ? `<div class="small text-muted mb-1">Mates que tuvo en sus partidas y no vio. Vuelven cada vez más espaciados (1, 3, 7, 14 y 30 días) cuando los resuelve a la primera.
              ${matesHoy().length ? `<button class="btn btn-sm btn-danger ms-1" data-mates-hoy><i class="fas fa-calendar-check me-1"></i>Repasar hoy (${matesHoy().length})</button>` : '<span class="text-success">Hoy no le toca ninguno.</span>'}</div>` : '') +
            (g === ERRORES_REP ? `<div class="small text-muted mb-1">Las posiciones donde se equivocó en sus partidas. También vuelven con fechas (1, 3, 7, 14 y 30 días) hasta que las resuelva sin dudar.
              ${erroresHoy().length ? `<button class="btn btn-sm btn-warning ms-1" data-errores-hoy><i class="fas fa-calendar-check me-1"></i>Repasar hoy (${erroresHoy().length})</button>` : '<span class="text-success">Hoy no le toca ninguno.</span>'}</div>` : '') + items.map(e => {
            const pr = progreso.ejercicios[e.id] || {};
            const turno = e.fen.split(' ')[1];
            return `<button class="aj-item" data-ej="${e.id}"><span class="aj-icono">${svgPieza('k', turno)}</span><span><span class="nombre d-block">${esc(e.titulo)}</span><span class="detalle">Juegan las ${turno === 'w' ? 'blancas' : 'negras'}${e.motivo && e.motivo !== 't' && e.motivo !== 'x' ? ` · <i class="fas fa-chess-board"></i> ${MOTIVO_CORTO[e.motivo]}` : ''}</span></span><span class="estado">${REPASO.has(e.tema) && pr.proxima ? (pr.proxima <= HOY ? '<span class="badge text-bg-danger">Hoy</span>' : `<span class="badge text-bg-light border" title="Próximo repaso">${pr.proxima.slice(5).split('-').reverse().join('/')}</span>`) : ''}${pr.resuelto ? '<i class="fas fa-circle-check text-success fs-5"></i>' : ''}</span></button>`;
        }).join('')).join('');
}
$('#aj-lista-ejercicios').addEventListener('click', e => {
    if (e.target.closest('[data-mates-hoy]')) { const m = matesHoy()[0]; if (m) abrirEjercicio(m.id); return; }
    if (e.target.closest('[data-errores-hoy]')) { const m = erroresHoy()[0]; if (m) abrirEjercicio(m.id); return; }
    const b = e.target.closest('[data-ej]'); if (b) abrirEjercicio(b.dataset.ej);
});
$('#aj-volver-ejercicios').addEventListener('click', () => { ej = null; limpiarTiempos(); $('#aj-ejercicio').classList.add('d-none'); $('#aj-lista-ejercicios').classList.remove('d-none'); listaEjercicios(); posicionLibre(); });

function abrirEjercicio(id) {
    limpiarTiempos();
    ej = R.ejercicios.find(e => e.id === id); paso = 0; ejFallos = 0; ejPista = false;
    $('#aj-lista-ejercicios').classList.add('d-none'); $('#aj-ejercicio').classList.remove('d-none');
    $('#aj-ej-tema').textContent = ej.tema; $('#aj-ej-titulo').textContent = ej.titulo; $('#aj-ej-pista').textContent = '';
    const turno = ej.fen.split(' ')[1];
    $('#aj-ej-turno').innerHTML = `Juegan las <b>${turno === 'w' ? 'blancas' : 'negras'}</b>. ${/^Mate/.test(ej.tema) || ej.mate ? 'Encuentre el mate.' : 'Encuentre la mejor jugada.'}`;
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
    const valeMate = (final || ej.mate) && (/^Mate/.test(ej.tema) || ej.mate) && prueba.isCheckmate();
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
    progreso.ejercicios[ej.id] = pr;
    const cuando = REPASO.has(ej.tema) ? repasoMate(ejFallos === 0 && !ejPista) : '';
    anotar('e'); guardar(); revisarLogros();
    const quedan = REPASO.has(ej.tema) ? hoyDe(ej.tema).length : 0;
    mensaje((ejFallos === 0 ? (otraSolucion ? '¡Resuelto! Esa también sirve.' : '¡Resuelto a la primera!') : '¡Resuelto!') +
        (cuando ? ` ${ej.tema === MATES_ESC ? 'Este mate' : 'Esta posición'} vuelve ${cuando}.${quedan ? ` Le quedan ${quedan} para hoy: toque «Siguiente».` : ''}` : ''), 'bien');
    mostrarIdea();
}
// Los trucos de posición explican la idea al terminar, para recordarla en partidas.
function mostrarIdea() { if (ej && ej.idea) $('#aj-ej-pista').innerHTML = `<div class="alert alert-info py-2 px-3 mb-0"><b><i class="far fa-lightbulb me-1"></i>La idea:</b> ${esc(ej.idea)}</div>`; }
$('#aj-pista').addEventListener('click', () => {
    if (!ej) return;
    ejPista = true;
    $('#aj-ej-pista').textContent = ej.pista;
    const m = new Chess(tablero.ch.fen()).move(ej.sol[paso]);
    tablero.marcas = [m.from]; tablero.pintar();
});
$('#aj-solucion').addEventListener('click', () => {
    if (!ej) return;
    limpiarTiempos(); abrirEjercicio(ej.id); tablero.alMover = null;
    if (REPASO.has(ej.tema)) { repasoMate(false); guardar(); }
    mensaje('Solución: ' + ej.sol.join(' ') + (REPASO.has(ej.tema) ? ' (vuelve mañana para repasarla)' : ''), '');
    ej.sol.forEach((m, k) => despues(700 * (k + 1), () => tablero.jugar(m)));
    despues(700 * (ej.sol.length + 1), mostrarIdea);
});
$('#aj-reintentar').addEventListener('click', () => ej && abrirEjercicio(ej.id));
$('#aj-siguiente-ej').addEventListener('click', () => {
    if (!ej) return;
    const k = R.ejercicios.findIndex(e => e.id === ej.id);
    const pendiente = (REPASO.has(ej.tema) && hoyDe(ej.tema).find(e => e.id !== ej.id)) ||
        R.ejercicios.slice(k + 1).concat(R.ejercicios.slice(0, k)).find(e => !(progreso.ejercicios[e.id] || {}).resuelto);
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
// Abre la pestaña de táctica en un modo (y un tema, si es el modo «tema»).
function irTactica(m, tema) {
    if (tema) {
        if (!$(`#aj-tac-tema option[value="${tema}"]`)) $('#aj-tac-tema').insertAdjacentHTML('beforeend', `<option value="${tema}">${esc(TEMAS_ES[tema] || tema)}</option>`);
        $('#aj-tac-tema').value = tema;
    }
    if (tema || m !== tacModo) tac = null;
    tacModo = m;
    $$('.aj-tac-modos [data-modo]').forEach(x => x.classList.toggle('activo', x.dataset.modo === tacModo));
    $('#aj-tac-tema').classList.toggle('d-none', tacModo !== 'tema'); $('#aj-tac-rush').classList.add('d-none'); rush = null;
    irA('#aj-p-tactica');
}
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
    const r = a.id && progreso.respuestas[a.id];
    return `<div class="aj-act tarea ${r ? 'respondida' : ''}" data-tarea="${a.id || ''}"><i class="fas ${r ? 'fa-circle-check' : 'fa-pencil'}"></i><div class="flex-grow-1">
        <span>${esc(a.t)}</span>
        ${r ? `<div class="aj-resp-hecha"><b>Mi respuesta</b> <small class="text-muted">(${esc(r.fecha)})</small><div>${esc(r.texto)}</div></div>` : ''}
        ${a.id ? `<div class="aj-resp d-none"><textarea class="form-control form-control-sm" rows="3" maxlength="2000" placeholder="Escriba aquí lo que hizo o su respuesta (por ejemplo: las casillas, las jugadas o lo que descubrió)">${r ? esc(r.texto) : ''}</textarea>
            <div class="d-flex gap-2 mt-1"><button type="button" class="btn btn-sm btn-success" data-resp-enviar><i class="fas fa-paper-plane me-1"></i>Enviar respuesta</button>
            <button type="button" class="btn btn-sm btn-link" data-resp-cancelar>Cancelar</button></div></div>
        <button type="button" class="btn btn-sm btn-outline-success mt-1 aj-resp-abrir" data-resp-abrir><i class="fas fa-pen-to-square me-1"></i>${r ? 'Cambiar mi respuesta' : 'Responder'}</button>` : ''}
    </div></div>`;
}
// Cada tarea del plan tiene su id (sesión + número) para guardar la respuesta.
P.etapas.forEach(et => et.sesiones.forEach(s => s.actividades.forEach((a, k) => { if (a.t) a.id = s.id + '_t' + (k + 1); })));
progreso.respuestas = progreso.respuestas && typeof progreso.respuestas === 'object' ? progreso.respuestas : {};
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
    const t = e.target.closest('[data-tarea]');
    if (t && e.target.closest('[data-resp-abrir]')) { t.querySelector('.aj-resp').classList.remove('d-none'); e.target.closest('[data-resp-abrir]').classList.add('d-none'); t.querySelector('textarea').focus(); return; }
    if (t && e.target.closest('[data-resp-cancelar]')) { listaPlan(); return; }
    if (t && e.target.closest('[data-resp-enviar]')) {
        const texto = t.querySelector('textarea').value.trim().slice(0, 2000);
        if (!texto) { t.querySelector('textarea').focus(); return; }
        progreso.respuestas[t.dataset.tarea] = {texto, fecha: HOY};
        // Si ya respondió todas las tareas de la sesión, la sesión queda hecha.
        const ses = P.etapas.flatMap(x => x.sesiones).find(x => x.actividades.some(a => a.id === t.dataset.tarea));
        if (ses && ses.actividades.filter(a => a.id).every(a => progreso.respuestas[a.id]) && !progreso.plan[ses.id]) progreso.plan[ses.id] = HOY;
        guardar(); listaPlan();
        const nuevo = document.querySelector(`[data-tarea="${t.dataset.tarea}"]`);
        if (nuevo) { nuevo.insertAdjacentHTML('beforeend', '<div class="aj-resp-ok small text-success fw-semibold"><i class="fas fa-check me-1"></i>Respuesta enviada y guardada</div>'); }
        return;
    }
    const b = e.target.closest('[data-plan-ap],[data-plan-ej],[data-plan-pr]');
    if (!b) return;
    if (b.dataset.planAp) { abrirApertura(b.dataset.planAp, 'ver'); irA('#aj-p-aperturas'); }
    else if (b.dataset.planEj) {
        const lista = R.ejercicios.filter(x => x.tema === b.dataset.planEj);
        const e1 = lista.find(x => !(progreso.ejercicios[x.id] || {}).resuelto) || lista[0];
        abrirEjercicio(e1.id); irA('#aj-p-ejercicios');
    } else { principioPedido = +b.dataset.planPr; irA('#aj-p-principios'); }
});

// --- Reto de 30 días --------------------------------------------------------------------------------------------------
// Un día por vez: la idea en el tablero, la práctica (se marca sola cuando la hace en el entrenador) y una pregunta o una jugada.
// Se guarda en progreso.reto: {modo, ini, dias: {n: {f, h: [prácticas hechas], b: [de dónde parte cada conteo], r, ok}}, auto, rep}.
const RT = window.PLAN30_AJEDREZ || {semanas: [], dias: [], auto: {}};
progreso.reto = progreso.reto && typeof progreso.reto === 'object' ? progreso.reto : {};
['dias', 'auto', 'rep'].forEach(k => { progreso.reto[k] = progreso.reto[k] || {}; });
var retoDia = 0;                  // el día que se está viendo
var retoFallos = 0, retoDesde = 0; // intentos en la jugada del día; día desde el que se salió a practicar
var finalPedido = null;
const NIVELES_AUTO = ['Me cuesta', 'A veces', 'Ya me sale'];
const REP_TXT = {b: ['Con blancas', 'Con blancas'], e4: ['Con negras contra 1.e4', 'Contra 1.e4'], d4: ['Con negras contra 1.d4', 'Contra 1.d4']};
const retoDe = n => RT.dias.find(d => d.n === n);
const retoSt = n => progreso.reto.dias[n] = progreso.reto.dias[n] || {h: [], b: [], r: null, ok: false};
const retoHecho = n => !!(progreso.reto.dias[n] || {}).f;
const retoHechos = () => RT.dias.filter(d => retoHecho(d.n)).length;
const retoSigue = () => { const d = RT.dias.find(x => !retoHecho(x.n)); return d ? d.n : 0; };
const planModo = () => RT.dias.length && (progreso.reto.modo || (!progreso.reto.ini && Object.keys(progreso.plan).length ? 'etapas' : 'reto')) === 'reto' ? 'reto' : 'etapas';
const sumaAct = k => Object.values(actividad().dias).reduce((s, d) => s + (d[k] || 0), 0);
const aperturaDe = id => R.aperturas.find(a => a.id === id);

// Cuánto lleva de una práctica (un número que solo sube) y cuánto hace falta desde que abrió el día.
function retoCuenta(h) {
    if (h.ap) return (progreso.lineas[h.ap] || {}).intentos || 0;
    if (h.ej) return (progreso.ejercicios[h.ej] || {}).intentos || 0;
    if (h.tema) return (tacDatos().temas[h.tema] || [0, 0])[1];
    if (h.tac || h.fallados) return tacDatos().hechos;
    if (h.fin) return (((progreso.juego || {}).finales || {})[h.fin] || [0, 0])[1];
    if (h.jugar) return sumaAct('j');
    if (h.analizar) return sumaAct('a');
    return 0;
}
const retoMeta = h => h.tema ? h.n : h.tac || (h.fallados ? 3 : h.jugar || h.analizar || 1);
const retoSola = h => !(h.pr || h.txt || h.rep || (h.ap && h.m === 'ver'));      // ¿se marca con el conteo?
function retoLleva(d, k) {
    const st = retoSt(d.n), h = d.h[k];
    return Math.max(0, Math.min(retoMeta(h), retoCuenta(h) - (st.b[k] || 0)));
}
function retoTarea(d, k) { return retoSt(d.n).h.includes(k); }
function retoMarcar(d, k, si = true) {
    const st = retoSt(d.n);
    st.h = st.h.filter(x => x !== k);
    if (si) st.h.push(k);
}
// Mira qué prácticas ya se cumplieron y si con eso el día quedó completo.
function retoRevisar(n) {
    const d = retoDe(n);
    if (!d) return;
    const st = retoSt(n);
    d.h.forEach((h, k) => {
        if (st.h.includes(k)) return;
        if (retoSola(h) && retoLleva(d, k) >= retoMeta(h)) st.h.push(k);
        else if (h.fallados && !tacDatos().fallados.length) st.h.push(k);
        else if (h.rep && ['b', 'e4', 'd4'].every(x => progreso.reto.rep[x])) st.h.push(k);
    });
    const completa = st.h.length >= d.h.length && st.r !== null && (!d.auto || (progreso.reto.auto[d.auto] || []).filter(Boolean).length === RT.auto[d.auto].length);
    if (completa && !st.f) retoTerminar(n);
}
function retoTerminar(n) {
    const st = retoSt(n);
    st.f = HOY; guardar(); revisarLogros();
    Sonidos.tocar('logro');
    const q = retoHechos();
    aviso(q >= RT.dias.length ? '🏁' : '✅', q >= RT.dias.length ? '<b>¡Terminó los 30 días!</b> Mire su autoevaluación: ahí está el plan que sigue.' : `<b>Día ${n} hecho.</b> Lleva ${q} de ${RT.dias.length}.`);
}
function abrirDiaReto(n) {
    const d = retoDe(n);
    if (!d) return;
    retoDia = n; retoFallos = 0;
    const st = retoSt(n);
    if (!st.b.length) { st.b = d.h.map(retoCuenta); guardar(); }
    listaReto(); ponerReto();
    retoMostrar($('#aj-reto-dia'));
}
// Deja algo a la vista. En una sola columna el tablero queda fijo arriba: lo que se busca va justo debajo.
function retoMostrar(nodo) {
    if (!nodo) return;
    const y = nodo.getBoundingClientRect().top, caja = $('.aj-tablero-caja'), una = matchMedia('(max-width:900px)').matches;
    const tope = una ? (parseFloat(getComputedStyle(caja).top) || 70) + caja.offsetHeight + 8 : 80;
    if (una || y < 70 || y > innerHeight * .6) scrollTo({top: Math.max(0, scrollY + y - tope), behavior: 'auto'});
}
// La posición del día en el tablero; si el día pide una jugada, queda lista para moverla.
function ponerReto() {
    const d = retoDe(retoDia);
    if (!d) { posicionLibre(); return; }
    limpiarTiempos(); editorFuera();
    const st = retoSt(d.n), falta = d.j && st.r === null;
    tablero.ch = new Chess(d.fen); tablero.orient = d.de || 'w'; tablero.ultima = null; tablero.marcas = []; tablero.sel = null;
    tablero.flechas = (d.fl || []).slice(); tablero.soloColor = falta ? d.fen.split(' ')[1] : null;
    tablero.alMover = falta ? intentoReto : null;
    controles(''); mensaje(falta ? d.j.p : `Día ${d.n}. ${d.t}`);
    tablero.pintar();
}
function intentoReto(mov) {
    const d = retoDe(retoDia), ch = new Chess(d.fen), r = ch.move(mov), san = r.san.replace(/[+#]/g, '');
    if (d.j.sol.includes(r.san) || (d.j.otras || []).includes(r.san) || (d.j.mate && ch.isCheckmate())) {
        tablero.flechas = []; tablero.jugar(mov); tablero.alMover = null;
        const st = retoSt(d.n); st.r = retoFallos; st.ok = retoFallos === 0; guardar();
        mensaje(retoFallos ? '¡Resuelto!' : '¡Resuelto a la primera!', 'bien');
        retoRevisar(d.n); listaReto();
        return;
    }
    retoFallos++;
    tablero.error(); tablero.pintar();
    // Por qué no: lo que se escribió para esa jugada, el ahogado, o el mate que deja el rival.
    let porque = (d.j.no || {})[san];
    if (!porque && ch.isStalemate()) porque = `Con ${r.san} el rey queda ahogado: son tablas.`;
    if (!porque) { const m = ch.moves().find(x => x.endsWith('#')); if (m) porque = `Con ${r.san} el rival da mate: ${m}.`; }
    mensaje(porque || (retoFallos > 1 ? 'Todavía no. Toque «Pista» si quiere saber cuál pieza mover.' : 'No es esa. Mire otra vez qué pide la posición.'), 'mal');
}

function retoActHtml(d, h, k) {
    const hecha = retoTarea(d, k), meta = retoMeta(h);
    let ico = 'fa-bolt', t = '', nota = '';
    if (h.ap) { ico = 'fa-chess-knight'; t = `${h.m === 'ver' ? 'Aprender' : 'Practicar'}: ${(aperturaDe(h.ap) || {}).nombre || h.ap}`; nota = h.m === 'ver' ? 'Recórrala jugada por jugada' : 'Juéguela de memoria'; }
    else if (h.ej) { const e = R.ejercicios.find(x => x.id === h.ej) || {}; ico = 'fa-puzzle-piece'; t = `Ejercicio: ${e.titulo || h.ej}`; nota = e.tema || ''; }
    else if (h.tema) { t = `Táctica: ${TEMAS_ES[h.tema]}`; nota = `${h.n} problemas`; }
    else if (h.tac) { t = 'Táctica a su nivel'; nota = `${h.tac} problemas`; }
    else if (h.fallados) { ico = 'fa-rotate'; t = 'Repase los problemas que falló'; nota = '3 problemas, o todos si son menos'; }
    else if (h.fin) { ico = 'fa-flag-checkered'; t = `Final: ${FINALES.find(f => f.id === h.fin).t}`; nota = 'Contra la computadora en su máximo nivel'; }
    else if (h.jugar) { ico = 'fa-chess'; t = 'Juegue una partida larga'; nota = '10 minutos o más por lado. Si la jugó en otro sitio, márquela usted'; }
    else if (h.analizar) { ico = 'fa-magnifying-glass-chart'; t = 'Analice una partida suya'; nota = 'Primero usted solo; después, el motor'; }
    else if (h.pr) { ico = 'fa-lightbulb'; t = `Principio: ${h.pr}`; }
    else if (h.rep) return `<div class="aj-reto-tarea ${hecha ? 'hecha' : ''}"><span class="marca" aria-hidden="true"><i class="fas ${hecha ? 'fa-circle-check' : 'fa-list-check'}"></i></span><div class="flex-grow-1"><b>Escoja sus tres aperturas</b>${retoRepHtml(true)}</div></div>`;
    else t = h.txt || '';
    const lleva = !hecha && retoSola(h) && meta > 1 ? retoLleva(d, k) : 0;
    return `<div class="aj-reto-tarea ${hecha ? 'hecha' : ''}">
        <button type="button" class="marca" data-reto-marca="${k}" aria-pressed="${hecha}" title="${hecha ? 'Quitar la marca' : 'Marcar como hecha'}"><i class="${hecha ? 'fas fa-circle-check' : 'far fa-circle'}"></i></button>
        <button type="button" class="ir" data-reto-ir="${k}"><i class="fas ${ico}"></i><span><b>${esc(t)}</b>${nota ? `<small>${esc(nota)}${lleva ? ` · lleva ${lleva}` : ''}</small>` : ''}</span><i class="fas fa-chevron-right flecha"></i></button></div>`;
}
function retoPreguntaHtml(d, st) {
    if (d.j) {
        const lista = st.r !== null;
        return `<div class="aj-reto-pregunta"><p class="mb-2"><b>${esc(d.j.p)}</b></p>` + (lista
            ? `<div class="aj-reto-por ${st.ok ? 'bien' : ''}"><b>${st.ok ? 'A la primera.' : 'Resuelta.'}</b> ${esc(d.j.por)}</div><button type="button" class="btn btn-sm btn-link px-0" data-reto="otra"><i class="fas fa-rotate-left me-1"></i>Hacerla otra vez</button>`
            : `<div class="aj-reto-mueva"><i class="fas fa-hand-pointer me-1"></i>Mueva la pieza en el tablero.</div>
               <div class="d-flex flex-wrap gap-2 mt-2"><button type="button" class="btn btn-sm btn-outline-primary" data-reto="tablero"><i class="fas fa-chess-board me-1"></i>Poner la posición</button><button type="button" class="btn btn-sm btn-outline-secondary" data-reto="pista"><i class="fas fa-lightbulb me-1"></i>Pista</button><button type="button" class="btn btn-sm btn-outline-secondary" data-reto="solucion">Ver la solución</button></div>`) + '</div>';
    }
    const ya = st.r !== null;
    return `<div class="aj-reto-pregunta"><p class="mb-2"><b>${esc(d.q.p)}</b></p><div class="aj-reto-op">${d.q.op.map((o, k) => `<button type="button" data-reto-op="${k}" ${ya ? 'disabled' : ''} class="${ya && k === d.q.r ? 'bien' : ya && k === st.r ? 'mal' : ''}"><span class="letra">${'ABCD'[k]}</span><span>${esc(o)}</span></button>`).join('')}</div>` +
        (ya ? `<div class="aj-reto-por ${st.ok ? 'bien' : ''}"><b>${st.ok ? '¡Correcto!' : `La respuesta es la ${'ABCD'[d.q.r]}.`}</b> ${esc(d.q.por)}</div>` : '') + '</div>';
}
function retoRepHtml(editar) {
    const rep = progreso.reto.rep;
    if (editar) return `<div class="aj-reto-rep">${Object.entries(REP_TXT).map(([k, [grupo, t]]) => `<label><span>${t}</span><select class="form-select form-select-sm" data-reto-rep="${k}"><option value="">Escoja…</option>${R.aperturas.filter(a => !a.propio && !a.variante && a.grupo === grupo)
        .map(a => `<option value="${a.id}" ${rep[k] === a.id ? 'selected' : ''}>${esc(a.nombre)}</option>`).join('')}</select></label>`).join('')}</div>`;
    const mias = Object.entries(REP_TXT).filter(([k]) => aperturaDe(rep[k]));
    return mias.length ? `<div class="aj-reto-caja"><div class="fw-bold small mb-1"><i class="fas fa-chess-knight me-1"></i>Mi repertorio</div><div class="aj-acts mt-0">${mias.map(([k, [, t]]) => `<button type="button" class="aj-act" data-reto-practicar="${rep[k]}"><i class="fas fa-dumbbell"></i><span><small class="text-muted">${t}</small><br><b>${esc(aperturaDe(rep[k]).nombre)}</b> ${nivelHtml(rep[k])}</span></button>`).join('')}</div></div>` : '';
}
function retoAutoHtml(s) {
    const r = progreso.reto.auto[s] || [], items = RT.auto[s] || [];
    const flojos = items.map((x, k) => [x, r[k]]).filter(([, v]) => v === 1 || v === 2);
    return `<h4><i class="fas fa-clipboard-check"></i>Autoevaluación de la semana ${s}</h4><div class="aj-reto-auto">${items.map(([t], k) => `<div class="fila"><span>${esc(t)}</span><div role="group" aria-label="${esc(t)}">${NIVELES_AUTO.map((n, j) => `<button type="button" data-reto-auto="${s}:${k}:${j + 1}" aria-pressed="${r[k] === j + 1}" class="n${j + 1} ${r[k] === j + 1 ? 'activo' : ''}">${n}</button>`).join('')}</div></div>`).join('')}</div>` +
        (r.filter(Boolean).length === items.length ? `<div class="aj-reto-por ${flojos.length ? '' : 'bien'}">${flojos.length ? `<b>Para repasar:</b> ${[...new Set(flojos.sort((a, b) => a[1] - b[1]).map(([x]) => x[1]))].map(n => `<button type="button" class="btn btn-sm btn-outline-primary py-0 me-1" data-reto-dia="${n}">Día ${n}</button>`).join('')}` : '<b>Semana firme.</b> Puede seguir con la próxima.'}</div>` : '');
}
function listaReto() {
    const caja = $('#aj-plan'), total = RT.dias.length, hechos = retoHechos(), sigue = retoSigue();
    if (!progreso.reto.ini) {
        caja.innerHTML = `<div class="aj-reto-inicio"><h2>Reto de 30 días</h2><p>Un día, una idea. Cada día trae una explicación corta en el tablero, práctica en el entrenador y una pregunta. Son unos 20 o 30 minutos; los días de partida, un poco más.</p>
            <div class="semanas">${RT.semanas.map(s => `<div style="--sem:${s.color}"><b>Semana ${s.n}</b><span>${esc(s.t)}</span><small>${esc(s.meta)}</small></div>`).join('')}</div>
            <button type="button" class="btn btn-primary" data-reto="empezar"><i class="fas fa-play me-1"></i>Empezar el día 1</button></div>`;
        return;
    }
    if (!retoDia) retoDia = sigue || total;
    retoRevisar(retoDia);
    const d = retoDe(retoDia), st = retoSt(d.n), sem = RT.semanas.find(s => s.n === d.s), hechoHoy = Object.values(progreso.reto.dias).some(x => x.f === HOY);
    caja.innerHTML = `<div class="aj-plan-cabeza"><div class="d-flex justify-content-between align-items-baseline"><div><b>${retoHechos()}</b> de ${total} días</div><div class="small text-muted">${racha() ? `🔥 ${racha()} ${racha() === 1 ? 'día seguido' : 'días seguidos'} entrenando` : ''}</div></div>
        <div class="progress my-2" style="height:8px"><div class="progress-bar bg-success" style="width:${100 * retoHechos() / total}%"></div></div>
        <div class="aj-reto-mapa">${RT.semanas.map(s => `<div style="--sem:${s.color}"><span class="t">Semana ${s.n}</span>${RT.dias.filter(x => x.s === s.n).map(x => `<button type="button" data-reto-dia="${x.n}" class="${retoHecho(x.n) ? 'hecho' : ''} ${x.n === retoDia ? 'viendo' : ''} ${x.n === retoSigue() ? 'sigue' : ''}" title="Día ${x.n}: ${esc(x.t)}" aria-label="Día ${x.n}: ${esc(x.t)}${retoHecho(x.n) ? ', hecho' : ''}">${x.n}</button>`).join('')}</div>`).join('')}</div>
        ${hechoHoy && retoSigue() && retoDia === retoSigue() ? '<div class="small text-muted mt-2"><i class="far fa-moon me-1"></i>Ya hizo un día hoy. Puede adelantar este o dejarlo para mañana.</div>' : ''}</div>
      <article class="aj-reto-dia" id="aj-reto-dia" style="--sem:${sem.color}">
        <div class="sobre">Semana ${sem.n} · ${esc(sem.t)}</div>
        <h2>Día ${d.n}. ${esc(d.t)}${retoHecho(d.n) ? ' <i class="fas fa-circle-check text-success" title="Hecho"></i>' : ''}</h2>
        <p class="obj">${esc(d.o)}</p>
        <h4><i class="fas fa-book-open"></i>La idea</h4>
        ${d.x.map(p => `<p>${esc(p)}</p>`).join('')}
        <div class="d-flex flex-wrap gap-2 mb-2"><button type="button" class="btn btn-sm btn-outline-primary" data-reto="tablero"><i class="fas fa-chess-board me-1"></i>Ver en el tablero</button>${Voz.disponible() ? '<button type="button" class="btn btn-sm btn-outline-secondary" data-reto="oir"><i class="fas fa-volume-high me-1"></i>Escuchar</button>' : ''}</div>
        <h4><i class="fas fa-${d.j ? 'chess-queen' : 'circle-question'}"></i>${d.j ? 'La jugada del día' : 'La pregunta del día'}</h4>
        ${retoPreguntaHtml(d, st)}
        <h4><i class="fas fa-dumbbell"></i>Práctica <small>${st.h.length} de ${d.h.length}</small></h4>
        <div class="aj-reto-tareas">${d.h.map((h, k) => retoActHtml(d, h, k)).join('')}</div>
        <div class="aj-reto-vigile"><i class="fas fa-eye"></i><div><b>Vigile hoy en sus partidas</b>${esc(d.v)}</div></div>
        ${d.auto ? retoAutoHtml(d.auto) : ''}
        <div class="pie"><button type="button" class="btn btn-sm btn-outline-secondary" data-reto-dia="${d.n - 1}" ${d.n === 1 ? 'disabled' : ''}><i class="fas fa-arrow-left me-1"></i>Anterior</button>
          ${retoHecho(d.n) ? '<span class="small text-success fw-semibold"><i class="fas fa-check me-1"></i>Día hecho</span>' : '<button type="button" class="btn btn-sm btn-success" data-reto="cerrar"><i class="fas fa-check me-1"></i>Dar el día por hecho</button>'}
          <button type="button" class="btn btn-sm btn-outline-secondary" data-reto-dia="${d.n + 1}" ${d.n === total ? 'disabled' : ''}>Siguiente<i class="fas fa-arrow-right ms-1"></i></button></div>
      </article>${d.n === 21 ? '' : retoRepHtml(false)}`;
}
function pintarPlan() {
    const m = planModo();
    $$('#aj-plan-modos [data-plan-modo]').forEach(b => { b.classList.toggle('activo', b.dataset.planModo === m); b.setAttribute('aria-pressed', b.dataset.planModo === m); });
    if (m === 'reto') listaReto(); else listaPlan();
    retoVolver();
}
// Al entrar a la pestaña: la lista y, si va en el reto, la posición del día.
function entrarPlan() {
    const vuelve = retoDesde;
    retoDesde = 0;
    pintarPlan();
    if (planModo() === 'reto' && progreso.reto.ini) ponerReto(); else posicionLibre();
    if (vuelve) retoMostrar($('#aj-plan .aj-reto-tareas'));
}
// La tira de arriba mientras practica: qué día es, cuánto lleva y el botón para volver.
function retoVolver() {
    const t = $('#aj-reto-volver'), d = retoDesde && retoDe(retoDesde);
    if (!t) return;
    t.classList.toggle('d-none', !d);
    if (!d) return;
    retoRevisar(d.n);
    const k = retoVolver.k, h = d.h[k], hecha = retoTarea(d, k), meta = h ? retoMeta(h) : 1;
    t.innerHTML = `<span><b>Reto · Día ${d.n}</b> ${esc(d.t)}${h && retoSola(h) && meta > 1 && !hecha ? ` · <b>${retoLleva(d, k)} de ${meta}</b>` : ''}${hecha ? ' · <i class="fas fa-circle-check text-success"></i> práctica hecha' : ''}</span><button type="button" class="btn btn-sm btn-primary" data-reto="volver"><i class="fas fa-arrow-left me-1"></i>Volver al día</button>`;
}
function retoIr(k) {
    const d = retoDe(retoDia), h = d.h[k];
    retoVolver.k = k;
    if (h.ap) { irA('#aj-p-aperturas'); abrirApertura(h.ap, h.m); if (h.m === 'ver') retoMarcar(d, k); }
    else if (h.ej) { irA('#aj-p-ejercicios'); abrirEjercicio(h.ej); }
    else if (h.tema) irTactica('tema', h.tema);
    else if (h.tac) irTactica('entrenar');
    else if (h.fallados) irTactica(tacDatos().fallados.length ? 'fallados' : 'entrenar');
    else if (h.fin) { finalPedido = h.fin; irA('#aj-p-jugar'); }
    else if (h.jugar) irA('#aj-p-jugar');
    else if (h.analizar) irA('#aj-p-analizar');
    else if (h.pr) { principioPedido = R.principios.findIndex(y => y.titulo === h.pr); retoMarcar(d, k); irA('#aj-p-principios'); }
    guardar();
    retoDesde = d.n;
    retoVolver();
    setTimeout(() => retoMostrar($('#aj-reto-volver')), 250);       // cuando la otra pestaña ya se ve
}
$('#aj-plan-modos').addEventListener('click', e => {
    const b = e.target.closest('[data-plan-modo]');
    if (!b) return;
    progreso.reto.modo = b.dataset.planModo; guardar(); entrarPlan();
});
$('#aj-reto-volver').addEventListener('click', e => { if (e.target.closest('[data-reto="volver"]')) irA('#aj-p-plan'); });
$('#aj-plan').addEventListener('change', e => {
    const s = e.target.closest('[data-reto-rep]');
    if (!s) return;
    if (s.value) progreso.reto.rep[s.dataset.retoRep] = s.value; else delete progreso.reto.rep[s.dataset.retoRep];
    guardar(); listaReto();
});
$('#aj-plan').addEventListener('click', e => {
    const b = e.target.closest('[data-reto],[data-reto-dia],[data-reto-op],[data-reto-ir],[data-reto-marca],[data-reto-auto],[data-reto-practicar]');
    if (!b) return;
    const x = b.dataset, d = retoDe(retoDia);
    if (x.reto === 'empezar') { progreso.reto.ini = HOY; progreso.reto.modo = 'reto'; guardar(); abrirDiaReto(retoSigue() || 1); return; }
    if (x.retoDia) { abrirDiaReto(+x.retoDia); return; }
    if (x.retoPracticar) { irA('#aj-p-aperturas'); abrirApertura(x.retoPracticar, 'practicar'); return; }
    if (!d) return;
    const st = retoSt(d.n);
    if (x.retoOp !== undefined) { st.r = +x.retoOp; st.ok = st.r === d.q.r; Sonidos.tocar(st.ok ? 'bien' : 'error'); guardar(); retoRevisar(d.n); listaReto(); }
    else if (x.retoIr !== undefined) retoIr(+x.retoIr);
    else if (x.retoMarca !== undefined) {
        const k = +x.retoMarca, si = !retoTarea(d, k);
        if (!si) st.b[k] = retoCuenta(d.h[k]);          // al quitar la marca, el conteo empieza otra vez
        retoMarcar(d, k, si); guardar(); retoRevisar(d.n); listaReto();
    } else if (x.retoAuto) {
        const [s, k, v] = x.retoAuto.split(':').map(Number), r = progreso.reto.auto[s] = progreso.reto.auto[s] || RT.auto[s].map(() => 0);
        r[k] = v; guardar(); retoRevisar(d.n); listaReto();
    } else if (x.reto === 'tablero') { ponerReto(); mostrarTablero(); }
    else if (x.reto === 'oir') Voz.decir([d.t + '.', ...d.x].join(' '), {forzar: true, espanol: true});
    else if (x.reto === 'pista') { retoFallos = Math.max(1, retoFallos); ponerReto(); tablero.marcas = [new Chess(d.fen).move(d.j.sol[0]).from]; tablero.pintar(); mensaje('Mueva la pieza marcada.'); mostrarTablero(); }
    else if (x.reto === 'solucion') { retoFallos = Math.max(1, retoFallos); ponerReto(); tablero.alMover = null; tablero.flechas = []; tablero.jugar(d.j.sol[0]); st.r = retoFallos; st.ok = false; guardar(); mensaje('La jugada es ' + d.j.sol[0]); retoRevisar(d.n); listaReto(); }
    else if (x.reto === 'otra') { st.r = null; st.ok = false; retoFallos = 0; guardar(); listaReto(); ponerReto(); mostrarTablero(); }
    else if (x.reto === 'cerrar') { retoTerminar(d.n); listaReto(); }
});

// --- Mi progreso ----------------------------------------------------------------------------------------------------
// Qué hizo cada día (t táctica, l líneas, a análisis, e ejercicios, j partidas) y metas por semana: se guardan en progreso.actividad.
var METAS_BASE = {t: 100, l: 10, j: 3, a: 3, e: 10};
var METAS_TXT = {t: ['Problemas de táctica', 'fa-bolt'], l: ['Repasos de repertorio', 'fa-chess-knight'], j: ['Partidas lentas jugadas', 'fa-chess'],
    a: ['Partidas analizadas', 'fa-magnifying-glass-chart'], e: ['Ejercicios y errores repasados', 'fa-puzzle-piece']};
function actividad() {
    const a = progreso.actividad = progreso.actividad || {};
    a.dias = a.dias || {}; a.metas = a.metas || {};
    return a;
}
function anotar(clave, n = 1) {
    const d = actividad().dias;
    d[HOY] = d[HOY] || {};
    d[HOY][clave] = (d[HOY][clave] || 0) + n;
    if (retoDesde) setTimeout(retoVolver, 0);
}
const metas = () => Object.assign({}, METAS_BASE, actividad().metas);
function semanaActual() {
    const d = new Date(HOY + 'T12:00:00'), lunes = new Date(d);
    lunes.setDate(d.getDate() - ((d.getDay() + 6) % 7));
    return [0, 1, 2, 3, 4, 5, 6].map(k => { const x = new Date(lunes); x.setDate(lunes.getDate() + k); return x.toISOString().slice(0, 10); });
}
const JUGADAS_ORIGEN_P = ['mcolegio', 'chesscom', 'lichess'];
function hechoSemana(dias) {
    const d = actividad().dias, suma = k => dias.reduce((s, f) => s + ((d[f] || {})[k] || 0), 0);
    // Las partidas jugadas cuentan también las traídas de Chess.com / Lichess (por su fecha).
    const jugadas = progreso.propios.filter(p => p.tipo === 'partida' && JUGADAS_ORIGEN_P.includes(p.origen) && dias.includes(p.fecha)).length;
    return {t: suma('t'), l: suma('l'), a: suma('a'), e: suma('e'), j: Math.max(jugadas, suma('j'))};
}
const PLAN_SEMANA = [
    ['Lunes', 'Táctica (20 problemas) y repaso del repertorio.'],
    ['Martes', 'Una partida lenta (15+10) y analizarla.'],
    ['Miércoles', 'Táctica de su tema más débil y finales en «Ejercicios».'],
    ['Jueves', 'Una rama nueva del repertorio y táctica.'],
    ['Viernes', 'Una partida lenta y analizarla: repase sus errores.'],
    ['Sábado', 'Contrarreloj de táctica y «Repasar fallados».'],
    ['Domingo', 'Descanso o partida libre. Mire este panel: ¿qué falló esta semana?'],
];

// Gráfica de línea sencilla (una serie), con ayuda al pasar el mouse por cada punto.
function lineaSvg(puntos, fmt, unidad) {
    if (puntos.length < 2) return '<div class="aj-graf-vacia">Faltan datos: aparecerá cuando tenga al menos dos días.</div>';
    const W = 600, H = 190, iz = 44, de = 12, ar = 12, ab = 26;
    const ys = puntos.map(p => p.y), lo = Math.min(...ys), hi = Math.max(...ys), pad = Math.max(5, (hi - lo) * .15);
    const min = Math.floor((lo - pad) / 10) * 10, max = Math.ceil((hi + pad) / 10) * 10;
    const X = i => iz + (W - iz - de) * (puntos.length === 1 ? .5 : i / (puntos.length - 1)), Y = v => ar + (H - ar - ab) * (1 - (v - min) / (max - min || 1));
    const marcas = [0, 1, 2, 3].map(k => min + (max - min) * k / 3);
    const paso = (W - iz - de) / Math.max(1, puntos.length - 1);
    const fecha = f => f ? f.slice(8, 10) + '/' + f.slice(5, 7) : '';
    return `<svg class="aj-graf" viewBox="0 0 ${W} ${H}" role="img" aria-label="Gráfica">
      ${marcas.map(v => `<line class="rejilla" x1="${iz}" x2="${W - de}" y1="${Y(v)}" y2="${Y(v)}"/><text class="eje" x="${iz - 6}" y="${Y(v) + 4}" text-anchor="end">${fmt(v)}</text>`).join('')}
      <text class="eje" x="${iz}" y="${H - 6}">${fecha(puntos[0].f)}</text><text class="eje" x="${W - de}" y="${H - 6}" text-anchor="end">${fecha(puntos[puntos.length - 1].f)}</text>
      <polyline class="serie" points="${puntos.map((p, i) => `${X(i)},${Y(p.y)}`).join(' ')}"/>
      <circle class="ultimo" cx="${X(puntos.length - 1)}" cy="${Y(puntos[puntos.length - 1].y)}" r="4.5"/>
      ${puntos.map((p, i) => `<g class="punto"><rect x="${X(i) - paso / 2}" y="${ar}" width="${paso}" height="${H - ar - ab}"/><line x1="${X(i)}" x2="${X(i)}" y1="${ar}" y2="${H - ab}"/><circle cx="${X(i)}" cy="${Y(p.y)}" r="4.5"/><title>${esc(p.t || fecha(p.f))}: ${fmt(p.y)}${unidad}</title></g>`).join('')}
    </svg>`;
}
function barrasHtml(filas, fmt) {
    return filas.map(f => `<div class="aj-barra-fila ${f.k ? 'tocable' : ''}" ${f.k ? `data-hoy="tema:${esc(f.k)}" role="button" tabindex="0" title="Practicar ${esc(f.nombre)}"` : ''}><span class="nombre">${esc(f.nombre)}</span><span class="pista"><span class="valor ${f.clase || ''}" style="width:${f.pct > 0 ? Math.max(2, Math.min(100, f.pct)) : 0}%"></span></span><span class="cifra">${fmt(f)}</span></div>`).join('');
}

function planDeHoy() {
    const t = tacDatos(), hoy = actividad().dias[HOY] || {}, items = [];
    const repasos = R.aperturas.filter(a => toca(a.id));
    if (repasos.length) items.push({icono: 'fa-calendar-check', txt: `Repasar ${repasos.length} ${repasos.length === 1 ? 'línea' : 'líneas'} de su repertorio (${repasos.slice(0, 3).map(a => esc(a.nombre)).join(', ')}${repasos.length > 3 ? '…' : ''})`, ir: 'repaso:' + repasos[0].id});
    items.push({icono: 'fa-bolt', txt: `Táctica: ${hoy.t || 0} de 15 problemas hoy`, ir: 'tactica', hecho: (hoy.t || 0) >= 15});
    const debil = temasOrdenados()[0];
    if (debil && debil.pct < 65) items.push({icono: 'fa-bullseye', txt: `Su tema más débil: <b>${esc(TEMAS_ES[debil.k])}</b> (${debil.pct} % de aciertos). Haga 10 problemas de ese tema.`, ir: 'tema:' + debil.k});
    const mates = matesHoy();
    if (mates.length) items.push({icono: 'fa-chess-king', txt: `Repasar ${mates.length} ${mates.length === 1 ? 'mate' : 'mates'} que se le escaparon en sus partidas`, ir: 'error:' + mates[0].id});
    const deb = debilidad();
    if (deb && (deb.err || MOTIVO_TEMA[deb.l])) items.push({icono: 'fa-crosshairs', txt: `Su punto débil: <b>${esc(MOTIVOS[deb.l])}</b> (${deb.pct}% de sus errores). ${deb.err ? 'Repase una posición de sus partidas con ese problema.' : `Haga problemas de «${esc(TEMAS_ES[MOTIVO_TEMA[deb.l]])}».`}`, ir: deb.err ? 'error:' + deb.err.id : 'tema:' + MOTIVO_TEMA[deb.l]});
    const errores = erroresHoy();
    if (errores.length) items.push({icono: 'fa-rotate', txt: `Repasar ${Math.min(3, errores.length)} de sus ${errores.length} errores de partidas que tocan hoy`, ir: 'error:' + errores[0].id});
    const sinAnalizar = progreso.propios.filter(p => p.tipo === 'partida' && JUGADAS_ORIGEN_P.includes(p.origen) && p.precision === undefined && p.jugadas.length >= 4).length;
    if (sinAnalizar) items.push({icono: 'fa-magnifying-glass-chart', txt: `Analizar ${sinAnalizar} ${sinAnalizar === 1 ? 'partida nueva' : 'partidas nuevas'} y sacar sus errores`, ir: 'analizar'});
    const sem = hechoSemana(semanaActual()), dia = (new Date(HOY + 'T12:00:00').getDay() + 6) % 7;
    if (sem.j < metas().j && (dia === 1 || dia === 4 || dia >= 5)) items.push({icono: 'fa-chess', txt: `Jugar una partida lenta (15+10) contra la computadora en nivel ${progreso.juego && progreso.juego.nivel || 1200} y analizarla`, ir: 'jugar', hecho: !!hoy.j});
    return items;
}
function temasOrdenados() {
    const t = tacDatos();
    return Object.entries(t.temas).filter(([k, v]) => TEMAS_ES[k] && !TEMAS_GENERALES.has(k) && v[1] >= 5)
        .map(([k, v]) => ({k, a: v[0], n: v[1], pct: Math.round(100 * v[0] / v[1])})).sort((x, y) => x.pct - y.pct || y.n - x.n);
}
function aperturasPropias() {
    // Partidas jugadas agrupadas por las 3 primeras jugadas (y el color): dónde gana y dónde pierde.
    const g = {};
    for (const p of progreso.propios.filter(p => p.tipo === 'partida' && JUGADAS_ORIGEN_P.includes(p.origen) && !p.fen && p.jugadas.length >= 4)) {
        const k = (p.lado === 'w' ? 'Con blancas: ' : 'Con negras: ') + p.jugadas.slice(0, 3).map((j, i) => (i % 2 ? '' : (i / 2 + 1) + '.') + j[0]).join(' ');
        const x = g[k] = g[k] || {k, n: 0, g: 0, t: 0, p: 0, prec: []};
        x.n++; if (p.resultado === 'gane') x.g++; else if (p.resultado === 'tablas') x.t++; else if (p.resultado === 'perdi') x.p++;
        if (p.precision !== undefined) x.prec.push(p.precision);
    }
    return Object.values(g).sort((a, b) => b.n - a.n).slice(0, 8);
}
// Sus errores y el reloj: con las partidas que traen el tiempo de cada jugada (Chess.com, Lichess) y ya analizadas.
// De dónde vienen sus errores: táctica o posición (centro, movilidad, rey, peones, desarrollo, actividad, espacio).
const CONSEJO_MOTIVO = {
    t: 'Antes de cada jugada revise: ¿qué piezas mías quedan atacadas y sin defensa? ¿Qué jaques y capturas tiene el rival? Haga táctica todos los días.',
    m: 'Sus piezas se quedan encerradas. Busque casillas donde tengan más jugadas: caballos al centro, alfiles en diagonales abiertas, torres en columnas abiertas.',
    c: 'Pierde el centro con frecuencia. En la apertura ponga peones en e4/d4 (o e5/d5) y apúntele con sus piezas; no los cambie sin motivo.',
    s: 'El rival le gana espacio. Avance sus peones centrales cuando pueda y no deje que lo encierren.',
    d: 'Se atrasa en el desarrollo. Saque caballos y alfiles, enroque pronto y no mueva la misma pieza dos veces en la apertura.',
    r: 'Debilita a su rey. No mueva los peones de delante del enroque sin necesidad y cuide las columnas abiertas cerca de su rey.',
    e: 'Su estructura de peones sufre: evite peones doblados y aislados, y frene a tiempo los peones pasados del rival.',
    a: 'Sus piezas quedan pasivas. Ponga las torres en columnas abiertas, busque puestos fuertes para los caballos y conserve la pareja de alfiles.',
    x: 'Son errores de cálculo difíciles de ver: practique ejercicios de 2 y 3 jugadas y visualice la posición antes de mover.',
};
function motivosHtml() {
    const ps = progreso.propios.filter(p => p.tipo === 'partida' && typeof p.motivos === 'string');
    const total = {};
    ps.forEach(p => [...p.motivos].forEach(l => { total[l] = (total[l] || 0) + 1; }));
    const n = Object.values(total).reduce((s, v) => s + v, 0);
    const pend = progreso.propios.filter(p => p.tipo === 'partida' && p.precision !== undefined && p.motivos === undefined).length;
    if (!n) return pend ? `<div class="col-12"><div class="aj-caja-prog"><h3 class="h6 fw-bold mb-1"><i class="fas fa-chess-board me-1"></i>De dónde vienen sus errores</h3><div class="small text-muted">Toque «Analizar mis partidas y sacar mis errores» (en «Subir partidas») para saber si sus errores son de táctica o de posición: centro, movilidad, rey, peones, desarrollo…</div></div></div>` : '';
    const orden = Object.entries(total).sort((a, b) => b[1] - a[1]);
    const filas = orden.map(([l, v]) => `<tr><td>${esc(MOTIVOS[l] || l)}</td><td class="text-end">${v}</td><td style="width:45%"><div class="aj-pos-barra solo"><span style="width:${Math.round(100 * v / orden[0][1])}%"></span></div></td><td class="text-end"><b>${Math.round(100 * v / n)}%</b></td></tr>`).join('');
    const top = orden.filter(([l]) => l !== 'x').slice(0, 2);
    return `<div class="col-12"><div class="aj-caja-prog"><h3 class="h6 fw-bold mb-0"><i class="fas fa-chess-board me-1"></i>De dónde vienen sus errores</h3><div class="small text-muted mb-2">${n} imprecisiones y errores en ${ps.length} partidas, según qué empeoró en la posición frente a la mejor jugada.${pend ? ` Faltan ${pend} partidas por revisar (toque «Analizar mis partidas»).` : ''}</div>
        <div class="table-responsive"><table class="table table-sm small mb-2"><thead><tr><th>Motivo</th><th class="text-end">Veces</th><th></th><th class="text-end">%</th></tr></thead><tbody>${filas}</tbody></table></div>
        ${top.map(([l]) => `<div class="small mb-1"><i class="far fa-lightbulb text-warning me-1"></i><b>${esc(MOTIVOS[l])}:</b> ${CONSEJO_MOTIVO[l]}</div>`).join('')}</div></div>`;
}
function relojHtml() {
    const cats = {rapida: [0, 0], normal: [0, 0], larga: [0, 0], apuro: [0, 0]};
    let partidas = 0;
    const conReloj = progreso.propios.filter(p => p.tipo === 'partida' && p.relojes && !p.fen);
    for (const p of conReloj.filter(p => p.clases)) {
        partidas++;
        const base = Math.max(...p.relojes.filter(x => x >= 0));
        for (let k = 8; k < p.jugadas.length; k++) {
            if ((k % 2 === 0) !== (p.lado !== 'b')) continue;
            const tj = tiempoJugada(p.relojes, p.inc, k), l = p.clases[k];
            if (!tj || !l || l === '.') continue;
            const c = tj.queda < Math.max(20, base * 0.1) ? 'apuro' : tj.gasto < 5 ? 'rapida' : tj.gasto >= 60 ? 'larga' : 'normal';
            cats[c][0]++; if (l === 'o' || l === 'g') cats[c][1]++;
        }
    }
    if (!partidas) return conReloj.length ? `<div class="col-12"><div class="aj-caja-prog"><h3 class="h6 fw-bold mb-1"><i class="far fa-clock me-1"></i>Sus errores y el reloj</h3><div class="small text-muted">Tiene ${conReloj.length} partidas con el tiempo de cada jugada. Toque «Analizar mis partidas y sacar mis errores» (en «Subir partidas») para ver aquí si se equivoca más jugando rápido o con poco tiempo.</div></div></div>` : '';
    const tasa = c => cats[c][0] ? Math.round(100 * cats[c][1] / cats[c][0]) : null;
    const filas = [['rapida', 'Jugadas rápidas (menos de 5 s)'], ['normal', 'Pensadas (5 a 60 s)'], ['larga', 'Muy pensadas (más de 1 minuto)'], ['apuro', 'Con poco tiempo en el reloj']]
        .filter(([c]) => cats[c][0]).map(([c, t]) => `<tr><td>${t}</td><td class="text-end">${cats[c][0]}</td><td class="text-end">${cats[c][1]}</td><td class="text-end"><b>${tasa(c)}%</b></td></tr>`).join('');
    const r = tasa('rapida'), n = tasa('normal'), a = tasa('apuro');
    const consejos = [];
    if (r !== null && n !== null && r > n * 1.4 && cats.rapida[0] >= 20) consejos.push(`Cuando juega en menos de 5 segundos se equivoca <b>${(r / Math.max(1, n)).toFixed(1)} veces más</b> que cuando piensa. Antes de mover, haga la revisión de 3 segundos: ¿jaques, capturas y amenazas del rival?`);
    if (a !== null && cats.apuro[0] >= 10 && a > (n || 0) * 1.3) consejos.push(`Con poco tiempo en el reloj se equivoca el ${a}% de las veces: reparta mejor el tiempo (no gaste minutos en la apertura que ya conoce) o juegue ritmos con incremento (10+5, 15+10).`);
    if (cats.larga[0] >= 10 && tasa('larga') > (n || 0) * 1.3) consejos.push('Las jugadas en las que piensa más de un minuto también fallan bastante: suelen ser posiciones difíciles; busque primero un plan sencillo.');
    if (!consejos.length) consejos.push('Su porcentaje de errores no cambia mucho con el tiempo: sus errores vienen más de lo que ve que de la prisa. Siga con la táctica diaria.');
    return `<div class="col-12"><div class="aj-caja-prog"><h3 class="h6 fw-bold mb-0"><i class="far fa-clock me-1"></i>Sus errores y el reloj</h3><div class="small text-muted mb-2">${partidas} partidas con el tiempo de cada jugada (sin contar las 4 primeras). Errores = errores y errores graves.</div>
        <div class="table-responsive"><table class="table table-sm small mb-2"><thead><tr><th>Cómo jugó</th><th class="text-end">Jugadas</th><th class="text-end">Errores</th><th class="text-end">% de error</th></tr></thead><tbody>${filas}</tbody></table></div>
        ${consejos.map(c => `<div class="small mb-1"><i class="far fa-lightbulb text-warning me-1"></i>${c}</div>`).join('')}</div></div>`;
}

// --- Logros: momentos para celebrar (se calculan con lo que ya guardó; se avisan una sola vez) -----------------------------
const misPartidas = () => progreso.propios.filter(p => p.tipo === 'partida' && JUGADAS_ORIGEN_P.includes(p.origen));
const ganoNivel = n => (progreso.juego.historial || []).some(h => h[2] === 'gane' && h[1] >= n);
const finalHecho = id => ((progreso.juego.finales || {})[id] || [0, 0])[1] > 0;
function racha() {
    const dias = actividad().dias;
    const hay = d => dias[d] && Object.values(dias[d]).some(v => v > 0);
    let d = hay(HOY) ? HOY : sumarDias(HOY, -1), n = 0;
    while (hay(d) && n < 400) { n++; d = sumarDias(d, -1); }
    return n;
}
const LOGROS = [
    ['analista', '🔍', 'Primera partida analizada', () => misPartidas().some(p => p.precision !== undefined)],
    ['precision90', '🎯', 'Precisión de 90% o más en una partida', () => misPartidas().some(p => p.precision >= 90 && p.jugadas.length >= 30)],
    ['brillante', '💎', 'Una jugada brillante en sus partidas', () => misPartidas().some(p => p.brillantes > 0)],
    ['gana1200', '🥉', 'Ganarle a la computadora en 1200 o más', () => ganoNivel(1200)],
    ['gana1600', '🥈', 'Ganarle a la computadora en 1600 o más', () => ganoNivel(1600)],
    ['gana2000', '🥇', 'Ganarle a la computadora en 2000 o más', () => ganoNivel(2000)],
    ['dama', '👑', 'Mate con rey y dama', () => finalHecho('dama')],
    ['escalera', '🪜', 'Mate de la escalera (dos torres)', () => finalHecho('dos_torres')],
    ['torre', '🏰', 'Mate con rey y torre', () => finalHecho('torre')],
    ['lucena', '🌉', 'Ganar la posición de Lucena', () => finalHecho('lucena')],
    ['philidor', '🛡️', 'Defender la posición de Philidor', () => finalHecho('philidor')],
    ['finales', '🎓', 'Todos los finales básicos', () => FINALES.every(f => finalHecho(f.id))],
    ['maestro', '🧠', '70% o más adivinando a un maestro', () => (progreso.juego.adivina || [0, 0, 0])[2] >= 70],
    ['ventaja', '⚔️', 'Convertir 5 ventajas en victoria', () => (progreso.juego.ventaja || [0, 0, 0])[1] >= 5],
    ['repaso10', '♻️', '10 errores repasados a la primera', () => Object.values(progreso.ejercicios).filter(x => (x.caja || 0) >= 2).length >= 10],
    ['racha7', '🔥', '7 días seguidos entrenando', () => racha() >= 7],
    ['racha30', '🌋', '30 días seguidos entrenando', () => racha() >= 30],
    ['reto7', '🗓️', 'Primera semana del reto de 30 días', () => RT.dias.filter(d => d.s === 1).every(d => retoHecho(d.n))],
    ['reto30', '🏁', 'Reto de 30 días completo', () => RT.dias.length > 0 && retoHechos() >= RT.dias.length],
    ['tactica1500', '⚡', 'Táctica: 1500 puntos', () => tacDatos().rating >= 1500],
    ['tactica2000', '🌟', 'Táctica: 2000 puntos', () => tacDatos().rating >= 2000],
];
const logrosHechos = () => LOGROS.filter(l => { try { return l[3](); } catch (e) { return false; } }).map(l => l[0]);
function aviso(ico, html) {
    const t = document.createElement('div');
    t.className = 'aj-toast'; t.setAttribute('role', 'status');
    t.innerHTML = `<span class="ico">${ico}</span><div>${html}</div>`;
    document.body.appendChild(t);
    requestAnimationFrame(() => t.classList.add('ver'));
    setTimeout(() => { t.classList.remove('ver'); setTimeout(() => t.remove(), 400); }, 4500);
}
function revisarLogros() {
    const vistos = progreso.juego.logros = Array.isArray(progreso.juego.logros) ? progreso.juego.logros : [];
    const hechos = logrosHechos();
    if (!vistos.includes('ini')) {                // la primera vez no se avisa uno por uno lo que ya tenía
        progreso.juego.logros = ['ini', ...hechos]; guardar();
        if (hechos.length) aviso('🏆', `Ya tiene <b>${hechos.length}</b> ${hechos.length === 1 ? 'logro' : 'logros'}. Mírelos en «Mi progreso».`);
        return;
    }
    const nuevos = hechos.filter(id => !vistos.includes(id));
    if (!nuevos.length) return;
    vistos.push(...nuevos); guardar();
    Sonidos.tocar('logro');
    const l = LOGROS.filter(x => nuevos.includes(x[0]));
    aviso(l[0][1], `<b>¡Logro nuevo!</b> ${l.map(x => esc(x[2])).join(' · ')}`);
}
function logrosHtml() {
    const hechos = new Set(logrosHechos());
    return `<div class="col-12"><div class="aj-caja-prog"><h3 class="h6 fw-bold mb-1"><i class="fas fa-trophy me-1 text-warning"></i>Logros · ${hechos.size} de ${LOGROS.length}</h3>
        <div class="aj-logros">${LOGROS.map(([id, ico, t]) => `<div class="aj-logro ${hechos.has(id) ? 'si' : 'no'}"><span class="ico">${ico}</span>${esc(t)}</div>`).join('')}</div>
        ${mejorDelMes()}</div></div>`;
}
function mejorDelMes() {
    const mes = HOY.slice(0, 7);
    const l = misPartidas().filter(p => p.precision !== undefined && (p.fecha || '').startsWith(mes) && p.jugadas.length >= 20).sort((a, b) => b.precision - a.precision);
    if (!l.length) return '';
    const p = l[0];
    return `<div class="small mt-2"><i class="fas fa-star text-warning me-1"></i>Su mejor partida del mes: <a href="#" data-prog-partida="${esc(p.id)}"><b>${esc(p.titulo)}</b></a> · precisión ${Math.round(p.precision)}%${p.brillantes ? ` · ${p.brillantes} jugada${p.brillantes > 1 ? 's' : ''} brillante${p.brillantes > 1 ? 's' : ''} 💎` : ''}.</div>`;
}

// --- Su estilo de juego (comparado con los maestros de la base) -------------------------------------------------------
var refMaestros = null;
async function referenciaMaestros() {
    if (refMaestros) return refMaestros;
    let mov = 0, agr = 0, enr = [], n = 0;
    for (let id = 0; id < 400; id += 2) {
        const pg = await Maestros.partida(id).catch(() => null);
        if (!pg) continue;
        n++;
        pg.sans.forEach((s, k) => { mov++; if (/x|\+/.test(s)) agr++; if (/^O-O/.test(s)) enr.push(Math.floor(k / 2) + 1); });
    }
    return refMaestros = {agr: n ? agr / mov : 0.3, enroque: enr.length ? enr.reduce((s, v) => s + v, 0) / enr.length : 9};
}
function datosEstilo() {
    const ps = misPartidas().filter(p => !p.fen && p.jugadas.length >= 16);
    let mov = 0, agr = 0;
    const enroques = [], tipos = {abierta: [0, 0], cerrada: [0, 0], media: [0, 0]}, fases = {apertura: [0, 0], medio: [0, 0], final: [0, 0]};
    for (const p of ps) {
        const ch = new Chess(), yoW = p.lado === 'w';
        let enroco = false, tipo = null;
        p.jugadas.forEach(([s], k) => {
            const mia = (k % 2 === 0) === yoW;
            let r; try { r = ch.move(s); } catch (e) { return; }
            if (mia) {
                mov++; if (r.captured || /\+/.test(r.san)) agr++;
                if (/^O-O/.test(r.san) && !enroco) { enroco = true; enroques.push(Math.floor(k / 2) + 1); }
                const l = p.clases && p.clases[k];
                if (l && l !== '.') {
                    const piezas = ch.board().flat().filter(x => x && 'nbrq'.includes(x.type)).length;
                    const f = k < 24 ? 'apertura' : piezas <= 6 ? 'final' : 'medio';
                    fases[f][0]++; if (l === 'o' || l === 'g') fases[f][1]++;
                }
            }
            if (k === 19) {
                const centrales = ch.board().flat().filter((x, i) => x && x.type === 'p' && [3, 4].includes(i % 8) && Math.floor(i / 8) >= 2 && Math.floor(i / 8) <= 5).length;
                tipo = centrales >= 3 ? 'cerrada' : centrales <= 1 ? 'abierta' : 'media';
            }
        });
        if (tipo && p.resultado) { tipos[tipo][0]++; tipos[tipo][1] += p.resultado === 'gane' ? 1 : p.resultado === 'tablas' ? 0.5 : 0; }
    }
    return {n: ps.length, agr: mov ? agr / mov : 0, enroque: enroques.length ? enroques.reduce((s, v) => s + v, 0) / enroques.length : null, sinEnroque: ps.length - enroques.length, tipos, fases};
}
async function pintarEstiloJuego() {
    const caja = $('#aj-prog-estilo');
    if (!caja) return;
    const d = datosEstilo();
    if (d.n < 3) { caja.innerHTML = '<h3 class="h6 fw-bold mb-1"><i class="fas fa-fingerprint me-1"></i>Su estilo de juego</h3><div class="small text-muted">Traiga o juegue al menos 3 partidas para conocer su estilo.</div>'; return; }
    const ref = Maestros.hay() ? await referenciaMaestros().catch(() => null) : null;
    if (!$('#aj-prog-estilo')) return;
    const pct = v => Math.round(v * 100) + '%';
    const filas = [];
    let perfil = 'Equilibrado';
    if (ref) { perfil = d.agr > ref.agr * 1.15 ? 'Táctico (busca cambios y jaques)' : d.agr < ref.agr * 0.85 ? 'Posicional (juego tranquilo, de maniobras)' : 'Equilibrado'; }
    filas.push(['Jugadas de captura o jaque', `${pct(d.agr)}${ref ? ` <span class="text-muted">(maestros: ${pct(ref.agr)})</span>` : ''}`]);
    if (d.enroque) filas.push(['Enroca, en promedio, en la jugada', `${d.enroque.toFixed(0)}${ref ? ` <span class="text-muted">(maestros: ${ref.enroque.toFixed(0)})</span>` : ''}${d.sinEnroque ? ` · no enrocó en ${d.sinEnroque}` : ''}`]);
    const tps = Object.entries(d.tipos).filter(([, v]) => v[0] >= 2).map(([k, v]) => [k, Math.round(100 * v[1] / v[0]), v[0]]);
    tps.forEach(([k, p, n]) => filas.push([`Posiciones ${k === 'abierta' ? 'abiertas' : k === 'cerrada' ? 'cerradas (centro bloqueado)' : 'semiabiertas'}`, `${p}% de los puntos <span class="text-muted">(${n} partidas)</span>`]));
    const fs = Object.entries(d.fases).filter(([, v]) => v[0] >= 10).map(([k, v]) => [k, 100 * v[1] / v[0]]);
    fs.forEach(([k, v]) => filas.push([`Errores en ${k === 'medio' ? 'el medio juego' : k === 'final' ? 'el final' : 'la apertura'}`, `${v.toFixed(1)}% de sus jugadas`]));
    const consejos = [];
    if (tps.length >= 2) { const o = tps.slice().sort((a, b) => b[1] - a[1]); if (o[0][1] - o[o.length - 1][1] >= 15) consejos.push(`Le va mejor en posiciones <b>${o[0][0] === 'abierta' ? 'abiertas' : o[0][0] === 'cerrada' ? 'cerradas' : 'semiabiertas'}</b> (${o[0][1]}%) que en las ${o[o.length - 1][0] === 'abierta' ? 'abiertas' : o[o.length - 1][0] === 'cerrada' ? 'cerradas' : 'semiabiertas'} (${o[o.length - 1][1]}%): escoja aperturas que lleven a ese tipo de posición.`); }
    if (fs.length >= 2) { const o = fs.slice().sort((a, b) => b[1] - a[1]); consejos.push(`Donde más se equivoca es en <b>${o[0][0] === 'medio' ? 'el medio juego' : o[0][0] === 'final' ? 'el final' : 'la apertura'}</b>.${o[0][0] === 'final' ? ' Practique los finales básicos en «Jugar».' : o[0][0] === 'apertura' ? ' Repase su repertorio en «Aperturas».' : ' Haga táctica y use el repaso guiado de sus partidas.'}`); }
    if (d.enroque && ref && d.enroque > ref.enroque + 3) consejos.push('Enroca bastante más tarde que los maestros: su rey se queda en el centro y es blanco de ataques.');
    caja.innerHTML = `<h3 class="h6 fw-bold mb-0"><i class="fas fa-fingerprint me-1"></i>Su estilo de juego</h3><div class="small text-muted mb-2">Según ${d.n} partidas suyas${ref ? ', comparado con 200 partidas de maestros de la base' : ''}.</div>
        <div class="mb-2">Su perfil: <b>${perfil}</b></div>
        ${filas.map(([a, b]) => `<div class="aj-estilo-fila"><span>${a}</span><span class="text-end">${b}</span></div>`).join('')}
        ${consejos.map(c => `<div class="small mt-2"><i class="far fa-lightbulb text-warning me-1"></i>${c}</div>`).join('')}
        ${Maestros.hay() ? '<div class="mt-2" id="aj-estilo-maestros"><button class="btn btn-sm btn-outline-primary" data-estilo-maestros><i class="fas fa-people-arrows me-1"></i>¿A qué maestros se parece mi juego?</button></div>' : ''}`;
}
async function maestrosParecidos() {
    const caja = $('#aj-estilo-maestros');
    const ps = misPartidas().filter(p => !p.fen && p.jugadas.length >= 20).slice(-15);
    const votos = {};
    for (const [i, p] of ps.entries()) {
        caja.innerHTML = `<i class="fas fa-spinner fa-spin me-1"></i>Comparando sus posiciones con las de los maestros… ${i + 1} de ${ps.length}`;
        const ch = new Chess(), fens = [ch.fen()];
        for (const [s] of p.jugadas) { try { ch.move(s); } catch (e) { break; } fens.push(ch.fen()); }
        const r = await Maestros.porPosicion(fens, {cuantas: 3}).catch(() => []);
        for (const x of r) {
            const pg = await partidaMaestro(x.id).catch(() => null);
            if (!pg) continue;
            const nombre = p.lado === 'w' ? pg.blancas : pg.negras;
            if (!nombre) continue;
            votos[nombre] = votos[nombre] || {n: 0, puntos: 0};
            votos[nombre].n++; votos[nombre].puntos += x.parecido;
        }
    }
    const top = Object.entries(votos).sort((a, b) => b[1].puntos - a[1].puntos).slice(0, 3);
    caja.innerHTML = top.length ? `<div class="small"><i class="fas fa-people-arrows me-1 text-primary"></i>Sus posiciones (con su color) se parecen más a las de: ${top.map(([n, v]) => `<b>${esc(corto(n))}</b> (${v.n} ${v.n === 1 ? 'posición' : 'posiciones'})`).join(', ')}. Busque sus partidas en «Analizar» → partidas parecidas.</div>`
        : '<div class="small text-muted">No encontré posiciones de maestros parecidas a las suyas.</div>';
}
$('#aj-progreso').addEventListener('click', e => { if (e.target.closest('[data-estilo-maestros]')) maestrosParecidos(); });

// --- Su punto débil (para el plan del día) ---------------------------------------------------------------------------
const MOTIVO_TEMA = {t: 'hangingPiece', r: 'kingsideAttack', e: 'advancedPawn', a: 'trappedPiece', m: 'trappedPiece', c: 'opening', d: 'opening', s: 'quietMove'};
function debilidad() {
    const total = {};
    misPartidas().forEach(p => [...(p.motivos || '')].forEach(l => { if (l !== 'x') total[l] = (total[l] || 0) + 1; }));
    const n = Object.values(total).reduce((s, v) => s + v, 0);
    const top = Object.entries(total).sort((a, b) => b[1] - a[1])[0];
    if (!top || n < 5 || top[1] / n < 0.25) return null;
    const err = R.ejercicios.find(e => e.motivo === top[0] && REPASO.has(e.tema) && tocaMate(e));
    return {l: top[0], pct: Math.round(100 * top[1] / n), err};
}

// --- Practicar contra lo que le juegan sus rivales --------------------------------------------------------------------
function arbolRivales(lado) {
    const ps = misPartidas().filter(p => p.origen !== 'mcolegio' && !p.fen && p.lado === lado && p.jugadas.length >= 8);
    const arbol = {};
    for (const p of ps) {
        const peso = p.resultado === 'perdi' ? 2 : 1;
        for (let k = 0; k < Math.min(16, p.jugadas.length); k++) {
            if ((k % 2 === 0) === (lado === 'w')) continue;          // solo las jugadas del rival
            const clave = p.jugadas.slice(0, k).map(x => x[0]).join(' ');
            const san = p.jugadas[k][0];
            arbol[clave] = arbol[clave] || {};
            arbol[clave][san] = (arbol[clave][san] || 0) + peso;
        }
    }
    return {ps, arbol};
}
function listaRivales() {
    const caja = $('#aj-jg-especial');
    const html = ['w', 'b'].map(lado => {
        const {ps, arbol} = arbolRivales(lado);
        if (ps.length < 2) return '';
        const perdidas = ps.filter(p => p.resultado === 'perdi').length;
        const suma = {};
        Object.entries(arbol).filter(([k]) => lado === 'w' ? k && !k.includes(' ') : k === '').forEach(([, o]) => Object.entries(o).forEach(([san, n]) => { suma[san] = (suma[san] || 0) + n; }));
        const primeras = Object.entries(suma).sort((a, b) => b[1] - a[1]).slice(0, 3).map(([san]) => `${lado === 'w' ? '1…' : '1.'}${esc(san)}`);
        return `<div class="aj-esp-item"><div class="flex-grow-1"><b>Con ${lado === 'w' ? 'blancas' : 'negras'}</b>: ${ps.length} partidas, ${perdidas} perdidas.${primeras.length ? ` Sus rivales suelen jugar ${primeras.join(', ')}.` : ''}
            <div class="text-muted">La computadora repite las jugadas de sus rivales (sobre todo las de las partidas que perdió) mientras pueda; después juega por su cuenta en su nivel.</div></div>
            <button class="btn btn-sm btn-primary" data-rival="${lado}">Jugar</button></div>`;
    }).join('');
    caja.innerHTML = html || 'Traiga sus partidas de Chess.com o Lichess (en «Subir partidas») para practicar contra las aperturas de sus rivales.';
}
function empezarRival(lado) {
    const {arbol, ps} = arbolRivales(lado);
    const nivel = $('#aj-jg-nivel').value === 'auto' ? nivelAdaptado() : +$('#aj-jg-nivel').value;
    empezarPartida(false, {tipo: 'rival', lado, nivel, fen: new Chess().fen(), arbol, texto: `<b>Contra sus rivales</b> (${ps.length} partidas con ${lado === 'w' ? 'blancas' : 'negras'}): la computadora juega lo que ellos le jugaron. Nivel ${NIVEL_TXT(nivel)}.`});
}
// La jugada «de sus rivales» en esta posición (al azar, con más peso las de las partidas que usted perdió).
function jugadaDeRival(p) {
    const ops = p.modo.arbol[p.sans.join(' ')];
    if (!ops) return null;
    const lista = Object.entries(ops), total = lista.reduce((s, x) => s + x[1], 0);
    let r = Math.random() * total;
    for (const [san, n] of lista) { r -= n; if (r <= 0) { try { if (new Chess(p.ch.fen()).move(san)) return san; } catch (e) { return null; } } }
    return null;
}

// Sus aperturas frente a los maestros: con qué apertura juega, cómo le va y dónde se sale de la teoría.
async function pintarProgMaestros() {
    const caja = $('#aj-prog-maestros');
    if (!caja) return;
    const partidas = progreso.propios.filter(p => p.tipo === 'partida' && JUGADAS_ORIGEN_P.includes(p.origen) && !p.fen && p.jugadas.length >= 6);
    const g = {};
    try {
        for (const p of partidas) {
            const ch = new Chess(), fens = [ch.fen()], sans = [];
            for (const [san] of p.jugadas.slice(0, 30)) { try { const r = ch.move(san); sans.push(r.san); fens.push(ch.fen()); } catch (e) { break; } }
            const cam = await Maestros.porCamino(fens, sans);
            const k = (p.lado === 'b' ? 'b' : 'w') + '|' + (cam.nombre || 'Sin nombre conocido');
            const x = g[k] = g[k] || {lado: p.lado, nombre: cam.nombre || 'Sin nombre conocido', n: 0, g: 0, t: 0, p: 0, plies: [], salidas: {}};
            x.n++; if (p.resultado === 'gane') x.g++; else if (p.resultado === 'tablas') x.t++; else if (p.resultado === 'perdi') x.p++;
            const d = cam.profundidad;
            if (d >= 0 && cam.jugo) {
                x.plies.push(d);
                const suya = (d % 2 === 0) === (p.lado !== 'b');
                if (suya && !cam.enLibro) {
                    const clave = numJugada(fens[d]) + ' ' + cam.jugo;
                    const sal = x.salidas[clave] = x.salidas[clave] || {txt: clave, n: 0, maestros: cam.aqui.jugadas.slice(0, 2).map(j => numJugada(fens[d]) + ' ' + j.san), id: p.id};
                    sal.n++;
                }
            }
        }
    } catch (e) { caja.innerHTML = `<span class="text-danger small">${esc(e.message)}</span>`; return; }
    const filas = Object.values(g).sort((a, b) => b.n - a.n).slice(0, 10);
    caja.innerHTML = `<h3 class="h6 fw-bold mb-0"><i class="fas fa-crown text-warning me-1"></i>Sus aperturas frente a los maestros</h3>
        <div class="small text-muted mb-2">Con la base de partidas de maestros: cómo le va en cada apertura, en qué jugada (en promedio) la partida deja de parecerse a las de los maestros y dónde se sale usted. Toque una salida para verla en «Analizar jugadas».</div>
        <div class="table-responsive"><table class="table table-sm align-middle small mb-0"><thead><tr><th>Apertura</th><th class="text-end">Partidas</th><th>Resultados</th><th class="text-end" title="Jugada media en que la partida sale de la teoría">Sale de la teoría</th><th>Donde usted se sale más · qué juegan los maestros</th></tr></thead><tbody>
        ${filas.map(x => {
            const sal = Object.values(x.salidas).sort((a, b) => b.n - a.n)[0];
            const media = x.plies.length ? Math.round(x.plies.reduce((s, v) => s + v, 0) / x.plies.length) : null;
            return `<tr><td>${x.lado === 'b' ? '<span class="badge text-bg-dark me-1">N</span>' : '<span class="badge text-bg-light border me-1">B</span>'}${esc(x.nombre)}</td><td class="text-end">${x.n}</td>` +
                `<td><div class="aj-res-barra" title="${x.g} ganadas, ${x.t} tablas, ${x.p} perdidas">${x.g ? `<span class="g" style="flex:${x.g}">${x.g}</span>` : ''}${x.t ? `<span class="t" style="flex:${x.t}">${x.t}</span>` : ''}${x.p ? `<span class="p" style="flex:${x.p}">${x.p}</span>` : ''}</div></td>` +
                `<td class="text-end">${media === null ? '—' : 'jugada ' + (Math.floor(media / 2) + 1)}</td>` +
                `<td>${sal ? `<a href="#" data-prog-partida="${esc(sal.id)}"><b>${esc(sal.txt)}</b></a> (${sal.n} ${sal.n === 1 ? 'vez' : 'veces'})${sal.maestros.length ? ' · maestros: ' + sal.maestros.map(esc).join(', ') : ''}` : '<span class="text-muted">—</span>'}</td></tr>`;
        }).join('')}
        </tbody></table></div>`;
}
$('#aj-progreso').addEventListener('click', e => {
    const a = e.target.closest('[data-prog-partida]');
    if (!a) return;
    e.preventDefault(); anPedido = a.dataset.progPartida; irA('#aj-p-analizar');
});

function erroresPorFase() {
    const f = {apertura: 0, medio: 0, final: 0};
    for (const p of progreso.propios.filter(p => p.tema === 'errores')) {
        const n = +(p.fen.split(' ')[5] || 1), piezas = p.fen.split(' ')[0].replace(/[^qrbnQRBN]/g, '').length;
        f[n <= 12 ? 'apertura' : piezas <= 6 ? 'final' : 'medio']++;
    }
    return f;
}

function panelProgreso() {
    const t = tacDatos(), a = actividad(), m = metas(), dias = semanaActual(), sem = hechoSemana(dias);
    const jugadas = progreso.propios.filter(p => p.tipo === 'partida' && JUGADAS_ORIGEN_P.includes(p.origen));
    const analizadas = jugadas.filter(p => p.precision !== undefined && p.fecha).sort((x, y) => x.fecha < y.fecha ? -1 : 1);
    const ult10 = analizadas.slice(-10), precMedia = ult10.length ? Math.round(ult10.reduce((s, p) => s + p.precision, 0) / ult10.length) : null;
    const hace30 = sumarDias(HOY, -30), antes = [...t.historia].reverse().find(h => h[0] <= hace30) || t.historia[0];
    const cambio = antes ? t.rating - antes[1] : 0;
    const res = k => jugadas.filter(p => p.resultado === k).length;
    const plan = planDeHoy();
    const lineas = R.aperturas.map(x => ({a: x, l: progreso.lineas[x.id]}));
    const sabidas = lineas.filter(x => x.l && x.l.caja >= 3).length;
    const temas = temasOrdenados(), fases = erroresPorFase(), totalFases = fases.apertura + fases.medio + fases.final;
    const aps = aperturasPropias();
    const diaN = (new Date(HOY + 'T12:00:00').getDay() + 6) % 7;
    const activo = f => { const d = a.dias[f] || {}; return Object.values(d).some(Boolean) || jugadas.some(p => p.fecha === f); };

    $('#aj-progreso').innerHTML = `
    <div class="aj-tarjetas mb-3">
      <div class="aj-tarjeta"><div class="cifra">${t.rating}${t.rd > 150 ? '<span class="fs-6 text-muted">?</span>' : ''}</div><div class="texto">puntaje de táctica${t.historia.length > 1 ? ` · <span class="${cambio >= 0 ? 'text-success' : 'text-danger'}">${cambio >= 0 ? '▲ +' : '▼ '}${cambio}</span> en 30 días` : ''}</div></div>
      <div class="aj-tarjeta"><div class="cifra">${precMedia === null ? '—' : precMedia + '<span class="fs-6 text-muted"> %</span>'}</div><div class="texto">precisión media (últimas ${ult10.length || 10} partidas)</div></div>
      <div class="aj-tarjeta"><div class="cifra">${res('gane')}<span class="fs-6 text-muted"> / ${res('tablas')} / ${res('perdi')}</span></div><div class="texto">ganadas / tablas / perdidas</div></div>
      <div class="aj-tarjeta"><div class="cifra">${t.dias || 0}</div><div class="texto">días seguidos con táctica · mejor racha ${t.mejor_racha || 0} problemas</div></div>
    </div>

    <div class="row g-3">
      <div class="col-lg-6"><div class="aj-caja-prog">
        <h3 class="h6 fw-bold"><i class="fas fa-list-check me-1"></i>Su plan para hoy</h3>
        ${plan.map(x => `<div class="aj-hoy ${x.hecho ? 'hecho' : ''}"><i class="fas ${x.hecho ? 'fa-circle-check text-success' : x.icono}"></i><span class="flex-grow-1">${x.txt}</span><button class="btn btn-sm ${x.hecho ? 'btn-outline-secondary' : 'btn-primary'} py-0" data-hoy="${esc(x.ir)}">${x.hecho ? 'Más' : 'Ir'}</button></div>`).join('')}
      </div></div>
      <div class="col-lg-6"><div class="aj-caja-prog">
        <h3 class="h6 fw-bold"><i class="fas fa-calendar-week me-1"></i>Esta semana</h3>
        <div class="aj-semana">${dias.map((f, k) => `<div class="aj-dia ${activo(f) ? 'activo' : ''} ${f === HOY ? 'hoy' : ''}" title="${PLAN_SEMANA[k][0]}: ${PLAN_SEMANA[k][1]}"><span>${PLAN_SEMANA[k][0].slice(0, 2)}</span><i class="fas ${activo(f) ? 'fa-check' : f < HOY ? 'fa-minus' : 'fa-circle'}"></i></div>`).join('')}</div>
        ${Object.keys(METAS_TXT).map(k => `<div class="aj-meta"><div class="d-flex justify-content-between"><span><i class="fas ${METAS_TXT[k][1]} me-1 text-muted"></i>${METAS_TXT[k][0]}</span><span class="${sem[k] >= m[k] ? 'text-success fw-bold' : ''}">${sem[k]} / ${m[k]}${sem[k] >= m[k] ? ' ✓' : ''}</span></div>
          <div class="progress" style="height:6px" role="progressbar" aria-valuenow="${sem[k]}" aria-valuemax="${m[k]}"><div class="progress-bar ${sem[k] >= m[k] ? 'bg-success' : ''}" style="width:${m[k] ? Math.min(100, 100 * sem[k] / m[k]) : 0}%"></div></div></div>`).join('')}
        <details class="mt-2 small"><summary>Cambiar mis metas semanales</summary>
          <div class="aj-metas-form">${Object.keys(METAS_TXT).map(k => `<label>${METAS_TXT[k][0]}<input type="number" class="form-control form-control-sm" min="0" max="2000" data-meta="${k}" value="${m[k]}"></label>`).join('')}</div></details>
      </div></div>

      <div class="col-12"><div class="aj-caja-prog">
        <h3 class="h6 fw-bold"><i class="fas fa-route me-1"></i>Plan semanal para subir de nivel</h3>
        <p class="small text-muted mb-2">Para pasar de 1300 a 1500 lo que más sirve es: táctica todos los días, partidas lentas analizadas (no solo rápidas) y conocer bien 1 apertura con blancas y 2 defensas con negras.</p>
        <div class="aj-plan-semana">${PLAN_SEMANA.map(([d, txt], k) => `<div class="${k === diaN ? 'hoy' : ''}"><b>${d}</b><span>${txt}</span></div>`).join('')}</div>
      </div></div>

      <div class="col-lg-6"><div class="aj-caja-prog">
        <h3 class="h6 fw-bold mb-0">Puntaje de táctica</h3><div class="small text-muted mb-1">Un punto por día que resolvió problemas.</div>
        ${lineaSvg(t.historia.slice(-90).map(h => ({f: h[0], y: h[1]})), v => Math.round(v), '')}
      </div></div>
      <div class="col-lg-6"><div class="aj-caja-prog">
        <h3 class="h6 fw-bold mb-0">Precisión de sus partidas</h3><div class="small text-muted mb-1">Cada punto es una partida analizada por la computadora.</div>
        ${lineaSvg(analizadas.slice(-40).map(p => ({f: p.fecha, y: p.precision, t: `${p.fecha.split('-').reverse().join('/')} · ${p.titulo}`})), v => Math.round(v), ' %')}
      </div></div>

      <div class="col-lg-6"><div class="aj-caja-prog">
        <h3 class="h6 fw-bold mb-0">Temas de táctica</h3><div class="small text-muted mb-2">% de aciertos (temas con 5 problemas o más). Toque uno para practicarlo.</div>
        ${temas.length ? `<div class="fw-semibold small">Para mejorar</div>${barrasHtml(temas.slice(0, 5).map(x => ({nombre: TEMAS_ES[x.k], pct: x.pct, n: x.n, k: x.k, clase: 'debil'})), f => `${f.pct} % <span class="text-muted">de ${f.n}</span>`)}
          ${temas.length > 5 ? `<div class="fw-semibold small mt-2">Sus fuertes</div>${barrasHtml(temas.slice(-3).reverse().filter(x => !temas.slice(0, 5).includes(x)).map(x => ({nombre: TEMAS_ES[x.k], pct: x.pct, n: x.n})), f => `${f.pct} % <span class="text-muted">de ${f.n}</span>`)}` : ''}`
          : '<div class="aj-graf-vacia">Resuelva unos 30 problemas de táctica y aquí verá sus temas débiles.</div>'}
      </div></div>
      <div class="col-lg-6"><div class="aj-caja-prog">
        <h3 class="h6 fw-bold mb-0">¿Dónde pierde puntos?</h3><div class="small text-muted mb-2">Errores encontrados al analizar sus partidas, por fase de la partida.</div>
        ${totalFases ? barrasHtml([['apertura', 'Apertura (jugadas 1-12)'], ['medio', 'Medio juego'], ['final', 'Final']].map(([k, n]) => ({nombre: n, pct: 100 * fases[k] / totalFases, n: fases[k]})), f => `${f.n} <span class="text-muted">(${Math.round(f.pct)} %)</span>`)
          + `<div class="small mt-2">${fases.apertura >= fases.medio && fases.apertura >= fases.final ? 'Consejo: repase su repertorio; muchos errores llegan en la apertura.' : fases.final >= fases.medio ? 'Consejo: practique finales en «Ejercicios»; allí se le escapan puntos.' : 'Consejo: antes de cada jugada revise jaques, capturas y amenazas (las suyas y las del rival).'}</div>`
          : '<div class="aj-graf-vacia">Traiga o juegue partidas y toque «Analizar mis partidas» en «Subir partidas».</div>'}
      </div></div>

      ${aps.length ? `<div class="col-12"><div class="aj-caja-prog">
        <h3 class="h6 fw-bold mb-0">Sus aperturas en partidas reales</h3><div class="small text-muted mb-2">Agrupadas por las tres primeras jugadas. Si pierde mucho en una, súbala a su repertorio y practíquela.</div>
        <div class="table-responsive"><table class="table table-sm align-middle small mb-0"><thead><tr><th>Apertura</th><th class="text-end">Partidas</th><th>Resultados</th><th class="text-end">Precisión</th></tr></thead><tbody>
        ${aps.map(x => `<tr><td>${esc(x.k)}</td><td class="text-end">${x.n}</td><td><div class="aj-res-barra" title="${x.g} ganadas, ${x.t} tablas, ${x.p} perdidas">${x.g ? `<span class="g" style="flex:${x.g}">${x.g}</span>` : ''}${x.t ? `<span class="t" style="flex:${x.t}">${x.t}</span>` : ''}${x.p ? `<span class="p" style="flex:${x.p}">${x.p}</span>` : ''}</div></td><td class="text-end">${x.prec.length ? Math.round(x.prec.reduce((s, v) => s + v, 0) / x.prec.length) + ' %' : '—'}</td></tr>`).join('')}
        </tbody></table></div></div></div>` : ''}
      ${logrosHtml()}
      ${misPartidas().length ? '<div class="col-12"><div class="aj-caja-prog" id="aj-prog-estilo"><i class="fas fa-spinner fa-spin me-1"></i>Calculando su estilo…</div></div>' : ''}
      ${motivosHtml()}
      ${relojHtml()}
      ${aps.length && Maestros.hay() ? '<div class="col-12"><div class="aj-caja-prog" id="aj-prog-maestros"><i class="fas fa-spinner fa-spin me-1"></i>Comparando sus aperturas con las de los maestros…</div></div>' : ''}

      <div class="col-12"><details class="aj-caja-prog"><summary class="h6 fw-bold mb-0">Mis líneas de aperturas · ${sabidas} bien aprendidas de ${lineas.length}</summary>
        <div class="table-responsive mt-2"><table class="table table-sm align-middle small"><thead><tr><th>Línea</th><th>Nivel</th><th>Próximo repaso</th><th>Sin errores</th></tr></thead><tbody>
        ${lineas.map(({a: x, l}) => `<tr><td>${esc(x.repertorio ? x.repertorio + ' · ' + x.nombre : x.nombre)}</td><td>${nivelHtml(x.id)}</td><td>${l && l.proxima ? (l.proxima <= HOY ? '<span class="badge text-bg-warning">Hoy</span>' : l.proxima.split('-').reverse().join('/')) : '<span class="text-muted">—</span>'}</td><td>${l ? `${l.aciertos} de ${l.intentos}` : '—'}</td></tr>`).join('')}
        </tbody></table></div></details></div>
    </div>`;
    pintarProgMaestros(); pintarEstiloJuego();
}
$('#aj-progreso').addEventListener('change', e => {
    const c = e.target.closest('[data-meta]');
    if (!c) return;
    actividad().metas[c.dataset.meta] = Math.max(0, Math.min(2000, parseInt(c.value, 10) || 0));
    guardar(); panelProgreso();
    const d = $('#aj-progreso details.mt-2'); if (d) d.open = true;
});
$('#aj-progreso').addEventListener('click', e => {
    const b = e.target.closest('[data-hoy]');
    if (!b) return;
    const [que, dato] = b.dataset.hoy.split(':');
    if (que === 'repaso') { irA('#aj-p-aperturas'); abrirApertura(dato, 'practicar'); }
    else if (que === 'tema') irTactica('tema', dato);
    else if (que === 'tactica') irTactica(tacModo === 'rush' ? 'entrenar' : tacModo);
    else if (que === 'error') { irA('#aj-p-ejercicios'); abrirEjercicio(dato); }
    else if (que === 'analizar') { irA('#aj-p-subir'); setTimeout(() => $('#aj-lote').scrollIntoView({block: 'center', behavior: 'smooth'}), 200); }
    else if (que === 'jugar') irA('#aj-p-jugar');
});

// --- General --------------------------------------------------------------------------------------------------------
function posicionLibre(fen) {
    limpiarTiempos();
    editorFuera();
    tablero.ch = new Chess(fen || undefined); tablero.orient = fen ? tablero.ch.turn() : 'w'; tablero.ultima = null; tablero.marcas = []; tablero.flechas = []; tablero.soloColor = null;
    tablero.alMover = mov => { tablero.jugar(mov); mensaje(tablero.ch.isCheckmate() ? '¡Jaque mate!' : ''); };
    controles('<button class="btn btn-sm btn-outline-secondary" data-c="nueva"><i class="fas fa-chess-board me-1"></i>Tablero nuevo</button><button class="btn btn-sm btn-outline-secondary" data-c="atras"><i class="fas fa-rotate-left me-1"></i>Deshacer</button><button class="btn btn-sm btn-outline-secondary ms-auto" data-c="girar" title="Girar el tablero"><i class="fas fa-retweet"></i></button>');
    mensaje(fen ? 'Posición abierta en el tablero: mueva las piezas para analizarla.' : 'Tablero libre: mueva las piezas como quiera, o escoja una apertura.');
    tablero.pintar();
}
$('#aj-controles').addEventListener('click', e => {
    const b = e.target.closest('[data-c]');
    if (!b) return;
    const c = b.dataset.c;
    if (c === 'ini') verEn(0); else if (c === 'ant') verEn(idx - 1); else if (c === 'sig') verEn(idx + 1); else if (c === 'fin') verEn(ap.jugadas.length);
    else if (c === 'girar') { tablero.orient = tablero.orient === 'w' ? 'b' : 'w'; tablero.pintar(); }
    else if (c === 'reiniciar') empezarPractica();
    else if (c === 'devolver') devolverPractica();
    else if (c === 'otra-rama' && ap) practicarRepertorio(ap.repertorio, ap.id);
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
    if (destino !== '#aj-p-subir') editorFuera();
    if (destino !== '#aj-p-jugar') salirJugar();
    if (destino !== '#aj-p-tactica') salirTactica();
    if (destino === '#aj-p-tactica') entrarTactica();
    if (destino === '#aj-p-jugar') {
        entrarJugar();
        if (finalPedido) { const f = finalPedido; finalPedido = null; if (partida && !partida.fin) aviso('♟️', 'Tiene una partida abierta. Termínela o abandónela y vuelva a tocar el final.'); else empezarFinal(f); }
    }
    enAnalisis = destino === '#aj-p-analizar';
    if (enAnalisis) {
        entrarAnalisis();
        if (anPedido) { const id = anPedido; anPedido = null; cargarPartidaAn(id); }
        else if (anPedidoFen) { const f = anPedidoFen; anPedidoFen = null; anNueva(f); $('#aj-an-partida').value = ''; tablero.orient = f.split(' ')[1]; estadoAn(''); pintarAn(); if ($('#aj-an-vivo').checked) evaluar(0).then(() => enAnalisis && pintarAn(false)).catch(() => {}); }
    }
    if (destino === '#aj-p-subir') listaMios();
    raiz.classList.toggle('sin-tablero', destino === '#aj-p-progreso');   // el panel de progreso usa todo el ancho
    if (destino === '#aj-p-progreso') panelProgreso();
    if (destino === '#aj-p-ejercicios' && !ej) { listaEjercicios(); posicionLibre(); }
    if (destino === '#aj-p-aperturas') { if (ap) abrirApertura(ap.id, modo); else { listaAperturas(); posicionLibre(); } }
    if (destino === '#aj-p-principios') {
        listaPrincipios();
        const p = principioPedido != null ? $(`.aj-principio[data-pr="${principioPedido}"]`) : $('.aj-principio');
        principioPedido = null;
        if (p) { p.click(); p.scrollIntoView({block: 'nearest'}); }
    }
    if (destino === '#aj-p-plan') entrarPlan();
}));

mezclarPropios();
listaAperturas(); listaEjercicios(); listaPrincipios();
posicionLibre();
const pedido = new URLSearchParams(location.search).get('repasar');
if (pedido && R.aperturas.some(a => a.id === pedido)) abrirApertura(pedido, 'practicar');

// --- Subir partidas y ejercicios ------------------------------------------------------------------------------------
// Lo que la persona sube se guarda en progreso.propios y se mezcla con el repertorio: las partidas van a
// «Aperturas y defensas» (grupo «Mis partidas»), los ejercicios a «Ejercicios» (tema «Mis ejercicios») y las
// posiciones sin solución quedan en la lista de esta pestaña para abrirlas en el tablero.
// (var: estas funciones se llaman al cargar, antes de llegar a esta parte del archivo).
var LECTOR = window.LECTOR_AJEDREZ;
var vistaImp = [];          // lo leído, antes de guardar
var editor = null;          // {item, pieza, ch} mientras se arregla una posición
var MAX_MIOS = 1500;
progreso.propios = Array.isArray(progreso.propios) ? progreso.propios : [];

function mezclarPropios() {
    R.aperturas = R.aperturas.filter(a => !a.propio);
    R.ejercicios = R.ejercicios.filter(e => !e.propio);
    R.jugadas = [];
    for (const p of progreso.propios || []) {
        // Las partidas jugadas (contra la computadora, Chess.com, Lichess) no son líneas para memorizar: van a «Analizar».
        if (p.tipo === 'partida' && ['mcolegio', 'chesscom', 'lichess'].includes(p.origen)) R.jugadas.push(p);
        else if (p.tipo === 'partida') R.aperturas.push({id: p.id, propio: true, nombre: p.grupo ? p.rama || p.titulo : p.titulo, grupo: p.grupo ? 'Mi repertorio · ' + p.grupo : 'Mis partidas',
            repertorio: p.grupo || '', lado: p.lado, nivel: 1, fen: p.fen || '',
            resumen: p.nota || (p.grupo ? `Rama del repertorio «${p.grupo}».` : 'Partida que usted subió.'), plan: p.nota || 'Repásela en «Aprender» y luego juéguela de memoria en «Practicar».', jugadas: p.jugadas});
        else if (p.tipo === 'ejercicio') R.ejercicios.push({id: p.id, propio: true, tema: p.tema === 'errores' ? (p.mate ? MATES_ESC : ERRORES_REP) : 'Mis ejercicios', titulo: p.titulo, fen: p.fen, sol: p.sol, mate: p.mate, motivo: p.motivo,
            pista: p.nota || (p.mate ? 'Busque primero los jaques.' : 'Mire jaques, capturas y amenazas.')});
    }
}

const estadoImp = (t, tipo) => { const e = $('#aj-imp-estado'); e.innerHTML = t || ''; e.className = 'small mb-2' + (tipo ? ' text-' + tipo : ''); };
const idNuevo = () => 'mp_' + Date.now().toString(36) + Math.random().toString(36).slice(2, 7);
const TIPOS = {partida: ['fa-chess-knight', 'Partida'], ejercicio: ['fa-puzzle-piece', 'Ejercicio'], posicion: ['fa-chess-board', 'Posición'], repertorio: ['fa-sitemap', 'Repertorio']};

function detalleItem(it) {
    if (it.tipo === 'repertorio') return `${it.ramas.length} ${it.ramas.length === 1 ? 'rama' : 'ramas'}${it.grupo ? ` · en «${esc(it.grupo)}»` : ''}<div class="aj-imp-ramas">${it.ramas.slice(0, 8).map(r => esc(r.nombre)).join(' · ')}${it.ramas.length > 8 ? ` · y ${it.ramas.length - 8} más` : ''}</div>`;
    if (it.tipo === 'partida') return `${Math.ceil(it.jugadas.length / 2)} jugadas${RES_TXT[it.resultado] ? ` · <span class="aj-res ${it.resultado}">${RES_TXT[it.resultado]}</span>` : it.resultado && it.resultado !== '*' ? ' · ' + esc(it.resultado) : ''}${it.fecha ? ' · ' + it.fecha : ''}`;
    const turno = it.fen.split(' ')[1] === 'b' ? 'negras' : 'blancas';
    if (it.tipo === 'ejercicio') return `Juegan ${turno} · ${it.mate ? `mate en ${Math.ceil(it.sol.length / 2)}` : `${Math.ceil(it.sol.length / 2)} jugada(s)`}${it.encontrado ? ' <span class="badge text-bg-info">solución hallada por el entrenador</span>' : ''}`;
    return `Juegan ${turno} · sin solución: queda para analizar en el tablero`;
}

function pintarVista() {
    const v = $('#aj-imp-vista');
    if (!vistaImp.length) { v.innerHTML = ''; return; }
    v.innerHTML = `<div class="aj-imp-lista">${vistaImp.map((it, k) => `
      <div class="aj-imp-item ${it.incluir ? '' : 'fuera'}" data-k="${k}">
        <input type="checkbox" class="form-check-input mt-1" data-imp="incluir" ${it.incluir ? 'checked' : ''} title="Guardar este">
        <i class="fas ${TIPOS[it.tipo][0]} aj-imp-icono" title="${TIPOS[it.tipo][1]}"></i>
        <div class="flex-grow-1 min-w-0">
          <input class="form-control form-control-sm mb-1" data-imp="titulo" value="${esc(it.titulo)}" maxlength="80" aria-label="Título">
          <div class="text-muted">${TIPOS[it.tipo][1]} · ${detalleItem(it)}${it.revisar ? ' · <b class="text-warning-emphasis">revise la posición</b>' : ''}</div>
          <div class="d-flex flex-wrap gap-1 mt-1">
            <button class="btn btn-sm btn-outline-secondary py-0" data-imp="ver"><i class="far fa-eye me-1"></i>Ver</button>
            ${it.tipo === 'partida' || it.tipo === 'repertorio' ? `<select class="form-select form-select-sm py-0 w-auto" data-imp="lado" title="Con qué color la practica"><option value="w" ${it.lado === 'w' ? 'selected' : ''}>La practico con blancas</option><option value="b" ${it.lado === 'b' ? 'selected' : ''}>La practico con negras</option></select>`
                : '<button class="btn btn-sm btn-outline-secondary py-0" data-imp="editar"><i class="fas fa-pen me-1"></i>Arreglar la posición</button>'}
          </div>
        </div>
      </div>`).join('')}</div>
      <div class="d-flex gap-2 mt-2"><button class="btn btn-sm btn-success" id="aj-imp-guardar"><i class="fas fa-floppy-disk me-1"></i>Guardar ${vistaImp.filter(x => x.incluir).length}</button>
      <button class="btn btn-sm btn-outline-secondary" id="aj-imp-descartar">Descartar</button></div>`;
}

function agregarLeidos(r, origen) {
    const nuevos = r.items.map(it => Object.assign({incluir: true}, it, {lado: it.lado || 'w'}));
    vistaImp = vistaImp.concat(nuevos);
    pintarVista();
    const cuenta = t => nuevos.filter(x => x.tipo === t).length;
    const partes = [[cuenta('repertorio'), 'repertorio con variantes', 'repertorios con variantes'], [cuenta('partida'), 'partida', 'partidas'], [cuenta('ejercicio'), 'ejercicio', 'ejercicios'], [cuenta('posicion'), 'posición', 'posiciones']]
        .filter(x => x[0]).map(x => `${x[0]} ${x[0] === 1 ? x[1] : x[2]}`);
    const avisos = r.avisos.length ? `<div class="text-warning-emphasis">${r.avisos.slice(0, 4).map(esc).join('<br>')}</div>` : '';
    estadoImp(nuevos.length ? `<i class="fas fa-check text-success me-1"></i>${origen}: ${partes.join(', ')}. Revise la lista y toque «Guardar».${avisos}`
        : `No encontré partidas ni posiciones en ${origen.toLowerCase()}.${avisos}`, nuevos.length ? '' : 'danger');
}

function leerTexto(texto, origen) {
    if (!texto.trim()) { estadoImp('Pegue el texto o suba un archivo primero.', 'danger'); return; }
    estadoImp('<i class="fas fa-spinner fa-spin me-1"></i>Ordenando…');
    // Dejar que se pinte el aviso: buscar mates puede tardar un poco.
    setTimeout(() => {
        try { agregarLeidos(LECTOR.leer(texto, Chess), origen); }
        catch (e) { estadoImp('No pude leer el texto: ' + esc(e.message), 'danger'); }
    }, 30);
}

$('#aj-imp-leer').addEventListener('click', () => leerTexto($('#aj-imp-texto').value, 'Texto'));
$('#aj-imp-archivo').addEventListener('change', async e => {
    const archivos = Array.from(e.target.files || []).slice(0, 10);
    e.target.value = '';
    if (!archivos.length) return;
    const esZip = f => /\.zip$/i.test(f.name), zips = archivos.filter(esZip), planos = archivos.filter(f => !esZip(f));
    if (planos.some(f => f.size > 2 * 1024 * 1024) || zips.some(f => f.size > 10 * 1024 * 1024)) { estadoImp('Cada archivo puede pesar hasta 2 MB (un .zip, hasta 10 MB).', 'danger'); return; }
    if (!zips.length) {
        const textos = await Promise.all(planos.map(f => f.text()));
        return leerTexto(textos.join('\n\n'), archivos.length === 1 ? `Archivo «${esc(archivos[0].name)}»` : `${archivos.length} archivos`);
    }
    if (typeof DecompressionStream === 'undefined') { estadoImp('Este navegador no abre .zip. Actualícelo o suba los .pgn sueltos.', 'danger'); return; }
    estadoImp('<i class="fas fa-spinner fa-spin me-1"></i>Abriendo el .zip…');
    try {
        const r = {items: [], avisos: []};
        for (const z of zips) {
            const grupo = z.name.replace(/\.zip$/i, '').replace(/[_-]+/g, ' ').trim().slice(0, 60) || 'Repertorio';
            const capitulos = await LECTOR.leerZip(await z.arrayBuffer());
            if (!capitulos.length) r.avisos.push(`«${z.name}» no trae archivos .pgn ni .txt.`);
            for (const c of capitulos) {
                const leido = LECTOR.leer(c.texto, Chess);
                r.avisos.push(...leido.avisos.map(a => `${c.nombre}: ${a}`));
                const varios = leido.items.filter(x => x.tipo === 'repertorio' || x.tipo === 'partida').length > 1;
                for (const it of leido.items) {
                    if (it.tipo === 'repertorio' || it.tipo === 'partida') {
                        it.grupo = it.grupo || grupo;
                        const generico = !it.titulo || it.titulo === 'Repertorio' || it.titulo.startsWith('Partida: ');
                        it.titulo = (generico ? c.nombre : varios ? it.titulo : c.nombre).replace(/[_-]+/g, ' ').slice(0, 80);
                    }
                    r.items.push(it);
                }
            }
        }
        for (const f of planos) { const leido = LECTOR.leer(await f.text(), Chess); r.items.push(...leido.items); r.avisos.push(...leido.avisos); }
        agregarLeidos(r, zips.length === 1 && !planos.length ? `Zip «${esc(zips[0].name)}»` : `${archivos.length} archivos`);
    } catch (err) { estadoImp('No pude abrir el .zip: ' + esc(err.message), 'danger'); }
});

// Imagen: se achica en el navegador y la IA de Mis materiales copia las posiciones; la persona las revisa.
function achicar(archivo, lado) {
    return new Promise((ok, mal) => {
        const img = new Image(), url = URL.createObjectURL(archivo);
        img.onload = () => {
            const k = Math.min(1, lado / Math.max(img.width, img.height));
            const c = document.createElement('canvas');
            c.width = Math.round(img.width * k); c.height = Math.round(img.height * k);
            const g = c.getContext('2d'); g.fillStyle = '#fff'; g.fillRect(0, 0, c.width, c.height); g.drawImage(img, 0, 0, c.width, c.height);
            URL.revokeObjectURL(url); ok(c.toDataURL('image/jpeg', 0.9));
        };
        img.onerror = () => { URL.revokeObjectURL(url); mal(new Error('La imagen no se pudo abrir.')); };
        img.src = url;
    });
}
$('#aj-imp-imagen').addEventListener('change', async e => {
    const f = (e.target.files || [])[0];
    e.target.value = '';
    if (!f) return;
    if (!raiz.dataset.ia) { estadoImp('Leer imágenes no está disponible en este colegio.', 'danger'); return; }
    if (!/^image\/(png|jpeg)$/.test(f.type)) { estadoImp('Use una imagen PNG o JPG.', 'danger'); return; }
    estadoImp('<i class="fas fa-spinner fa-spin me-1"></i>Leyendo los diagramas de la imagen…');
    try {
        const foto = await achicar(f, 1600);
        const r = await fetch(raiz.dataset.ia, {method: 'POST', headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf}, body: JSON.stringify({foto})});
        const d = await r.json().catch(() => ({ok: false, error: r.status === 403 ? 'Leer imágenes es para docentes con créditos de IA.' : 'El servidor no respondió bien.'}));
        if (!d.ok) { estadoImp(esc(d.error || 'No se pudo leer la imagen.'), 'danger'); return; }
        const items = [], avisos = [];
        for (const p of d.posiciones || []) {
            const fen = `${p.fen} ${p.turno === 'b' ? 'b' : 'w'} - - 0 1`;
            let it;
            try { new Chess(fen); it = LECTOR.ejercicioDe(Chess, fen, p.solucion || '', p.titulo || ''); }
            catch (err) { it = {tipo: 'posicion', fen, titulo: p.titulo || 'Posición'}; }
            if (it.tipo === 'error') it = {tipo: 'posicion', fen, titulo: p.titulo || 'Posición'};
            it.revisar = true; it.textoSol = p.solucion || '';
            items.push(it);
        }
        agregarLeidos({items, avisos}, 'Imagen');
    } catch (err) { estadoImp('No se pudo leer la imagen: ' + esc(err.message), 'danger'); }
});

$('#aj-imp-vista').addEventListener('input', e => {
    const c = e.target.closest('[data-imp]'), fila = e.target.closest('[data-k]');
    if (!c || !fila) return;
    const it = vistaImp[+fila.dataset.k];
    if (c.dataset.imp === 'titulo') it.titulo = c.value;
});
$('#aj-imp-vista').addEventListener('change', e => {
    const c = e.target.closest('[data-imp]'), fila = e.target.closest('[data-k]');
    if (!c || !fila) return;
    const it = vistaImp[+fila.dataset.k];
    if (c.dataset.imp === 'incluir') { it.incluir = c.checked; pintarVista(); }
    if (c.dataset.imp === 'lado') it.lado = c.value;
});
$('#aj-imp-vista').addEventListener('click', e => {
    if (e.target.closest('#aj-imp-guardar')) return guardarLeidos();
    if (e.target.closest('#aj-imp-descartar')) { vistaImp = []; pintarVista(); editorFuera(); estadoImp(''); return; }
    const b = e.target.closest('button[data-imp]'), fila = e.target.closest('[data-k]');
    if (!b || !fila) return;
    const it = vistaImp[+fila.dataset.k];
    if (b.dataset.imp === 'ver') verLeido(it);
    if (b.dataset.imp === 'editar') abrirEditor(it);
});

function verLeido(it) {
    editorFuera();
    let fen = it.fen || undefined;
    try {
        const linea = it.tipo === 'repertorio' ? it.ramas[0].jugadas : it.jugadas;
        if (linea) { const c = new Chess(fen); linea.forEach(j => c.move(j[0])); fen = c.fen(); }
        posicionLibre(fen);
        tablero.orient = linea ? it.lado : tablero.ch.turn(); tablero.pintar();
        mensaje(it.tipo === 'repertorio' ? 'Así termina la línea principal. Guarde el repertorio para ver y practicar cada rama.' : it.tipo === 'partida' ? 'Así termina la partida. Guárdela para verla jugada por jugada.' : it.tipo === 'ejercicio' ? `Solución: ${it.sol.join(' ')}` : 'Posición abierta en el tablero.');
    } catch (err) { mensaje('Esta posición no es válida: arréglela con «Arreglar la posición».', 'mal'); }
    mostrarTablero();
}

function guardarLeidos() {
    const elegidos = vistaImp.filter(x => x.incluir);
    if (!elegidos.length) { estadoImp('Marque al menos uno para guardar.', 'danger'); return; }
    const malos = elegidos.filter(x => x.tipo !== 'partida' && x.tipo !== 'repertorio' && !fenSirve(x.fen));
    if (malos.length) { estadoImp(`Hay ${malos.length} posición(es) que no son válidas (por ejemplo, falta un rey). Arréglelas o desmárquelas.`, 'danger'); return; }
    // Un repertorio se guarda como una partida por rama, todas con el mismo «grupo».
    const plano = [];
    for (const x of elegidos) {
        if (x.tipo === 'repertorio') {
            const g = ((x.grupo || x.titulo || '').trim() || 'Repertorio').slice(0, 60);
            x.ramas.forEach((r, i) => {
                const rama = ((x.grupo && x.titulo && x.titulo !== x.grupo ? x.titulo + ' · ' : '') + r.nombre).slice(0, 80);
                plano.push(Object.assign({}, x, {tipo: 'partida', jugadas: r.jugadas, grupo: g, rama, titulo: (g + ' · ' + rama).slice(0, 80), nota: i === 0 ? x.nota : ''}));
            });
        } else if (x.tipo === 'partida' && x.grupo) plano.push(Object.assign({}, x, {grupo: x.grupo.slice(0, 60), rama: (x.titulo || 'Línea').slice(0, 80)}));
        else plano.push(x);
    }
    const cupo = MAX_MIOS - progreso.propios.length;
    if (cupo <= 0) { estadoImp(`Ya tiene ${MAX_MIOS} guardados. Quite algunos de «Mis partidas y ejercicios».`, 'danger'); return; }
    const guardados = plano.slice(0, cupo).map(x => ({id: idNuevo(), tipo: x.tipo, titulo: (x.titulo || '').trim().slice(0, 80) || TIPOS[x.tipo][1],
        fen: x.fen || '', lado: x.lado === 'b' ? 'b' : 'w', jugadas: x.jugadas || [], sol: x.sol || [], mate: !!x.mate, nota: (x.nota || '').slice(0, 300),
        ...Object.fromEntries(['origen', 'fecha', 'rival', 'elo_rival', 'mi_elo', 'resultado', 'ritmo', 'url', 'grupo', 'rama', 'relojes', 'inc'].filter(k => x[k] !== undefined && x[k] !== '').map(k => [k, x[k]]))}));
    progreso.propios = progreso.propios.concat(guardados);
    guardar(); mezclarPropios(); listaAperturas(); listaEjercicios(); listaMios();
    vistaImp = []; pintarVista(); editorFuera(); $('#aj-imp-texto').value = '';
    const n = t => guardados.filter(x => x.tipo === t).length;
    const nRep = new Set(guardados.filter(x => x.grupo).map(x => x.grupo)).size;
    estadoImp(`<i class="fas fa-check text-success me-1"></i>Guardado. ${nRep ? `${nRep === 1 ? 'El repertorio está' : 'Los repertorios están'} en «Aperturas y defensas» → Mi repertorio, con cada rama para aprender y practicar. ` : n('partida') ? `Las partidas están en «Aperturas y defensas» → Mis partidas. ` : ''}${n('ejercicio') ? 'Los ejercicios están en «Ejercicios» → Mis ejercicios. ' : ''}${n('posicion') ? 'Las posiciones están aquí abajo.' : ''}${plano.length > cupo ? ` (Solo cupieron ${cupo}.)` : ''}`);
}
const fenSirve = fen => { try { new Chess(fen); return true; } catch (e) { return false; } };

function listaMios() {
    const caja = $('#aj-mios');
    if (!progreso.propios.length) { caja.innerHTML = '<div class="text-muted">Todavía no ha subido nada.</div>'; return; }
    const hechos = id => (progreso.ejercicios[id] || {}).resuelto ? ' <i class="fas fa-circle-check text-success" title="Resuelto"></i>' : '';
    const jugada = p => p.tipo === 'partida' && ['mcolegio', 'chesscom', 'lichess'].includes(p.origen);
    const extra = p => jugada(p) ? ` <span class="aj-res ${p.resultado || ''}">${RES_TXT[p.resultado] || ''}</span>${p.precision !== undefined ? ` <span class="text-muted" title="Precisión · imprecisiones/errores/errores graves">${Math.round(p.precision)}% · ${(p.errores || []).join('/')}</span>` : ''}${p.fecha ? ` <span class="text-muted">${p.fecha}</span>` : ''}` : '';
    const vistos = new Set(), orden = [...progreso.propios.filter(jugada).reverse()];
    for (const p of progreso.propios.filter(p => !jugada(p) && p.tema !== 'errores')) {
        if (!p.grupo) { orden.push(p); continue; }
        if (vistos.has(p.grupo)) continue;
        vistos.add(p.grupo);
        orden.push({repertorio: p.grupo, n: progreso.propios.filter(x => x.grupo === p.grupo).length});
    }
    const filaRep = g => `<div class="aj-mio" data-mio-rep="${esc(g.repertorio)}"><i class="fas fa-sitemap aj-imp-icono"></i><span class="flex-grow-1 min-w-0 text-truncate" title="${esc(g.repertorio)}">${esc(g.repertorio)} <span class="text-muted">· repertorio de ${g.n} ${g.n === 1 ? 'rama' : 'ramas'}</span></span>
        <button class="btn btn-sm btn-outline-primary py-0" data-rep-abrir>Ver ramas</button><button class="btn btn-sm btn-outline-danger py-0" data-rep-quitar title="Quitar el repertorio"><i class="fas fa-trash-can"></i></button></div>`;
    const nErr = progreso.propios.filter(p => p.tema === 'errores').length;
    caja.innerHTML = `<div class="text-muted mb-1">${progreso.propios.length} de ${MAX_MIOS}${nErr ? ` · ${nErr} errores para repasar en «Ejercicios»` : ''}</div>` + orden.map(p => p.repertorio ? filaRep(p) : `
      <div class="aj-mio" data-mio="${p.id}"><i class="fas ${jugada(p) ? 'fa-chess' : TIPOS[p.tipo][0]} aj-imp-icono"></i><span class="flex-grow-1 min-w-0 text-truncate" title="${esc(p.titulo)}">${esc(p.titulo)}${p.tipo === 'ejercicio' ? hechos(p.id) : ''}${extra(p)}</span>
        ${p.url ? `<a class="btn btn-sm btn-link py-0 px-1" href="${esc(p.url)}" target="_blank" rel="noopener noreferrer" title="Ver en ${p.origen === 'lichess' ? 'Lichess' : 'Chess.com'}"><i class="fas fa-arrow-up-right-from-square"></i></a>` : ''}
        <button class="btn btn-sm btn-outline-primary py-0" data-mio-abrir>${jugada(p) ? 'Analizar' : p.tipo === 'partida' ? 'Practicar' : p.tipo === 'ejercicio' ? 'Resolver' : 'Abrir en el tablero'}</button>
        <button class="btn btn-sm btn-outline-danger py-0" data-mio-quitar title="Quitar"><i class="fas fa-trash-can"></i></button></div>`).join('');
}
$('#aj-mios').addEventListener('click', e => {
    const rep = e.target.closest('[data-mio-rep]');
    if (rep) {
        const g = rep.dataset.mioRep, ramas = progreso.propios.filter(x => x.grupo === g);
        if (e.target.closest('[data-rep-quitar]')) {
            if (!confirm(`¿Quitar el repertorio «${g}» con sus ${ramas.length} ramas?`)) return;
            progreso.propios = progreso.propios.filter(x => x.grupo !== g);
            ramas.forEach(x => delete progreso.lineas[x.id]);
            if (ap && ap.repertorio === g) ap = null;
            guardar(); mezclarPropios(); listaAperturas(); listaMios();
        } else if (e.target.closest('[data-rep-abrir]')) {
            repAbierto = g; irA('#aj-p-aperturas'); $('#aj-volver-lista').click();
            const d = [...$$('#aj-lista-aperturas .aj-rep')].find(x => x.querySelector(`[data-rep-practicar]`).dataset.repPracticar === g);
            if (d) { d.open = true; d.scrollIntoView({block: 'start', behavior: 'smooth'}); }
        }
        return;
    }
    const fila = e.target.closest('[data-mio]');
    if (!fila) return;
    const p = progreso.propios.find(x => x.id === fila.dataset.mio);
    if (!p) return;
    if (e.target.closest('[data-mio-quitar]')) {
        if (!confirm(`¿Quitar «${p.titulo}»?`)) return;
        progreso.propios = progreso.propios.filter(x => x !== p && !(x.tema === 'errores' && x.de === p.id && !(progreso.ejercicios[x.id] || {}).resuelto));
        delete progreso.lineas[p.id]; delete progreso.ejercicios[p.id];
        if (ap && ap.id === p.id) ap = null;
        if (ej && ej.id === p.id) ej = null;
        guardar(); mezclarPropios(); listaAperturas(); listaEjercicios(); listaMios();
        return;
    }
    if (!e.target.closest('[data-mio-abrir]')) return;
    if (p.tipo === 'partida' && ['mcolegio', 'chesscom', 'lichess'].includes(p.origen)) { anPedido = p.id; irA('#aj-p-analizar'); }
    else if (p.tipo === 'partida') { irA('#aj-p-aperturas'); abrirApertura(p.id, 'ver'); }
    else if (p.tipo === 'ejercicio') { irA('#aj-p-ejercicios'); abrirEjercicio(p.id); }
    else { posicionLibre(p.fen); mostrarTablero(); }
});

// --- Editor de posición (para arreglar lo que leyó la IA o un FEN con errores) -----------------------------------
const PIEZAS_ED = ['K', 'Q', 'R', 'B', 'N', 'P', 'k', 'q', 'r', 'b', 'n', 'p'];
function colocar(ch, colocacion) {
    ch.clear();
    colocacion.split('/').forEach((fila, i) => {
        let c = 0;
        for (const x of fila) {
            if (/\d/.test(x)) { c += +x; continue; }
            if (c < 8) ch.put({type: x.toLowerCase(), color: x === x.toUpperCase() ? 'w' : 'b'}, 'abcdefgh'[c] + (8 - i));
            c++;
        }
    });
}
function abrirEditor(it) {
    limpiarTiempos();
    const ch = new Chess();
    colocar(ch, it.fen.split(' ')[0]);
    editor = {item: it, pieza: 'K', ch};
    tablero.ch = ch; tablero.alMover = null; tablero.ultima = null; tablero.marcas = []; tablero.flechas = []; tablero.sel = null; tablero.orient = 'w';
    tablero.alEditar = sq => {
        const actual = ch.get(sq);
        const p = editor.pieza;
        if (p === 'x' || (actual && (actual.color === 'w' ? actual.type.toUpperCase() : actual.type) === p)) ch.remove(sq);
        else {
            // Solo un rey de cada color: si ya hay uno, se muda.
            if (p.toLowerCase() === 'k') ch.board().flat().forEach(c => { if (c && c.type === 'k' && c.color === (p === 'K' ? 'w' : 'b')) ch.remove(c.square); });
            ch.remove(sq);
            ch.put({type: p.toLowerCase(), color: p === p.toUpperCase() ? 'w' : 'b'}, sq);
        }
        tablero.pintar();
    };
    controles('<button class="btn btn-sm btn-outline-secondary" data-c="girar" title="Girar el tablero"><i class="fas fa-retweet"></i></button>');
    mensaje('Toque una pieza de la paleta y luego la casilla. Tocar la misma pieza otra vez la quita.');
    const turno = it.fen.split(' ')[1] === 'b' ? 'b' : 'w';
    const ed = $('#aj-editor-pos');
    ed.innerHTML = `<div class="fw-bold mb-1"><i class="fas fa-pen me-1"></i>Arreglar «${esc(it.titulo)}»</div>
      <div class="aj-paleta">${PIEZAS_ED.map(p => `<button type="button" data-pieza="${p}" class="${p === 'K' ? 'activa' : ''}" title="${p === p.toUpperCase() ? 'Blanca' : 'Negra'}">${svgPieza(p.toLowerCase(), p === p.toUpperCase() ? 'w' : 'b')}</button>`).join('')}
        <button type="button" data-pieza="x" title="Borrar"><i class="fas fa-eraser"></i></button></div>
      <div class="d-flex flex-wrap align-items-center gap-2 mt-2">
        <select class="form-select form-select-sm w-auto" id="aj-ed-turno"><option value="w" ${turno === 'w' ? 'selected' : ''}>Juegan blancas</option><option value="b" ${turno === 'b' ? 'selected' : ''}>Juegan negras</option></select>
        <button type="button" class="btn btn-sm btn-outline-secondary" data-ed="vaciar">Vaciar</button>
        <button type="button" class="btn btn-sm btn-outline-secondary" data-ed="inicial">Posición inicial</button>
      </div>
      <input class="form-control form-control-sm mt-2" id="aj-ed-sol" placeholder="Solución (opcional), por ejemplo: 1.Dh5+ g6 2.Dxe5" value="${esc(it.textoSol || (it.sol || []).join(' '))}">
      <div class="d-flex gap-2 mt-2"><button type="button" class="btn btn-sm btn-success" data-ed="listo"><i class="fas fa-check me-1"></i>Listo</button>
        <button type="button" class="btn btn-sm btn-outline-secondary" data-ed="cancelar">Cancelar</button></div>
      <div class="small mt-1" id="aj-ed-msg"></div>`;
    ed.classList.remove('d-none');
    tablero.pintar(); mostrarTablero();
}
function editorFuera() {
    if (!editor) return;
    editor = null; tablero.alEditar = null;
    const ed = $('#aj-editor-pos'); ed.classList.add('d-none'); ed.innerHTML = '';
}
$('#aj-editor-pos').addEventListener('click', e => {
    if (!editor) return;
    const p = e.target.closest('[data-pieza]');
    if (p) { editor.pieza = p.dataset.pieza; $$('#aj-editor-pos [data-pieza]').forEach(b => b.classList.toggle('activa', b === p)); return; }
    const b = e.target.closest('[data-ed]');
    if (!b) return;
    const accion = b.dataset.ed;
    if (accion === 'vaciar') { editor.ch.clear(); tablero.pintar(); }
    if (accion === 'inicial') { colocar(editor.ch, 'rnbqkbnr/pppppppp/8/8/8/8/PPPPPPPP/RNBQKBNR'); tablero.pintar(); }
    if (accion === 'cancelar') { editorFuera(); posicionLibre(); }
    if (accion === 'listo') {
        const it = editor.item;
        const fen = `${editor.ch.fen().split(' ')[0]} ${$('#aj-ed-turno').value} - - 0 1`;
        let error = '';
        try { new Chess(fen); } catch (err) { error = err.message; }
        if (error) { $('#aj-ed-msg').innerHTML = `<span class="text-danger">La posición no es válida: ${esc(/king/i.test(error) ? 'debe haber un rey blanco y un rey negro.' : /check/i.test(error) ? 'el rey del bando que no juega no puede estar en jaque.' : error)}</span>`; return; }
        const textoSol = $('#aj-ed-sol').value;
        $('#aj-ed-msg').innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Revisando…';
        setTimeout(() => {
            const nuevo = LECTOR.ejercicioDe(Chess, fen, textoSol, it.titulo);
            if (nuevo.tipo === 'error') { $('#aj-ed-msg').innerHTML = `<span class="text-danger">${esc(nuevo.error)}</span>`; return; }
            Object.assign(it, nuevo, {titulo: it.titulo, revisar: false, textoSol, incluir: true});
            if (nuevo.tipo === 'posicion') { it.sol = []; it.mate = false; }
            editorFuera(); pintarVista(); verLeido(it);
            estadoImp(`<i class="fas fa-check text-success me-1"></i>Posición arreglada: ${TIPOS[it.tipo][1].toLowerCase()}${it.tipo === 'ejercicio' ? ` (solución ${it.sol.join(' ')})` : ''}.`);
        }, 30);
    }
});

// --- Analizar jugadas (motor en el navegador) ----------------------------------------------------------------------
var motor = null;
var an = null;              // la línea que se analiza: {fen0, fens: [], sans: [], ucis: [], evals: [], clases: [], idx, titulo}
var gen = 0;                // cambia al cargar otra partida: lo que llegue tarde de la anterior se descarta
var enAnalisis = false, anPedido = null, analizandoTodo = false;
const OPC_TODO = {profundidad: 12, ms: 700}, OPC_VIVO = {profundidad: 14, ms: 1100};

function anNueva(fen, sans, titulo) {
    gen++; if (motor) motor.parar();
    const ch = new Chess(fen || undefined);
    an = {fen0: ch.fen(), fens: [ch.fen()], sans: [], ucis: [], evals: [], clases: [], idx: 0, titulo: titulo || ''};
    for (const s of sans || []) {
        let r; try { r = ch.move(s); } catch (e) { break; }
        an.sans.push(r.san); an.ucis.push(r.from + r.to + (r.promotion || '')); an.fens.push(ch.fen());
    }
    an.idx = 0;
}
const turnoB = fen => fen.split(' ')[1] === 'w';
const numAn = j => { const f = an.fens[j].split(' '); return `${f[5]}.${f[1] === 'b' ? '..' : ''}`; };
function movDe(fen, uci) {
    if (!uci) return null;
    try { return new Chess(fen).move({from: uci.slice(0, 2), to: uci.slice(2, 4), promotion: uci[4]}); } catch (e) { return null; }
}
function describir(m) {
    if (!m) return '';
    if (m.san.startsWith('O-O-O')) return 'enroque largo';
    if (m.san.startsWith('O-O')) return 'enroque corto';
    return `${NOMBRE_PIEZA[m.piece]} ${m.captured ? 'captura ' + NOMBRE_PIEZA[m.captured] + ' en' : 'a'} ${m.to}${m.promotion ? ', corona ' + NOMBRE_PIEZA[m.promotion] : ''}`;
}
function lineaSan(fen, pv, n) {
    const ch = new Chess(fen), out = [];
    for (const u of pv.slice(0, n)) {
        let r; try { r = ch.move({from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4]}); } catch (e) { break; }
        const f = ch.fen().split(' ');
        out.push((r.color === 'w' ? `${+f[5]}.` : out.length ? '' : `${+f[5] - 1}...`) + r.san);
    }
    return out.join(' ');
}

function clasificarJugada(j) {
    const e0 = an.evals[j], e1 = an.evals[j + 1];
    if (!e0 || !e1) return;
    const legales = new Chess(an.fens[j]).moves().length;
    an.clases[j] = clasificar(e0.cp, -e1.cp, an.ucis[j] === e0.mejor, legales);
}
async function evaluar(k, opc) {
    if (!an || an.evals[k] || k >= an.fens.length) return;
    const g = gen, fen = an.fens[k];
    if (!motor) motor = new Motor(raiz.dataset.motor, raiz.dataset.motorWasm);
    const r = await motor.analizar(fen, opc || OPC_VIVO);
    if (g !== gen || an.fens[k] !== fen) return;
    an.evals[k] = r;
    if (k > 0) clasificarJugada(k - 1);
    if (k < an.sans.length) clasificarJugada(k);
}
const estadoAn = (t, tipo) => { const e = $('#aj-an-estado'); e.innerHTML = t || ''; e.className = 'small mb-2' + (tipo ? ' text-' + tipo : ''); };

async function analizarTodo() {
    if (!an.sans.length) { estadoAn('Primero haga algunas jugadas en el tablero o escoja una partida.', 'danger'); return; }
    const g = gen; analizandoTodo = true;
    try {
        for (let k = 0; k < an.fens.length; k++) {
            if (g !== gen) return;
            if (!an.evals[k]) estadoAn(`<i class="fas fa-spinner fa-spin me-1"></i>${motor && motor.listo ? 'Analizando' : 'Cargando la computadora (solo la primera vez) y analizando'}… jugada ${Math.min(k + 1, an.sans.length)} de ${an.sans.length}`);
            await evaluar(k, OPC_TODO);
            if (g === gen && enAnalisis) pintarAn(false);
        }
        if (g === gen) {
            let extra = '';
            const p = an.propio && progreso.propios.find(x => x.id === an.propio);
            if (p && an.clases.filter(Boolean).length === an.sans.length) {
                const n = registrarAnalisis(p, an);
                guardar(); mezclarPropios(); listaEjercicios(); revisarLogros();
                extra = n ? ` <b>${n}</b> error(es) suyos quedaron para repasar en <a href="#" data-ir-errores>Ejercicios → Mis errores para repasar</a>.` : ' No hubo errores suyos para repasar. ¡Bien!';
            }
            estadoAn('<i class="fas fa-check text-success me-1"></i>Análisis listo. Toque una jugada para ver la explicación.' + extra); pintarAn(false);
        }
    } catch (e) { estadoAn(esc(e.message), 'danger'); }
    finally { if (g === gen) analizandoTodo = false; }
}

// Reloj: cuánto pensó la jugada k (segundos) y cuánto le quedaba. La primera de cada bando no se sabe.
function tiempoJugada(rel, inc, k) {
    if (!rel || k < 2 || rel[k] < 0 || rel[k - 2] < 0) return null;
    return {gasto: Math.max(0, rel[k - 2] - rel[k] + (inc || 0)), queda: rel[k]};
}
const fmtSeg = s => s >= 60 ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}` : `${s} s`;
function explicar(j) {
    const c = an.clases[j], e0 = an.evals[j], e1 = an.evals[j + 1];
    const tj = an.relojes ? tiempoJugada(an.relojes, an.inc, j) : null;
    const cab = `<span class="jug">${numAn(j)} ${esc(an.sans[j])}</span>${tj ? ` <span class="small text-muted"><i class="far fa-clock"></i> pensó ${fmtSeg(tj.gasto)} · le quedaban ${fmtSeg(tj.queda)}</span>` : ''}`;
    if (!c) return `${cab} <span class="text-muted small"><i class="fas fa-spinner fa-spin me-1"></i>la computadora la está revisando…</span>`;
    const k = CLASES[c.clase], br = brilloAn(j);
    let t = br ? `${cab} <span class="aj-an-clase" style="background:#0891b2">!! Brillante</span>` : `${cab} <span class="aj-an-clase" style="background:${k.color}">${k.simbolo} ${k.nombre}</span>`;
    const fin = new Chess(an.fens[j + 1]);
    const mejor = movDe(an.fens[j], e0.mejor), resp = movDe(an.fens[j + 1], e1.mejor);
    const antes = textoEval(e0, turnoB(an.fens[j])), despues = textoEval(e1, turnoB(an.fens[j + 1]));
    const p = [];
    if (br) p.push(`<b class="text-info">¡Jugada brillante!</b> Entrega su ${br.nombre} en ${br.casa} y aun así es lo mejor.`);
    if (fin.isCheckmate()) p.push('¡Jaque mate!');
    else if (c.clase === 'mejor') p.push('Es la misma jugada que escoge la computadora.' + (e0.mate > 0 ? ` Va hacia el mate en ${e0.mate}.` : ''));
    else if (c.clase === 'unica') p.push('Era la única jugada posible.');
    else if (c.clase === 'excelente' || c.clase === 'buena') p.push(`Muy cerca de lo mejor. La computadora prefería <b>${esc(mejor.san)}</b> (${describir(mejor)}).`);
    if (!fin.isGameOver() && ['mejor', 'excelente', 'buena'].includes(c.clase)) { const g = queGana(an.fens[j], an.ucis[j]); if (g) p.push(`<span class="aj-pq bien"><i class="fas fa-arrow-trend-up me-1"></i>Con esta jugada gana ${g}.</span>`); }
    else {
        if (e0.mate > 0) p.push(`Había <b>mate en ${e0.mate}</b> empezando con <b>${esc(mejor.san)}</b> (${describir(mejor)}).`);
        else p.push(`Era mejor <b>${esc(mejor.san)}</b> (${describir(mejor)}).`);
        if (resp) {
            if (e1.mate > 0) p.push(`Después de su jugada el rival tiene <b>mate en ${e1.mate}</b>: empieza con <b>${esc(resp.san)}</b>.`);
            else if (resp.captured && resp.captured !== 'p') p.push(`Ahora el rival puede jugar <b>${esc(resp.san)}</b> y ganar su ${NOMBRE_PIEZA[resp.captured]}.`);
            else if (resp.captured) p.push(`Ahora el rival puede jugar <b>${esc(resp.san)}</b> y ganar un peón.`);
            else p.push(`La respuesta fuerte del rival es <b>${esc(resp.san)}</b>.`);
        }
        const pq = porQue(an.fens[j], an.ucis[j], e0.mejor, {tactico: !!(e1.mate > 0 || (resp && resp.captured && resp.captured !== 'p'))});
        if (pq.frases.length) p.push(`<span class="aj-pq"><b><i class="fas fa-chess-board me-1"></i>En la posición:</b> ${pq.frases.join(' ')}</span>`);
    }
    if (!fin.isGameOver() && c.clase !== 'mejor' && c.clase !== 'unica') p.push(`<span class="text-muted">Evaluación: de ${antes} a ${despues}.</span>`);
    if (!fin.isGameOver() && mejor && c.clase !== 'mejor' && c.clase !== 'unica' && e0.pv.length) p.push(`<span class="small text-muted">Mejor continuación: ${esc(lineaSan(an.fens[j], e0.pv, 5))}</span>`);
    return t + `<div>${p.join(' ')}</div>`;
}

// Balance de la posición: no solo material; también jugadas disponibles, centro, espacio, rey, peones y actividad.
function balanceHtml(fen, e) {
    const {filas} = balance(fen);
    let cab = '';
    if (e && !new Chess(fen).isGameOver()) {
        const cpW = cpBlancas(e, turnoB(fen));
        if (Math.abs(cpW) >= 80) {
            const quien = cpW > 0 ? 'w' : 'b', o = origenVentaja(fen, quien);
            cab = `<div class="mb-1">Ventaja de las <b>${quien === 'w' ? 'blancas' : 'negras'}</b> (${textoEval(e, turnoB(fen))})${o ? `: ${o}` : ''}.</div>`;
        } else cab = '<div class="mb-1 text-muted">La posición está pareja según la computadora.</div>';
    }
    const filasHtml = filas.map(f => `<tr class="${f.ventaja ? 'v-' + f.ventaja : ''}"><td>${f.nombre}</td><td class="text-end">${esc(f.w)}</td>
        <td><div class="aj-pos-barra" title="${f.ventaja ? 'Mejor las ' + (f.ventaja === 'w' ? 'blancas' : 'negras') : 'Parejos'}"><span style="width:${f.pct}%"></span></div></td><td>${esc(f.b)}</td></tr>`).join('');
    return `<details class="aj-pos" ${posAbierto ? 'open' : ''}><summary><i class="fas fa-scale-balanced me-1"></i>Balance de la posición</summary>${cab}
        <table class="table table-sm aj-pos-tabla mb-1"><thead><tr><th></th><th class="text-end">Blancas</th><th></th><th>Negras</th></tr></thead><tbody>${filasHtml}</tbody></table>
        <div class="text-muted">Jugadas disponibles: cuántas jugadas legales tiene cada bando. Centro: control y peones en d4, e4, d5, e5 (y alrededor). Espacio: casillas que controla en el campo rival.</div></details>`;
}
var posAbierto = true;
try { posAbierto = localStorage.getItem('aj-pos') !== '0'; } catch (_) {}
document.addEventListener('toggle', e => { if (e.target.classList && e.target.classList.contains('aj-pos')) { posAbierto = e.target.open; try { localStorage.setItem('aj-pos', posAbierto ? '1' : '0'); } catch (_) {} } }, true);

// --- Revisión de la partida: precisión, jugadas por tipo, nivel estimado, fases, táctica y tiempo -------------------------
// Tipos del resumen (además de los de cada jugada): teoría (libro de maestros), brillante, aprovechó un error y omisión.
const TIPOS_REV = [
    ['brillante', '!!', 'Brillante', '#0891b2', 'Entregó material y era lo mejor.'],
    ['aprovecho', '!', 'Aprovechó el error', '#2563eb', 'El rival se equivocó y usted encontró la mejor jugada.'],
    ['mejor', '★', 'La mejor', '#15803d', 'La misma que escoge la computadora (o la única posible).'],
    ['excelente', '👍', 'Excelente', '#16a34a', 'Casi tan buena como la mejor.'],
    ['buena', '✓', 'Buena', '#65a30d', 'Pierde muy poco.'],
    ['libro', '📖', 'Teoría', '#a16207', 'Jugada de libro: la juegan los maestros.'],
    ['imprecision', '?!', 'Imprecisión', '#ca8a04', 'Pierde un poco.'],
    ['omision', '✗', 'Omisión', '#e11d48', 'El rival se equivocó y usted no lo aprovechó.'],
    ['error', '?', 'Error', '#ea580c', 'Pierde bastante.'],
    ['grave', '??', 'Error grave', '#dc2626', 'Cambia el resultado de la partida.'],
];
const VALOR_PZ = {n: 3, b: 3, r: 5, q: 9};
function faseDe(fen) {
    const tabla = fen.split(' ')[0];
    let mat = 0, damas = 0;
    for (const ch of tabla) { const t = ch.toLowerCase(); if (VALOR_PZ[t]) { mat += VALOR_PZ[t]; if (t === 'q') damas++; } }
    if (mat <= 13 || (!damas && mat <= 20)) return 'final';
    return +fen.split(' ')[5] <= 12 ? 'apertura' : 'medio';
}
const cpTope = e => e.mate !== null && e.mate !== undefined ? (e.mate > 0 ? 1000 : -1000) : Math.max(-1000, Math.min(1000, e.cp));
// Nivel aproximado de juego en la partida, a partir de la pérdida media en centipeones (solo orientativo).
const nivelDe = acpl => Math.max(400, Math.min(2900, Math.round(3100 * Math.exp(-0.0105 * acpl) / 50) * 50));
function datosRevision() {
    const n = an.sans.length;
    if (n < 6 || an.clases.filter(Boolean).length < n) return null;
    const libroN = an.libro && an.libro.n > 0 ? an.libro.n : 0;
    const L = {w: null, b: null};
    for (const l of ['w', 'b']) L[l] = {cuenta: Object.fromEntries(TIPOS_REV.map(t => [t[0], 0])), prec: [], perd: [], fases: {apertura: [], medio: [], final: []}, ops: 0, aprov: 0, tiempos: [], rapidasMal: 0, apuroMal: 0};
    for (let j = 0; j < n; j++) {
        const c = an.clases[j], e0 = an.evals[j], e1 = an.evals[j + 1], l = turnoB(an.fens[j]) ? 'w' : 'b', d = L[l];
        const prev = j > 0 ? an.clases[j - 1] : null;
        const tuvo = prev && ['error', 'grave'].includes(prev.clase) && ganar(e0.cp) >= 65;   // el rival le regaló algo
        const malo = ['imprecision', 'error', 'grave'].includes(c.clase);
        let tipo = c.clase === 'unica' ? 'mejor' : c.clase;
        if (j < libroN && !malo) tipo = 'libro';
        else if (brilloAn(j)) tipo = 'brillante';
        else if (tuvo && c.clase === 'mejor') tipo = 'aprovecho';
        else if (tuvo && malo) tipo = 'omision';
        d.cuenta[tipo]++;
        const pr = precision(c.perdida);
        d.prec.push(pr); d.fases[faseDe(an.fens[j])].push(pr);
        d.perd.push(Math.max(0, cpTope(e0) + cpTope(e1)));
        if (tuvo || e0.mate > 0) { d.ops++; if (!malo && c.perdida < 5) d.aprov++; }
        const tj = an.relojes ? tiempoJugada(an.relojes, an.inc, j) : null;
        if (tj) { d.tiempos.push(tj.gasto); if (malo && c.clase !== 'imprecision') { if (tj.gasto < 5) d.rapidasMal++; if (tj.queda < 30) d.apuroMal++; } }
    }
    const media = a => a.length ? a.reduce((x, y) => x + y, 0) / a.length : null;
    for (const l of ['w', 'b']) {
        const d = L[l];
        d.precision = Math.round(media(d.prec) * 10) / 10;
        d.nivel = d.perd.length >= 8 ? nivelDe(media(d.perd)) : null;
        d.fasePrec = Object.fromEntries(Object.entries(d.fases).map(([k, v]) => [k, v.length >= 3 ? Math.round(media(v)) : null]));
        d.tiempoMedio = d.tiempos.length ? Math.round(media(d.tiempos)) : null;
    }
    return L;
}
function iconoFase(v) {
    if (v === null) return '<span class="aj-rev-ico nada" title="Sin jugadas suficientes en esta fase">–</span>';
    const [c, i, t] = v >= 85 ? ['bien', 'fa-check', 'Muy bien'] : v >= 70 ? ['ok', 'fa-thumbs-up', 'Bien'] : v >= 55 ? ['reg', 'fa-exclamation', 'Regular'] : ['mal', 'fa-xmark', 'Floja'];
    return `<span class="aj-rev-ico ${c}" title="${t}"><i class="fas ${i}"></i></span><small>${v}%</small>`;
}
// El comentario del entrenador al final de la revisión (para quien jugó, o para las blancas si no es suya).
function comentarioRevision(L, l) {
    const d = L[l], f = Object.entries(d.fasePrec).filter(([, v]) => v !== null);
    const NOM = {apertura: 'la apertura', medio: 'el medio juego', final: 'el final'};
    const t = [];
    if (f.length >= 2) {
        f.sort((a, b) => b[1] - a[1]);
        t.push(`Su mejor fase fue <b>${NOM[f[0][0]]}</b> (${f[0][1]}%)` + (f[f.length - 1][1] < f[0][1] - 8 ? ` y la más floja, <b>${NOM[f[f.length - 1][0]]}</b> (${f[f.length - 1][1]}%).` : '.'));
    }
    if (d.ops) t.push(d.aprov === d.ops ? `Aprovechó ${d.ops === 1 ? 'la oportunidad táctica que tuvo' : `las ${d.ops} oportunidades tácticas que tuvo`}. ¡Muy bien!` : `Tuvo ${d.ops} oportunidad${d.ops > 1 ? 'es' : ''} táctica${d.ops > 1 ? 's' : ''} (un error del rival o un mate) y aprovechó ${d.aprov}.`);
    if (d.cuenta.grave) t.push(`Ojo con ${d.cuenta.grave === 1 ? 'el error grave' : `los ${d.cuenta.grave} errores graves`}: antes de mover, mire qué puede capturar o amenazar el rival.`);
    else if (!d.cuenta.error && !d.cuenta.omision) t.push('Sin errores ni omisiones: partida muy limpia.');
    if (d.rapidasMal >= 2) t.push(`${d.rapidasMal} de sus errores fueron jugadas hechas en menos de 5 segundos: piense un poco más en los momentos tensos.`);
    else if (d.apuroMal >= 2) t.push(`${d.apuroMal} errores llegaron con menos de 30 segundos en el reloj: administre mejor el tiempo al principio.`);
    return t.join(' ');
}
function resumenAn() {
    const L = datosRevision();
    if (!L) return '';
    if (an.libro === undefined && Maestros.hay()) {   // jugadas de teoría: se buscan una vez y se repinta
        an.libro = {n: 0}; const g = gen;
        Maestros.porCamino(an.fens, an.sans).then(r => { if (g !== gen) return; an.libro = {n: r.profundidad < 0 ? 0 : r.profundidad + (r.enLibro ? 1 : 0), nombre: r.nombre}; if (enAnalisis) $('#aj-an-resumen').innerHTML = resumenAn(); }).catch(() => {});
    }
    const p = an.propio && progreso.propios.find(x => x.id === an.propio);
    const mio = p ? p.lado : null;
    const nombre = l => mio ? (l === mio ? 'Usted' : 'Rival') : (l === 'w' ? 'Blancas' : 'Negras');
    const lados = mio === 'b' ? ['b', 'w'] : ['w', 'b'];
    const cab = lados.map(l => `<div class="aj-rev-jug ${l === mio ? 'yo' : ''}"><span class="aj-rev-pz">${svgPieza('k', l)}</span><b>${nombre(l)}</b></div>`).join('');
    const prec = lados.map(l => `<div class="aj-rev-prec ${l === mio ? 'yo' : ''}">${L[l].precision}<small>%</small></div>`).join('');
    const filas = TIPOS_REV.filter(([k]) => k !== 'libro' || L.w.cuenta.libro + L.b.cuenta.libro).map(([k, sim, nom, col, ayuda]) => `<tr title="${ayuda}">
        <th>${nom}</th><td style="color:${col}">${L[lados[0]].cuenta[k]}</td><td><span class="aj-rev-sim" style="background:${col}">${sim}</span></td><td style="color:${col}">${L[lados[1]].cuenta[k]}</td></tr>`).join('');
    const fila = (t, f) => `<tr><th>${t}</th><td>${f(L[lados[0]])}</td><td></td><td>${f(L[lados[1]])}</td></tr>`;
    const fases = fila('Apertura', d => iconoFase(d.fasePrec.apertura)) + fila('Medio juego', d => iconoFase(d.fasePrec.medio)) + fila('Final', d => iconoFase(d.fasePrec.final)) +
        fila('Táctica', d => d.ops ? `${iconoFase(Math.round(d.aprov / d.ops * 100)).replace(/<small>.*<\/small>/, '')}<small>${d.aprov} de ${d.ops}</small>` : '<span class="aj-rev-ico nada" title="No tuvo oportunidades tácticas">–</span>') +
        (L.w.tiempoMedio !== null ? fila('Tiempo por jugada', d => d.tiempoMedio !== null ? `<small>${fmtSeg(d.tiempoMedio)}</small>` : '–') : '');
    const quien = mio || 'w';
    const libroTxt = an.libro && an.libro.n ? `<div class="small text-muted mb-1"><i class="fas fa-book-open me-1"></i>${an.libro.nombre ? esc(an.libro.nombre) + ': ' : ''}siguió la teoría de los maestros ${Math.ceil(an.libro.n / 2)} jugada${an.libro.n > 2 ? 's' : ''}.</div>` : '';
    return `<details class="aj-rev" open><summary><i class="fas fa-clipboard-check me-1"></i>Revisión de la partida</summary>
      <div class="aj-rev-grid"><div></div>${cab}<div class="aj-rev-et">Precisión</div>${prec}
        <div class="aj-rev-et" title="Aproximado, según cuánto se alejó de la computadora en promedio. Es orientativo.">Nivel de juego <i class="far fa-circle-question"></i></div>${lados.map(l => `<div class="aj-rev-nivel">${L[l].nivel ? '≈ ' + L[l].nivel : '—'}</div>`).join('')}</div>
      <table class="aj-rev-tabla"><tbody>${filas}</tbody></table>
      <div class="aj-rev-sub">Por fases <small class="text-muted fw-normal">(precisión en cada parte de la partida, de los dos jugadores)</small></div>
      <table class="aj-rev-tabla fases"><tbody>${fases}</tbody></table>
      ${libroTxt}
      <div class="aj-rev-coach"><i class="fas fa-user-tie me-1"></i>${comentarioRevision(L, quien) || 'Revise las jugadas marcadas para ver qué era mejor.'}</div>
      <div class="aj-rev-botones">
        <button class="btn btn-success" data-rev="guia"><i class="fas fa-chalkboard-user me-1"></i>Empezar repaso guiado</button>
        <button class="btn btn-outline-secondary btn-sm" data-rev="ver"><i class="fas fa-forward-step me-1"></i>Ver jugada por jugada</button>
        <button class="btn btn-outline-secondary btn-sm" data-rev="tarjeta"><i class="fas fa-share-nodes me-1"></i>Compartir (tarjeta)</button>
        <button class="btn btn-outline-secondary btn-sm" data-rev="nueva"><i class="fas fa-plus me-1"></i>Nueva partida</button>
      </div></details>`;
}
$('#aj-an-resumen').addEventListener('click', e => {
    const b = e.target.closest('[data-rev]');
    if (!b || !an || adv || guia) return;
    const a = b.dataset.rev;
    if (a === 'guia') empezarGuia();
    else if (a === 'ver') { b.closest('details').open = false; irAn(1); }
    else if (a === 'tarjeta') tarjetaPartida();
    else if (a === 'nueva') { const t = document.querySelector('[data-bs-target="#aj-p-jugar"]'); if (t) (window.bootstrap && bootstrap.Tab ? bootstrap.Tab.getOrCreateInstance(t).show() : t.click()); }
});

var anDicho = '';
function pintarAn(moverTablero = true) {
    const j = an.idx - 1;
    if (moverTablero) {
        tablero.ch = new Chess(an.fens[an.idx]); tablero.sel = null; tablero.marcas = [];
        tablero.ultima = j >= 0 ? {from: an.ucis[j].slice(0, 2), to: an.ucis[j].slice(2, 4)} : null;
    }
    const c = j >= 0 ? an.clases[j] : null;
    const mejor = j >= 0 && an.evals[j] && c && c.clase !== 'mejor' && c.clase !== 'unica' ? an.evals[j].mejor : null;
    tablero.flechas = mejor ? [[mejor.slice(0, 2), mejor.slice(2, 4)]] : [];
    tablero.pintar();
    // Barra de evaluación (la de la posición que se ve)
    const e = an.evals[an.idx], b = $('#aj-an-barra');
    const fin = new Chess(an.fens[an.idx]);
    const w = e ? ganar(cpBlancas(e, turnoB(an.fens[an.idx]))) : 50;
    b.querySelector('.neg').style.width = (100 - w) + '%';
    b.querySelector('span').textContent = fin.isCheckmate() ? 'Jaque mate' : fin.isDraw() || fin.isStalemate() ? 'Tablas' : e ? textoEval(e, turnoB(an.fens[an.idx])) : (an.sans.length || $('#aj-an-vivo').checked ? '…' : '');
    $('#aj-an-resumen').innerHTML = resumenAn();
    // La voz explica cada jugada una sola vez, cuando ya está revisada.
    if (j >= 0 && an.clases[j] && Voz.ajustes.activa) { const clave = an.fens[j + 1] + an.clases[j].clase; if (clave !== anDicho) { anDicho = clave; Voz.decir(jugadaEnPalabras(an.sans[j]) + '. ' + explicar(j)); } }
    $('#aj-an-pos').innerHTML = balanceHtml(an.fens[an.idx], e);
    $('#aj-an-grafica').innerHTML = graficaHtml();
    if (j >= 0 && brilloAn(j)) { const k = an.fens[j] + an.ucis[j]; if (!celebradas.has(k)) { celebradas.add(k); celebrar(); } }
    $('#aj-an-explica').innerHTML = j >= 0 ? explicar(j) : `<div class="text-muted">${an.sans.length ? 'Posición inicial. Avance con → o toque una jugada.' : 'Mueva las piezas de los dos bandos en el tablero; cada jugada queda revisada aquí.'}</div>`;
    $('#aj-an-jugadas').innerHTML = an.sans.map((s, k) => {
        const f = an.fens[k].split(' '), cl = an.clases[k];
        const num = f[1] === 'w' ? `<span class="num">${f[5]}.</span>` : k === 0 ? `<span class="num">${f[5]}…</span>` : '';
        const br = cl && brilloAn(k);
        const marca = br ? '<i style="color:#0891b2">!!</i>' : cl ? `<i style="color:${CLASES[cl.clase].color}">${CLASES[cl.clase].simbolo}</i>` : '';
        const tj = an.relojes ? tiempoJugada(an.relojes, an.inc, k) : null;
        const reloj = tj ? `<span class="aj-an-t${tj.gasto < 5 ? ' rapida' : tj.gasto >= 60 ? ' larga' : ''}">${fmtSeg(tj.gasto)}</span>` : '';
        return `${num}<button data-an="${k + 1}" class="${k + 1 === an.idx ? 'actual' : ''} ${cl ? 'c-' + cl.clase : ''}" title="${cl ? CLASES[cl.clase].nombre : ''}${tj ? ' · pensó ' + fmtSeg(tj.gasto) : ''}">${esc(s)}${marca}${reloj}</button>`;
    }).join(' ');
    const act = $('#aj-an-jugadas .actual');
    if (act) act.scrollIntoView({block: 'nearest'});
    mensaje('');
    pintarMaestros();
}

function irAn(k, forzar) { if ((adv || guia) && !forzar) return; an.idx = Math.max(0, Math.min(an.sans.length, k)); pintarAn(); }
function entrarAnalisis() {
    limpiarTiempos(); editorFuera();
    if (adv && adv.ocupado) { adv.ocupado = false; an.idx = Math.min(an.sans.length, an.idx + (turnoB(an.fens[an.idx]) === (adv.lado === 'w') ? 0 : 1)); }
    if (!an) anNueva();
    tablero.soloColor = null; tablero.alEditar = null;
    tablero.alMover = mov => {
        if (adv) { intentoAdivina(mov); return; }
        if (guia) { if (guia.fase === 'pensar') intentoGuia(mov); return; }
        const ch = new Chess(an.fens[an.idx]), r = ch.move(mov);
        if (an.idx < an.sans.length) {                         // jugar otra cosa en medio: la partida sigue desde aquí
            an.sans.length = an.idx; an.ucis.length = an.idx; an.fens.length = an.idx + 1; an.evals.length = an.idx + 1; an.clases.length = an.idx;
            $('#aj-an-partida').value = '';
        }
        an.sans.push(r.san); an.ucis.push(r.from + r.to + (r.promotion || '')); an.fens.push(ch.fen()); an.idx++;
        an.parecidasHtml = null;
        pintarAn(); Sonidos.jugada(r, ch);
        if ($('#aj-an-vivo').checked) {
            const g = gen, k = an.idx;
            if (!(motor && motor.listo)) estadoAn('<i class="fas fa-spinner fa-spin me-1"></i>Cargando la computadora (solo la primera vez)…');
            evaluar(k - 1).then(() => evaluar(k)).then(() => { if (g === gen && enAnalisis) { if (!analizandoTodo) estadoAn(''); pintarAn(an.idx === k); } })
                .catch(e => estadoAn(esc(e.message), 'danger'));
        }
    };
    controles(`<button class="btn btn-sm btn-outline-secondary" data-c="an-ini" title="Al principio"><i class="fas fa-backward-fast"></i></button>
      <button class="btn btn-sm btn-outline-secondary" data-c="an-ant" title="Anterior (←)"><i class="fas fa-chevron-left"></i></button>
      <button class="btn btn-sm btn-primary" data-c="an-sig" title="Siguiente (→)"><i class="fas fa-chevron-right"></i></button>
      <button class="btn btn-sm btn-outline-secondary" data-c="an-fin" title="Al final"><i class="fas fa-forward-fast"></i></button>
      <button class="btn btn-sm btn-outline-success" data-c="an-mejor" title="Jugar en el tablero la jugada que escoge la computadora"><i class="fas fa-robot me-1"></i>Jugada de la computadora</button>
      <button class="btn btn-sm btn-outline-secondary" data-c="an-nueva" title="Empezar con el tablero nuevo"><i class="fas fa-chess-board"></i></button>
      <button class="btn btn-sm btn-outline-secondary ms-auto" data-c="girar" title="Girar el tablero"><i class="fas fa-retweet"></i></button>`);
    listaPartidasAn();
    pintarAn();
}
function listaPartidasAn() {
    const sel = $('#aj-an-partida'), actual = sel.value;
    const mias = R.aperturas.filter(a => a.propio), otras = R.aperturas.filter(a => !a.propio);
    const jugadas = (R.jugadas || []).slice().reverse();
    sel.innerHTML = '<option value="">Mis jugadas en el tablero</option>' +
        (jugadas.length ? `<optgroup label="Mis partidas jugadas">${jugadas.map(p => `<option value="${p.id}">${esc(p.titulo)}${p.fecha ? ' · ' + p.fecha : ''}${p.precision !== undefined ? ' · ' + Math.round(p.precision) + '%' : ''}</option>`).join('')}</optgroup>` : '') +
        (mias.length ? `<optgroup label="Mis partidas">${mias.map(a => `<option value="${a.id}">${esc(a.nombre)}</option>`).join('')}</optgroup>` : '') +
        `<optgroup label="Aperturas y defensas">${otras.map(a => `<option value="${a.id}">${esc(a.nombre)}</option>`).join('')}</optgroup>`;
    sel.value = R.aperturas.some(a => a.id === actual) || (R.jugadas || []).some(a => a.id === actual) ? actual : '';
}
function cargarPartidaAn(id) {
    if (adv) terminarAdivina(false);
    if (guia) terminarGuia(false);
    maVolver = null;
    const a = R.aperturas.find(x => x.id === id) || (R.jugadas || []).find(x => x.id === id);
    if (!a) { anNueva(); estadoAn(''); pintarAn(); return; }
    anNueva(a.fen || undefined, a.jugadas.map(x => x[0]), a.nombre || a.titulo);
    if (R.jugadas.includes(a)) an.propio = a.id;
    if (a.relojes) { an.relojes = a.relojes; an.inc = a.inc || 0; }
    tablero.orient = a.lado;
    $('#aj-an-partida').value = id;
    pintarAn();
    analizarTodo();
    if (an.propio && Maestros.hay() && an.sans.length >= 8) buscarParecidas();
}
$('#aj-an-partida').addEventListener('change', e => cargarPartidaAn(e.target.value));
$('#aj-an-estado').addEventListener('click', e => { if (e.target.closest('[data-ir-errores]')) { e.preventDefault(); irA('#aj-p-ejercicios'); } });
$('#aj-an-todo').addEventListener('click', () => analizarTodo());
$('#aj-an-jugadas').addEventListener('click', e => { const b = e.target.closest('[data-an]'); if (b) irAn(+b.dataset.an); });
$('#aj-ap-analizar').addEventListener('click', () => { if (!ap) return; anPedido = ap.id; irA('#aj-p-analizar'); });
$('#aj-controles').addEventListener('click', async e => {
    const b = e.target.closest('[data-c^="an-"]');
    if (!b || !an || adv || guia) return;
    const c = b.dataset.c;
    if (c === 'an-ini') irAn(0); else if (c === 'an-ant') irAn(an.idx - 1); else if (c === 'an-sig') irAn(an.idx + 1); else if (c === 'an-fin') irAn(an.sans.length);
    else if (c === 'an-nueva') { maVolver = null; anNueva(); $('#aj-an-partida').value = ''; tablero.orient = 'w'; estadoAn(''); pintarAn(); }
    else if (c === 'an-mejor') {
        const fen = an.fens[an.idx];
        if (new Chess(fen).isGameOver()) return;
        estadoAn('<i class="fas fa-spinner fa-spin me-1"></i>La computadora está pensando…');
        try {
            await evaluar(an.idx);
            const r = an.evals[an.idx];
            if (an.fens[an.idx] !== fen || !r || !r.mejor) return;
            estadoAn('');
            tablero.alMover({from: r.mejor.slice(0, 2), to: r.mejor.slice(2, 4), promotion: r.mejor[4]});
        } catch (err) { estadoAn(esc(err.message), 'danger'); }
    }
});
document.addEventListener('keydown', e => {
    if (!enAnalisis || !an || e.target.closest('input,textarea,select')) return;
    if (e.key === 'ArrowRight') { e.preventDefault(); irAn(an.idx + 1); }
    if (e.key === 'ArrowLeft') { e.preventDefault(); irAn(an.idx - 1); }
});

// --- Maestros: qué juegan aquí, partidas parecidas y partidas famosas ----------------------------------------------
// Todo se busca en el navegador con la base de maestros (maestros.js); las partidas propias no salen del equipo.
const corto = n => { const m = /^([^,]+),\s*(.+)$/.exec(n || ''); return m ? m[2] + ' ' + m[1] : (n || '?'); };
const numPly = (p, san) => `${Math.ceil(p / 2)}.${p % 2 === 0 ? '..' : ''}${san ? ' ' + san : ''}`;
const RES_FRASE = pg => pg.res === '1-0' ? `Ganó ${pg.famosa ? pg.blancas : corto(pg.blancas)} (blancas)` : pg.res === '0-1' ? `Ganó ${pg.famosa ? pg.negras : corto(pg.negras)} (negras)` : 'Terminó en tablas';
const listaY = l => l.length > 1 ? l.slice(0, -1).join(', ') + ' y ' + l[l.length - 1] : (l[0] || '');
var maVolver = null, maTimer = null;

function pintarMaestros() {
    if (!Maestros.hay()) { $('#aj-maestros').classList.add('d-none'); return; }
    clearTimeout(maTimer); maTimer = setTimeout(pintarMaestrosYa, 60);
}
async function pintarMaestrosYa() {
    if (!an) return;
    const a = an, fen = an.fens[an.idx], sig = an.sans[an.idx];
    pintarPartidaMaestro();
    pintarParecidas();
    let ex;
    try { ex = await Maestros.explorar(fen); } catch (e) { $('#aj-ma-explorar').innerHTML = `<span class="text-danger">${esc(e.message)}</span>`; return; }
    if (an !== a || an.fens[an.idx] !== fen) return;
    $('#aj-ma-explorar').innerHTML = htmlExplorar(ex, sig, fen);
}
function htmlExplorar(ex, sig, fen) {
    const num = numJugada(fen);
    const nombre = ex.nombre ? `<div class="fw-semibold mb-1"><i class="fas fa-book me-1 text-muted"></i>${esc(ex.nombre)}</div>` : '';
    if (!ex.total) return nombre + `<div class="text-muted">Ningún maestro de la base llegó a esta posición.${an && an.maestro ? '' : ' Aquí su partida ya es única; las partidas parecidas (abajo) comparan la posición aunque se haya llegado por otro camino.'}</div>`;
    const filas = ex.jugadas.slice(0, 6).map(j => {
        const w = Math.round(100 * j.w / j.n), d = Math.round(100 * j.d / j.n);
        return `<tr class="${j.san === sig ? 'aj-ma-suya' : ''}"><td><button class="btn btn-link btn-sm p-0 fw-bold" data-ma-jugar="${esc(j.san)}" title="Jugarla en el tablero">${num}${esc(j.san)}</button>` +
            `${j.mejor ? ' <i class="fas fa-star text-warning" title="La que mejor resultado les da"></i>' : ''}${j.san === sig ? ' <span class="badge text-bg-primary">la de esta partida</span>' : ''}</td>` +
            `<td class="text-end">${j.n} <span class="text-muted">(${j.pct}%)</span></td><td><div class="aj-ma-barra" title="Blancas ganan ${w}% · tablas ${d}% · negras ganan ${100 - w - d}%"><span class="w" style="width:${w}%"></span><span class="d" style="width:${d}%"></span><span class="b" style="width:${100 - w - d}%"></span></div></td><td class="text-end">${j.puntos}%</td></tr>`;
    }).join('');
    const fuera = sig && !ex.jugadas.some(j => j.san === sig);
    const mejor = ex.jugadas.find(j => j.mejor);
    return nombre + (fuera ? `<div class="aj-ma-aviso"><i class="fas fa-route me-1"></i>En esta partida se jugó <b>${num}${esc(sig)}</b>, que ningún maestro de la base jugó aquí.${mejor ? ` La opción que mejor les resulta es <b>${num}${esc(mejor.san)}</b> (${mejor.puntos}% de los puntos).` : ''}</div>` : '') +
        `<table class="table table-sm aj-ma-tabla mb-1"><thead><tr><th>Jugada</th><th class="text-end">Partidas</th><th>Resultados</th><th class="text-end" title="Puntos que sacó el bando que mueve (ganar = 1, tablas = ½)">Puntos</th></tr></thead><tbody>${filas}</tbody></table>` +
        `<div class="text-muted">${ex.total.toLocaleString('es-CO')} partidas de maestros llegaron aquí. <i class="fas fa-star text-warning"></i> la que mejor resultado les da. Barra: <span class="aj-ma-ley w"></span> blancas ganan, <span class="aj-ma-ley d"></span> tablas, <span class="aj-ma-ley b"></span> negras ganan.</div>`;
}
const numJugada = fen => { const f = fen.split(' '); return `${f[5]}.${f[1] === 'b' ? '..' : ''}`; };

function miLado() {
    const p = an && an.propio && (R.jugadas || []).find(x => x.id === an.propio);
    return p ? p.lado : tablero.orient;
}

// Partidas parecidas: por el mismo camino (apertura) y por la posición (peones, reyes y material).
function pintarParecidas() {
    const caja = $('#aj-ma-parecidas');
    if (an.maestro) { caja.innerHTML = '<div class="text-muted">Está viendo una partida de la base. Vuelva a su partida para buscar las parecidas.</div>' + famosasHtml(); return; }
    if (an.parecidasHtml) { caja.innerHTML = an.parecidasHtml + famosasHtml(); return; }
    caja.innerHTML = (an.sans.length >= 8 ? `<button class="btn btn-sm btn-outline-primary mb-2" data-ma-buscar><i class="fas fa-magnifying-glass me-1"></i>Buscar partidas de maestros parecidas a esta</button>`
        : '<div class="text-muted mb-2">Cargue una de sus partidas (arriba) o juegue al menos 8 jugadas para buscar partidas de maestros parecidas.</div>') + famosasHtml();
}
var famosasLista = null;
function famosasHtml() {
    if (!famosasLista) { Maestros.clasicas().then(l => { famosasLista = l; if (enAnalisis && an) pintarParecidas(); }).catch(() => {}); return ''; }
    return `<div class="fw-semibold mt-2 mb-1"><i class="fas fa-landmark me-1 text-muted"></i>Partidas famosas comentadas</div><div class="d-flex flex-wrap gap-1">` +
        famosasLista.map(c => `<button class="btn btn-sm btn-outline-secondary py-0" data-ma-ver="c:${esc(c.id)}" data-ply="0" title="${esc(c.blancas)}${c.negras ? ' – ' + esc(c.negras) : ''}${c.ano ? ', ' + c.ano : ''}">${esc(c.nombre)}</button>`).join('') + '</div>';
}
async function partidaMaestro(id) {
    if (String(id).startsWith('c:')) {
        const c = (await Maestros.clasicas()).find(x => 'c:' + x.id === id);
        return c && Object.assign({}, c, {famosa: true, id});
    }
    return Maestros.partida(+id);
}
function tituloMaestro(pg) {
    return pg.famosa ? `<b>${esc(pg.nombre)}</b> · ${esc(pg.blancas)}${pg.negras ? ' – ' + esc(pg.negras) : ''}${pg.ano ? ', ' + pg.ano : ''}`
        : `<b>${esc(corto(pg.blancas))}</b> <span class="text-muted">${pg.tituloB ? pg.tituloB + ' ' : ''}${pg.eloB}</span> – <b>${esc(corto(pg.negras))}</b> <span class="text-muted">${pg.tituloN ? pg.tituloN + ' ' : ''}${pg.eloN}</span> · ${esc(pg.evento)}${pg.ano && !String(pg.evento).includes(pg.ano) ? ' ' + pg.ano : ''}`;
}
const siguieron = (pg, ply, n = 4) => pg.sans.slice(ply, ply + n).map((s, k) => (ply + k) % 2 === 0 || k === 0 ? numPly(ply + k + 1, s) : s).join(' ');

async function buscarParecidas() {
    const a = an, caja = $('#aj-ma-parecidas');
    caja.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Buscando entre las partidas de maestros…';
    let cam, pos;
    try { cam = await Maestros.porCamino(a.fens, a.sans); pos = await Maestros.porPosicion(a.fens, {sin: (cam.tops || []).slice(0, 3)}); }
    catch (e) { caja.innerHTML = `<span class="text-danger">${esc(e.message)}</span>`; return; }
    const lado = miLado(), partes = [];
    // 1) El camino: hasta dónde fue igual y dónde salió de la teoría.
    if (cam.nombre) partes.push(`<div class="fw-semibold"><i class="fas fa-book me-1 text-muted"></i>${esc(cam.nombre)}</div>`);
    const d = cam.profundidad;
    if (d >= 0) {
        const t = [];
        if (d > 0) t.push(`Su partida fue igual a partidas de maestros hasta <b>${numAn(d - 1)} ${esc(a.sans[d - 1])}</b>.`);
        if (cam.jugo && !cam.enLibro) {
            const top = cam.aqui.jugadas.slice(0, 3).map(j => `<b>${esc(j.san)}</b> (${j.n} partidas, ${j.puntos}% de puntos)`);
            t.push(`En <b>${numAn(d)} ${esc(cam.jugo)}</b> se salió de la teoría. Los maestros aquí juegan ${listaY(top)}.`);
            const m = cam.aqui.jugadas.find(j => j.mejor);
            if (m) t.push(`<i class="fas fa-star text-warning"></i> La que mejor les resulta: <b>${esc(m.san)}</b>.`);
        } else if (cam.jugo && cam.enLibro) t.push(`Después de <b>${numAn(d)} ${esc(cam.jugo)}</b> (${cam.enLibro.n} ${cam.enLibro.n === 1 ? 'partida' : 'partidas'} de maestros) la posición ya no se repite en la base.`);
        partes.push(`<div class="mb-1">${t.join(' ')} <button class="btn btn-link btn-sm p-0" data-ma-ir="${d}">Ver esa posición</button></div>`);
        const mismas = [];
        for (const id of cam.tops.slice(0, 3)) { const pg = await Maestros.partida(id).catch(() => null); if (pg) mismas.push(pg); }
        if (mismas.length) partes.push(`<div class="small text-muted mb-1">Partidas de maestros por el mismo camino:</div>` + mismas.map(pg =>
            `<div class="aj-ma-item">${tituloMaestro(pg)}<div>${RES_FRASE(pg)}. Desde aquí siguieron con ${esc(siguieron(pg, d))}.</div>` +
            `<button class="btn btn-sm btn-outline-primary py-0 mt-1" data-ma-ver="${pg.id}" data-ply="${d}"><i class="fas fa-eye me-1"></i>Ver la partida</button></div>`).join(''));
    }
    // 2) Posiciones parecidas, aunque se haya llegado por otro camino.
    if (pos.length) {
        partes.push(`<div class="fw-semibold mt-2"><i class="fas fa-chess-board me-1 text-muted"></i>Posiciones parecidas a la suya</div>`);
        for (const r of pos) {
            const pg = await partidaMaestro(r.id).catch(() => null);
            if (!pg) continue;
            const que = [r.detalle.peones === 0 ? 'los mismos peones' : r.detalle.peones <= 2 ? 'casi los mismos peones' : 'una estructura de peones parecida'];
            if (r.detalle.reyes) que.push('los reyes en los mismos lados');
            if (r.detalle.material) que.push('el mismo material');
            const suyo = pg.res === '1/2-1/2' ? '' : ((pg.res === '1-0') === (lado === 'w')) ? ' El bando que usted llevaba ganó: mire cómo lo hizo.' : ' Su bando perdió esa partida: vea qué evitar.';
            partes.push(`<div class="aj-ma-item${pg.famosa ? ' famosa' : ''}">${pg.famosa ? '<span class="badge text-bg-warning me-1">Famosa</span>' : ''}${tituloMaestro(pg)}` +
                `<div>Después de su <b>${numAn(r.uply - 1)} ${esc(a.sans[r.uply - 1])}</b> su posición se parece en un <b>${r.parecido}%</b> a la de esta partida en la jugada ${numPly(r.ply, pg.sans[r.ply - 1])}: ${listaY(que)}. ${RES_FRASE(pg)}.${suyo}` +
                `${pg.sans.length > r.ply ? ` Siguieron con ${esc(siguieron(pg, r.ply))}.` : ''}</div>` +
                `<button class="btn btn-sm btn-outline-secondary py-0 mt-1 me-1" data-ma-ir="${r.uply}">Mi posición</button><button class="btn btn-sm btn-outline-primary py-0 mt-1" data-ma-ver="${r.id}" data-ply="${r.ply}"><i class="fas fa-eye me-1"></i>Ver la partida</button></div>`);
        }
    } else partes.push('<div class="text-muted mt-2">No encontré posiciones de maestros parecidas a esta partida (más del 55 %).</div>');
    a.parecidasHtml = partes.join('');
    if (an === a && enAnalisis) pintarParecidas();
}

async function abrirMaestro(id, ply) {
    const pg = await partidaMaestro(id).catch(() => null);
    if (!pg) { estadoAn('No se pudo abrir esa partida.', 'danger'); return; }
    if (!an.maestro) maVolver = {an, sel: $('#aj-an-partida').value, orient: tablero.orient};
    gen++; if (motor) motor.parar();
    const vieja = an;
    anNueva(undefined, pg.sans, pg.famosa ? pg.nombre : `${corto(pg.blancas)} – ${corto(pg.negras)}`);
    an.maestro = pg;
    if (vieja && vieja.maestro && maVolver) { /* sigue la misma vuelta */ }
    $('#aj-an-partida').value = '';
    estadoAn('');
    irAn(ply || 0);
    $('#aj-maestros').scrollIntoView({block: 'nearest'});
}
function volverDeMaestro() {
    if (!maVolver) return;
    gen++; if (motor) motor.parar();
    an = maVolver.an; tablero.orient = maVolver.orient; $('#aj-an-partida').value = maVolver.sel; maVolver = null;
    pintarAn();
}
var maNotaDicha = '';
function pintarPartidaMaestro() {
    const caja = $('#aj-ma-partida'), pg = an && an.maestro;
    if (adv) { caja.innerHTML = panelAdivina(); return; }
    const jugar = `<button class="btn btn-sm btn-warning" data-adv="${pg ? 'esta' : 'azar'}"><i class="fas fa-brain me-1"></i>${pg ? 'Adivinar las jugadas de esta partida' : 'Juego: adivine la jugada del maestro'}</button>`;
    if (!pg) { caja.innerHTML = `<div class="d-flex flex-wrap align-items-center gap-2 mb-2">${jugar}<span class="small text-muted">Usted lleva al ganador de una partida de maestros y trata de adivinar cada jugada.${(progreso.juego.adivina || [0])[0] ? ` Su mejor resultado: ${progreso.juego.adivina[2]}%.` : ''}</span></div>`; return; }
    const nota = pg.famosa && pg.notas ? pg.notas[String(an.idx)] : '';
    const proxima = pg.famosa && pg.notas ? Object.keys(pg.notas).map(Number).sort((x, y) => x - y).find(k => k > an.idx) : null;
    caja.innerHTML = `<div class="aj-ma-viendo"><div class="d-flex gap-2 align-items-start"><div class="flex-grow-1"><div class="small text-muted">Partida de la base de maestros</div>${tituloMaestro(pg)} · ${RES_FRASE(pg)}.</div>` +
        (maVolver ? `<button class="btn btn-sm btn-primary text-nowrap" data-ma-volver><i class="fas fa-arrow-left me-1"></i>Volver a mi partida</button>` : '') + `</div>` +
        `<div class="mt-1">${jugar}</div>` +
        (pg.idea && an.idx === 0 ? `<div class="mt-1"><b>La idea:</b> ${esc(pg.idea)}</div>` : '') +
        (nota ? `<div class="aj-ma-nota mt-1"><i class="far fa-comment me-1"></i><b>${numPly(an.idx, pg.sans[an.idx - 1])}</b> ${esc(nota)}</div>` : '') +
        (!nota && proxima ? `<div class="small text-muted mt-1">Siguiente comentario en la jugada ${numPly(proxima, pg.sans[proxima - 1])} (avance con →).</div>` : '') + `</div>`;
    if (nota && Voz.ajustes.activa && maNotaDicha !== pg.id + ':' + an.idx) { maNotaDicha = pg.id + ':' + an.idx; Voz.decir(nota, {espanol: true, cola: true}); }
}
$('#aj-maestros').addEventListener('click', e => {
    const t = e.target.closest('[data-ma-jugar],[data-ma-buscar],[data-ma-ver],[data-ma-ir],[data-ma-volver],[data-adv]');
    if (!t || !an) return;
    if (t.dataset.adv) { const v = t.dataset.adv; if (v === 'esta') empezarAdivina(an.maestro); else if (v === 'azar') empezarAdivina(null); else if (v === 'fin') terminarAdivina(true); else if (v === 'salir') terminarAdivina(false); return; }
    if (adv) return;
    if (t.dataset.maJugar) { try { tablero.alMover(t.dataset.maJugar); } catch (err) { /* jugada que ya no sirve */ } }
    else if (t.hasAttribute('data-ma-buscar')) buscarParecidas();
    else if (t.dataset.maVer) abrirMaestro(t.dataset.maVer, +t.dataset.ply || 0);
    else if (t.dataset.maIr) irAn(+t.dataset.maIr);
    else if (t.hasAttribute('data-ma-volver')) volverDeMaestro();
});


// --- Adivine la jugada del maestro: usted lleva al ganador; 3 puntos si juega lo mismo, 2 o 1 si su jugada es casi igual de buena.
var adv = null;
const valorMov = r => r ? Math.max(-2000, Math.min(2000, -r.cp)) : 0;    // valor para el que acaba de mover
async function empezarAdivina(pg) {
    if (!pg) {
        $('#aj-ma-partida').innerHTML = '<div class="small mb-2"><i class="fas fa-spinner fa-spin me-1"></i>Buscando una partida de maestros…</div>';
        pg = await Maestros.azar().catch(() => null);
        if (!pg) { $('#aj-ma-partida').innerHTML = '<div class="small text-danger mb-2">No se pudo abrir la base de maestros.</div>'; return; }
    }
    if (!an.maestro && !maVolver) maVolver = {an, sel: $('#aj-an-partida').value, orient: tablero.orient};
    anNueva(undefined, pg.sans, pg.famosa ? pg.nombre : `${corto(pg.blancas)} – ${corto(pg.negras)}`);
    an.maestro = pg;
    const lado = pg.res === '0-1' ? 'b' : 'w';
    let k = 10; while (k < an.sans.length && turnoB(an.fens[k]) !== (lado === 'w')) k++;
    if (k >= an.sans.length - 2) k = lado === 'w' ? 0 : 1;
    adv = {pg, lado, desde: k, puntos: 0, n: 0, iguales: 0, ultimo: '', ocupado: false};
    raiz.classList.add('aj-adivinando');
    tablero.orient = lado; $('#aj-an-partida').value = ''; estadoAn('');
    irAn(k, true);
    $('#aj-maestros').scrollIntoView({block: 'nearest'});
}
function panelAdivina() {
    const a = adv, pg = a.pg, pct = a.n ? Math.round(100 * a.puntos / (3 * a.n)) : 0;
    const quien = a.lado === 'w' ? pg.blancas : pg.negras;
    return `<div class="aj-adv"><div class="d-flex gap-2 align-items-start"><div class="flex-grow-1"><div class="small text-muted">Adivine la jugada del maestro</div>${tituloMaestro(pg)}</div>
        <button class="btn btn-sm btn-outline-secondary text-nowrap" data-adv="fin" title="Terminar y ver el resultado">Terminar</button></div>
      <div class="mt-1">Usted lleva las <b>${a.lado === 'w' ? 'blancas' : 'negras'}</b> de <b>${esc(pg.famosa ? quien : corto(quien))}</b>, que ganó esta partida. ${a.ocupado ? '' : '<b>¿Qué jugaría usted aquí?</b> Mueva en el tablero.'}</div>
      <div class="aj-adv-marcador"><span><b>${a.puntos}</b> puntos de ${3 * a.n}</span><span>${pct}%</span><span>Iguales al maestro: <b>${a.iguales}</b> de ${a.n}</span></div>
      ${a.ultimo ? `<div class="aj-adv-ultimo">${a.ultimo}</div>` : ''}
      <div class="small text-muted mt-1">3 puntos si juega lo mismo que el maestro; 2 si la computadora ve su jugada casi igual de buena (menos de 0.3 de diferencia); 1 si pierde menos de 0.8.</div></div>`;
}
async function intentoAdivina(mov) {
    const a = adv;
    if (a.ocupado || an.idx >= an.sans.length) return;
    const k = an.idx, fen = an.fens[k], maestro = an.sans[k];
    let r; try { r = new Chess(fen).move(mov); } catch (e) { return; }
    a.ocupado = true;
    tablero.ch = new Chess(fen); tablero.ch.move(r.san); tablero.ultima = {from: r.from, to: r.to}; tablero.pintar();
    Sonidos.jugada(r, tablero.ch);
    const num = numAn(k);
    let pts, txt;
    if (r.san === maestro) { pts = 3; txt = `<i class="fas fa-star text-warning me-1"></i>¡Igual que el maestro! <b>${num} ${esc(r.san)}</b> · +3`; a.iguales++; }
    else {
        $('#aj-ma-partida').innerHTML = panelAdivina() ;
        estadoAn('<i class="fas fa-spinner fa-spin me-1"></i>La computadora compara su jugada con la del maestro…');
        const opc = {profundidad: 12, ms: 700};
        const [ru, rm] = [await motorAn().analizar(tablero.ch.fen(), opc).catch(() => null), await motorAn().analizar(an.fens[k + 1], opc).catch(() => null)];
        if (adv !== a) return;
        estadoAn('');
        const dif = ru && rm ? valorMov(rm) - valorMov(ru) : 999;
        pts = dif <= 30 ? 2 : dif <= 80 ? 1 : 0;
        txt = `Usted: <b>${num} ${esc(r.san)}</b> · El maestro: <b>${num} ${esc(maestro)}</b> · ${pts ? '+' + pts : '0 puntos'}` +
            `<div class="small text-muted">${dif < -30 ? '¡La computadora prefiere la suya!' : pts === 2 ? 'Casi igual de buena.' : pts === 1 ? 'Un poco peor que la del maestro.' : ru && rm ? `La del maestro era mejor por ${(dif / 100).toFixed(1)}.` : ''}</div>`;
    }
    a.puntos += pts; a.n++; a.ultimo = txt;
    if (r.san !== maestro) Voz.decir(`El maestro jugó ${jugadaEnPalabras(maestro)}`, {cola: true});
    // Se juega la del maestro y después la respuesta del rival.
    despues(r.san === maestro ? 300 : 1100, () => {
        if (adv !== a) return;
        irAn(k + 1, true);
        if (r.san !== maestro) { tablero.flechas = [[r.from, r.to]]; tablero.pintar(); }
        if (k + 1 >= an.sans.length) { terminarAdivina(true); return; }
        despues(900, () => {
            if (adv !== a) return;
            irAn(k + 2, true);
            a.ocupado = false;
            if (k + 2 >= an.sans.length) { terminarAdivina(true); return; }
            pintarPartidaMaestro();
        });
    });
}
function terminarAdivina(conResultado) {
    const a = adv;
    if (!a) return;
    adv = null; raiz.classList.remove('aj-adivinando');
    if (conResultado && a.n) {
        const pct = Math.round(100 * a.puntos / (3 * a.n));
        const x = progreso.juego.adivina = progreso.juego.adivina || [0, 0, 0];
        x[0]++; x[1] += a.iguales; if (a.n >= 10 && pct > x[2]) x[2] = pct;
        anotar('a'); guardar(); revisarLogros();
        estadoAn(`<i class="fas fa-brain me-1"></i>Terminó: <b>${a.puntos}</b> puntos de ${3 * a.n} (${pct}%), ${a.iguales} jugadas iguales al maestro.` +
            `${pct >= 70 ? ' ¡Piensa como un maestro!' : pct >= 50 ? ' Muy bien.' : ' Siga practicando: mire qué planes tenía el maestro.'}${a.n < 10 ? ' (Para contar como récord hacen falta 10 jugadas o más.)' : ''}`);
    }
    pintarAn();
}

// --- Jugadas brillantes: la mejor jugada que además entrega material -----------------------------------------------------
const brillos = new Map(), celebradas = new Set();
function brilloAn(j) {
    const c = an.clases[j], e0 = an.evals[j], e1 = an.evals[j + 1];
    if (!c || !e0 || !e1 || !['mejor', 'excelente'].includes(c.clase)) return null;
    const k = an.fens[j] + an.ucis[j];
    if (!brillos.has(k)) brillos.set(k, esBrillante(an.fens[j], an.ucis[j], e0.cp, -e1.cp));
    return brillos.get(k);
}
function celebrar() {
    if (!estilo.celebrar) return;
    const t = $('#aj-tablero');
    Sonidos.tocar('logro');
    t.classList.remove('aj-brilla'); void t.offsetWidth; t.classList.add('aj-brilla');
    setTimeout(() => t.classList.remove('aj-brilla'), 1800);
}

// --- Gráfica de la partida y momentos clave --------------------------------------------------------------------------
function momentosClave() {
    const m = [];
    for (let j = 0; j < an.sans.length; j++) {
        const e0 = an.evals[j], e1 = an.evals[j + 1];
        if (!e0 || !e1) continue;
        const caida = Math.round(ganar(e0.cp) - ganar(-e1.cp));
        if (caida >= 10) m.push({j, caida});
    }
    const p = an.propio && (R.jugadas || []).find(x => x.id === an.propio);
    let l = m;
    if (p) { const mias = m.filter(x => turnoB(an.fens[x.j]) === (p.lado === 'w')); if (mias.length) l = mias; }
    return l.sort((a, b) => b.caida - a.caida).slice(0, 3).sort((a, b) => a.j - b.j);
}
function graficaHtml() {
    const n = an.sans.length;
    if (n < 4) return '';
    const pts = [];
    for (let k = 0; k <= n; k++) { const e = an.evals[k]; if (e) pts.push([k, ganar(cpBlancas(e, turnoB(an.fens[k])))]); }
    if (pts.length < n * 0.6) return '';
    const X = k => (k / n * 100).toFixed(2), Y = w => (40 - w * 0.4).toFixed(2), wDe = new Map(pts);
    const linea = pts.map(([k, w]) => `${X(k)},${Y(w)}`).join(' ');
    const puntos = an.clases.map((c, j) => {
        if (!c || !wDe.has(j + 1)) return '';
        const prev = j > 0 ? an.clases[j - 1] : null, e0 = an.evals[j];
        const tuvo = prev && e0 && ['error', 'grave'].includes(prev.clase) && ganar(e0.cp) >= 65;
        const b = brilloAn(j), col = b ? '#0891b2' : tuvo && c.clase === 'mejor' ? '#2563eb' : tuvo && ['imprecision', 'error', 'grave'].includes(c.clase) ? '#e11d48' : ['error', 'grave'].includes(c.clase) ? CLASES[c.clase].color : '';
        return col ? `<line x1="${X(j + 1)}" x2="${X(j + 1)}" y1="${Y(wDe.get(j + 1))}" y2="${(+Y(wDe.get(j + 1)) + 0.01).toFixed(2)}" stroke="${col}" stroke-width="8" stroke-linecap="round" vector-effect="non-scaling-stroke"/>` : '';
    }).join('');
    const mom = momentosClave();
    const completa = an.clases.filter(Boolean).length === n;
    return `<div class="aj-graf" title="Toque la gráfica para ir a esa jugada. Arriba: mejor para las blancas.">
        <svg viewBox="0 0 100 40" preserveAspectRatio="none" data-graf>
          <rect x="0" y="0" width="100" height="40" fill="#334155"/>
          <polygon points="${X(pts[0][0])},40 ${linea} ${X(pts[pts.length - 1][0])},40" fill="#f8fafc"/>
          <line x1="0" x2="100" y1="20" y2="20" stroke="#94a3b8" stroke-width="1" stroke-dasharray="3 3" vector-effect="non-scaling-stroke"/>
          <line x1="${X(an.idx)}" x2="${X(an.idx)}" y1="0" y2="40" stroke="#2563eb" stroke-width="2" vector-effect="non-scaling-stroke"/>
          ${puntos}</svg></div>
      ${mom.length ? `<div class="aj-momentos"><span class="small fw-semibold"><i class="fas fa-bolt text-warning me-1"></i>Momentos clave:</span>
        ${mom.map(x => `<button class="btn btn-sm btn-outline-danger py-0" data-momento="${x.j}" title="Aquí se perdió el ${x.caida}% de las chances">${numAn(x.j)} ${esc(an.sans[x.j])} <small>−${x.caida}%</small></button>`).join('')}
        ${completa ? '<button class="btn btn-sm btn-warning py-0" data-guia="empezar"><i class="fas fa-chalkboard-user me-1"></i>Repaso guiado</button>' : ''}
        ${completa ? '<button class="btn btn-sm btn-outline-secondary py-0" data-tarjeta><i class="far fa-image me-1"></i>Tarjeta</button>' : ''}</div>`
        : completa ? `<div class="aj-momentos"><span class="small text-muted">Sin momentos clave: nadie perdió mucho de golpe.</span> <button class="btn btn-sm btn-outline-secondary py-0" data-tarjeta><i class="far fa-image me-1"></i>Tarjeta</button></div>` : ''}`;
}
$('#aj-an-grafica').addEventListener('click', e => {
    if (!an) return;
    const svg = e.target.closest('[data-graf]');
    if (svg && !adv && !guia) { const r = svg.getBoundingClientRect(); irAn(Math.round((e.clientX - r.left) / r.width * an.sans.length)); return; }
    const b = e.target.closest('[data-momento],[data-guia],[data-tarjeta]');
    if (!b || adv) return;
    if (b.dataset.momento !== undefined && !guia) irAn(+b.dataset.momento + 1);
    else if (b.dataset.guia === 'empezar') empezarGuia();
    else if (b.hasAttribute('data-tarjeta')) tarjetaPartida();
});

// --- Repaso guiado: en cada momento clave primero piensa usted, después el entrenador explica ---------------------------
var guia = null;
function empezarGuia() {
    const l = momentosClave();
    if (!l.length) { estadoAn('En esta partida no hubo momentos clave (nadie perdió mucho de golpe).'); return; }
    guia = {l, i: 0, bien: 0, orient: tablero.orient};
    pasoGuia();
}
function pasoGuia() {
    const g = guia, {j} = g.l[g.i];
    g.fase = 'pensar';
    raiz.classList.add('aj-guia-pensar');
    irAn(j, true);
    tablero.orient = turnoB(an.fens[j]) ? 'w' : 'b'; tablero.flechas = []; tablero.pintar();
    const quien = turnoB(an.fens[j]) ? 'blancas' : 'negras';
    estadoAn(`<div class="aj-guia"><div><b>Momento ${g.i + 1} de ${g.l.length}</b> · Juegan las <b>${quien}</b>. Aquí la partida cambió. <b>¿Qué jugaría usted?</b> Mueva en el tablero.</div>
        <div class="d-flex gap-2 mt-1"><button class="btn btn-sm btn-outline-secondary py-0" data-guia="ver">Mostrar la respuesta</button><button class="btn btn-sm btn-link py-0" data-guia="salir">Terminar</button></div></div>`);
    Voz.decir(`Momento ${g.i + 1}. Juegan las ${quien}. ¿Qué jugaría usted aquí?`, {espanol: true});
}
async function intentoGuia(mov) {
    const g = guia;
    if (g.fase !== 'pensar') return;
    const {j} = g.l[g.i], fen = an.fens[j], e0 = an.evals[j];
    let r; try { r = new Chess(fen).move(mov); } catch (e) { return; }
    const uci = r.from + r.to + (r.promotion || '');
    g.fase = 'calc';
    tablero.ch = new Chess(fen); tablero.ch.move(r.san); tablero.ultima = {from: r.from, to: r.to}; tablero.pintar();
    Sonidos.jugada(r, tablero.ch);
    let ok, txt;
    if (uci === e0.mejor) { ok = true; txt = `¡Exacto! ${r.san} es la jugada de la computadora.`; }
    else if (uci === an.ucis[j]) { ok = false; txt = `${r.san} es lo que se jugó en la partida: justo lo que salió mal.`; }
    else {
        estadoAn('<i class="fas fa-spinner fa-spin me-1"></i>Revisando su jugada…');
        const r2 = await motorAn().analizar(tablero.ch.fen(), {profundidad: 12, ms: 700}).catch(() => null);
        if (guia !== g) return;
        const perd = r2 ? e0.cp + r2.cp : 999;
        ok = perd <= 40;
        txt = ok ? `Muy bien: ${r.san} también es buena.` : `${r.san} no es la mejor (pierde ${(Math.min(perd, 999) / 100).toFixed(1)}).`;
    }
    if (ok) { g.bien++; Sonidos.tocar('bien'); } else Sonidos.tocar('imprecision');
    setTimeout(() => { if (guia === g) verGuia(txt); }, 700);
}
function verGuia(txt) {
    const g = guia, {j} = g.l[g.i];
    g.fase = 'ver';
    raiz.classList.remove('aj-guia-pensar');
    irAn(j + 1, true);
    const mejor = movDe(an.fens[j], an.evals[j].mejor), ultimo = g.i + 1 >= g.l.length;
    estadoAn(`<div class="aj-guia">${txt ? `<b>${esc(txt)}</b> ` : ''}${mejor ? `La mejor era <b>${esc(mejor.san)}</b> (la flecha). ` : ''}Abajo está por qué.
        <div class="d-flex gap-2 mt-1"><button class="btn btn-sm btn-primary py-0" data-guia="${ultimo ? 'fin' : 'sig'}">${ultimo ? 'Ver el resultado' : 'Siguiente momento'}</button><button class="btn btn-sm btn-link py-0" data-guia="salir">Terminar</button></div></div>`);
    Voz.decir((txt ? txt + '. ' : '') + $('#aj-an-explica').textContent, {espanol: true});
}
function terminarGuia(conResultado) {
    const g = guia;
    if (!g) return;
    guia = null; raiz.classList.remove('aj-guia-pensar');
    if (conResultado) {
        estadoAn(`<i class="fas fa-chalkboard-user me-1"></i>Repaso terminado: encontró <b>${g.bien} de ${g.l.length}</b> momentos clave. ${g.bien === g.l.length ? '¡Perfecto!' : 'Repáselos en unos días: en «Ejercicios» quedaron sus errores.'}`);
        if (g.bien === g.l.length) celebrar();
        anotar('a'); guardar(); revisarLogros();
    } else estadoAn('');
    pintarAn();
}
$('#aj-an-estado').addEventListener('click', e => {
    const b = e.target.closest('[data-guia]');
    if (!b || !guia) return;
    const v = b.dataset.guia;
    if (v === 'ver' && guia.fase === 'pensar') verGuia('');
    else if (v === 'sig') { guia.i++; pasoGuia(); }
    else if (v === 'fin') terminarGuia(true);
    else if (v === 'salir') terminarGuia(false);
});

// --- Tarjeta de la partida (imagen para guardar o compartir) ------------------------------------------------------------
function tarjetaPartida() {
    const W = 1080, H = 1350, cv = document.createElement('canvas');
    cv.width = W; cv.height = H;
    const g = cv.getContext('2d'), fuente = 'system-ui, -apple-system, "Segoe UI", Roboto, sans-serif';
    const fondo = g.createLinearGradient(0, 0, 0, H); fondo.addColorStop(0, '#0f172a'); fondo.addColorStop(1, '#1e3a5f');
    g.fillStyle = fondo; g.fillRect(0, 0, W, H);
    const p = an.propio && (R.jugadas || []).find(x => x.id === an.propio);
    const texto = (t, x, y, tam, col = '#f8fafc', peso = '600', al = 'left') => { g.font = `${peso} ${tam}px ${fuente}`; g.fillStyle = col; g.textAlign = al; g.fillText(t, x, y); };
    texto('♞ Entrenador de ajedrez', 60, 80, 30, '#93c5fd');
    texto(String(an.titulo || 'Mi partida').slice(0, 46), 60, 140, 46, '#ffffff', '700');
    if (p) texto(`${p.fecha || ''}${p.resultado ? ' · ' + ({gane: 'Victoria', perdi: 'Derrota', tablas: 'Tablas'}[p.resultado] || '') : ''}${p.ritmo ? ' · ' + p.ritmo : ''}`, 60, 186, 28, '#cbd5e1', '500');
    // Precisión de cada bando
    const lados = {w: [], b: []};
    an.clases.forEach((c, j) => c && lados[turnoB(an.fens[j]) ? 'w' : 'b'].push(c));
    const prec = l => lados[l].length ? Math.round(lados[l].reduce((s, c) => s + precision(c.perdida), 0) / lados[l].length) : '—';
    texto(`Blancas ${prec('w')}%`, 60, 250, 34, '#ffffff', '700'); texto(`Negras ${prec('b')}%`, W - 60, 250, 34, '#ffffff', '700', 'right');
    texto('precisión', W / 2, 250, 26, '#94a3b8', '500', 'center');
    // Tablero: la jugada brillante, o el momento clave, o la posición final
    let jb = -1;
    an.clases.forEach((c, j) => { if (jb < 0 && brilloAn(j)) jb = j; });
    const mom = momentosClave()[0];
    const idx = jb >= 0 ? jb + 1 : mom ? mom.j + 1 : an.sans.length;
    const ch = new Chess(an.fens[idx]), B = 640, x0 = (W - B) / 2, y0 = 300, c = B / 8;
    const [, claro, oscuro] = COLORES[estilo.casillas] || COLORES.verde;
    const orient = p ? p.lado : 'w';
    for (let i = 0; i < 8; i++) for (let k = 0; k < 8; k++) {
        const f = orient === 'w' ? 7 - i : i, col = orient === 'w' ? k : 7 - k, sq = 'abcdefgh'[col] + (f + 1);
        g.fillStyle = (col + f) % 2 === 1 ? claro : oscuro; g.fillRect(x0 + k * c, y0 + i * c, c, c);
        if (idx > 0 && (an.ucis[idx - 1].slice(0, 2) === sq || an.ucis[idx - 1].slice(2, 4) === sq)) { g.fillStyle = 'rgba(250,204,21,.45)'; g.fillRect(x0 + k * c, y0 + i * c, c, c); }
        const pz = ch.get(sq);
        if (!pz) continue;
        g.save(); g.translate(x0 + k * c, y0 + i * c); g.scale(c / 100, c / 100);
        g.lineJoin = 'round';
        for (const d of FORMAS[pz.type]) { const path = new Path2D(d); g.fillStyle = pz.color === 'w' ? '#ffffff' : '#1f2937'; g.fill(path); g.lineWidth = 3.5; g.strokeStyle = pz.color === 'w' ? '#1f2937' : '#0b1220'; g.stroke(path); }
        if (DETALLE[pz.type]) { const path = new Path2D(DETALLE[pz.type]); g.lineWidth = 3; g.strokeStyle = pz.color === 'w' ? '#1f2937' : '#e2e8f0'; g.stroke(path); }
        g.restore();
    }
    let y = y0 + B + 60;
    if (jb >= 0) { texto(`💎 Jugada brillante: ${numAn(jb)} ${an.sans[jb]}!!`, W / 2, y, 40, '#67e8f9', '800', 'center'); y += 54; }
    else if (mom) { texto(`Momento clave: ${numAn(mom.j)} ${an.sans[mom.j]} (−${mom.caida}% de chances)`, W / 2, y, 32, '#fca5a5', '700', 'center'); y += 50; }
    // Gráfica de la evaluación
    const gx = 60, gw = W - 120, gy = y + 10, gh = 150, n = an.sans.length;
    g.fillStyle = '#334155'; g.fillRect(gx, gy, gw, gh);
    g.beginPath(); g.moveTo(gx, gy + gh);
    for (let k = 0; k <= n; k++) { const e = an.evals[k]; if (!e) continue; g.lineTo(gx + gw * k / n, gy + gh - gh * ganar(cpBlancas(e, turnoB(an.fens[k]))) / 100); }
    g.lineTo(gx + gw, gy + gh); g.closePath(); g.fillStyle = '#f8fafc'; g.fill();
    const cuenta = (l, k) => lados[l].filter(x => x.clase === k).length;
    texto(`Errores: blancas ${cuenta('w', 'error') + cuenta('w', 'grave')} · negras ${cuenta('b', 'error') + cuenta('b', 'grave')} · ${Math.ceil(n / 2)} jugadas`, W / 2, gy + gh + 50, 28, '#e2e8f0', '500', 'center');
    texto('mcolegio.com.co', W / 2, H - 40, 26, '#64748b', '600', 'center');
    const a = document.createElement('a');
    a.href = cv.toDataURL('image/png'); a.download = 'tarjeta-partida.png';
    document.body.appendChild(a); a.click(); a.remove();
    estadoAn('<i class="far fa-image me-1"></i>Tarjeta descargada: <b>tarjeta-partida.png</b>.');
}

// --- Mapa sobre el tablero: quién controla cada casilla, piezas sin defensa y puestos fuertes ----------------------------
try { verMapa = localStorage.getItem('aj-mapa') === '1'; } catch (_) {}
function ponerMapa(si) {
    verMapa = si;
    $('#aj-mapa').classList.toggle('active', si); $('#aj-mapa').setAttribute('aria-pressed', si ? 'true' : 'false');
    $('#aj-mapa-ley').classList.toggle('d-none', !si);
    try { localStorage.setItem('aj-mapa', si ? '1' : '0'); } catch (_) {}
    tablero.pintar();
    if (opcAbierto()) pintarEstilo();
}
$('#aj-mapa').addEventListener('click', () => ponerMapa(!verMapa));
ponerMapa(verMapa);

// En «Aprender» de una apertura: qué juegan los maestros en cada posición de la línea.
async function pintarApMaestros(fen, sig) {
    const caja = $('#aj-ap-maestros');
    if (!Maestros.hay() || modo !== 'ver') { caja.innerHTML = ''; return; }
    let ex;
    try { ex = await Maestros.explorar(fen); } catch (e) { caja.innerHTML = ''; return; }
    if (tablero.ch.fen() !== fen) return;
    if (!ex.total) { caja.innerHTML = '<div class="aj-ap-ma"><i class="fas fa-crown text-warning me-1"></i><span class="text-muted">Los maestros de la base no llegaron a esta posición.</span></div>'; return; }
    const num = numJugada(fen), linea = sig && ex.jugadas.find(j => j.san === sig), mejor = ex.jugadas.find(j => j.mejor);
    let aviso = '';
    if (sig && !linea) aviso = `La línea sigue con <b>${num}${esc(sig)}</b>, que los maestros de la base no juegan aquí.`;
    else if (linea && mejor && mejor !== linea && mejor.puntos - linea.puntos >= 8 && mejor.n >= 15) aviso = `Opción mejor según los maestros: <b>${num}${esc(mejor.san)}</b> saca ${mejor.puntos}% de los puntos; la de la línea, ${linea.puntos}%.`;
    caja.innerHTML = `<div class="aj-ap-ma"><i class="fas fa-crown text-warning me-1"></i><b>Maestros aquí</b> (${ex.total.toLocaleString('es-CO')} partidas)${ex.nombre ? ` · ${esc(ex.nombre)}` : ''}: ` +
        ex.jugadas.slice(0, 4).map(j => `<span class="${j.san === sig ? 'aj-ma-suya' : ''}">${esc(j.san)} ${j.pct}%${j.mejor ? ' <i class="fas fa-star text-warning"></i>' : ''}</span>`).join(' · ') +
        (aviso ? `<div class="mt-1 aj-ma-aviso">${aviso}</div>` : '') + '</div>';
}

// --- Lupa: achicar o agrandar el tablero (en el iPad, para que quepa todo en pantalla completa) ------------------------
const ZOOMS = [0.6, 0.7, 0.8, 0.9, 1, 1.1, 1.2, 1.3];
var zoomTab = 1;
try { const z = parseFloat(localStorage.getItem('aj-zoom')); if (ZOOMS.includes(z)) zoomTab = z; } catch (_) {}
function ponerZoom(z) {
    zoomTab = z;
    raiz.style.setProperty('--aj-zoom', z);
    $('#aj-zoom-txt').textContent = Math.round(z * 100) + '%';
    $('#aj-zoom-menos').disabled = z <= ZOOMS[0]; $('#aj-zoom-mas').disabled = z >= ZOOMS[ZOOMS.length - 1];
    try { localStorage.setItem('aj-zoom', String(z)); } catch (_) {}
    tablero.pintar();
    if (opcAbierto()) pintarEstilo();
}
$('#aj-zoom-menos').addEventListener('click', () => ponerZoom(ZOOMS[Math.max(0, ZOOMS.indexOf(zoomTab) - 1)]));
$('#aj-zoom-mas').addEventListener('click', () => ponerZoom(ZOOMS[Math.min(ZOOMS.length - 1, ZOOMS.indexOf(zoomTab) + 1)]));
$('#aj-zoom-txt').addEventListener('click', () => ponerZoom(1));
ponerZoom(zoomTab);

// --- Pantalla completa ------------------------------------------------------------------------------------------------
function ponerCompleta(si) {
    raiz.classList.toggle('completa', si);
    document.body.classList.toggle('aj-sin-scroll', si);
    const b = $('#aj-completa');
    b.querySelector('i').className = si ? 'fas fa-compress me-1' : 'fas fa-expand me-1';
    b.querySelector('span').textContent = si ? 'Salir de pantalla completa' : 'Pantalla completa';
    tablero.pintar();
}
$('#aj-completa').addEventListener('click', () => {
    if (raiz.classList.contains('completa')) {
        if (enCompleta()) (document.exitFullscreen || document.webkitExitFullscreen).call(document)?.catch?.(() => {});
        ponerCompleta(false); return;
    }
    ponerCompleta(true);
    // Safari del iPad usa el nombre con «webkit». Si el navegador no deja (iPhone), igual queda ocupando toda la ventana.
    try { const p = (raiz.requestFullscreen || raiz.webkitRequestFullscreen)?.call(raiz); p?.catch?.(() => {}); } catch (_) {}
});
const enCompleta = () => document.fullscreenElement || document.webkitFullscreenElement;
['fullscreenchange', 'webkitfullscreenchange'].forEach(ev => document.addEventListener(ev, () => { if (!enCompleta() && raiz.classList.contains('completa')) ponerCompleta(false); }));
document.addEventListener('keydown', e => { if (e.key === 'Escape' && raiz.classList.contains('completa') && !enCompleta()) ponerCompleta(false); });
// iPad con lápiz: que pellizcar o tocar dos veces no haga zoom dentro del entrenador.
['gesturestart', 'gesturechange'].forEach(ev => raiz.addEventListener(ev, e => e.preventDefault(), {passive: false}));
raiz.addEventListener('dblclick', e => { if (!e.target.closest('input,textarea,select')) e.preventDefault(); });

// --- Partidas jugadas y errores para repasar ----------------------------------------------------------------------
var JUGADAS_ORIGEN = ['mcolegio', 'chesscom', 'lichess'];
var MAX_ERRORES = 200;
const OPC_LOTE = {profundidad: 10, ms: 250}, OPC_AVISO = {profundidad: 11, ms: 500};
const motorAn = () => { if (!motor) motor = new Motor(raiz.dataset.motor, raiz.dataset.motorWasm); return motor; };
const RES_TXT = {gane: 'Ganó', perdi: 'Perdió', tablas: 'Tablas'};
const RITMO_ES = {bullet: 'bala', blitz: 'blitz', rapid: 'rápida', daily: 'diaria', classical: 'clásica', correspondence: 'por correspondencia', ultraBullet: 'ultrabala'};

// Guarda lo que dejó el análisis de una partida propia: precisión, errores y los ejercicios «Mis errores para repasar».
const LETRA_CLASE = {mejor: 'm', unica: 'u', excelente: 'e', buena: 'b', imprecision: 'i', error: 'o', grave: 'g'};
function registrarAnalisis(p, res) {
    const mias = res.clases.map((c, j) => ({c, j})).filter(x => turnoB(res.fens[x.j]) === (p.lado === 'w'));
    if (!mias.length) return 0;
    p.precision = Math.round(mias.reduce((s, x) => s + precision(x.c.perdida), 0) / mias.length * 10) / 10;
    anotar('a');
    p.errores = ['imprecision', 'error', 'grave'].map(k => mias.filter(x => x.c.clase === k).length);
    p.clases = res.clases.map(c => c ? LETRA_CLASE[c.clase] || '.' : '.').join('');
    // De dónde vienen sus errores (táctica, centro, movilidad, rey…): una letra por cada imprecisión o error suyo.
    const porques = {};
    p.motivos = mias.filter(x => ['imprecision', 'error', 'grave'].includes(x.c.clase) && res.evals[x.j].mejor).map(({j}) => {
        const e1 = res.evals[j + 1], resp = movDe(res.fens[j + 1], e1.mejor);
        const pq = porQue(res.fens[j], res.ucis[j], res.evals[j].mejor, {tactico: !!(e1.mate > 0 || (resp && resp.captured && resp.captured !== 'p'))});
        porques[j] = pq;
        return pq.letra;
    }).join('').slice(0, 400);
    p.brillantes = mias.filter(({c, j}) => ['mejor', 'excelente'].includes(c.clase) && res.evals[j] && res.evals[j + 1] && esBrillante(res.fens[j], res.ucis[j], res.evals[j].cp, -res.evals[j + 1].cp)).length;
    let nuevos = 0;
    for (const {c, j} of mias) {
        if (c.clase !== 'error' && c.clase !== 'grave') continue;
        const fen = res.fens[j], e0 = res.evals[j], e1 = res.evals[j + 1];
        if (!e0.mejor || progreso.propios.some(x => x.tema === 'errores' && x.de === p.id && x.fen === fen)) continue;
        // La solución: la mejor jugada (y si había mate, la línea hasta el mate).
        const ch = new Chess(fen), sol = [];
        const pv = e0.mate > 0 ? e0.pv.slice(0, 2 * e0.mate - 1) : [e0.mejor];
        for (const u of pv) { let r; try { r = ch.move({from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4]}); } catch (e) { break; } sol.push(r.san); }
        if (!sol.length || sol.length % 2 === 0) sol.splice(1);
        const resp = movDe(res.fens[j + 1], e1.mejor);
        const f = fen.split(' ');
        progreso.propios.push({id: idNuevo(), tipo: 'ejercicio', tema: 'errores', de: p.id, fen, sol, mate: e0.mate > 0,
            titulo: `${f[5]}.${f[1] === 'b' ? '..' : ''} ${p.rival ? 'vs ' + p.rival : p.titulo}`.slice(0, 80),
            nota: `En la partida jugó ${res.sans[j]} (${CLASES[c.clase].nombre.toLowerCase()})${resp ? ' y el rival tenía ' + resp.san : ''}.${porques[j] && porques[j].frases.length ? ' ' + porques[j].frases[0] : ''}`.slice(0, 300),
            lado: f[1], jugadas: [], fecha: p.fecha || HOY, ...(porques[j] ? {motivo: porques[j].letra} : {})});
        nuevos++;
    }
    // Solo los más recientes, para no llenarse
    const errores = progreso.propios.filter(x => x.tema === 'errores');
    if (errores.length > MAX_ERRORES) { const fuera = new Set(errores.slice(0, errores.length - MAX_ERRORES)); progreso.propios = progreso.propios.filter(x => !fuera.has(x)); }
    return nuevos;
}

// Analizar todas las partidas jugadas que falten (en el navegador, una tras otra).
var lote = null;
$('#aj-lote').addEventListener('click', async () => {
    const b = $('#aj-lote'), est = $('#aj-lote-estado');
    if (lote) { lote.sigue = false; return; }
    const pendientes = progreso.propios.filter(p => p.tipo === 'partida' && JUGADAS_ORIGEN.includes(p.origen) && (p.precision === undefined || (p.relojes && !p.clases) || p.motivos === undefined) && p.jugadas.length >= 4);
    if (!pendientes.length) { est.innerHTML = 'Todas sus partidas jugadas ya están analizadas. Traiga más de Chess.com o juegue contra la computadora.'; return; }
    lote = {sigue: true};
    b.innerHTML = '<i class="fas fa-stop me-1"></i>Detener';
    let errores = 0, hechas = 0, fallo = '';
    try {
        for (const [i, p] of pendientes.entries()) {
            if (!lote.sigue) break;
            const res = await analizarLinea(motorAn(), Chess, p.fen, p.jugadas.map(x => x[0]), OPC_LOTE,
                (k, n) => { est.innerHTML = `<i class="fas fa-spinner fa-spin me-1"></i>Partida ${i + 1} de ${pendientes.length} (${esc(p.titulo)}): jugada ${Math.min(k, n - 1)} de ${n - 1}…`; },
                () => lote && lote.sigue);
            if (!res) break;
            errores += registrarAnalisis(p, res); hechas++;
            guardar();
        }
    } catch (e) { fallo = e.message; }
    lote = null;
    b.innerHTML = '<i class="fas fa-magnifying-glass-chart me-1"></i>Analizar mis partidas y sacar mis errores';
    mezclarPropios(); listaEjercicios(); listaMios();
    if (fallo) { est.innerHTML = `<span class="text-danger">${esc(fallo)}</span>`; return; }
    revisarLogros();
    est.innerHTML = `<i class="fas fa-check text-success me-1"></i>${hechas} partida(s) analizada(s). ${errores ? `<b>${errores}</b> error(es) nuevos quedaron en <a href="#" data-ir-errores>Ejercicios → Mis errores para repasar</a>.` : 'No hubo errores nuevos para repasar.'}`;
});
$('#aj-lote-estado').addEventListener('click', e => { if (e.target.closest('[data-ir-errores]')) { e.preventDefault(); irA('#aj-p-ejercicios'); } });

// --- Traer partidas de Chess.com o Lichess (desde el navegador, solo partidas públicas) ----------------------------
progreso.juego = progreso.juego || {nivel: 1200, color: 'azar', reloj: '', cuenta: {}, historial: []};
progreso.juego.historial = progreso.juego.historial || [];
progreso.juego.cuenta = progreso.juego.cuenta || {};
if (progreso.juego.cuenta.usuario) { $('#aj-cu-sitio').value = progreso.juego.cuenta.sitio; $('#aj-cu-usuario').value = progreso.juego.cuenta.usuario; }

async function traerChesscom(u, n) {
    const r = await fetch(`https://api.chess.com/pub/player/${encodeURIComponent(u.toLowerCase())}/games/archives`);
    if (r.status === 404) throw new Error('No encontré ese usuario en Chess.com. Revise cómo se escribe.');
    if (!r.ok) throw new Error('Chess.com no respondió. Intente en un momento.');
    const archivos = (await r.json()).archives || [];
    const juegos = [];
    for (let i = archivos.length - 1; i >= 0 && juegos.length < n && i >= archivos.length - 24; i--) {
        const d = await (await fetch(archivos[i])).json();
        juegos.push(...(d.games || []).filter(g => g.rules === 'chess' && g.pgn).reverse());
    }
    return juegos.slice(0, n).map(g => {
        const blancas = g.white.username.toLowerCase() === u.toLowerCase(), yo = blancas ? g.white : g.black, el = blancas ? g.black : g.white;
        const leido = LECTOR.leer(g.pgn, Chess).items.find(x => x.tipo === 'partida');
        if (!leido) return null;
        const resultado = yo.result === 'win' ? 'gane' : ['agreed', 'repetition', 'stalemate', 'insufficient', '50move', 'timevsinsufficient'].includes(yo.result) ? 'tablas' : 'perdi';
        return {tipo: 'partida', jugadas: leido.jugadas.map(j => [j[0], '']), fen: leido.fen || '', lado: blancas ? 'w' : 'b', origen: 'chesscom',
            fecha: new Date(g.end_time * 1000).toISOString().slice(0, 10), rival: el.username, elo_rival: el.rating, mi_elo: yo.rating, resultado,
            ritmo: RITMO_ES[g.time_class] || g.time_class || '', url: g.url,
            relojes: leido.relojes, inc: leido.relojes ? +((/\+(\d+)/.exec(g.time_control || '') || [])[1] || 0) : undefined};
    }).filter(Boolean);
}
async function traerLichess(u, n) {
    const r = await fetch(`https://lichess.org/api/games/user/${encodeURIComponent(u)}?max=${n}&moves=true&opening=false&clocks=true&evals=false`, {headers: {Accept: 'application/x-ndjson'}});
    if (r.status === 404) throw new Error('No encontré ese usuario en Lichess. Revise cómo se escribe.');
    if (!r.ok) throw new Error('Lichess no respondió. Intente en un momento.');
    const lineas = (await r.text()).split('\n').filter(Boolean).map(l => { try { return JSON.parse(l); } catch (e) { return null; } }).filter(g => g && g.variant === 'standard' && g.moves);
    return lineas.map(g => {
        const nombre = x => (x.user && x.user.name) || (x.aiLevel ? 'Computadora ' + x.aiLevel : 'Anónimo');
        const blancas = nombre(g.players.white).toLowerCase() === u.toLowerCase(), yo = blancas ? g.players.white : g.players.black, el = blancas ? g.players.black : g.players.white;
        const r2 = LECTOR.jugar(Chess, g.initialFen || '', g.moves.split(' ').map(san => ({san, nota: ''})));
        if (!r2.jugadas.length) return null;
        const resultado = !g.winner ? 'tablas' : (g.winner === 'white') === blancas ? 'gane' : 'perdi';
        return {tipo: 'partida', jugadas: r2.jugadas.map(j => [j[0], '']), fen: g.initialFen || '', lado: blancas ? 'w' : 'b', origen: 'lichess',
            fecha: new Date(g.createdAt).toISOString().slice(0, 10), rival: nombre(el), elo_rival: el.rating, mi_elo: yo.rating, resultado,
            ritmo: RITMO_ES[g.speed] || g.speed || '', url: 'https://lichess.org/' + g.id,
            relojes: Array.isArray(g.clocks) && g.clocks.length ? r2.jugadas.map((j, k) => g.clocks[k] === undefined ? -1 : Math.round(g.clocks[k] / 100)) : undefined,
            inc: g.clock ? g.clock.increment || 0 : 0};
    }).filter(Boolean);
}
$('#aj-cu-traer').addEventListener('click', async () => {
    const sitio = $('#aj-cu-sitio').value, u = $('#aj-cu-usuario').value.trim(), n = +$('#aj-cu-cuantas').value;
    if (!/^[A-Za-z0-9_-]{2,30}$/.test(u)) { estadoImp('Escriba su usuario tal como aparece en ' + (sitio === 'lichess' ? 'Lichess' : 'Chess.com') + '.', 'danger'); return; }
    progreso.juego.cuenta = {sitio, usuario: u}; guardar();
    estadoImp(`<i class="fas fa-spinner fa-spin me-1"></i>Trayendo sus partidas de ${sitio === 'lichess' ? 'Lichess' : 'Chess.com'}…`);
    try {
        const juegos = sitio === 'lichess' ? await traerLichess(u, n) : await traerChesscom(u, n);
        const ya = new Set(progreso.propios.map(p => p.url).filter(Boolean));
        const items = juegos.map(g => Object.assign(g, {
            titulo: `vs ${g.rival}${g.elo_rival ? ' (' + g.elo_rival + ')' : ''} · ${g.ritmo}`.slice(0, 80),
            ya: ya.has(g.url)}));
        const nuevos = items.filter(x => !x.ya);
        // A las que ya estaban se les agrega el reloj de cada jugada si no lo tenían (para «Tiempo por jugada»).
        let conReloj = 0;
        items.filter(x => x.ya && x.relojes).forEach(x => { const p = progreso.propios.find(y => y.url === x.url); if (p && !p.relojes) { p.relojes = x.relojes; p.inc = x.inc || 0; conReloj++; } });
        if (conReloj) { guardar(); mezclarPropios(); }
        if (!nuevos.length) {
            if (conReloj) { estadoImp(`A ${conReloj} partidas que ya tenía les agregué el reloj de cada jugada. Toque «Analizar mis partidas» para ver en «Mi progreso» cómo le va según el tiempo.`); return; } estadoImp(items.length ? `Sus últimas ${items.length} partidas ya estaban guardadas. Juegue más y vuelva a traerlas.` : 'No encontré partidas públicas en esa cuenta.', items.length ? '' : 'danger'); return; }
        agregarLeidos({items: nuevos, avisos: items.length > nuevos.length ? [`${items.length - nuevos.length} ya estaban guardadas.`] : []}, sitio === 'lichess' ? 'Lichess' : 'Chess.com');
    } catch (e) { estadoImp(esc(e.message === 'Failed to fetch' ? 'No se pudo conectar. Revise el internet e intente otra vez.' : e.message), 'danger'); }
});

// --- Jugar contra la computadora -----------------------------------------------------------------------------------
var rival = null, partida = null, enJugar = false, tReloj = null;
const NIVEL_TXT = n => +n >= 3000 ? 'máximo' : String(n);
// --- ELO aproximado: se calcula con la fórmula de Elo después de cada partida contra la computadora ----------------------
const ELO_INICIAL = 800;
function nuevoElo(elo, n, nivelRival, resultado, ayudas) {
    const esperado = 1 / (1 + Math.pow(10, (Math.min(nivelRival, 3200) - elo) / 400));
    const puntos = resultado === 'gane' ? 1 : resultado === 'tablas' ? .5 : 0;
    let k = n < 10 ? 60 : n < 30 ? 40 : 24;          // al principio cambia rápido; después se estabiliza
    if (ayudas) k /= 2;                               // con avisos de error cuenta menos
    return Math.round(Math.max(100, Math.min(3200, elo + k * (puntos - esperado))));
}
// Si ya había jugado antes de existir el cálculo, se estima con su historial.
if (!progreso.juego.elo) {
    let e = ELO_INICIAL, n = 0;
    (progreso.juego.historial || []).forEach(([, nivel, r]) => { e = nuevoElo(e, n, nivel, r, false); n++; });
    progreso.juego.elo = e; progreso.juego.partidas_elo = n;
}
// Nivel de la computadora para el modo adaptado: un poco por encima del suyo si viene ganando, un poco por debajo si viene perdiendo.
function nivelAdaptado() {
    const ult = progreso.juego.historial.slice(-3).map(x => x[2]);
    const racha = ult.length === 3 && ult.every(r => r === 'gane') ? 75 : ult.length === 3 && ult.every(r => r === 'perdi') ? -75 : 0;
    return Math.max(400, Math.min(3200, Math.round((progreso.juego.elo + racha) / 25) * 25));
}
function pintarElo() {
    const j = progreso.juego, n = j.partidas_elo || 0;
    $('#aj-jg-nivel option[value="auto"]').textContent = `Se adapta a mi nivel (ELO ≈ ${j.elo})`;
    $('#aj-jg-elo').innerHTML = n ? `Su nivel aproximado: <b>ELO ≈ ${j.elo}</b>, según ${n} ${n === 1 ? 'partida' : 'partidas'}. Es una aproximación: se ajusta con cada partida.`
        : `Todavía no tiene partidas: empezamos suponiendo un ELO de ${j.elo}. Con «Se adapta a mi nivel» la computadora se ajusta sola después de cada partida.`;
}
(function prefsJuego() {
    const j = progreso.juego;
    if (j.adaptar) $('#aj-jg-nivel').value = 'auto';
    else if ($(`#aj-jg-nivel option[value="${j.nivel}"]`)) $('#aj-jg-nivel').value = j.nivel;
    pintarElo();
    const c = $(`[name=aj-jg-color][value="${j.color}"]`); if (c) c.checked = true;
    $('#aj-jg-reloj').value = j.reloj || '';
})();

function historialJuego() {
    const h = progreso.juego.historial;
    if (!h.length) { $('#aj-jg-historial').innerHTML = '<div class="text-muted">Juegue su primera partida. Consejo: empiece un poco por debajo de su nivel y suba cuando gane dos seguidas.</div>'; return; }
    const por = {};
    h.forEach(([, n, r]) => { por[n] = por[n] || {gane: 0, perdi: 0, tablas: 0}; por[n][r]++; });
    $('#aj-jg-historial').innerHTML = `<div class="fw-semibold mb-1">Sus resultados contra la computadora</div><table class="table table-sm aj-an-tabla mb-0"><thead><tr><th>Nivel</th><th>Ganó</th><th>Tablas</th><th>Perdió</th></tr></thead><tbody>` +
        Object.keys(por).sort((a, b) => a - b).map(n => `<tr><th>${NIVEL_TXT(n)}</th><td class="text-success">${por[n].gane}</td><td>${por[n].tablas}</td><td class="text-danger">${por[n].perdi}</td></tr>`).join('') + '</tbody></table>';
}

const fmtT = ms => { ms = Math.max(0, ms); const s = Math.ceil(ms / 1000); return s >= 60 ? `${Math.floor(s / 60)}:${String(s % 60).padStart(2, '0')}` : (ms < 10000 ? (ms / 1000).toFixed(1) : String(s)); };
function restante(c) { const p = partida; if (!p.reloj) return null; return p.reloj[c] - (p.marca && p.ch.turn() === c && !p.fin ? Date.now() - p.marca : 0); }
function pintarRelojes() {
    if (!partida) return;
    const p = partida, yo = p.lado, el = yo === 'w' ? 'b' : 'w';
    [['#aj-jg-reloj-mio', yo, 'Usted'], ['#aj-jg-reloj-rival', el, `Computadora · ${NIVEL_TXT(p.nivel)}`]].forEach(([sel, c, quien]) => {
        const n = $(sel);
        n.querySelector('.quien').innerHTML = `${svgPieza('k', c)} ${quien}`;
        const t = restante(c);
        n.querySelector('.t').textContent = t === null ? '' : fmtT(t);
        n.classList.toggle('activo', !p.fin && p.ch.turn() === c);
        n.classList.toggle('poco', t !== null && t < 20000);
    });
    if (p.reloj && !p.fin) for (const c of ['w', 'b']) if (restante(c) <= 0) { p.reloj[c] = 0; terminar(c === p.lado ? 'perdi' : 'gane', c === p.lado ? 'Se le acabó el tiempo.' : 'A la computadora se le acabó el tiempo.'); return; }
}
function pararReloj() { const p = partida; if (p && p.reloj && p.marca) { p.reloj[p.ch.turn()] -= Date.now() - p.marca; } if (p) p.marca = null; }
function seguirReloj() { if (partida && !partida.fin && enJugar) partida.marca = Date.now(); }

function jugadasJuego() {
    const p = partida;
    $('#aj-jg-jugadas').innerHTML = p.sans.map((s, k) => {
        const f = p.fens[k].split(' ');
        return (f[1] === 'w' ? `<span class="num">${f[5]}.</span>` : k === 0 ? `<span class="num">${f[5]}…</span>` : '') + `<button class="${k === p.sans.length - 1 ? 'actual' : ''}" tabindex="-1">${esc(s)}</button>`;
    }).join(' ');
    const a = $('#aj-jg-jugadas .actual'); if (a) a.scrollIntoView({block: 'nearest'});
}
function estadoJuego(t) { $('#aj-jg-estado').innerHTML = t || ''; }
function pintarJuego() {
    const p = partida;
    if (!enJugar || !p) return;
    tablero.ch = p.ch; tablero.orient = p.orient || p.lado; tablero.soloColor = p.lado; tablero.marcas = p.marcas || []; tablero.flechas = [];
    const u = p.ucis[p.ucis.length - 1];
    tablero.ultima = u ? {from: u.slice(0, 2), to: u.slice(2, 4)} : null;
    tablero.alMover = p.fin || p.pensando || p.revisando ? null : jugadaMia;
    tablero.pintar(); jugadasJuego(); pintarRelojes();
    $('[data-jg="deshacer"]').classList.toggle('d-none', !!p.reloj || p.fin);
    $$('#aj-jg-botones button').forEach(b => { b.disabled = p.fin; });
}

async function empezarPartida(revancha, esp) {
    // esp: entrenamiento especial (final básico o convertir la ventaja): posición, color y nivel fijos; no cuenta para el ELO.
    if (!esp && revancha && partida && partida.modo) esp = partida.modo;
    const adaptar = esp ? false : revancha ? partida.adaptar : $('#aj-jg-nivel').value === 'auto';
    const nivel = esp ? esp.nivel : adaptar ? nivelAdaptado() : revancha ? partida.nivel : +$('#aj-jg-nivel').value;
    let color = esp ? esp.lado : revancha ? (partida.lado === 'w' ? 'b' : 'w') : $('[name=aj-jg-color]:checked').value;
    const reloj = esp ? '' : revancha ? partida.ritmo : $('#aj-jg-reloj').value;
    if (!revancha && !esp) { Object.assign(progreso.juego, {nivel, color, reloj, adaptar}); guardar(); }
    if (color === 'azar') color = Math.random() < .5 ? 'w' : 'b';
    let fen0;
    if (esp) fen0 = esp.fen;
    else if (!revancha && $('#aj-jg-posicion').checked) {
        fen0 = tablero.ch.fen();
        if (new Chess(fen0).isGameOver()) { mensaje('En esa posición la partida ya terminó. Escoja otra o quite «Empezar desde la posición».', 'mal'); return; }
    } else if (revancha) fen0 = partida.fen0;
    const [min, inc] = reloj ? reloj.split('+').map(Number) : [0, 0];
    const ch = new Chess(fen0 || undefined);
    partida = {lado: color, nivel, adaptar, ritmo: reloj, fen0: ch.fen(), ch, sans: [], ucis: [], fens: [ch.fen()], antes: {}, ayudas: 0,
        reloj: reloj ? {w: min * 60000, b: min * 60000, inc: inc * 1000} : null, marca: null, fin: false, pensando: false, revisando: false};
    limpiarTiempos(); editorFuera();
    $('#aj-jg-config').classList.add('d-none'); $('#aj-jg-partida').classList.remove('d-none');
    $('#aj-jg-fin').classList.add('d-none'); $('#aj-jg-aviso').innerHTML = ''; limpiarCoach();
    partida.libro = partida.fen0 === new Chess().fen(); partida.libroHasta = 0;
    partida.modo = esp || null;
    if (esp) notaCoach('libro', `<i class="fas fa-bullseye me-1"></i>${esp.texto}`);
    controles('<button class="btn btn-sm btn-outline-secondary ms-auto" data-c="jg-girar" title="Girar el tablero"><i class="fas fa-retweet"></i></button>');
    mensaje('');
    estadoJuego('<i class="fas fa-spinner fa-spin me-1"></i>Preparando a la computadora…');
    partida.pensando = true; pintarJuego();
    try {
        if (!rival) rival = new Motor(raiz.dataset.motor, raiz.dataset.motorWasm);
        await rival.config(['ucinewgame', ...nivelMotor(nivel).opciones]);
    } catch (e) { estadoJuego(`<span class="text-danger">${esc(e.message)}</span>`); return; }
    partida.pensando = false;
    clearInterval(tReloj); tReloj = setInterval(() => { if (enJugar) pintarRelojes(); }, 200);
    seguirReloj();
    if (ch.turn() !== color) turnoComputadora(); else { estadoJuego(`Juega con <b>${color === 'w' ? 'blancas' : 'negras'}</b>. ¡Su turno!`); pintarJuego(); prepararAviso(); revisarOportunidad(partida); }
}
const ajustarRelojTras = (c) => { const p = partida; if (p.reloj) p.reloj[c] += p.reloj.inc; };
function aplicar(mov) {
    const p = partida, c = p.ch.turn();
    pararReloj();
    const r = p.ch.move(mov);
    Sonidos.jugada(r, p.ch);
    p.sans.push(r.san); p.ucis.push(r.from + r.to + (r.promotion || '')); p.fens.push(p.ch.fen());
    ajustarRelojTras(c);
    p.marcas = [];
    seguirReloj();
    return r;
}
function revisarFin() {
    const p = partida, ch = p.ch;
    if (ch.isCheckmate()) { terminar(ch.turn() === p.lado ? 'perdi' : 'gane', ch.turn() === p.lado ? 'Jaque mate. La computadora ganó esta vez.' : '¡Jaque mate! ¡Ganó!'); return true; }
    if (ch.isStalemate()) { terminar('tablas', 'Tablas por ahogado: el rey no tiene jugadas y no está en jaque.'); return true; }
    if (ch.isThreefoldRepetition()) { terminar('tablas', 'Tablas por repetición de la posición.'); return true; }
    if (ch.isInsufficientMaterial()) { terminar('tablas', 'Tablas: no queda material para dar mate.'); return true; }
    if (ch.isDraw()) { terminar('tablas', 'Tablas (regla de las 50 jugadas).'); return true; }
    return false;
}
// Mientras usted piensa, la computadora-analista ya mira su posición (para avisar rápido si se equivoca).
function prepararAviso() {
    const p = partida;
    if (!($('#aj-jg-avisos').checked || ayuda('chances') || ayuda('eval')) || p.fin) return;
    analisisDe(p, p.ch.fen());
}
// --- Entrenador al lado: teoría (libro de maestros), oportunidades (mate o ventaja, sin decir cuál) y evaluación --------
const AYUDAS = [['avisos', 'ayuda_avisos', true], ['libro', 'ayuda_libro', true], ['chances', 'ayuda_chances', true], ['eval', 'ayuda_eval', false]];
AYUDAS.forEach(([id, k, def]) => {
    const c = $('#aj-jg-' + id);
    c.checked = typeof progreso.juego[k] === 'boolean' ? progreso.juego[k] : def;
    c.addEventListener('change', () => { progreso.juego[k] = c.checked; guardar(); });
});
const ayuda = id => $('#aj-jg-' + id).checked;
const analisisDe = (p, fen) => p.antes[fen] || (p.antes[fen] = motorAn().analizar(fen, OPC_AVISO).catch(() => null));
function notaCoach(slot, html, hablar) {
    const c = $('#aj-jg-c-' + slot);
    c.innerHTML = html ? `<div class="aj-jg-nota ${slot}">${html}</div>` : '';
    if (html && hablar) Voz.decir(c.textContent, {cola: true});
}
// Al deshacer: la teoría vuelve a contar si la partida sigue dentro del libro, y la oportunidad se vuelve a mirar.
function trasDeshacer(p) {
    p.oport = null; limpiarCoach();
    if (p.modo) notaCoach('libro', `<i class="fas fa-bullseye me-1"></i>${p.modo.texto}`);
    p.libro = p.fen0 === new Chess().fen() && p.sans.length <= p.libroHasta;
    if (p.libroHasta > p.sans.length) p.libroHasta = p.sans.length;
    if (p.ch.turn() === p.lado) revisarOportunidad(p);
}
function limpiarCoach() { ['libro', 'chance', 'eval'].forEach(s => notaCoach(s, '')); }

// Después de cada jugada (suya o de la computadora): ¿sigue la teoría de los maestros?
async function libroTras(p, fenAntes, san, mia) {
    if (!ayuda('libro') || !p.libro || !Maestros.hay()) return;
    let ex;
    try { ex = await Maestros.explorar(fenAntes); } catch (e) { return; }
    if (partida !== p || p.fin) return;
    const j = ex.jugadas.find(x => x.san === san), num = numJugada(fenAntes);
    if (ex.nombre) p.apertura = ex.nombre;
    if (j && ex.total) {
        p.libroHasta = p.sans.length;
        notaCoach('libro', mia ? `<i class="fas fa-book-open me-1"></i><b>Jugada de libro:</b> ${num}${esc(san)} la juegan el ${j.pct}% de los maestros${j.mejor ? ' (la que mejor les resulta ⭐)' : ''}.${p.apertura ? ` <span class="text-muted">${esc(p.apertura)}</span>` : ''}`
            : `<i class="fas fa-book-open me-1"></i>La computadora sigue la teoría con ${num}${esc(san)}.${p.apertura ? ` <span class="text-muted">${esc(p.apertura)}</span>` : ''}`, mia && j.pct >= 1);
        if (mia) Sonidos.tocar('bien');
        return;
    }
    p.libro = false;
    if (!ex.total) { if (p.libroHasta) notaCoach('libro', `<i class="fas fa-route me-1"></i>La partida ya no sigue a los maestros. ${p.apertura ? `Fue una <b>${esc(p.apertura)}</b>.` : ''} ¡Ahora a pensar!`); return; }
    const top = ex.jugadas.slice(0, 2).map(x => `<b>${num}${esc(x.san)}</b> (${x.pct}%)`).join(' o ');
    notaCoach('libro', mia ? `<i class="fas fa-route me-1"></i><b>Salió de la teoría</b> con ${num}${esc(san)}. Los maestros aquí juegan ${top}.`
        : `<i class="fas fa-route me-1"></i>La computadora salió de la teoría con ${num}${esc(san)} (los maestros juegan ${top}). Busque cómo aprovecharlo.`, mia);
}

// En su turno: ¿hay mate o la computadora se equivocó? Se avisa sin decir la jugada.
async function revisarOportunidad(p) {
    const fen = p.ch.fen(), blancas = p.lado === 'w';
    if (!ayuda('chances') && !ayuda('eval')) return;
    const a = await analisisDe(p, fen);
    if (partida !== p || p.fin || p.ch.fen() !== fen || !a) return;
    if (ayuda('eval')) {
        const ev = textoEval(a, blancas), v = a.mate ? (a.mate > 0 ? 9 : -9) : a.cp / 100;
        notaCoach('eval', `<i class="fas fa-scale-balanced me-1"></i>Evaluación: <b>${ev}</b> · ${v >= 1.5 ? 'usted va ganando' : v >= 0.5 ? 'usted va un poco mejor' : v > -0.5 ? 'la posición está igual' : v > -1.5 ? 'la computadora va un poco mejor' : 'la computadora va ganando'}.${Math.abs(v) >= 0.8 ? (o => o ? ' <span class="text-muted">' + o.charAt(0).toUpperCase() + o.slice(1) + '.</span>' : '')(origenVentaja(fen, v > 0 ? p.lado : (p.lado === 'w' ? 'b' : 'w'))) : ''}`);
    }
    if (!ayuda('chances')) return;
    const previa = p.fens.length >= 2 ? p.antes[p.fens[p.fens.length - 2]] : null;
    const r0 = previa ? await previa : null;                  // la posición antes de la jugada de la computadora (desde ella)
    if (partida !== p || p.ch.fen() !== fen) return;
    p.oport = null;
    if (a.mate > 0 && a.mate <= 6) {
        p.oport = {fen, mejor: a.mejor, mate: a.mate};
        notaCoach('chance', `<i class="fas fa-bolt me-1"></i><b>¡Tiene mate en ${a.mate}!</b> Búsquelo: empiece por los jaques. <button class="btn btn-sm btn-link p-0 ms-1 no-voz" data-coach="mostrar">Mostrar la primera jugada</button>`, true);
        Sonidos.tocar('logro');
    } else if (!a.mate && a.cp >= 150 && r0 && !r0.mate && a.cp + r0.cp >= 200) {
        p.oport = {fen, mejor: a.mejor, cp: a.cp};
        notaCoach('chance', `<i class="fas fa-bolt me-1"></i><b>¡La computadora se equivocó!</b> Hay una jugada que le da ventaja (${textoEval(a, blancas)}). Búsquela: mire jaques, capturas y piezas sin defensa. <button class="btn btn-sm btn-link p-0 ms-1 no-voz" data-coach="mostrar">Mostrar la jugada</button>`, true);
        Sonidos.tocar('bien');
    } else notaCoach('chance', '');
}
// Después de su jugada: ¿aprovechó la oportunidad?
async function revisarAprovecho(p, fenAntes, uci, san) {
    const o = p.oport;
    if (!o || o.fen !== fenAntes) return;
    p.oport = null;
    if (uci === o.mejor) { notaCoach('chance', `<i class="fas fa-star me-1 text-warning"></i><b>¡La encontró!</b> ${esc(san)} era la jugada.`, true); return; }
    const d = await analisisDe(p, p.ch.fen());               // desde la computadora
    if (partida !== p || !d) return;
    const mejor = movDe(fenAntes, o.mejor);
    if (o.mate) {
        if (d.mate !== null && d.mate < 0) notaCoach('chance', `<i class="fas fa-check me-1"></i>Bien: el mate sigue en pie. ${mejor ? `(La más rápida era ${esc(mejor.san)}.)` : ''}`);
        else if (p.ch.isCheckmate()) notaCoach('chance', '');
        else notaCoach('chance', `<i class="fas fa-circle-exclamation me-1"></i><b>Se le escapó el mate en ${o.mate}.</b> ${mejor ? `Empezaba con ${esc(mejor.san)}.` : ''} Quedará en «Mis errores» si analiza la partida.`, true);
    } else if (-d.cp >= o.cp - 120) notaCoach('chance', `<i class="fas fa-check me-1"></i>Bien: mantiene la ventaja. ${mejor && mejor.san !== san ? `(La más fuerte era ${esc(mejor.san)}.)` : ''}`);
    else notaCoach('chance', `<i class="fas fa-circle-exclamation me-1"></i><b>Se le escapó la ventaja.</b> ${mejor ? `Era ${esc(mejor.san)} (${describir(mejor)}).` : ''}`, true);
}
$('#aj-jg-coach').addEventListener('click', e => {
    const b = e.target.closest('[data-coach="mostrar"]'), p = partida;
    if (!b || !p || !p.oport || p.ch.fen() !== p.oport.fen) return;
    p.ayudas++; p.marcas = [p.oport.mejor.slice(0, 2), p.oport.mejor.slice(2, 4)];
    const m = movDe(p.oport.fen, p.oport.mejor);
    b.outerHTML = m ? `<b>Es ${esc(m.san)}</b> (${describir(m)}).` : '';
    pintarJuego();
});

async function jugadaMia(mov) {
    const p = partida;
    if (!p || p.fin || p.pensando || p.revisando || p.ch.turn() !== p.lado) return;
    const fenAntes = p.ch.fen();
    const r = aplicar(mov);
    pintarJuego();
    libroTras(p, fenAntes, r.san, true);
    revisarAprovecho(p, fenAntes, r.from + r.to + (r.promotion || ''), r.san);
    if (revisarFin()) return;
    if ($('#aj-jg-avisos').checked) {
        p.revisando = true; pararReloj(); pintarJuego();
        estadoJuego('<i class="fas fa-spinner fa-spin me-1"></i>Revisando su jugada…');
        try {
            const antes = await (p.antes[fenAntes] || motorAn().analizar(fenAntes, OPC_AVISO));
            const despues = await analisisDe(p, p.ch.fen());
            if (partida !== p || p.fin) return;
            const c = antes && despues ? clasificar(antes.cp, -despues.cp, r.from + r.to + (r.promotion || '') === antes.mejor, new Chess(fenAntes).moves().length) : null;
            if (c && ['imprecision', 'error', 'grave'].includes(c.clase)) Sonidos.tocar(c.clase);
            const br = c && ['mejor', 'excelente'].includes(c.clase) ? esBrillante(fenAntes, r.from + r.to + (r.promotion || ''), antes.cp, -despues.cp) : null;
            if (br) { notaCoach('chance', `<i class="fas fa-gem me-1"></i><b>¡Jugada brillante!</b> Entregó su ${br.nombre} y es lo mejor.`, true); celebrar(); }
            if (c && (c.clase === 'grave' || c.clase === 'error')) {
                const resp = movDe(p.ch.fen(), despues.mejor);
                const k = CLASES[c.clase];
                $('#aj-jg-aviso').innerHTML = `<div class="aj-jg-alerta" style="border-color:${k.color}"><div class="fw-bold" style="color:${k.color}">${k.simbolo} ¡Cuidado! ${esc(r.san)} parece ${c.clase === 'grave' ? 'un error grave' : 'un error'}.</div>
                  <div class="small">${despues.mate > 0 ? `El rival tendría mate en ${despues.mate}.` : resp && resp.captured ? `El rival podría responder ${esc(resp.san)} y ganar su ${NOMBRE_PIEZA[resp.captured]}.` : 'El rival tendría una respuesta muy fuerte.'} ¿Quiere pensar otra jugada?</div>
                  <div class="d-flex gap-2 mt-2 no-voz"><button class="btn btn-sm btn-warning" data-aviso="otra"><i class="fas fa-rotate-left me-1"></i>Pensar otra jugada</button><button class="btn btn-sm btn-outline-secondary" data-aviso="seguir">Jugarla así</button></div></div>`;
                estadoJuego('');
                Voz.decir($('#aj-jg-aviso').innerHTML);
                return;                                                // espera la decisión
            }
        } catch (e) { /* si el analista falla, se sigue jugando */ }
        p.revisando = false; seguirReloj();
    }
    turnoComputadora();
}
$('#aj-jg-aviso').addEventListener('click', e => {
    const b = e.target.closest('[data-aviso]'), p = partida;
    if (!b || !p || !p.revisando) return;
    $('#aj-jg-aviso').innerHTML = '';
    p.revisando = false;
    if (b.dataset.aviso === 'otra') {
        p.ch.undo(); p.sans.pop(); p.ucis.pop(); p.fens.pop(); p.ayudas++; trasDeshacer(p);
        seguirReloj(); estadoJuego('Piense otra jugada: mire qué puede hacer el rival después.'); pintarJuego();
    } else { seguirReloj(); turnoComputadora(); }
});
async function turnoComputadora() {
    const p = partida;
    if (!p || p.fin) return;
    p.pensando = true; pintarJuego();
    if (ayuda('chances')) analisisDe(p, p.ch.fen());
    estadoJuego('<i class="fas fa-spinner fa-spin me-1"></i>La computadora está pensando…');
    const nm = nivelMotor(p.nivel), inicio = Date.now();
    const deRival = p.modo && p.modo.tipo === 'rival' ? jugadaDeRival(p) : null;
    if (p.modo && p.modo.tipo === 'rival' && !deRival && !p.modo.fuera && p.sans.length) { p.modo.fuera = true; notaCoach('libro', `<i class="fas fa-user-group me-1"></i>Hasta aquí llegan sus rivales (jugada ${Math.floor(p.sans.length / 2) + 1}). Desde ahora la computadora piensa por su cuenta.`); }
    const busq = Object.assign({}, nm.busqueda);
    if (p.reloj) busq.ms = Math.max(100, Math.min(busq.ms, restante(p.ch.turn()) / 30));
    let r;
    if (deRival) r = {mejor: null, san: deRival};
    else try { r = await rival.analizar(p.ch.fen(), busq); } catch (e) { estadoJuego(`<span class="text-danger">${esc(e.message)}</span>`); return; }
    if (partida !== p || p.fin) return;
    let mov = r.san ? r.san : r.mejor ? {from: r.mejor.slice(0, 2), to: r.mejor.slice(2, 4), promotion: r.mejor[4]} : null;
    if (!deRival && nm.azar && Math.random() < nm.azar) { const legales = p.ch.moves({verbose: true}); const m = legales[Math.floor(Math.random() * legales.length)]; mov = {from: m.from, to: m.to, promotion: m.promotion}; }
    const espera = Math.max(0, 450 - (Date.now() - inicio));
    await new Promise(ok => setTimeout(ok, espera));
    if (partida !== p || p.fin || !mov) return;
    const fenCompu = p.ch.fen();
    const rCompu = aplicar(mov);
    Voz.jugada(rCompu.san);
    libroTras(p, fenCompu, rCompu.san, false);
    p.pensando = false;
    if (revisarFin()) { pintarJuego(); return; }
    estadoJuego('Su turno.' + (p.ch.inCheck() ? ' <b class="text-danger">¡Está en jaque!</b>' : ''));
    if (p.modo && p.modo.meta && metaCumplida(p)) { pintarJuego(); return; }
    pintarJuego(); prepararAviso(); revisarOportunidad(p);
}
function terminar(resultado, motivo) {
    const p = partida;
    if (p.fin) return;
    pararReloj(); p.fin = true; p.pensando = false; p.revisando = false;
    clearInterval(tReloj);
    setTimeout(() => Sonidos.tocar({gane: 'logro', perdi: 'derrota', tablas: 'tablas'}[resultado]), p.ch.isCheckmate() ? 1100 : 150);
    Voz.decir(motivo, {cola: true});
    $('#aj-jg-aviso').innerHTML = '';
    if (p.modo && p.modo.tipo !== 'rival') { terminarEspecial(p, resultado, motivo); return; }
    progreso.juego.historial.push([HOY, p.nivel, resultado]); anotar('j');
    const eloAntes = progreso.juego.elo;
    if (p.sans.length >= 4 || resultado === 'gane') {       // una partida abandonada al empezar no cuenta
        progreso.juego.elo = nuevoElo(eloAntes, progreso.juego.partidas_elo || 0, p.nivel, resultado, p.ayudas > 0);
        progreso.juego.partidas_elo = (progreso.juego.partidas_elo || 0) + 1;
    }
    const dif = progreso.juego.elo - eloAntes;
    pintarElo();
    let guardada = null;
    if (p.sans.length >= 2) {
        // Si ya no cabe, se va la partida jugada más vieja (las propias del usuario nunca se borran solas).
        if (progreso.propios.length >= MAX_MIOS) { const vieja = progreso.propios.find(x => x.origen === 'mcolegio'); if (vieja) progreso.propios = progreso.propios.filter(x => x !== vieja); }
        if (progreso.propios.length < MAX_MIOS) {
            guardada = {id: idNuevo(), tipo: 'partida', titulo: `vs Computadora ${NIVEL_TXT(p.nivel)}${p.ritmo ? ' · ' + p.ritmo : ''}${p.ayudas ? ' (con ayudas)' : ''}`,
                fen: p.fen0 === new Chess().fen() ? '' : p.fen0, lado: p.lado, jugadas: p.sans.map(s => [s, '']), sol: [], mate: false, nota: motivo,
                origen: 'mcolegio', fecha: HOY, rival: 'Computadora ' + NIVEL_TXT(p.nivel), nivel: p.nivel, resultado, ritmo: p.ritmo || 'sin reloj'};
            progreso.propios.push(guardada);
        }
    }
    p.guardada = guardada;
    guardar(); mezclarPropios(); revisarLogros();
    const ganadas = progreso.juego.historial.filter(x => x[1] === p.nivel).slice(-2).every(x => x[2] === 'gane') && progreso.juego.historial.filter(x => x[1] === p.nivel).length >= 2;
    $('#aj-jg-fin').innerHTML = `<div class="aj-jg-resultado ${resultado}">${resultado === 'gane' ? '<i class="fas fa-trophy me-1"></i>' : resultado === 'tablas' ? '<i class="far fa-handshake me-1"></i>' : '<i class="far fa-face-frown me-1"></i>'}${RES_TXT[resultado]}</div>
      <div class="small mb-2">${esc(motivo)}${ganadas && resultado === 'gane' && !p.adaptar ? ' <b>Ganó las dos últimas en este nivel: ¡suba al siguiente!</b>' : ''}</div>
      <div class="small mb-2"><i class="fas fa-chart-line me-1"></i>Su ELO aproximado: <b>${progreso.juego.elo}</b>${dif ? ` (${dif > 0 ? '+' : ''}${dif})` : ''}${p.adaptar ? ` · La próxima partida será contra ${nivelAdaptado()}.` : ''}</div>
      <div class="d-flex flex-wrap gap-2">
        ${guardada ? '<button class="btn btn-sm btn-primary" data-fin="analizar"><i class="fas fa-magnifying-glass-chart me-1"></i>Analizar la partida y guardar mis errores</button>' : ''}
        <button class="btn btn-sm btn-outline-primary" data-fin="revancha"><i class="fas fa-rotate me-1"></i>Revancha (cambiando color)</button>
        <button class="btn btn-sm btn-outline-secondary" data-fin="config"><i class="fas fa-sliders me-1"></i>Cambiar nivel</button>
      </div>`;
    $('#aj-jg-fin').classList.remove('d-none');
    estadoJuego('');
    pintarJuego();
}
$('#aj-jg-fin').addEventListener('click', e => {
    const b = e.target.closest('[data-fin]');
    if (!b || !partida) return;
    if (b.dataset.fin === 'revancha') empezarPartida(true);
    if (b.dataset.fin === 'config') { $('#aj-jg-partida').classList.add('d-none'); $('#aj-jg-config').classList.remove('d-none'); historialJuego(); posicionLibre(); }
    if (b.dataset.fin === 'analizar' && partida.guardada) { anPedido = partida.guardada.id; irA('#aj-p-analizar'); }
});
$('#aj-jg-empezar').addEventListener('click', () => empezarPartida(false));
$('#aj-jg-botones').addEventListener('click', async e => {
    const b = e.target.closest('[data-jg]'), p = partida;
    if (!b || !p || p.fin) return;
    const c = b.dataset.jg;
    if (c === 'rendirse') { if (confirm('¿Rendirse en esta partida?')) terminar('perdi', 'Se rindió.'); }
    if (c === 'deshacer' && !p.reloj && !p.pensando && !p.revisando) {
        const n = p.ch.turn() === p.lado ? 2 : 1;
        if (p.sans.length < n) return;
        for (let k = 0; k < n; k++) { p.ch.undo(); p.sans.pop(); p.ucis.pop(); p.fens.pop(); }
        p.ayudas++; trasDeshacer(p); estadoJuego('Jugada deshecha. Su turno.'); pintarJuego(); prepararAviso();
    }
    if (c === 'pista' && p.ch.turn() === p.lado && !p.pensando && !p.revisando) {
        estadoJuego('<i class="fas fa-spinner fa-spin me-1"></i>Buscando una pista…');
        const fen = p.ch.fen();
        const r = await (p.antes[fen] || (p.antes[fen] = motorAn().analizar(fen, OPC_AVISO)));
        if (partida !== p || p.ch.fen() !== fen || !r || !r.mejor) return;
        p.ayudas++; p.marcas = [r.mejor.slice(0, 2)];
        estadoJuego(`Pista: mueva la pieza marcada (${NOMBRE_PIEZA[p.ch.get(r.mejor.slice(0, 2)).type]}).`); pintarJuego();
    }
    if (c === 'tablas' && !p.pensando && !p.revisando) {
        if (p.sans.length < 30) { estadoJuego('La computadora no acepta tablas tan temprano. ¡Siga jugando!'); return; }
        estadoJuego('<i class="fas fa-spinner fa-spin me-1"></i>La computadora lo está pensando…');
        const r = await motorAn().analizar(p.ch.fen(), OPC_AVISO);
        if (partida !== p || p.fin) return;
        const paraElla = p.ch.turn() === p.lado ? -r.cp : r.cp;
        if (paraElla <= 30) terminar('tablas', 'Tablas de mutuo acuerdo.'); else estadoJuego('La computadora no acepta: cree que va mejor.');
    }
});
$('#aj-controles').addEventListener('click', e => { if (e.target.closest('[data-c="jg-girar"]') && partida) { partida.orient = (partida.orient || partida.lado) === 'w' ? 'b' : 'w'; pintarJuego(); } });

// --- Entrenamientos contra la computadora: finales básicos y convertir la ventaja -----------------------------------
// Las posiciones de los finales se revisaron con Stockfish (gana o tablas con la defensa correcta).
const FINALES = [
    {id: 'dama', t: 'Rey y dama contra rey', fen: '8/8/8/4k3/8/8/8/3QK3 w - - 0 1', lado: 'w', meta: 'ganar', ideal: 8,
     idea: 'Encierre al rey con la dama a salto de caballo, acérquele su rey y dé mate en la orilla. Cuidado con el ahogado.'},
    {id: 'dos_torres', t: 'Mate de la escalera (dos torres)', fen: '8/8/8/4k3/8/8/8/R3K2R w - - 0 1', lado: 'w', meta: 'ganar', ideal: 5,
     idea: 'Una torre corta una fila y la otra da jaque en la siguiente: el rey baja escalón por escalón hasta la orilla.'},
    {id: 'torre', t: 'Rey y torre contra rey', fen: '8/8/8/4k3/8/8/8/R3K3 w - - 0 1', lado: 'w', meta: 'ganar', ideal: 20,
     idea: 'La torre corta al rey en una caja que se achica; su rey se pone en oposición y la torre da el mate en la orilla.'},
    {id: 'peon_gana', t: 'Rey y peón: ganar con la oposición', fen: '8/8/3k4/8/3K4/3P4/8/8 b - - 0 1', lado: 'w', meta: 'coronar', ideal: 0,
     idea: 'El rey va delante del peón y gana la oposición (reyes enfrentados con una casilla en medio, y le toca al rival). Corone y gane.'},
    {id: 'peon_defiende', t: 'Rey contra rey y peón: hacer tablas', fen: '8/8/3k4/8/3K4/3P4/8/8 w - - 0 1', lado: 'b', meta: 'tablas', jugadas: 25, ideal: 0,
     idea: 'Póngase delante del peón y tome la oposición. Cuando el peón avance, retroceda en línea recta, no a un lado.'},
    {id: 'cuadrado', t: 'La regla del cuadrado', fen: 'k7/8/8/8/p7/8/8/4K3 w - - 0 1', lado: 'w', meta: 'tablas', jugadas: 15, ideal: 0,
     idea: 'Imagine el cuadrado del peón hasta la orilla: si su rey entra en él, lo alcanza. Vaya en diagonal.'},
    {id: 'peon_lejos', t: 'Rey y peón: llevar el peón a coronar', fen: '8/8/1k6/8/8/8/4P3/4K3 w - - 0 1', lado: 'w', meta: 'coronar', ideal: 0,
     idea: 'Primero el rey delante del peón, después el peón. Con el rey en la sexta fila delante del peón, se gana siempre.'},
    {id: 'lucena', t: 'Posición de Lucena (hacer el puente)', fen: '1K1k4/1P6/8/8/8/8/r7/2R5 w - - 0 1', lado: 'w', meta: 'coronar', ideal: 0,
     idea: 'Corte al rey rival con la torre, lleve la torre a la cuarta fila y saque su rey: la torre «hace el puente» y tapa los jaques.'},
    {id: 'philidor', t: 'Posición de Philidor (defender con la torre)', fen: '4k3/R7/7r/3KP3/8/8/8/8 b - - 0 1', lado: 'b', meta: 'tablas', jugadas: 25, ideal: 0,
     idea: 'Mantenga su torre en la sexta fila hasta que el peón avance; entonces vaya atrás y dé jaques desde lejos.'},
];
const NIVEL_FINAL = 3200;
function listaFinales() {
    const st = progreso.juego.finales || {};
    $('#aj-jg-especial').innerHTML = `<div class="text-muted mb-1">Usted juega contra la computadora en su máximo nivel. La meta: ganar, coronar el peón o hacer tablas.</div>` +
        FINALES.map(f => { const x = st[f.id] || [0, 0, 0]; return `<div class="aj-esp-item"><div class="flex-grow-1"><b>${esc(f.t)}</b> <span class="badge text-bg-light border">${f.meta === 'tablas' ? 'defender' : f.meta === 'coronar' ? 'coronar' : 'dar mate'}</span>
          ${x[1] ? `<span class="text-success ms-1"><i class="fas fa-circle-check"></i> logrado ${x[1]} de ${x[0]}${f.meta === 'ganar' && x[2] ? ` · mejor: ${x[2]} jugadas` : ''}</span>` : x[0] ? `<span class="text-muted ms-1">${x[0]} intento(s)</span>` : ''}
          <div class="text-muted">${esc(f.idea)}</div></div><button class="btn btn-sm btn-primary" data-final="${f.id}">Jugar</button></div>`; }).join('');
}
function empezarFinal(id) {
    const f = FINALES.find(x => x.id === id);
    if (!f) return;
    const meta = f.meta === 'ganar' ? `dé mate${f.ideal ? ` (lo ideal: ${f.ideal} jugadas)` : ''}` : f.meta === 'coronar' ? 'corone el peón (o dé mate)' : `aguante ${f.jugadas} jugadas sin perder (o haga tablas)`;
    empezarPartida(false, {tipo: 'final', id: f.id, fen: f.fen, lado: f.lado, nivel: NIVEL_FINAL, meta: f.meta, jugadas: f.jugadas || 0, ideal: f.ideal,
        texto: `<b>${esc(f.t)}.</b> Meta: ${meta}. <span class="text-muted">${esc(f.idea)}</span>`});
}
const misJugadas = p => p.sans.filter((s, k) => (new Chess(p.fen0).turn() === p.lado) === (k % 2 === 0)).length;
// Tras cada jugada de la computadora: ¿se cumplió la meta (coronar sin perder la dama, o aguantar las jugadas)?
function metaCumplida(p) {
    const m = p.modo;
    if (m.meta === 'tablas' && misJugadas(p) >= m.jugadas) { terminar('tablas', `¡Aguantó ${m.jugadas} jugadas! Defensa lograda.`); return true; }
    if (m.meta === 'coronar') {
        const reina = p.ch.board().flat().some(x => x && x.color === p.lado && x.type === 'q');
        const coronada = p.sans.some((s, k) => /=Q/.test(s) && (new Chess(p.fen0).turn() === p.lado) === (k % 2 === 0));
        if (coronada && reina) { terminar('gane', '¡Coronó y no perdió la dama! Final ganado.'); return true; }
    }
    return false;
}
function terminarEspecial(p, resultado, motivo) {
    const m = p.modo, logrado = m.meta === 'tablas' ? resultado !== 'perdi' : resultado === 'gane';
    const n = misJugadas(p);
    if (m.tipo === 'final') {
        const st = progreso.juego.finales = progreso.juego.finales || {};
        const x = st[m.id] = st[m.id] || [0, 0, 0];
        x[0]++; if (logrado) { x[1]++; if (m.meta === 'ganar' && (!x[2] || n < x[2])) x[2] = n; }
    } else {
        const x = progreso.juego.ventaja = progreso.juego.ventaja || [0, 0, 0];
        x[0]++; if (logrado) x[1]++;
    }
    anotar('j'); guardar(); revisarLogros();
    const extra = logrado && m.meta === 'ganar' && m.ideal ? ` Lo hizo en ${n} jugadas (lo ideal: ${m.ideal}).` : '';
    $('#aj-jg-fin').innerHTML = `<div class="aj-jg-resultado ${logrado ? 'gane' : 'perdi'}">${logrado ? '<i class="fas fa-trophy me-1"></i>¡Logrado!' : '<i class="far fa-face-frown me-1"></i>Esta vez no'}</div>
      <div class="small mb-2">${esc(motivo)}${extra}${!logrado && m.tipo === 'ventaja' ? ' Una ventaja se gana cambiando piezas cuando va arriba, quitando las amenazas del rival y avanzando con calma.' : ''}</div>
      <div class="d-flex flex-wrap gap-2">
        <button class="btn btn-sm btn-primary" data-fin="revancha"><i class="fas fa-rotate me-1"></i>Intentar otra vez</button>
        <button class="btn btn-sm btn-outline-secondary" data-fin="config"><i class="fas fa-list me-1"></i>${m.tipo === 'final' ? 'Otros finales' : 'Otras posiciones'}</button>
      </div>`;
    $('#aj-jg-fin').classList.remove('d-none');
    estadoJuego('');
    pintarJuego();
}

// Convertir la ventaja: posiciones de sus partidas en las que iba ganando (+2.5 o más) y luego se equivocó.
var ventajasCache = null;
async function listaVentajas() {
    const caja = $('#aj-jg-especial');
    const st = progreso.juego.ventaja || [0, 0, 0];
    if (ventajasCache) { pintarVentajas(); return; }
    const cand = progreso.propios.filter(x => x.tipo === 'ejercicio' && x.tema === 'errores' && !x.mate).slice(-60).reverse();
    if (!cand.length) { caja.innerHTML = 'Primero traiga sus partidas (Chess.com o Lichess) y toque «Analizar mis partidas y sacar mis errores»: de ahí salen las posiciones en las que iba ganando.'; return; }
    ventajasCache = [];
    for (const [i, e] of cand.entries()) {
        caja.innerHTML = `<i class="fas fa-spinner fa-spin me-1"></i>Buscando en sus errores las posiciones en las que iba ganando… ${i + 1} de ${cand.length}`;
        const r = await motorAn().analizar(e.fen, {profundidad: 10, ms: 300}).catch(() => null);
        if (r && !r.mate && r.cp >= 250 && r.cp <= 900) ventajasCache.push({e, cp: r.cp});
        if (ventajasCache.length >= 15) break;
        if (!$('#aj-jg-especial').isConnected) return;
    }
    pintarVentajas();
    function pintarVentajas() {
        caja.innerHTML = ventajasCache.length ? `<div class="text-muted mb-1">Posiciones de sus partidas en las que iba ganando y después dejó escapar la ventaja. Ahora juéguelas hasta el final contra la computadora (nivel 1800). ${st[0] ? `Ganadas: <b>${st[1]} de ${st[0]}</b>.` : ''}</div>` +
            ventajasCache.map((v, k) => `<div class="aj-esp-item"><div class="flex-grow-1"><b>${esc(v.e.titulo)}</b> <span class="badge text-bg-success">+${(v.cp / 100).toFixed(1)}</span><div class="text-muted">${esc(v.e.nota || '')}</div></div><button class="btn btn-sm btn-success" data-ventaja="${k}">Jugar</button></div>`).join('')
            : 'En sus errores guardados no encontré posiciones con una ventaja clara (+2.5 o más). Analice más partidas y vuelva.';
    }
}
function empezarVentaja(k) {
    const v = ventajasCache && ventajasCache[k];
    if (!v) return;
    const lado = v.e.fen.split(' ')[1];
    empezarPartida(false, {tipo: 'ventaja', fen: v.e.fen, lado, nivel: 1800, meta: 'ganar', ideal: 0,
        texto: `<b>Convertir la ventaja</b> (+${(v.cp / 100).toFixed(1)}). Esta posición es de su partida ${esc(v.e.titulo)}: ahí se equivocó. Ahora gánela. <span class="text-muted">Consejo: primero quite las amenazas del rival, después cambie piezas.</span>`});
}
$('#aj-jg-config').addEventListener('click', e => {
    const b = e.target.closest('[data-esp],[data-final],[data-ventaja],[data-rival]');
    if (!b) return;
    if (b.dataset.rival) { empezarRival(b.dataset.rival); return; }
    if (b.dataset.esp === 'rivales') listaRivales();
    else if (b.dataset.esp === 'finales') listaFinales();
    else if (b.dataset.esp === 'ventaja') listaVentajas();
    else if (b.dataset.final) empezarFinal(b.dataset.final);
    else if (b.dataset.ventaja !== undefined) empezarVentaja(+b.dataset.ventaja);
});

function entrarJugar() {
    enJugar = true;
    if (partida && !partida.fin) { $('#aj-jg-config').classList.add('d-none'); $('#aj-jg-partida').classList.remove('d-none');
        controles('<button class="btn btn-sm btn-outline-secondary ms-auto" data-c="jg-girar" title="Girar el tablero"><i class="fas fa-retweet"></i></button>');
        mensaje(''); if (!partida.pensando && !partida.revisando) seguirReloj(); pintarJuego(); return; }
    historialJuego();
    if (partida && partida.fin) { $('#aj-jg-config').classList.add('d-none'); $('#aj-jg-partida').classList.remove('d-none'); pintarJuego(); return; }
    posicionLibre(tablero.ch.fen());
    mensaje('Escoja el nivel y toque «Jugar». También puede armar una posición en el tablero y jugarla desde ahí.');
}
function salirJugar() { if (enJugar && partida && !partida.fin && !partida.pensando && !partida.revisando) pararReloj(); if (tablero.alMover === jugadaMia) tablero.alMover = null; enJugar = false; }

// --- Táctica con puntaje (problemas de la base pública de Lichess, CC0) --------------------------------------------
var TAC_URLS = JSON.parse(($('#aj-tactica-urls') || {}).textContent || '{}');
var tacCache = {}, tac = null, tacModo = 'entrenar', rush = null, enTactica = false;
const TEMAS_ES = {
    fork: 'Horquilla', pin: 'Clavada', skewer: 'Ensartada', discoveredAttack: 'Ataque descubierto', discoveredCheck: 'Jaque descubierto',
    doubleCheck: 'Jaque doble', hangingPiece: 'Pieza sin defensa', trappedPiece: 'Pieza atrapada', sacrifice: 'Sacrificio', deflection: 'Desviación',
    attraction: 'Atracción', clearance: 'Despeje', interference: 'Interferencia', intermezzo: 'Jugada intermedia', quietMove: 'Jugada tranquila',
    defensiveMove: 'Jugada defensiva', capturingDefender: 'Eliminar al defensor', xRayAttack: 'Rayos X', zugzwang: 'Zugzwang',
    advancedPawn: 'Peón avanzado', promotion: 'Coronación', underPromotion: 'Subpromoción', enPassant: 'Captura al paso', exposedKing: 'Rey expuesto',
    kingsideAttack: 'Ataque al enroque', queensideAttack: 'Ataque en el flanco de dama', attackingF2F7: 'Ataque a f2/f7', castling: 'Enroque',
    mate: 'Mate', mateIn1: 'Mate en 1', mateIn2: 'Mate en 2', mateIn3: 'Mate en 3', mateIn4: 'Mate en 4', mateIn5: 'Mate en 5 o más',
    backRankMate: 'Mate del pasillo', smotheredMate: 'Mate de la coz', anastasiaMate: 'Mate de Anastasia', arabianMate: 'Mate árabe',
    bodenMate: 'Mate de Boden', hookMate: 'Mate del gancho', operaMate: 'Mate de la ópera', pillsburysMate: 'Mate de Pillsbury',
    epauletteMate: 'Mate de las charreteras', dovetailMate: 'Mate de la cola de paloma', doubleBishopMate: 'Mate de los dos alfiles',
    opening: 'Apertura', middlegame: 'Medio juego', endgame: 'Final', rookEndgame: 'Final de torres', pawnEndgame: 'Final de peones',
    bishopEndgame: 'Final de alfiles', knightEndgame: 'Final de caballos', queenEndgame: 'Final de damas', queenRookEndgame: 'Final de dama y torre',
    crushing: 'Ventaja decisiva', advantage: 'Ventaja', equality: 'Igualar', oneMove: 'Una jugada', short: 'Corto', long: 'Largo', veryLong: 'Muy largo',
};
const TEMAS_GENERALES = new Set(['crushing', 'advantage', 'equality', 'oneMove', 'short', 'long', 'veryLong', 'master', 'masterVsMaster', 'superGM', 'middlegame', 'endgame', 'opening', 'mate']);
const TEMAS_MENU = ['mateIn1', 'mateIn2', 'mateIn3', 'fork', 'pin', 'skewer', 'discoveredAttack', 'doubleCheck', 'hangingPiece', 'trappedPiece', 'sacrifice',
    'deflection', 'attraction', 'capturingDefender', 'clearance', 'interference', 'intermezzo', 'quietMove', 'defensiveMove', 'xRayAttack', 'zugzwang',
    'backRankMate', 'smotheredMate', 'kingsideAttack', 'exposedKing', 'attackingF2F7', 'advancedPawn', 'promotion', 'opening', 'endgame', 'rookEndgame', 'pawnEndgame'];

function tacDatos() {
    const t = progreso.tactica = progreso.tactica || {};
    t.rating = t.rating || 1200; t.rd = t.rd || 300; t.historia = t.historia || []; t.temas = t.temas || {};
    t.recientes = t.recientes || []; t.fallados = t.fallados || [];
    ['hechos', 'aciertos', 'racha', 'mejor_racha', 'dias', 'rush'].forEach(k => { t[k] = t[k] || 0; });
    return t;
}
async function franja(b) {
    b = Math.max(4, Math.min(27, b));
    if (!tacCache[b]) tacCache[b] = fetch(TAC_URLS[b]).then(r => { if (!r.ok) throw new Error('No se pudieron cargar los problemas.'); return r.json(); });
    return tacCache[b];
}
const hashTexto = s => [...s].reduce((h, c) => (h * 31 + c.charCodeAt(0)) >>> 0, 7);

async function elegirProblema() {
    const t = tacDatos(), vistos = new Set(t.recientes);
    if (tacModo === 'fallados') {
        const id = t.fallados[0];
        if (!id) return null;
        for (let b = 4; b <= 27; b++) { const l = await franja(b); const p = l.find(x => x[0] === id); if (p) return p; }
        t.fallados.shift(); return elegirProblema();
    }
    if (tacModo === 'dia') {
        const l = await franja(Math.floor(t.rating / 100));
        return l[hashTexto(HOY) % l.length];
    }
    const objetivo = tacModo === 'rush' ? rush.dificultad : t.rating + Math.round((Math.random() - .45) * 160);
    const tema = tacModo === 'tema' ? $('#aj-tac-tema').value : '';
    for (let d = 0; d <= 6; d++) {
        const bandas = d === 0 ? [Math.floor(objetivo / 100)] : [Math.floor(objetivo / 100) - d, Math.floor(objetivo / 100) + d];
        for (const b of bandas) {
            if (b < 4 || b > 27) continue;
            const l = (await franja(b)).filter(p => !vistos.has(p[0]) && (!tema || p[4].split(' ').includes(tema)));
            if (l.length) { l.sort((a, c) => Math.abs(a[3] - objetivo) - Math.abs(c[3] - objetivo)); return l[Math.floor(Math.random() * Math.min(25, l.length))]; }
        }
    }
    return null;
}

function cabezaTactica() {
    const t = tacDatos();
    const hoy = t.historia.length && t.historia[t.historia.length - 1][0] === HOY;
    const ayer = t.historia.length > 1 ? t.historia[t.historia.length - 2][1] : null;
    const cambio = hoy && ayer !== null ? t.rating - ayer : 0;
    $('#aj-tac-cabeza').innerHTML = `<div class="aj-tac-puntaje"><div class="n">${t.rating}${t.rd > 110 ? '<span class="prov" title="Puntaje provisional: se ajusta rápido en los primeros problemas">?</span>' : ''}</div><div class="t">Puntaje de táctica${cambio ? ` <b class="${cambio > 0 ? 'text-success' : 'text-danger'}">${cambio > 0 ? '+' : ''}${cambio} hoy</b>` : ''}</div></div>
      <div class="aj-tac-dato"><b>${t.racha}</b><span>seguidos</span></div><div class="aj-tac-dato"><b>${t.dias}</b><span>días de racha</span></div>
      <div class="aj-tac-dato"><b>${t.hechos ? Math.round(100 * t.aciertos / t.hechos) : 0}%</b><span>aciertos (${t.hechos})</span></div><div class="aj-tac-dato"><b>${t.rush}</b><span>récord contrarreloj</span></div>`;
    const btn = $('[data-modo="fallados"]');
    btn.innerHTML = `<i class="fas fa-rotate"></i>Repasar fallados${t.fallados.length ? ` <span class="badge text-bg-danger">${t.fallados.length}</span>` : ''}`;
    $('[data-modo="dia"]').classList.toggle('hecho', t.dia === HOY);
    // Temas débiles
    const temas = Object.entries(t.temas).filter(([k, v]) => v[1] >= 3 && !TEMAS_GENERALES.has(k)).map(([k, v]) => ({k, a: v[0], n: v[1], p: v[0] / v[1]}));
    if (temas.length < 2) { $('#aj-tac-temas').innerHTML = ''; return; }
    temas.sort((a, b) => a.p - b.p);
    const barra = x => `<div class="aj-tema-fila" data-tema-ir="${x.k}" title="Practicar ${esc(TEMAS_ES[x.k] || x.k)}"><span>${esc(TEMAS_ES[x.k] || x.k)}</span><div class="aj-tema-barra"><i style="width:${Math.round(x.p * 100)}%;background:${x.p < .5 ? '#dc2626' : x.p < .75 ? '#ca8a04' : '#16a34a'}"></i></div><small>${Math.round(x.p * 100)}% · ${x.n}</small></div>`;
    $('#aj-tac-temas').innerHTML = `<div class="fw-semibold small mb-1">Sus temas más débiles (toque uno para practicarlo)</div>${temas.slice(0, 5).map(barra).join('')}` +
        (temas.length > 5 ? `<div class="fw-semibold small mt-2 mb-1">Sus temas más fuertes</div>${temas.slice(-3).reverse().map(barra).join('')}` : '');
}

async function siguienteProblema() {
    limpiarTiempos();
    if (tacModo === 'rush' && (!rush || rush.fin)) { pintarRush(); return; }
    $('#aj-tac-info').innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>Buscando un problema…';
    let p;
    try { p = await elegirProblema(); } catch (e) { $('#aj-tac-info').innerHTML = `<span class="text-danger">${esc(e.message)}</span>`; return; }
    if (!enTactica) return;
    if (!p) { $('#aj-tac-info').innerHTML = tacModo === 'fallados' ? '¡No tiene problemas fallados por repasar!' : 'No encontré más problemas con ese filtro. Pruebe otro tema.'; tablero.alMover = null; return; }
    const [id, fen, mov, dif, temas] = p;
    const jugadas = mov.split(' ');
    const ch = new Chess(fen);
    tac = {id, fen, jugadas, dif, temas: temas.split(' '), paso: 0, ch, fallo: false, pista: false, fin: false};
    tablero.ch = ch; tablero.ultima = null; tablero.marcas = []; tablero.flechas = []; tablero.sel = null;
    // La primera jugada es la del rival: se ve y luego le toca a usted.
    const lado = ch.turn() === 'w' ? 'b' : 'w';
    tablero.orient = lado; tablero.soloColor = lado; tablero.alMover = null; tablero.pintar();
    const temaTxt = tacModo === 'tema' ? ` · ${esc(TEMAS_ES[$('#aj-tac-tema').value] || '')}` : '';
    $('#aj-tac-info').innerHTML = `<div class="fw-bold">Juegan las ${lado === 'w' ? 'blancas' : 'negras'}: encuentre la mejor jugada.</div><div class="small text-muted">Dificultad ${dif}${temaTxt}${tacModo === 'dia' ? ' · Problema del día' : ''}</div>`;
    mensaje('');
    botonesTac();
    despues(450, () => { if (tac && tac.id === id) { jugarTac(jugadas[0]); tac.paso = 1; tablero.alMover = m => intentoTac(m); tablero.pintar(); mostrarTablero(); } });
}
const uciAMov = u => ({from: u.slice(0, 2), to: u.slice(2, 4), promotion: u[4]});
function jugarTac(u) { const r = tablero.jugar(uciAMov(u)); return r; }
function botonesTac() {
    const fin = !tac || tac.fin;
    $('[data-tac="pista"]').disabled = fin || tacModo === 'rush';
    $('[data-tac="solucion"]').disabled = fin || tacModo === 'rush';
    $('[data-tac="siguiente"]').classList.toggle('d-none', !fin);
    $('[data-tac="analizar"]').disabled = !tac;
}
function intentoTac(mov) {
    if (!tac || tac.fin) return;
    const esperada = tac.jugadas[tac.paso];
    const prueba = new Chess(tablero.ch.fen()), r = prueba.move(mov);
    const uci = r.from + r.to + (r.promotion || '');
    // Vale la jugada esperada, o cualquier otra que dé mate (como en Lichess).
    if (uci === esperada || prueba.isCheckmate()) {
        tablero.jugar(mov); tablero.marcas = [];
        tac.paso++;
        if (tac.paso >= tac.jugadas.length || prueba.isCheckmate()) return terminarTac(true);
        mensaje('¡Bien! Siga…', 'bien');
        tablero.alMover = null;
        despues(450, () => { jugarTac(tac.jugadas[tac.paso]); tac.paso++; tablero.alMover = m => intentoTac(m); tablero.pintar(); });
    } else {
        tablero.error(); tablero.pintar();
        terminarTac(false, r.san);
    }
}
function actualizarPuntaje(acierto) {
    const t = tacDatos();
    const esperado = 1 / (1 + Math.pow(10, (tac.dif - t.rating) / 400));
    const k = 16 + 48 * Math.max(0, Math.min(1, (t.rd - 50) / 250));
    const delta = Math.round(k * ((acierto ? 1 : 0) - esperado));
    t.rating = Math.max(100, Math.min(3500, t.rating + delta));
    t.rd = Math.max(50, t.rd - 12);
    return delta;
}
function anotarDia() {
    const t = tacDatos();
    if (t.ultima !== HOY) {
        const ayer = new Date(HOY + 'T12:00:00'); ayer.setDate(ayer.getDate() - 1);
        t.dias = t.ultima === ayer.toISOString().slice(0, 10) ? t.dias + 1 : 1;
        t.ultima = HOY;
    }
    const h = t.historia;
    if (h.length && h[h.length - 1][0] === HOY) h[h.length - 1][1] = t.rating; else h.push([HOY, t.rating]);
    if (h.length > 400) h.splice(0, h.length - 400);
}
function terminarTac(acierto, jugo) {
    const t = tacDatos();
    tac.fin = true; tablero.alMover = null;
    let txt = '';
    if (tacModo === 'rush') return rushResultado(acierto);
    const puntua = !tac.pista && !tac.vioSolucion && tacModo !== 'fallados' && !(tacModo === 'dia' && t.dia === HOY);
    let delta = 0;
    if (puntua) delta = actualizarPuntaje(acierto);
    t.hechos++; if (acierto) t.aciertos++;
    t.racha = acierto ? t.racha + 1 : 0; t.mejor_racha = Math.max(t.mejor_racha, t.racha);
    for (const tema of tac.temas) { if (!TEMAS_ES[tema]) continue; const v = t.temas[tema] || [0, 0]; v[1]++; if (acierto) v[0]++; t.temas[tema] = v; }
    t.recientes.push(tac.id); if (t.recientes.length > 400) t.recientes.splice(0, t.recientes.length - 400);
    if (acierto) t.fallados = t.fallados.filter(x => x !== tac.id);
    else if (!t.fallados.includes(tac.id)) { t.fallados.push(tac.id); if (t.fallados.length > 200) t.fallados.shift(); }
    if (tacModo === 'dia' && acierto) t.dia = HOY;
    anotar('t'); anotarDia(); guardar(); cabezaTactica();
    const temas = tac.temas.filter(x => TEMAS_ES[x] && !TEMAS_GENERALES.has(x)).map(x => TEMAS_ES[x]);
    const dtxt = puntua ? ` <span class="${delta >= 0 ? 'text-success' : 'text-danger'} fw-bold">${delta >= 0 ? '+' : ''}${delta}</span>` : ' <span class="text-muted small">(sin puntaje)</span>';
    setTimeout(() => Sonidos.tocar(acierto ? 'logro' : 'error'), 120);
    Voz.reaccion(acierto ? 'logro' : 'mal', acierto ? '' : 'Mire la solución para aprender el truco.');
    txt = acierto ? `<div class="fw-bold text-success"><i class="fas fa-circle-check me-1"></i>¡Resuelto!${dtxt}</div>`
        : `<div class="fw-bold text-danger"><i class="fas fa-circle-xmark me-1"></i>${jugo ? esc(jugo) + ' no es la jugada.' : 'No resuelto.'}${dtxt}</div><div class="small">Quedó en «Repasar fallados». Mire la solución para aprender el truco.</div>`;
    $('#aj-tac-info').innerHTML = txt + `<div class="small text-muted mt-1">Dificultad ${tac.dif}${temas.length ? ' · ' + temas.join(', ') : ''} · <a href="https://lichess.org/training/${encodeURIComponent(tac.id)}" target="_blank" rel="noopener noreferrer">ver en Lichess</a></div>`;
    mensaje('');
    botonesTac();
    if (!acierto) { $('[data-tac="solucion"]').disabled = false; }
    if (acierto && $('#aj-tac-auto').checked && tacModo !== 'dia' && tacModo !== 'fallados') despues(1300, () => { if (enTactica && tac && tac.fin) siguienteProblema(); });
    if (acierto && tacModo === 'fallados') despues(1300, () => { if (enTactica && tac && tac.fin) siguienteProblema(); });
}
function verSolucionTac() {
    if (!tac) return;
    const id = tac.id;
    if (!tac.fin) { tac.vioSolucion = true; terminarTac(false); }
    limpiarTiempos();
    tablero.ch = new Chess(tac.fen); tablero.ultima = null; tablero.marcas = []; tablero.pintar();
    const ch = new Chess(tac.fen), sans = [];
    try { tac.jugadas.forEach(u => sans.push(ch.move(uciAMov(u)).san)); } catch (e) { /* problema dañado: se muestra hasta donde se pueda */ }
    sans.forEach((x, k) => despues(700 * (k + 1), () => { if (tac && tac.id === id) jugarTac(tac.jugadas[k]); }));
    mensaje('Solución: ' + sans.slice(1).join(' '), '');
}
$('#aj-tac-botones').addEventListener('click', e => {
    const b = e.target.closest('[data-tac]');
    if (!b) return;
    const c = b.dataset.tac;
    if (c === 'siguiente') siguienteProblema();
    if (c === 'solucion') verSolucionTac();
    if (c === 'pista' && tac && !tac.fin) {
        const u = tac.jugadas[tac.paso];
        if (!u) return;
        tac.pista = true; tablero.marcas = [u.slice(0, 2)]; tablero.pintar();
        mensaje('Pista: mueva la pieza marcada. (Este problema ya no cuenta para el puntaje.)');
    }
    if (c === 'analizar' && tac) { anPedidoFen = tablero.ch.fen(); irA('#aj-p-analizar'); }
});
$$('.aj-tac-modos [data-modo]').forEach(b => b.addEventListener('click', () => {
    tacModo = b.dataset.modo;
    $$('.aj-tac-modos [data-modo]').forEach(x => x.classList.toggle('activo', x === b));
    $('#aj-tac-tema').classList.toggle('d-none', tacModo !== 'tema');
    $('#aj-tac-rush').classList.toggle('d-none', tacModo !== 'rush');
    if (tacModo === 'rush') { rush = null; tac = null; tablero.alMover = null; pintarRush(); $('#aj-tac-info').innerHTML = ''; botonesTac(); return; }
    rush = null;
    siguienteProblema();
}));
$('#aj-tac-tema').innerHTML = TEMAS_MENU.map(k => `<option value="${k}">${esc(TEMAS_ES[k])}</option>`).join('');
$('#aj-tac-tema').addEventListener('change', () => siguienteProblema());
$('#aj-tac-temas').addEventListener('click', e => {
    const f = e.target.closest('[data-tema-ir]');
    if (!f) return;
    if (!$(`#aj-tac-tema option[value="${f.dataset.temaIr}"]`)) $('#aj-tac-tema').insertAdjacentHTML('beforeend', `<option value="${f.dataset.temaIr}">${esc(TEMAS_ES[f.dataset.temaIr] || f.dataset.temaIr)}</option>`);
    $('#aj-tac-tema').value = f.dataset.temaIr;
    $('[data-modo="tema"]').click();
});

// Contrarreloj: 3 minutos, cada acierto sube la dificultad, 3 fallos y se acaba.
function pintarRush() {
    const t = tacDatos(), caja = $('#aj-tac-rush');
    if (!rush) {
        caja.innerHTML = `<div class="aj-rush-inicio"><div class="fw-bold">Contrarreloj: 3 minutos</div><div class="small mb-2">Resuelva todos los que pueda. Empiezan fáciles y se ponen difíciles. Con 3 fallos se acaba. Su récord: <b>${t.rush}</b>.</div>
          <button class="btn btn-primary btn-sm" data-rush="empezar"><i class="fas fa-play me-1"></i>Empezar</button></div>`;
        return;
    }
    const resto = Math.max(0, rush.hasta - Date.now());
    caja.innerHTML = `<div class="aj-rush"><span class="t ${resto < 20000 ? 'poco' : ''}">${fmtT(resto)}</span><span class="pts"><i class="fas fa-check text-success"></i> ${rush.bien}</span><span class="fallos">${'<i class="fas fa-xmark"></i>'.repeat(rush.mal)}${'<i class="far fa-circle"></i>'.repeat(3 - rush.mal)}</span></div>` +
        (rush.fin ? `<div class="aj-rush-fin"><div class="fs-4 fw-bold">${rush.bien} resueltos</div>${rush.record ? '<div class="text-success fw-bold">¡Nuevo récord!</div>' : `<div class="small">Récord: ${t.rush}</div>`}<button class="btn btn-primary btn-sm mt-2" data-rush="empezar"><i class="fas fa-rotate me-1"></i>Otra vez</button></div>` : '');
}
$('#aj-tac-rush').addEventListener('click', e => {
    if (!e.target.closest('[data-rush="empezar"]')) return;
    rush = {hasta: Date.now() + 180000, bien: 0, mal: 0, dificultad: Math.max(500, tacDatos().rating - 500), fin: false};
    clearInterval(rush.t);
    rush.t = setInterval(() => {
        if (!rush || rush.fin) return;
        if (Date.now() >= rush.hasta) finRush(); else if (enTactica) pintarRush();
    }, 250);
    pintarRush(); siguienteProblema();
});
function rushResultado(acierto) {
    if (!rush || rush.fin) return;
    if (acierto) { rush.bien++; rush.dificultad += 60; } else { rush.mal++; rush.dificultad = Math.max(400, rush.dificultad - 40); }
    tacDatos().recientes.push(tac.id); anotar('t');
    mensaje(acierto ? '¡Bien!' : 'Fallo.', acierto ? 'bien' : 'mal');
    pintarRush();
    if (rush.mal >= 3) return finRush();
    despues(acierto ? 350 : 900, () => { if (rush && !rush.fin) siguienteProblema(); });
}
function finRush() {
    if (!rush || rush.fin) return;
    rush.fin = true; clearInterval(rush.t); limpiarTiempos();
    tablero.alMover = null;
    const t = tacDatos();
    if (rush.bien > t.rush) { t.rush = rush.bien; rush.record = true; }
    anotarDia(); guardar(); cabezaTactica(); pintarRush();
    $('#aj-tac-info').innerHTML = 'Se acabó. Toque «Otra vez» para intentarlo de nuevo.';
}

function entrarTactica() {
    enTactica = true; editorFuera(); limpiarTiempos();
    cabezaTactica();
    controles('<button class="btn btn-sm btn-outline-secondary ms-auto" data-c="girar" title="Girar el tablero"><i class="fas fa-retweet"></i></button>');
    if (tacModo === 'rush') { pintarRush(); return; }
    if (tac && !tac.fin) { tablero.ch = tac.ch; tablero.orient = tac.ch.turn(); tablero.soloColor = tac.ch.turn(); tablero.alMover = m => intentoTac(m); tablero.flechas = []; tablero.pintar(); botonesTac(); return; }
    siguienteProblema();
}
function salirTactica() { enTactica = false; if (rush && !rush.fin) finRush(); }

var anPedidoFen = null;

// --- Menú «Opciones»: tablero, ayudas visuales, sonidos y voz (panel lateral con pestañas) -------------------------------
var opcTab = 'tablero';
const OPC_TABS = [['tablero', 'fa-chess-board', 'Tablero'], ['ayudas', 'fa-eye', 'Ayudas visuales'], ['sonidos', 'fa-volume-high', 'Sonidos'], ['voz', 'fa-user-tie', 'Voz']];
function opcAbierto() { return !$('#aj-estilo').classList.contains('d-none'); }
// Interruptores que viven en otras pestañas (Jugar, Analizar, Táctica): el menú los muestra y los cambia allá.
const ESPEJOS = {
    jugar: [['aj-jg-avisos', 'Avisarme si cometo un error grave'], ['aj-jg-libro', 'Decirme si voy por la teoría'], ['aj-jg-chances', 'Avisarme cuando tenga mate o una jugada ganadora'], ['aj-jg-eval', 'Mostrar quién va ganando']],
    otros: [['aj-an-vivo', 'Analizar: revisar cada jugada apenas la hago'], ['aj-tac-auto', 'Táctica: pasar solo al siguiente al acertar']]};
function pintarEstilo() {
    const muestra = (c, o) => `<span class="aj-muestra" style="--c:${c};--o:${o}"></span>`;
    const pz = (j, t, c) => j === 'clasicas' ? svgPieza(t, c) : `<img src="${(PIEZAS_URLS[j] || {})[c + t] || ''}" alt="">`;
    const sw = (attr, si, txt, ayuda) => `<label class="aj-opc-sw"><input type="checkbox" class="form-check-input" ${attr} ${si ? 'checked' : ''}><span>${txt}${ayuda ? `<small>${ayuda}</small>` : ''}</span></label>`;
    const espejo = ([id, txt]) => { const c = document.getElementById(id); return c ? sw(`data-espejo="${id}"`, c.checked, txt) : ''; };
    const zi = ZOOMS.indexOf(zoomTab);
    let cuerpo = '';
    if (opcTab === 'tablero') cuerpo = `<div class="aj-opc-tit">Casillas</div>
      <div class="aj-est-opciones">${Object.entries(COLORES).map(([k, [n, c, o]]) => `<button type="button" class="aj-est-op ${estilo.casillas === k ? 'activo' : ''}" data-casillas="${k}">${muestra(c, o)}<span>${n}</span></button>`).join('')}
        <label class="aj-est-op ${estilo.casillas === 'propio' ? 'activo' : ''}" title="Escoja sus colores"><span class="d-flex gap-1"><input type="color" data-propio="claro" value="${estilo.claro || '#f5f0e1'}"><input type="color" data-propio="oscuro" value="${estilo.oscuro || '#6b8e5a'}"></span><span>Mis colores</span></label></div>
      <div class="aj-opc-tit">Piezas</div>
      <div class="aj-est-opciones">${JUEGOS_PIEZAS.map(([k, n]) => `<button type="button" class="aj-est-op pz ${estilo.piezas === k ? 'activo' : ''}" data-piezas="${k}"><span class="aj-est-pz">${pz(k, 'k', 'w')}${pz(k, 'n', 'b')}</span><span>${n}</span></button>`).join('')}</div>
      <div class="aj-opc-tit">Tamaño del tablero</div>
      <div class="d-flex align-items-center gap-2"><button type="button" class="btn btn-sm btn-outline-secondary" data-opc-zoom="-1" ${zi <= 0 ? 'disabled' : ''} aria-label="Achicar"><i class="fas fa-magnifying-glass-minus"></i></button>
        <b style="min-width:3.2em;text-align:center">${Math.round(zoomTab * 100)}%</b>
        <button type="button" class="btn btn-sm btn-outline-secondary" data-opc-zoom="1" ${zi >= ZOOMS.length - 1 ? 'disabled' : ''} aria-label="Agrandar"><i class="fas fa-magnifying-glass-plus"></i></button>
        <button type="button" class="btn btn-sm btn-link" data-opc-zoom="0">Normal</button></div>
      <div class="aj-opc-tit">En el tablero</div>
      ${sw('data-est="coords"', estilo.coords, 'Mostrar letras y números')}
      ${sw('data-est="ultima"', estilo.ultima, 'Resaltar la última jugada')}
      <div class="aj-creditos">Piezas Staunton (Mérida): Armando Hernández Marroquín, licencia GPL. Chessnut: Alexis Luengas, licencia Apache 2.0. Ambas vía Lichess.</div>`;
    else if (opcTab === 'ayudas') cuerpo = `<div class="aj-opc-tit">Sobre el tablero</div>
      ${sw('data-est="destinos"', estilo.destinos, 'Marcar a dónde puede ir la pieza', 'Puntos en las casillas a las que puede ir la pieza que toca.')}
      ${sw('data-opc-mapa', verMapa, 'Mapa de la posición', 'Quién controla cada casilla, piezas sin defensa y puestos fuertes.')}
      ${sw('data-est="celebrar"', estilo.celebrar, 'Celebrar las jugadas brillantes', 'El tablero brilla y suena cuando hace una jugada brillante.')}
      ${sw('data-opc-pos', posAbierto, 'Mostrar abierto el balance de la posición', 'Material, centro, movilidad, rey y peones, en Analizar.')}
      <div class="aj-opc-tit">Mientras juega con la computadora</div>
      ${ESPEJOS.jugar.map(espejo).join('')}
      <div class="aj-opc-tit">Analizar y táctica</div>
      ${ESPEJOS.otros.map(espejo).join('')}`;
    else if (opcTab === 'sonidos') cuerpo = `${sw('data-est="silencio"', estilo.silencio, 'Silenciar todo', 'Apaga todos los sonidos de una vez.')}
      <div class="aj-opc-tit">Cuándo sonar</div>
      <div class="d-flex flex-wrap gap-3 small aj-est-sonidos">
        <label><input type="checkbox" class="form-check-input me-1" data-est="sonido" ${estilo.sonido ? 'checked' : ''}>Al mover y capturar</label>
        <label><input type="checkbox" class="form-check-input me-1" data-est="sonido_jaque" ${estilo.sonido_jaque ? 'checked' : ''}>Jaque y jaque mate</label>
        <label><input type="checkbox" class="form-check-input me-1" data-est="sonido_entreno" ${estilo.sonido_entreno ? 'checked' : ''}>Entrenamiento (bien, imprecisión, error, resuelto)</label>
      </div>
      <div class="d-flex flex-wrap align-items-center gap-2 mt-1 small">
        <span>Tipo:</span>${[['madera', 'Madera'], ['suave', 'Suave'], ['electronico', 'Electrónico']].map(([k, n]) => `<button type="button" class="aj-est-op py-1 ${estilo.sonido_juego === k ? 'activo' : ''}" data-sonido-juego="${k}">${n}</button>`).join('')}
        <label class="d-flex align-items-center gap-1 ms-2">Volumen <input type="range" min="0" max="100" step="5" value="${estilo.volumen}" data-est-volumen style="width:110px"></label>
      </div>
      <div class="d-flex flex-wrap gap-1 mt-1">${[['mover', 'Mover'], ['captura', 'Captura'], ['jaque', 'Jaque'], ['mate', 'Mate'], ['bien', 'Bien'], ['imprecision', 'Imprecisión'], ['error', 'Error'], ['logro', 'Resuelto']].map(([k, n]) => `<button type="button" class="btn btn-sm btn-outline-secondary py-0" data-probar="${k}"><i class="fas fa-play me-1"></i>${n}</button>`).join('')}</div>`;
    else cuerpo = `${Voz.disponible() ? `<label class="small"><input type="checkbox" class="form-check-input me-1" data-est="voz" ${estilo.voz ? 'checked' : ''}>Que el entrenador lea en voz alta las explicaciones y los avisos</label>
      <div class="aj-est-opciones mt-1">${Object.entries(ENTRENADORES).map(([k, e]) => `<button type="button" class="aj-est-op aj-entrenador ${estilo.entrenador === k ? 'activo' : ''}" data-entrenador="${k}"><b>${e.nombre}</b><span>${e.desc}</span></button>`).join('')}</div>
      <div class="d-flex flex-wrap align-items-center gap-2 mt-1 small">
        <label class="d-flex align-items-center gap-1">Voz <select class="form-select form-select-sm py-0" data-voz-nombre style="max-width:260px"><option value="">Automática (la mejor en español)</option>${vocesEspanol().map(v => `<option value="${esc(v.name)}" ${estilo.voz_nombre === v.name ? 'selected' : ''}>${esc(v.name)} · ${esc(v.lang)}</option>`).join('')}</select></label>
        <label class="d-flex align-items-center gap-1">Velocidad <input type="range" min="60" max="160" step="10" value="${estilo.voz_vel}" data-voz-vel style="width:100px"></label>
        <label><input type="checkbox" class="form-check-input me-1" data-est="voz_jugadas" ${estilo.voz_jugadas ? 'checked' : ''}>Decir las jugadas de la computadora</label>
        <button type="button" class="btn btn-sm btn-outline-primary py-0" data-voz-probar><i class="fas fa-play me-1"></i>Escuchar</button>
      </div>
      <div class="text-muted" style="font-size:.75rem">Usa las voces instaladas en este equipo o celular. ${vocesEspanol().length ? `Hay ${vocesEspanol().length} voces en español.` : 'Si la lista sale vacía, espere un momento o instale voces en español en la configuración del equipo.'} En Microsoft Edge salen voces «naturales» muy buenas.</div>`
        : '<div class="small text-muted">Este navegador no puede leer en voz alta.</div>'}`;
    $('#aj-estilo').innerHTML = `<div class="aj-opc-cab"><b class="me-auto"><i class="fas fa-sliders me-1"></i>Opciones</b>
        <button class="btn-close" type="button" data-est="cerrar" aria-label="Cerrar"></button></div>
      <div class="aj-opc-tabs" role="tablist">${OPC_TABS.map(([k, i, n]) => `<button type="button" role="tab" aria-selected="${opcTab === k}" class="${opcTab === k ? 'activo' : ''}" data-opc-tab="${k}"><i class="fas ${i}"></i><span>${n}</span></button>`).join('')}</div>
      <div class="aj-opc-cuerpo">${cuerpo}</div>`;
}
function guardarEstilo() {
    progreso.juego = progreso.juego || {};
    progreso.juego.estilo = Object.assign({}, estilo);
    Sonidos.configurar(estilo); Voz.configurar(estilo); pintarBotonSonido(); pintarBotonVoz();
    aplicarColores(); tablero.pintar(); pintarEstilo(); guardar();
}
// El tablero queda fijo debajo de la barra superior del sitio: se mide su altura real (cambia según la cuenta y la pantalla).
function medirCabecera() {
    let fondo = 0;
    document.querySelectorAll('body > *, body > * > *').forEach(n => {
        if (raiz.contains(n) || n.contains(raiz)) return;
        const st = getComputedStyle(n), r = n.getBoundingClientRect();
        if ((st.position === 'fixed' || st.position === 'sticky') && r.top <= 2 && r.height > 20 && r.height < 200 && r.width > innerWidth / 2) fondo = Math.max(fondo, r.bottom);
    });
    raiz.style.setProperty('--aj-cab', Math.round(fondo) + 'px');
}
medirCabecera(); addEventListener('resize', medirCabecera); setTimeout(medirCabecera, 800);
// Acceso a «Tablero y piezas» también desde las pestañas (siempre visible arriba).
document.querySelector('.aj-pestanas').insertAdjacentHTML('beforeend', '<li class="nav-item"><button class="nav-link aj-pestana-estilo" type="button" id="aj-estilo-pestana" title="Opciones: tablero y piezas, ayudas visuales, sonidos y voz"><i class="fas fa-sliders me-1"></i>Opciones</button></li>');
$('#aj-estilo-pestana').addEventListener('click', () => abrirOpciones(true));
// Al lado de «Estilo»: subir de una vez un entrenamiento completo (.zip con capítulos) o ejercicios (.pgn / .txt).
document.querySelector('.aj-pestanas').insertAdjacentHTML('beforeend', '<li class="nav-item"><button class="nav-link aj-pestana-subir" type="button" id="aj-subir-pestana" title="Suba un plan de entrenamiento (.zip) o un archivo de ejercicios (.pgn, .txt); queda solo para usted"><i class="fas fa-cloud-arrow-up me-1"></i>Subir entrenamiento o ejercicios</button></li>');
$('#aj-subir-pestana').addEventListener('click', () => {
    const tab = document.querySelector('[data-bs-target="#aj-p-subir"]');
    if (tab) (window.bootstrap && bootstrap.Tab ? bootstrap.Tab.getOrCreateInstance(tab).show() : tab.click());
    $('#aj-imp-archivo').click();
    setTimeout(() => $('#aj-imp-estado').scrollIntoView({behavior: 'smooth', block: 'center'}), 200);
});
function abrirOpciones(abrir, tab) {
    if (tab) opcTab = tab;
    if (abrir) {
        // Encima de todo: en la página va al final del <body> (la barra del sitio no lo tapa); en pantalla completa, dentro de ella.
        const casa = document.fullscreenElement || document.webkitFullscreenElement || (raiz.classList.contains('completa') ? raiz : document.body);
        if ($('#aj-estilo').parentNode !== casa) casa.append($('#aj-opc-fondo'), $('#aj-estilo'));
        pintarEstilo();
    }
    $('#aj-estilo').classList.toggle('d-none', !abrir);
    $('#aj-opc-fondo').classList.toggle('d-none', !abrir);
    $('#aj-estilo-btn').setAttribute('aria-expanded', String(abrir));
    if (abrir) { const b = $('#aj-estilo .aj-opc-tabs .activo'); if (b) b.focus(); }
}
$('#aj-estilo-btn').addEventListener('click', () => abrirOpciones(!opcAbierto()));
$('#aj-opc-fondo').addEventListener('click', () => abrirOpciones(false));
document.addEventListener('keydown', e => { if (e.key === 'Escape' && opcAbierto()) { e.stopPropagation(); abrirOpciones(false); } }, true);
// «Revisar cada jugada» (Analizar) y «Seguir solo al acertar» (Táctica) se recuerdan en este equipo.
['aj-an-vivo', 'aj-tac-auto'].forEach(id => {
    const c = $('#' + id);
    try { const v = localStorage.getItem(id); if (v !== null) c.checked = v === '1'; } catch (_) {}
    c.addEventListener('change', () => { try { localStorage.setItem(id, c.checked ? '1' : '0'); } catch (_) {} });
});
// Botón rápido para silenciar todo (al lado de «Tablero y piezas»).
$('#aj-estilo-btn').insertAdjacentHTML('afterend', '<button class="btn btn-sm btn-outline-secondary" id="aj-sonido-btn" type="button"></button>');
function pintarBotonSonido() {
    const b = $('#aj-sonido-btn'); if (!b) return;
    b.innerHTML = `<i class="fas ${estilo.silencio ? 'fa-volume-xmark' : 'fa-volume-high'}"></i>`;
    b.title = estilo.silencio ? 'Sonidos apagados: toque para activarlos' : 'Sonidos activos: toque para silenciar';
    b.setAttribute('aria-label', b.title); b.classList.toggle('apagado', !!estilo.silencio);
}
pintarBotonSonido();
// Botón del entrenador con voz (al lado del parlante).
$('#aj-sonido-btn').insertAdjacentHTML('afterend', '<button class="btn btn-sm btn-outline-secondary" id="aj-voz-btn" type="button"></button>');
function pintarBotonVoz() {
    const b = $('#aj-voz-btn'); if (!b) return;
    if (!Voz.disponible()) { b.hidden = true; return; }
    const e = ENTRENADORES[estilo.entrenador] || ENTRENADORES.ana;
    b.innerHTML = `<i class="fas ${estilo.voz ? 'fa-comment-dots' : 'fa-comment-slash'} me-1"></i><span>${estilo.voz ? e.nombre : 'Voz'}</span>`;
    b.title = estilo.voz ? `${e.nombre} le explica en voz alta: toque para callarlo` : 'Entrenador con voz: toque para que le explique en voz alta';
    b.classList.toggle('activo', !!estilo.voz);
}
function saludoEntrenador(forzar) {
    const e = ENTRENADORES[estilo.entrenador] || ENTRENADORES.ana;
    Voz.decir(`Hola, soy ${e.nombre}. Le voy a explicar las jugadas. Por ejemplo: caballo f3 desarrolla una pieza y controla el centro.`, {forzar});
}
pintarBotonVoz();
$('#aj-voz-btn').addEventListener('click', () => { estilo.voz = !estilo.voz; guardarEstilo(); if (estilo.voz) saludoEntrenador(); else Voz.callar(); });
if ('speechSynthesis' in window) speechSynthesis.addEventListener?.('voiceschanged', () => { if (opcAbierto() && opcTab === 'voz') pintarEstilo(); });
$('#aj-sonido-btn').addEventListener('click', () => { estilo.silencio = !estilo.silencio; guardarEstilo(); if (!estilo.silencio) Sonidos.tocar('mover'); });
$('#aj-estilo').addEventListener('click', e => {
    const tb = e.target.closest('[data-opc-tab]');
    if (tb) { opcTab = tb.dataset.opcTab; pintarEstilo(); const n = $(`#aj-estilo [data-opc-tab="${opcTab}"]`); if (n) n.focus(); return; }
    const zb = e.target.closest('[data-opc-zoom]');
    if (zb) { const d = +zb.dataset.opcZoom, i = ZOOMS.indexOf(zoomTab); return ponerZoom(d === 0 ? 1 : ZOOMS[Math.max(0, Math.min(ZOOMS.length - 1, i + d))]); }
    const pr = e.target.closest('[data-probar]');
    if (pr) return Sonidos.tocar(pr.dataset.probar, {forzar: true});
    const en = e.target.closest('[data-entrenador]');
    if (en) { estilo.entrenador = en.dataset.entrenador; estilo.voz = true; guardarEstilo(); return saludoEntrenador(); }
    if (e.target.closest('[data-voz-probar]')) return saludoEntrenador(true);
    const sj = e.target.closest('[data-sonido-juego]');
    if (sj) { estilo.sonido_juego = sj.dataset.sonidoJuego; guardarEstilo(); return Sonidos.tocar('captura', {forzar: true}); }
    const b = e.target.closest('[data-casillas],[data-piezas],[data-est="cerrar"]');
    if (!b) return;
    if (b.dataset.est === 'cerrar') return abrirOpciones(false);
    if (b.dataset.casillas) estilo.casillas = b.dataset.casillas;
    if (b.dataset.piezas) estilo.piezas = b.dataset.piezas;
    guardarEstilo();
});
$('#aj-estilo').addEventListener('input', e => {
    const c = e.target.closest('[data-propio]');
    if (!c) return;
    estilo.casillas = 'propio'; estilo[c.dataset.propio] = c.value;
    estilo.claro = estilo.claro || '#f5f0e1'; estilo.oscuro = estilo.oscuro || '#6b8e5a';
    aplicarColores();
});
$('#aj-estilo').addEventListener('change', e => {
    const es = e.target.closest('[data-espejo]');
    if (es) { const c = document.getElementById(es.dataset.espejo); if (c) { c.checked = es.checked; c.dispatchEvent(new Event('change', {bubbles: true})); } return; }
    if (e.target.matches('[data-opc-mapa]')) return ponerMapa(e.target.checked);
    if (e.target.matches('[data-opc-pos]')) {
        posAbierto = e.target.checked;
        try { localStorage.setItem('aj-pos', posAbierto ? '1' : '0'); } catch (_) {}
        document.querySelectorAll('details.aj-pos').forEach(d => { d.open = posAbierto; });
        return;
    }
    if (e.target.closest('[data-propio]')) return guardarEstilo();
    if (e.target.matches('[data-voz-nombre]')) { estilo.voz_nombre = e.target.value; guardarEstilo(); return saludoEntrenador(true); }
    if (e.target.matches('[data-voz-vel]')) { estilo.voz_vel = +e.target.value; guardarEstilo(); return saludoEntrenador(true); }
    if (e.target.matches('[data-est-volumen]')) { estilo.volumen = +e.target.value; guardarEstilo(); return Sonidos.tocar('mover', {forzar: true}); }
    const c = e.target.closest('[data-est]');
    if (c) { estilo[c.dataset.est] = c.checked; guardarEstilo(); }
});

// El plan se pinta al final, cuando ya están los temas de táctica y los finales que menciona.
if ($('#aj-p-plan').classList.contains('active')) entrarPlan(); else pintarPlan();

// Logros: revisa al abrir (la primera vez solo cuenta los que ya tenía).
setTimeout(() => { try { revisarLogros(); } catch (e) { /* sin logros */ } }, 2500);
