/* Mappo: mapas conceptuales y organizadores gráficos.
   Núcleo compartido: formas de los nodos, conectores (recta, curva, arco, codo y llave), plantillas, el orden en que
   se dibuja cada parte y el dibujo en canvas o en SVG. Lo usan el programa Mappo, el editor de presentaciones y el
   motor de las presentaciones (static/materiales/presentaciones/motor.js), así el mapa se ve igual en todas partes.

   Un mapa (JSON):
     {v: 1, tipo: <plantilla>, fuente: '' | <letra>, fondo: '#ffffff',
      pref: {forma, estilo, flecha},                         // lo que usan los nodos y enlaces nuevos
      nodos: [{id, x, y, w, h, texto, titulo, forma, relleno, borde, color, grosor, tam, negrita, alinear, va,
               discontinuo, opacidad, auto}],
      enlaces: [{id, de, a, texto, estilo, flecha, discontinuo, color, grosor, tam}]}
*/
(function (global) {
    'use strict';

    const FORMAS = [['redondeado', 'Redondeado'], ['rect', 'Rectángulo'], ['elipse', 'Elipse'], ['rombo', 'Rombo (decisión)'],
        ['hexagono', 'Hexágono'], ['paralelogramo', 'Paralelogramo (datos)'], ['nube', 'Nube'], ['nota', 'Nota'],
        ['subrayado', 'Subrayado (mapa mental)'], ['ninguna', 'Solo texto'], ['punto', 'Punto']];
    const ESTILOS = [['recta', 'Recta'], ['curva', 'Curva'], ['arco', 'Arco'], ['codo', 'En codo (organigrama)'], ['llave', 'Llave (cuadro sinóptico)']];
    const FLECHAS = [['fin', 'Flecha al final'], ['inicio', 'Flecha al inicio'], ['ambas', 'A los dos lados'], ['ninguna', 'Sin flecha']];
    const lim = (x, a, b) => Math.max(a, Math.min(b, x));
    const PAD = 12;
    const ALTO_LINEA = 1.22;           // igual que en el motor de las presentaciones

    // --- Medir y partir textos -------------------------------------------------------------------------------
    let ctxMedir = null;
    const familiaCSS = f => `'${f || 'Nunito'}', 'Nunito', sans-serif`;
    function medidor(fuente) {
        return (texto, tam, negrita) => {
            if (typeof document === 'undefined') return String(texto).length * tam * 0.52;
            ctxMedir = ctxMedir || document.createElement('canvas').getContext('2d');
            ctxMedir.font = `${negrita ? 700 : 400} ${tam}px ${familiaCSS(fuente)}`;
            return ctxMedir.measureText(texto).width;
        };
    }
    const cacheLineas = new Map();
    function partir(texto, ancho, tam, negrita, medir, clave) {
        const k = clave ? [clave, texto, Math.round(ancho), tam, negrita ? 1 : 0].join('|') : null;
        if (k && cacheLineas.has(k)) return cacheLineas.get(k);
        const lineas = [];
        String(texto || '').split('\n').forEach(par => {
            const palabras = par.split(/([^\S\u00a0\u202f]+)/);
            let actual = '';
            palabras.forEach(p => {
                const prueba = actual + p;
                if (actual && medir(prueba.trimEnd(), tam, negrita) > ancho && p.trim()) { lineas.push(actual.trimEnd()); actual = p.trimStart(); }
                else actual = prueba;
            });
            lineas.push(actual.trimEnd());
        });
        if (k) { if (cacheLineas.size > 3000) cacheLineas.clear(); cacheLineas.set(k, lineas); }
        return lineas;
    }

    // --- Colores ---------------------------------------------------------------------------------------------
    function luz(hex) {
        const m = /^#([0-9a-f]{6})$/i.exec(hex || '');
        if (!m) return 1;
        const n = parseInt(m[1], 16), r = (n >> 16) / 255, g = ((n >> 8) & 255) / 255, b = (n & 255) / 255;
        return 0.2126 * r + 0.7152 * g + 0.0722 * b;
    }
    const tintaSobre = fondo => luz(fondo) < 0.5 ? '#f8fafc' : '#1f2937';

    // --- Valores por defecto --------------------------------------------------------------------------------
    const NODO = {texto: '', titulo: '', forma: 'redondeado', relleno: '#dbeafe', borde: '#2563eb', color: '', grosor: 3, tam: 24,
        negrita: false, alinear: 'center', va: 'centro', discontinuo: false, opacidad: 1, auto: false};
    const ENLACE = {texto: '', estilo: 'recta', flecha: 'fin', discontinuo: false, color: '', grosor: 3, tam: 19};
    function normalizar(m) {
        m = m && typeof m === 'object' ? m : {};
        const nodos = (Array.isArray(m.nodos) ? m.nodos : []).filter(n => n && n.id).map(n => Object.assign({}, NODO, n));
        const ids = new Set(nodos.map(n => n.id));
        const enlaces = (Array.isArray(m.enlaces) ? m.enlaces : [])
            .filter(e => e && e.id && ids.has(e.de) && ids.has(e.a) && e.de !== e.a).map(e => Object.assign({}, ENLACE, e));
        return {v: 1, tipo: m.tipo || 'libre', fuente: m.fuente || '', fondo: m.fondo || '#ffffff',
            pref: Object.assign({forma: 'redondeado', estilo: 'recta', flecha: 'fin'}, m.pref || {}), nodos, enlaces};
    }

    // --- Formas ----------------------------------------------------------------------------------------------
    function arco(cx, cy, rx, ry, a0, a1, n) {
        return Array.from({length: n + 1}, (_, k) => { const a = a0 + (a1 - a0) * k / n; return [cx + rx * Math.cos(a), cy + ry * Math.sin(a)]; });
    }
    // Contorno de un nodo: [polilínea cerrada principal, ...líneas extra]. Vacío si la forma no tiene contorno.
    function contorno(n) {
        const x = n.x, y = n.y, w = n.w, h = n.h, cx = x + w / 2, cy = y + h / 2;
        switch (n.forma) {
            case 'rect': return [[[x, y], [x + w, y], [x + w, y + h], [x, y + h], [x, y]]];
            case 'elipse': return [arco(cx, cy, w / 2, h / 2, -Math.PI / 2, 1.5 * Math.PI, 72)];
            case 'punto': return [arco(cx, cy, w / 2, h / 2, -Math.PI / 2, 1.5 * Math.PI, 20)];
            case 'rombo': return [[[cx, y], [x + w, cy], [cx, y + h], [x, cy], [cx, y]]];
            case 'hexagono': { const d = Math.min(w * 0.18, h * 0.5); return [[[x + d, y], [x + w - d, y], [x + w, cy], [x + w - d, y + h], [x + d, y + h], [x, cy], [x + d, y]]]; }
            case 'paralelogramo': { const d = Math.min(w * 0.18, h * 0.6); return [[[x + d, y], [x + w, y], [x + w - d, y + h], [x, y + h], [x + d, y]]]; }
            case 'nube': {
                const p = [], N = Math.max(7, Math.round((w + h) / 45));
                for (let k = 0; k <= 120; k++) {
                    const a = -Math.PI / 2 + 2 * Math.PI * k / 120, f = 0.84 + 0.16 * Math.abs(Math.sin(N * a / 2));
                    p.push([cx + w / 2 * f * Math.cos(a), cy + h / 2 * f * Math.sin(a)]);
                }
                return [p];
            }
            case 'nota': { const c = Math.min(w, h) * 0.18; return [[[x, y], [x + w, y], [x + w, y + h - c], [x + w - c, y + h], [x, y + h], [x, y]], [[x + w - c, y + h], [x + w - c, y + h - c], [x + w, y + h - c]]]; }
            case 'subrayado': return [[[x, y + h], [x + w, y + h]]];
            case 'ninguna': return [];
            default: {
                const r = Math.min(Math.min(w, h) * 0.24, 26), p = [];
                p.push(...arco(x + w - r, y + r, r, r, -Math.PI / 2, 0, 8));
                p.push(...arco(x + w - r, y + h - r, r, r, 0, Math.PI / 2, 8));
                p.push(...arco(x + r, y + h - r, r, r, Math.PI / 2, Math.PI, 8));
                p.push(...arco(x + r, y + r, r, r, Math.PI, 1.5 * Math.PI, 8));
                p.push([x + w - r, y]);
                return [p];
            }
        }
    }
    const cerrada = forma => !['subrayado', 'ninguna'].includes(forma);
    const conBanda = n => !!n.titulo && ['rect', 'redondeado', 'nota'].includes(n.forma);
    function altoBanda(n) { return Math.round((n.tam || 24) * 1.1 * ALTO_LINEA + PAD * 1.2); }

    // Parte de una polilínea cerrada que queda por encima de y = yc (para la banda del título).
    function cortarArriba(poli, yc) {
        const out = [];
        for (let i = 0; i < poli.length - 1; i++) {
            const a = poli[i], b = poli[i + 1], ia = a[1] <= yc, ib = b[1] <= yc;
            if (ia) out.push(a);
            if (ia !== ib) { const t = (yc - a[1]) / (b[1] - a[1]); out.push([a[0] + (b[0] - a[0]) * t, yc]); }
        }
        if (out.length) out.push(out[0]);
        return out;
    }

    // Caja donde va el texto de un nodo (dentro de la forma).
    function cajaTexto(n) {
        let x = n.x + PAD, y = n.y + PAD * 0.7, w = n.w - 2 * PAD, h = n.h - PAD * 1.4;
        switch (n.forma) {
            case 'elipse': case 'nube': x = n.x + n.w * 0.15; y = n.y + n.h * 0.15; w = n.w * 0.7; h = n.h * 0.7; break;
            case 'rombo': x = n.x + n.w * 0.22; y = n.y + n.h * 0.22; w = n.w * 0.56; h = n.h * 0.56; break;
            case 'hexagono': case 'paralelogramo': { const d = Math.min(n.w * 0.18, n.h * 0.5); x = n.x + d + 4; w = n.w - 2 * d - 8; break; }
            case 'subrayado': x = n.x + 4; w = n.w - 8; y = n.y + 2; h = n.h - 8; break;
            case 'ninguna': x = n.x + 2; w = n.w - 4; y = n.y + 2; h = n.h - 4; break;
            case 'punto': x = n.x; y = n.y; w = n.w; h = n.h; break;
        }
        if (conBanda(n)) { const b = altoBanda(n); y = n.y + b + PAD * 0.5; h = n.h - b - PAD; }
        return {x, y, w: Math.max(10, w), h: Math.max(10, h)};
    }

    // Punto del borde de un nodo en dirección a (hx, hy).
    function borde(n, hx, hy) {
        const cx = n.x + n.w / 2, cy = n.y + n.h / 2, dx = hx - cx, dy = hy - cy;
        if (!dx && !dy) return [cx, cy];
        let t;
        if (['elipse', 'nube', 'punto'].includes(n.forma)) t = 1 / Math.hypot(dx / (n.w / 2), dy / (n.h / 2));
        else if (n.forma === 'rombo') t = 1 / (Math.abs(dx) / (n.w / 2) + Math.abs(dy) / (n.h / 2));
        else t = Math.min(dx ? (n.w / 2) / Math.abs(dx) : Infinity, dy ? (n.h / 2) / Math.abs(dy) : Infinity);
        t = Math.min(t, 1);
        return [cx + dx * t, cy + dy * t];
    }

    // --- Conectores ------------------------------------------------------------------------------------------
    function bezier(p0, c1, c2, p1, n) {
        n = n || 28;
        return Array.from({length: n + 1}, (_, k) => {
            const t = k / n, u = 1 - t;
            return [u * u * u * p0[0] + 3 * u * u * t * c1[0] + 3 * u * t * t * c2[0] + t * t * t * p1[0],
                u * u * u * p0[1] + 3 * u * u * t * c1[1] + 3 * u * t * t * c2[1] + t * t * t * p1[1]];
        });
    }
    function cuad(p0, c, p1, n) {
        n = n || 10;
        return Array.from({length: n + 1}, (_, k) => {
            const t = k / n, u = 1 - t;
            return [u * u * p0[0] + 2 * u * t * c[0] + t * t * p1[0], u * u * p0[1] + 2 * u * t * c[1] + t * t * p1[1]];
        });
    }
    const largo = p => { let L = 0; for (let k = 1; k < p.length; k++) L += Math.hypot(p[k][0] - p[k - 1][0], p[k][1] - p[k - 1][1]); return L; };
    // Punto a la distancia d desde el comienzo de la polilínea.
    function puntoA(p, d) {
        for (let k = 1; k < p.length; k++) {
            const s = Math.hypot(p[k][0] - p[k - 1][0], p[k][1] - p[k - 1][1]);
            if (d <= s) { const t = s ? d / s : 0; return [p[k - 1][0] + (p[k][0] - p[k - 1][0]) * t, p[k - 1][1] + (p[k][1] - p[k - 1][1]) * t]; }
            d -= s;
        }
        return p[p.length - 1].slice();
    }
    // La polilínea sin los primeros d0 y los últimos d1 de largo.
    function recortar(p, d0, d1) {
        const L = largo(p);
        if (L <= d0 + d1 + 1) return p;
        const out = [puntoA(p, d0)];
        let acc = 0;
        for (let k = 1; k < p.length; k++) {
            acc += Math.hypot(p[k][0] - p[k - 1][0], p[k][1] - p[k - 1][1]);
            if (acc > d0 && acc < L - d1) out.push(p[k]);
        }
        out.push(puntoA(p, L - d1));
        return out;
    }
    function cabeza(tip, atras, s) {
        const dx = tip[0] - atras[0], dy = tip[1] - atras[1], L = Math.hypot(dx, dy) || 1, ux = dx / L, uy = dy / L;
        const bx = tip[0] - ux * s, by = tip[1] - uy * s, nx = -uy * s * 0.52, ny = ux * s * 0.52;
        return [[bx + nx, by + ny], tip.slice(), [bx - nx, by - ny], [bx + nx, by + ny]];
    }
    const ancla = n => n.forma === 'subrayado' ? n.y + n.h : n.y + n.h / 2;

    // Recorrido de un enlace de A a B. orient: 'v' | 'h' | '' (para los codos de un mismo padre) y medio (bus común).
    function recorrido(e, A, B, grupo) {
        const ca = [A.x + A.w / 2, A.y + A.h / 2], cb = [B.x + B.w / 2, B.y + B.h / 2];
        const dx = cb[0] - ca[0], dy = cb[1] - ca[1];
        if (e.estilo === 'curva') {
            if (Math.abs(dx) >= Math.abs(dy) * 0.9) {
                const s = dx >= 0 ? 1 : -1, p0 = [s > 0 ? A.x + A.w : A.x, ancla(A)], p1 = [s > 0 ? B.x : B.x + B.w, ancla(B)];
                const mx = (p0[0] + p1[0]) / 2;
                return Object.assign(bezier(p0, [mx, p0[1]], [mx, p1[1]], p1), {bez: [p0, [mx, p0[1]], [mx, p1[1]], p1]});
            }
            const s = dy >= 0 ? 1 : -1, p0 = [ca[0], s > 0 ? A.y + A.h : A.y], p1 = [cb[0], s > 0 ? B.y : B.y + B.h];
            const my = (p0[1] + p1[1]) / 2;
            return Object.assign(bezier(p0, [p0[0], my], [p1[0], my], p1), {bez: [p0, [p0[0], my], [p1[0], my], p1]});
        }
        if (e.estilo === 'arco') {
            const L = Math.hypot(dx, dy) || 1, c = [(ca[0] + cb[0]) / 2 + dy / L * L * 0.28, (ca[1] + cb[1]) / 2 - dx / L * L * 0.28];
            const q0 = borde(A, c[0], c[1]), q1 = borde(B, c[0], c[1]);
            return Object.assign(cuad(q0, c, q1, 24), {bez: [q0, c, q1]});
        }
        if (e.estilo === 'codo') {
            const gapV = B.y >= A.y + A.h || B.y + B.h <= A.y, gapH = B.x >= A.x + A.w || B.x + B.w <= A.x;
            if (!grupo && gapV && gapH) {          // una sola línea en diagonal: en «L», sale por arriba o abajo y entra por un lado
                const p0 = [ca[0], dy > 0 ? A.y + A.h : A.y], p1 = [dx > 0 ? B.x : B.x + B.w, cb[1]];
                return [p0, [ca[0], cb[1]], p1];
            }
            const vert = grupo && grupo.orient ? grupo.orient === 'v' : Math.abs(dy) >= Math.abs(dx);
            if (vert) {
                const s = dy >= 0 ? 1 : -1, p0 = [ca[0], s > 0 ? A.y + A.h : A.y], p1 = [cb[0], s > 0 ? B.y : B.y + B.h];
                const ym = grupo && grupo.medio != null ? grupo.medio : (p0[1] + p1[1]) / 2;
                return Math.abs(p0[0] - p1[0]) < 1 ? [p0, p1] : [p0, [p0[0], ym], [p1[0], ym], p1];
            }
            const s = dx >= 0 ? 1 : -1, p0 = [s > 0 ? A.x + A.w : A.x, ca[1]], p1 = [s > 0 ? B.x : B.x + B.w, cb[1]];
            const xm = grupo && grupo.medio != null ? grupo.medio : (p0[0] + p1[0]) / 2;
            return Math.abs(p0[1] - p1[1]) < 1 ? [p0, p1] : [p0, [xm, p0[1]], [xm, p1[1]], p1];
        }
        return [borde(A, cb[0], cb[1]), borde(B, ca[0], ca[1])];
    }

    // Llave «{» del padre A hacia sus hijos (a la derecha o abajo).
    function llave(A, hijos, grosor) {
        const top = Math.min(...hijos.map(h => h.y)), bot = Math.max(...hijos.map(h => h.y + h.h));
        const izq = Math.min(...hijos.map(h => h.x)), der = Math.max(...hijos.map(h => h.x + h.w));
        const abajo = izq < A.x + A.w - 4 && top >= A.y + A.h - 4;
        // u: a lo largo de la llave; v: hacia los hijos.
        let u0, u1, v0, v1, ut;
        if (abajo) { u0 = izq; u1 = der; v0 = A.y + A.h; v1 = top; ut = A.x + A.w / 2; }
        else { u0 = top; u1 = bot; v0 = A.x + A.w; v1 = izq; ut = A.y + A.h / 2; }
        const gap = Math.max(18, v1 - v0), vs = v0 + gap * 0.62, vt = v0 + gap * 0.18;
        const d = Math.max(4, Math.min(gap * 0.28, (u1 - u0) / 5, 20 + grosor));
        ut = lim(ut, u0 + 2 * d, u1 - 2 * d);
        if (u1 - u0 < 4 * d) ut = (u0 + u1) / 2;
        const P = (u, v) => abajo ? [u, v] : [v, u];
        const pts = [];
        const add = arr => arr.forEach((q, k) => { if (k || !pts.length) pts.push(P(q[0], q[1])); });
        add(cuad([u0, vs + d], [u0, vs], [u0 + d, vs]));
        add([[u0 + d, vs], [ut - d, vs]]);
        add(cuad([ut - d, vs], [ut, vs], [ut, vt]));
        add(cuad([ut, vt], [ut, vs], [ut + d, vs]));
        add([[ut + d, vs], [u1 - d, vs]]);
        add(cuad([u1 - d, vs], [u1, vs], [u1, vs + d]));
        return pts;
    }

    // --- Armar: lo que se dibuja, en orden ------------------------------------------------------------------
    // Devuelve {caja, pasos, peso}. Cada paso es un nodo, un enlace o una llave (con los enlaces que agrupa).
    function armar(mapa, op) {
        op = op || {};
        const m = normalizar(mapa), medir = op.medir || medidor(m.fuente), claveF = (op.claveFuente || m.fuente || 'Nunito');
        const porId = {};
        m.nodos.forEach(n => { porId[n.id] = n; });
        const salidas = {}, entradas = {};
        m.enlaces.forEach(e => { (salidas[e.de] = salidas[e.de] || []).push(e); entradas[e.a] = (entradas[e.a] || 0) + 1; });

        // Codos de un mismo padre: misma orientación y una línea común.
        const grupos = {};
        Object.keys(salidas).forEach(id => {
            const A = porId[id], hijos = salidas[id].filter(e => e.estilo === 'codo').map(e => porId[e.a]);
            if (hijos.length < 2) return;
            const abajo = hijos.every(h => h.y >= A.y + A.h - 2), arriba = hijos.every(h => h.y + h.h <= A.y + 2);
            const der = hijos.every(h => h.x >= A.x + A.w - 2), izq = hijos.every(h => h.x + h.w <= A.x + 2);
            if (abajo) grupos[id] = {orient: 'v', medio: (A.y + A.h + Math.min(...hijos.map(h => h.y))) / 2};
            else if (arriba) grupos[id] = {orient: 'v', medio: (A.y + Math.max(...hijos.map(h => h.y + h.h))) / 2};
            else if (der) grupos[id] = {orient: 'h', medio: (A.x + A.w + Math.min(...hijos.map(h => h.x))) / 2};
            else if (izq) grupos[id] = {orient: 'h', medio: (A.x + Math.max(...hijos.map(h => h.x + h.w))) / 2};
        });

        const pasos = [];
        let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
        const crecer = (x, y) => { if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; };

        function pasoNodo(n) {
            crecer(n.x, n.y); crecer(n.x + n.w, n.y + n.h);
            const trazos = contorno(n), caja = cajaTexto(n), tam = n.tam || 24;
            const lineas = n.texto ? partir(n.texto, caja.w, tam, n.negrita, medir, claveF) : [];
            const paso = {clase: 'nodo', id: n.id, nodo: n, trazos, cerrado: cerrada(n.forma) && trazos.length > 0,
                relleno: n.forma === 'punto' ? (n.relleno || n.borde) : n.relleno, borde: n.borde, grosor: n.forma === 'punto' ? 0 : n.grosor,
                discontinuo: n.discontinuo, opacidad: n.opacidad == null ? 1 : n.opacidad,
                texto: n.texto ? {texto: n.texto, lineas, tam, negrita: n.negrita, alinear: n.alinear || 'center', va: n.va || 'centro', color: n.color, ...caja} : null,
                peso: 1 + Math.min(2.5, (n.texto || '').length / 28) + (n.titulo ? 0.6 : 0)};
            if (n.titulo) {
                const tt = Math.round(tam * 1.1);
                if (conBanda(n)) {
                    const hb = altoBanda(n), banda = cortarArriba(trazos[0], n.y + hb);
                    paso.banda = {trazo: banda, color: n.borde || '#2563eb'};
                    paso.titulo = {texto: n.titulo, lineas: partir(n.titulo, n.w - 2 * PAD, tt, true, medir, claveF), tam: tt, negrita: true,
                        alinear: 'center', va: 'centro', color: tintaSobre(n.borde || '#2563eb'), x: n.x + PAD, y: n.y + 2, w: n.w - 2 * PAD, h: hb - 4};
                } else {
                    paso.titulo = {texto: n.titulo, lineas: partir(n.titulo, n.w - 4, tt, true, medir, claveF), tam: tt, negrita: true,
                        alinear: 'center', va: 'centro', color: n.color, x: n.x + 2, y: n.y - tt * ALTO_LINEA - 6, w: n.w - 4, h: tt * ALTO_LINEA};
                    crecer(n.x, paso.titulo.y);
                }
            }
            pasos.push(paso);
        }
        function etiquetaEn(texto, tam, punto) {
            const lineas = partir(texto, 230, tam, false, medir, claveF);
            const w = Math.max(...lineas.map(l => medir(l, tam, false))) + 12, h = lineas.length * tam * ALTO_LINEA + 6;
            crecer(punto[0] - w / 2, punto[1] - h / 2); crecer(punto[0] + w / 2, punto[1] + h / 2);
            return {texto, lineas, tam, w, h, cx: punto[0], cy: punto[1]};
        }
        function pasoEnlace(e) {
            const A = porId[e.de], B = porId[e.a];
            let p = recorrido(e, A, B, grupos[e.de]);
            const s = 7 + (e.grosor || 3) * 2.4, flechas = [];
            const fin = e.flecha === 'fin' || e.flecha === 'ambas', ini = e.flecha === 'inicio' || e.flecha === 'ambas';
            const L = largo(p);
            if (fin && L > s) flechas.push(cabeza(p[p.length - 1], puntoA(p, Math.max(0, L - s)), s));
            if (ini && L > s) flechas.push(cabeza(p[0], puntoA(p, Math.min(L, s)), s));
            const medio = puntoA(p, L / 2), ruta = p;
            p = recortar(p, ini ? s * 0.6 : 0, fin ? s * 0.6 : 0);
            p.forEach(q => crecer(q[0], q[1]));
            // ruta: el recorrido completo, de borde a borde (en PowerPoint la punta de flecha la pone la línea misma).
            pasos.push({clase: 'enlace', id: e.id, enlace: e, trazos: [p], ruta, flechas, color: e.color, grosor: e.grosor, discontinuo: e.discontinuo,
                etiqueta: e.texto ? etiquetaEn(e.texto, e.tam || 19, medio) : null, peso: 0.6 + (e.texto ? 0.5 : 0)});
        }
        function pasoLlave(A, lista) {
            const hijos = lista.map(e => porId[e.a]), e0 = lista[0];
            const p = llave(A, hijos, e0.grosor || 3);
            p.forEach(q => crecer(q[0], q[1]));
            pasos.push({clase: 'llave', id: 'llave-' + A.id, ids: lista.map(e => e.id), enlace: e0, trazos: [p], flechas: [], color: e0.color,
                grosor: e0.grosor, discontinuo: e0.discontinuo, etiqueta: null, peso: 0.9});
        }

        // Recorrido por niveles desde las raíces (en el orden de la lista): cada nodo, sus enlaces y sus hijos.
        const visto = new Set(), hecho = new Set(), llaves = new Set();
        function recorrer(raiz) {
            if (visto.has(raiz.id)) return;
            visto.add(raiz.id); pasoNodo(raiz);
            const cola = [raiz];
            while (cola.length) {
                const n = cola.shift();
                (salidas[n.id] || []).forEach(e => {
                    if (hecho.has(e.id)) return;
                    if (e.estilo === 'llave') {
                        if (llaves.has(n.id)) return;
                        llaves.add(n.id);
                        const grupo = salidas[n.id].filter(x => x.estilo === 'llave');
                        grupo.forEach(x => hecho.add(x.id));
                        pasoLlave(n, grupo);
                        grupo.forEach(x => { const h = porId[x.a]; if (!visto.has(h.id)) { visto.add(h.id); pasoNodo(h); cola.push(h); } });
                        return;
                    }
                    hecho.add(e.id); pasoEnlace(e);
                    const h = porId[e.a];
                    if (!visto.has(h.id)) { visto.add(h.id); pasoNodo(h); cola.push(h); }
                });
            }
        }
        m.nodos.filter(n => !entradas[n.id]).forEach(recorrer);
        m.nodos.forEach(recorrer);                        // lo que quedó en ciclos
        m.enlaces.forEach(e => { if (!hecho.has(e.id) && e.estilo !== 'llave') { hecho.add(e.id); pasoEnlace(e); } });

        if (!isFinite(x0)) { x0 = 0; y0 = 0; x1 = 100; y1 = 60; }
        const mg = op.margen == null ? 16 : op.margen;
        return {mapa: m, pasos, caja: {x0: x0 - mg, y0: y0 - mg, x1: x1 + mg, y1: y1 + mg}, peso: pasos.reduce((a, p) => a + p.peso, 0)};
    }

    // --- Dibujo en canvas (completo) -------------------------------------------------------------------------
    function camino(ctx, poli, cerrar) {
        ctx.moveTo(poli[0][0], poli[0][1]);
        for (let k = 1; k < poli.length; k++) ctx.lineTo(poli[k][0], poli[k][1]);
        if (cerrar) ctx.closePath();
    }
    function textoCanvas(ctx, t, color, fuente) {
        ctx.save();
        ctx.font = `${t.negrita ? 700 : 400} ${t.tam}px ${familiaCSS(fuente)}`;
        ctx.fillStyle = color; ctx.textBaseline = 'top';
        const alto = t.tam * ALTO_LINEA, y0 = t.va === 'arriba' ? t.y : t.y + (t.h - t.lineas.length * alto) / 2;
        t.lineas.forEach((l, k) => {
            const ancho = ctx.measureText(l).width, x = t.alinear === 'left' ? t.x : t.alinear === 'right' ? t.x + t.w - ancho : t.x + (t.w - ancho) / 2;
            ctx.fillText(l, x, y0 + k * alto);
        });
        ctx.restore();
    }
    function colorTextoNodo(paso, tinta) {
        if (paso.texto && paso.texto.color) return paso.texto.color;
        return paso.relleno && paso.cerrado && paso.opacidad >= 0.5 ? tintaSobre(paso.relleno) : tinta;
    }
    function dibujarPaso(ctx, paso, op) {
        const tinta = op.tinta, fuente = op.fuente;
        ctx.save();
        ctx.lineCap = 'round'; ctx.lineJoin = 'round';
        if (paso.clase === 'nodo') {
            if (paso.cerrado && paso.relleno) {
                ctx.save(); ctx.globalAlpha *= paso.opacidad; ctx.fillStyle = paso.relleno;
                ctx.beginPath(); camino(ctx, paso.trazos[0], true); ctx.fill(); ctx.restore();
            }
            if (paso.banda && paso.banda.trazo.length) { ctx.fillStyle = paso.banda.color; ctx.beginPath(); camino(ctx, paso.banda.trazo, true); ctx.fill(); }
            if (paso.grosor > 0 && paso.trazos.length) {
                ctx.strokeStyle = paso.borde || tinta; ctx.lineWidth = paso.grosor;
                if (paso.discontinuo) ctx.setLineDash([paso.grosor * 3, paso.grosor * 2.2]);
                ctx.beginPath(); paso.trazos.forEach((t, k) => camino(ctx, t, k === 0 && paso.cerrado)); ctx.stroke();
                ctx.setLineDash([]);
            }
            if (paso.titulo) textoCanvas(ctx, paso.titulo, paso.titulo.color || tinta, fuente);
            if (paso.texto) textoCanvas(ctx, paso.texto, colorTextoNodo(paso, tinta), fuente);
        } else {
            const color = paso.color || tinta;
            ctx.strokeStyle = color; ctx.lineWidth = paso.grosor || 3;
            if (paso.discontinuo) ctx.setLineDash([paso.grosor * 3, paso.grosor * 2.2]);
            ctx.beginPath(); paso.trazos.forEach(t => camino(ctx, t, false)); ctx.stroke();
            ctx.setLineDash([]);
            ctx.fillStyle = color;
            paso.flechas.forEach(f => { ctx.beginPath(); camino(ctx, f, true); ctx.fill(); });
            if (paso.etiqueta) {
                const e = paso.etiqueta;
                ctx.fillStyle = op.fondo; ctx.fillRect(e.cx - e.w / 2, e.cy - e.h / 2, e.w, e.h);
                textoCanvas(ctx, {lineas: e.lineas, tam: e.tam, negrita: false, alinear: 'center', va: 'centro', x: e.cx - e.w / 2, y: e.cy - e.h / 2, w: e.w, h: e.h},
                    tinta, fuente);
            }
        }
        ctx.restore();
    }
    // Dibuja el mapa completo dentro de (0, 0, ancho, alto), centrado. Devuelve la escala usada.
    function dibujar(ctx, mapa, ancho, alto, op) {
        op = op || {};
        const arm = op.armado || armar(mapa), c = arm.caja, m = arm.mapa;
        const fondo = op.fondo || m.fondo || '#ffffff', tinta = op.tinta || tintaSobre(fondo);
        const k = Math.min(ancho / (c.x1 - c.x0), alto / (c.y1 - c.y0)) * (op.zoom || 1);
        ctx.save();
        if (!op.transparente) { ctx.fillStyle = fondo; ctx.fillRect(0, 0, ancho, alto); }
        ctx.translate((ancho - (c.x1 - c.x0) * k) / 2 - c.x0 * k, (alto - (c.y1 - c.y0) * k) / 2 - c.y0 * k);
        ctx.scale(k, k);
        arm.pasos.forEach(p => dibujarPaso(ctx, p, {tinta, fondo, fuente: m.fuente}));
        ctx.restore();
        return k;
    }

    // --- SVG -------------------------------------------------------------------------------------------------
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]));
    const r1 = v => Math.round(v * 10) / 10;
    const d = (poli, cerrar) => 'M' + poli.map(q => r1(q[0]) + ' ' + r1(q[1])).join('L') + (cerrar ? 'Z' : '');
    function textoSvg(t, color, fuente) {
        const alto = t.tam * ALTO_LINEA, y0 = t.va === 'arriba' ? t.y : t.y + (t.h - t.lineas.length * alto) / 2;
        const ancla = t.alinear === 'left' ? 'start' : t.alinear === 'right' ? 'end' : 'middle';
        const x = t.alinear === 'left' ? t.x : t.alinear === 'right' ? t.x + t.w : t.x + t.w / 2;
        return `<text font-family="${esc(familiaCSS(fuente))}" font-size="${t.tam}" font-weight="${t.negrita ? 700 : 400}" fill="${color}" text-anchor="${ancla}">` +
            t.lineas.map((l, k) => `<tspan x="${r1(x)}" y="${r1(y0 + k * alto + t.tam * 0.92)}">${esc(l) || ' '}</tspan>`).join('') + '</text>';
    }
    function svgPaso(paso, op) {
        const tinta = op.tinta, fuente = op.fuente, edit = !!op.editor;
        const raya = g => paso.discontinuo ? ` stroke-dasharray="${r1(g * 3)} ${r1(g * 2.2)}"` : '';
        if (paso.clase === 'nodo') {
            const n = paso.nodo;
            let g = `<g class="mp-nodo${op.sel && op.sel.has(paso.id) ? ' sel' : ''}" data-id="${esc(paso.id)}">`;
            if (paso.cerrado) g += `<path d="${d(paso.trazos[0], true)}" fill="${paso.relleno || (edit ? 'transparent' : 'none')}"${paso.relleno && paso.opacidad < 1 ? ` fill-opacity="${paso.opacidad}"` : ''}/>`;
            else if (edit) g += `<rect x="${r1(n.x)}" y="${r1(n.y)}" width="${r1(n.w)}" height="${r1(n.h)}" fill="transparent"/>`;
            if (paso.banda && paso.banda.trazo.length) g += `<path d="${d(paso.banda.trazo, true)}" fill="${paso.banda.color}"/>`;
            if (paso.grosor > 0 && paso.trazos.length)
                g += `<path d="${paso.trazos.map((t, k) => d(t, k === 0 && paso.cerrado)).join('')}" fill="none" stroke="${paso.borde || tinta}" stroke-width="${paso.grosor}" stroke-linejoin="round" stroke-linecap="round"${raya(paso.grosor)}/>`;
            if (paso.titulo) g += textoSvg(paso.titulo, paso.titulo.color || tinta, fuente);
            if (paso.texto) g += textoSvg(paso.texto, colorTextoNodo(paso, tinta), fuente);
            return g + '</g>';
        }
        const color = paso.color || tinta, ids = paso.ids ? paso.ids.join(' ') : paso.id;
        let g = `<g class="mp-enlace${op.sel && (paso.ids || [paso.id]).some(i => op.sel.has(i)) ? ' sel' : ''}" data-id="${esc(paso.ids ? paso.ids[0] : paso.id)}" data-ids="${esc(ids)}">`;
        const camino = paso.trazos.map(t => d(t, false)).join('');
        if (edit) g += `<path d="${camino}" fill="none" stroke="transparent" stroke-width="${Math.max(16, (paso.grosor || 3) + 12)}"/>`;
        g += `<path class="mp-linea" d="${camino}" fill="none" stroke="${color}" stroke-width="${paso.grosor || 3}" stroke-linejoin="round" stroke-linecap="round"${raya(paso.grosor || 3)}/>`;
        paso.flechas.forEach(f => { g += `<path d="${d(f, true)}" fill="${color}"/>`; });
        if (paso.etiqueta) {
            const e = paso.etiqueta;
            g += `<rect x="${r1(e.cx - e.w / 2)}" y="${r1(e.cy - e.h / 2)}" width="${r1(e.w)}" height="${r1(e.h)}" rx="4" fill="${op.fondo}"/>` +
                textoSvg({lineas: e.lineas, tam: e.tam, negrita: false, alinear: 'center', va: 'centro', x: e.cx - e.w / 2, y: e.cy - e.h / 2, w: e.w, h: e.h}, tinta, fuente);
        }
        return g + '</g>';
    }
    // SVG completo (para descargar). op.armado opcional.
    function svg(mapa, op) {
        op = op || {};
        const arm = op.armado || armar(mapa), c = arm.caja, m = arm.mapa, fondo = m.fondo || '#ffffff', tinta = tintaSobre(fondo);
        const w = r1(c.x1 - c.x0), h = r1(c.y1 - c.y0);
        return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="${r1(c.x0)} ${r1(c.y0)} ${w} ${h}" width="${w}" height="${h}">` +
            `<rect x="${r1(c.x0)}" y="${r1(c.y0)}" width="${w}" height="${h}" fill="${fondo}"/>` +
            arm.pasos.map(p => svgPaso(p, {tinta, fondo, fuente: m.fuente})).join('') + '</svg>';
    }

    // --- Proposiciones (texto) -------------------------------------------------------------------------------
    function proposiciones(mapa) {
        const m = normalizar(mapa), porId = {}, usados = new Set(), out = [];
        const t = n => ((n.titulo ? n.titulo + ': ' : '') + (n.texto || '')).replace(/\s+/g, ' ').trim();
        m.nodos.forEach(n => { porId[n.id] = n; });
        m.enlaces.forEach(e => {
            const A = porId[e.de], B = porId[e.a];
            if (!t(A) || !t(B)) return;
            usados.add(A.id); usados.add(B.id);
            out.push(e.texto ? `${t(A)} → ${e.texto.replace(/\s+/g, ' ').trim()} → ${t(B)}` : `${t(A)} → ${t(B)}`);
        });
        m.nodos.forEach(n => { if (!usados.has(n.id) && t(n)) out.push(t(n)); });
        return out;
    }

    // --- Ordenar automáticamente -----------------------------------------------------------------------------
    function arbol(m) {
        const entradas = {}, hijos = {};
        m.enlaces.forEach(e => { entradas[e.a] = true; });
        const visto = new Set(), raices = m.nodos.filter(n => !entradas[n.id]);
        if (!raices.length && m.nodos.length) raices.push(m.nodos[0]);
        const porId = {};
        m.nodos.forEach(n => { porId[n.id] = n; hijos[n.id] = []; });
        const cola = [];
        raices.forEach(r => { visto.add(r.id); cola.push(r); });
        while (cola.length) {
            const n = cola.shift();
            m.enlaces.filter(e => e.de === n.id).forEach(e => { if (!visto.has(e.a)) { visto.add(e.a); hijos[n.id].push(porId[e.a]); cola.push(porId[e.a]); } });
        }
        m.nodos.forEach(n => { if (!visto.has(n.id)) { visto.add(n.id); raices.push(n); } });
        return {raices, hijos};
    }
    function ordenar(mapa, modo) {
        const m = mapa;
        if (!m.nodos.length) return m;
        const {raices, hijos} = arbol(m), ref = {x: raices[0].x, y: raices[0].y};
        if (modo === 'radial') {
            const hojas = n => hijos[n.id].length ? hijos[n.id].reduce((a, h) => a + hojas(h), 0) : 1;
            const r0 = raices[0], cx = r0.x + r0.w / 2, cy = r0.y + r0.h / 2, R = Math.max(r0.w, r0.h) / 2 + 190;
            const ubicar = (n, a0, a1, nivel) => {
                const total = hijos[n.id].reduce((a, h) => a + hojas(h), 0);
                let a = a0;
                hijos[n.id].forEach(h => {
                    const parte = (a1 - a0) * hojas(h) / total, am = a + parte / 2, r = R + (nivel - 1) * 230;
                    h.x = Math.round(cx + r * Math.cos(am) - h.w / 2); h.y = Math.round(cy + r * Math.sin(am) * 0.72 - h.h / 2);
                    ubicar(h, a, a + parte, nivel + 1);
                    a += parte;
                });
            };
            ubicar(r0, -Math.PI / 2, 1.5 * Math.PI, 1);
            raices.slice(1).forEach((r, k) => { r.x = Math.round(cx - r.w / 2 + (k + 1) * 60); r.y = Math.round(cy + R * 1.8 + k * 40); });
            return m;
        }
        const vert = modo !== 'horizontal', GS = vert ? 40 : 24, GN = vert ? 90 : 110;
        const largoN = n => vert ? n.w : n.h, gruesoN = n => vert ? n.h : n.w;
        const ancho = n => {
            const hs = hijos[n.id];
            if (!hs.length) return largoN(n);
            return Math.max(largoN(n), hs.reduce((a, h) => a + ancho(h), 0) + GS * (hs.length - 1));
        };
        const nivel = [];
        (function medir(ns, k) { if (!ns.length) return; nivel[k] = Math.max(nivel[k] || 0, ...ns.map(gruesoN)); medir(ns.flatMap(n => hijos[n.id]), k + 1); })(raices, 0);
        const pos = [0];
        for (let k = 1; k < nivel.length; k++) pos[k] = pos[k - 1] + nivel[k - 1] + GN;
        const ubicar = (n, a0, k) => {
            const A = ancho(n), c = a0 + (A - largoN(n)) / 2;
            if (vert) { n.x = Math.round(c); n.y = Math.round(pos[k] + (nivel[k] - n.h) / 2); } else { n.y = Math.round(c); n.x = Math.round(pos[k]); }
            const hs = hijos[n.id], totalH = hs.reduce((a, h) => a + ancho(h), 0) + GS * (hs.length - 1);
            let a = a0 + (A - totalH) / 2;
            hs.forEach(h => { ubicar(h, a, k + 1); a += ancho(h) + GS; });
        };
        let a = 0;
        raices.forEach(r => { ubicar(r, a, 0); a += ancho(r) + GS * 2; });
        const dx = ref.x - raices[0].x, dy = ref.y - raices[0].y;
        m.nodos.forEach(n => { n.x += dx; n.y += dy; });
        return m;
    }

    // Ajusta el tamaño de un nodo a su texto (los nodos «auto» crecen y se encogen; los demás solo crecen).
    function ajustar(n, fuente) {
        const medir = medidor(fuente), tam = n.tam || 24, auto = n.auto;
        if (auto && n.forma !== 'punto') {
            const maxW = 300, natural = Math.max(...String(n.texto || ' ').split('\n').map(l => medir(l, tam, n.negrita)), n.titulo ? medir(n.titulo, tam * 1.1, true) : 0);
            const extra = {elipse: 1.45, nube: 1.5, rombo: 1.85, hexagono: 1.25, paralelogramo: 1.3}[n.forma] || 1;
            n.w = Math.round(lim(natural * extra + 2 * PAD + 6, 70, maxW * extra));
        }
        const caja = cajaTexto(n), lineas = partir(n.texto || ' ', caja.w, tam, n.negrita, medir);
        const necesita = lineas.length * tam * ALTO_LINEA, sobra = n.h - caja.h;
        const extraV = {elipse: 1.45, nube: 1.5, rombo: 1.85}[n.forma] || 1;
        const h = Math.round(Math.max(auto ? 30 : 0, necesita * extraV + sobra + (extraV > 1 ? 6 : 0)));
        if (auto || h > n.h) n.h = Math.max(h, n.forma === 'subrayado' ? 34 : 40);
        return n;
    }

    // --- Plantillas ------------------------------------------------------------------------------------------
    const NN = (id, x, y, w, h, texto, o) => Object.assign({}, NODO, {id, x, y, w, h, texto}, o || {});
    const LL = (id, de, a, texto, o) => Object.assign({}, ENLACE, {id, de, a, texto: texto || ''}, o || {});
    const VERDE = {relleno: '#dcfce7', borde: '#16a34a'}, AMARILLO = {relleno: '#fef9c3', borde: '#ca8a04'}, AZUL = {relleno: '#dbeafe', borde: '#2563eb'};
    const ROJO = {relleno: '#fee2e2', borde: '#dc2626'}, NARANJA = {relleno: '#ffedd5', borde: '#ea580c'}, MORADO = {relleno: '#ede9fe', borde: '#7c3aed'};
    const GRIS = {relleno: '#f1f5f9', borde: '#475569'};

    const PLANTILLAS = {
        conceptual: {t: 'Mapa conceptual', d: 'Conceptos unidos por palabras de enlace que forman proposiciones.', icono: 'fa-diagram-project', f: () => ({
            pref: {forma: 'redondeado', estilo: 'recta', flecha: 'fin'},
            nodos: [NN('n1', 600, 40, 300, 84, 'Ecosistema', {relleno: '#bfdbfe', borde: '#1d4ed8', tam: 34, negrita: true}),
                NN('n2', 230, 300, 320, 80, 'Factores bióticos', VERDE), NN('n3', 950, 300, 320, 80, 'Factores abióticos', AMARILLO),
                NN('n4', 80, 580, 220, 70, 'Plantas', VERDE), NN('n5', 360, 580, 220, 70, 'Animales', VERDE),
                NN('n6', 880, 580, 200, 70, 'Agua', AMARILLO), NN('n7', 1140, 580, 220, 70, 'Luz solar', AMARILLO)],
            enlaces: [LL('l1', 'n1', 'n2', 'está formado por'), LL('l2', 'n1', 'n3', 'y por'), LL('l3', 'n2', 'n4', 'como'), LL('l4', 'n2', 'n5', 'como'),
                LL('l5', 'n3', 'n6', 'como'), LL('l6', 'n3', 'n7', 'como'), LL('l7', 'n3', 'n2', 'influyen en', {discontinuo: true})]})},
        sinoptico: {t: 'Cuadro sinóptico', d: 'Ideas que se abren en llaves, de lo general a lo particular.', icono: 'fa-code-branch', f: () => {
            const T = {forma: 'ninguna', relleno: '', grosor: 0}, H = Object.assign({}, T, {alinear: 'left', tam: 22});
            return {pref: {forma: 'ninguna', estilo: 'llave', flecha: 'ninguna'},
                nodos: [NN('n1', 40, 370, 220, 80, 'La célula', Object.assign({}, T, {tam: 38, negrita: true})),
                    NN('n2', 380, 170, 240, 60, 'Procariota', Object.assign({}, T, {tam: 30, negrita: true, color: '#1d4ed8'})),
                    NN('n3', 380, 590, 240, 60, 'Eucariota', Object.assign({}, T, {tam: 30, negrita: true, color: '#15803d'})),
                    NN('n4', 760, 70, 520, 54, 'Sin núcleo definido', H), NN('n5', 760, 172, 520, 54, 'ADN libre en el citoplasma', H),
                    NN('n6', 760, 274, 520, 54, 'Ejemplo: las bacterias', H), NN('n7', 760, 490, 520, 54, 'Con núcleo definido', H),
                    NN('n8', 760, 592, 520, 54, 'Animal: sin pared celular', H), NN('n9', 760, 694, 560, 54, 'Vegetal: con pared celular y cloroplastos', H)],
                enlaces: [LL('l1', 'n1', 'n2', '', {estilo: 'llave', flecha: 'ninguna'}), LL('l2', 'n1', 'n3', '', {estilo: 'llave', flecha: 'ninguna'}),
                    ...['n4', 'n5', 'n6'].map((h, k) => LL('l' + (3 + k), 'n2', h, '', {estilo: 'llave', flecha: 'ninguna'})),
                    ...['n7', 'n8', 'n9'].map((h, k) => LL('l' + (6 + k), 'n3', h, '', {estilo: 'llave', flecha: 'ninguna'}))]};
        }},
        red: {t: 'Red de ideas (mapa mental)', d: 'Una idea central con ramas de colores hacia los lados.', icono: 'fa-brain', f: () => {
            const ramas = [['Estados', '#dc2626', 'Sólido, líquido y gaseoso'], ['Ciclo', '#ea580c', 'Evaporación y lluvia'], ['Usos', '#16a34a', 'Consumo y riego'],
                ['Cuidado', '#2563eb', 'Ahorro en la casa'], ['Propiedades', '#7c3aed', 'Disolvente universal'], ['Contaminación', '#db2777', 'Basuras y vertimientos']];
            const nodos = [NN('c', 610, 350, 280, 150, 'El agua', {forma: 'elipse', relleno: '#0284c7', borde: '#0369a1', color: '#ffffff', tam: 42, negrita: true})], enlaces = [];
            ramas.forEach(([t, col, sub], k) => {
                const izq = k >= 3, fila = k % 3, y = 110 + fila * 270;
                nodos.push(NN('r' + k, izq ? 290 : 990, y, 220, 60, t, {forma: 'subrayado', relleno: '', borde: col, color: col, grosor: 5, tam: 28, negrita: true}));
                nodos.push(NN('s' + k, izq ? 30 : 1250, y + 4, 220, 56, sub, {forma: 'subrayado', relleno: '', borde: col, grosor: 3, tam: 20}));
                enlaces.push(LL('l' + k, 'c', 'r' + k, '', {estilo: 'curva', flecha: 'ninguna', color: col, grosor: 6}));
                enlaces.push(LL('m' + k, 'r' + k, 's' + k, '', {estilo: 'curva', flecha: 'ninguna', color: col, grosor: 3}));
            });
            return {pref: {forma: 'subrayado', estilo: 'curva', flecha: 'ninguna'}, nodos, enlaces};
        }},
        dofa: {t: 'Matriz DOFA', d: 'Debilidades, oportunidades, fortalezas y amenazas en cuatro cuadrantes.', icono: 'fa-table-cells-large', f: () => {
            const B = {forma: 'rect', alinear: 'left', va: 'arriba', tam: 24, grosor: 3};
            return {pref: {forma: 'rect', estilo: 'recta', flecha: 'fin'},
                nodos: [NN('t', 300, 18, 900, 70, 'Matriz DOFA: proyecto de aula', {forma: 'ninguna', relleno: '', grosor: 0, tam: 36, negrita: true}),
                    NN('d', 60, 110, 680, 340, '• Poco tiempo para ensayar\n• Faltan materiales', Object.assign({titulo: 'Debilidades (internas)'}, B, ROJO)),
                    NN('o', 760, 110, 680, 340, '• Feria de ciencias municipal\n• Apoyo de las familias', Object.assign({titulo: 'Oportunidades (externas)'}, B, VERDE)),
                    NN('f', 60, 470, 680, 340, '• Estudiantes motivados\n• Docentes con experiencia', Object.assign({titulo: 'Fortalezas (internas)'}, B, AZUL)),
                    NN('a', 760, 470, 680, 340, '• Lluvias que cancelan salidas\n• Cambios en el calendario', Object.assign({titulo: 'Amenazas (externas)'}, B, NARANJA))],
                enlaces: []};
        }},
        flujo: {t: 'Diagrama de flujo', d: 'Inicio, pasos, decisiones (sí / no) y fin.', icono: 'fa-diagram-next', f: () => ({
            pref: {forma: 'rect', estilo: 'recta', flecha: 'fin'},
            nodos: [NN('n1', 650, 20, 200, 70, 'Inicio', Object.assign({forma: 'elipse', negrita: true}, VERDE)),
                NN('n2', 600, 140, 300, 80, 'Leer el problema', {forma: 'rect'}),
                NN('n3', 575, 280, 350, 170, '¿Entendí la pregunta?', Object.assign({forma: 'rombo'}, AMARILLO)),
                NN('n4', 600, 520, 300, 80, 'Resolver y verificar', {forma: 'rect'}),
                NN('n5', 650, 670, 200, 70, 'Fin', Object.assign({forma: 'elipse', negrita: true}, ROJO)),
                NN('n6', 1080, 325, 300, 80, 'Releer y subrayar los datos', Object.assign({forma: 'rect'}, MORADO))],
            enlaces: [LL('l1', 'n1', 'n2'), LL('l2', 'n2', 'n3'), LL('l3', 'n3', 'n4', 'Sí'), LL('l4', 'n4', 'n5'), LL('l5', 'n3', 'n6', 'No'),
                LL('l6', 'n6', 'n2', '', {estilo: 'codo'})]})},
        espina: {t: 'Espina de pescado', d: 'Causas agrupadas por categorías que llegan a un problema.', icono: 'fa-fish', f: () => {
            const CAT = Object.assign({forma: 'rect', negrita: true, tam: 26}, AZUL), CAUSA = {forma: 'ninguna', relleno: '', grosor: 0, tam: 20, alinear: 'left'};
            const P = {forma: 'punto', w: 14, h: 14, relleno: '#334155', borde: '#334155', grosor: 0};
            return {pref: {forma: 'rect', estilo: 'recta', flecha: 'fin'},
                nodos: [NN('t0', 40, 393, 14, 14, '', P), NN('cab', 1150, 330, 320, 140, 'Bajo rendimiento en lectura', Object.assign({forma: 'rect', negrita: true, tam: 28}, ROJO)),
                    NN('c1', 240, 60, 260, 70, 'Métodos', CAT), NN('k1', 455, 185, 250, 60, 'Clases muy expositivas', CAUSA), NN('s1', 513, 393, 14, 14, '', P),
                    NN('c2', 640, 60, 260, 70, 'Materiales', CAT), NN('k2', 855, 185, 250, 60, 'Pocos libros en el aula', CAUSA), NN('s2', 913, 393, 14, 14, '', P),
                    NN('c3', 240, 670, 260, 70, 'Estudiantes', CAT), NN('k3', 455, 555, 250, 60, 'Poco hábito de lectura', CAUSA),
                    NN('c4', 640, 670, 260, 70, 'Entorno', CAT), NN('k4', 855, 555, 250, 60, 'Ruido y falta de espacio', CAUSA)],
                enlaces: [LL('l0', 't0', 'cab', '', {grosor: 6}), LL('l1', 'c1', 's1', '', {flecha: 'ninguna'}), LL('l2', 'c2', 's2', '', {flecha: 'ninguna'}),
                    LL('l3', 'c3', 's1', '', {flecha: 'ninguna'}), LL('l4', 'c4', 's2', '', {flecha: 'ninguna'})]};
        }},
        tiempo: {t: 'Línea de tiempo', d: 'Hechos en orden sobre un eje con fechas.', icono: 'fa-timeline', f: () => {
            const P = {forma: 'punto', grosor: 0}, hechos = [['1985', 'Se funda la escuela', '#2563eb'], ['1998', 'Primera promoción de bachilleres', '#16a34a'],
                ['2010', 'Llega la sala de sistemas', '#ca8a04'], ['2018', 'Nace el proyecto ambiental', '#ea580c'], ['2026', 'Inauguración de la nueva sede', '#7c3aed']];
            const nodos = [NN('a0', 40, 414, 12, 12, '', Object.assign({relleno: '#334155', borde: '#334155'}, P)), NN('a1', 1452, 414, 12, 12, '', Object.assign({relleno: '#334155', borde: '#334155'}, P))];
            const enlaces = [LL('eje', 'a0', 'a1', '', {grosor: 6, color: '#334155'})];
            hechos.forEach(([anio, txt, col], k) => {
                const x = 200 + k * 280, arriba = k % 2 === 0;
                nodos.push(NN('h' + k, x - 125, arriba ? 150 : 540, 250, 150, txt, {forma: 'redondeado', titulo: anio, relleno: '#ffffff', borde: col, tam: 22}));
                nodos.push(NN('p' + k, x - 11, 409, 22, 22, '', Object.assign({relleno: col, borde: col}, P)));
                enlaces.push(LL('e' + k, 'h' + k, 'p' + k, '', {flecha: 'ninguna', discontinuo: true, grosor: 2, color: col}));
            });
            return {pref: {forma: 'redondeado', estilo: 'recta', flecha: 'ninguna'}, nodos, enlaces};
        }},
        comparativo: {t: 'Cuadro comparativo', d: 'Una tabla para comparar dos o más cosas según criterios.', icono: 'fa-table', f: () => {
            const filas = [['Criterio', 'Célula animal', 'Célula vegetal'], ['Pared celular', 'No tiene', 'Sí tiene'], ['Cloroplastos', 'No tiene', 'Sí tiene'],
                ['Vacuolas', 'Pequeñas y varias', 'Una grande central']];
            const anchos = [360, 480, 480], nodos = [NN('t', 300, 10, 900, 70, 'Cuadro comparativo', {forma: 'ninguna', relleno: '', grosor: 0, tam: 36, negrita: true})];
            filas.forEach((f, i) => {
                let x = 90;
                f.forEach((txt, j) => {
                    const cab = i === 0, prim = j === 0;
                    nodos.push(NN(`c${i}${j}`, x, 100 + (i ? 110 + (i - 1) * 140 : 0), anchos[j], cab ? 110 : 140, txt, {forma: 'rect', grosor: 2, borde: '#334155', tam: 26,
                        relleno: cab ? '#1e40af' : prim ? '#e0e7ff' : '#ffffff', color: cab ? '#ffffff' : '', negrita: cab || prim}));
                    x += anchos[j];
                });
            });
            return {pref: {forma: 'rect', estilo: 'recta', flecha: 'fin'}, nodos, enlaces: []};
        }},
        venn: {t: 'Diagrama de Venn', d: 'Lo propio de cada grupo y lo que tienen en común.', icono: 'fa-circle-half-stroke', f: () => {
            const T = {forma: 'ninguna', relleno: '', grosor: 0, tam: 24};
            return {pref: {forma: 'ninguna', estilo: 'recta', flecha: 'fin'},
                nodos: [NN('a', 230, 150, 640, 580, '', {forma: 'elipse', relleno: '#3b82f6', borde: '#2563eb', opacidad: 0.22}),
                    NN('b', 630, 150, 640, 580, '', {forma: 'elipse', relleno: '#f59e0b', borde: '#d97706', opacidad: 0.22}),
                    NN('ta', 330, 60, 300, 60, 'Anfibios', Object.assign({}, T, {tam: 34, negrita: true, color: '#1d4ed8'})),
                    NN('tb', 870, 60, 300, 60, 'Reptiles', Object.assign({}, T, {tam: 34, negrita: true, color: '#b45309'})),
                    NN('xa', 290, 340, 300, 200, 'Piel húmeda\nMetamorfosis\nViven en agua y tierra', T),
                    NN('xc', 640, 340, 220, 200, 'Vertebrados\nPonen huevos', Object.assign({}, T, {negrita: true})),
                    NN('xb', 910, 340, 300, 200, 'Piel seca con escamas\nRespiran por pulmones', T)],
                enlaces: []};
        }},
        arbol: {t: 'Organigrama / árbol', d: 'Una jerarquía de arriba hacia abajo con líneas en codo.', icono: 'fa-sitemap', f: () => {
            const L2 = Object.assign({tam: 26, negrita: true}, AZUL), L3 = Object.assign({}, GRIS);
            return {pref: {forma: 'redondeado', estilo: 'codo', flecha: 'ninguna'},
                nodos: [NN('r', 620, 40, 260, 84, 'Animales', {relleno: '#1e40af', borde: '#1e3a8a', color: '#ffffff', tam: 32, negrita: true}),
                    NN('v', 300, 250, 280, 76, 'Vertebrados', L2), NN('i', 920, 250, 280, 76, 'Invertebrados', L2),
                    NN('m', 60, 470, 220, 70, 'Mamíferos', L3), NN('a', 330, 470, 220, 70, 'Aves', L3), NN('p', 600, 470, 220, 70, 'Peces', L3),
                    NN('s', 870, 470, 220, 70, 'Insectos', L3), NN('o', 1140, 470, 220, 70, 'Moluscos', L3)],
                enlaces: ['v', 'i'].map((h, k) => LL('e' + k, 'r', h, '', {estilo: 'codo', flecha: 'ninguna'}))
                    .concat(['m', 'a', 'p'].map((h, k) => LL('f' + k, 'v', h, '', {estilo: 'codo', flecha: 'ninguna'})))
                    .concat(['s', 'o'].map((h, k) => LL('g' + k, 'i', h, '', {estilo: 'codo', flecha: 'ninguna'})))};
        }},
        ciclo: {t: 'Ciclo', d: 'Etapas que se repiten, unidas por flechas en arco.', icono: 'fa-arrows-rotate', f: () => {
            const A = {relleno: '#e0f2fe', borde: '#0284c7', tam: 26, negrita: true}, F = {estilo: 'arco', color: '#0284c7', grosor: 4};
            return {pref: {forma: 'redondeado', estilo: 'arco', flecha: 'fin'},
                nodos: [NN('c', 600, 380, 300, 80, 'Ciclo del agua', {forma: 'ninguna', relleno: '', grosor: 0, tam: 38, negrita: true, color: '#0369a1'}),
                    NN('e', 600, 60, 300, 90, 'Evaporación', A), NN('k', 1100, 375, 300, 90, 'Condensación', A),
                    NN('p', 600, 690, 300, 90, 'Precipitación', A), NN('s', 100, 375, 300, 90, 'Escorrentía e infiltración', A)],
                enlaces: [LL('l1', 'e', 'k', '', F), LL('l2', 'k', 'p', '', F), LL('l3', 'p', 's', '', F), LL('l4', 's', 'e', '', F)]};
        }},
        secuencia: {t: 'Secuencia de pasos', d: 'Pasos en orden, de izquierda a derecha.', icono: 'fa-arrow-right-long', f: () => {
            const pasos = [['1. Observar', AZUL], ['2. Preguntar', VERDE], ['3. Experimentar', AMARILLO], ['4. Concluir', MORADO]];
            return {pref: {forma: 'hexagono', estilo: 'recta', flecha: 'fin'},
                nodos: [NN('t', 400, 200, 700, 80, 'El método científico', {forma: 'ninguna', relleno: '', grosor: 0, tam: 38, negrita: true})]
                    .concat(pasos.map(([t, col], k) => NN('p' + k, 60 + k * 370, 380, 290, 120, t, Object.assign({forma: 'hexagono', tam: 28, negrita: true}, col)))),
                enlaces: [0, 1, 2].map(k => LL('l' + k, 'p' + k, 'p' + (k + 1), '', {grosor: 4}))};
        }},
        sqa: {t: 'Cuadro SQA', d: 'Lo que sé, lo que quiero saber y lo que aprendí.', icono: 'fa-table-columns', f: () => {
            const B = {forma: 'rect', alinear: 'left', va: 'arriba', tam: 24};
            return {pref: {forma: 'rect', estilo: 'recta', flecha: 'fin'},
                nodos: [NN('t', 300, 18, 900, 70, 'Cuadro SQA: los volcanes', {forma: 'ninguna', relleno: '', grosor: 0, tam: 36, negrita: true}),
                    NN('s', 50, 120, 450, 640, '• Expulsan lava\n• Hay volcanes en Colombia', Object.assign({titulo: 'S: lo que sé'}, B, AZUL)),
                    NN('q', 525, 120, 450, 640, '• ¿Por qué hacen erupción?\n• ¿Se pueden predecir?', Object.assign({titulo: 'Q: lo que quiero saber'}, B, AMARILLO)),
                    NN('a', 1000, 120, 450, 640, '• El magma sube por la presión de los gases', Object.assign({titulo: 'A: lo que aprendí'}, B, VERDE))],
                enlaces: []};
        }},
        libre: {t: 'En blanco', d: 'Empiece con una idea y agregue lo que quiera.', icono: 'fa-plus', f: () => ({
            pref: {forma: 'redondeado', estilo: 'recta', flecha: 'fin'},
            nodos: [NN('n1', 600, 380, 300, 90, 'Idea principal', {tam: 32, negrita: true, auto: true})], enlaces: []})},
    };
    function plantilla(tipo) {
        const p = PLANTILLAS[tipo] || PLANTILLAS.libre, datos = p.f();
        return normalizar(Object.assign({v: 1, tipo: PLANTILLAS[tipo] ? tipo : 'libre', fuente: '', fondo: '#ffffff'}, datos));
    }

    // --- Elementos nuevos ------------------------------------------------------------------------------------
    function nuevoId(m, pre) {
        const usados = new Set([...m.nodos.map(n => n.id), ...m.enlaces.map(e => e.id)]);
        let k = m.nodos.length + m.enlaces.length + 1, id;
        do { id = pre + (k++).toString(36); } while (usados.has(id));
        return id;
    }
    function nuevoNodo(m, x, y, texto, base) {
        const pref = m.pref || {}, b = base || {};
        const forma = b.forma || pref.forma || 'redondeado', sinCaja = forma === 'ninguna' || forma === 'subrayado';
        const n = Object.assign({}, NODO, {id: nuevoId(m, 'n'), x: Math.round(x), y: Math.round(y), w: 200, h: forma === 'subrayado' ? 50 : 64,
            texto: texto == null ? '' : texto, forma, auto: true, tam: b.tam || 24, negrita: !!b.negrita,
            relleno: sinCaja ? '' : (b.relleno != null ? b.relleno : '#dbeafe'), borde: b.borde || '#2563eb', grosor: forma === 'ninguna' ? 0 : (b.grosor || 3),
            color: b.color || ''});
        ajustar(n, m.fuente);
        n.x = Math.round(x - n.w / 2); n.y = Math.round(y - n.h / 2);
        m.nodos.push(n);
        return n;
    }
    function nuevoEnlace(m, de, a, base) {
        const pref = m.pref || {}, b = base || {};
        const e = Object.assign({}, ENLACE, {id: nuevoId(m, 'l'), de, a, estilo: b.estilo || pref.estilo || 'recta', flecha: b.flecha || pref.flecha || 'fin',
            color: b.color || '', grosor: b.grosor || 3});
        m.enlaces.push(e);
        return e;
    }

    // --- PowerPoint: el mapa como figuras nativas (materiales/mappo.py → organizador_a_pptx) ------------------
    // Geometría lista para dibujar con formas, textos y líneas editables, ya ajustada (centrada, sin deformar) a la
    // caja op = {x, y, w, h} de la diapositiva (escena de 1600 × 900). tinta y fondo: color del texto y del papel.
    function aPptx(arm, op) {
        op = op || {};
        const c = arm.caja, bw = Math.max(1, c.x1 - c.x0), bh = Math.max(1, c.y1 - c.y0);
        const W = op.w || 1600, H = op.h || 900, k = Math.min(W / bw, H / bh);
        const ox = (op.x || 0) + (W - bw * k) / 2 - c.x0 * k, oy = (op.y || 0) + (H - bh * k) / 2 - c.y0 * k;
        const r2 = v => Math.round(v * 100) / 100, X = v => r2(ox + v * k), Y = v => r2(oy + v * k), S = v => r2(v * k);
        const P = q => [X(q[0]), Y(q[1])], C = b => ({x: X(b.x), y: Y(b.y), w: S(b.w), h: S(b.h)});
        const tinta = op.tinta || '#1f2937', fondo = op.fondo || '#ffffff', nodos = [], lineas = [];
        arm.pasos.forEach(paso => {
            if (paso.clase === 'nodo') {
                const n = paso.nodo, t = paso.titulo;
                const ss = Math.max(1, Math.min(n.w, n.h));
                nodos.push({id: n.id, forma: n.forma, x: X(n.x), y: Y(n.y), w: S(n.w), h: S(n.h),
                    radio: Math.round(Math.min(ss * 0.24, 26) / ss * 1000) / 1000,
                    relleno: paso.cerrado ? (paso.relleno || '') : '', opacidad: paso.opacidad, borde: paso.borde || tinta,
                    grosor: S(paso.grosor || 0), discontinuo: !!paso.discontinuo, texto: n.texto || '', tam: S(n.tam || 24),
                    negrita: !!n.negrita, alinear: n.alinear || 'center', va: n.va || 'centro', color: colorTextoNodo(paso, tinta),
                    caja: C(cajaTexto(n)),
                    titulo: t ? Object.assign(C(t), {texto: t.texto, tam: S(t.tam), color: t.color || tinta, banda: paso.banda ? paso.banda.color : ''}) : null});
                return;
            }
            const e = paso.enlace, ruta = paso.clase === 'llave' ? paso.trazos[0] : (paso.ruta || paso.trazos[0]), g = paso.etiqueta;
            lineas.push({estilo: paso.clase === 'llave' ? 'llave' : e.estilo, de: e.de, a: paso.clase === 'llave' ? '' : e.a,
                flecha: paso.clase === 'llave' ? 'ninguna' : e.flecha, color: paso.color || tinta, grosor: S(paso.grosor || 3),
                discontinuo: !!paso.discontinuo, puntos: ruta.map(P), bez: ruta.bez ? ruta.bez.map(P) : null,
                etiqueta: g ? {texto: g.texto, cx: X(g.cx), cy: Y(g.cy), w: S(g.w), h: S(g.h), tam: S(g.tam)} : null});
        });
        return {v: 1, tinta, fondo, nodos, lineas};
    }

    global.Mappo = {FORMAS, ESTILOS, FLECHAS, PLANTILLAS, NODO, ENLACE, ALTO_LINEA, familiaCSS, medidor, partir, tintaSobre, luz,
        normalizar, contorno, cajaTexto, borde, armar, dibujar, dibujarPaso, svg, svgPaso, proposiciones, ordenar, ajustar, plantilla,
        nuevoNodo, nuevoEnlace, nuevoId, colorTextoNodo, aPptx};
})(typeof window !== 'undefined' ? window : globalThis);
