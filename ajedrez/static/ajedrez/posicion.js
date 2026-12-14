// Rasgos de la posición más allá del material: jugadas disponibles, centro, espacio, desarrollo, seguridad del rey,
// estructura de peones, actividad de las piezas y piezas sin defensa. Sirve para explicar POR QUÉ una jugada es mala
// (o buena) y de dónde viene una ventaja, en palabras.
import { Chess } from './chess.js';

const VAL = {p: 1, n: 3, b: 3, r: 5, q: 9, k: 0};
export const NOMBRE = {p: 'peón', n: 'caballo', b: 'alfil', r: 'torre', q: 'dama', k: 'rey'};
const casilla = (f, r) => 'abcdefgh'[f] + (r + 1);
const dentro = (f, r) => f >= 0 && f < 8 && r >= 0 && r < 8;
const otro = c => c === 'w' ? 'b' : 'w';
const DIRS = {n: [[1, 2], [2, 1], [-1, 2], [-2, 1], [1, -2], [2, -1], [-1, -2], [-2, -1]], b: [[1, 1], [1, -1], [-1, 1], [-1, -1]], r: [[1, 0], [-1, 0], [0, 1], [0, -1]]};
DIRS.q = DIRS.b.concat(DIRS.r); DIRS.k = DIRS.q;

function leer(fen) {
    const t = Array.from({length: 8}, () => Array(8).fill(null));     // t[columna][fila]
    fen.split(' ')[0].split('/').forEach((fila, i) => {
        let f = 0;
        for (const ch of fila) {
            if (/\d/.test(ch)) f += +ch;
            else { t[f][7 - i] = {t: ch.toLowerCase(), c: ch === ch.toUpperCase() ? 'w' : 'b'}; f++; }
        }
    });
    return t;
}
function ataques(t, f, r) {
    const p = t[f][r], out = [];
    if (p.t === 'p') { const d = p.c === 'w' ? 1 : -1; for (const df of [-1, 1]) if (dentro(f + df, r + d)) out.push([f + df, r + d]); return out; }
    const lejos = p.t === 'b' || p.t === 'r' || p.t === 'q';
    for (const [df, dr] of DIRS[p.t]) {
        let x = f + df, y = r + dr;
        while (dentro(x, y)) { out.push([x, y]); if (!lejos || t[x][y]) break; x += df; y += dr; }
    }
    return out;
}

