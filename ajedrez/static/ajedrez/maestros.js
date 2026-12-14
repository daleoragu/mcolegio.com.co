/* Base de partidas de maestros del entrenador de ajedrez de mcolegio.
   Datos (ver maestros/LEEME-maestros.txt): partidas de jugadores de 2500 o más de las transmisiones de Lichess
   (CC BY-SA 4.0), nombres de aperturas de lichess-org/chess-openings (CC0) y partidas clásicas famosas.
   Todo corre en el navegador: las partidas de la persona no salen de su equipo para buscar las parecidas.

   - explorar(fen): qué jugaron los maestros en esa posición y cómo les fue.
   - nombreApertura(fens): el nombre de la apertura (el más profundo del camino).
   - porCamino(fens, sans): hasta dónde la partida fue igual a partidas de maestros y dónde se salió.
   - porPosicion(fens): partidas con posiciones parecidas (peones, reyes y material), aunque llegaran por otro camino.
   - partida(id): una partida de maestros completa. clasicas(): las partidas famosas comentadas. */
import { Chess } from './chess.js';

function fnv(s, h = 0x811c9dc5) {
    for (let i = 0; i < s.length; i++) { h ^= s.charCodeAt(i); h = Math.imul(h, 0x01000193) >>> 0; }
    return h >>> 0;
}
// La misma clave que usa el programa que armó la base (piezas, turno y enroques).
export function clave(fen) {
    const s = fen.split(' ').slice(0, 3).join(' ');
    return fnv(s).toString(16).padStart(8, '0') + (fnv(s, 0x050c5d1f) & 0xffff).toString(16).padStart(4, '0');
}

const URLS = (() => { try { return JSON.parse(document.getElementById('aj-maestros-urls').textContent); } catch (e) { return null; } })();
const cache = {};
const traer = (nombre, tipo) => {
    if (!URLS || !URLS[nombre]) return Promise.reject(new Error('La base de maestros no está instalada.'));
    if (!cache[nombre]) {
        cache[nombre] = fetch(URLS[nombre]).then(r => { if (!r.ok) throw new Error('No se pudo cargar la base de maestros.'); return tipo === 'bin' ? r.arrayBuffer() : r.json(); });
        cache[nombre].catch(() => { delete cache[nombre]; });
    }
    return cache[nombre];
};

export const Maestros = {
    hay: () => !!URLS,
    arbol: () => traer('arbol'),
    nombres: () => traer('nombres'),

    async explorar(fen) {
        const [a, nom] = await Promise.all([this.arbol(), this.nombres()]);
        return this._explorar(a, nom, fen);
    },
    _explorar(a, nom, fen) {
        const k = clave(fen), movs = a.nodos[k];
        if (!movs) return {total: 0, jugadas: [], tops: [], nombre: nom[k] || ''};
        const blancas = fen.split(' ')[1] === 'w';
        const jugadas = movs.map(([san, w, d, b]) => {
            const n = w + d + b;
            return {san, n, w, d, b, puntos: n ? Math.round(100 * ((blancas ? w : b) + d / 2) / n) : 0};
        });
        const total = jugadas.reduce((s, j) => s + j.n, 0);
        jugadas.forEach(j => { j.pct = Math.round(100 * j.n / total); });
        // La que mejor resultado da (con suficientes partidas para fiarse).
        const fiables = jugadas.filter(j => j.n >= Math.max(8, total * 0.05));
        const mejor = fiables.slice().sort((x, y) => y.puntos - x.puntos)[0];
        if (mejor) mejor.mejor = true;
        return {total, jugadas, tops: a.tops[k] || [], nombre: nom[k] || ''};
    },

    async nombreApertura(fens) {
        const nom = await this.nombres();
        let n = '';
        fens.forEach(f => { const x = nom[clave(f)]; if (x) n = x; });
        return n;
    },

    // Hasta qué jugada la partida sigue el camino de los maestros. fens[0] es la posición inicial.
    async porCamino(fens, sans) {
        const [a, nom] = await Promise.all([this.arbol(), this.nombres()]);
        let d = -1, nombre = '';
        for (let i = 0; i < fens.length; i++) {
            const k = clave(fens[i]);
            if (nom[k]) nombre = nom[k];
            if (!a.nodos[k]) break;
            d = i;
            if (i >= sans.length || !a.nodos[k].some(m => m[0] === sans[i])) break;
        }
        if (d < 0) return {profundidad: -1, nombre};
        const aqui = this._explorar(a, nom, fens[d]);
        const jugo = sans[d] || null;
        const enLibro = jugo && aqui.jugadas.find(j => j.san === jugo);
        return {profundidad: d, nombre, aqui, jugo, enLibro: enLibro || null, tops: aqui.tops};
    },

    async partida(id) {
        const a = await this.arbol();
        const lote = Math.floor(id / a.lote), nombre = 'p' + String(lote).padStart(3, '0');
        const filas = await traer(nombre);
        const f = filas[id % a.lote];
        if (!f) return null;
        const [blancas, negras, eloB, eloN, ano, evento, res, tituloB, tituloN, jugadas] = f;
        return {id, blancas, negras, eloB, eloN, ano, evento, res, tituloB, tituloN, sans: jugadas.split(' ')};
    },

    // Una partida al azar que terminó con ganador y es larga (para «Adivine la jugada del maestro»).
    async azar() {
        const a = await this.arbol(), n = a.mostradas || a.lote;
        let pg = null;
        for (let i = 0; i < 12; i++) {
            pg = await this.partida(Math.floor(Math.random() * n)).catch(() => null);
            if (pg && pg.res !== '1/2-1/2' && pg.sans.length >= 40) return pg;
        }
        return pg;
    },

    async clasicas() {
        const lista = await traer('clasicas');
        lista.forEach(c => { if (!c.sans) c.sans = c.jugadas.split(' '); });
        return lista;
    },

    // Partidas con posiciones parecidas. fens: las posiciones de la partida de la persona (fens[0] = inicial).
    async porPosicion(fens, {cuantas = 5, desde = 12, sin = []} = {}) {
        const buf = await traer('estructuras', 'bin');
        const v = new DataView(buf), n = Math.floor(buf.byteLength / 19);
        const mias = [];
        for (let p = desde; p < fens.length && p <= 70; p += 1) mias.push(Object.assign(firma(fens[p]), {p}));
        const clas = await this.clasicas().catch(() => []);
        if (!mias.length) return [];
        const mejores = new Map();
        const comparar = (id, ply, f, famosa) => {
            let s = Infinity, mu = null;
            for (const u of mias) {
                const x = distancia(u, f) + Math.abs(ply - u.p) / 6 - Math.min(u.p, 40) / 20;   // mejor si se parece más adelante
                if (x < s) { s = x; mu = u; }
            }
            s += (typeof id === 'number' ? id : 0) / 1e6;     // empate: primero las de más nivel
            const prev = mejores.get(id);
            if (!prev || s < prev.s) mejores.set(id, {id, ply, uply: mu.p, s, famosa, detalle: detalle(mu, f)});
        };
        const f = {};
        for (let i = 0; i < n; i++) {
            const o = i * 19;
            f.w0 = v.getUint16(o + 3, true); f.w1 = v.getUint16(o + 5, true); f.w2 = v.getUint16(o + 7, true);
            f.b0 = v.getUint16(o + 9, true); f.b1 = v.getUint16(o + 11, true); f.b2 = v.getUint16(o + 13, true);
            f.kw = v.getUint8(o + 15); f.kb = v.getUint8(o + 16); f.mat = v.getUint16(o + 17, true);
            comparar(v.getUint16(o, true), v.getUint8(o + 2), f, false);
        }
        // Las clásicas famosas también cuentan (con todas sus posiciones).
        clas.forEach(c => {
            const ch = new Chess();
            c.sans.forEach((s, k) => { ch.move(s); if (k + 1 >= 10) comparar('c:' + c.id, k + 1, firma(ch.fen()), true); });
        });
        sin.forEach(id => mejores.delete(id));
        return [...mejores.values()].sort((x, y) => x.s - y.s).slice(0, cuantas)
            .map(r => Object.assign(r, {parecido: Math.max(0, Math.min(99, Math.round(100 - (r.s + Math.min(r.uply, 40) / 20) * 5)))}))
            .filter(r => r.parecido >= 55);
    },
};

