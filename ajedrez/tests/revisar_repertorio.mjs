// Revisa con chess.js que todas las líneas del repertorio y las soluciones de los ejercicios sean legales,
// que la notación coincida exactamente (con + y #) y que los mates sean mate.
// Uso: node revisar_repertorio.mjs <chess.mjs> <repertorio.js> [variantes.js]
import fs from 'fs';
import {pathToFileURL} from 'url';
const {Chess} = await import(pathToFileURL(process.argv[2]).href);
globalThis.window = globalThis;
for (const f of process.argv.slice(3)) new Function('window', fs.readFileSync(f, 'utf8'))(globalThis);
const R = globalThis.REPERTORIO_AJEDREZ;
let mal = 0;
const jugar = (id, fen, sans) => {
    const ch = new Chess(fen || undefined);
    for (const san of sans) {
        try { const r = ch.move(san); if (r.san !== san) { console.log('SAN distinto', id, san, r.san); mal++; } }
        catch (e) { console.log('ILEGAL', id, san); mal++; break; }
    }
    return ch;
};
for (const a of R.aperturas) {
    const ch = jugar(a.id, a.fen, a.jugadas.map(j => j[0]));
    if (a.jugadas.length && a.jugadas[a.jugadas.length - 1][0].endsWith('#') && !ch.isCheckmate()) { console.log('NO ES MATE', a.id); mal++; }
}
for (const e of R.ejercicios) {
    const ch = jugar(e.id, e.fen, e.sol);
    if ((/^Mate/.test(e.tema) || e.mate) && !ch.isCheckmate()) { console.log('NO ES MATE', e.id); mal++; }
}
const ids = new Set();
for (const x of [...R.aperturas, ...R.ejercicios]) { if (ids.has(x.id)) { console.log('ID REPETIDO', x.id); mal++; } ids.add(x.id); }
console.log(JSON.stringify({aperturas: R.aperturas.length, ejercicios: R.ejercicios.length, variantes: R.aperturas.filter(a => a.variante).length, errores: mal}));
process.exit(mal ? 1 : 0);