const cache = new Map();
// Rasgos de cada bando ({w, b}) en una posición.
export function rasgos(fen) {
    if (cache.has(fen)) return cache.get(fen);
    const t = leer(fen), turno = fen.split(' ')[1], jugada = +fen.split(' ')[5] || 1;
    const att = {w: [], b: []}, piezas = [];
    for (const c of 'wb') att[c] = Array.from({length: 8}, () => Array.from({length: 8}, () => []));
    for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) {
        const p = t[f][r];
        if (!p) continue;
        piezas.push(Object.assign({f, r}, p));
        for (const [x, y] of ataques(t, f, r)) att[p.c][x][y].push(p.t);
    }
    // Jugadas legales de cada bando (al que no le toca se le «presta» el turno).
    const legales = {w: null, b: null};
    try { legales[turno] = new Chess(fen).moves().length; } catch (e) { /* posición rara */ }
    try { const x = fen.split(' '); x[1] = otro(turno); x[3] = '-'; legales[otro(turno)] = new Chess(x.join(' ')).moves().length; } catch (e) { /* idem */ }
    const res = {jugada, turno};
    for (const c of ['w', 'b']) {
        const e = otro(c), mias = piezas.filter(p => p.c === c), suyas = piezas.filter(p => p.c === e);
        const rel = r => c === 'w' ? r : 7 - r;               // fila contada desde su lado (0 = primera)
        const x = {mat: 0, legales: legales[c]};
        mias.forEach(p => { x.mat += VAL[p.t]; });
        // Movilidad segura: casillas a las que van sus piezas sin caer en un peón rival.
        x.movil = 0;
        for (const p of mias) if ('nbrq'.includes(p.t)) for (const [a, b] of ataques(t, p.f, p.r)) {
            const o = t[a][b];
            if ((o && o.c === c) || att[e][a][b].includes('p')) continue;
            x.movil++;
        }
        if (x.legales === null) x.legales = x.movil;
        // Centro: d4, e4, d5, e5 (control y peones) y el centro ampliado c3-f6.
        x.centro = 0;
        for (let a = 2; a <= 5; a++) for (let b = 2; b <= 5; b++) {
            const nucleo = (a === 3 || a === 4) && (b === 3 || b === 4), o = t[a][b];
            if (nucleo) { x.centro += Math.min(2, att[c][a][b].length) * 2; if (o && o.c === c) x.centro += o.t === 'p' ? 3 : 1; }
            else x.centro += Math.min(1, att[c][a][b].length);
        }
        // Espacio: casillas del campo rival (filas 5 a 7 desde su lado) que controla sin que las cubra un peón rival.
        x.espacio = 0;
        for (let a = 0; a < 8; a++) for (let b = 0; b < 8; b++) if (rel(b) >= 4 && rel(b) <= 6 && att[c][a][b].length && !att[e][a][b].includes('p')) x.espacio++;
        // Desarrollo (solo cuenta en la apertura).
        const inicio = c === 'w' ? ['b1', 'g1', 'c1', 'f1'] : ['b8', 'g8', 'c8', 'f8'];
        x.sinSacar = mias.filter(p => (p.t === 'n' || p.t === 'b') && inicio.includes(casilla(p.f, p.r))).length;
        const rey = mias.find(p => p.t === 'k');
        x.enrocado = !!rey && rel(rey.r) === 0 && (rey.f >= 6 || rey.f <= 2);
        x.reyCasa = rey ? casilla(rey.f, rey.r) : '';
        // Seguridad del rey: peones delante, columnas abiertas al lado y ataques rivales alrededor.
        x.escudo = 0; x.abiertas = 0; x.ataqueRey = 0;
        if (rey) {
            const d = c === 'w' ? 1 : -1;
            for (let a = rey.f - 1; a <= rey.f + 1; a++) {
                if (a < 0 || a > 7) continue;
                let tiene = false;
                for (let b = 0; b < 8; b++) { const o = t[a][b]; if (o && o.t === 'p' && o.c === c) tiene = true; }
                if (!tiene) x.abiertas++;
                for (const k of [1, 2]) { const b = rey.r + d * k; if (dentro(a, b) && t[a][b] && t[a][b].t === 'p' && t[a][b].c === c) { x.escudo++; break; } }
            }
            for (let a = rey.f - 1; a <= rey.f + 1; a++) for (let b = rey.r - 1; b <= rey.r + 1; b++) if (dentro(a, b)) x.ataqueRey += att[e][a][b].filter(z => z !== 'k').length;
        }
        const fuerzaRival = suyas.filter(p => 'nbrq'.includes(p.t)).reduce((s, p) => s + VAL[p.t], 0);
        const damaRival = suyas.some(p => p.t === 'q');
        const centroSinEnroque = rey && !x.enrocado && rey.f >= 3 && rey.f <= 5 && damaRival && jugada >= 10 ? 2 : 0;
        x.peligro = rey ? Math.round((x.ataqueRey + (3 - Math.min(3, x.escudo)) * 1.5 + x.abiertas * 1.5 + centroSinEnroque) * Math.min(1, fuerzaRival / 20) * 10) / 10 : 0;
        // Peones: doblados, aislados y pasados.
        const cols = Array(8).fill(0), colsR = Array(8).fill(0);
        mias.filter(p => p.t === 'p').forEach(p => cols[p.f]++);
        suyas.filter(p => p.t === 'p').forEach(p => colsR[p.f]++);
        x.doblados = cols.reduce((s, n) => s + Math.max(0, n - 1), 0);
        x.aislados = mias.filter(p => p.t === 'p' && !cols[p.f - 1] && !cols[p.f + 1]).length;
        x.pasados = mias.filter(p => p.t === 'p' && !suyas.some(q => q.t === 'p' && Math.abs(q.f - p.f) <= 1 && rel(q.r) > rel(p.r)))
            .map(p => ({casa: casilla(p.f, p.r), fila: rel(p.r) + 1}));
        // Actividad: torres en columnas abiertas o en la 7.ª, piezas en campo rival, puestos avanzados, pareja de alfiles.
        x.torreAbierta = 0; x.torreSemi = 0; x.torre7 = 0; x.enCampo = 0; x.puestos = [];
        for (const p of mias) {
            if (p.t === 'r') { if (!cols[p.f] && !colsR[p.f]) x.torreAbierta++; else if (!cols[p.f]) x.torreSemi++; if (rel(p.r) === 6) x.torre7++; }
            if ('nbrq'.includes(p.t) && rel(p.r) >= 4) x.enCampo++;
            if ((p.t === 'n' || p.t === 'b') && rel(p.r) >= 3 && rel(p.r) <= 5 && att[c][p.f][p.r].includes('p')
                && !suyas.some(q => q.t === 'p' && Math.abs(q.f - p.f) === 1 && rel(q.r) > rel(p.r))) x.puestos.push(casilla(p.f, p.r));
        }
        x.parejaAlfiles = mias.filter(p => p.t === 'b').length >= 2;
        // Piezas que se pueden perder: atacadas y sin defensa, o atacadas por una pieza que vale menos.
        x.colgadas = [];
        for (const p of mias) {
            if (p.t === 'k') continue;
            const a = att[e][p.f][p.r];
            if (!a.length) continue;
            const menor = Math.min(...a.map(z => z === 'k' ? 99 : VAL[z]));
            if (!att[c][p.f][p.r].length || menor < VAL[p.t]) x.colgadas.push({t: p.t, casa: casilla(p.f, p.r)});
        }
        res[c] = x;
    }
    if (cache.size > 400) cache.clear();
    cache.set(fen, res);
    return res;
}

