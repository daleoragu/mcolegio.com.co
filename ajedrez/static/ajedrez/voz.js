/* Entrenador con voz: lee en voz alta las explicaciones, los avisos y (si se quiere) las jugadas, con las voces que
   trae el propio dispositivo (Web Speech API: Windows, Android, iPhone, Mac…), como hacen los programas que pasan texto
   a audio. Gratis, sin internet ni archivos. Cada «entrenador» tiene su manera de hablar (velocidad, tono y frases). */

export const ENTRENADORES = {
    ana:   {nombre: 'Profe Ana',      desc: 'Tranquila y clara',     vel: 1.0,  tono: 1.1,
            bien: ['¡Muy bien!', 'Así es.', '¡Excelente!', 'Perfecto.'], mal: ['Casi. Mire otra vez.', 'No es esa. Inténtelo de nuevo.', 'Mmm, revise el tablero.'],
            logro: ['¡Lo logró! Muy bien.', '¡Resuelto! Siga así.']},
    leo:   {nombre: 'Maestro Leo',    desc: 'Enérgico, como un hincha', vel: 1.12, tono: 1.0,
            bien: ['¡Eso, campeón!', '¡Golazo!', '¡Qué jugadón!', '¡Así se juega!'], mal: ['¡Uy! Por ahí no.', '¡No, no, no! Mire bien.', 'Esa no, ¡vamos otra vez!'],
            logro: ['¡Golazo! ¡Lo resolvió!', '¡Brutal! ¡Resuelto!']},
    tomas: {nombre: 'Don Tomás',      desc: 'Pausado, como un abuelo sabio', vel: 0.88, tono: 0.85,
            bien: ['Bien jugado.', 'Eso es, sin afán.', 'Muy bien pensado.'], mal: ['Paciencia. Mire el tablero con calma.', 'Mmm, no. Piense un poco más.'],
            logro: ['Muy bien. Así se aprende.', 'Resuelto. Con calma todo sale.']},
    robot: {nombre: 'AjedreBot',      desc: 'Robot divertido',        vel: 1.05, tono: 1.5,
            bien: ['Jugada correcta.', 'Cálculo confirmado.', 'Bip. Muy bien.'], mal: ['Error detectado. Reintente.', 'Bip bop. Esa no es.'],
            logro: ['Misión cumplida.', 'Problema resuelto. Bip.']},
};

const PIEZA = {K: 'rey', Q: 'dama', R: 'torre', B: 'alfil', N: 'caballo'};
const PIEZA_ES = {R: 'rey', D: 'dama', T: 'torre', A: 'alfil', C: 'caballo', K: 'rey', Q: 'dama', B: 'alfil', N: 'caballo'};
const PIEZA_EN = Object.assign({}, PIEZA_ES, PIEZA);   // en inglés, pero también entiende D, T, A y C
const casilla = c => c[0] + ' ' + c[1];

