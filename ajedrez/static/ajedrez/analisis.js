/* Análisis de jugadas del entrenador de ajedrez de mcolegio.
   El motor (Stockfish, GPL v3, ver motor/LICENCIA-stockfish.txt) corre aparte en un Web Worker del navegador;
   aquí solo se le envían posiciones por UCI y se traduce lo que responde: la mejor jugada, la evaluación y
   qué tan buena fue cada jugada (la mejor, excelente, buena, imprecisión, error, error grave). */

export class Motor {
    constructor(js, wasm) { this.js = js; this.wasm = wasm; this.w = null; this.oyentes = []; this.cola = Promise.resolve(); this.listo = null; }
    iniciar() {
        if (this.listo) return this.listo;
        this.listo = new Promise((ok, mal) => {
            const t = setTimeout(() => mal(new Error('El motor tardó demasiado en cargar.')), 45000);
            try { this.w = new Worker(this.js + '#' + encodeURIComponent(this.wasm)); } catch (e) { clearTimeout(t); mal(e); return; }
            this.w.onmessage = e => { const l = String(e.data); this.oyentes.slice().forEach(f => f(l)); };
            this.w.onerror = () => { clearTimeout(t); mal(new Error('No se pudo cargar el motor de análisis.')); };
            this.esperar(l => l === 'uciok')
                .then(() => { this.enviar('setoption name Hash value 16'); this.enviar('isready'); return this.esperar(l => l === 'readyok'); })
                .then(() => { clearTimeout(t); ok(); });
            this.enviar('uci');
        });
        this.listo.catch(() => { this.listo = null; });
        return this.listo;
    }
    enviar(c) { this.w.postMessage(c); }
    esperar(cond, cadaLinea) {
        return new Promise(ok => {
            const f = l => { if (cadaLinea) cadaLinea(l); if (cond(l)) { this.oyentes = this.oyentes.filter(x => x !== f); ok(l); } };
            this.oyentes.push(f);
        });
    }
    // {mejor (uci), pv: [uci…], cp, mate} desde el punto de vista del bando que juega en esa posición.
    analizar(fen, {profundidad = 12, ms = 800, nodos = 0} = {}) {
        const tarea = this.cola.then(async () => {
            await this.iniciar();
            let info = null;
            this.enviar('position fen ' + fen);
            this.enviar(nodos ? `go nodes ${nodos}` : `go depth ${profundidad} movetime ${ms}`);
            const fin = await this.esperar(l => l.startsWith('bestmove'), l => {
                if (l.startsWith('info') && / score /.test(l) && / pv /.test(l) && !/ multipv [2-9]/.test(l) && !/ (lower|upper)bound/.test(l)) info = l;
            });
            const mejor = fin.split(' ')[1];
            const r = {mejor: mejor && mejor !== '(none)' ? mejor : null, pv: [], cp: 0, mate: null};
            if (info) {
                const m = / score (cp|mate) (-?\d+)/.exec(info);
                if (m && m[1] === 'cp') r.cp = +m[2]; else if (m) { r.mate = +m[2]; r.cp = Math.sign(+m[2] || -1) * 100000; }
                r.pv = (info.split(' pv ')[1] || '').trim().split(/\s+/).filter(Boolean);
            }
            return r;
        });
        this.cola = tarea.catch(() => {});
        return tarea;
    }
    // Opciones UCI (nivel de juego): se aplican en orden, antes de la siguiente búsqueda.
    config(lineas) {
        const tarea = this.cola.then(async () => { await this.iniciar(); lineas.forEach(l => this.enviar(l)); this.enviar('isready'); await this.esperar(l => l === 'readyok'); });
        this.cola = tarea.catch(() => {});
        return tarea;
    }
    parar() { if (this.w) this.enviar('stop'); }
}

// Probabilidad de ganar (0-100) según la evaluación en centipeones (fórmula pública de Lichess).
export const ganar = cp => 50 + 50 * (2 / (1 + Math.exp(-0.00368208 * Math.max(-1000, Math.min(1000, cp)))) - 1);