// Puntos de cada factor (más es mejor para ese bando), en una escala parecida a los centipeones.
const fase = (R) => Math.min(1, Math.max(0, (24 - Math.min(24, R.jugada)) / 12));   // 1 en la apertura, 0 desde la jugada 24
export const FACTORES = {
    material: {nombre: 'Material', letra: 't', pts: (x) => x.mat * 100},
    movilidad: {nombre: 'Jugadas disponibles', letra: 'm', pts: (x) => x.movil * 5 + x.legales * 1.5},
    centro: {nombre: 'Dominio del centro', letra: 'c', pts: (x) => x.centro * 7},
    espacio: {nombre: 'Espacio', letra: 's', pts: (x) => x.espacio * 4},
    desarrollo: {nombre: 'Desarrollo', letra: 'd', pts: (x, R) => fase(R) * (-x.sinSacar * 22 + (x.enrocado ? 30 : 0))},
    rey: {nombre: 'Seguridad del rey', letra: 'r', pts: (x) => -x.peligro * 12},
    peones: {nombre: 'Estructura de peones', letra: 'e', pts: (x) => -x.doblados * 15 - x.aislados * 12 + x.pasados.reduce((s, p) => s + 10 + p.fila * p.fila * 3, 0)},
    actividad: {nombre: 'Actividad de las piezas', letra: 'a', pts: (x) => x.torreAbierta * 15 + x.torreSemi * 7 + x.torre7 * 20 + x.enCampo * 6 + x.puestos.length * 18 + (x.parejaAlfiles ? 30 : 0)},
};
const dif = (R, k, c) => FACTORES[k].pts(R[c], R) - FACTORES[k].pts(R[otro(c)], R);

function textoLado(R, k, c) {
    const x = R[c];
    switch (k) {
        case 'material': return String(x.mat);
        case 'movilidad': return `${x.legales}`;
        case 'centro': return `${x.centro}`;
        case 'espacio': return `${x.espacio} casillas`;
        case 'desarrollo': return x.enrocado ? (x.sinSacar ? `enrocado, ${x.sinSacar} sin sacar` : 'enrocado y desarrollado') : x.sinSacar ? `${x.sinSacar} pieza${x.sinSacar > 1 ? 's' : ''} sin sacar` : 'piezas fuera';
        case 'rey': return x.peligro >= 6 ? 'muy expuesto' : x.peligro >= 3.5 ? 'expuesto' : x.peligro >= 2 ? 'algo débil' : 'seguro';
        case 'peones': {
            const t = [];
            if (x.pasados.length) t.push(`${x.pasados.length} pasado${x.pasados.length > 1 ? 's' : ''}`);
            if (x.doblados) t.push(`${x.doblados} doblado${x.doblados > 1 ? 's' : ''}`);
            if (x.aislados) t.push(`${x.aislados} aislado${x.aislados > 1 ? 's' : ''}`);
            return t.join(', ') || 'sana';
        }
        case 'actividad': {
            const t = [];
            if (x.torreAbierta) t.push('torre en columna abierta');
            if (x.torre7) t.push('torre en 7.ª');
            if (x.puestos.length) t.push(`puesto en ${x.puestos[0]}`);
            if (x.parejaAlfiles) t.push('pareja de alfiles');
            if (!t.length && x.enCampo) t.push(`${x.enCampo} pieza${x.enCampo > 1 ? 's' : ''} en campo rival`);
            return t.join(', ') || 'normal';
        }
    }
    return '';
}