// Una jugada en notación (Nf3, Cf3, exd5, O-O, e8=D+) dicha con palabras.
export function jugadaEnPalabras(san, espanol) {
    const s = String(san || '').replace(/[!?]+$/, '');
    if (/^[O0]-[O0]-[O0]/.test(s)) return 'enroque largo' + (s.endsWith('#') ? ', jaque mate' : s.endsWith('+') ? ', jaque' : '');
    if (/^[O0]-[O0]/.test(s)) return 'enroque corto' + (s.endsWith('#') ? ', jaque mate' : s.endsWith('+') ? ', jaque' : '');
    const m = /^([KQRBNDTAC])?([a-h])?([1-8])?(x|:)?([a-h][1-8])(?:=?([QRBNDTAC]))?([+#])?$/.exec(s);
    if (!m) return s;
    const tabla = espanol ? PIEZA_ES : PIEZA_EN;
    const partes = [];
    if (m[1]) partes.push(tabla[m[1]] || '');
    else if (m[4] && m[2]) partes.push(m[2]);               // «e toma d 5»
    if (m[1] && (m[2] || m[3])) partes.push('de ' + (m[2] || '') + (m[3] || ''));
    partes.push(m[4] ? 'toma ' + casilla(m[5]) : casilla(m[5]));   // «caballo f 3», «d 4»
    if (m[6]) partes.push('y corona ' + (tabla[m[6]] || 'dama'));
    if (m[7]) partes.push(m[7] === '#' ? ', jaque mate' : ', jaque');
    return partes.join(' ').replace(' ,', ',');
}

// Texto (o HTML) de una explicación → lo que se dice: sin etiquetas, con las jugadas en palabras.
// espanol: las letras de las piezas en español (R rey, D dama, T torre, A alfil, C caballo); si no, en inglés (R torre).
export function textoParaVoz(t, espanol) {
    let s = String(t || '');
    if (s.includes('<')) { const d = document.createElement('div'); d.innerHTML = s; d.querySelectorAll('.text-muted,.small,.no-voz').forEach(n => n.remove()); s = d.textContent; }
    s = s.replace(/\b\d+\s*\.(\s*\.\.)?\s*(?=[KQRBNDTAC]?[a-h]?[1-8]?[x:]?[a-h][1-8]|[O0]-[O0])/g, '')            // números de jugada: «4.Cg5», «7...d6»
         .replace(/(^|[\s(«"¿¡])([O0]-[O0](?:-[O0])?[+#]?|[KQRBNDTAC]?[a-h]?[1-8]?[x:]?[a-h][1-8](?:=?[QRBNDTAC])?[+#]?)(?=$|[\s,.;:)»"!?])/g,
                  (_, a, j) => a + jugadaEnPalabras(j, espanol))
         .replace(/\$\d+/g, '').replace(/[✓★☆→←]/g, ' ').replace(/\?\?/g, ' ').replace(/\s+/g, ' ').trim();
    return s;
}

const ajustes = {activa: false, entrenador: 'ana', voz: '', vel: 100, jugadas: false};
let vozCache = null;

export function vocesEspanol() {
    if (!('speechSynthesis' in window)) return [];
    return speechSynthesis.getVoices().filter(v => /^es([-_]|$)/i.test(v.lang));
}
// La mejor voz en español si la persona no escogió: primero las «naturales» (Edge, Google), y las de Latinoamérica.
function escogerVoz() {
    const vs = vocesEspanol();
    if (!vs.length) return null;
    if (ajustes.voz) { const v = vs.find(x => x.name === ajustes.voz); if (v) return v; }
    const puntos = v => (/natural|online|neural/i.test(v.name) ? 10 : 0) + (/google/i.test(v.name) ? 4 : 0)
        + (/es[-_](CO|MX|US|419|AR|CL|PE|VE)/i.test(v.lang) ? 3 : 0) + (v.localService ? 1 : 0);
    return vs.slice().sort((a, b) => puntos(b) - puntos(a))[0];
}
if ('speechSynthesis' in window) speechSynthesis.addEventListener?.('voiceschanged', () => { vozCache = null; });

const azar = l => l[Math.floor(Math.random() * l.length)];

export const Voz = {
    ajustes,
    disponible: () => 'speechSynthesis' in window,
    configurar(e) {
        ajustes.activa = !!e.voz; ajustes.entrenador = ENTRENADORES[e.entrenador] ? e.entrenador : 'ana';
        ajustes.voz = e.voz_nombre || ''; ajustes.vel = +e.voz_vel || 100; ajustes.jugadas = !!e.voz_jugadas;
        vozCache = null;
    },
    entrenador() { return ENTRENADORES[ajustes.entrenador] || ENTRENADORES.ana; },
    callar() { if (this.disponible()) speechSynthesis.cancel(); },
    // Dice un texto (corta lo que estaba diciendo). forzar: aunque la voz esté apagada (botón «Probar»).
    decir(texto, {forzar = false, cola = false, espanol = false} = {}) {
        if (!this.disponible() || (!ajustes.activa && !forzar)) return;
        const s = textoParaVoz(texto, espanol);
        if (!s) return;
        if (!cola) speechSynthesis.cancel();
        const e = this.entrenador(), v = vozCache || (vozCache = escogerVoz());
        // Chrome corta los textos largos: se dicen por frases.
        const frases = s.match(/[^.!?¿¡]+[.!?]*|[¿¡][^?!]+[?!]/g) || [s];
        let trozo = '';
        const salidas = [];
        frases.forEach(f => { if ((trozo + f).length > 180 && trozo) { salidas.push(trozo); trozo = ''; } trozo += f; });
        if (trozo.trim()) salidas.push(trozo);
        salidas.forEach(t => {
            const u = new SpeechSynthesisUtterance(t.trim());
            if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'es-CO';
            u.rate = Math.max(0.5, Math.min(2, e.vel * ajustes.vel / 100)); u.pitch = e.tono;
            speechSynthesis.speak(u);
        });
        if (speechSynthesis.paused) speechSynthesis.resume();
    },
    // Una reacción del entrenador: «bien», «mal» o «logro», con su propia frase, y después el texto si hay.
    reaccion(tipo, texto) {
        if (!ajustes.activa) return;
        const e = this.entrenador(), frase = e[tipo] ? azar(e[tipo]) : '';
        // Si el mensaje ya empieza con «¡Bien!» o «¡Resuelto!», la frase del entrenador lo reemplaza.
        const resto = String(texto || '').replace(/^(¡Bien!|¡Resuelto!|¡Resuelto a la primera!|Fallo\.|No es esa\.)\s*/i, '');
        this.decir((frase ? frase + ' ' : '') + resto);
    },
    jugada(san) { if (ajustes.activa && ajustes.jugadas) this.decir(jugadaEnPalabras(san), {cola: true}); },
};
