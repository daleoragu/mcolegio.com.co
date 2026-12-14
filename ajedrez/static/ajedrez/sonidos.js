/* Sonidos del entrenador de ajedrez, sintetizados en el navegador con Web Audio (sin archivos de audio).
   Tres juegos: «madera» (golpe de pieza sobre tablero), «suave» y «electronico».
   Grupos que la persona puede apagar por separado: 'mover' (jugadas), 'jaque' (jaque y mate) y 'entreno'
   (bien, imprecisión, error, resuelto, fin de la partida). */

let ctx = null, salida = null;
const ajustes = {mover: true, jaque: true, entreno: true, juego: 'madera', volumen: 70};
let ultimo = {nombre: '', t: 0};

function contexto() {
    if (!ctx) {
        const AC = window.AudioContext || window.webkitAudioContext;
        if (!AC) return null;
        ctx = new AC();
        salida = ctx.createGain();
        const comp = ctx.createDynamicsCompressor();       // evita que los acordes saturen
        salida.connect(comp); comp.connect(ctx.destination);
    }
    if (ctx.state === 'suspended') ctx.resume().catch(() => {});
    salida.gain.value = Math.max(0, Math.min(100, ajustes.volumen)) / 100 * 0.9;
    return ctx;
}
// Los navegadores solo dejan sonar después de un toque o clic: se «despierta» el audio en el primer gesto.
['pointerdown', 'keydown'].forEach(ev => addEventListener(ev, () => { if (ctx && ctx.state === 'suspended') ctx.resume().catch(() => {}); }, {passive: true}));

let ruidoBuf = null;
function ruido(c) {
    if (!ruidoBuf) {
        ruidoBuf = c.createBuffer(1, Math.floor(c.sampleRate * 0.25), c.sampleRate);
        const d = ruidoBuf.getChannelData(0);
        for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1;
    }
    const s = c.createBufferSource(); s.buffer = ruidoBuf; return s;
}
// Envolvente: sube en 'ataque' segundos y cae exponencialmente en 'caida'.
function env(c, g, t, pico, ataque, caida) {
    g.gain.setValueAtTime(0.0001, t);
    g.gain.exponentialRampToValueAtTime(Math.max(0.0002, pico), t + ataque);
    g.gain.exponentialRampToValueAtTime(0.0001, t + ataque + caida);
}
function tono(c, t, {f, f2, tipo = 'sine', pico = 0.3, ataque = 0.005, caida = 0.25, filtro}) {
    const o = c.createOscillator(), g = c.createGain();
    o.type = tipo; o.frequency.setValueAtTime(f, t);
    if (f2) o.frequency.exponentialRampToValueAtTime(f2, t + ataque + caida);
    let nodo = o;
    if (filtro) { const fl = c.createBiquadFilter(); fl.type = 'lowpass'; fl.frequency.value = filtro; o.connect(fl); nodo = fl; }
    nodo.connect(g); g.connect(salida); env(c, g, t, pico, ataque, caida);
    o.start(t); o.stop(t + ataque + caida + 0.05);
}
function golpe(c, t, {frec = 1800, q = 1.1, pico = 0.9, caida = 0.07, cuerpo = 170}) {
    const n = ruido(c), bp = c.createBiquadFilter(), g = c.createGain();
    bp.type = 'bandpass'; bp.frequency.value = frec; bp.Q.value = q;
    n.connect(bp); bp.connect(g); g.connect(salida); env(c, g, t, pico, 0.002, caida);
    n.start(t); n.stop(t + caida + 0.05);
    if (cuerpo) tono(c, t, {f: cuerpo, f2: cuerpo * 0.7, pico: pico * 0.45, ataque: 0.002, caida: caida + 0.03});
}

// Golpe de una jugada según el juego de sonidos.
function pieza(c, t, fuerte) {
    const j = ajustes.juego;
    if (j === 'suave') tono(c, t, {f: fuerte ? 300 : 420, f2: fuerte ? 200 : 300, pico: fuerte ? 0.45 : 0.32, ataque: 0.004, caida: 0.11});
    else if (j === 'electronico') tono(c, t, {f: fuerte ? 520 : 880, f2: fuerte ? 300 : 660, tipo: 'square', pico: 0.12, ataque: 0.002, caida: 0.06, filtro: 3000});
    else golpe(c, t, fuerte ? {frec: 1100, pico: 1, caida: 0.09, cuerpo: 130} : {});
}
const TIMBRE = () => ({madera: 'triangle', suave: 'sine', electronico: 'square'}[ajustes.juego] || 'triangle');
const NOTA = n => 440 * Math.pow(2, (n - 69) / 12);          // número MIDI → Hz
function melodia(c, t, notas, paso, {pico = 0.22, caida = 0.35, tipo} = {}) {
    notas.forEach((n, k) => tono(c, t + k * paso, {f: NOTA(n), tipo: tipo || TIMBRE(), pico, ataque: 0.01, caida, filtro: 4000}));
}