// Balance de la posición: una fila por factor con quién está mejor.
export function balance(fen) {
    const R = rasgos(fen);
    const filas = Object.keys(FACTORES).filter(k => k !== 'desarrollo' || fase(R) > 0).map(k => {
        const d = dif(R, k, 'w'), umbral = k === 'material' ? 50 : 20;
        return {k, nombre: FACTORES[k].nombre, w: textoLado(R, k, 'w'), b: textoLado(R, k, 'b'), d, ventaja: d >= umbral ? 'w' : d <= -umbral ? 'b' : null,
            pct: Math.round(50 + 50 * Math.max(-1, Math.min(1, d / (k === 'material' ? 500 : 120))))};
    });
    return {filas, R};
}

// De dónde viene la ventaja de un bando (cuando la computadora la ve), en una frase.
export function origenVentaja(fen, quien) {
    const {filas} = balance(fen), R = rasgos(fen);
    const mat = R[quien].mat - R[otro(quien)].mat;
    const suyas = filas.filter(f => f.k !== 'material' && f.ventaja === quien).sort((a, b) => Math.abs(b.d) - Math.abs(a.d)).map(f => f.nombre.toLowerCase());
    const colgadas = R[otro(quien)].colgadas.filter(p => p.t !== 'p');
    const partes = [];
    if (mat >= 1) partes.push(`tiene ${mat === 1 ? 'un peón' : mat + ' puntos de material'} de más`);
    if (colgadas.length && R.turno === quien) partes.push(`puede ganar ${colgadas.length === 1 ? `el ${NOMBRE[colgadas[0].t]} de ${colgadas[0].casa}` : 'material: hay piezas rivales sin defensa'}`);
    if (suyas.length) partes.push(`${mat < 1 ? 'la ventaja no es de material: viene de ' : 'además, '}${lista(suyas.slice(0, 3))}`);
    return partes.join('; ');
}
const lista = l => l.length > 1 ? l.slice(0, -1).join(', ') + ' y ' + l[l.length - 1] : (l[0] || '');

function jugar(fen, uci) {
    try { const ch = new Chess(fen); const r = ch.move({from: uci.slice(0, 2), to: uci.slice(2, 4), promotion: uci[4]}); return {fen: ch.fen(), r}; } catch (e) { return null; }
}

