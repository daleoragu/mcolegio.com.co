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
    var LETRA = "'Trebuchet MS', 'Segoe UI', Arial, sans-serif";

    // ------------------------------------------------------------------ el personaje (caja de 400 × 520)
    var HOMBRO = { L: [140, 272], R: [260, 272] };
    // Cada pose: codo y mano de cada brazo (vistos de frente), la forma de la mano y lo que sostiene
    var POSES = {
        parado:   { L: [[122, 345], [134, 404], 'puno'], R: [[278, 345], [266, 404], 'puno'] },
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
        var piel = L.piel, borde = tono(L.piel, -0.35), k = L.fino ? 0.38 : 1, km = L.fino ? 0.62 : 1;
        var manga = L.ropa === 'bata' ? '#f8fafc' : L.c_ropa;
        var d = 'M' + s[0] + ',' + s[1] + ' L' + codo[0] + ',' + codo[1] + ' L' + mano[0] + ',' + mano[1];
        var out = p(d, { fill: 'none', stroke: borde, stroke_width: 30 * k, stroke_linecap: 'round', stroke_linejoin: 'round' }) +
                  p(d, { fill: 'none', stroke: piel, stroke_width: 25 * k, stroke_linecap: 'round', stroke_linejoin: 'round' });
        // Manga: la que escoja el docente; «según la prenda» es corta en camiseta y vestido y larga en lo demás
        var corta = L.manga === 'corta' || (L.manga !== 'larga' && (L.ropa === 'camiseta' || L.ropa === 'vestido'));
        if (!L.sinManga) {
        var fin = corta ? [s[0] + (codo[0] - s[0]) * 0.5, s[1] + (codo[1] - s[1]) * 0.5]
                        : [codo[0] + (mano[0] - codo[0]) * 0.72, codo[1] + (mano[1] - codo[1]) * 0.72];
        var dm = 'M' + s[0] + ',' + s[1] + ' L' + (corta ? fin[0] + ',' + fin[1] : codo[0] + ',' + codo[1] + ' L' + fin[0] + ',' + fin[1]);
        out += p(dm, { fill: 'none', stroke: tono(manga, -0.3), stroke_width: 34, stroke_linecap: 'round', stroke_linejoin: 'round' }) +
               p(dm, { fill: 'none', stroke: manga, stroke_width: 29, stroke_linecap: 'round', stroke_linejoin: 'round' });
        if (L.ropa === 'bata') out += p(dm, { fill: 'none', stroke: '#e2e8f0', stroke_width: 2, stroke_dasharray: '2 9', stroke_linecap: 'round' });
        }
        // Mano (el búho tiene alas: sin dedos)
        var forma = b[2], hx = mano[0], hy = mano[1];
        var dedo = function (dx, dy, largo) {
            var n = Math.sqrt(dx * dx + dy * dy) || 1, x2 = hx + dx / n * largo, y2 = hy + dy / n * largo;
            var dd = 'M' + hx + ',' + hy + ' L' + x2.toFixed(1) + ',' + y2.toFixed(1);
            return p(dd, { stroke: borde, stroke_width: 12 * km, stroke_linecap: 'round' }) + p(dd, { stroke: piel, stroke_width: 8 * km, stroke_linecap: 'round' });
        };
        if (L.ala) return out + e(hx, hy, 17, 21, { fill: piel, stroke: borde, stroke_width: 2.5 }) +
            p('M' + (hx - 8) + ',' + (hy + 6) + ' l8,12 l8,-12', { fill: 'none', stroke: borde, stroke_width: 2.5, stroke_linejoin: 'round' });
        if (forma === 'indice') out += dedo(b[3][0], b[3][1], 24);
        if (forma === 'pulgar') out += dedo(0, -1, 22);
        if (forma === 'abierta') {
            [-0.55, -0.18, 0.18, 0.55].forEach(function (a) { out += dedo(Math.sin(a), -Math.cos(a), 21); });
            out += dedo(lado === 'R' ? -1 : 1, -0.2, 17);
        }
        out += c(hx, hy, 15 * km, { fill: piel, stroke: borde, stroke_width: 2.5 });
        if (!L.fino && (forma === 'puno' || forma === 'pulgar' || forma === 'indice')) {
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
        if (g === 'cansado') return p('M' + (x - 10) + ',' + y + ' L' + (x + 10) + ',' + y, { stroke: t, stroke_width: 4, stroke_linecap: 'round' }) +
                                   p('M' + (x - 8) + ',' + (y + 7) + ' Q' + x + ',' + (y + 12) + ' ' + (x + 8) + ',' + (y + 7), { fill: 'none', stroke: tono(L.piel, -0.3), stroke_width: 2.5, stroke_linecap: 'round' });
        var k = g === 'sorprendido' ? 1.25 : 1, dx = g === 'pensativo' ? 3 : 0, dy = g === 'pensativo' ? -4 : g === 'avergonzado' ? 4 : 0;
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
        if (g === 'avergonzado') s += e(152, 186, 16, 9, { fill: '#f43f5e', fill_opacity: 0.45 }) + e(248, 186, 16, 9, { fill: '#f43f5e', fill_opacity: 0.45 });
        else if (L.mejillas) s += e(152, 186, 12, 7, { fill: '#fb7185', fill_opacity: 0.3 }) + e(248, 186, 12, 7, { fill: '#fb7185', fill_opacity: 0.3 });
        s += ojo(170, 154, L, g, 'L') + ojo(230, 154, L, g, 'R');
        // Cejas
        var grosor = L.cejas === 'gruesas' ? 6 : 3.5, cb = tono(L.c_pelo, -0.1), alto = g === 'sorprendido' ? -8 : 0;
        var izq = g === 'serio' ? 'M156,132 L184,134' : 'M156,' + (134 + alto) + ' Q170,' + (124 + alto) + ' 184,' + (132 + alto);
        var der = g === 'pensativo' ? 'M216,124 Q230,114 244,124' : g === 'serio' ? 'M216,134 L244,132' : 'M216,' + (132 + alto) + ' Q230,' + (124 + alto) + ' 244,' + (134 + alto);
        if (g === 'triste' || g === 'preocupado') { izq = 'M156,134 Q170,130 184,122'; der = 'M216,122 Q230,130 244,134'; }
        if (g === 'enojado') { izq = 'M156,122 L184,136'; der = 'M216,136 L244,122'; }
        if (g === 'cansado') { izq = 'M156,136 Q170,132 184,136'; der = 'M216,136 Q230,132 244,136'; }
        s += p(izq, { fill: 'none', stroke: cb, stroke_width: grosor, stroke_linecap: 'round' }) + p(der, { fill: 'none', stroke: cb, stroke_width: grosor, stroke_linecap: 'round' });
        // Nariz
        s += p('M195,174 Q200,181 205,174', { fill: 'none', stroke: borde, stroke_width: 3, stroke_linecap: 'round' });
        // Barba (antes de la boca)
        var bb = { fill: L.c_pelo, stroke: tono(L.c_pelo, -0.35), stroke_width: 2.5, stroke_linejoin: 'round' };
        if (L.barba === 'barba') s += p('M124,150 C126,206 160,242 200,242 C240,242 274,206 276,150 C268,182 252,198 236,202 C226,186 174,186 164,202 C148,198 132,182 124,150 Z', bb);
        if (L.barba === 'bigote' || L.barba === 'candado' || L.barba === 'barba') s += p('M176,192 C184,180 196,184 200,188 C204,184 216,180 224,192 C214,195 206,193 200,195 C194,193 186,195 176,192 Z', bb);
        if (L.barba === 'candado') s += e(200, 226, 15, 11, bb);
        // Boca
        var boca = L.genero === 'mujer' ? '#9f1239' : '#7a2e2e';
        if (g === 'risa') s += p('M178,198 Q200,232 222,198 Z', { fill: boca, stroke: boca, stroke_width: 3, stroke_linejoin: 'round' }) + p('M184,200 L216,200 L214,206 L186,206 Z', { fill: '#ffffff' }) + e(200, 216, 9, 5, { fill: '#f87171' });
        else if (g === 'sorprendido') s += e(200, 206, 8, 10, { fill: boca });
        else if (g === 'pensativo') s += p('M190,207 Q202,202 214,205', { fill: 'none', stroke: boca, stroke_width: 3.5, stroke_linecap: 'round' });
        else if (g === 'serio') s += p('M188,206 L212,206', { fill: 'none', stroke: boca, stroke_width: 3.5, stroke_linecap: 'round' });
        else if (g === 'triste') s += p('M184,212 Q200,196 216,212', { fill: 'none', stroke: boca, stroke_width: 4, stroke_linecap: 'round' }) +
                                      p('M158,168 q-6,10 0,14 q6,-4 0,-14 Z', { fill: '#7dd3fc', stroke: '#0284c7', stroke_width: 1.5 });
        else if (g === 'enojado') s += p('M186,210 Q200,200 214,210', { fill: 'none', stroke: boca, stroke_width: 4.5, stroke_linecap: 'round' });
        else if (g === 'preocupado') s += p('M184,207 q8,-6 16,0 q8,6 16,0', { fill: 'none', stroke: boca, stroke_width: 3.5, stroke_linecap: 'round' });
        else if (g === 'avergonzado') s += p('M190,204 Q200,211 210,204', { fill: 'none', stroke: boca, stroke_width: 3.5, stroke_linecap: 'round' });
        else if (g === 'cansado') s += e(200, 207, 7, 9, { fill: boca });
        else s += p('M182,200 Q200,218 218,200', { fill: 'none', stroke: boca, stroke_width: 4, stroke_linecap: 'round' });
        // Gafas
        var gf = { fill: '#ffffff', fill_opacity: 0.18, stroke: L.c_gafas, stroke_width: 4 };
        if (L.gafas === 'redondas') s += c(170, 154, 18, gf) + c(230, 154, 18, gf);
        if (L.gafas === 'cuadradas') s += '<rect x="149" y="139" width="42" height="30" rx="7" ' + at(gf) + '/><rect x="209" y="139" width="42" height="30" rx="7" ' + at(gf) + '/>';
        if (L.gafas !== 'no') s += p('M188,152 Q200,146 212,152 M152,150 L124,146 M248,150 L276,146', { fill: 'none', stroke: L.c_gafas, stroke_width: 4, stroke_linecap: 'round' });
        return s;
    }

    function zapato(x, L) {
        var z = L.c_zapatos || '#3f2a1d', bz = tono(z, -0.4), t = L.zapatos;
        if (t === 'botas') return '<rect x="' + (x - 22) + '" y="458" width="44" height="38" rx="8" fill="' + z + '" stroke="' + bz + '" stroke-width="3"/>' +
            e(x + 3, 497, 30, 12, { fill: z, stroke: bz, stroke_width: 3 }) + p('M' + (x - 21) + ',468 L' + (x + 21) + ',468', { stroke: tono(z, 0.3), stroke_width: 3 });
        if (t === 'tenis') return p('M' + (x - 31) + ',494 L' + (x + 32) + ',494 L' + (x + 30) + ',505 L' + (x - 29) + ',505 Z', { fill: '#f8fafc', stroke: bz, stroke_width: 2.5, stroke_linejoin: 'round' }) +
            e(x + 1, 490, 30, 13, { fill: z, stroke: bz, stroke_width: 3 }) +
            p('M' + (x - 9) + ',481 L' + (x + 7) + ',486 M' + (x - 9) + ',487 L' + (x + 7) + ',481', { stroke: z === '#f8fafc' ? TINTA : '#f8fafc', stroke_width: 2.5, stroke_linecap: 'round' });
        if (t === 'baletas') return e(x, 497, 26, 11, { fill: z, stroke: bz, stroke_width: 3 }) +
            p('M' + (x - 9) + ',487 l9,5 l9,-5 l0,10 l-9,-5 l-9,5 Z', { fill: tono(z, 0.3), stroke: bz, stroke_width: 1.5, stroke_linejoin: 'round' });
        if (t === 'tacones') return '<rect x="' + (x - 26) + '" y="496" width="7" height="14" rx="2" fill="' + bz + '"/>' +
            p('M' + (x - 28) + ',498 C' + (x - 28) + ',484 ' + (x + 6) + ',484 ' + (x + 28) + ',496 C' + (x + 30) + ',502 ' + (x + 24) + ',504 ' + (x + 18) + ',504 L' + (x - 18) + ',500 Z',
              { fill: z, stroke: bz, stroke_width: 2.5, stroke_linejoin: 'round' }) +
            p('M' + (x - 14) + ',490 q12,-4 24,1', { fill: 'none', stroke: '#ffffff', stroke_opacity: 0.5, stroke_width: 2.5, stroke_linecap: 'round' });
        if (t === 'sandalias') return p('M' + (x - 28) + ',505 L' + (x + 28) + ',505', { stroke: z, stroke_width: 5, stroke_linecap: 'round' }) +
            e(x, 498, 27, 10, { fill: L.piel, stroke: tono(L.piel, -0.35), stroke_width: 2.5 }) +
            p('M' + (x - 20) + ',496 L' + (x + 20) + ',496 M' + x + ',490 L' + x + ',504', { stroke: z, stroke_width: 5, stroke_linecap: 'round' });
        return e(x, 496, 30, 13, { fill: z, stroke: TINTA, stroke_width: 3 }) +
            p('M' + (x - 16) + ',490 q9,-5 20,-3', { fill: 'none', stroke: '#ffffff', stroke_opacity: 0.55, stroke_width: 3, stroke_linecap: 'round' });
    }

    function cuerpo(L) {
        var s = '', piel = L.piel, bpiel = tono(piel, -0.35), ropa = L.ropa === 'bata' ? '#f8fafc' : L.c_ropa, br = tono(ropa, -0.3);
        var pant = L.c_pantalon, bp = tono(pant, -0.3);
        var abajo = L.ropa === 'vestido' ? 'vestido' : (L.abajo || 'pantalon');
        var dentro = L.por_dentro === 'dentro' && ['camiseta', 'camisa', 'sueter'].indexOf(L.ropa) >= 0;
        var finT = dentro ? 404 : 434;
        // Piernas
        var pierna = function (x) { return '<rect x="' + (x - 14) + '" y="426" width="28" height="66" rx="12" fill="' + piel + '" stroke="' + bpiel + '" stroke-width="3"/>'; };
        var pantalon = function (x, alto) { return '<rect x="' + (x - 22) + '" y="420" width="44" height="' + alto + '" rx="14" fill="' + pant + '" stroke="' + bp + '" stroke-width="3"/>'; };
        if (abajo === 'vestido' || abajo === 'falda') s += pierna(174) + pierna(226);
        else if (abajo === 'bermuda') s += pierna(174) + pierna(226) + pantalon(174, 44) + pantalon(226, 44);
        else {
            s += pantalon(174, 72) + pantalon(226, 72);
            if (abajo === 'jean') s += p('M160,430 L160,486 M240,430 L240,486', { stroke: '#f2d16b', stroke_width: 2, stroke_dasharray: '4 4' });
        }
        s += zapato(170, L) + zapato(230, L);
        // Falda: suelta, va debajo de la camisa; por dentro, encima (más abajo)
        var falda = function (y0) {
            return p('M120,' + y0 + ' L280,' + y0 + ' L300,468 C300,474 296,476 290,476 L110,476 C104,476 100,474 100,468 Z', { fill: pant, stroke: bp, stroke_width: 3, stroke_linejoin: 'round' }) +
                   p('M160,' + (y0 + 14) + ' L150,472 M200,' + (y0 + 14) + ' L200,472 M240,' + (y0 + 14) + ' L250,472', { stroke: bp, stroke_width: 2, stroke_linecap: 'round' });
        };
        if (abajo === 'falda' && !dentro) s += falda(410);
        // Cuello
        s += '<rect x="186" y="222" width="28" height="34" fill="' + piel + '" stroke="' + bpiel + '" stroke-width="3"/>';
        // Torso
        var torso = L.genero === 'mujer' && L.ropa !== 'bata' && L.ropa !== 'saco'
            ? 'M132,268 C136,250 162,244 200,244 C238,244 264,250 268,268 C272,300 258,326 258,348 C258,370 282,' + (finT - 32) + ' 284,' + (finT - 14) +
              ' C284,' + (finT - 4) + ' 278,' + finT + ' 268,' + finT + ' L132,' + finT + ' C122,' + finT + ' 116,' + (finT - 4) + ' 116,' + (finT - 14) +
              ' C118,' + (finT - 32) + ' 142,370 142,348 C142,326 128,300 132,268 Z'
            : 'M126,268 C130,250 160,244 200,244 C240,244 270,250 274,268 L284,' + (finT - 14) + ' C284,' + (finT - 4) + ' 278,' + finT + ' 268,' + finT +
              ' L132,' + finT + ' C122,' + finT + ' 116,' + (finT - 4) + ' 116,' + (finT - 14) + ' Z';
        s += p(torso, { fill: ropa, stroke: br, stroke_width: 3, stroke_linejoin: 'round' });
        if (L.ropa === 'vestido') s += p('M122,396 L278,396 L302,474 C302,480 298,482 292,482 L108,482 C102,482 98,480 98,474 Z', { fill: ropa, stroke: br, stroke_width: 3, stroke_linejoin: 'round' }) +
                                         p('M126,396 L274,396', { stroke: tono(ropa, -0.2), stroke_width: 6 });
        var adentro = L.c_ropa2;
        if (L.ropa === 'camiseta' || L.ropa === 'vestido') s += p('M178,246 Q200,268 222,246', { fill: 'none', stroke: br, stroke_width: 4, stroke_linecap: 'round' });
        if (L.ropa === 'camisa') s += p('M200,250 L200,' + (finT - 6), { stroke: br, stroke_width: 2.5 }) + [282, 316, 350, 384].map(function (y) { return c(200, y, 3.5, { fill: br }); }).join('') +
                                      p('M176,244 L200,262 L190,276 Z M224,244 L200,262 L210,276 Z', { fill: tono(ropa, 0.25), stroke: br, stroke_width: 2.5, stroke_linejoin: 'round' });
        if (L.ropa === 'saco' || L.ropa === 'bata') {
            s += p('M174,246 L200,316 L226,246 Z', { fill: adentro, stroke: tono(adentro, -0.3), stroke_width: 2.5, stroke_linejoin: 'round' });
            s += p('M174,246 L196,320 L168,292 L178,276 L162,262 Z M226,246 L204,320 L232,292 L222,276 L238,262 Z', { fill: tono(ropa, L.ropa === 'bata' ? -0.06 : -0.12), stroke: br, stroke_width: 2.5, stroke_linejoin: 'round' });
            s += p('M200,320 L200,432', { stroke: br, stroke_width: 2.5 });
            if (L.ropa === 'saco') s += c(200, 350, 4, { fill: br }) + c(200, 386, 4, { fill: br });
            else s += '<rect x="226" y="352" width="34" height="34" rx="4" fill="none" stroke="#cbd5e1" stroke-width="2.5"/>' +
                      p('M234,352 L234,334 M244,352 L244,338', { stroke: '#2563eb', stroke_width: 4, stroke_linecap: 'round' }) + p('M252,352 L252,336', { stroke: '#dc2626', stroke_width: 4, stroke_linecap: 'round' });
        }
        if (L.ropa === 'sueter') {
            s += p('M178,246 Q200,270 222,246', { fill: 'none', stroke: adentro, stroke_width: 7, stroke_linecap: 'round' });
            if (!dentro) s += p('M118,416 L282,416', { stroke: br, stroke_width: 10 }) + p('M118,416 L282,416', { stroke: tono(ropa, -0.15), stroke_width: 4, stroke_dasharray: '3 6' });
        }
        // Por dentro: la cintura del pantalón (o la falda) con su correa, encima del borde de la camisa
        if (dentro) {
            if (abajo === 'falda') s += falda(398);
            else s += p('M118,398 L282,398 L284,436 L116,436 Z', { fill: pant, stroke: bp, stroke_width: 3, stroke_linejoin: 'round' }) +
                      p('M200,412 L200,436', { stroke: bp, stroke_width: 2.5 });
            s += '<rect x="117" y="396" width="166" height="14" rx="3" fill="#3f2a1d" stroke="' + TINTA + '" stroke-width="2"/>' +
                 '<rect x="189" y="394" width="22" height="18" rx="3" fill="none" stroke="#d4a056" stroke-width="3.5"/>';
        }
        // Accesorio
        var ac = L.c_acc, ba = tono(ac, -0.3);
        if (L.accesorio === 'corbata') s += p('M193,250 L207,250 L211,262 L205,268 L213,340 L200,356 L187,340 L195,268 L189,262 Z', { fill: ac, stroke: ba, stroke_width: 2.5, stroke_linejoin: 'round' });
        if (L.accesorio === 'corbatin') s += p('M200,258 L176,246 L176,270 Z M200,258 L224,246 L224,270 Z', { fill: ac, stroke: ba, stroke_width: 2.5, stroke_linejoin: 'round' }) + c(200, 258, 6, { fill: ba });
        if (L.accesorio === 'collar') s += [0, 1, 2, 3, 4, 5, 6, 7, 8].map(function (i) { var a = Math.PI * (0.15 + 0.7 * i / 8); return c((200 - Math.cos(a) * 30).toFixed(1), (250 + Math.sin(a) * 22).toFixed(1), 4.5, { fill: ac, stroke: ba, stroke_width: 1.5 }); }).join('');
        if (L.accesorio === 'panoleta') s += p('M172,246 Q200,262 228,246 L214,290 L200,276 L186,290 Z', { fill: ac, stroke: ba, stroke_width: 2.5, stroke_linejoin: 'round' });
        if (L.accesorio === 'carnet') s += p('M184,248 L196,322 M216,248 L204,322', { stroke: ac, stroke_width: 5, stroke_linecap: 'round' }) +
            '<rect x="182" y="320" width="36" height="46" rx="5" fill="#ffffff" stroke="' + TINTA + '" stroke-width="2.5"/>' +
            '<rect x="182" y="320" width="36" height="10" rx="3" fill="' + ac + '"/>' + c(200, 342, 7, { fill: '#cbd5e1' }) +
            (L.nombre_carne ? '<text x="200" y="361" text-anchor="middle" font-family="' + LETRA + '" font-weight="bold" font-size="' +
                              Math.min(9, 34 / (L.nombre_carne.length * 0.56)).toFixed(1) + '" fill="' + TINTA + '">' + esc(L.nombre_carne) + '</text>'
                            : p('M190,358 L210,358', { stroke: '#cbd5e1', stroke_width: 3, stroke_linecap: 'round' }));
        return s;
    }

    // Lo que lleva en la cabeza (va encima del pelo)
    function sombrero(L) {
        var h = L.c_sombrero || '#1f3a68', b = tono(h, -0.35), o = { fill: h, stroke: b, stroke_width: 3, stroke_linejoin: 'round' };
        switch (L.sombrero) {
            case 'gorra': return p('M120,124 C118,62 158,44 200,44 C242,44 282,62 280,124 Z', o) + p('M200,48 L200,122 M160,56 L150,122 M240,56 L250,122', { stroke: b, stroke_width: 2 }) +
                                 p('M116,124 L284,124 C300,124 312,132 306,140 C270,146 130,146 94,140 C88,132 100,124 116,124 Z', { fill: tono(h, -0.12), stroke: b, stroke_width: 3, stroke_linejoin: 'round' }) +
                                 c(200, 46, 7, { fill: b });
            case 'sombrero': return p('M144,108 C140,52 160,36 200,36 C240,36 260,52 256,108 Z', o) +
                                    p('M145,96 L255,96 L256,110 L144,110 Z', { fill: '#111827' }) +
                                    e(200, 112, 132, 22, { fill: tono(h, 0.08), stroke: b, stroke_width: 3 }) + p('M146,108 C170,116 230,116 254,108', { fill: 'none', stroke: b, stroke_width: 2 });
            case 'gorro': return p('M116,132 C112,58 154,40 200,40 C246,40 288,58 284,132 Z', o) +
                                 '<rect x="112" y="112" width="176" height="28" rx="12" fill="' + tono(h, -0.12) + '" stroke="' + b + '" stroke-width="3"/>' +
                                 p('M130,116 L130,136 M150,116 L150,136 M170,116 L170,136 M190,116 L190,136 M210,116 L210,136 M230,116 L230,136 M250,116 L250,136 M270,116 L270,136', { stroke: b, stroke_width: 2 }) +
                                 c(200, 36, 18, { fill: '#f8fafc', stroke: '#cbd5e1', stroke_width: 3 });
            case 'diadema': return p('M124,132 C126,66 274,66 276,132', { fill: 'none', stroke: b, stroke_width: 13, stroke_linecap: 'round' }) +
                                   p('M124,132 C126,66 274,66 276,132', { fill: 'none', stroke: h, stroke_width: 8, stroke_linecap: 'round' }) +
                                   p('M232,76 L214,62 L214,92 Z M232,76 L250,62 L250,92 Z', o) + c(232, 77, 6, { fill: b });
            case 'birrete': return p('M146,72 L146,104 C172,116 228,116 254,104 L254,72 Z', { fill: '#1f2937', stroke: TINTA, stroke_width: 3, stroke_linejoin: 'round' }) +
                                   p('M200,30 L304,62 L200,94 L96,62 Z', { fill: '#111827', stroke: TINTA, stroke_width: 3, stroke_linejoin: 'round' }) +
                                   p('M200,62 L286,76 L286,112', { fill: 'none', stroke: '#f2d16b', stroke_width: 4, stroke_linecap: 'round' }) +
                                   c(200, 62, 6, { fill: '#f2d16b' }) + p('M280,110 L292,110 L294,130 L278,130 Z', { fill: '#f2d16b' });
        }
        return '';
    }

    // ------------------------------------------------------------------ otros personajes (dibujos propios)
    function ojoGrande(x, y, r, g, lado, iris) {
        if (g === 'risa' || (g === 'guino' && lado === 'R'))
            return p('M' + (x - r * 0.75) + ',' + (y + 4) + ' Q' + x + ',' + (y - r * 0.75) + ' ' + (x + r * 0.75) + ',' + (y + 4), { fill: 'none', stroke: TINTA, stroke_width: 5, stroke_linecap: 'round' });
        var k = g === 'sorprendido' ? 1.12 : 1, dx = g === 'pensativo' ? r * 0.25 : 0, dy = g === 'pensativo' ? -r * 0.28 : g === 'avergonzado' || g === 'triste' ? r * 0.25 : 0;
        var s = c(x, y, (r * k).toFixed(1), { fill: '#ffffff', stroke: TINTA, stroke_width: 3 }) + c(x + dx, y + dy, (r * 0.52).toFixed(1), { fill: iris }) +
                c(x + dx, y + dy, (r * 0.26).toFixed(1), { fill: '#0b0f19' }) + c((x + dx + r * 0.2).toFixed(1), (y + dy - r * 0.22).toFixed(1), (r * 0.13).toFixed(1), { fill: '#ffffff' });
        if (g === 'serio') s += p('M' + (x - r) + ',' + (y - r * 0.45) + ' L' + (x + r) + ',' + (y - r * 0.45), { stroke: TINTA, stroke_width: 5, stroke_linecap: 'round' });
        if (g === 'cansado') s += p('M' + (x - r) + ',' + y + ' A' + r + ',' + r + ' 0 0 1 ' + (x + r) + ',' + y + ' Z', { fill: '#d1d5db', stroke: TINTA, stroke_width: 3 });
        // Cejas: el lado de adentro sube (triste) o baja (enojado)
        var f = lado === 'L' ? 1 : -1, ya = y - r * 1.25;
        if (g === 'triste' || g === 'preocupado') s += p('M' + (x - f * r * 0.8) + ',' + ya + ' L' + (x + f * r * 0.8) + ',' + (ya - r * 0.4), { stroke: TINTA, stroke_width: 4.5, stroke_linecap: 'round' });
        if (g === 'enojado') s += p('M' + (x - f * r * 0.8) + ',' + (ya - r * 0.4) + ' L' + (x + f * r * 0.8) + ',' + (ya + r * 0.1), { stroke: TINTA, stroke_width: 5, stroke_linecap: 'round' });
        return s;
    }
    function bocaSimple(x, y, w, g, color) {
        var col = color || '#7a2e2e', l = { fill: 'none', stroke: col, stroke_width: 4, stroke_linecap: 'round' };
        if (g === 'risa') return p('M' + (x - w) + ',' + y + ' Q' + x + ',' + (y + w * 1.5) + ' ' + (x + w) + ',' + y + ' Z', { fill: col, stroke: col, stroke_width: 3, stroke_linejoin: 'round' });
        if (g === 'sorprendido') return e(x, y + 6, w * 0.4, w * 0.5, { fill: col });
        if (g === 'pensativo') return p('M' + (x - w * 0.5) + ',' + (y + 6) + ' Q' + (x + 2) + ',' + (y + 1) + ' ' + (x + w * 0.6) + ',' + (y + 4), l);
        if (g === 'serio') return p('M' + (x - w * 0.6) + ',' + (y + 5) + ' L' + (x + w * 0.6) + ',' + (y + 5), l);
        if (g === 'triste' || g === 'enojado') return p('M' + (x - w * 0.8) + ',' + (y + w * 0.6) + ' Q' + x + ',' + (y - w * (g === 'triste' ? 0.3 : 0.05)) + ' ' + (x + w * 0.8) + ',' + (y + w * 0.6), l);
        if (g === 'preocupado') return p('M' + (x - w * 0.7) + ',' + (y + 5) + ' q' + (w * 0.35) + ',-6 ' + (w * 0.7) + ',0 q' + (w * 0.35) + ',6 ' + (w * 0.7) + ',0', l);
        if (g === 'avergonzado') return p('M' + (x - w * 0.5) + ',' + y + ' Q' + x + ',' + (y + w * 0.45) + ' ' + (x + w * 0.5) + ',' + y, l);
        if (g === 'cansado') return e(x, y + 6, w * 0.35, w * 0.45, { fill: col });
        return p('M' + (x - w) + ',' + y + ' Q' + x + ',' + (y + w) + ' ' + (x + w) + ',' + y, l);
    }
    // Lo que sostiene en la otra mano (va detrás de la mano, para que parezca agarrado)
    function objeto(que, m) {
        var x = m[0], y = m[1], t = { stroke: TINTA, stroke_width: 3, stroke_linejoin: 'round' };
        var o = function (extra) { return Object.assign({}, t, extra); };
        switch (que) {
            case 'lapiz': return '<rect x="' + (x - 7) + '" y="' + (y - 52) + '" width="14" height="10" rx="3" fill="#f9a8d4" stroke="' + TINTA + '" stroke-width="2.5"/>' +
                '<rect x="' + (x - 7) + '" y="' + (y - 42) + '" width="14" height="62" fill="#facc15" stroke="' + TINTA + '" stroke-width="2.5"/>' +
                p('M' + (x - 7) + ',' + (y + 20) + ' L' + x + ',' + (y + 40) + ' L' + (x + 7) + ',' + (y + 20) + ' Z', o({ fill: '#f5d0a9', stroke_width: 2.5 })) +
                p('M' + (x - 2.5) + ',' + (y + 33) + ' L' + x + ',' + (y + 40) + ' L' + (x + 2.5) + ',' + (y + 33) + ' Z', { fill: '#374151' });
            case 'regla': return '<rect x="' + (x - 9) + '" y="' + (y - 78) + '" width="18" height="118" rx="2" fill="#fde68a" stroke="' + TINTA + '" stroke-width="2.5"/>' +
                p([0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10].map(function (i) { var yy = y - 72 + i * 10.5; return 'M' + (x - 9) + ',' + yy.toFixed(1) + ' l' + (i % 5 ? 5 : 9) + ',0'; }).join(' '), { stroke: TINTA, stroke_width: 1.6 });
            case 'globo': return p('M' + x + ',' + (y - 6) + ' L' + x + ',' + (y - 20), { stroke: '#92400e', stroke_width: 6 }) +
                p('M' + (x - 30) + ',' + (y - 50) + ' A34,34 0 0 0 ' + (x + 30) + ',' + (y - 50), { fill: 'none', stroke: '#92400e', stroke_width: 4 }) +
                c(x, y - 54, 30, o({ fill: '#60a5fa' })) +
                p('M' + (x - 18) + ',' + (y - 72) + ' q10,-6 16,4 q-4,10 -12,8 q-8,-2 -4,-12 Z M' + (x + 4) + ',' + (y - 50) + ' q14,-8 18,6 q-2,14 -12,10 q-10,-4 -6,-16 Z M' + (x - 22) + ',' + (y - 44) + ' q8,0 8,10 q-6,4 -10,-2 Z', { fill: '#22c55e', stroke: '#15803d', stroke_width: 1.5 });
            case 'tableta': return '<rect x="' + (x - 32) + '" y="' + (y - 78) + '" width="64" height="90" rx="9" fill="#1f2937" stroke="' + TINTA + '" stroke-width="3"/>' +
                '<rect x="' + (x - 26) + '" y="' + (y - 70) + '" width="52" height="70" rx="3" fill="#93c5fd"/>' +
                p('M' + (x - 18) + ',' + (y - 58) + ' l36,0 M' + (x - 18) + ',' + (y - 48) + ' l28,0 M' + (x - 18) + ',' + (y - 38) + ' l32,0', { stroke: '#1d4ed8', stroke_width: 3, stroke_linecap: 'round' }) +
                c(x, y + 6, 2.5, { fill: '#9ca3af' });
            case 'calculadora': {
                var bt = '';
                for (var i = 0; i < 3; i++) for (var j = 0; j < 3; j++) bt += '<rect x="' + (x - 17 + j * 12) + '" y="' + (y - 34 + i * 11) + '" width="9" height="8" rx="2" fill="' + (j === 2 ? '#f59e0b' : '#e2e8f0') + '"/>';
                return '<rect x="' + (x - 23) + '" y="' + (y - 66) + '" width="46" height="72" rx="7" fill="#475569" stroke="' + TINTA + '" stroke-width="3"/>' +
                       '<rect x="' + (x - 17) + '" y="' + (y - 60) + '" width="34" height="18" rx="2" fill="#bbf7d0"/>' + bt;
            }
            case 'matraz': return p('M' + (x - 8) + ',' + (y - 76) + ' L' + (x - 8) + ',' + (y - 48) + ' L' + (x - 30) + ',' + (y + 2) + ' C' + (x - 32) + ',' + (y + 10) + ' ' + (x - 26) + ',' + (y + 12) + ' ' + (x - 20) + ',' + (y + 12) +
                ' L' + (x + 20) + ',' + (y + 12) + ' C' + (x + 26) + ',' + (y + 12) + ' ' + (x + 32) + ',' + (y + 10) + ' ' + (x + 30) + ',' + (y + 2) + ' L' + (x + 8) + ',' + (y - 48) + ' L' + (x + 8) + ',' + (y - 76) + ' Z', o({ fill: '#e0f2fe' })) +
                p('M' + (x - 22) + ',' + (y - 14) + ' L' + (x + 22) + ',' + (y - 14) + ' L' + (x + 29) + ',' + (y + 3) + ' C' + (x + 30) + ',' + (y + 9) + ' ' + (x + 25) + ',' + (y + 10) + ' ' + (x + 20) + ',' + (y + 10) + ' L' + (x - 20) + ',' + (y + 10) + ' C' + (x - 25) + ',' + (y + 10) + ' ' + (x - 30) + ',' + (y + 9) + ' ' + (x - 29) + ',' + (y + 3) + ' Z', { fill: '#4ade80' }) +
                c(x - 6, y - 4, 3, { fill: '#ffffff' }) + c(x + 8, y - 8, 2.5, { fill: '#ffffff' });
            case 'pincel': return p('M' + x + ',' + (y + 24) + ' L' + (x + 10) + ',' + (y - 50), { stroke: '#92400e', stroke_width: 7, stroke_linecap: 'round' }) +
                p('M' + (x + 6) + ',' + (y - 50) + ' L' + (x + 16) + ',' + (y - 50) + ' L' + (x + 15) + ',' + (y - 62) + ' L' + (x + 8) + ',' + (y - 62) + ' Z', o({ fill: '#cbd5e1', stroke_width: 2 })) +
                p('M' + (x + 8) + ',' + (y - 62) + ' Q' + (x + 6) + ',' + (y - 80) + ' ' + (x + 14) + ',' + (y - 88) + ' Q' + (x + 18) + ',' + (y - 76) + ' ' + (x + 15) + ',' + (y - 62) + ' Z', o({ fill: '#dc2626', stroke_width: 2 }));
            case 'balon': return c(x, y - 34, 30, o({ fill: '#ffffff' })) +
                p('M' + x + ',' + (y - 44) + ' l10,7 l-4,12 l-12,0 l-4,-12 Z', { fill: TINTA }) +
                p('M' + x + ',' + (y - 44) + ' L' + x + ',' + (y - 64) + ' M' + (x + 10) + ',' + (y - 37) + ' L' + (x + 28) + ',' + (y - 42) + ' M' + (x - 10) + ',' + (y - 37) + ' L' + (x - 28) + ',' + (y - 42) +
                  ' M' + (x + 6) + ',' + (y - 25) + ' L' + (x + 16) + ',' + (y - 9) + ' M' + (x - 6) + ',' + (y - 25) + ' L' + (x - 16) + ',' + (y - 9), { stroke: TINTA, stroke_width: 2.5 });
            case 'taza': return '<rect x="' + (x - 20) + '" y="' + (y - 46) + '" width="40" height="44" rx="6" fill="#f8fafc" stroke="' + TINTA + '" stroke-width="3"/>' +
                p('M' + (x + 20) + ',' + (y - 38) + ' q16,0 16,14 q0,14 -16,14', { fill: 'none', stroke: TINTA, stroke_width: 3.5 }) +
                '<rect x="' + (x - 20) + '" y="' + (y - 34) + '" width="40" height="10" fill="#dc2626"/>' +
                p('M' + (x - 8) + ',' + (y - 54) + ' q-6,-8 0,-16 M' + (x + 6) + ',' + (y - 54) + ' q-6,-8 0,-16', { fill: 'none', stroke: '#94a3b8', stroke_width: 3, stroke_linecap: 'round' });
            case 'manzana': return p('M' + x + ',' + (y - 18) + ' C' + (x - 34) + ',' + (y - 34) + ' ' + (x - 34) + ',' + (y - 74) + ' ' + (x - 12) + ',' + (y - 70) + ' C' + (x - 6) + ',' + (y - 68) + ' ' + (x + 6) + ',' + (y - 68) + ' ' + (x + 12) + ',' + (y - 70) +
                ' C' + (x + 34) + ',' + (y - 74) + ' ' + (x + 34) + ',' + (y - 34) + ' ' + x + ',' + (y - 18) + ' Z', o({ fill: '#ef4444' })) +
                p('M' + x + ',' + (y - 68) + ' L' + (x + 2) + ',' + (y - 80), { stroke: '#78350f', stroke_width: 4, stroke_linecap: 'round' }) +
                p('M' + (x + 3) + ',' + (y - 76) + ' q12,-10 20,-2 q-10,8 -20,2 Z', o({ fill: '#22c55e', stroke_width: 2 })) +
                p('M' + (x - 16) + ',' + (y - 56) + ' q2,-8 8,-8', { fill: 'none', stroke: '#ffffff', stroke_opacity: 0.7, stroke_width: 3, stroke_linecap: 'round' });
        }
        return '';
    }
    function brazos(L, pose, E) {
        if (pose.cosa === 'libro') return cosa(pose) + brazo('L', pose, L) + brazo('R', pose, L);
        var out = brazo('L', pose, L) + brazo('R', pose, L) + cosa(pose);
        if (E && E.objeto && E.objeto !== 'no') {
            // El objeto va por fuera del brazo y la mano lo agarra por delante
            var m = pose.L[1], borde = tono(L.piel, -0.35), r = L.fino ? 9.3 : 15;
            out += objeto(E.objeto, [m[0] - 22, m[1]]) +
                   (L.ala ? e(m[0], m[1], 17, 21, { fill: L.piel, stroke: borde, stroke_width: 2.5 }) : c(m[0], m[1], r, { fill: L.piel, stroke: borde, stroke_width: 2.5 }));
        }
        return out;
    }
    var ESPECIES = {
        buho: function (L, E, pose) {
            var cu = E.c1 || '#8b5a2b', b = tono(cu, -0.4), panza = E.c2 || '#f3dcb5', g = E.gesto, s = '';
            s += e(200, 292, 118, 198, { fill: cu, stroke: b, stroke_width: 3 });
            s += e(200, 364, 76, 112, { fill: panza, stroke: tono(panza, -0.25), stroke_width: 2.5 });
            [[182, 300], [218, 300], [200, 330], [182, 360], [218, 360], [200, 390], [182, 420], [218, 420]].forEach(function (q) {
                s += p('M' + (q[0] - 8) + ',' + q[1] + ' l8,8 l8,-8', { fill: 'none', stroke: '#c08a4a', stroke_width: 3, stroke_linecap: 'round', stroke_linejoin: 'round' });
            });
            s += e(163, 182, 48, 46, { fill: '#e9c79a', stroke: b, stroke_width: 2 }) + e(237, 182, 48, 46, { fill: '#e9c79a', stroke: b, stroke_width: 2 });
            s += ojoGrande(163, 184, 28, g, 'L', '#d97706') + ojoGrande(237, 184, 28, g, 'R', '#d97706');
            s += c(163, 184, 34, { fill: 'none', stroke: '#1f2937', stroke_width: 4 }) + c(237, 184, 34, { fill: 'none', stroke: '#1f2937', stroke_width: 4 }) +
                 p('M193,180 Q200,174 207,180', { fill: 'none', stroke: '#1f2937', stroke_width: 4 });
            var abre = g === 'risa' || g === 'sorprendido';
            s += p('M186,214 L214,214 L200,' + (abre ? 232 : 244) + ' Z', { fill: '#f59e0b', stroke: '#b45309', stroke_width: 2.5, stroke_linejoin: 'round' });
            if (abre) s += p('M190,236 L210,236 L200,250 Z', { fill: '#f59e0b', stroke: '#b45309', stroke_width: 2.5, stroke_linejoin: 'round' });
            [168, 232].forEach(function (x) {
                s += p('M' + (x - 16) + ',486 l6,16 M' + x + ',486 l0,18 M' + (x + 16) + ',486 l-6,16', { stroke: '#f59e0b', stroke_width: 7, stroke_linecap: 'round' });
            });
            s += '<g transform="translate(0,46)">' + sombrero({ sombrero: 'birrete' }) + '</g>';
            return s + brazos({ piel: cu, sinManga: true, ala: true }, pose, E);
        },
        robot: function (L, E, pose) {
            var m = E.c1 || '#cbd5e1', o = tono(m, -0.45), g = E.gesto, s = '', luz = E.c2 || '#38bdf8';
            s += '<rect x="154" y="420" width="34" height="62" fill="' + o + '"/><rect x="212" y="420" width="34" height="62" fill="' + o + '"/>' +
                 '<rect x="140" y="478" width="58" height="24" rx="9" fill="' + m + '" stroke="' + o + '" stroke-width="3"/>' +
                 '<rect x="202" y="478" width="58" height="24" rx="9" fill="' + m + '" stroke="' + o + '" stroke-width="3"/>';
            s += '<rect x="186" y="216" width="28" height="34" fill="' + o + '"/>';
            s += '<rect x="126" y="244" width="148" height="178" rx="20" fill="' + m + '" stroke="' + o + '" stroke-width="4"/>' +
                 '<rect x="156" y="282" width="88" height="64" rx="10" fill="#e2e8f0" stroke="' + o + '" stroke-width="3"/>' +
                 c(178, 302, 8, { fill: '#22c55e' }) + c(200, 302, 8, { fill: '#f59e0b' }) + c(222, 302, 8, { fill: '#ef4444' }) +
                 p('M170,326 L230,326', { stroke: o, stroke_width: 4, stroke_linecap: 'round' });
            s += p('M200,72 L200,40', { stroke: o, stroke_width: 5 }) + c(200, 34, 10, { fill: '#ef4444', stroke: TINTA, stroke_width: 2.5 });
            s += '<rect x="108" y="118" width="18" height="48" rx="6" fill="' + o + '"/><rect x="274" y="118" width="18" height="48" rx="6" fill="' + o + '"/>';
            s += '<rect x="122" y="70" width="156" height="150" rx="24" fill="' + m + '" stroke="' + o + '" stroke-width="4"/>' +
                 '<rect x="140" y="92" width="120" height="108" rx="16" fill="#0f172a"/>';
            [[172, 'L'], [228, 'R']].forEach(function (q) {
                if (g === 'risa' || (g === 'guino' && q[1] === 'R')) s += p('M' + (q[0] - 12) + ',140 Q' + q[0] + ',124 ' + (q[0] + 12) + ',140', { fill: 'none', stroke: luz, stroke_width: 5, stroke_linecap: 'round' });
                else if (g === 'serio' || g === 'cansado') s += '<rect x="' + (q[0] - 13) + '" y="130" width="26" height="8" rx="3" fill="' + luz + '"/>';
                else s += c(q[0] + (g === 'pensativo' ? 4 : 0), g === 'pensativo' ? 128 : 134, g === 'sorprendido' ? 15 : 12, { fill: luz });
            });
            s += bocaSimple(200, 168, 22, g, luz);
            return s + brazos({ piel: '#94a3b8', sinManga: true }, pose, E);
        },
        lapiz: function (L, E, pose) {
            var am = E.c1 || '#facc15', b = tono(am, -0.4), g = E.gesto, s = '', bo = E.c2 || '#f9a8d4';
            [176, 224].forEach(function (x) {
                s += p('M' + x + ',462 L' + x + ',492', { stroke: TINTA, stroke_width: 6, stroke_linecap: 'round' }) +
                     e(x + (x < 200 ? -6 : 6), 497, 20, 10, { fill: '#2563eb', stroke: TINTA, stroke_width: 2.5 });
            });
            s += p('M140,150 L200,36 L260,150 Z', { fill: '#f5d0a9', stroke: b, stroke_width: 3, stroke_linejoin: 'round' }) +
                 p('M186,62 L200,36 L214,62 Z', { fill: '#374151', stroke: TINTA, stroke_width: 2, stroke_linejoin: 'round' });
            s += '<rect x="140" y="150" width="120" height="262" fill="' + am + '" stroke="' + b + '" stroke-width="3"/>' +
                 p('M180,150 L180,412 M220,150 L220,412', { stroke: tono(am, -0.15), stroke_width: 3 }) +
                 p('M140,150 L150,140 L160,150 L170,140 L180,150 L190,140 L200,150 L210,140 L220,150 L230,140 L240,150 L250,140 L260,150', { fill: am, stroke: b, stroke_width: 2.5, stroke_linejoin: 'round' });
            s += '<rect x="136" y="412" width="128" height="24" rx="3" fill="#cbd5e1" stroke="#64748b" stroke-width="3"/>' +
                 p('M136,420 L264,420 M136,428 L264,428', { stroke: '#94a3b8', stroke_width: 2 }) +
                 p('M140,436 L260,436 L260,452 C260,464 252,468 240,468 L160,468 C148,468 140,464 140,452 Z', { fill: bo, stroke: tono(bo, -0.35), stroke_width: 3 });
            s += ojoGrande(176, 228, 17, g, 'L', '#2563eb') + ojoGrande(224, 228, 17, g, 'R', '#2563eb');
            s += e(164, 262, 10, 6, { fill: '#fb7185', fill_opacity: 0.35 }) + e(236, 262, 10, 6, { fill: '#fb7185', fill_opacity: 0.35 });
            s += bocaSimple(200, 264, 18, g);
            return s + brazos({ piel: '#1f2937', sinManga: true, fino: true }, pose, E);
        },
        gato: function (L, E, pose) {
            var pe = E.c1 || '#f59e0b', b = tono(pe, -0.4), cl = '#fde7c2', g = E.gesto, s = '', ra = E.c2 || b;
            s += p('M262,440 C344,430 352,330 318,300', { fill: 'none', stroke: b, stroke_width: 24, stroke_linecap: 'round' }) +
                 p('M262,440 C344,430 352,330 318,300', { fill: 'none', stroke: pe, stroke_width: 17, stroke_linecap: 'round' });
            s += e(170, 482, 28, 20, { fill: pe, stroke: b, stroke_width: 3 }) + e(230, 482, 28, 20, { fill: pe, stroke: b, stroke_width: 3 }) +
                 p('M162,490 l0,-9 M174,491 l0,-9 M222,491 l0,-9 M234,490 l0,-9', { stroke: b, stroke_width: 2.5, stroke_linecap: 'round' });
            s += e(200, 362, 88, 112, { fill: pe, stroke: b, stroke_width: 3 }) + e(200, 384, 52, 72, { fill: cl });
            s += p('M128,112 L130,30 L192,78 Z M272,112 L270,30 L208,78 Z', { fill: pe, stroke: b, stroke_width: 3, stroke_linejoin: 'round' }) +
                 p('M140,96 L142,52 L176,80 Z M260,96 L258,52 L224,80 Z', { fill: '#f9a8d4' });
            s += e(200, 152, 98, 86, { fill: pe, stroke: b, stroke_width: 3 });
            s += p('M200,68 L200,96 M178,72 L182,94 M222,72 L218,94', { stroke: ra, stroke_width: 5, stroke_linecap: 'round' });
            s += e(200, 196, 38, 24, { fill: cl });
            s += ojoGrande(164, 146, 21, g, 'L', '#16a34a') + ojoGrande(236, 146, 21, g, 'R', '#16a34a');
            s += p('M191,180 L209,180 L200,190 Z', { fill: '#f472b6', stroke: '#be185d', stroke_width: 2, stroke_linejoin: 'round' });
            s += p('M150,188 L104,180 M150,196 L102,200 M250,188 L296,180 M250,196 L298,200', { stroke: TINTA, stroke_width: 2.5, stroke_linecap: 'round' });
            s += bocaSimple(200, 196, 14, g);
            return s + brazos({ piel: pe, sinManga: true }, pose, E);
        },
        perro: function (L, E, pose) {
            var pe = E.c1 || '#c08a4a', b = tono(pe, -0.4), or = E.c2 || '#7c4a1e', cl = '#fdf0dc', g = E.gesto, s = '';
            // Cola que se mueve (hacia arriba) y patas
            s += p('M266,430 C318,420 330,380 322,340', { fill: 'none', stroke: b, stroke_width: 22, stroke_linecap: 'round' }) +
                 p('M266,430 C318,420 330,380 322,340', { fill: 'none', stroke: pe, stroke_width: 15, stroke_linecap: 'round' });
            s += e(170, 484, 28, 18, { fill: cl, stroke: b, stroke_width: 3 }) + e(230, 484, 28, 18, { fill: cl, stroke: b, stroke_width: 3 });
            s += e(200, 362, 86, 110, { fill: pe, stroke: b, stroke_width: 3 }) + e(200, 386, 50, 70, { fill: cl }) +
                 e(244, 330, 22, 28, { fill: or, fill_opacity: 0.85 });
            // Collar con placa
            s += p('M142,262 Q200,290 258,262', { fill: 'none', stroke: '#dc2626', stroke_width: 12, stroke_linecap: 'round' }) + c(200, 284, 9, { fill: '#facc15', stroke: '#a16207', stroke_width: 2 });
            // Cabeza con orejas caídas
            s += e(200, 156, 96, 88, { fill: pe, stroke: b, stroke_width: 3 }) + e(232, 128, 30, 24, { fill: or, fill_opacity: 0.85 });
            s += p('M112,108 C80,120 82,210 106,228 C120,236 136,220 134,190 C132,160 140,124 112,108 Z', { fill: or, stroke: tono(or, -0.35), stroke_width: 3, stroke_linejoin: 'round' }) +
                 p('M288,108 C320,120 318,210 294,228 C280,236 264,220 266,190 C268,160 260,124 288,108 Z', { fill: or, stroke: tono(or, -0.35), stroke_width: 3, stroke_linejoin: 'round' });
            s += e(200, 196, 50, 36, { fill: cl, stroke: tono(cl, -0.2), stroke_width: 2 });
            s += ojoGrande(166, 146, 19, g, 'L', '#7c4a1e') + ojoGrande(234, 146, 19, g, 'R', '#7c4a1e');
            s += e(200, 180, 16, 11, { fill: TINTA }) + e(195, 176, 5, 3, { fill: '#ffffff', fill_opacity: 0.6 });
            if (g === 'feliz' || g === 'risa') s += p('M190,212 Q200,240 210,212 Z', { fill: '#f472b6', stroke: '#be185d', stroke_width: 2, stroke_linejoin: 'round' });
            s += bocaSimple(200, 204, 16, g);
            return s + brazos({ piel: pe, sinManga: true }, pose, E);
        },
        tortuga: function (L, E, pose) {
            var pi = E.c1 || '#86efac', b = tono(pi, -0.45), ca = E.c2 || '#15803d', bc = tono(ca, -0.35), g = E.gesto, s = '';
            s += e(162, 480, 30, 22, { fill: pi, stroke: b, stroke_width: 3 }) + e(238, 480, 30, 22, { fill: pi, stroke: b, stroke_width: 3 });
            // Caparazón (detrás) y pecho
            s += e(200, 360, 122, 128, { fill: ca, stroke: bc, stroke_width: 4 });
            [[120, 300], [280, 300], [104, 380], [296, 380], [126, 452], [274, 452]].forEach(function (q) {
                s += c(q[0], q[1], 22, { fill: tono(ca, 0.18), stroke: bc, stroke_width: 2.5 });
            });
            s += e(200, 372, 74, 104, { fill: '#fde68a', stroke: '#ca8a04', stroke_width: 3 }) +
                 p('M134,330 L266,330 M128,372 L272,372 M134,414 L266,414 M200,270 L200,474', { stroke: '#ca8a04', stroke_width: 2.5 });
            s += '<rect x="176" y="214" width="48" height="50" rx="16" fill="' + pi + '" stroke="' + b + '" stroke-width="3"/>';
            s += e(200, 158, 80, 74, { fill: pi, stroke: b, stroke_width: 3 }) + e(158, 186, 10, 6, { fill: '#fb7185', fill_opacity: 0.35 }) + e(242, 186, 10, 6, { fill: '#fb7185', fill_opacity: 0.35 });
            s += ojoGrande(172, 146, 18, g, 'L', '#7c2d12') + ojoGrande(228, 146, 18, g, 'R', '#7c2d12');
            s += bocaSimple(200, 190, 20, g);
            // Gafitas de sabia
            s += c(172, 146, 24, { fill: 'none', stroke: '#7c2d12', stroke_width: 3.5 }) + c(228, 146, 24, { fill: 'none', stroke: '#7c2d12', stroke_width: 3.5 }) +
                 p('M196,144 Q200,140 204,144', { fill: 'none', stroke: '#7c2d12', stroke_width: 3.5 });
            return s + brazos({ piel: pi, sinManga: true }, pose, E);
        },
        dinosaurio: function (L, E, pose) {
            var pi = E.c1 || '#4ade80', b = tono(pi, -0.45), pu = E.c2 || '#f97316', g = E.gesto, s = '';
            var puas = function (pts) { return pts.map(function (q) { return p('M' + (q[0] - 13) + ',' + q[1] + ' L' + q[0] + ',' + (q[1] - 24) + ' L' + (q[0] + 13) + ',' + q[1] + ' Z', { fill: pu, stroke: tono(pu, -0.35), stroke_width: 2.5, stroke_linejoin: 'round' }); }).join(''); };
            // Cola con púas
            s += puas([[300, 404], [326, 420], [348, 440]]);
            s += p('M260,400 C320,400 360,430 380,470 C340,470 300,458 262,452 Z', { fill: pi, stroke: b, stroke_width: 3, stroke_linejoin: 'round' });
            s += e(168, 482, 30, 22, { fill: pi, stroke: b, stroke_width: 3 }) + e(232, 482, 30, 22, { fill: pi, stroke: b, stroke_width: 3 }) +
                 p('M152,494 l0,-7 M166,497 l0,-7 M180,494 l0,-7 M220,494 l0,-7 M234,497 l0,-7 M248,494 l0,-7', { stroke: '#ffffff', stroke_width: 4, stroke_linecap: 'round' });
            s += e(200, 364, 90, 112, { fill: pi, stroke: b, stroke_width: 3 }) + e(200, 384, 54, 80, { fill: '#fef9c3' }) +
                 p('M156,340 Q200,350 244,340 M152,380 Q200,392 248,380 M156,420 Q200,432 244,420', { fill: 'none', stroke: '#fde68a', stroke_width: 3 });
            // Cabeza con púas
            s += puas([[150, 86], [176, 70], [200, 64], [224, 70], [250, 86]]);
            s += e(200, 158, 100, 86, { fill: pi, stroke: b, stroke_width: 3 }) + c(150, 120, 10, { fill: tono(pi, -0.15) }) + c(250, 116, 7, { fill: tono(pi, -0.15) });
            s += c(186, 182, 3.5, { fill: b }) + c(214, 182, 3.5, { fill: b });
            s += ojoGrande(162, 140, 21, g, 'L', '#ca8a04') + ojoGrande(238, 140, 21, g, 'R', '#ca8a04');
            s += bocaSimple(200, 200, 30, g);
            if (g === 'feliz' || g === 'guino') s += p('M182,207 l5,8 l5,-6 M208,206 l5,8 l5,-8', { fill: '#ffffff', stroke: TINTA, stroke_width: 1.5, stroke_linejoin: 'round' });
            return s + brazos({ piel: pi, sinManga: true }, pose, E);
        },
        superheroe: function (L, E, pose) {
            var tr = E.c1 || '#2563eb', bt = tono(tr, -0.35), ca = E.c2 || '#dc2626', bc = tono(ca, -0.35), g = E.gesto, s = '';
            var piel = L.piel, bp = tono(piel, -0.35), mujer = L.genero === 'mujer';
            // Capa (detrás de todo)
            s += p('M136,256 C120,330 96,420 84,496 Q200,470 316,496 C304,420 280,330 264,256 Z', { fill: ca, stroke: bc, stroke_width: 3, stroke_linejoin: 'round' });
            s += pelo(L, 'atras');
            // Piernas con botas
            s += '<rect x="152" y="420" width="44" height="72" rx="14" fill="' + tr + '" stroke="' + bt + '" stroke-width="3"/>' +
                 '<rect x="204" y="420" width="44" height="72" rx="14" fill="' + tr + '" stroke="' + bt + '" stroke-width="3"/>' +
                 '<rect x="150" y="452" width="48" height="44" rx="10" fill="' + ca + '" stroke="' + bc + '" stroke-width="3"/>' +
                 '<rect x="202" y="452" width="48" height="44" rx="10" fill="' + ca + '" stroke="' + bc + '" stroke-width="3"/>' +
                 e(172, 498, 30, 11, { fill: ca, stroke: bc, stroke_width: 3 }) + e(228, 498, 30, 11, { fill: ca, stroke: bc, stroke_width: 3 });
            s += '<rect x="186" y="222" width="28" height="34" fill="' + piel + '" stroke="' + bp + '" stroke-width="3"/>';
            var torso = mujer ? 'M132,268 C136,250 162,244 200,244 C238,244 264,250 268,268 C272,300 258,326 258,348 C258,370 282,402 284,420 C284,430 278,434 268,434 L132,434 C122,434 116,430 116,420 C118,402 142,370 142,348 C142,326 128,300 132,268 Z'
                              : 'M126,268 C130,250 160,244 200,244 C240,244 270,250 274,268 L284,420 C284,430 278,434 268,434 L132,434 C122,434 116,430 116,420 Z';
            s += p(torso, { fill: tr, stroke: bt, stroke_width: 3, stroke_linejoin: 'round' });
            // Escudo en el pecho: una estrella, y el cinturón
            s += c(200, 316, 32, { fill: '#facc15', stroke: '#a16207', stroke_width: 3 });
            var pts = [];
            for (var i = 0; i < 10; i++) { var a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? 9 : 22; pts.push((200 + Math.cos(a) * r).toFixed(1) + ',' + (318 + Math.sin(a) * r).toFixed(1)); }
            s += '<polygon points="' + pts.join(' ') + '" fill="' + ca + '" stroke="' + bc + '" stroke-width="2" stroke-linejoin="round"/>';
            s += '<rect x="118" y="400" width="164" height="16" rx="4" fill="#facc15" stroke="#a16207" stroke-width="2.5"/><rect x="188" y="397" width="24" height="22" rx="4" fill="' + ca + '" stroke="#a16207" stroke-width="2.5"/>';
            // Broches de la capa en los hombros
            s += c(140, 262, 8, { fill: '#facc15', stroke: '#a16207', stroke_width: 2 }) + c(260, 262, 8, { fill: '#facc15', stroke: '#a16207', stroke_width: 2 });
            // Cara, pelo y antifaz (con huecos para los ojos)
            s += cara(L, g) + pelo(L, 'delante');
            var hueco = function (x) { return 'M' + (x - 13) + ',154 a13,12 0 1,0 26,0 a13,12 0 1,0 -26,0 Z'; };
            s += '<path fill-rule="evenodd" d="M140,150 C142,132 186,130 198,146 L202,146 C214,130 258,132 260,150 C262,170 238,176 222,170 L200,162 L178,170 C162,176 138,170 140,150 Z ' +
                 hueco(170) + ' ' + hueco(230) + '" fill="' + tr + '" stroke="' + bt + '" stroke-width="2.5"/>';
            return s + brazos({ piel: tr, sinManga: true }, pose, E);

        }
    };
    // Dónde queda la boca de cada uno (para la cola del globo)
    var BOCA = { buho: 228, robot: 168, lapiz: 266, gato: 198, perro: 204, tortuga: 190, dinosaurio: 200, superheroe: 200 };
    function bocaY(L) { return L.especie ? BOCA[L.especie] || 200 : L.nino ? 250 : 200; }

    function personaje(L, E) {
        var pose = POSES[E.pose] || POSES.saludar;
        if (L.especie && ESPECIES[L.especie]) return ESPECIES[L.especie](L, E, pose);
        var cabeza = cara(L, E.gesto) + pelo(L, 'delante') + sombrero(L);
        if (!L.nino) return pelo(L, 'atras') + cuerpo(L) + cabeza + brazos(L, pose, E);
        // Estudiante: cabeza más grande y cuerpo más bajito (proporciones de niño)
        var tc = 'translate(200,510) scale(0.92,0.84) translate(-200,-510)', th = 'translate(200,290) scale(1.12) translate(-200,-236)';
        return '<g transform="' + th + '">' + pelo(L, 'atras') + '</g><g transform="' + tc + '">' + cuerpo(L) + '</g>' +
               '<g transform="' + th + '">' + cabeza + '</g><g transform="' + tc + '">' + brazos(L, pose, E) + '</g>';
    }

    // ------------------------------------------------------------------ globos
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
    // El personaje listo que se escogió (estudiantes, búho…) o el del docente
    function resolver(look, escena) {
        var E = escena || {}, pre = (OPC.personajes || {})[E.quien];
        if (!pre) return Object.assign({}, OPC.look || {}, look || {});
        var L = Object.assign({}, OPC.look || {}, pre);
        // Los humanos listos (no los superhéroes, que usan los colores en su dibujo): ropa y lo de abajo
        if (!L.especie) {
            if (E.c1) { if (L.ropa === 'bata') L.c_ropa2 = E.c1; else L.c_ropa = E.c1; }
            if (E.c2) L.c_pantalon = E.c2;
        }
        return L;
    }
    // Un pedazo del personaje (para las miniaturas de cada opción)
    function recorte(look, escena, vb) {
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + vb + '">' + personaje(resolver(look, escena), escena) + '</svg>';
    }
    // ------------------------------------------------------------------ fondo y adornos
    var semilla = 7;
    function azar() { semilla = (semilla * 9301 + 49297) % 233280; return semilla / 233280; }
    function rc(x, y, w, h, f, extra) { return '<rect x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" width="' + w.toFixed(1) + '" height="' + h.toFixed(1) + '" fill="' + f + '"' + (extra || '') + '/>'; }
    function tx(x, y, t, tam, f, extra) { return '<text x="' + x.toFixed(1) + '" y="' + y.toFixed(1) + '" font-family="' + LETRA + '" font-size="' + tam.toFixed(1) + '" fill="' + f + '"' + (extra || '') + '>' + esc(t) + '</text>'; }
    function fondo(tipo, x, y, w, h) {
        semilla = 7;
        var s = '', piso = y + h * 0.82, i;
        if (tipo === 'salon') {
            s += rc(x, y, w, h, '#fef3c7') + rc(x, piso, w, y + h - piso, '#d6a16b') + p('M' + x + ',' + piso + ' L' + (x + w) + ',' + piso, { stroke: '#a16207', stroke_width: 4 });
            var tw = Math.min(w * 0.72, 640), bx = x + (w - tw) / 2, by = y + h * 0.07, bh = h * 0.44;
            s += rc(bx - 10, by - 10, tw + 20, bh + 20, '#a16207', ' rx="8"') + rc(bx, by, tw, bh, '#1f5135') + rc(bx + tw * 0.1, by + bh + 4, tw * 0.2, 6, '#f8fafc', ' rx="3"');
            var tam = Math.max(14, bh * 0.13);
            s += tx(bx + tw * 0.06, by + bh * 0.3, '2 + 3 = 5', tam, '#f8fafc', ' opacity="0.75"') + tx(bx + tw * 0.62, by + bh * 0.3, 'A  B  C', tam, '#fde68a', ' opacity="0.75"') +
                 tx(bx + tw * 0.06, by + bh * 0.75, '△  ○  □', tam, '#bfdbfe', ' opacity="0.75"') + tx(bx + tw * 0.62, by + bh * 0.75, '¡Hola!', tam, '#fbcfe8', ' opacity="0.75"');
        } else if (tipo === 'biblioteca') {
            s += rc(x, y, w, h, '#fde7c2');
            var colores = ['#dc2626', '#2563eb', '#15803d', '#f59e0b', '#7c3aed', '#0f766e', '#be185d', '#ea580c'];
            [0.04, 0.31, 0.58].forEach(function (f) {
                var y0 = y + h * f, alto = h * 0.24, xx = x + 6;
                while (xx < x + w - 10) {
                    var bw = 12 + azar() * 14, bh2 = alto * (0.7 + azar() * 0.28);
                    s += rc(xx, y0 + alto - bh2, bw, bh2, colores[Math.floor(azar() * colores.length)], ' stroke="#1f2937" stroke-width="1.5"');
                    xx += bw + 2;
                }
                s += rc(x, y0 + alto, w, 10, '#92400e');
            });
            s += rc(x, piso, w, y + h - piso, '#b45309');
        } else if (tipo === 'naturaleza') {
            s += rc(x, y, w, h, '#bae6fd') + c((x + w * 0.1).toFixed(1), (y + h * 0.13).toFixed(1), (h * 0.07).toFixed(1), { fill: '#fde047', stroke: '#f59e0b', stroke_width: 3 });
            [[0.32, 0.1], [0.72, 0.16]].forEach(function (q) {
                var cx = x + w * q[0], cy = y + h * q[1];
                s += e(cx, cy, 44, 18, { fill: '#ffffff' }) + c(cx - 16, cy - 10, 18, { fill: '#ffffff' }) + c(cx + 14, cy - 12, 22, { fill: '#ffffff' });
            });
            s += e((x + w * 0.2).toFixed(1), (y + h).toFixed(1), (w * 0.5).toFixed(1), (h * 0.32).toFixed(1), { fill: '#86efac' }) +
                 e((x + w * 0.82).toFixed(1), (y + h).toFixed(1), (w * 0.55).toFixed(1), (h * 0.26).toFixed(1), { fill: '#4ade80' });
            for (i = 0; i < 9; i++) {
                var fx = x + azar() * w, fy = y + h * (0.86 + azar() * 0.1);
                s += c(fx.toFixed(1), fy.toFixed(1), 5, { fill: ['#f43f5e', '#facc15', '#ffffff'][i % 3], stroke: '#15803d', stroke_width: 1.5 });
            }
        } else if (tipo === 'laboratorio') {
            s += rc(x, y, w, h, '#e0f2fe');
            for (i = x + 40; i < x + w; i += 40) s += p('M' + i.toFixed(1) + ',' + y + ' L' + i.toFixed(1) + ',' + piso, { stroke: '#bae6fd', stroke_width: 2 });
            for (i = y + 40; i < piso; i += 40) s += p('M' + x + ',' + i.toFixed(1) + ' L' + (x + w) + ',' + i.toFixed(1), { stroke: '#bae6fd', stroke_width: 2 });
            s += rc(x, piso - 8, w, 12, '#475569') + rc(x, piso + 4, w, y + h - piso, '#94a3b8');
            [0.06, 0.9].forEach(function (f, j) {
                var bx = x + w * f;
                s += p('M' + (bx - 5) + ',' + (piso - 52) + ' L' + (bx - 5) + ',' + (piso - 36) + ' L' + (bx - 18) + ',' + (piso - 8) + ' L' + (bx + 18) + ',' + (piso - 8) + ' L' + (bx + 5) + ',' + (piso - 36) + ' L' + (bx + 5) + ',' + (piso - 52) + ' Z',
                       { fill: j ? '#c4b5fd' : '#86efac', stroke: TINTA, stroke_width: 2.5, stroke_linejoin: 'round' });
            });
        } else if (tipo === 'espacio') {
            s += rc(x, y, w, h, '#0f172a');
            for (i = 0; i < 70; i++) s += c((x + azar() * w).toFixed(1), (y + azar() * h).toFixed(1), (0.8 + azar() * 2).toFixed(1), { fill: '#ffffff', fill_opacity: (0.5 + azar() * 0.5).toFixed(2) });
            var px = x + w * 0.88, py = y + h * 0.17, pr = Math.max(18, h * 0.07);
            s += c(px.toFixed(1), py.toFixed(1), pr.toFixed(1), { fill: '#f97316' }) + e(px.toFixed(1), py.toFixed(1), (pr * 1.7).toFixed(1), (pr * 0.4).toFixed(1), { fill: 'none', stroke: '#fde68a', stroke_width: 4 }) +
                 c((x + w * 0.08).toFixed(1), (y + h * 0.82).toFixed(1), 26, { fill: '#e5e7eb' }) + c((x + w * 0.08 + 8).toFixed(1), (y + h * 0.82 - 6).toFixed(1), 6, { fill: '#cbd5e1' });
        }
        return s;
    }
    function adorno(tipo, x, y, t) {
        if (tipo === 'estrellas') {
            var pts = [];
            for (var i = 0; i < 10; i++) { var a = -Math.PI / 2 + i * Math.PI / 5, r = i % 2 ? t * 0.45 : t; pts.push((x + Math.cos(a) * r).toFixed(1) + ',' + (y + Math.sin(a) * r).toFixed(1)); }
            return '<polygon points="' + pts.join(' ') + '" fill="#facc15" stroke="#ca8a04" stroke-width="2.5" stroke-linejoin="round"/>';
        }
        if (tipo === 'preguntas') return tx(x - t * 0.55, y + t * 0.7, '?', t * 2.1, '#2563eb', ' font-weight="bold" stroke="#1e3a8a" stroke-width="1.5"');
        if (tipo === 'corazones') return p('M' + x + ',' + (y + t * 0.85) + ' C' + (x - t * 1.4) + ',' + (y - t * 0.2) + ' ' + (x - t * 0.6) + ',' + (y - t * 1.2) + ' ' + x + ',' + (y - t * 0.4) +
                                           ' C' + (x + t * 0.6) + ',' + (y - t * 1.2) + ' ' + (x + t * 1.4) + ',' + (y - t * 0.2) + ' ' + x + ',' + (y + t * 0.85) + ' Z', { fill: '#f43f5e', stroke: '#be123c', stroke_width: 2 });
        if (tipo === 'chispas') return p('M' + x + ',' + (y - t) + ' Q' + x + ',' + y + ' ' + (x + t) + ',' + y + ' Q' + x + ',' + y + ' ' + x + ',' + (y + t) + ' Q' + x + ',' + y + ' ' + (x - t) + ',' + y + ' Q' + x + ',' + y + ' ' + x + ',' + (y - t) + ' Z',
                                         { fill: '#fbbf24', stroke: '#d97706', stroke_width: 2, stroke_linejoin: 'round' });
        if (tipo === 'notas') return e(x - 6, y + t * 0.6, t * 0.42, t * 0.32, { fill: '#7c3aed' }) +
                                     p('M' + (x + t * 0.3 - 6) + ',' + (y + t * 0.6) + ' L' + (x + t * 0.3 - 6) + ',' + (y - t) + ' q' + (t * 0.5) + ',' + (t * 0.3) + ' ' + (t * 0.6) + ',' + (t * 0.9), { fill: 'none', stroke: '#7c3aed', stroke_width: 4, stroke_linecap: 'round' });
        return '';
    }
    function anchoTexto(t, tam) {
        medidor = medidor || document.createElement('canvas').getContext('2d');
        medidor.font = 'bold ' + tam + 'px ' + LETRA;
        return medidor.measureText(t).width;
    }

    function svg(look, escena) {
        var E = Object.assign({}, OPC.escena_defecto || {}, escena || {}), L = resolver(look, E);
        var sin = E.globo === 'no', izq = E.lado === 'izquierda';
        var cuerpoX = sin ? 10 : (izq ? 470 : 10), dy = 18;
        // Mira hacia el globo, salvo que el docente lo voltee
        var voltear = sin ? E.mira === 'otro' : (izq !== (E.mira === 'otro'));
        var by = bocaY(L), nombre = E.nombre || '', donde = nombre ? E.nombre_en : 'no';
        if (donde === 'carne') {
            if (!L.especie && L.accesorio === 'carnet') L = Object.assign({}, L, { nombre_carne: nombre }); else donde = 'placa';
        }
        // Encuadre: qué parte del dibujo se ve (coordenadas del muñeco, caja de 400 × 520)
        var fx0 = 0, fx1 = 400, fy0 = -dy, fy1 = 522, holgura = 10;
        if (E.encuadre === 'cara') { fx0 = 70; fx1 = 330; fy0 = by - 190; fy1 = by + 70; holgura = 6; }
        else if (E.encuadre === 'medio') { fy1 = by + 190; }
        var vx0 = cuerpoX + fx0 - holgura, vx1 = cuerpoX + fx1 + holgura, vt = dy + fy0, vb = dy + fy1;
        var figura = '<g transform="translate(' + (voltear ? cuerpoX + 400 : cuerpoX) + ',' + dy + ')' + (voltear ? ' scale(-1,1)' : '') + '">' + personaje(L, E) + '</g>';
        // Adornos alrededor de la cabeza (sin voltear, para que «?» y las notas se lean bien)
        var deco = '';
        if (E.adorno && E.adorno !== 'no') [[70, -130, 22], [334, -142, 18], [52, 10, 16], [350, -4, 20], [86, 130, 14]].forEach(function (q) {
            deco += adorno(E.adorno, cuerpoX + (voltear ? 400 - q[0] : q[0]), dy + by + q[1], q[2]);
        });
        var out = '';
        if (!sin) {
            var alto = vb - vt, tab = E.globo === 'tablero';
            var B = tab ? { x: izq ? 16 : 420, y: vt + 40, w: 440, h: Math.min(260, alto - 80) } : { x: izq ? 16 : 404, y: vt + 14, w: 460, h: Math.min(270, alto - 40) };
            var meta = izq ? [cuerpoX + 400 - 300, dy + by - 22] : [cuerpoX + 300, dy + by - 22];
            if (E.globo === 'pensamiento' || E.globo === 'idea') meta = izq ? [cuerpoX + 400 - 270, dy + by - 114] : [cuerpoX + 270, dy + by - 114];
            out = globo(donde === 'globo' ? Object.assign({}, E, { texto: nombre + ': ' + (E.texto || '') }) : E, B, meta);
            vx0 = Math.min(vx0, B.x - 16); vx1 = Math.max(vx1, B.x + B.w + 16);
        }
        // Placa con el nombre, debajo del personaje
        var placa = '';
        if (donde === 'placa') {
            vb += 58;
            var pw = Math.min(380, anchoTexto(nombre, 26) + 44), pcx = cuerpoX + 200;
            placa = '<rect x="' + (pcx - pw / 2).toFixed(1) + '" y="' + (vb - 52) + '" width="' + pw.toFixed(1) + '" height="44" rx="22" fill="#fff7ed" stroke="' + TINTA + '" stroke-width="3"/>' +
                    '<text x="' + pcx + '" y="' + (vb - 21) + '" text-anchor="middle" font-family="' + LETRA + '" font-size="26" font-weight="bold" fill="' + TINTA + '">' + esc(nombre) + '</text>';
        }
        var W = vx1 - vx0, H = vb - vt;
        var atras = E.fondo && E.fondo !== 'no' ? fondo(E.fondo, vx0, vt, W, H) : '';
        return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="' + vx0 + ' ' + vt + ' ' + W + ' ' + H + '" width="' + W + '" height="' + H + '">' +
               atras + figura + deco + out + placa + '</svg>';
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
    var ETIQ = { piel: 'Piel', c_pelo: 'Color del cabello', c_ojos: 'Color de ojos', c_ropa: 'Color', c_ropa2: 'Camisa de adentro',
                 c_pantalon: 'Color', c_acc: 'Color', c_gafas: 'Color de las gafas', c_zapatos: 'Color', c_sombrero: 'Color' };
    var PALETA = ['#111827', '#3b2416', '#6b3f1d', '#a0522d', '#d4a056', '#f2d16b', '#9ca3af', '#f8fafc', '#1f3a68', '#2563eb', '#0f766e',
                  '#15803d', '#7c3aed', '#be185d', '#dc2626', '#ea580c', '#334155', '#fbcfe8'];
    // Las pestañas: quién, qué hace y, para su personaje, una por cada parte (cada opción con su miniatura)
    var PESTANAS = [['quien', 'fa-users', 'Personaje'], ['escena', 'fa-comment-dots', 'Pose y globo'], ['mas', 'fa-wand-magic-sparkles', 'Nombre y fondo'],
                    ['cara', 'fa-face-smile', 'Cara'],
                    ['cabello', 'fa-scissors', 'Cabello'], ['arriba', 'fa-shirt', 'Arriba'], ['abajo', 'fa-person', 'Abajo'],
                    ['zapatos', 'fa-shoe-prints', 'Zapatos'], ['accesorios', 'fa-glasses', 'Accesorios']];
    var DE_LOOK = ['cara', 'cabello', 'arriba', 'abajo', 'zapatos', 'accesorios'];
    // Qué pedazo del muñeco se ve en la miniatura de cada opción (viewBox, de pie y sin globo)
    var ZONA = { ojos: '118 108 164 90', cejas: '118 100 164 90', barba: '104 120 192 150', gafas: '96 106 208 100',
                 cabello: '64 8 272 340', sombrero: '74 14 252 196', ropa: '84 222 232 232', manga: '84 222 232 232',
                 por_dentro: '96 330 208 130', abajo: '92 380 216 132', zapatos: '128 454 144 58', accesorio: '128 226 144 150' };

    // Opciones de la escena con miniatura: la cara y el objeto se ven de cerca; el fondo y los adornos, completos
    var ZONA_ESC = { gesto: function (L) { var y = bocaY(L); return '92 ' + (y - 156) + ' 216 210'; }, objeto: function () { return '24 296 176 160'; } };
    var COMPLETA = ['fondo', 'adorno'];
    function grupoOpciones(nombre, lista, obj, clave, alEscoger) {
        var conMini = !!(ZONA[clave] || ZONA_ESC[clave] || COMPLETA.indexOf(clave) >= 0);
        var g = el('div', { class: 'mmp-ops' + (conMini ? ' mmp-ops-mini' : ''), role: 'group', 'aria-label': nombre });
        lista.forEach(function (o) {
            var b = el('button', { type: 'button', class: conMini ? 'mmp-mini' : 'btn btn-sm btn-outline-secondary', 'data-k': clave, 'data-v': o[0],
                                   title: o[1], onclick: function () { if (alEscoger) alEscoger(o[0]); else est[obj][clave] = o[0]; pintar(); } },
                       conMini ? [el('img', { alt: '' }), el('span', { text: o[1] })] : null);
            if (!conMini) b.textContent = o[1];
            g.appendChild(b);
        });
        return el('div', { class: 'mmp-fila', 'data-fila': clave }, [el('div', { class: 'mmp-etq', text: nombre }), g]);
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
    // Colores de un personaje listo (traje del superhéroe, pelaje del perro…): van en la escena, no en «Mi personaje»
    function grupoColorEsc(clave) {
        var g = el('div', { class: 'mmp-colores', role: 'group' });
        PALETA.forEach(function (col) {
            g.appendChild(el('button', { type: 'button', class: 'mmp-color', 'data-k': clave, 'data-v': col, style: 'background:' + col, title: col, 'aria-label': col,
                onclick: function () { est.escena[clave] = col; pintar(); } }));
        });
        var otro = el('input', { type: 'color', class: 'mmp-otro', 'data-k': clave, title: 'Otro color', 'aria-label': 'Otro color' });
        otro.addEventListener('input', function () { est.escena[clave] = otro.value; pintar(); });
        g.appendChild(otro);
        return el('div', { class: 'mmp-fila' }, [el('div', { class: 'mmp-etq', 'data-etq-color': clave }), g]);
    }
    function panel(id, hijos) { return el('div', { class: 'mmp-panel d-none', 'data-panel': id }, hijos); }
    function armar() {
        if (modal) return;
        var R = OPC.rasgos || {}, S = OPC.escena || {};
        var vista = el('div', { class: 'mmp-vista' }, [el('img', { id: 'mmp-img', alt: 'Vista previa de su personaje' })]);
        // Cara: con la foto (si hay IA) se escogen solas las piezas que más se parecen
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
        // Personajes listos
        var quien = el('div', { class: 'mmp-poses mmp-quien', role: 'group', 'aria-label': 'Personaje' });
        (S.quien || []).forEach(function (o) {
            quien.appendChild(el('button', { type: 'button', class: 'mmp-pose', 'data-k': 'quien', 'data-v': o[0], title: o[1],
                onclick: function () {
                    // El nombre sugerido cambia con el personaje, salvo que el docente haya escrito otro
                    var N = OPC.nombres || {}, actual = est.escena.nombre || '';
                    var sugerido = !actual || Object.keys(N).some(function (k) { return N[k] === actual; });
                    est.escena.quien = o[0]; est.escena.c1 = ''; est.escena.c2 = '';
                    if (sugerido) { est.escena.nombre = N[o[0]] || ''; modal.querySelector('#mmp-nombre').value = est.escena.nombre; }
                    pintar();
                } }, [el('img', { alt: '' }), el('span', { text: o[1] })]));
        });
        var poses = el('div', { class: 'mmp-poses', id: 'mmp-poses', role: 'group', 'aria-label': 'Pose' });
        (S.pose || []).forEach(function (o) {
            poses.appendChild(el('button', { type: 'button', class: 'mmp-pose', 'data-k': 'pose', 'data-v': o[0], title: o[1],
                onclick: function () { est.escena.pose = o[0]; pintar(); } }, [el('img', { alt: '' }), el('span', { text: o[1] })]));
        });
        var texto = el('textarea', { class: 'form-control form-control-sm', id: 'mmp-texto', rows: 2, maxlength: OPC.max_texto || 160,
                                     placeholder: 'Lo que dice o piensa (ej.: ¿Qué pasaría si…?)' });
        texto.addEventListener('input', function () { est.escena.texto = texto.value; pintar(true); });
        var nombre = el('input', { type: 'text', class: 'form-control form-control-sm', id: 'mmp-nombre', maxlength: OPC.max_nombre || 30,
                                   placeholder: 'Ej.: Profe Ana', 'aria-label': 'Nombre del personaje' });
        nombre.addEventListener('input', function () {
            est.escena.nombre = nombre.value;
            if (nombre.value && est.escena.nombre_en === 'no') est.escena.nombre_en = 'placa';   // si escribe un nombre, que se vea
            pintar(true);
        });
        var paneles = [
            panel('quien', [el('div', { class: 'small text-muted mb-2', text: '¿No quiere usar su propio personaje? Escoja uno listo: estudiantes, animales, superhéroes… Su personaje no se borra.' }), quien,
                el('div', { id: 'mmp-col-listo', class: 'mt-3 pt-2 border-top' }, [
                    el('div', { class: 'mmp-etq mb-1', text: 'Colores de este personaje' }),
                    grupoColorEsc('c1'), grupoColorEsc('c2'),
                    el('button', { type: 'button', class: 'btn btn-sm btn-link px-0', text: 'Volver a sus colores de siempre',
                                   onclick: function () { est.escena.c1 = ''; est.escena.c2 = ''; pintar(); } })])]),
            panel('escena', [
                el('div', { class: 'mmp-etq mb-1', text: 'Pose' }), poses,
                grupoOpciones('Cara', S.gesto || [], 'escena', 'gesto'),
                grupoOpciones('En la otra mano', S.objeto || [], 'escena', 'objeto'),
                grupoOpciones('Globo', S.globo || [], 'escena', 'globo'),
                el('div', { class: 'mmp-fila' }, [el('div', { class: 'mmp-etq', text: 'Texto' }), texto]),
                grupoOpciones('Lado', S.lado || [], 'escena', 'lado'),
                grupoOpciones('Mira', S.mira || [], 'escena', 'mira')]),
            panel('mas', [
                el('div', { class: 'mmp-fila' }, [el('div', { class: 'mmp-etq', text: 'Nombre' }), nombre]),
                grupoOpciones('Dónde sale', S.nombre_en || [], 'escena', 'nombre_en'),
                el('div', { class: 'small text-muted mb-2 d-none', id: 'mmp-nota-carne', text: 'Este personaje no lleva carné: el nombre sale en una placa abajo. Póngale el carné en «Accesorios».' }),
                grupoOpciones('Fondo', S.fondo || [], 'escena', 'fondo'),
                grupoOpciones('Adornos', S.adorno || [], 'escena', 'adorno'),
                grupoOpciones('Encuadre', S.encuadre || [], 'escena', 'encuadre')]),
            panel('cara', [
                grupoOpciones('Empezar como', R.genero || [], 'look', 'genero', function (v) { Object.assign(est.look, (OPC.inicio_genero || {})[v] || { genero: v }); }),
                el('div', { class: 'small text-muted mb-2', text: 'Pone un peinado y una ropa de partida y ajusta la silueta. Después puede cambiar lo que quiera en cada pestaña.' }),
                foto, grupoColor('piel', OPC.pieles || []),
                grupoOpciones('Ojos', R.ojos || [], 'look', 'ojos'), grupoColor('c_ojos', ['#5b3a1e', '#2b1a0e', '#1d4ed8', '#15803d', '#6b7280']),
                grupoOpciones('Cejas', R.cejas || [], 'look', 'cejas'),
                grupoOpciones('Barba', R.barba || [], 'look', 'barba'),
                grupoOpciones('Gafas', R.gafas || [], 'look', 'gafas'), grupoColor('c_gafas', ['#1f2937', '#7c2d12', '#be185d', '#1d4ed8', '#d4a056']),
                el('div', { class: 'form-check form-switch small mt-1' }, [
                    el('input', { type: 'checkbox', class: 'form-check-input', id: 'mmp-mejillas' }),
                    el('label', { class: 'form-check-label', for: 'mmp-mejillas', text: 'Mejillas sonrojadas' })])]),
            panel('cabello', [grupoOpciones('Peinado', R.cabello || [], 'look', 'cabello'), grupoColor('c_pelo', PALETA),
                grupoOpciones('En la cabeza', R.sombrero || [], 'look', 'sombrero'), grupoColor('c_sombrero', PALETA)]),
            panel('arriba', [grupoOpciones('Prenda', R.ropa || [], 'look', 'ropa'), grupoColor('c_ropa', PALETA), grupoColor('c_ropa2', PALETA),
                grupoOpciones('Manga', R.manga || [], 'look', 'manga'), grupoOpciones('Camisa', R.por_dentro || [], 'look', 'por_dentro')]),
            panel('abajo', [el('div', { class: 'small text-muted mb-2', id: 'mmp-nota-vestido', text: 'Con vestido no se escoge lo de abajo: cambie la prenda de arriba en «Arriba».' }),
                grupoOpciones('Prenda', R.abajo || [], 'look', 'abajo'), grupoColor('c_pantalon', PALETA)]),
            panel('zapatos', [grupoOpciones('Zapatos', R.zapatos || [], 'look', 'zapatos'), grupoColor('c_zapatos', PALETA)]),
            panel('accesorios', [grupoOpciones('Accesorio', R.accesorio || [], 'look', 'accesorio'), grupoColor('c_acc', PALETA)])
        ];
        var aviso = el('div', { class: 'alert alert-info py-1 px-2 small d-none', id: 'mmp-aviso-listo',
                                text: 'Este personaje viene listo. Para vestir el suyo, escoja «Mi personaje» en la pestaña Personaje.' });
        var tabs = el('div', { class: 'mmp-tabs', role: 'tablist', 'aria-label': 'Partes del personaje' }, PESTANAS.map(function (t) {
            return el('button', { type: 'button', role: 'tab', class: 'mmp-tab', 'data-tab': t[0], html: '<i class="fas ' + t[1] + ' me-1"></i>' + t[2] });
        }));
        tabs.querySelectorAll('[data-tab]').forEach(function (b) { b.addEventListener('click', function () { est.tab = b.getAttribute('data-tab'); pintar(); }); });
        modal = el('div', { class: 'modal fade', id: 'mm-personaje', tabindex: '-1', 'aria-hidden': 'true', 'aria-labelledby': 'mmp-titulo' }, [
            el('div', { class: 'modal-dialog modal-xl modal-dialog-scrollable' }, [el('div', { class: 'modal-content' }, [
                el('div', { class: 'modal-header py-2' }, [
                    el('h6', { class: 'modal-title', id: 'mmp-titulo', html: '<i class="fas fa-user-astronaut me-1"></i>Mi personaje' }),
                    el('button', { type: 'button', class: 'btn-close', 'data-bs-dismiss': 'modal', 'aria-label': 'Cerrar' })]),
                el('div', { class: 'modal-body' }, [el('div', { class: 'mmp-cols' }, [vista, el('div', { class: 'mmp-ctl' }, [tabs, aviso].concat(paneles))])]),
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
    function mini(b, s) { if (b._mini !== s) { b._mini = s; b.querySelector('img').src = dataURL(s); } }
    var espera = null;
    function pintar(suave) {
        clearTimeout(espera);
        if (suave) { espera = setTimeout(function () { pintar(false); }, 250); return; }
        var propio = !(OPC.personajes || {})[est.escena.quien];
        modal.querySelector('#mmp-img').src = dataURL(svg(est.look, est.escena));
        modal.querySelectorAll('[data-k]').forEach(function (b) {
            var k = b.getAttribute('data-k'), v = b.getAttribute('data-v'), val = k in est.escena ? est.escena[k] : est.look[k];
            if (b.tagName === 'INPUT') { if (/^#[0-9a-f]{6}$/i.test(val || '')) b.value = val; return; }
            var si = String(val).toLowerCase() === String(v).toLowerCase();
            b.classList.toggle('active', si); b.setAttribute('aria-pressed', si ? 'true' : 'false');
        });
        var panelVisto = modal.querySelector('[data-panel="' + est.tab + '"]');
        // Miniaturas: solo las de la pestaña abierta (las demás se dibujan cuando se abren)
        if (est.tab === 'escena') modal.querySelectorAll('[data-k="pose"]').forEach(function (b) {
            mini(b, svg(est.look, { quien: est.escena.quien, pose: b.getAttribute('data-v'), gesto: est.escena.gesto, globo: 'no' }));
        });
        if (est.tab === 'quien') modal.querySelectorAll('[data-k="quien"]').forEach(function (b) {
            mini(b, svg(est.look, { quien: b.getAttribute('data-v'), pose: 'saludar', gesto: 'feliz', globo: 'no' }));
        });
        var L0 = resolver(est.look, est.escena);
        if (panelVisto) panelVisto.querySelectorAll('.mmp-mini').forEach(function (b) {
            var k = b.getAttribute('data-k'), v = b.getAttribute('data-v'), cambio = {};
            cambio[k] = v;
            if (COMPLETA.indexOf(k) >= 0) mini(b, svg(est.look, Object.assign({}, est.escena, { globo: 'no', encuadre: 'entero', nombre_en: 'no' }, cambio)));
            else if (ZONA_ESC[k]) mini(b, recorte(est.look, Object.assign({}, est.escena, { pose: 'parado' }, cambio), ZONA_ESC[k](L0)));
            else mini(b, recorte(Object.assign({}, est.look, cambio), { pose: 'parado', gesto: est.escena.gesto }, ZONA[k]));
        });
        var etq = (OPC.colores_listos || {})[est.escena.quien];
        modal.querySelector('#mmp-col-listo').classList.toggle('d-none', propio || !etq);
        if (etq) ['c1', 'c2'].forEach(function (k, i) { modal.querySelector('[data-etq-color="' + k + '"]').textContent = etq[i]; });
        var conCarne = !L0.especie && L0.accesorio === 'carnet';
        modal.querySelector('#mmp-nota-carne').classList.toggle('d-none', est.escena.nombre_en !== 'carne' || conCarne);
        modal.querySelector('#mmp-mejillas').checked = !!est.look.mejillas;
        var conTexto = est.escena.globo !== 'no';
        modal.querySelector('#mmp-texto').closest('.mmp-fila').classList.toggle('d-none', !conTexto);
        modal.querySelector('[data-k="lado"]').closest('.mmp-fila').classList.toggle('d-none', !conTexto);
        // Lo que no aplica con lo que lleva puesto
        var L = est.look, vestido = L.ropa === 'vestido';
        var oculta = { c_gafas: L.gafas === 'no', c_ropa2: ['saco', 'bata', 'sueter'].indexOf(L.ropa) < 0, c_ropa: L.ropa === 'bata',
                       c_pantalon: vestido, c_acc: L.accesorio === 'no' && ['cola', 'trenzas'].indexOf(L.cabello) < 0,
                       c_sombrero: L.sombrero === 'no' || L.sombrero === 'birrete' };
        Object.keys(oculta).forEach(function (k) { var f = modal.querySelector('[data-color="' + k + '"]'); if (f) f.classList.toggle('d-none', oculta[k]); });
        modal.querySelector('[data-fila="por_dentro"]').classList.toggle('d-none', ['camiseta', 'camisa', 'sueter'].indexOf(L.ropa) < 0);
        modal.querySelector('[data-fila="abajo"]').classList.toggle('d-none', vestido);
        modal.querySelector('#mmp-nota-vestido').classList.toggle('d-none', !vestido);
        var esLook = DE_LOOK.indexOf(est.tab) >= 0;
        modal.querySelector('#mmp-aviso-listo').classList.toggle('d-none', propio || !esLook);
        modal.querySelectorAll('[data-panel]').forEach(function (pn) { pn.classList.toggle('d-none', pn.getAttribute('data-panel') !== est.tab || (esLook && !propio)); });
        modal.querySelectorAll('[data-tab]').forEach(function (b) {
            var si = b.getAttribute('data-tab') === est.tab;
            b.classList.toggle('active', si); b.setAttribute('aria-selected', si ? 'true' : 'false');
            b.classList.toggle('mmp-tab-apagada', !propio && DE_LOOK.indexOf(b.getAttribute('data-tab')) >= 0);
        });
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
                tab: tieneLook ? 'escena' : 'cara' };      // la primera vez empieza por armar su personaje
        modal.querySelector('#mmp-texto').value = est.escena.texto || '';
        modal.querySelector('#mmp-nombre').value = est.escena.nombre || '';
        modal.querySelector('#mmp-error').textContent = '';
        var fe = modal.querySelector('#mmp-foto-estado'); if (fe) fe.textContent = '';
        pintar();
        if (window.bootstrap) bootstrap.Modal.getOrCreateInstance(modal).show();
    }
    window.MMPersonaje = { svg: svg, recorte: recorte, abrir: abrir, aPNG: aPNG };
})();