const SONIDOS = {
    mover: c => pieza(c, c.currentTime, false),
    captura: c => { const t = c.currentTime; pieza(c, t, true); if (ajustes.juego === 'madera') golpe(c, t + 0.045, {frec: 2400, pico: 0.35, caida: 0.04, cuerpo: 0}); },
    enroque: c => { const t = c.currentTime; pieza(c, t, false); pieza(c, t + 0.11, false); },
    promocion: c => { const t = c.currentTime; pieza(c, t, false); melodia(c, t + 0.06, [79, 84], 0.08, {pico: 0.16, caida: 0.25}); },
    jaque: c => { const t = c.currentTime; tono(c, t, {f: 988, tipo: 'sine', pico: 0.22, caida: 0.5}); tono(c, t, {f: 1482, tipo: 'sine', pico: 0.08, caida: 0.35}); tono(c, t + 0.09, {f: 1318, tipo: 'sine', pico: 0.16, caida: 0.45}); },
    mate: c => { const t = c.currentTime; if (ajustes.juego === 'madera') tono(c, t, {f: 98, f2: 80, pico: 0.5, caida: 1.4}); melodia(c, t, [60, 64, 67, 72, 76], 0.1, {pico: 0.2, caida: 0.9}); },
    bien: c => melodia(c, c.currentTime, [76, 81], 0.09, {pico: 0.18, caida: 0.22}),
    logro: c => { const t = c.currentTime; melodia(c, t, [72, 76, 79, 84], 0.08, {pico: 0.18, caida: 0.4}); tono(c, t + 0.34, {f: NOTA(96), pico: 0.05, caida: 0.6}); },
    imprecision: c => { const t = c.currentTime; tono(c, t, {f: NOTA(67), f2: NOTA(64), tipo: TIMBRE(), pico: 0.16, caida: 0.3, filtro: 2200}); },
    error: c => { const t = c.currentTime; [0, 0.13].forEach(d => tono(c, t + d, {f: 150, f2: 120, tipo: 'sawtooth', pico: 0.2, caida: 0.11, filtro: 900})); },
    grave: c => { const t = c.currentTime; tono(c, t, {f: 130, f2: 70, tipo: 'sawtooth', pico: 0.26, caida: 0.55, filtro: 700}); tono(c, t, {f: 65, pico: 0.3, caida: 0.6}); },
    derrota: c => melodia(c, c.currentTime, [67, 63, 60], 0.18, {pico: 0.18, caida: 0.5}),
    tablas: c => melodia(c, c.currentTime, [67, 67], 0.16, {pico: 0.14, caida: 0.3}),
};
const GRUPO = {mover: 'mover', captura: 'mover', enroque: 'mover', promocion: 'mover', jaque: 'jaque', mate: 'jaque'};

export const Sonidos = {
    ajustes,
    configurar(e) {
        if (!e) return;
        const on = !e.silencio;
        ajustes.mover = on && e.sonido !== false; ajustes.jaque = on && e.sonido_jaque !== false; ajustes.entreno = on && e.sonido_entreno !== false;
        ajustes.juego = ['madera', 'suave', 'electronico'].includes(e.sonido_juego) ? e.sonido_juego : 'madera';
        ajustes.volumen = Number.isFinite(+e.volumen) ? +e.volumen : 70;
    },
    tocar(nombre, {forzar = false} = {}) {
        const fn = SONIDOS[nombre];
        if (!fn) return;
        if (!forzar && !ajustes[GRUPO[nombre] || 'entreno']) return;
        const ahora = performance.now();
        if (ultimo.nombre === nombre && ahora - ultimo.t < 160) return;     // el mismo aviso dos veces seguidas suena una vez
        ultimo = {nombre, t: ahora};
        const c = contexto();
        if (!c) return;
        try { fn(c); } catch (e) { /* sin audio: no pasa nada */ }
    },
    // Sonido de una jugada de chess.js: mate > jaque > captura/enroque/coronación > movimiento.
    jugada(r, ch) {
        if (!r) return;
        if (ch && ch.isCheckmate && ch.isCheckmate()) { if (ajustes.jaque) return this.tocar('mate'); }
        else if (ch && ch.inCheck && ch.inCheck() && ajustes.jaque) { this.tocar(r.captured ? 'captura' : 'mover'); return setTimeout(() => this.tocar('jaque'), 60); }
        const f = r.flags || '';
        this.tocar(r.promotion ? 'promocion' : r.captured ? 'captura' : /[kq]/.test(f) ? 'enroque' : 'mover');
    },
};