// Por qué una jugada fue peor que la mejor: compara la posición tras su jugada con la posición tras la mejor.
// Devuelve {letra, frases}. letra: t táctica/material, m movilidad, c centro, s espacio, d desarrollo, r rey, e peones, a actividad, x difícil de ver.
export function porQue(fenAntes, uciJugada, uciMejor, {tactico = false} = {}) {
    const yo = fenAntes.split(' ')[1], rival = otro(yo);
    const a = jugar(fenAntes, uciJugada), b = uciMejor && jugar(fenAntes, uciMejor);
    if (!a) return {letra: 'x', frases: []};
    const R1 = rasgos(a.fen), R0 = rasgos(fenAntes), R2 = b ? rasgos(b.fen) : null;
    const frases = [];
    let letra = tactico ? 't' : '';
    // 1) Piezas que quedaron sin defensa (las nuevas, que no estaban así antes).
    const antes = new Set(R0[yo].colgadas.map(p => p.casa));
    const nuevas = R1[yo].colgadas.filter(p => p.t !== 'p' && !antes.has(p.casa) && !(R2 && R2[yo].colgadas.some(q => q.casa === p.casa)));
    const movida = a.r.to;
    if (nuevas.length) {
        const p = nuevas.find(q => q.casa === movida) || nuevas[0];
        frases.push(`Dejó ${p.casa === movida ? 'la pieza que movió, ' : 'su '}${NOMBRE[p.t]} en ${p.casa}, atacado y sin defensa suficiente.`);
        letra = letra || 't';
    }
    if (!R2) return {letra: letra || 'x', frases};
    // 2) Factores de la posición: cuánto pierde con su jugada frente a la mejor.
    const perdidas = Object.keys(FACTORES).filter(k => k !== 'material').map(k => ({k, v: dif(R1, k, yo) - dif(R2, k, yo)}))
        .filter(x => x.v <= -15).sort((x, y) => x.v - y.v);
    const mejorSan = b.r.san;
    for (const {k} of perdidas.slice(0, 2)) {
        const f = fraseFactor(k, R0, R1, R2, yo, rival, mejorSan);
        if (f) frases.push(f);
    }
    if (!letra && perdidas.length) letra = FACTORES[perdidas[0].k].letra;
    return {letra: letra || 'x', frases};
}
function fraseFactor(k, R0, R1, R2, yo, rival, mejorSan) {
    const m1 = R1[yo], m2 = R2[yo], r1 = R1[rival], r2 = R2[rival];
    switch (k) {
        case 'movilidad':
            if (r1.legales > r2.legales + 3 && m1.legales >= m2.legales - 2) return `Le dio juego al rival: queda con ${r1.legales} jugadas disponibles (con ${mejorSan} tendría ${r2.legales}).`;
            return `Sus piezas quedan con menos jugadas: ${m1.legales} disponibles, contra ${m2.legales} con ${mejorSan}.`;
        case 'centro':
            return r1.centro > r2.centro + 2 ? `Le cedió el centro (d4, e4, d5, e5) al rival; con ${mejorSan} lo disputaba.` : `Con ${mejorSan} dominaba mejor el centro (d4, e4, d5, e5).`;
        case 'espacio':
            return r1.espacio > r2.espacio + 2 ? `El rival gana espacio: controla ${r1.espacio} casillas en su campo (con ${mejorSan}, ${r2.espacio}).` : `Con ${mejorSan} ganaba más espacio en el campo rival.`;
        case 'desarrollo':
            if (m2.enrocado && !m1.enrocado) return `Retrasó el enroque: ${mejorSan} ponía su rey a salvo.`;
            return m1.sinSacar > m2.sinSacar ? `Retrasó el desarrollo: con ${mejorSan} sacaba otra pieza.` : `Le facilitó el desarrollo al rival.`;
        case 'rey':
            if (m1.peligro > m2.peligro + 1) {
                if (m1.escudo < R0[yo].escudo) return `Debilitó los peones que protegen a su rey: ahora está ${m1.peligro >= 6 ? 'muy expuesto' : 'expuesto'}.`;
                return `Su rey queda más expuesto a los ataques del rival${m1.ataqueRey > m2.ataqueRey ? ` (${m1.ataqueRey} ataques cerca de su rey)` : ''}.`;
            }
            return `Con ${mejorSan} atacaba al rey rival: su jugada le dio tiempo para protegerlo.`;
        case 'peones':
            if (m1.doblados > m2.doblados) return 'Se quedó con peones doblados (dos en la misma columna).';
            if (m1.aislados > m2.aislados) return 'Le quedó un peón aislado (sin peones vecinos que lo defiendan).';
            if (r1.pasados.length > r2.pasados.length || r1.pasados.some(p => p.fila >= 6)) return 'El rival se queda con un peón pasado peligroso: hay que frenarlo.';
            if (m2.pasados.length > m1.pasados.length) return `Con ${mejorSan} conseguía un peón pasado.`;
            return 'Su estructura de peones quedó peor.';
        case 'actividad':
            if (m2.torreAbierta > m1.torreAbierta) return `Con ${mejorSan} su torre tomaba la columna abierta.`;
            if (r1.puestos.length > r2.puestos.length) return `Le dejó al rival un puesto fuerte en ${r1.puestos[0]} (una pieza que ningún peón puede echar).`;
            if (m2.puestos.length > m1.puestos.length) return `Con ${mejorSan} ponía una pieza en un puesto fuerte (${m2.puestos[0]}).`;
            if (r1.parejaAlfiles && !r2.parejaAlfiles) return 'Le dejó al rival la pareja de alfiles.';
            return `Con ${mejorSan} sus piezas quedaban más activas.`;
    }
    return '';
}

