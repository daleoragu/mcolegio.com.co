/* «Mi personaje»: el muñeco del docente para sus guías, con globos de diálogo, nubes de pensamiento o ideas.
 *   window.MMPersonaje.svg(look, escena)       → texto SVG de la imagen (se usa también para las miniaturas)
 *   window.MMPersonaje.abrir(actual, alGuardar) → abre el creador
 *     actual: null (uno nuevo) o {id, personaje: {look, escena}} (editar uno que ya está en la guía)
 *     alGuardar(j): j = {id, url, personaje} de la imagen PNG guardada en la nube del docente.
 * Es un dibujo propio, en vectores: se ve nítido en la pantalla, en el PDF y en Word. */
(function () {
    'use strict';
    var CFG = (window.MM || {}).personaje || {};
    var OPC = {};
    try { OPC = JSON.parse(document.getElementById('mm-personaje-opciones').textContent); } catch (e) { OPC = {}; }

    // ------------------------------------------------------------------ utilidades
    function hex2rgb(h) { h = (h || '#000000').replace('#', ''); return [parseInt(h.substr(0, 2), 16), parseInt(h.substr(2, 2), 16), parseInt(h.substr(4, 2), 16)]; }
    function tono(h, f) {          // f < 0 oscurece, f > 0 aclara
        var c = hex2rgb(h).map(function (v) { return Math.round(f < 0 ? v * (1 + f) : v + (255 - v) * f); });
        return '#' + c.map(function (v) { return ('0' + Math.max(0, Math.min(255, v)).toString(16)).slice(-2); }).join('');
    }
    function esc(t) { return String(t).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;'); }
    function at(o) { return Object.keys(o).map(function (k) { return k.replace(/_/g, '-') + '="' + o[k] + '"'; }).join(' '); }
    function p(d, o) { return '<path d="' + d + '" ' + at(o) + '/>'; }
    function c(x, y, r, o) { return '<circle cx="' + x + '" cy="' + y + '" r="' + r + '" ' + at(o) + '/>'; }
    function e(x, y, rx, ry, o) { return '<ellipse cx="' + x + '" cy="' + y + '" rx="' + rx + '" ry="' + ry + '" ' + at(o) + '/>'; }
    var TINTA = '#1f2937';

    // ------------------------------------------------------------------ el personaje (caja de 400 × 520)
    var HOMBRO = { L: [140, 272], R: [260, 272] };
    // Cada pose: codo y mano de cada brazo (vistos de frente), la forma de la mano y lo que sostiene
    var POSES = {
        saludar:  { L: [[122, 345], [134, 404], 'puno'], R: [[312, 238], [320, 170], 'abierta'] },
        explicar: { L: [[122, 345], [134, 404], 'puno'], R: [[304, 322], [292, 246], 'indice', [0, -1]] },
        senalar:  { L: [[122, 345], [134, 404], 'puno'], R: [[318, 264], [370, 240], 'indice', [1, -0.35]] },
        pensar:   { L: [[132, 352], [252, 354], 'puno'], R: [[282, 352], [226, 250], 'indice', [-0.2, -1]] },
        celebrar: { L: [[98, 232], [86, 162], 'abierta'], R: [[302, 232], [314, 162], 'abierta'] },
        leer:     { L: [[124, 352], [168, 336], 'puno'], R: [[276, 352], [232, 336], 'puno'], cosa: 'libro' },
        pulgar:   { L: [[122, 345], [134, 404], 'puno'], R: [[300, 352], [270, 296], 'pulgar'] },
        lupa:     { L: [[122, 345], [134, 404], 'puno'], R: [[308, 310], [302, 242], 'puno'], cosa: 'lupa' },
        puntero:  { L: [[122, 345], [134, 404], 'puno'], R: [[302, 306], [320, 256], 'puno'], cosa: 'puntero' }
    };

    function brazo(lado, pose, L) {
        var s = HOMBRO[lado], b = pose[lado], codo = b[0], mano = b[1];
        var piel = L.piel, borde = tono(L.piel, -0.35);
        var manga = L.ropa === 'bata' ? '#f8fafc' : L.c_ropa;
        var d = 'M' + s[0] + ',' + s[1] + ' L' + codo[0] + ',' + codo[1] + ' L' + mano[0] + ',' + mano[1];
        var out = p(d, { fill: 'none', stroke: borde, stroke_width: 30, stroke_linecap: 'round', stroke_linejoin: 'round' }) +
                  p(d, { fill: 'none', stroke: piel, stroke_width: 25, stroke_linecap: 'round', stroke_linejoin: 'round' });
        // Manga: corta en camiseta y vestido, larga en lo demás (hasta cerca de la muñeca)
        var corta = L.ropa === 'camiseta' || L.ropa === 'vestido';
        var fin = corta ? [s[0] + (codo[0] - s[0]) * 0.5, s[1] + (codo[1] - s[1]) * 0.5]
                        : [codo[0] + (mano[0] - codo[0]) * 0.72, codo[1] + (mano[1] - codo[1]) * 0.72];
        var dm = 'M' + s[0] + ',' + s[1] + ' L' + (corta ? fin[0] + ',' + fin[1] : codo[0] + ',' + codo[1] + ' L' + fin[0] + ',' + fin[1]);
        out += p(dm, { fill: 'none', stroke: tono(manga, -0.3), stroke_width: 34, stroke_linecap: 'round', stroke_linejoin: 'round' }) +
               p(dm, { fill: 'none', stroke: manga, stroke_width: 29, stroke_linecap: 'round', stroke_linejoin: 'round' });
        if (L.ropa === 'bata') out += p(dm, { fill: 'none', stroke: '#e2e8f0', stroke_width: 2, stroke_dasharray: '2 9', stroke_linecap: 'round' });
        // Mano
        var forma = b[2], hx = mano[0], hy = mano[1];
        var dedo = function (dx, dy, largo) {
            var n = Math.sqrt(dx * dx + dy * dy) || 1, x2 = hx + dx / n * largo, y2 = hy + dy / n * largo;
            var dd = 'M' + hx + ',' + hy + ' L' + x2.toFixed(1) + ',' + y2.toFixed(1);
            return p(dd, { stroke: borde, stroke_width: 12, stroke_linecap: 'round' }) + p(dd, { stroke: piel, stroke_width: 8, stroke_linecap: 'round' });
        };
        if (forma === 'indice') out += dedo(b[3][0], b[3][1], 24);
        if (forma === 'pulgar') out += dedo(0, -1, 22);
        if (forma === 'abierta') {
            [-0.55, -0.18, 0.18, 0.55].forEach(function (a) { out += dedo(Math.sin(a), -Math.cos(a), 21); });
            out += dedo(lado === 'R' ? -1 : 1, -0.2, 17);
        }
        out += c(hx, hy, 15, { fill: piel, stroke: borde, stroke_width: 2.5 });
        if (forma === 'puno' || forma === 'pulgar' || forma === 'indice') {
            out += p('M' + (hx - 8) + ',' + (hy - 3) + ' q8,-4 16,0', { fill: 'none', stroke: borde, stroke_width: 1.6, stroke_linecap: 'round' });
        }
        return out;
    }

    function cosa(pose) {
        var R = pose.R[1];
        if (pose.cosa === 'libro') {
            return p('M200,300 L144,292 L140,352 L200,362 Z', { fill: '#f8fafc', stroke: TINTA, stroke_width: 3, stroke_linejoin: 'round' }) +
                   p('M200,300 L256,292 L260,352 L200,362 Z', { fill: '#ffffff', stroke: TINTA, stroke_width: 3, stroke_linejoin: 'round' }) +
                   p('M200,300 L200,362', { stroke: TINTA, stroke_width: 2.5 }) +
                   p('M152,306 L190,311 M152,318 L190,323 M152,330 L184,334 M210,311 L248,306 M210,323 L248,318 M210,334 L240,330',
                     { stroke: '#94a3b8', stroke_width: 2.5, stroke_linecap: 'round' }) +
                   p('M140,352 L200,362 L260,352 L262,360 L200,370 L138,360 Z', { fill: '#2563eb', stroke: TINTA, stroke_width: 3, stroke_linejoin: 'round' });
        }
        if (pose.cosa === 'lupa') {
            return p('M' + R[0] + ',' + R[1] + ' L' + (R[0] + 18) + ',' + (R[1] - 30), { stroke: '#7c4a1e', stroke_width: 9, stroke_linecap: 'round' }) +
                   c(R[0] + 32, R[1] - 56, 28, { fill: '#bae6fd', fill_opacity: 0.55, stroke: '#374151', stroke_width: 7 }) +
                   p('M' + (R[0] + 18) + ',' + (R[1] - 66) + ' q6,-10 16,-10', { fill: 'none', stroke: '#ffffff', stroke_width: 4, stroke_linecap: 'round' });
        }
        if (pose.cosa === 'puntero') {
            return p('M' + (R[0] - 6) + ',' + (R[1] + 8) + ' L' + (R[0] + 74) + ',' + (R[1] - 100), { stroke: '#92400e', stroke_width: 7, stroke_linecap: 'round' }) +
                   c(R[0] + 74, R[1] - 100, 6, { fill: '#dc2626' });
        }
        return '';
    }

    function pelo(L, capa) {
        var h = L.c_pelo, b = tono(L.c_pelo, -0.35), o = { fill: h, stroke: b, stroke_width: 3, stroke_linejoin: 'round' }, s = '';
        var tapa = 'M121,146 C116,88 154,58 200,58 C246,58 284,88 279,146 C268,116 240,100 200,100 C160,100 132,116 121,146 Z';
        var cab = L.cabello;
        if (capa === 'atras') {
            if (cab === 'largo') s += p('M108,150 C98,70 150,44 200,44 C250,44 302,70 292,150 L302,330 C292,348 266,348 256,332 L248,236 L152,236 L144,332 C134,348 108,348 98,330 Z', o);
            if (cab === 'melena') s += p('M108,150 C100,70 150,46 200,46 C250,46 300,70 292,150 L298,236 C284,252 264,250 252,238 L148,238 C136,250 116,252 102,236 Z', o);
            if (cab === 'mono') s += c(200, 50, 30, o);
            if (cab === 'cola') s += p('M256,96 C324,108 322,206 300,268 C294,284 276,280 280,264 C298,206 292,142 250,114 Z', o);
            if (cab === 'afro') {
                for (var i = 0; i <= 12; i++) { var a = Math.PI * (0.92 + i * 1.16 / 12); s += c((200 + Math.cos(a) * 98).toFixed(1), (150 + Math.sin(a) * 96).toFixed(1), 36, o); }
                s += e(200, 128, 104, 88, { fill: h });
            }
            if (cab === 'rizos') {
                [[110, 130], [104, 170], [106, 210], [112, 250], [120, 288], [290, 130], [296, 170], [294, 210], [288, 250], [280, 288],
                 [128, 82], [160, 56], [200, 48], [240, 56], [272, 82]].forEach(function (q) { s += c(q[0], q[1], 30, o); });
                s += p('M112,130 L288,130 L280,290 L120,290 Z', { fill: h });
            }
            if (cab === 'trenzas') {
                [-1, 1].forEach(function (lado) {
                    var x = 200 + lado * 86;
                    for (var j = 0; j < 6; j++) s += e(x, 176 + j * 26, 15, 16, o);
                    s += p('M' + (x - 9) + ',' + (176 + 6 * 26 - 4) + ' l9,22 l9,-22 Z', { fill: L.c_acc, stroke: tono(L.c_acc, -0.3), stroke_width: 2 });
                });
            }
            return s;
        }
        // Delante (sobre la frente)
        if (cab === 'corto') s += p('M121,148 C114,90 150,54 200,54 C252,54 288,90 279,148 C272,120 258,106 240,100 C215,110 180,112 160,100 C140,108 126,124 121,148 Z', o);
        if (cab === 'lado') s += p('M121,150 C112,84 154,52 204,54 C256,56 290,92 279,150 C270,118 254,100 236,96 C204,120 160,124 136,112 C128,124 123,136 121,150 Z', o);
        if (cab === 'rapado') s += p('M124,132 C126,84 158,62 200,62 C242,62 274,84 276,132 C262,106 236,94 200,94 C164,94 138,106 124,132 Z', { fill: h, fill_opacity: 0.75 });
        if (cab === 'calvo') s += e(127, 130, 9, 18, o) + e(273, 130, 9, 18, o);
        if (cab === 'afro') s += p('M124,140 C120,96 150,72 200,72 C250,72 280,96 276,140 C264,118 240,106 200,106 C160,106 136,118 124,140 Z', { fill: h });
        if (cab === 'largo') s += p('M120,150 C112,84 154,50 204,52 C256,54 292,90 280,156 C272,124 252,102 230,96 C214,120 176,132 148,124 C136,134 126,142 120,150 Z', o);
        if (cab === 'melena') s += p('M120,142 C116,80 156,52 200,52 C244,52 284,80 280,142 L270,142 C262,122 252,112 240,110 L160,110 C148,112 138,122 130,142 Z', o);
        if (cab === 'mono' || cab === 'cola' || cab === 'trenzas') s += p(tapa, o);
        if (cab === 'rizos') {
            s += p(tapa, { fill: h });
            [[132, 120], [154, 100], [180, 92], [206, 92], [232, 96], [256, 106], [272, 124]].forEach(function (q) { s += c(q[0], q[1], 17, o); });
        }
        if (cab === 'cola') s += p('M244,82 q22,4 26,24', { fill: 'none', stroke: L.c_acc, stroke_width: 8, stroke_linecap: 'round' });
        return s;
    }

    function ojo(x, y, L, g, lado) {
        var t = TINTA, s = '';
        if (g === 'risa' || (g === 'guino' && lado === 'R')) {
            return p('M' + (x - 10) + ',' + (y + 3) + ' Q' + x + ',' + (y - 9) + ' ' + (x + 10) + ',' + (y + 3), { fill: 'none', stroke: t, stroke_width: 4, stroke_linecap: 'round' });
        }
        var k = g === 'sorprendido' ? 1.25 : 1, dx = g === 'pensativo' ? 3 : 0, dy = g === 'pensativo' ? -4 : 0;
        if (L.ojos === 'grandes') {
            s += e(x, y, 12 * k, 13 * k, { fill: '#ffffff', stroke: t, stroke_width: 2 });
            s += c(x + dx, y + 1 + dy, 7.5, { fill: L.c_ojos }) + c(x + dx, y + 1 + dy, 3.8, { fill: '#0b0f19' });
            s += c(x + dx + 2.5, y - 2 + dy, 2.2, { fill: '#ffffff' });
        } else {
            s += e(x + dx, y + dy, 7 * k, 9 * k, { fill: '#0b0f19' }) + c(x + dx + 2.5, y + dy - 3, 2.5, { fill: '#ffffff' });
        }
        if (L.ojos === 'pestanas') {
            var f = lado === 'L' ? -1 : 1;
            s += p('M' + (x + f * 6) + ',' + (y - 8) + ' l' + (f * 6) + ',-6 M' + (x + f * 9) + ',' + (y - 3) + ' l' + (f * 8) + ',-3', { stroke: t, stroke_width: 2.5, stroke_linecap: 'round' });
        }
        return s;
    }

    function cara(L, g) {
        var piel = L.piel, borde = tono(piel, -0.35), s = '';
        s += c(122, 158, 15, { fill: piel, stroke: borde, stroke_width: 3 }) + c(278, 158, 15, { fill: piel, stroke: borde, stroke_width: 3 });
        s += p('M122,140 C122,80 158,62 200,62 C242,62 278,80 278,140 C278,200 245,236 200,236 C155,236 122,200 122,140 Z', { fill: piel, stroke: borde, stroke_width: 3 });
        if (L.mejillas) s += e(152, 186, 12, 7, { fill: '#fb7185', fill_opacity: 0.3 }) + e(248, 186, 12, 7, { fill: '#fb7185', fill_opacity: 0.3 });
        s += ojo(170, 154, L, g, 'L') + ojo(230, 154, L, g, 'R');
        // Cejas
        var grosor = L.cejas === 'gruesas' ? 6 : 3.5, cb = tono(L.c_pelo, -0.1), alto = g === 'sorprendido' ? -8 : 0;
        var izq = g === 'serio' ? 'M156,132 L184,134' : 'M156,' + (134 + alto) + ' Q170,' + (124 + alto) + ' 184,' + (132 + alto);
        var der = g === 'pensativo' ? 'M216,124 Q230,114 244,124' : g === 'serio' ? 'M216,134 L244,132' : 'M216,' + (132 + alto) + ' Q230,' + (124 + alto) + ' 244,' + (134 + alto);
        s += p(izq, { fill: 'none', stroke: cb, stroke_width: grosor, stroke_linecap: 'round' }) + p(der, { fill: 'none', stroke: cb, stroke_width: grosor, stroke_linecap: 'round' });
        // Nariz
        s += p('M195,174 Q200,181 205,174', { fill: 'none', stroke: borde, stroke_width: 3, stroke_linecap: 'round' });
        // Barba (antes de la boca)
        var bb = { fill: L.c_pelo, stroke: tono(L.c_pelo, -0.35), stroke_width: 2.5, stroke_linejoin: 'round' };
        if (L.barba === 'barba') s += p('M124,150 C126,206 160,242 200,242 C240,242 274,206 276,150 C268,182 252,198 236,202 C226,186 174,186 164,202 C148,198 132,182 124,150 Z', bb);
        if (L.barba === 'bigote' || L.barba === 'candado' || L.barba === 'barba') s += p('M176,192 C184,180 196,184 200,188 C204,184 216,180 224,192 C214,195 206,193 200,195 C194,193 186,195 176,192 Z', bb);
        if (L.barba === 'candado') s += e(200, 226, 15, 11, bb);
        // Boca
        var boca = '#7a2e2e';
        if (g === 'risa') s += p('M178,198 Q200,232 222,198 Z', { fill: boca, stroke: boca, stroke_width: 3, stroke_linejoin: 'round' }) + p('M184,200 L216,200 L214,206 L186,206 Z', { fill: '#ffffff' }) + e(200, 216, 9, 5, { fill: '#f87171' });
        else if (g === 'sorprendido') s += e(200, 206, 8, 10, { fill: boca });
        else if (g === 'pensativo') s += p('M190,207 Q202,202 214,205', { fill: 'none', stroke: boca, stroke_width: 3.5, stroke_linecap: 'round' });
        else if (g === 'serio') s += p('M188,206 L212,206', { fill: 'none', stroke: boca, stroke_width: 3.5, stroke_linecap: 'round' });
        else s += p('M182,200 Q200,218 218,200', { fill: 'none', stroke: boca, stroke_width: 4, stroke_linecap: 'round' });
        // Gafas
        var gf = { fill: '#ffffff', fill_opacity: 0.18, stroke: L.c_gafas, stroke_width: 4 };
        if (L.gafas === 'redondas') s += c(170, 154, 18, gf) + c(230, 154, 18, gf);
        if (L.gafas === 'cuadradas') s += '<rect x="149" y="139" width="42" height="30" rx="7" ' + at(gf) + '/><rect x="209" y="139" width="42" height="30" rx="7" ' + at(gf) + '/>';
        if (L.gafas !== 'no') s += p('M188,152 Q200,146 212,152 M152,150 L124,146 M248,150 L276,146', { fill: 'none', stroke: L.c_gafas, stroke_width: 4, stroke_linecap: 'round' });
        return s;
    }

    function cuerpo(L) {
        var s = '', piel = L.piel, bpiel = tono(piel, -0.35), ropa = L.ropa === 'bata' ? '#f8fafc' : L.c_ropa, br = tono(ropa, -0.3);
        // Piernas y zapatos
        var pant = L.c_pantalon, bp = tono(pant, -0.3);
        if (L.ropa === 'vestido') {
            s += '<rect x="160" y="440" width="28" height="50" rx="12" fill="' + piel + '" stroke="' + bpiel + '" stroke-width="3"/>' +
                 '<rect x="212" y="440" width="28" height="50" rx="12" fill="' + piel + '" stroke="' + bpiel + '" stroke-width="3"/>';
        } else {
            s += '<rect x="152" y="420" width="44" height="72" rx="14" fill="' + pant + '" stroke="' + bp + '" stroke-width="3"/>' +
                 '<rect x="204" y="420" width="44" height="72" rx="14" fill="' + pant + '" stroke="' + bp + '" stroke-width="3"/>';
        }
        s += e(170, 496, 30, 13, { fill: '#3f2a1d', stroke: TINTA, stroke_width: 3 }) + e(230, 496, 30, 13, { fill: '#3f2a1d', stroke: TINTA, stroke_width: 3 });
        // Cuello
        s += '<rect x="186" y="222" width="28" height="34" fill="' + piel + '" stroke="' + bpiel + '" stroke-width="3"/>';
        // Torso
        var torso = 'M126,268 C130,250 160,244 200,244 C240,244 270,250 274,268 L284,420 C284,430 278,434 268,434 L132,434 C122,434 116,430 116,420 Z';
        s += p(torso, { fill: ropa, stroke: br, stroke_width: 3, stroke_linejoin: 'round' });
        if (L.ropa === 'vestido') s += p('M122,396 L278,396 L302,474 C302,480 298,482 292,482 L108,482 C102,482 98,480 98,474 Z', { fill: ropa, stroke: br, stroke_width: 3, stroke_linejoin: 'round' }) +
                                         p('M126,396 L274,396', { stroke: tono(ropa, -0.2), stroke_width: 6 });
        var dentro = L.c_ropa2;
        if (L.ropa === 'camiseta' || L.ropa === 'vestido') s += p('M178,246 Q200,268 222,246', { fill: 'none', stroke: br, stroke_width: 4, stroke_linecap: 'round' });
        if (L.ropa === 'camisa') s += p('M200,250 L200,428', { stroke: br, stroke_width: 2.5 }) + [282, 316, 350, 384].map(function (y) { return c(200, y, 3.5, { fill: br }); }).join('') +
                                      p('M176,244 L200,262 L190,276 Z M224,244 L200,262 L210,276 Z', { fill: tono(ropa, 0.25), stroke: br, stroke_width: 2.5, stroke_linejoin: 'round' });
        if (L.ropa === 'saco' || L.ropa === 'bata') {
            s += p('M174,246 L200,316 L226,246 Z', { fill: dentro, stroke: tono(dentro, -0.3), stroke_width: 2.5, stroke_linejoin: 'round' });
            s += p('M174,246 L196,320 L168,292 L178,276 L162,262 Z M226,246 L204,320 L232,292 L222,276 L238,262 Z', { fill: tono(ropa, L.ropa === 'bata' ? -0.06 : -0.12), stroke: br, stroke_width: 2.5, stroke_linejoin: 'round' });
            s += p('M200,320 L200,432', { stroke: br, stroke_width: 2.5 });
            if (L.ropa === 'saco') s += c(200, 350, 4, { fill: br }) + c(200, 386, 4, { fill: br });
            else s += '<rect x="226" y="352" width="34" height="34" rx="4" fill="none" stroke="#cbd5e1" stroke-width="2.5"/>' +
                      p('M234,352 L234,334 M244,352 L244,338', { stroke: '#2563eb', stroke_width: 4, stroke_linecap: 'round' }) + p('M252,352 L252,336', { stroke: '#dc2626', stroke_width: 4, stroke_linecap: 'round' });
        }
        if (L.ropa === 'sueter') s += p('M178,246 Q200,270 222,246', { fill: 'none', stroke: dentro, stroke_width: 7, stroke_linecap: 'round' }) +
                                      p('M118,416 L282,416', { stroke: br, stroke_width: 10 }) + p('M118,416 L282,416', { stroke: tono(ropa, -0.15), stroke_width: 4, stroke_dasharray: '3 6' });
        // Accesorio
        var ac = L.c_acc, ba = tono(ac, -0.3);
        if (L.accesorio === 'corbata') s += p('M193,250 L207,250 L211,262 L205,268 L213,340 L200,356 L187,340 L195,268 L189,262 Z', { fill: ac, stroke: ba, stroke_width: 2.5, stroke_linejoin: 'round' });
        if (L.accesorio === 'corbatin') s += p('M200,258 L176,246 L176,270 Z M200,258 L224,246 L224,270 Z', { fill: ac, stroke: ba, stroke_width: 2.5, stroke_linejoin: 'round' }) + c(200, 258, 6, { fill: ba });
        if (L.accesorio === 'collar') s += [0, 1, 2, 3, 4, 5, 6, 7, 8].map(function (i) { var a = Math.PI * (0.15 + 0.7 * i / 8); return c((200 - Math.cos(a) * 30).toFixed(1), (250 + Math.sin(a) * 22).toFixed(1), 4.5, { fill: ac, stroke: ba, stroke_width: 1.5 }); }).join('');
        if (L.accesorio === 'panoleta') s += p('M172,246 Q200,262 228,246 L214,290 L200,276 L186,290 Z', { fill: ac, stroke: ba, stroke_width: 2.5, stroke_linejoin: 'round' });
        if (L.accesorio === 'carnet') s += p('M184,248 L196,322 M216,248 L204,322', { stroke: ac, stroke_width: 5, stroke_linecap: 'round' }) +
            '<rect x="182" y="320" width="36" height="46" rx="5" fill="#ffffff" stroke="' + TINTA + '" stroke-width="2.5"/>' +
            '<rect x="182" y="320" width="36" height="10" rx="3" fill="' + ac + '"/>' + c(200, 342, 7, { fill: '#cbd5e1' }) + p('M190,358 L210,358', { stroke: '#cbd5e1', stroke_width: 3, stroke_linecap: 'round' });
        return s;
    }

    function personaje(L, E) {
        var pose = POSES[E.pose] || POSES.saludar;
        return pelo(L, 'atras') + cuerpo(L) + cara(L, E.gesto) + pelo(L, 'delante') +
               (pose.cosa === 'libro' ? cosa(pose) + brazo('L', pose, L) + brazo('R', pose, L)
                                      : brazo('L', pose, L) + brazo('R', pose, L) + cosa(pose));
    }

    // ------------------------------------------------------------------ globos
    var LETRA = "'Trebuchet MS', 'Segoe UI', Arial, sans-serif";
    var medidor = null;
    function partir(texto, ancho, tam, negrilla) {
        medidor = medidor || document.createElement('canvas').getContext('2d');
        medidor.font = (negrilla ? 'bold ' : '') + tam + 'px ' + LETRA;
        var palabras = texto.split(' '), lineas = [], linea = '';
        palabras.forEach(function (w) {
            var prueba = linea ? linea + ' ' + w : w;
            if (medidor.measureText(prueba).width > ancho && linea) { lineas.push(linea); linea = w; } else linea = prueba;
        });
        if (linea) lineas.push(linea);
        var masAncha = Math.max.apply(null, lineas.map(function (l) { return medidor.measureText(l).width; }).concat([0]));
        return { lineas: lineas, cabe: masAncha <= ancho };
    }
    function textoEn(caja, texto, color, negrilla) {
        if (!texto) return '';
        var tam = 50, r;
        for (; tam >= 16; tam -= 2) {
            r = partir(texto, caja.w, tam, negrilla);
            if (r.cabe && r.lineas.length * tam * 1.22 <= caja.h) break;
        }
        var alto = r.lineas.length * tam * 1.22, y0 = caja.y + (caja.h - alto) / 2 + tam * 0.92;
        return '<text x="' + (caja.x + caja.w / 2) + '" y="' + y0.toFixed(1) + '" font-family="' + LETRA + '" font-size="' + tam + '"' +
               (negrilla ? ' font-weight="bold"' : '') + ' fill="' + color + '" text-anchor="middle">' +
               r.lineas.map(function (l, i) { return '<tspan x="' + (caja.x + caja.w / 2) + '" dy="' + (i ? (tam * 1.22).toFixed(1) : 0) + '">' + esc(l) + '</tspan>'; }).join('') + '</text>';
    }
    // Dibuja la forma dos veces: primero gruesa y oscura (el borde), luego blanca encima, para que la cola se una sin raya
    function doble(formas, relleno) {
        return formas.map(function (f) { return f.replace('/>', ' fill="' + TINTA + '" stroke="' + TINTA + '" stroke-width="9" stroke-linejoin="round"/>'); }).join('') +
               formas.map(function (f) { return f.replace('/>', ' fill="' + relleno + '"/>'); }).join('');
    }
    function nube(cx, cy, rx, ry) {
        var f = ['<ellipse cx="' + cx + '" cy="' + cy + '" rx="' + (rx * 0.92) + '" ry="' + (ry * 0.86) + '"/>'], n = 13;
        for (var i = 0; i < n; i++) {
            var a = 2 * Math.PI * i / n, r = Math.min(rx, ry) * (i % 2 ? 0.36 : 0.42);
            f.push('<circle cx="' + (cx + Math.cos(a) * rx * 0.86).toFixed(1) + '" cy="' + (cy + Math.sin(a) * ry * 0.8).toFixed(1) + '" r="' + r.toFixed(1) + '"/>');
        }
        return f;
    }
    function globo(E, B, meta) {
        var s = '', t = E.texto || '', tx = meta[0], ty = meta[1];
        var cx = B.x + B.w / 2, cy = B.y + B.h / 2, hacia = tx > cx ? 1 : -1;
        if (E.globo === 'dialogo') {
            // La cola sale del costado que mira al personaje y llega cerca de la boca
            var bx = hacia > 0 ? B.x + B.w - 30 : B.x + 30, by = Math.min(B.y + B.h - 50, Math.max(B.y + 60, ty - 10));
            var cola = '<path d="M' + bx + ',' + (by - 30) + ' L' + tx + ',' + (ty + 14) + ' L' + bx + ',' + (by + 22) + ' Z"/>';
            s += doble(['<rect x="' + B.x + '" y="' + B.y + '" width="' + B.w + '" height="' + B.h + '" rx="44"/>', cola], '#ffffff');
            s += textoEn({ x: B.x + 30, y: B.y + 24, w: B.w - 60, h: B.h - 48 }, t, '#111827');
        } else if (E.globo === 'pensamiento' || E.globo === 'idea') {
            s += doble(nube(cx, cy, B.w / 2 - 24, B.h / 2 - 18), '#ffffff');
            // Burbujitas hacia la cabeza
            [[0.2, 20], [0.52, 14], [0.8, 9]].forEach(function (q) {
                var ox = hacia > 0 ? B.x + B.w * 0.75 : B.x + B.w * 0.25, oy = B.y + B.h - 10;
                var x = ox + (tx - ox) * q[0], y = oy + (ty - oy) * q[0];
                s += c(x.toFixed(1), y.toFixed(1), q[1], { fill: '#ffffff', stroke: TINTA, stroke_width: 4.5 });
            });
            s += textoEn({ x: B.x + B.w * 0.17, y: B.y + B.h * 0.2, w: B.w * 0.66, h: B.h * 0.6 }, t, '#111827');
            if (E.globo === 'idea') {
                var ix = hacia > 0 ? B.x + B.w - 34 : B.x + 34, iy = B.y + 34;
                s += [0, 1, 2, 3, 4, 5, 6].map(function (i) { var a = Math.PI * (1.05 + i * 0.15); return p('M' + (ix + Math.cos(a) * 36).toFixed(1) + ',' + (iy + Math.sin(a) * 36).toFixed(1) + ' L' + (ix + Math.cos(a) * 48).toFixed(1) + ',' + (iy + Math.sin(a) * 48).toFixed(1), { stroke: '#f59e0b', stroke_width: 5, stroke_linecap: 'round' }); }).join('') +
                     c(ix, iy, 26, { fill: '#fde047', stroke: TINTA, stroke_width: 4 }) +
                     '<rect x="' + (ix - 12) + '" y="' + (iy + 22) + '" width="24" height="16" rx="4" fill="#94a3b8" stroke="' + TINTA + '" stroke-width="3.5"/>' +
                     p('M' + (ix - 8) + ',' + (iy + 4) + ' q8,-14 16,0', { fill: 'none', stroke: '#f59e0b', stroke_width: 3.5, stroke_linecap: 'round' });
            }
        } else if (E.globo === 'grito') {
            var pts = [], n = 24, rx = B.w / 2 - 6, ry = B.h / 2 - 6;
            for (var i = 0; i < n; i++) {
                var a = 2 * Math.PI * i / n, r = i % 2 ? 0.78 : 1;
                pts.push((cx + Math.cos(a) * rx * r).toFixed(1) + ',' + (cy + Math.sin(a) * ry * r).toFixed(1));
            }
            var punta = '<path d="M' + (cx + hacia * rx * 0.7) + ',' + (cy - 26) + ' L' + tx + ',' + (ty + 10) + ' L' + (cx + hacia * rx * 0.7) + ',' + (cy + 26) + ' Z"/>';
            s += doble(['<polygon points="' + pts.join(' ') + '"/>', punta], '#fef08a');
            s += textoEn({ x: B.x + B.w * 0.24, y: B.y + B.h * 0.28, w: B.w * 0.52, h: B.h * 0.44 }, t, '#991b1b', true);
        } else if (E.globo === 'tablero') {
            s += '<rect x="' + B.x + '" y="' + B.y + '" width="' + B.w + '" height="' + (B.h + 30) + '" rx="10" fill="#a16207" stroke="' + TINTA + '" stroke-width="4"/>' +
                 '<rect x="' + (B.x + 14) + '" y="' + (B.y + 14) + '" width="' + (B.w - 28) + '" height="' + (B.h + 2) + '" rx="4" fill="#1f5135"/>' +
                 '<rect x="' + (B.x + 30) + '" y="' + (B.y + B.h + 16) + '" width="60" height="8" rx="3" fill="#f8fafc"/>' +
                 '<rect x="' + (B.x + 100) + '" y="' + (B.y + B.h + 16) + '" width="34" height="8" rx="3" fill="#fde047"/>';
            s += textoEn({ x: B.x + 36, y: B.y + 30, w: B.w - 72, h: B.h - 30 }, t, '#f8fafc');
        }
        return s;
    }

    // ------------------------------------------------------------------ la imagen completa
    function svg(look, escena) {
        var L = Object.assign({}, OPC.look || {}, look || {}), E = Object.assign({}, OPC.escena_defecto || {}, escena || {});
        var sin = E.globo === 'no', izq = E.lado === 'izquierda';
        var W = sin ? 420 : 880, H = 540, cuerpoX = sin ? 10 : (izq ? 470 : 10), dy = 18;
        var voltear = !sin && izq;           // mira (y señala) hacia el globo
        var figura = '<g transform="translate(' + (voltear ? cuerpoX + 400 : cuerpoX) + ',' + dy + ')' + (voltear ? ' scale(-1,1)' : '') + '">' + personaje(L, E) + '</g>';
        var out = '';
        if (!sin) {
            var tab = E.globo === 'tablero';
            var B = tab ? { x: izq ? 16 : 420, y: 40, w: 440, h: 260 } : { x: izq ? 16 : 404, y: 14, w: 460, h: 270 };
            var meta = izq ? [cuerpoX + 400 - 300, dy + 178] : [cuerpoX + 300, dy + 178];
            if (E.globo === 'pensamiento' || E.globo === 'idea') meta = izq ? [cuerpoX + 400 - 270, dy + 86] : [cuerpoX + 270, dy + 86];
            out = globo(E, B, meta);
        }
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ' + W + ' ' + H + '" width="' + W + '" height="' + H + '">' + figura + out + '</svg>';
    }
    function dataURL(s) { return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(s); }
    function aPNG(s, escala) {
        return new Promise(function (ok, mal) {
            var im = new Image();
            im.onload = function () {
                var cv = document.createElement('canvas');
                cv.width = im.width * escala; cv.height = im.height * escala;
                var cx = cv.getContext('2d'); cx.scale(escala, escala); cx.drawImage(im, 0, 0);
                ok(cv.toDataURL('image/png'));
            };
            im.onerror = function () { mal(new Error('No se pudo dibujar el personaje.')); };
            im.src = dataURL(s);
        });
    }

    // ------------------------------------------------------------------ el creador (ventana)
    var modal, est = null, alGuardarCb = null, idActual = null;
    function el(tag, a, hijos) {
        var n = document.createElement(tag);
        Object.keys(a || {}).forEach(function (k) {
            if (k === 'text') n.textContent = a[k]; else if (k === 'html') n.innerHTML = a[k];
            else if (k === 'onclick') n.addEventListener('click', a[k]); else n.setAttribute(k, a[k]);
        });
        (hijos || []).forEach(function (h) { if (h) n.appendChild(h); });
        return n;
    }
    var ETIQ = { cabello: 'Cabello', ojos: 'Ojos', cejas: 'Cejas', gafas: 'Gafas', barba: 'Barba', ropa: 'Ropa', accesorio: 'Accesorio',
                 piel: 'Piel', c_pelo: 'Color del cabello', c_ojos: 'Color de ojos', c_ropa: 'Color de la ropa', c_ropa2: 'Camisa por dentro',
                 c_pantalon: 'Pantalón', c_acc: 'Color del accesorio', c_gafas: 'Color de las gafas' };
    var PALETA = ['#111827', '#3b2416', '#6b3f1d', '#a0522d', '#d4a056', '#f2d16b', '#9ca3af', '#f8fafc', '#1f3a68', '#2563eb', '#0f766e',
                  '#15803d', '#7c3aed', '#be185d', '#dc2626', '#ea580c', '#334155', '#fbcfe8'];

    function grupoOpciones(nombre, lista, obj, clave) {
        var g = el('div', { class: 'mmp-ops', role: 'group', 'aria-label': nombre });
        lista.forEach(function (o) {
            g.appendChild(el('button', { type: 'button', class: 'btn btn-sm btn-outline-secondary', 'data-k': clave, 'data-v': o[0], text: o[1],
                onclick: function () { est[obj][clave] = o[0]; pintar(); } }));
        });
        return el('div', { class: 'mmp-fila' }, [el('div', { class: 'mmp-etq', text: nombre }), g]);
    }
    function grupoColor(clave, colores) {
        var g = el('div', { class: 'mmp-colores', role: 'group', 'aria-label': ETIQ[clave] });
        colores.forEach(function (col) {
            g.appendChild(el('button', { type: 'button', class: 'mmp-color', 'data-k': clave, 'data-v': col, style: 'background:' + col, title: col, 'aria-label': ETIQ[clave] + ' ' + col,
                onclick: function () { est.look[clave] = col; pintar(); } }));
        });
        var otro = el('input', { type: 'color', class: 'mmp-otro', 'data-k': clave, title: 'Otro color', 'aria-label': 'Otro color: ' + ETIQ[clave] });
        otro.addEventListener('input', function () { est.look[clave] = otro.value; pintar(); });
        g.appendChild(otro);
        return el('div', { class: 'mmp-fila', 'data-color': clave }, [el('div', { class: 'mmp-etq', text: ETIQ[clave] }), g]);
    }
    function armar() {
        if (modal) return;
        var R = OPC.rasgos || {}, S = OPC.escena || {};
        var vista = el('div', { class: 'mmp-vista' }, [el('img', { id: 'mmp-img', alt: 'Vista previa de su personaje' })]);
        // Pestaña 1: cómo se ve
        var archivo = el('input', { type: 'file', accept: 'image/jpeg,image/png', class: 'd-none', id: 'mmp-foto' });
        archivo.addEventListener('change', function () { if (archivo.files[0]) desdeFoto(archivo.files[0]); archivo.value = ''; });
        var foto = CFG.ia ? el('div', { class: 'mmp-foto' }, [
            el('button', { type: 'button', class: 'btn btn-sm btn-success', id: 'mmp-foto-btn', html: '<i class="fas fa-camera me-1"></i>Parecerse a mi foto',
                onclick: function () { archivo.click(); } }),
            archivo,
            el('div', { class: 'small' }, [
                el('div', { text: 'Suba una foto suya, de frente: la IA escoge el tono de piel, el peinado, las gafas y la barba que más se le parecen. Luego usted ajusta lo que quiera.' }),
                el('div', { class: 'text-muted', html: '<i class="fas fa-lock me-1"></i>La foto no se guarda: solo se usa para escoger. Use solo su propia foto, nunca la de un estudiante. Cuesta 1 crédito de IA.' })]),
            el('div', { class: 'small fw-bold', id: 'mmp-foto-estado', role: 'status' })
        ]) : null;
        var look = el('div', { class: 'mmp-panel', 'data-panel': 'look' }, [
            foto,
            grupoColor('piel', OPC.pieles || []),
            grupoOpciones('Cabello', R.cabello || [], 'look', 'cabello'), grupoColor('c_pelo', PALETA),
            grupoOpciones('Ojos', R.ojos || [], 'look', 'ojos'), grupoColor('c_ojos', ['#5b3a1e', '#2b1a0e', '#1d4ed8', '#15803d', '#6b7280']),
            grupoOpciones('Cejas', R.cejas || [], 'look', 'cejas'),
            grupoOpciones('Gafas', R.gafas || [], 'look', 'gafas'), grupoColor('c_gafas', ['#1f2937', '#7c2d12', '#be185d', '#1d4ed8', '#d4a056']),
            grupoOpciones('Barba', R.barba || [], 'look', 'barba'),
            grupoOpciones('Ropa', R.ropa || [], 'look', 'ropa'), grupoColor('c_ropa', PALETA), grupoColor('c_ropa2', PALETA), grupoColor('c_pantalon', PALETA),
            grupoOpciones('Accesorio', R.accesorio || [], 'look', 'accesorio'), grupoColor('c_acc', PALETA),
            el('div', { class: 'form-check form-switch small mt-1' }, [
                el('input', { type: 'checkbox', class: 'form-check-input', id: 'mmp-mejillas' }),
                el('label', { class: 'form-check-label', for: 'mmp-mejillas', text: 'Mejillas sonrojadas' })])
        ]);
        // Pestaña 2: qué hace y qué dice
        var poses = el('div', { class: 'mmp-poses', id: 'mmp-poses', role: 'group', 'aria-label': 'Pose' });
        (S.pose || []).forEach(function (o) {
            poses.appendChild(el('button', { type: 'button', class: 'mmp-pose', 'data-k': 'pose', 'data-v': o[0], title: o[1],
                onclick: function () { est.escena.pose = o[0]; pintar(); } }, [el('img', { alt: '' }), el('span', { text: o[1] })]));
        });
        var texto = el('textarea', { class: 'form-control form-control-sm', id: 'mmp-texto', rows: 2, maxlength: OPC.max_texto || 160,
                                     placeholder: 'Lo que dice o piensa (ej.: ¿Qué pasaría si…?)' });
        texto.addEventListener('input', function () { est.escena.texto = texto.value; pintar(true); });
        var escena = el('div', { class: 'mmp-panel d-none', 'data-panel': 'escena' }, [
            el('div', { class: 'mmp-etq mb-1', text: 'Pose' }), poses,
            grupoOpciones('Cara', S.gesto || [], 'escena', 'gesto'),
            grupoOpciones('Globo', S.globo || [], 'escena', 'globo'),
            el('div', { class: 'mmp-fila' }, [el('div', { class: 'mmp-etq', text: 'Texto' }), texto]),
            grupoOpciones('Lado', S.lado || [], 'escena', 'lado')
        ]);
        var tabs = el('div', { class: 'btn-group btn-group-sm w-100 mb-2', role: 'tablist' }, [
            el('button', { type: 'button', class: 'btn btn-outline-primary', 'data-tab': 'escena', html: '<i class="fas fa-comment-dots me-1"></i>Pose y globo' }),
            el('button', { type: 'button', class: 'btn btn-outline-primary', 'data-tab': 'look', html: '<i class="fas fa-user-pen me-1"></i>Así me veo' })
        ]);
        tabs.querySelectorAll('[data-tab]').forEach(function (b) { b.addEventListener('click', function () { est.tab = b.getAttribute('data-tab'); pintar(); }); });
        modal = el('div', { class: 'modal fade', id: 'mm-personaje', tabindex: '-1', 'aria-hidden': 'true', 'aria-labelledby': 'mmp-titulo' }, [
            el('div', { class: 'modal-dialog modal-xl modal-dialog-scrollable' }, [el('div', { class: 'modal-content' }, [
                el('div', { class: 'modal-header py-2' }, [
                    el('h6', { class: 'modal-title', id: 'mmp-titulo', html: '<i class="fas fa-user-astronaut me-1"></i>Mi personaje' }),
                    el('button', { type: 'button', class: 'btn-close', 'data-bs-dismiss': 'modal', 'aria-label': 'Cerrar' })]),
                el('div', { class: 'modal-body' }, [el('div', { class: 'mmp-cols' }, [vista, el('div', { class: 'mmp-ctl' }, [tabs, escena, look])])]),
                el('div', { class: 'modal-footer py-2' }, [
                    el('span', { class: 'small text-muted me-auto', text: 'Su personaje queda guardado: la próxima vez solo escoge la pose y el globo.' }),
                    el('span', { class: 'small text-danger', id: 'mmp-error', role: 'alert' }),
                    el('button', { type: 'button', class: 'btn btn-sm btn-light', 'data-bs-dismiss': 'modal', text: 'Cancelar' }),
                    el('button', { type: 'button', class: 'btn btn-sm btn-primary', id: 'mmp-listo', html: '<i class="fas fa-check me-1"></i>Poner en la guía', onclick: guardar })])
            ])])
        ]);
        document.body.appendChild(modal);
        modal.querySelector('#mmp-mejillas').addEventListener('change', function () { est.look.mejillas = this.checked; pintar(); });
    }
    var espera = null;
    function pintar(suave) {
        clearTimeout(espera);
        if (suave) { espera = setTimeout(function () { pintar(false); }, 250); return; }
        modal.querySelector('#mmp-img').src = dataURL(svg(est.look, est.escena));
        modal.querySelectorAll('[data-k]').forEach(function (b) {
            var k = b.getAttribute('data-k'), v = b.getAttribute('data-v'), val = k in est.escena ? est.escena[k] : est.look[k];
            if (b.tagName === 'INPUT') { if (/^#[0-9a-f]{6}$/i.test(val || '')) b.value = val; return; }
            var si = String(val).toLowerCase() === String(v).toLowerCase();
            b.classList.toggle('active', si); b.setAttribute('aria-pressed', si ? 'true' : 'false');
        });
        // Las miniaturas de las poses llevan al personaje tal como es
        modal.querySelectorAll('.mmp-pose').forEach(function (b) {
            var mini = svg(est.look, { pose: b.getAttribute('data-v'), gesto: est.escena.gesto, globo: 'no' });
            if (b._mini !== mini) { b._mini = mini; b.querySelector('img').src = dataURL(mini); }
        });
        modal.querySelector('#mmp-mejillas').checked = !!est.look.mejillas;
        var conTexto = est.escena.globo !== 'no';
        modal.querySelector('#mmp-texto').closest('.mmp-fila').classList.toggle('d-none', !conTexto);
        modal.querySelector('[data-k="lado"]').closest('.mmp-fila').classList.toggle('d-none', !conTexto);
        // Colores que no aplican
        var oculta = { c_gafas: est.look.gafas === 'no', c_ropa2: ['saco', 'bata', 'sueter'].indexOf(est.look.ropa) < 0,
                       c_pantalon: est.look.ropa === 'vestido', c_acc: est.look.accesorio === 'no' && ['cola', 'trenzas'].indexOf(est.look.cabello) < 0 };
        Object.keys(oculta).forEach(function (k) { var f = modal.querySelector('[data-color="' + k + '"]'); if (f) f.classList.toggle('d-none', oculta[k]); });
        modal.querySelectorAll('[data-panel]').forEach(function (pn) { pn.classList.toggle('d-none', pn.getAttribute('data-panel') !== est.tab); });
        modal.querySelectorAll('[data-tab]').forEach(function (b) { b.classList.toggle('active', b.getAttribute('data-tab') === est.tab); });
    }
    // La foto se achica aquí (máx. 1024 px) antes de enviarla; el servidor la limpia y solo la muestra a la IA
    function achicar(file) {
        return new Promise(function (ok, mal) {
            var url = URL.createObjectURL(file), im = new Image();
            im.onload = function () {
                var k = Math.min(1, 1024 / Math.max(im.width, im.height)), cv = document.createElement('canvas');
                cv.width = Math.round(im.width * k); cv.height = Math.round(im.height * k);
                cv.getContext('2d').drawImage(im, 0, 0, cv.width, cv.height);
                URL.revokeObjectURL(url); ok(cv.toDataURL('image/jpeg', 0.88));
            };
            im.onerror = function () { URL.revokeObjectURL(url); mal(new Error('No se pudo abrir esa foto. Use una JPG o PNG.')); };
            im.src = url;
        });
    }
    function desdeFoto(file) {
        var btn = modal.querySelector('#mmp-foto-btn'), out = modal.querySelector('#mmp-foto-estado');
        btn.disabled = true; out.className = 'small fw-bold'; out.textContent = 'Mirando su foto…';
        achicar(file).then(function (dato) {
            return fetch(CFG.ia, { method: 'POST', credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json', 'X-CSRFToken': (window.MM || {}).csrf },
                body: JSON.stringify({ foto: dato }) });
        }).then(function (r) { return r.json(); }).then(function (j) {
            if (!j.ok) throw new Error(j.error || 'No se pudo leer la foto.');
            Object.assign(est.look, j.look);
            pintar();
            out.className = 'small fw-bold text-success';
            out.textContent = '¡Listo! Así se parece más a usted. Revise y cambie lo que quiera.';
        }).catch(function (e) { out.className = 'small fw-bold text-danger'; out.textContent = e.message || 'No se pudo leer la foto.'; })
          .then(function () { btn.disabled = false; });
    }
    function guardar() {
        var btn = modal.querySelector('#mmp-listo'), err = modal.querySelector('#mmp-error');
        btn.disabled = true; err.textContent = '';
        aPNG(svg(est.look, est.escena), 2).then(function (png) {
            return fetch(CFG.guardar, { method: 'POST', credentials: 'same-origin',
                headers: { 'Content-Type': 'application/json', 'X-CSRFToken': (window.MM || {}).csrf },
                body: JSON.stringify({ png: png, look: est.look, escena: est.escena, imagen: idActual }) });
        }).then(function (r) { return r.json(); }).then(function (j) {
            if (!j.ok) throw new Error(j.error || 'No se pudo guardar.');
            CFG.look = j.personaje.look;
            if (window.bootstrap) bootstrap.Modal.getOrCreateInstance(modal).hide();
            if (alGuardarCb) alGuardarCb(j);
        }).catch(function (e) { err.textContent = e.message || 'No se pudo guardar. Revise la conexión.'; })
          .then(function () { btn.disabled = false; });
    }
    function abrir(actual, alGuardar) {
        armar();
        alGuardarCb = alGuardar; idActual = actual && actual.id || null;
        var previo = actual && actual.personaje || {};
        var tieneLook = !!(previo.look || CFG.look);
        est = { look: Object.assign({}, OPC.look, CFG.look || {}, previo.look || {}),
                escena: Object.assign({}, OPC.escena_defecto, previo.escena || {}),
                tab: tieneLook ? 'escena' : 'look' };      // la primera vez empieza por armar su personaje
        modal.querySelector('#mmp-texto').value = est.escena.texto || '';
        modal.querySelector('#mmp-error').textContent = '';
        var fe = modal.querySelector('#mmp-foto-estado'); if (fe) fe.textContent = '';
        pintar();
        if (window.bootstrap) bootstrap.Modal.getOrCreateInstance(modal).show();
    }
    window.MMPersonaje = { svg: svg, abrir: abrir, aPNG: aPNG };
})();
