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
        const nota = c => { c = c.replace(/\[%[^\]]*\]/g, '').trim(); if (!c) return; if (items.length) items[items.length - 1].nota = (items[items.length - 1].nota ? items[items.length - 1].nota + ' ' : '') + c; else intro += (intro ? ' ' : '') + c; };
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
            const f = fichas(mov);
            if (!f.items.length) return;
            const fen = cab.FEN ? fenCompleto(FEN.exec(cab.FEN) || [], '') : '';
            const r = jugar(Chess, fen, f.items);
            if (r.error) avisos.push(r.error + (r.jugadas.length ? ` Se guardan las ${r.jugadas.length} primeras.` : ''));
            if (!r.jugadas.length) return;
            const nombres = [cab.White, cab.Black].filter(x => x && x !== '?').join(' – ');
            const titulo = [nombres, cab.Event && cab.Event !== '?' ? cab.Event : ''].filter(Boolean).join(' · ');
            if (fen && r.jugadas.length <= 9) {              // un PGN con posición inicial y pocas jugadas: es un ejercicio
                let sol = r.jugadas.map(j => j[0]);
                if (sol.length % 2 === 0) sol = sol.slice(0, -1);
                const c = new Chess(fen); sol.forEach(s => c.move(s));
                items.push({tipo: 'ejercicio', fen, sol, mate: c.isCheckmate(), titulo: titulo || (c.isCheckmate() ? `Mate en ${Math.ceil(sol.length / 2)}` : 'Ejercicio'), nota: f.intro});
            } else items.push({tipo: 'partida', fen, jugadas: r.jugadas, titulo: titulo || 'Partida: ' + r.jugadas.slice(0, 4).map((j, k) => (k % 2 ? '' : (k / 2 + 1) + '.') + j[0]).join(' '), nota: f.intro, resultado: cab.Result || ''});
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

    raiz.LECTOR_AJEDREZ = {leer, fichas, jugar, buscarMate, ejercicioDe, FEN};
})(typeof window !== 'undefined' ? window : globalThis);