// Qué mejoró una buena jugada (para la explicación de las jugadas buenas).
export function queGana(fenAntes, uci) {
    const yo = fenAntes.split(' ')[1], a = jugar(fenAntes, uci);
    if (!a) return '';
    const R0 = rasgos(fenAntes), R1 = rasgos(a.fen);
    const mejoras = Object.keys(FACTORES).filter(k => k !== 'material').map(k => ({k, v: dif(R1, k, yo) - dif(R0, k, yo)})).filter(x => x.v >= 20).sort((x, y) => y.v - x.v);
    return lista(mejoras.slice(0, 2).map(x => ({movilidad: 'más jugadas para sus piezas', centro: 'más dominio del centro', espacio: 'más espacio', desarrollo: 'mejor desarrollo',
        rey: 'más seguridad para su rey (o más presión sobre el rival)', peones: 'mejor estructura de peones', actividad: 'piezas más activas'}[x.k])));
}

export const MOTIVOS = {t: 'Táctica: piezas sin defensa o material', m: 'Movilidad (piezas con pocas jugadas)', c: 'Dominio del centro', s: 'Espacio',
    d: 'Desarrollo y enroque', r: 'Seguridad del rey', e: 'Estructura de peones', a: 'Actividad de las piezas', x: 'Cálculo (difícil de ver)'};

// Mapa del tablero: quién controla cada casilla, piezas sin defensa y puestos fuertes (para pintarlo encima del tablero).
export function mapaCasillas(fen) {
    const t = leer(fen), att = {w: [], b: []};
    for (const c of 'wb') att[c] = Array.from({length: 8}, () => Array(8).fill(0));
    for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) if (t[f][r]) for (const [x, y] of ataques(t, f, r)) att[t[f][r].c][x][y]++;
    const R = rasgos(fen), res = {};
    for (let f = 0; f < 8; f++) for (let r = 0; r < 8; r++) {
        const d = att.w[f][r] - att.b[f][r];
        res[casilla(f, r)] = {ctrl: Math.max(-2, Math.min(2, d)), w: att.w[f][r], b: att.b[f][r]};
    }
    for (const c of ['w', 'b']) {
        R[c].colgadas.filter(p => p.t !== 'p').forEach(p => { res[p.casa].colgada = c; });
        R[c].puestos.forEach(sq => { res[sq].puesto = c; });
    }
    return res;
}

// Jugada brillante: la mejor (o casi) y además entrega material: la pieza movida (o otra) queda atacada y sin defensa
// suficiente, sin haber capturado algo de igual valor. Y no era una posición ya ganada de sobra.
export function esBrillante(fenAntes, uci, cpAntes, cpDespues) {
    if (cpAntes === undefined || cpDespues === undefined || cpAntes > 500 || cpDespues < -40 || cpAntes - cpDespues > 40) return null;
    const yo = fenAntes.split(' ')[1], a = jugar(fenAntes, uci);
    if (!a) return null;
    const R0 = rasgos(fenAntes), R1 = rasgos(a.fen);
    const ganado = a.r.captured ? VAL[a.r.captured] : 0;
    const antes = new Set(R0[yo].colgadas.map(p => p.casa));
    const entregada = R1[yo].colgadas.filter(p => VAL[p.t] >= 3 && VAL[p.t] > ganado + 1 && (p.casa === a.r.to || !antes.has(p.casa)))
        .sort((x, y) => VAL[y.t] - VAL[x.t])[0];
    if (!entregada) return null;
    // Si el rival no puede tomarla de verdad (la captura es ilegal), no es sacrificio.
    try { const ch = new Chess(a.fen); if (!ch.moves({verbose: true}).some(m => m.to === entregada.casa)) return null; } catch (e) { return null; }
    return {t: entregada.t, casa: entregada.casa, nombre: NOMBRE[entregada.t]};
}
