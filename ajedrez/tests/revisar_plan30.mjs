// Revisa el reto de 30 días: posiciones legales, soluciones con notación exacta, mates que sean mate, respuestas dentro de las
// opciones y que cada práctica exista (apertura, ejercicio, principio, tema de táctica o final).
// Uso: node revisar_plan30.mjs <chess.mjs> <entrenador.js> <plan30.js> <repertorio.js> [variantes.js]
import fs from 'fs';
import {pathToFileURL} from 'url';
const [, , rutaChess, rutaEntrenador, ...datos] = process.argv;
const {Chess} = await import(pathToFileURL(rutaChess).href);
globalThis.window = globalThis;
for (const f of datos) new Function('window', fs.readFileSync(f, 'utf8'))(globalThis);
const P = globalThis.PLAN30_AJEDREZ, R = globalThis.REPERTORIO_AJEDREZ, js = fs.readFileSync(rutaEntrenador, 'utf8');
const ids = lista => new Set(lista.map(x => x.id));
const aperturas = ids(R.aperturas), ejercicios = ids(R.ejercicios), principios = new Set(R.principios.map(p => p.titulo));
const bloque = (desde, hasta) => { const i = js.indexOf(desde); return js.slice(i, js.indexOf(hasta, i)); };
const temas = new Set([...bloque('const TEMAS_ES', '};').matchAll(/(\w+): '/g)].map(m => m[1]));
const finales = new Set([...bloque('const FINALES', '];').matchAll(/id: '(\w+)'/g)].map(m => m[1]));
let mal = 0;
const falla = (...x) => { console.log(...x); mal++; };
const casilla = c => /^[a-h][1-8]$/.test(c);
P.dias.forEach((d, k) => {
    if (d.n !== k + 1) falla('ORDEN', d.n);
    if (!P.semanas.some(s => s.n === d.s)) falla('SEMANA', d.n);
    let ch;
    try { ch = new Chess(d.fen); } catch (e) { falla('FEN', d.n, e.message); return; }
    if (!(d.fl || []).every(f => f.length === 2 && f.every(casilla))) falla('FLECHAS', d.n);
    if (!!d.q === !!d.j) falla('UNA PREGUNTA O UNA JUGADA', d.n);
    if (d.q) {
        if (d.q.op.length !== 4 || !(d.q.r >= 0 && d.q.r < 4) || new Set(d.q.op).size !== 4 || !d.q.por) falla('PREGUNTA', d.n);
    }
    if (d.j) {
        for (const san of [...d.j.sol, ...(d.j.otras || [])]) {
            const c = new Chess(d.fen);
            try { const r = c.move(san); if (r.san !== san) falla('NOTACION', d.n, san, r.san); if (d.j.mate && !c.isCheckmate()) falla('NO ES MATE', d.n, san); }
            catch (e) { falla('ILEGAL', d.n, san); }
        }
        if (d.j.sol.length !== 1 || !d.j.por) falla('JUGADA', d.n);
    }
    for (const h of d.h) {
        const bien = h.ap ? aperturas.has(h.ap) && ['ver', 'practicar'].includes(h.m) : h.ej ? ejercicios.has(h.ej) : h.tema ? temas.has(h.tema) && h.n > 0
            : h.fin ? finales.has(h.fin) : h.pr ? principios.has(h.pr) : !!(h.tac || h.jugar || h.analizar || h.fallados || h.rep || h.txt);
        if (!bien) falla('PRACTICA', d.n, JSON.stringify(h));
    }
    if (!d.h.length || !d.t || !d.o || !d.x.length || !d.v) falla('FALTA TEXTO', d.n);
});
for (const [s, items] of Object.entries(P.auto)) {
    if (!P.dias.some(d => d.auto === +s)) falla('AUTOEVALUACION SIN DIA', s);
    for (const [t, dia] of items) if (!t || !P.dias.some(d => d.n === dia)) falla('AUTOEVALUACION', s, t);
}
console.log(JSON.stringify({dias: P.dias.length, preguntas: P.dias.filter(d => d.q).length, jugadas: P.dias.filter(d => d.j).length, errores: mal}));
process.exit(mal ? 1 : 0);