export const CLASES = {
    mejor: {nombre: 'La mejor', simbolo: '★', color: '#15803d'},
    unica: {nombre: 'Única jugada', simbolo: '□', color: '#64748b'},
    excelente: {nombre: 'Excelente', simbolo: '!', color: '#16a34a'},
    buena: {nombre: 'Buena', simbolo: '✓', color: '#65a30d'},
    imprecision: {nombre: 'Imprecisión', simbolo: '?!', color: '#ca8a04'},
    error: {nombre: 'Error', simbolo: '?', color: '#ea580c'},
    grave: {nombre: 'Error grave', simbolo: '??', color: '#dc2626'},
};

// Clase de una jugada a partir de la evaluación antes y después (ambas desde el punto de vista de quien movió).
export function clasificar(antes, despues, fueLaMejor, legales) {
    if (legales === 1) return {clase: 'unica', perdida: 0};
    const perdida = Math.max(0, ganar(antes) - ganar(despues));
    if (fueLaMejor) return {clase: 'mejor', perdida: 0};
    const clase = perdida < 2 ? 'excelente' : perdida < 5 ? 'buena' : perdida < 10 ? 'imprecision' : perdida < 15 ? 'error' : 'grave';
    return {clase, perdida};
}
// Precisión de una jugada (0-100), como la de Lichess.
export const precision = perdida => Math.max(0, Math.min(100, 103.1668 * Math.exp(-0.04354 * perdida) - 3.1669));

// Evaluación para leer: "+1.3" (ventaja blancas), "−0.4", "M3" (mate en 3 de las blancas), "−M2".
export function textoEval(r, turnoBlancas) {
    if (!r) return '…';
    const s = turnoBlancas ? 1 : -1;
    if (r.mate !== null && r.mate !== undefined) { const m = r.mate * s; return m === 0 ? (turnoBlancas ? '−M0' : 'M0') : (m > 0 ? 'M' + m : '−M' + -m); }
    const v = r.cp * s / 100;
    return (v > 0 ? '+' : v < 0 ? '−' : '') + Math.abs(v).toFixed(1);
}
// Centipeones desde el punto de vista de las blancas (mate = ±100000, para la barra).
export const cpBlancas = (r, turnoBlancas) => r ? (turnoBlancas ? r.cp : -r.cp) : 0;

// Nivel de la computadora (Elo aproximado). Por debajo de 1350 Stockfish no limita por Elo: se usa «Skill Level» y poca profundidad.
export function nivelMotor(elo) {
    if (elo >= 3000) return {opciones: ['setoption name UCI_LimitStrength value false', 'setoption name Skill Level value 20'], busqueda: {profundidad: 30, ms: 1200}, azar: 0};
    if (elo >= 1350) return {opciones: ['setoption name Skill Level value 20', 'setoption name UCI_LimitStrength value true', `setoption name UCI_Elo value ${elo}`], busqueda: {profundidad: 30, ms: 600}, azar: 0};
    const tabla = {400: [0, 1, .35], 600: [0, 1, .18], 800: [1, 2, .08], 1000: [3, 3, .03], 1200: [6, 5, 0]};
    const k = Object.keys(tabla).map(Number).reduce((a, b) => Math.abs(b - elo) < Math.abs(a - elo) ? b : a);
    const [skill, prof, azar] = tabla[k];
    return {opciones: ['setoption name UCI_LimitStrength value false', `setoption name Skill Level value ${skill}`], busqueda: {profundidad: prof, ms: 400}, azar};
}

// Analiza una partida entera (sin pantalla): evaluaciones, mejor jugada y clase de cada jugada.
export async function analizarLinea(motor, Chess, fen0, sans, opc, alAvanzar, sigue) {
    const ch = new Chess(fen0 || undefined), fens = [ch.fen()], ucis = [], sanes = [];
    for (const s of sans) { let r; try { r = ch.move(s); } catch (e) { break; } ucis.push(r.from + r.to + (r.promotion || '')); sanes.push(r.san); fens.push(ch.fen()); }
    const evals = [];
    for (let k = 0; k < fens.length; k++) {
        if (sigue && !sigue()) return null;
        evals[k] = await motor.analizar(fens[k], opc);
        if (alAvanzar) alAvanzar(k + 1, fens.length);
    }
    const clases = sanes.map((s, j) => clasificar(evals[j].cp, -evals[j + 1].cp, ucis[j] === evals[j].mejor, new Chess(fens[j]).moves().length));
    return {fens, ucis, sans: sanes, evals, clases};
}
