/* Escenarios de EscenaPlay: fondos dibujados por mcolegio (canvas, 1600 × 900), sin imágenes que descargar. Algunos
   tienen movimiento suave (nubes, estrellas, olas…) que depende del tiempo t de la presentación; con t = null quedan
   quietos (miniaturas, PDF y PowerPoint). Las claves están también en materiales/presentaciones.py (ESCENARIOS). */
(function () {
    'use strict';
    const W = 1600, H = 900, TAU = Math.PI * 2;

    // --- Ayudas de dibujo ---------------------------------------------------------------------------------------
    const caja = (x, c, a, b, w, h, r) => { x.fillStyle = c; x.beginPath(); if (r && x.roundRect) x.roundRect(a, b, w, h, r); else x.rect(a, b, w, h); x.fill(); };
    const circ = (x, c, a, b, r) => { x.fillStyle = c; x.beginPath(); x.arc(a, b, r, 0, TAU); x.fill(); };
    const poli = (x, c, pts) => { x.fillStyle = c; x.beginPath(); pts.forEach((p, k) => k ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1])); x.closePath(); x.fill(); };
    const cielo = (x, a, b, h) => { const g = x.createLinearGradient(0, 0, 0, h || H); g.addColorStop(0, a); g.addColorStop(1, b); x.fillStyle = g; x.fillRect(0, 0, W, h || H); };
    const linea = (x, c, g, pts) => { x.strokeStyle = c; x.lineWidth = g; x.lineCap = x.lineJoin = 'round'; x.beginPath(); pts.forEach((p, k) => k ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1])); x.stroke(); };
    const azar = s => () => (s = (s * 16807) % 2147483647) / 2147483647;
    const loma = (x, c, y, alto, paso, fase) => {
        x.fillStyle = c; x.beginPath(); x.moveTo(0, H);
        for (let a = 0; a <= W; a += 20) x.lineTo(a, y + Math.sin(a / paso + fase) * alto + Math.sin(a / (paso * 0.43) + fase * 2) * alto * 0.35);
        x.lineTo(W, H); x.closePath(); x.fill();
    };
    const nube = (x, a, b, k, c) => { x.fillStyle = c || 'rgba(255,255,255,0.92)'; x.beginPath(); [[0, 0, 44], [48, -20, 56], [104, -4, 46], [150, 8, 32], [-38, 10, 30]].forEach(([p, q, r]) => { x.moveTo(a + p * k + r * k, b + q * k); x.arc(a + p * k, b + q * k, r * k, 0, TAU); }); x.rect(a - 38 * k, b + 6 * k, 190 * k, 34 * k); x.fill(); };
    const nubes = (x, t, lista) => lista.forEach(([a, b, k, v]) => nube(x, ((a + (t || 0) * v + 300) % (W + 600)) - 300, b, k));
    const arbol = (x, a, b, k, c, c2) => { caja(x, '#8b5e3c', a - 9 * k, b - 70 * k, 18 * k, 72 * k, 4); [[0, -128, 62], [-42, -96, 46], [42, -96, 46], [0, -84, 50]].forEach(([p, q, r]) => circ(x, c, a + p * k, b + q * k, r * k)); [[-16, -140, 30], [-50, -106, 22], [20, -112, 24]].forEach(([p, q, r]) => circ(x, c2, a + p * k, b + q * k, r * k)); };
    const mata = (x, a, b, k, c) => { [[-30, -14, 26], [0, -26, 34], [32, -14, 28]].forEach(([p, q, r]) => circ(x, c, a + p * k, b + q * k, r * k)); };
    const palma = (x, a, b, k, t) => {
        x.strokeStyle = '#a16b3f'; x.lineWidth = 20 * k; x.lineCap = 'round'; x.beginPath(); x.moveTo(a, b); x.quadraticCurveTo(a + 30 * k, b - 150 * k, a + 10 * k, b - 290 * k); x.stroke();
        for (let n = 0; n < 7; n++) {
            const g = -Math.PI + n * Math.PI / 6 + Math.sin((t || 0) * 1.2 + n) * 0.04, L = 150 * k, fx = a + 10 * k, fy = b - 290 * k;
            x.strokeStyle = n % 2 ? '#2f9e5b' : '#3fb36c'; x.lineWidth = 18 * k; x.beginPath(); x.moveTo(fx, fy);
            x.quadraticCurveTo(fx + Math.cos(g) * L * 0.6, fy + Math.sin(g) * L * 0.9 - 20 * k, fx + Math.cos(g) * L, fy + Math.sin(g) * L * 0.35 + 50 * k); x.stroke();
        }
        circ(x, '#7c4a21', a + 2 * k, b - 282 * k, 13 * k); circ(x, '#6b3f1b', a + 24 * k, b - 278 * k, 13 * k);
    };
    const ventana = (x, a, b, w, h, t, noche) => {
        caja(x, '#ffffff', a - 12, b - 12, w + 24, h + 24, 10);
        x.save(); x.beginPath(); x.rect(a, b, w, h); x.clip();
        const g = x.createLinearGradient(0, b, 0, b + h); g.addColorStop(0, noche ? '#1e2a5a' : '#9fdcff'); g.addColorStop(1, noche ? '#3b4a8a' : '#e3f6ff'); x.fillStyle = g; x.fillRect(a, b, w, h);
        if (!noche) { nube(x, a + ((w * 0.2 + (t || 0) * 5) % (w + 160)) - 60, b + h * 0.32, 0.55); circ(x, '#8fd19e', a + w * 0.2, b + h * 1.1, h * 0.36); circ(x, '#7cc68d', a + w * 0.72, b + h * 1.16, h * 0.44); }
        x.restore();
        caja(x, '#ffffff', a + w / 2 - 5, b, 10, h); caja(x, '#ffffff', a, b + h / 2 - 5, w, 10);
    };
    const libros = (x, a, b, w, alto, semilla) => {
        const r = azar(semilla), cs = ['#ef4444', '#f59e0b', '#10b981', '#3b82f6', '#8b5cf6', '#ec4899', '#14b8a6', '#f97316', '#64748b'];
        let p = a; while (p < a + w - 14) { const g = 14 + r() * 18, h = alto * (0.62 + r() * 0.34); if (p + g > a + w) break; const c = cs[Math.floor(r() * cs.length)]; caja(x, c, p, b - h, g - 2, h, 2); caja(x, 'rgba(255,255,255,0.55)', p + 3, b - h + h * 0.18, g - 8, 5); p += g; }
    };
    const pupitre = (x, a, b, k) => { caja(x, '#d99a5b', a, b, 210 * k, 18 * k, 6); caja(x, '#b97a3f', a, b + 14 * k, 210 * k, 8 * k); [14, 186].forEach(p => caja(x, '#64748b', a + p * k, b + 20 * k, 10 * k, 110 * k, 4)); caja(x, '#3b82f6', a + 40 * k, b - 14 * k, 58 * k, 14 * k, 3); caja(x, '#ef4444', a + 44 * k, b - 26 * k, 50 * k, 12 * k, 3); };
    const estrellas = (x, t, n, semilla, hasta) => { const r = azar(semilla); for (let i = 0; i < n; i++) { const a = r() * W, b = r() * (hasta || H), s = 1 + r() * 2.6, f = r() * TAU; x.globalAlpha = 0.45 + 0.55 * Math.abs(Math.sin((t || 0.7) * 1.1 + f)); circ(x, '#ffffff', a, b, s); } x.globalAlpha = 1; };

    // --- Los escenarios -----------------------------------------------------------------------------------------------
    const E = {
        salon: {n: 'Salón de clase', g: 'Colegio', p(x, t) {
            caja(x, '#fdf3dc', 0, 0, W, 660); caja(x, '#f3dfb4', 0, 560, W, 100); caja(x, '#d8a66b', 0, 660, W, 240);
            for (let k = 0; k < 9; k++) caja(x, 'rgba(120,70,30,0.10)', k * 200 - 60, 660, 4, 240);
            caja(x, '#b97a3f', 0, 650, W, 16);
            caja(x, '#a16b3f', 400, 90, 800, 400, 14); caja(x, '#1f6f4f', 420, 110, 760, 360, 6); caja(x, '#25805c', 420, 110, 760, 40, 6);
            caja(x, '#c98a4e', 420, 484, 760, 16, 6); caja(x, '#ffffff', 980, 476, 46, 10, 4); caja(x, '#fde68a', 1040, 476, 34, 10, 4);
            ventana(x, 90, 130, 230, 270, t); ventana(x, 1290, 130, 220, 270, t ? t + 20 : t);
            circ(x, '#ffffff', 800, 48, 32); circ(x, '#334155', 800, 48, 4); linea(x, '#334155', 4, [[800, 48], [800, 28]]); linea(x, '#334155', 4, [[800, 48], [814, 54]]);
            caja(x, '#ef4444', 92, 470, 230, 12, 4); libros(x, 100, 470, 210, 56, 77);
            pupitre(x, 40, 760, 1); pupitre(x, 1350, 760, 1);
        }},
        biblioteca: {n: 'Biblioteca', g: 'Colegio', p(x, t) {
            caja(x, '#f6e7cf', 0, 0, W, 690); caja(x, '#9b6337', 0, 690, W, 210); for (let k = 0; k < 9; k++) caja(x, 'rgba(50,20,5,0.14)', k * 190 - 30, 690, 4, 210);
            [[40, 11], [1130, 29]].forEach(([a, s]) => { caja(x, '#7a4a25', a, 60, 430, 630, 8); for (let f = 0; f < 5; f++) { caja(x, '#5f3718', a + 18, 80 + f * 120, 394, 106); libros(x, a + 26, 186 + f * 120, 380, 100, s * (f + 3) * 131); caja(x, '#8a5630', a + 10, 186 + f * 120, 410, 14, 3); } });
            ventana(x, 620, 110, 360, 330, t);
            caja(x, '#c98a4e', 520, 660, 560, 26, 8); caja(x, '#a16b3f', 560, 686, 24, 150, 4); caja(x, '#a16b3f', 1016, 686, 24, 150, 4);
            caja(x, '#3b82f6', 590, 632, 110, 28, 4); caja(x, '#f59e0b', 604, 608, 92, 24, 4); linea(x, '#475569', 8, [[960, 660], [960, 590], [1000, 560]]); poli(x, '#10b981', [[970, 540], [1040, 556], [1006, 596]]);
        }},
        patio: {n: 'Patio del colegio', g: 'Colegio', p(x, t) {
            cielo(x, '#7cc9ff', '#dff4ff', 620); nubes(x, t, [[200, 120, 1, 7], [760, 80, 0.8, 5], [1260, 150, 1.1, 8]]);
            caja(x, '#f8e3b8', 260, 220, 1080, 360); caja(x, '#d9673f', 230, 180, 1140, 56, 8); caja(x, '#e9a23b', 690, 130, 220, 60, 8);
            [320, 480, 980, 1140].forEach(a => { caja(x, '#ffffff', a - 8, 282, 126, 116, 6); caja(x, '#8fd3f5', a, 290, 110, 100, 3); caja(x, '#ffffff', a + 51, 290, 8, 100); });
            caja(x, '#8a5630', 720, 380, 160, 200, 6); caja(x, '#a86e42', 732, 392, 64, 188, 3); caja(x, '#a86e42', 804, 392, 64, 188, 3);
            linea(x, '#64748b', 8, [[640, 330], [640, 90]]); const o = Math.sin((t || 0) * 2) * 6;
            [['#facc15', 0, 30], ['#2563eb', 30, 15], ['#dc2626', 45, 15]].forEach(([c, d, h]) => { x.fillStyle = c; x.beginPath(); x.moveTo(636, 92 + d); x.quadraticCurveTo(590, 92 + d + o, 540, 92 + d - o * 0.4); x.lineTo(540, 92 + d + h - o * 0.4); x.quadraticCurveTo(590, 92 + d + h + o, 636, 92 + d + h); x.fill(); });
            caja(x, '#93c47d', 0, 560, W, 120); caja(x, '#d6866b', 0, 640, W, 260); x.strokeStyle = 'rgba(255,255,255,0.85)'; x.lineWidth = 8; x.strokeRect(150, 690, 1300, 280); x.beginPath(); x.arc(800, 830, 110, 0, TAU); x.stroke(); linea(x, 'rgba(255,255,255,0.85)', 8, [[800, 690], [800, 900]]);
            arbol(x, 130, 620, 1.5, '#4caf6d', '#6cc788'); arbol(x, 1480, 620, 1.5, '#4caf6d', '#6cc788');
        }},
        laboratorio: {n: 'Laboratorio', g: 'Colegio', p(x, t) {
            caja(x, '#e6f4f7', 0, 0, W, 640); for (let k = 0; k < 20; k++) for (let j = 0; j < 8; j++) { x.strokeStyle = 'rgba(100,150,170,0.14)'; x.lineWidth = 3; x.strokeRect(k * 82, j * 82, 82, 82); }
            caja(x, '#c9d8de', 0, 790, W, 110);
            caja(x, '#8fb3bf', 90, 130, 460, 20, 4); caja(x, '#8fb3bf', 90, 300, 460, 20, 4);
            [[130, '#f472b6'], [220, '#60a5fa'], [310, '#34d399'], [400, '#fbbf24'], [480, '#a78bfa']].forEach(([a, c]) => { caja(x, 'rgba(255,255,255,0.85)', a, 60, 44, 70, 8); caja(x, c, a + 4, 90, 36, 36, 6); caja(x, '#64748b', a + 8, 50, 28, 12, 3); });
            [[120, '#34d399'], [250, '#f97316'], [390, '#38bdf8']].forEach(([a, c]) => { poli(x, 'rgba(255,255,255,0.9)', [[a + 34, 200], [a + 56, 200], [a + 56, 236], [a + 90, 300], [a, 300], [a + 34, 236]]); poli(x, c, [[a + 24, 262], [a + 66, 262], [a + 84, 296], [a + 6, 296]]); });
            caja(x, '#ffffff', 980, 80, 480, 300, 12); caja(x, '#e2eef2', 980, 80, 480, 40, 12); ['#fca5a5', '#fcd34d', '#86efac', '#93c5fd', '#c4b5fd'].forEach((c, k) => { for (let j = 0; j < 4; j++) for (let i = 0; i < 2; i++) caja(x, c, 1000 + (k * 2 + i) * 44, 136 + j * 56, 38, 48, 4); });
            caja(x, '#ffffff', 0, 620, W, 40); caja(x, '#5fa3b8', 0, 660, W, 140); for (let k = 0; k < 6; k++) { caja(x, '#4a8ea3', 40 + k * 265, 680, 210, 100, 6); caja(x, '#dbeafe', 125 + k * 265, 722, 40, 10, 4); }
            caja(x, 'rgba(255,255,255,0.9)', 1180, 470, 24, 130, 10); caja(x, '#475569', 1120, 600, 160, 20, 6); circ(x, '#e0f2fe', 1192, 470, 62); circ(x, '#a78bfa', 1192, 486, 44);
            for (let k = 0; k < 4; k++) { const u = (((t || 0.4) * 0.5 + k * 0.25) % 1); x.globalAlpha = 0.7 * (1 - u); circ(x, '#c4b5fd', 1180 + k * 9 + Math.sin(u * 9 + k) * 8, 400 - u * 130, 9 - u * 4); } x.globalAlpha = 1;
            caja(x, '#334155', 250, 560, 130, 60, 8); linea(x, '#334155', 22, [[310, 560], [310, 470], [370, 430]]); caja(x, '#64748b', 340, 400, 60, 36, 8);
        }},
        oficina: {n: 'Rectoría u oficina', g: 'Colegio', p(x, t) {
            caja(x, '#e8eef7', 0, 0, W, 680); caja(x, '#dbe4f2', 0, 480, W, 200); caja(x, '#8c6a4f', 0, 680, W, 220); caja(x, '#ffffff', 0, 668, W, 14);
            ventana(x, 150, 120, 420, 300, t);
            [[700, 120], [860, 120], [700, 290], [860, 290]].forEach(([a, b], k) => { caja(x, '#b08968', a, b, 130, 140, 6); caja(x, '#fffdf5', a + 12, b + 12, 106, 116, 3); linea(x, '#cbd5e1', 5, [[a + 28, b + 44], [a + 102, b + 44]]); linea(x, '#cbd5e1', 5, [[a + 28, b + 62], [a + 90, b + 62]]); circ(x, ['#f59e0b', '#3b82f6', '#10b981', '#ef4444'][k], a + 65, b + 100, 12); });
            caja(x, '#7a5a42', 1140, 100, 360, 580, 8); for (let f = 0; f < 4; f++) { caja(x, '#5d4331', 1156, 116 + f * 140, 328, 124); libros(x, 1164, 240 + f * 140, 312, 100, 501 + f * 37); }
            caja(x, '#a47148', 380, 640, 840, 30, 8); caja(x, '#8a5a36', 410, 670, 780, 170, 6); caja(x, '#9c6a43', 440, 694, 220, 120, 4); caja(x, '#9c6a43', 940, 694, 220, 120, 4);
            caja(x, '#334155', 980, 530, 170, 104, 8); caja(x, '#93c5fd', 990, 540, 150, 84, 4); caja(x, '#475569', 1050, 630, 30, 12); caja(x, '#f8fafc', 470, 628, 120, 12, 2); circ(x, '#4caf6d', 90, 610, 60); circ(x, '#6cc788', 120, 570, 46); circ(x, '#4caf6d', 60, 560, 44); poli(x, '#d9673f', [[44, 650], [144, 650], [128, 740], [60, 740]]);
        }},
        escenario: {n: 'Telón y tarima', g: 'Colegio', oscuro: true, p(x, t) {
            cielo(x, '#2b1033', '#551a3c'); const g = x.createRadialGradient(800, 660, 40, 800, 560, 720); g.addColorStop(0, 'rgba(255,236,179,0.75)'); g.addColorStop(1, 'rgba(255,236,179,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
            caja(x, '#a4683a', 0, 720, W, 180); caja(x, '#c98a4e', 0, 720, W, 16); for (let k = 0; k < 11; k++) caja(x, 'rgba(60,20,0,0.18)', k * 160 - 20, 736, 4, 164);
            [[0, 1], [W, -1]].forEach(([b, d]) => { for (let k = 0; k < 7; k++) { const o = Math.sin((t || 0) * 0.9 + k) * 4; x.fillStyle = k % 2 ? '#b91c3c' : '#dc2850'; x.beginPath(); x.moveTo(b + d * k * 46, 0); x.lineTo(b + d * (k + 1) * 46, 0); x.quadraticCurveTo(b + d * ((k + 1) * 46 + 10 + o), 430, b + d * ((k + 1) * 46 - k * 9 + o), 760); x.lineTo(b + d * (k * 46 - k * 8 + o), 760); x.quadraticCurveTo(b + d * (k * 46 + 10 + o), 430, b + d * k * 46, 0); x.fill(); } });
            for (let k = 0; k < 10; k++) { x.fillStyle = k % 2 ? '#b91c3c' : '#dc2850'; x.beginPath(); x.ellipse(80 + k * 160, 20, 92, 92, 0, 0, Math.PI); x.fill(); } caja(x, '#f59e0b', 0, 0, W, 24);
            for (let k = 0; k < 9; k++) { const a = 0.55 + 0.45 * Math.sin((t || 1) * 3 + k); x.globalAlpha = 0.35 + 0.65 * a; circ(x, '#fff3c4', 120 + k * 170, 880, 16); } x.globalAlpha = 1;
        }},
        casa: {n: 'Sala de la casa', g: 'Lugares', p(x, t) {
            caja(x, '#ffe9d6', 0, 0, W, 660); caja(x, '#c98a5a', 0, 660, W, 240); caja(x, '#ffffff', 0, 646, W, 18);
            ventana(x, 610, 110, 380, 300, t); [[560, 1], [1040, -1]].forEach(([a, d]) => poli(x, '#f59e7a', [[a - 30, 80], [a + d * 90, 80], [a + d * 30, 300], [a + d * 50, 450], [a - 30, 450]])); caja(x, '#b45f3c', 520, 70, 560, 16, 8);
            caja(x, '#7c9cd6', 90, 520, 460, 190, 30); caja(x, '#8fadde', 110, 470, 420, 130, 26); caja(x, '#7c9cd6', 60, 560, 70, 170, 24); caja(x, '#7c9cd6', 510, 560, 70, 170, 24); caja(x, '#fbbf24', 170, 520, 90, 90, 14); caja(x, '#f472b6', 390, 520, 90, 90, 14);
            [[170, 180, '#10b981'], [330, 150, '#3b82f6']].forEach(([a, b, c]) => { caja(x, '#8a5630', a, b, 130, 160, 4); caja(x, '#fff7ed', a + 12, b + 12, 106, 136); circ(x, c, a + 65, b + 80, 32); });
            caja(x, '#8a5630', 1130, 540, 400, 150, 8); caja(x, '#1e293b', 1170, 320, 320, 200, 10); caja(x, '#475569', 1182, 332, 296, 176, 6); caja(x, '#a86e42', 1150, 565, 170, 100, 4); caja(x, '#a86e42', 1340, 565, 170, 100, 4);
            x.fillStyle = 'rgba(217,70,90,0.55)'; x.beginPath(); x.ellipse(800, 800, 420, 62, 0, 0, TAU); x.fill(); x.fillStyle = 'rgba(255,255,255,0.35)'; x.beginPath(); x.ellipse(800, 800, 320, 42, 0, 0, TAU); x.fill();
        }},
        calle: {n: 'Calle del barrio', g: 'Lugares', p(x, t) {
            cielo(x, '#8fd3ff', '#eaf8ff', 600); nubes(x, t, [[100, 110, 0.9, 6], [900, 90, 1.1, 8]]);
            [[0, 300, '#f9a66c'], [230, 250, '#7cc4e8'], [460, 330, '#f6d365'], [690, 230, '#e88fa9'], [920, 310, '#8fd19e'], [1150, 260, '#b9a2e8'], [1380, 300, '#f9a66c']].forEach(([a, b, c], k) => {
                caja(x, c, a, b, 226, 640 - b); poli(x, '#a8512f', [[a - 12, b + 6], [a + 113, b - 62], [a + 238, b + 6]]); [[34, 50], [132, 50]].forEach(([p, q]) => { caja(x, '#ffffff', a + p - 6, b + q - 6, 72, 82, 4); caja(x, '#5c7fa8', a + p, b + q, 60, 70, 2); });
                caja(x, ['#7a4a25', '#1f6f4f', '#27527e'][k % 3], a + 80, 500, 68, 140, 6); circ(x, '#fde68a', a + 136, 574, 5); });
            caja(x, '#d5dbe3', 0, 640, W, 70); caja(x, '#b3bcc9', 0, 700, W, 12); caja(x, '#5b6473', 0, 712, W, 188); for (let k = 0; k < 9; k++) caja(x, '#fde68a', k * 200 + 30, 796, 110, 14, 4);
            [[180, 1], [1250, 1]].forEach(([a]) => { linea(x, '#475569', 12, [[a, 660], [a, 300], [a + 60, 270]]); circ(x, '#fff7cc', a + 72, 276, 18); });
        }},
        plaza: {n: 'Plaza del pueblo', g: 'Lugares', p(x, t) {
            cielo(x, '#ffd59e', '#fff3df', 620); circ(x, '#ffb454', 1280, 180, 74); loma(x, '#a9c48a', 430, 44, 260, 1); loma(x, '#8fb573', 490, 30, 180, 3);
            caja(x, '#fffaf0', 560, 300, 480, 340); poli(x, '#c1562f', [[530, 306], [800, 190], [1070, 306]]); [[600, 130], [920, 130]].forEach(([a, b]) => { caja(x, '#fffaf0', a - 20, b, 120, 500); poli(x, '#c1562f', [[a - 36, b + 4], [a + 40, b - 92], [a + 116, b + 4]]); caja(x, '#7a4a25', a + 18, b + 60, 44, 70, 22); linea(x, '#64748b', 6, [[a + 40, b - 92], [a + 40, b - 130]]); linea(x, '#64748b', 6, [[a + 26, b - 116], [a + 54, b - 116]]); });
            caja(x, '#8a5630', 740, 450, 120, 190, 60); circ(x, '#8fd3f5', 800, 366, 40);
            [[60, '#7cc4e8'], [300, '#f6d365'], [1090, '#e88fa9'], [1330, '#8fd19e']].forEach(([a, c]) => { caja(x, c, a, 420, 220, 220); caja(x, '#c1562f', a - 12, 396, 244, 32, 6); caja(x, '#fff', a + 30, 470, 60, 70, 4); caja(x, '#7a4a25', a + 130, 500, 60, 140, 4); });
            caja(x, '#e3cfa8', 0, 636, W, 264); for (let k = 0; k < 14; k++) for (let j = 0; j < 4; j++) { x.strokeStyle = 'rgba(140,100,50,0.18)'; x.lineWidth = 3; x.strokeRect(k * 120 - (j % 2) * 60, 640 + j * 68, 120, 68); }
            arbol(x, 420, 700, 1.3, '#4caf6d', '#6cc788'); arbol(x, 1190, 700, 1.3, '#4caf6d', '#6cc788'); caja(x, '#7a4a25', 90, 740, 230, 16, 4); caja(x, '#475569', 110, 756, 12, 50); caja(x, '#475569', 288, 756, 12, 50);
        }},
        campo: {n: 'Campo y cultivos', g: 'Naturaleza', p(x, t) {
            cielo(x, '#7fd0ff', '#e6f8ff', 560); circ(x, '#ffd54a', 1340, 130, 66); nubes(x, t, [[150, 130, 1, 7], [800, 90, 0.9, 5]]);
            poli(x, '#7fa7c9', [[0, 470], [220, 250], [430, 430], [640, 200], [880, 440], [1120, 260], [1360, 420], [1600, 280], [1600, 620], [0, 620]]); poli(x, '#ffffff', [[640, 200], [590, 258], [630, 270], [660, 250], [700, 264]]);
            loma(x, '#8ccf7e', 470, 40, 300, 0); loma(x, '#6bbf63', 560, 30, 240, 2);
            caja(x, '#fff3d6', 250, 440, 260, 150); poli(x, '#c1562f', [[226, 446], [380, 350], [534, 446]]); caja(x, '#7a4a25', 350, 500, 60, 90, 4); caja(x, '#5c9bd1', 276, 480, 50, 46, 3); caja(x, '#5c9bd1', 440, 480, 50, 46, 3);
            x.fillStyle = '#a56a3a'; x.beginPath(); x.moveTo(0, 690); x.quadraticCurveTo(800, 620, W, 690); x.lineTo(W, H); x.lineTo(0, H); x.fill();
            for (let j = 0; j < 4; j++) for (let k = 0; k < 15; k++) { const a = k * 116 + (j % 2) * 58, b = 720 + j * 54, k2 = 0.6 + j * 0.16; linea(x, '#3f8f3a', 6 * k2, [[a, b], [a + Math.sin((t || 0) * 1.6 + k) * 4, b - 44 * k2]]); circ(x, '#5fbf58', a - 12 * k2, b - 30 * k2, 13 * k2); circ(x, '#4caf50', a + 12 * k2, b - 36 * k2, 13 * k2); }
            arbol(x, 1420, 620, 1.7, '#3f9f5c', '#62bb7c'); arbol(x, 90, 600, 1.2, '#3f9f5c', '#62bb7c');
        }},
        montanas: {n: 'Montañas', g: 'Naturaleza', p(x, t) {
            cielo(x, '#ffcf9f', '#ffeedd'); circ(x, '#ff9e5e', 1160, 300, 92); nubes(x, t, [[120, 150, 1, 5], [700, 210, 0.7, 4]]);
            poli(x, '#b9a6c9', [[0, 560], [260, 300], [480, 500], [760, 220], [1040, 520], [1300, 320], [1600, 540], [1600, 900], [0, 900]]); poli(x, '#fff', [[760, 220], [700, 284], [744, 300], [776, 276], [824, 290]]); poli(x, '#fff', [[260, 300], [212, 348], [254, 362], [306, 342]]);
            loma(x, '#7b8fb5', 560, 60, 230, 1.5); loma(x, '#4f7a8c', 660, 46, 190, 0.4); loma(x, '#335c67', 770, 30, 160, 2.2);
            for (let k = 0; k < 12; k++) { const a = 60 + k * 140, b = 800 + Math.sin(k * 2.1) * 22, z = 1 + (k % 3) * 0.25; poli(x, '#24474f', [[a, b - 120 * z], [a - 36 * z, b], [a + 36 * z, b]]); caja(x, '#3b2a1a', a - 5, b, 10, 24); }
        }},
        selva: {n: 'Selva', g: 'Naturaleza', p(x, t) {
            cielo(x, '#c8f2cf', '#77c99a'); for (let k = 0; k < 5; k++) { x.globalAlpha = 0.18; poli(x, '#ffffff', [[200 + k * 300, 0], [280 + k * 300, 0], [120 + k * 300, 900], [-20 + k * 300, 900]]); } x.globalAlpha = 1;
            [[120, '#4d9a66'], [420, '#57a872'], [1040, '#4d9a66'], [1400, '#57a872']].forEach(([a, c]) => { caja(x, '#6b4a2f', a, 0, 54, 780, 10); circ(x, c, a + 20, 40, 170); circ(x, c, a + 150, 80, 110); });
            loma(x, '#3f8f5b', 640, 34, 180, 0); loma(x, '#2f7a4b', 740, 26, 140, 2);
            for (let k = 0; k < 10; k++) { const a = k * 180 - 30, m = Math.sin((t || 0) * 1.1 + k) * 8; for (let j = -3; j <= 3; j++) { x.strokeStyle = j % 2 ? '#1f6b3d' : '#2e8b57'; x.lineWidth = 22; x.lineCap = 'round'; x.beginPath(); x.moveTo(a, 920); x.quadraticCurveTo(a + j * 36, 800, a + j * 62 + m, 800 + Math.abs(j) * 22); x.stroke(); } }
            [[300, 700, '#f472b6'], [760, 760, '#fb923c'], [1240, 710, '#f43f5e'], [1480, 780, '#fbbf24']].forEach(([a, b, c]) => { for (let n = 0; n < 5; n++) circ(x, c, a + Math.cos(n * TAU / 5) * 16, b + Math.sin(n * TAU / 5) * 16, 13); circ(x, '#fde68a', a, b, 10); });
        }},
        playa: {n: 'Playa', g: 'Naturaleza', p(x, t) {
            cielo(x, '#5cc4ff', '#dff6ff', 470); circ(x, '#ffe066', 330, 140, 70); nubes(x, t, [[500, 110, 0.9, 6], [1200, 150, 1.1, 7]]); caja(x, '#1c9ad6', 0, 430, W, 300);
            [['#2fb0e6', 500, 0], ['#58c8ee', 570, 1.4], ['#a6e6f7', 636, 2.6]].forEach(([c, b, f]) => { x.fillStyle = c; x.beginPath(); x.moveTo(0, H); for (let a = 0; a <= W; a += 20) x.lineTo(a, b + Math.sin(a / 90 + f + (t || 0) * 1.1) * 9); x.lineTo(W, H); x.fill(); });
            x.fillStyle = '#ffffff'; x.beginPath(); x.moveTo(0, H); for (let a = 0; a <= W; a += 20) x.lineTo(a, 690 + Math.sin(a / 120 + (t || 0) * 0.9) * 12); x.lineTo(W, H); x.fill();
            x.fillStyle = '#f7dfa3'; x.beginPath(); x.moveTo(0, H); for (let a = 0; a <= W; a += 20) x.lineTo(a, 712 + Math.sin(a / 120 + (t || 0) * 0.9) * 10); x.lineTo(W, H); x.fill();
            palma(x, 1390, 800, 1.5, t); palma(x, 130, 780, 1.15, t ? t + 2 : t); poli(x, '#ffffff', [[820, 400], [820, 300], [890, 396]]); poli(x, '#c1562f', [[760, 408], [910, 408], [884, 440], [786, 440]]);
            poli(x, '#ef4444', [[1000, 760], [1090, 690], [1180, 760]]); poli(x, '#ffffff', [[1060, 713], [1090, 690], [1120, 713], [1108, 760], [1072, 760]]); linea(x, '#8a5630', 8, [[1090, 700], [1090, 850]]);
        }},
        noche: {n: 'Noche estrellada', g: 'Naturaleza', oscuro: true, p(x, t) {
            cielo(x, '#0b1437', '#31407f'); estrellas(x, t, 110, 4242, 620); circ(x, '#fdf3c8', 1260, 180, 78); circ(x, '#16204d', 1292, 160, 70);
            loma(x, '#1d2a5c', 640, 50, 260, 1); loma(x, '#152048', 730, 36, 190, 2.4); loma(x, '#0c1533', 820, 20, 150, 0.5);
            [[300, 780], [420, 800], [1180, 790]].forEach(([a, b]) => { caja(x, '#0a1129', a, b - 50, 80, 60); poli(x, '#0a1129', [[a - 10, b - 48], [a + 40, b - 92], [a + 90, b - 48]]); caja(x, '#fcd34d', a + 28, b - 34, 22, 22, 2); });
        }},
        espacio: {n: 'Espacio', g: 'Ideas', oscuro: true, p(x, t) {
            cielo(x, '#0a0b2e', '#3a1561'); estrellas(x, t, 150, 9119);
            const g = x.createRadialGradient(360, 300, 10, 360, 300, 420); g.addColorStop(0, 'rgba(99,102,241,0.45)'); g.addColorStop(1, 'rgba(99,102,241,0)'); x.fillStyle = g; x.fillRect(0, 0, W, H);
            circ(x, '#f59e4b', 1300, 230, 110); x.save(); x.beginPath(); x.arc(1300, 230, 110, 0, TAU); x.clip(); caja(x, 'rgba(180,83,9,0.45)', 1180, 190, 240, 22); caja(x, 'rgba(254,215,170,0.55)', 1180, 240, 240, 16); x.restore(); x.strokeStyle = '#fcd9a8'; x.lineWidth = 14; x.beginPath(); x.ellipse(1300, 230, 190, 44, -0.25, 0.25, Math.PI - 0.25); x.stroke();
            circ(x, '#60a5fa', 180, 170, 56); circ(x, '#3b82f6', 200, 186, 26); circ(x, '#f472b6', 1470, 620, 34);
            x.fillStyle = '#8b83b5'; x.beginPath(); x.ellipse(800, 980, 1100, 240, 0, 0, TAU); x.fill(); [[300, 830, 54], [700, 800, 36], [1100, 830, 62], [1400, 860, 40]].forEach(([a, b, r]) => { x.fillStyle = '#766da3'; x.beginPath(); x.ellipse(a, b, r, r * 0.36, 0, 0, TAU); x.fill(); });
        }},
        cielo: {n: 'Cielo con nubes', g: 'Ideas', p(x, t) { cielo(x, '#6cc3ff', '#eefaff'); circ(x, 'rgba(255,255,255,0.35)', 1380, 150, 130); circ(x, '#ffe27a', 1380, 150, 84); nubes(x, t, [[80, 360, 1.4, 9], [620, 200, 1.1, 6], [1180, 320, 1.6, 10], [420, 680, 1.8, 12], [1080, 720, 1.5, 8], [1500, 560, 1.2, 7]]); }},
        rayos: {n: 'Rayos de color', g: 'Ideas', p(x, t) { caja(x, '#ffe7a3', 0, 0, W, H); const g = (t || 0) * 0.05; for (let k = 0; k < 12; k++) { const a = g + k * TAU / 12; poli(x, '#ffd766', [[800, 470], [800 + Math.cos(a) * 1300, 470 + Math.sin(a) * 1300], [800 + Math.cos(a + TAU / 24) * 1300, 470 + Math.sin(a + TAU / 24) * 1300]]); } circ(x, 'rgba(255,255,255,0.55)', 800, 470, 300); }},
        confeti: {n: 'Celebración', g: 'Ideas', p(x, t) { cielo(x, '#eef2ff', '#fdf2f8'); const r = azar(5150), cs = ['#f472b6', '#60a5fa', '#fbbf24', '#34d399', '#a78bfa', '#fb7185']; for (let k = 0; k < 90; k++) { const a = r() * W, b0 = r() * H, v = 30 + r() * 50, g = r() * TAU, c = cs[k % 6], b = (b0 + (t || 0) * v) % (H + 40) - 20; x.save(); x.translate(a + Math.sin((t || 0) + k) * 14, b); x.rotate(g + (t || 0) * (k % 2 ? 1.4 : -1.2)); caja(x, c, -9, -5, 18, 10, 2); x.restore(); } }},
        formas: {n: 'Formas suaves', g: 'Ideas', p(x, t) { cielo(x, '#eff6ff', '#f5f3ff'); const o = Math.sin((t || 0) * 0.5) * 16; x.globalAlpha = 0.55; circ(x, '#bfdbfe', 120, 150 + o, 230); circ(x, '#ddd6fe', 1480, 760 - o, 290); circ(x, '#fbcfe8', 1420, 90 + o, 150); circ(x, '#bbf7d0', 140, 840 - o, 180); x.globalAlpha = 1; }},
        nocturno: {n: 'Azul profundo', g: 'Ideas', oscuro: true, p(x, t) { cielo(x, '#0f2350', '#1d4ed8'); const o = Math.sin((t || 0) * 0.5) * 16; x.globalAlpha = 0.14; circ(x, '#ffffff', 160, 140 + o, 240); circ(x, '#ffffff', 1480, 800 - o, 320); circ(x, '#ffffff', 1330, 120, 90); x.globalAlpha = 1; }},
    };

    window.Escenarios = {
        LISTA: Object.entries(E).map(([clave, e]) => ({clave, nombre: e.n, grupo: e.g, oscuro: !!e.oscuro})),
        esOscuro: k => !!(E[k] && E[k].oscuro),
        pintar(ctx, clave, t) {
            const e = E[clave];
            if (!e) { ctx.fillStyle = '#ffffff'; ctx.fillRect(0, 0, W, H); return; }
            ctx.save();
            ctx.beginPath(); ctx.rect(0, 0, W, H); ctx.clip();
            e.p(ctx, t == null || !isFinite(t) ? 0 : t);
            ctx.restore();
        },
    };
})();
