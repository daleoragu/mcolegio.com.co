/* Lector de partidas y ejercicios del entrenador de ajedrez de mcolegio.
   Entiende: PGN (una o varias partidas, con comentarios {…} que se vuelven la explicación de cada jugada),
   posiciones FEN (con la solución al lado o en el renglón siguiente) y listas de jugadas sueltas.
   Acepta la notación en español (R rey, D dama, T torre, A alfil, C caballo) y en inglés.
   Si un ejercicio no trae solución, busca un mate en 1, 2 o 3.
   Uso: LECTOR_AJEDREZ.leer(texto, Chess) → {items: [...], avisos: [...]} */
(function (raiz) {
    'use strict';
    const ES = {R: 'K', D: 'Q', T: 'R', A: 'B', C: 'N'};
    const FEN = /([pnbrqkPNBRQK1-8]{1,8}(?:\/[pnbrqkPNBRQK1-8]{1,8}){7})(?:\s+([wb]))?(?:\s+(-|[KQkq]{1,4}))?(?:\s+(-|[a-h][36]))?(?:\s+(\d+)\s+(\d+))?/;
    const RESULTADO = /^(1-0|0-1|1\/2-1\/2|½-½|\*)$/;
    // Una jugada dentro de un texto cualquiera («Solución: 1.Dh5+ g6 2.Dxe5»).
    const JUGADA = /(?:^|[\s.(])((?:[KQRBNDTAC]?[a-h]?[1-8]?[x:]?[a-h][1-8](?:=?[QRBNDTAC])?|[O0]-[O0](?:-[O0])?)[+#]?)(?=[\s.,;!?)]|$)/g;

    function turnoDelTexto(s) {
        if (/(juegan|mueven|turno de) (las )?negras|negras (juegan|mueven)|black to (move|play)/i.test(s)) return 'b';
        if (/(juegan|mueven|turno de) (las )?blancas|blancas (juegan|mueven)|white to (move|play)/i.test(s)) return 'w';
        return null;
    }

    function fenCompleto(m, texto) {
        return [m[1], m[2] || turnoDelTexto(texto || '') || 'w', m[3] || '-', m[4] || '-', m[5] || '0', m[6] || '1'].join(' ');
    }

    // Texto de jugadas → {intro, items: [{san, nota}]}: quita números, resultados, variantes (…) y valoraciones.
    function fichas(texto) {
        const items = [];
        let intro = '', i = 0;
        const s = String(texto || '');
        const nota = c => {
            const k = /\[%clk\s+(\d+):(\d+):(\d+(?:\.\d+)?)\]/.exec(c);              // reloj de Chess.com / Lichess
            if (k && items.length) items[items.length - 1].clk = Math.round(+k[1] * 3600 + +k[2] * 60 + +k[3]);
            c = c.replace(/\[%[^\]]*\]/g, '').trim(); if (!c) return; if (items.length) items[items.length - 1].nota = (items[items.length - 1].nota ? items[items.length - 1].nota + ' ' : '') + c; else intro += (intro ? ' ' : '') + c; };
        while (i < s.length) {
            const c = s[i];
            if (c === '{') { const f = s.indexOf('}', i); nota(s.slice(i + 1, f < 0 ? s.length : f)); i = f < 0 ? s.length : f + 1; continue; }
            if (c === ';') { const f = s.indexOf('\n', i); nota(s.slice(i + 1, f < 0 ? s.length : f)); i = f < 0 ? s.length : f + 1; continue; }
            if (c === '(') { let n = 0; for (; i < s.length; i++) { if (s[i] === '(') n++; else if (s[i] === ')' && --n === 0) break; } i++; continue; }
            if (/\s/.test(c)) { i++; continue; }
            let f = i;
            while (f < s.length && !/[\s{(;]/.test(s[f])) f++;
            let t = s.slice(i, f);
            i = f;
            t = t.replace(/^\d+\s*\.+/, '').replace(/^…/, '').replace(/[!?]+$/, '').replace(/e\.p\.$/, '');
            if (!t || /^\.+$/.test(t) || RESULTADO.test(t) || /^\$\d+$/.test(t) || /^\d+$/.test(t)) continue;
            t = t.replace(/^[0O]-[0O]-[0O]/, 'O-O-O').replace(/^[0O]-[0O](?!-)/, 'O-O').replace(/:/g, 'x');
            items.push({san: t, nota: ''});
        }
        return {intro: intro.trim(), items};
    }

    // Valoraciones de los libros (!, ?, $1…) convertidas en consejo para la explicación.
    const GLIFOS = {'!': '¡Buena jugada!', '!!': '¡Jugada brillante!', '?': 'Error.', '??': 'Error grave: ¡trampa!', '!?': 'Jugada interesante.', '?!': 'Jugada dudosa.',
        '$1': '¡Buena jugada!', '$2': 'Error.', '$3': '¡Jugada brillante!', '$4': 'Error grave: ¡trampa!', '$5': 'Jugada interesante.', '$6': 'Jugada dudosa.',
        '$10': 'Posición igualada.', '$13': 'Posición poco clara.', '$14': 'Las blancas están un poco mejor.', '$15': 'Las negras están un poco mejor.',
        '$16': 'Las blancas están mejor.', '$17': 'Las negras están mejor.', '$18': 'Las blancas tienen ventaja decisiva.', '$19': 'Las negras tienen ventaja decisiva.'};

    // Texto de jugadas CON variantes → árbol: [{san, nota}, {var: [...]}, …]. Una variante (…) es otra opción para la jugada anterior.
    function arbol(texto) {
        const s = String(texto || '');
        let i = 0, hayVar = false;
        function secuencia() {
            const seq = [];
            const nota = c => {
                c = c.replace(/\[%[^\]]*\]/g, '').trim();
                if (!c) return;
                const ult = [...seq].reverse().find(x => x.san);
                if (ult) ult.nota = (ult.nota ? ult.nota + ' ' : '') + c; else seq.intro = (seq.intro ? seq.intro + ' ' : '') + c;
            };
            while (i < s.length) {
                const c = s[i];
                if (c === '{') { const f = s.indexOf('}', i); nota(s.slice(i + 1, f < 0 ? s.length : f)); i = f < 0 ? s.length : f + 1; continue; }
                if (c === ';') { const f = s.indexOf('\n', i); nota(s.slice(i + 1, f < 0 ? s.length : f)); i = f < 0 ? s.length : f + 1; continue; }
                if (c === '(') { i++; hayVar = true; const v = secuencia(); if (seq.some(x => x.san)) seq.push({var: v}); continue; }
                if (c === ')') { i++; return seq; }
                if (/\s/.test(c)) { i++; continue; }
                let f = i;
                while (f < s.length && !/[\s{(;)]/.test(s[f])) f++;
                let t = s.slice(i, f);
                i = f;
                if (GLIFOS[t]) { const ult = [...seq].reverse().find(x => x.san); if (ult) ult.nota = GLIFOS[t] + (ult.nota ? ' ' + ult.nota : ''); continue; }
                t = t.replace(/^\d+\s*\.+/, '').replace(/^…/, '').replace(/e\.p\.$/, '');
                const g = /([!?]+)$/.exec(t);
                t = t.replace(/[!?]+$/, '');
                if (!t || /^\.+$/.test(t) || RESULTADO.test(t) || /^\$\d+$/.test(t) || /^\d+$/.test(t)) continue;
                t = t.replace(/^[0O]-[0O]-[0O]/, 'O-O-O').replace(/^[0O]-[0O](?!-)/, 'O-O').replace(/:/g, 'x');
                seq.push({san: t, nota: g && GLIFOS[g[1]] ? GLIFOS[g[1]] : ''});
            }
            return seq;
        }
        const seq = secuencia();
        return {seq, hayVar};
    }
    // Todas las ramas del árbol: la línea principal primero. Cada rama: lista de {san, nota}.
    function ramas(seq, base) {
        const out = [], actual = (base || []).slice();
        let intro = seq.intro || '';
        for (const el of seq) {
            if (el.var) { out.push(...ramas(el.var, actual.slice(0, actual.length - 1))); continue; }
            const x = {san: el.san, nota: el.nota || ''};
            if (intro) { x.nota = intro + (x.nota ? ' ' + x.nota : ''); intro = ''; }
            actual.push(x);
        }
        out.unshift(actual);
        return out;
    }
    // Nombre de una rama: desde donde se aparta de la línea principal (y, si hace falta, de la rama más parecida).
    function nombreRama(jugadas, previas, fen0) {
        if (!previas.length) return 'Línea principal';
        const comun = o => { let k = 0; while (k < jugadas.length && k < o.length && jugadas[k][0] === o[k][0]) k++; return k; };
        const negras0 = (fen0 || '').split(' ')[1] === 'b', num0 = +((fen0 || '').split(' ')[5] || 1);
        const et = (j, siempre) => { const ply = j + (negras0 ? 1 : 0), n = num0 + Math.floor(ply / 2); return ply % 2 === 0 ? n + '.' + jugadas[j][0] : (siempre ? n + '...' : '') + jugadas[j][0]; };
        const desde = (k, cuantas) => jugadas.slice(k, k + cuantas).map((x, d) => et(k + d, d === 0)).join(' ');
        const k0 = comun(previas[0]);
        const k1 = Math.max(...previas.map(comun));
        if (k0 >= jugadas.length) return 'Línea principal';
        if (k1 <= k0 + 1) return desde(k0, 3);
        return desde(k0, 1) + ' · ' + desde(Math.min(k1, jugadas.length - 1), 2);
    }

    function aIngles(san) {
        let t = san.replace(/^P(?=[a-h])/, '');
        if (ES[t[0]]) t = ES[t[0]] + t.slice(1);
        return t.replace(/=?([DTAC])([+#]?)$/, (m, p, x) => '=' + ES[p] + x);
    }

    // Juega las fichas desde la posición. Prueba inglés y español (primero el que parezca el idioma del texto).
    function jugar(Chess, fen, items) {
        let ch;
        try { ch = new Chess(fen || undefined); } catch (e) { return {jugadas: [], error: 'La posición (FEN) no es válida: ' + e.message}; }
        const espanol = items.some(t => /^[DTAC][a-h1-8x]/.test(t.san) || /=[DTAC]/.test(t.san));
        const jugadas = [];
        for (const it of items) {
            let r = null;
            for (const cand of (espanol ? [aIngles(it.san), it.san] : [it.san, aIngles(it.san)])) {
                try { r = ch.move(cand); } catch (e) { r = null; }
                if (r) break;
            }
            if (!r) return {jugadas, ch, error: `No entendí la jugada «${it.san}» (la número ${jugadas.length + 1}).`};
            jugadas.push([r.san, it.nota || '']);
        }
        return {jugadas, ch};
    }

    // --- Búsqueda de mates cortos (para ejercicios sin solución) -------------------------------------------------
    function buscarMate(Chess, fen, maximo) {
        const ch = new Chess(fen);
        let nodos = 0;
        const LIMITE = 250000;
        function fuerza(n) {           // ¿el que mueve da mate en n?  devuelve la jugada o null
            const movs = ch.moves();
            const orden = n >= 3 ? movs.filter(m => /[+#]/.test(m)) : movs;      // a 3 jugadas, solo jaques
            for (const m of orden) {
                if (++nodos > LIMITE) return null;
                ch.move(m);
                let ok;
                if (ch.isCheckmate()) ok = true;
                else if (n === 1 || ch.isGameOver()) ok = false;
                else ok = ch.moves().every(r => { ch.move(r); const v = fuerza(n - 1) !== null; ch.undo(); return v; });
                ch.undo();
                if (ok) return m;
            }
            return null;
        }
        for (let n = 1; n <= maximo; n++) {
            nodos = 0;
            const m = fuerza(n);
            if (!m) continue;
            // La línea: la jugada, una respuesta y así hasta el mate.
            const linea = [];
            let k = n;
            const c2 = new Chess(fen);
            let jugada = m;
            while (jugada) {
                c2.move(jugada); linea.push(jugada);
                if (c2.isCheckmate() || --k === 0) break;
                const resp = c2.moves()[0];
                c2.move(resp); linea.push(resp);
                ch.load(c2.fen());
                jugada = fuerza(k);
            }
            if (c2.isCheckmate()) return {n, sol: linea};
        }
        return null;
    }

    function ejercicioDe(Chess, fen, texto, titulo, aviso) {
        const {items} = fichas(texto.replace(FEN, ' '));
        // Solo lo que parece jugada (el resto es texto del libro: «Juegan blancas y ganan»).
        const candidatas = [];
        let m;
        JUGADA.lastIndex = 0;
        const limpio = texto.replace(FEN, ' ');
        while ((m = JUGADA.exec(limpio))) candidatas.push({san: m[1].replace(/^[0O]-[0O]-[0O]/, 'O-O-O').replace(/^[0O]-[0O](?!-)/, 'O-O').replace(/:/g, 'x'), nota: ''});
        const usar = candidatas.length ? candidatas : items;
        const r = jugar(Chess, fen, usar);
        if (r.error && !r.jugadas.length && !r.ch) return {tipo: 'error', error: r.error};
        let sol = r.jugadas.map(j => j[0]);
        if (sol.length % 2 === 0 && sol.length) sol = sol.slice(0, -1);        // termina en la respuesta del rival
        const resto = limpio.replace(JUGADA, ' ').replace(/\d+\.+/g, ' ').replace(/\s+/g, ' ').replace(/^[\s.,;:-]+|[\s.,;:-]+$/g, '').trim();
        const nota = resto.length > 2 && resto.length < 200 ? resto : '';
        if (sol.length) {
            const c = new Chess(fen); sol.forEach(s => c.move(s));
            const mate = c.isCheckmate();
            return {tipo: 'ejercicio', fen, sol, mate, titulo: titulo || nota || (mate ? `Mate en ${Math.ceil(sol.length / 2)}` : 'Ejercicio'), nota, aviso};
        }
        const busca = buscarMate(Chess, fen, 3);
        if (busca) return {tipo: 'ejercicio', fen, sol: busca.sol, mate: true, titulo: titulo || nota || `Mate en ${busca.n}`, nota, encontrado: true, aviso};
        return {tipo: 'posicion', fen, titulo: titulo || nota || 'Posición para analizar', nota, aviso};
    }

    function leer(texto, Chess) {
        const items = [], avisos = [];
        const lineas = String(texto || '').replace(/\r/g, '').split('\n');
        let actual = {cab: {}, mov: ''}, pendiente = null;
        const cerrarPendiente = () => {
            if (!pendiente) return;
            const e = ejercicioDe(Chess, pendiente.fen, pendiente.texto, pendiente.titulo);
            if (e.tipo === 'error') avisos.push(e.error); else items.push(e);
            pendiente = null;
        };
        const cerrarPartida = () => {
            const {cab, mov} = actual;
            actual = {cab: {}, mov: ''};
            const arb = arbol(mov);
            if (arb.hayVar) {
                const fen = cab.FEN ? fenCompleto(FEN.exec(cab.FEN) || [], '') : '';
                const lineas = [];
                for (const r of ramas(arb.seq)) {
                    const j = jugar(Chess, fen, r);
                    if (j.error) avisos.push('Rama: ' + j.error);
                    if (!j.jugadas.length) continue;
                    const clave = j.jugadas.map(x => x[0]).join(' ');
                    if (lineas.some(l => l.clave === clave || l.clave.startsWith(clave + ' '))) continue;      // repetida o contenida en otra
                    lineas.push({clave, jugadas: j.jugadas, nombre: nombreRama(j.jugadas, lineas.map(l => l.jugadas), fen)});
                }
                const titulo = cab.StudyName && cab.ChapterName ? cab.ChapterName : [cab.Event && cab.Event !== '?' ? cab.Event : '', cab.Chapter || cab.ChapterName || '', cab.White && cab.White !== '?' && !/repertor/i.test(cab.Event || '') ? cab.White : ''].filter(Boolean).join(' · ');
                if (lineas.length) items.push({tipo: 'repertorio', fen, titulo: titulo || 'Repertorio', nota: (arb.seq.intro || '').slice(0, 300),
                    ramas: lineas.map(l => ({nombre: l.nombre, jugadas: l.jugadas})), grupo: cab.StudyName || '', lado: /negras|black/i.test(cab.Orientation || cab.Event || '') ? 'b' : 'w'});
                return;
            }
            const f = fichas(mov);
            if (!f.items.length) return;
            const fen = cab.FEN ? fenCompleto(FEN.exec(cab.FEN) || [], '') : '';
            const r = jugar(Chess, fen, f.items);
            if (r.error) avisos.push(r.error + (r.jugadas.length ? ` Se guardan las ${r.jugadas.length} primeras.` : ''));
            if (!r.jugadas.length) return;
            const nombres = [cab.White, cab.Black].filter(x => x && x !== '?').join(' – ');
            const titulo = cab.StudyName && cab.ChapterName ? cab.ChapterName : [nombres, cab.Event && cab.Event !== '?' ? cab.Event : ''].filter(Boolean).join(' · ');
            if (fen && r.jugadas.length <= 9) {              // un PGN con posición inicial y pocas jugadas: es un ejercicio
                let sol = r.jugadas.map(j => j[0]);
                if (sol.length % 2 === 0) sol = sol.slice(0, -1);
                const c = new Chess(fen); sol.forEach(s => c.move(s));
                items.push({tipo: 'ejercicio', fen, sol, mate: c.isCheckmate(), titulo: titulo || (c.isCheckmate() ? `Mate en ${Math.ceil(sol.length / 2)}` : 'Ejercicio'), nota: f.intro});
            } else {
                const p = {tipo: 'partida', fen, jugadas: r.jugadas, titulo: titulo || 'Partida: ' + r.jugadas.slice(0, 4).map((j, k) => (k % 2 ? '' : (k / 2 + 1) + '.') + j[0]).join(' '), nota: f.intro, resultado: cab.Result || '', grupo: cab.StudyName || ''};
                const rel = f.items.slice(0, r.jugadas.length).map(it => it.clk === undefined ? -1 : it.clk);
                if (rel.some(x => x >= 0)) { p.relojes = rel; p.inc = +((/\+(\d+)/.exec(cab.TimeControl || '') || [])[1] || 0); }
                items.push(p);
            }
        };
        for (const linea of lineas) {
            const cab = /^\s*\[(\w+)\s+"(.*)"\s*\]\s*$/.exec(linea);
            if (cab) { cerrarPendiente(); if (actual.mov.trim()) cerrarPartida(); actual.cab[cab[1]] = cab[2]; continue; }
            const f = FEN.exec(linea);
            if (f) {
                cerrarPendiente(); if (actual.mov.trim()) cerrarPartida();
                const antes = linea.slice(0, f.index).replace(/^[\s\d.)-]+/, '').trim();
                pendiente = {fen: fenCompleto(f, linea), texto: linea, titulo: antes.length > 2 ? antes.replace(/[:\s.-]+$/, '').slice(0, 80) : ''};
                continue;
            }
            if (!linea.trim()) {
                cerrarPendiente();
                if (actual.mov.trim()) cerrarPartida();
                continue;
            }
            if (pendiente) pendiente.texto += ' ' + linea;
            else actual.mov += ' ' + linea;
        }
        cerrarPendiente();
        if (actual.mov.trim()) cerrarPartida();
        return {items, avisos};
    }

    // Zip con varios capítulos (.pgn / .txt): se leen en el navegador. Devuelve [{nombre, texto}].
    async function leerZip(buf) {
        const v = new DataView(buf), u8 = new Uint8Array(buf);
        let fin = -1;
        for (let k = buf.byteLength - 22; k >= Math.max(0, buf.byteLength - 70000); k--) if (v.getUint32(k, true) === 0x06054b50) { fin = k; break; }
        if (fin < 0) throw new Error('El archivo no parece un .zip.');
        const n = v.getUint16(fin + 10, true);
        let p = v.getUint32(fin + 16, true), total = 0;
        const salida = [], dec = new TextDecoder('utf-8');
        for (let e = 0; e < n && e < 300; e++) {
            if (v.getUint32(p, true) !== 0x02014b50) break;
            const metodo = v.getUint16(p + 10, true), comp = v.getUint32(p + 20, true), largo = v.getUint32(p + 24, true);
            const ln = v.getUint16(p + 28, true), lx = v.getUint16(p + 30, true), lc = v.getUint16(p + 32, true), local = v.getUint32(p + 42, true);
            const nombre = dec.decode(u8.subarray(p + 46, p + 46 + ln));
            p += 46 + ln + lx + lc;
            if (!/\.(pgn|txt)$/i.test(nombre) || /(^|\/)(__MACOSX|\.)/.test(nombre)) continue;
            total += largo;
            if (total > 8 * 1024 * 1024) throw new Error('El zip trae demasiado texto (máximo 8 MB).');
            const ini = local + 30 + v.getUint16(local + 26, true) + v.getUint16(local + 28, true);
            const datos = u8.slice(ini, ini + comp);
            let bytes;
            if (metodo === 0) bytes = datos;
            else if (metodo === 8) bytes = new Uint8Array(await new Response(new Blob([datos]).stream().pipeThrough(new DecompressionStream('deflate-raw'))).arrayBuffer());
            else continue;
            salida.push({nombre: nombre.split('/').pop().replace(/\.(pgn|txt)$/i, ''), texto: dec.decode(bytes)});
        }
        return salida;
    }

    raiz.LECTOR_AJEDREZ = {leer, fichas, jugar, buscarMate, ejercicioDe, FEN, arbol, ramas, leerZip};
})(typeof window !== 'undefined' ? window : globalThis);