// --- Firma de una posición: peones de cada bando (filas 2 a 7), reyes y material --------------------------------------
const POP = new Uint8Array(65536);
for (let i = 1; i < 65536; i++) POP[i] = POP[i >> 1] + (i & 1);
export function firma(fen) {
    const filas = fen.split(' ')[0].split('/');
    let w = [0, 0, 0], b = [0, 0, 0], kw = 0, kb = 0;
    const cuenta = {w: {q: 0, r: 0, b: 0, n: 0}, b: {q: 0, r: 0, b: 0, n: 0}};
    filas.forEach((fila, r) => {
        let c = 0;
        for (const ch of fila) {
            if (/\d/.test(ch)) { c += +ch; continue; }
            const sq = (7 - r) * 8 + c, col = ch === ch.toUpperCase() ? 'w' : 'b', t = ch.toLowerCase();
            if (t === 'p' && sq >= 8 && sq < 56) { const bit = sq - 8, arr = col === 'w' ? w : b; arr[bit >> 4] |= 1 << (bit & 15); }
            else if (t === 'k') { if (col === 'w') kw = sq; else kb = sq; }
            else if (cuenta[col][t] !== undefined) cuenta[col][t]++;
            c++;
        }
    });
    const m = col => ['q', 'r', 'b', 'n'].reduce((s, t, k) => s | (Math.min(3, cuenta[col][t]) << (2 * k)), 0);
    return {w0: w[0], w1: w[1], w2: w[2], b0: b[0], b1: b[1], b2: b[2], kw, kb, mat: m('w') | (m('b') << 8)};
}
const lado = sq => { const f = sq & 7; return f <= 2 ? 0 : f >= 5 ? 2 : 1; };
function peones(a, f) {
    return POP[a.w0 ^ f.w0] + POP[a.w1 ^ f.w1] + POP[a.w2 ^ f.w2] + POP[a.b0 ^ f.b0] + POP[a.b1 ^ f.b1] + POP[a.b2 ^ f.b2];
}
function material(a, f) {
    let s = 0;
    for (let k = 0; k < 8; k++) s += Math.abs(((a.mat >> (2 * k)) & 3) - ((f.mat >> (2 * k)) & 3));
    return s;
}
function distancia(a, f) {
    const reyes = (lado(a.kw) !== lado(f.kw) ? 3 : 0) + (lado(a.kb) !== lado(f.kb) ? 3 : 0);
    return peones(a, f) + reyes + material(a, f) * 2;
}
function detalle(a, f) {
    const p = peones(a, f), m = material(a, f);
    return {peones: p, reyes: lado(a.kw) === lado(f.kw) && lado(a.kb) === lado(f.kb), material: m === 0};
}
