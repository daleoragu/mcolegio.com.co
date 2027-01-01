/* Motor de Mis presentaciones: dibuja y anima una presentación en un <canvas>.

   El mismo motor sirve al editor (cada escena terminada), al modo presentación, al video MP4 y al PDF, así todo
   sale igual. Tres estilos con el mismo contenido:
     diapositivas: una escena tras otra con transiciones;
     pizarra: una mano dibuja cada elemento y la cámara recorre el tablero;
     lienzo: las escenas viven en un lienzo grande y la cámara vuela de una a otra con zoom.

   Uso:  const m = new MotorPresentacion(canvas, contenido, {urlImagen: id => '...', duracionAudio: {id: seg}});
         await m.cargar();  m.dibujar(t);  m.dibujarEscena(i, ctx, ancho, alto);
*/
(function () {
    'use strict';
    const ANCHO = 1600, ALTO = 900;
    const FAMILIAS = {
        'Nunito': '"Nunito", "Segoe UI", Arial, sans-serif', 'Caveat': '"Caveat", "Comic Sans MS", cursive',
        'Patrick Hand': '"Patrick Hand", "Comic Sans MS", cursive', 'Fredoka': '"Fredoka", "Nunito", Arial, sans-serif',
        'Bebas Neue': '"Bebas Neue", Impact, sans-serif', 'Merriweather': '"Merriweather", Georgia, serif',
        'Kalam': '"Kalam", "Comic Sans MS", cursive', 'Indie Flower': '"Indie Flower", "Comic Sans MS", cursive',
        'Gloria Hallelujah': '"Gloria Hallelujah", "Comic Sans MS", cursive', 'Shadows Into Light': '"Shadows Into Light", "Comic Sans MS", cursive',
        'Amatic SC': '"Amatic SC", "Comic Sans MS", cursive', 'Permanent Marker': '"Permanent Marker", Impact, cursive',
        'Dancing Script': '"Dancing Script", "Brush Script MT", cursive', 'Schoolbell': '"Schoolbell", "Comic Sans MS", cursive',
    };
    const PAPEL = {
        blanco: {fondo: '#ffffff', tinta: null}, cuadricula: {fondo: '#ffffff', tinta: null},
        rayado: {fondo: '#fffdf5', tinta: null}, tablero: {fondo: '#1f3a2e', tinta: '#f1f5f9'},
        oscuro: {fondo: '#111827', tinta: '#f8fafc'}, kraft: {fondo: '#e8d5b0', tinta: '#3b2f22'},
        cuaderno: {fondo: '#fffdf5', tinta: null}, puntos: {fondo: '#ffffff', tinta: null}, milimetrado: {fondo: '#ffffff', tinta: null},
        pizarra_negra: {fondo: '#222629', tinta: '#f5f5f4'}, plano: {fondo: '#1e3a8a', tinta: '#eff6ff'},
        corcho: {fondo: '#c8a165', tinta: '#2b1d0e'},
        color: {fondo: null, tinta: null},
    };

    // Dibuja el patrón del papel entre (x0, y0) y (x1, y1), en coordenadas del mundo; e = escala en pantalla.
    function patronPapel(ctx, tipo, x0, y0, x1, y1, e) {
        const rejilla = (paso, color, grosor, soloH) => {
            if (paso * e < 5) return;
            ctx.beginPath(); ctx.strokeStyle = color; ctx.lineWidth = grosor / e;
            if (!soloH) for (let x = Math.floor(x0 / paso) * paso; x <= x1; x += paso) { ctx.moveTo(x, y0); ctx.lineTo(x, y1); }
            for (let y = Math.floor(y0 / paso) * paso; y <= y1; y += paso) { ctx.moveTo(x0, y); ctx.lineTo(x1, y); }
            ctx.stroke();
        };
        switch (tipo) {
            case 'cuadricula': rejilla(50, 'rgba(100,116,139,0.18)', 1); break;
            case 'rayado': rejilla(50, 'rgba(59,130,246,0.25)', 1, true); break;
            case 'cuaderno': {
                rejilla(50, 'rgba(59,130,246,0.25)', 1, true);
                ctx.beginPath(); ctx.strokeStyle = 'rgba(239,68,68,0.45)'; ctx.lineWidth = 2 / e;
                for (let x = Math.floor(x0 / ANCHO) * ANCHO + 130; x <= x1; x += ANCHO) { ctx.moveTo(x, y0); ctx.lineTo(x, y1); }
                ctx.stroke(); break;
            }
            case 'milimetrado': rejilla(10, 'rgba(234,88,12,0.10)', 1); rejilla(50, 'rgba(234,88,12,0.28)', 1.2); break;
            case 'puntos': {
                const paso = 40; if (paso * e < 7) break;
                ctx.fillStyle = 'rgba(100,116,139,0.45)'; const r = 1.6 / Math.min(1, e);
                for (let x = Math.floor(x0 / paso) * paso; x <= x1; x += paso)
                    for (let y = Math.floor(y0 / paso) * paso; y <= y1; y += paso) ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
                break;
            }
            case 'plano': rejilla(50, 'rgba(255,255,255,0.10)', 1); rejilla(250, 'rgba(255,255,255,0.22)', 1.4); break;
            case 'tablero': case 'pizarra_negra': rejilla(400, 'rgba(255,255,255,0.05)', 1); break;
            case 'corcho': {
                const paso = 24; if (paso * e < 4) break;
                for (let x = Math.floor(x0 / paso) * paso; x <= x1; x += paso)
                    for (let y = Math.floor(y0 / paso) * paso; y <= y1; y += paso) {
                        const h = Math.abs(Math.sin(x * 12.9898 + y * 78.233) * 43758.5453) % 1;
                        ctx.fillStyle = h > 0.5 ? 'rgba(90,55,20,0.28)' : 'rgba(255,240,210,0.25)';
                        ctx.fillRect(x + h * paso, y + ((h * 7) % 1) * paso, 3 + h * 4, 2 + h * 3);
                    }
                break;
            }
        }
    }

    // Números pseudoaleatorios repetibles (el mismo elemento se pinta igual siempre).
    function azar(texto) {
        let x = 7; for (const ch of String(texto)) x = (x * 31 + ch.charCodeAt(0)) % 2147483647;
        x = x || 1;
        return () => (x = (x * 16807) % 2147483647) / 2147483647;
    }

    // Recorte en zigzag: la mano «pinta» el cuadro fila por fila. Devuelve dónde va la punta.
    function recorteZigzag(ctx, x, y, w, h, q, filas) {
        const avance = lim(q, 0, 1) * filas, fila = Math.min(filas - 1, Math.floor(avance)), dentro = avance - fila;
        const alto = h / filas, ida = fila % 2 === 0;
        ctx.beginPath();
        ctx.rect(x, y, w, alto * fila);
        ctx.rect(ida ? x : x + w * (1 - dentro), y + alto * fila, w * dentro, alto);
        ctx.clip();
        return [ida ? x + w * dentro : x + w * (1 - dentro), y + alto * (fila + 0.6)];
    }

    // --- Utilidades ------------------------------------------------------------------------------------------
    const lerp = (a, b, t) => a + (b - a) * t;
    const lim = (x, a, b) => Math.max(a, Math.min(b, x));
    const suave = t => t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;      // ease in-out
    const salir = t => 1 - Math.pow(1 - t, 3);                                         // ease out
    const rebote = t => { const c1 = 1.70158, c3 = c1 + 1; return 1 + c3 * Math.pow(t - 1, 3) + c1 * Math.pow(t - 1, 2); };

    const botar = t => {                                                               // cae y rebota en el piso
        const n = 7.5625, d = 2.75;
        if (t < 1 / d) return n * t * t;
        if (t < 2 / d) return n * (t -= 1.5 / d) * t + 0.75;
        if (t < 2.5 / d) return n * (t -= 2.25 / d) * t + 0.9375;
        return n * (t -= 2.625 / d) * t + 0.984375;
    };

    function familia(nombre, defecto) { return FAMILIAS[nombre] || FAMILIAS[defecto] || FAMILIAS.Nunito; }

    // Manos en imagen (512 × 512): dónde queda la punta de la herramienta en cada una.
    const MANOS_IMAGEN = {'realista-clara-marcador': [76, 82], 'realista-clara-lapicero': [76, 97], 'realista-clara-pincel': [84, 94], 'realista-clara-tiza': [57, 60], 'realista-clara-pluma': [38, 44], 'realista-clara-resaltador': [64, 76], 'realista-clara-lapiz': [84, 94], 'realista-triguena-marcador': [81, 90], 'realista-triguena-lapicero': [87, 123], 'realista-triguena-pincel': [47, 61], 'realista-triguena-tiza': [62, 78], 'realista-triguena-lapiz': [70, 145], 'realista-morena-marcador': [72, 91], 'realista-morena-lapicero': [54, 85], 'realista-morena-pincel': [60, 71], 'realista-morena-tiza': [83, 96], 'realista-morena-lapiz': [92, 125], 'realista-oscura-marcador': [52, 69], 'realista-oscura-lapicero': [79, 123], 'realista-oscura-pincel': [59, 68], 'realista-oscura-tiza': [65, 57], 'realista-oscura-lapiz': [84, 266], 'animada-clara-marcador': [61, 79], 'animada-clara-lapicero': [71, 125], 'animada-triguena-marcador': [57, 77], 'animada-triguena-lapicero': [57, 101], 'animada-morena-marcador': [66, 90], 'animada-morena-lapicero': [71, 135], 'animada-oscura-marcador': [68, 95], 'animada-oscura-lapicero': [56, 126], 'gatico-naranja-marcador': [68, 73], 'gatico-gris-marcador': [81, 86], 'gatico-blanco-marcador': [68, 64], 'gatico-negro-marcador': [58, 59], 'perrito-negro-marcador': [58, 73], 'perrito-cafe-marcador': [53, 51], 'perrito-crema-marcador': [66, 72], 'perrito-manchas-marcador': [63, 52], 'color-azul-marcador': [62, 88], 'color-verde-marcador': [55, 106], 'color-rosado-marcador': [65, 85], 'color-amarillo-marcador': [47, 93], 'color-morado-marcador': [68, 121], 'color-arcoiris-marcador': [66, 115]};
    const BASE = ((document.currentScript && document.currentScript.src) || '').replace(/[^/]*$/, '');
    const urlMano = clave => BASE + 'manos/mano-' + clave + '.webp';
    const urlBanco = clave => BASE + 'banco/' + clave + '.webp';
    const esBanco = clave => typeof clave === 'string' && clave.startsWith('banco-');

    // Personajes que hablan: n = nombre, b = dónde va la boca [x, y, ancho] (fracción del dibujo), l = tono de labios.
    const PERSONAJES = {
        'docente-mujer': {n: 'Docente', b: [0.5, 0.385, 0.108]}, 'docente-hombre': {n: 'Docente (hombre)', b: [0.5, 0.317, 0.095]},
        'rectora': {n: 'Rectora', b: [0.5, 0.36, 0.108], l: 'oscuro'}, 'nina-preescolar': {n: 'Niña de preescolar', b: [0.5, 0.38, 0.121]},
        'nino-preescolar': {n: 'Niño de preescolar', b: [0.5, 0.425, 0.121]}, 'nina-primaria': {n: 'Niña de primaria', b: [0.5, 0.43, 0.121], l: 'oscuro'},
        'nino-primaria': {n: 'Niño de primaria', b: [0.5, 0.39, 0.108]}, 'adolescente-mujer': {n: 'Adolescente', b: [0.5, 0.37, 0.108]},
        'adolescente-hombre': {n: 'Adolescente (hombre)', b: [0.5, 0.365, 0.108]}, 'abuela': {n: 'Abuela', b: [0.5, 0.335, 0.121]},
        'abuelo': {n: 'Abuelo', b: [0.5, 0.385, 0.108], l: 'oscuro'}, 'campesino': {n: 'Caficultor', b: [0.5, 0.325, 0.108]},
        'medica': {n: 'Médica', b: [0.5, 0.325, 0.095]}, 'cientifica': {n: 'Científica', b: [0.5, 0.45, 0.108]},
        'deportista': {n: 'Entrenador', b: [0.5, 0.29, 0.108], l: 'oscuro'}, 'buho-profesor': {n: 'Búho profesor', b: [0.5, 0.4, 0.135]},
        'gata': {n: 'Gata', b: [0.5, 0.515, 0.162]}, 'perro': {n: 'Perro', b: [0.5, 0.36, 0.162]},
        'guacamaya': {n: 'Guacamaya', b: [0.5, 0.51, 0.135]}, 'robot': {n: 'Robot', b: [0.5, 0.43, 0.135]},
        // Comunidad educativa (concurso docente): g = grupo del personaje, e = su expresión.
        'rector-explica': {n: 'Rector', g: 'rector', e: 'Explica', b: [0.5, 0.299, 0.085], l: 'medio'},
        'rector-piensa': {n: 'Rector', g: 'rector', e: 'Piensa', b: [0.491, 0.295, 0.088], l: 'medio'},
        'rector-sorpresa': {n: 'Rector', g: 'rector', e: 'Sorpresa', b: [0.5, 0.299, 0.087], l: 'medio'},
        'rector-preocupa': {n: 'Rector', g: 'rector', e: 'Preocupación', b: [0.5, 0.299, 0.084], l: 'medio'},
        'coordinador-explica': {n: 'Coordinador', g: 'coordinador', e: 'Explica', b: [0.499, 0.321, 0.089]},
        'coordinador-piensa': {n: 'Coordinador', g: 'coordinador', e: 'Piensa', b: [0.491, 0.288, 0.088]},
        'coordinador-sorpresa': {n: 'Coordinador', g: 'coordinador', e: 'Sorpresa', b: [0.5, 0.302, 0.088]},
        'coordinador-preocupa': {n: 'Coordinador', g: 'coordinador', e: 'Preocupación', b: [0.5, 0.301, 0.092]},
        'coordinadora-explica': {n: 'Coordinadora', g: 'coordinadora', e: 'Explica', b: [0.501, 0.303, 0.08]},
        'coordinadora-piensa': {n: 'Coordinadora', g: 'coordinadora', e: 'Piensa', b: [0.509, 0.293, 0.087]},
        'coordinadora-sorpresa': {n: 'Coordinadora', g: 'coordinadora', e: 'Sorpresa', b: [0.501, 0.301, 0.087]},
        'coordinadora-preocupa': {n: 'Coordinadora', g: 'coordinadora', e: 'Preocupación', b: [0.501, 0.304, 0.088]},
        'docente-matematicas-explica': {n: 'Docente de matemáticas', g: 'docente-matematicas', e: 'Explica', b: [0.501, 0.32, 0.074]},
        'docente-matematicas-piensa': {n: 'Docente de matemáticas', g: 'docente-matematicas', e: 'Piensa', b: [0.49, 0.319, 0.088]},
        'docente-matematicas-sorpresa': {n: 'Docente de matemáticas', g: 'docente-matematicas', e: 'Sorpresa', b: [0.502, 0.317, 0.087]},
        'docente-matematicas-preocupa': {n: 'Docente de matemáticas', g: 'docente-matematicas', e: 'Preocupación', b: [0.502, 0.32, 0.072]},
        'orientadora-explica': {n: 'Orientadora', g: 'orientadora', e: 'Explica', b: [0.499, 0.407, 0.076], l: 'oscuro'},
        'orientadora-piensa': {n: 'Orientadora', g: 'orientadora', e: 'Piensa', b: [0.489, 0.403, 0.084], l: 'oscuro'},
        'orientadora-sorpresa': {n: 'Orientadora', g: 'orientadora', e: 'Sorpresa', b: [0.499, 0.407, 0.084], l: 'oscuro'},
        'orientadora-preocupa': {n: 'Orientadora', g: 'orientadora', e: 'Preocupación', b: [0.499, 0.407, 0.077], l: 'oscuro'},
        'docente-rural-explica': {n: 'Docente rural', g: 'docente-rural', e: 'Explica', b: [0.5, 0.332, 0.106], l: 'medio'},
        'docente-rural-piensa': {n: 'Docente rural', g: 'docente-rural', e: 'Piensa', b: [0.489, 0.321, 0.102], l: 'medio'},
        'docente-rural-sorpresa': {n: 'Docente rural', g: 'docente-rural', e: 'Sorpresa', b: [0.5, 0.33, 0.102], l: 'medio'},
        'docente-rural-preocupa': {n: 'Docente rural', g: 'docente-rural', e: 'Preocupación', b: [0.5, 0.332, 0.106], l: 'medio'},
        'secretaria-explica': {n: 'Secretaria académica', g: 'secretaria', e: 'Explica', b: [0.5, 0.299, 0.08]},
        'secretaria-piensa': {n: 'Secretaria académica', g: 'secretaria', e: 'Piensa', b: [0.489, 0.295, 0.086]},
        'secretaria-sorpresa': {n: 'Secretaria académica', g: 'secretaria', e: 'Sorpresa', b: [0.5, 0.3, 0.082]},
        'secretaria-preocupa': {n: 'Secretaria académica', g: 'secretaria', e: 'Preocupación', b: [0.5, 0.299, 0.08]},
        'padre-explica': {n: 'Padre de familia', g: 'padre', e: 'Explica', b: [0.49, 0.36, 0.1], l: 'medio'},
        'padre-piensa': {n: 'Padre de familia', g: 'padre', e: 'Piensa', b: [0.499, 0.339, 0.102], l: 'medio'},
        'padre-sorpresa': {n: 'Padre de familia', g: 'padre', e: 'Sorpresa', b: [0.491, 0.352, 0.102], l: 'medio'},
        'padre-preocupa': {n: 'Padre de familia', g: 'padre', e: 'Preocupación', b: [0.49, 0.352, 0.102], l: 'medio'},
        'madre-explica': {n: 'Madre de familia', g: 'madre', e: 'Explica', b: [0.5, 0.349, 0.098]},
        'madre-piensa': {n: 'Madre de familia', g: 'madre', e: 'Piensa', b: [0.487, 0.342, 0.104]},
        'madre-sorpresa': {n: 'Madre de familia', g: 'madre', e: 'Sorpresa', b: [0.5, 0.348, 0.104]},
        'madre-preocupa': {n: 'Madre de familia', g: 'madre', e: 'Preocupación', b: [0.499, 0.35, 0.103]},
        'estudiante-mujer-explica': {n: 'Estudiante (mujer)', g: 'estudiante-mujer', e: 'Explica', b: [0.5, 0.355, 0.089]},
        'estudiante-mujer-piensa': {n: 'Estudiante (mujer)', g: 'estudiante-mujer', e: 'Piensa', b: [0.508, 0.333, 0.098]},
        'estudiante-mujer-sorpresa': {n: 'Estudiante (mujer)', g: 'estudiante-mujer', e: 'Sorpresa', b: [0.5, 0.341, 0.098]},
        'estudiante-mujer-preocupa': {n: 'Estudiante (mujer)', g: 'estudiante-mujer', e: 'Preocupación', b: [0.5, 0.342, 0.091]},
        'estudiante-hombre-explica': {n: 'Estudiante (hombre)', g: 'estudiante-hombre', e: 'Explica', b: [0.495, 0.29, 0.076]},
        'estudiante-hombre-piensa': {n: 'Estudiante (hombre)', g: 'estudiante-hombre', e: 'Piensa', b: [0.495, 0.29, 0.076]},
        'estudiante-hombre-sorpresa': {n: 'Estudiante (hombre)', g: 'estudiante-hombre', e: 'Sorpresa', b: [0.495, 0.29, 0.076]},
        'estudiante-hombre-preocupa': {n: 'Estudiante (hombre)', g: 'estudiante-hombre', e: 'Preocupación', b: [0.495, 0.29, 0.076]},
        'estudiante-silla-explica': {n: 'Estudiante en silla de ruedas', g: 'estudiante-silla', e: 'Explica', b: [0.499, 0.323, 0.094]},
        'estudiante-silla-piensa': {n: 'Estudiante en silla de ruedas', g: 'estudiante-silla', e: 'Piensa', b: [0.512, 0.324, 0.094]},
        'estudiante-silla-sorpresa': {n: 'Estudiante en silla de ruedas', g: 'estudiante-silla', e: 'Sorpresa', b: [0.499, 0.323, 0.094]},
        'estudiante-silla-preocupa': {n: 'Estudiante en silla de ruedas', g: 'estudiante-silla', e: 'Preocupación', b: [0.499, 0.323, 0.094]},
        'personera-explica': {n: 'Personera estudiantil', g: 'personera', e: 'Explica', b: [0.501, 0.31, 0.089]},
        'personera-piensa': {n: 'Personera estudiantil', g: 'personera', e: 'Piensa', b: [0.511, 0.302, 0.09]},
        'personera-sorpresa': {n: 'Personera estudiantil', g: 'personera', e: 'Sorpresa', b: [0.501, 0.308, 0.09]},
        'personera-preocupa': {n: 'Personera estudiantil', g: 'personera', e: 'Preocupación', b: [0.501, 0.309, 0.085]},
    };
    const VISEMAS = ['reposo', 'mbp', 'a', 'e', 'i', 'o', 'u', 'fv', 'l', 'sonrisa'];
    const TONOS_LABIOS = {medio: '#e2c2ae', oscuro: '#b48a74'};
    const urlPersonaje = clave => BASE + 'personajes/personaje-' + clave + '.webp';
    const urlBoca = (estilo, v) => BASE + 'bocas/boca-' + estilo + '-' + v + '.webp';
    const LETRAS_POR_SEG = 13;          // ritmo de habla cuando no hay voz grabada
    const duracionHabla = el => {
        const t = (el.habla || '').trim();
        return t ? t.length / LETRAS_POR_SEG + 0.4 : 0;
    };
    // Qué forma toma la boca con cada letra (español).
    function visemaDe(ch) {
        const c = (ch || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
        if (!c || /[\s.,;:!?¡¿()"'«»\-]/.test(c)) return 'reposo';
        if ('aeiou'.includes(c)) return c;
        if (c === 'y') return 'i';
        if ('mbp'.includes(c)) return 'mbp';
        if ('fv'.includes(c)) return 'fv';
        if ('lntdr'.includes(c)) return 'l';
        if ('szcx'.includes(c)) return 'i';
        return 'e';
    }

    // Mano que dibuja (dibujos propios). La punta de la herramienta está en (8, 8) de un cuadro de 300 × 300 y la
    // herramienta va en diagonal hacia la mano.
    const PIELES = {clara: ['#f3c9a8', '#b77b57'], triguena: ['#d9a066', '#8a5a2b'], morena: ['#a86b3c', '#5f3517'], oscura: ['#6b4226', '#2e1a0e']};
    // Cuerpo en diagonal: un rectángulo de ancho a, desde la distancia d0 hasta d1 (medidas sobre la diagonal).
    function barra(d0, d1, a, relleno, borde, extra) {
        const k = Math.SQRT1_2, p = (d, s) => [8 + d * k - s * k, 8 + d * k + s * k].map(n => n.toFixed(1)).join(' ');
        return `<path d="M${p(d0, -a / 2)} L${p(d1, -a / 2)} L${p(d1, a / 2)} L${p(d0, a / 2)} Z" fill="${relleno}" stroke="${borde}" stroke-width="3" stroke-linejoin="round"${extra || ''}/>`;
    }
    function punta(d1, a, relleno, borde) {           // cono desde la punta (0) hasta d1 con ancho a
        const k = Math.SQRT1_2, p = (d, s) => [8 + d * k - s * k, 8 + d * k + s * k].map(n => n.toFixed(1)).join(' ');
        return `<path d="M${p(0, 0)} L${p(d1, -a / 2)} L${p(d1, a / 2)} Z" fill="${relleno}" stroke="${borde}" stroke-width="2.5" stroke-linejoin="round"/>`;
    }
    function linea(d0, d1, s, color, ancho) {
        const k = Math.SQRT1_2, p = d => [8 + d * k - s * k, 8 + d * k + s * k].map(n => n.toFixed(1)).join(' ');
        return `<path d="M${p(d0)} L${p(d1)}" stroke="${color}" stroke-width="${ancho || 3}" stroke-linecap="round"/>`;
    }
    const HERRAMIENTAS = {
        marcador: () => punta(18, 16, '#111827', '#111827') + barra(16, 175, 28, '#2563eb', '#1e3a8a') + barra(150, 175, 30, '#1e3a8a', '#1e3a8a'),
        lapicero: () => punta(10, 6, '#94a3b8', '#475569') + punta(24, 12, '#cbd5e1', '#475569').replace('M8.0 8.0', 'M15.1 15.1') +
            barra(22, 190, 13, '#1d4ed8', '#1e3a8a') + barra(100, 150, 14, '#1e40af', '#172554') + linea(110, 175, 9, '#cbd5e1', 3) + barra(190, 204, 8, '#e2e8f0', '#64748b'),
        boligrafo: () => punta(10, 5, '#334155', '#334155') + punta(26, 13, '#f8fafc', '#94a3b8').replace('M8.0 8.0', 'M15.1 15.1') +
            barra(24, 196, 15, 'rgba(226,232,240,.75)', '#94a3b8') + linea(28, 190, 0, '#2563eb', 3) + barra(186, 200, 15, '#2563eb', '#1e3a8a'),
        pluma: () => `<path d="M8 8 L40 22 Q34 34 22 40 Z" fill="#d4a017" stroke="#92400e" stroke-width="2.5" stroke-linejoin="round"/><path d="M8 8 L26 26" stroke="#92400e" stroke-width="2"/>` +
            barra(30, 200, 20, '#111827', '#000') + barra(60, 72, 21, '#d4a017', '#92400e') + barra(188, 200, 20, '#d4a017', '#92400e'),
        resaltador: () => `<path d="M2 14 L14 2 L34 22 L22 34 Z" fill="#facc15" stroke="#a16207" stroke-width="2.5"/>` + barra(24, 185, 34, '#fde047', '#ca8a04') + barra(150, 185, 36, '#eab308', '#a16207'),
        tiza: () => barra(0, 150, 20, '#f8fafc', '#94a3b8'),
        pincel: () => `<path d="M8 8 C14 20 26 30 40 30 L30 40 C30 26 20 14 8 8 Z" fill="#1f2937"/>` + barra(30, 48, 14, '#94a3b8', '#475569') + barra(46, 205, 11, '#b45309', '#78350f'),
        crayon: () => punta(22, 20, '#dc2626', '#991b1b') + barra(20, 165, 22, '#dc2626', '#991b1b') + barra(44, 150, 23, '#fde68a', '#b45309') + linea(52, 142, 0, '#b45309', 2),
    };
    function svgMano(tipo, tono) {
        const [piel, bordePiel] = PIELES[tono] || PIELES.clara;
        const mano = '<g transform="translate(22 22)"><path d="M88 92 C96 74 120 70 134 84 L170 112 C190 100 222 104 240 124 L300 190 L300 300 L190 300 ' +
            'C170 270 150 250 128 236 C108 222 100 206 108 190 C92 180 86 164 96 150 C84 140 82 124 94 114 C86 108 84 100 88 92 Z" ' +
            `fill="${piel}" stroke="${bordePiel}" stroke-width="4" stroke-linejoin="round"/>` +
            `<path d="M100 118 C116 122 130 134 140 148 M98 154 C114 158 128 168 136 180 M110 192 C122 196 132 204 138 214 M134 86 C150 98 160 112 156 128" fill="none" stroke="${bordePiel}" stroke-width="4" stroke-linecap="round"/></g>`;
        const lapiz = '<path d="M8 8 L32 16 L16 32 Z" fill="#f5d0a9" stroke="#92400e" stroke-width="3"/><path d="M8 8 L16 11 L11 16 Z" fill="#111"/>' +
            '<path d="M32 16 L210 194 L194 210 L16 32 Z" fill="#facc15" stroke="#a16207" stroke-width="3"/><path d="M210 194 L232 216 L216 232 L194 210 Z" fill="#f472b6" stroke="#9d174d" stroke-width="3"/>';
        const cuerpo = tipo === 'lapiz' ? lapiz : (HERRAMIENTAS[tipo] || HERRAMIENTAS.marcador)() + mano;
        return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(
            `<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="0 0 300 300">${cuerpo}</svg>`);
    }

    // Manos para colocar y arrastrar objetos (sin lápiz), vistas desde arriba. La punta de los dedos queda en (40, 40)
    // y el brazo sale hacia abajo a la derecha. Se dibujan con los dedos hacia arriba y se giran 45°.
    const POSES_MANO = {abierta: 'Mano abierta, palma abajo (arrastra)', agarra: 'Agarra con la mano (objetos grandes)', pinza: 'Pinza con dos dedos (objetos pequeños)',
                        senala: 'Señala con el dedo', toca: 'Toca con el dedo', borra: 'Con borrador'};
    // Manos en foto para colocar objetos (512 × 512, fondo transparente): dónde tocan el objeto, por pose y tono.
    // «soltando» es la misma mano abierta al soltar: se usa sola cuando la mano se retira después de arrastrar.
    const POSES_FOTO = {'abierta-clara': [107, 92], 'abierta-morena': [137, 98], 'abierta-oscura': [117, 104], 'abierta-triguena': [133, 112], 'agarra-clara': [105, 92], 'agarra-morena': [158, 88], 'agarra-oscura': [139, 89], 'agarra-triguena': [114, 126], 'borra-clara': [124, 99], 'borra-morena': [100, 134], 'borra-oscura': [91, 102], 'borra-triguena': [119, 96], 'pinza-clara': [152, 95], 'pinza-morena': [103, 99], 'pinza-oscura': [83, 141], 'pinza-triguena': [118, 119], 'senala-clara': [93, 89], 'senala-morena': [120, 103], 'senala-oscura': [81, 100], 'senala-triguena': [104, 91], 'soltando-clara': [163, 97], 'soltando-morena': [96, 72], 'soltando-oscura': [100, 108], 'soltando-triguena': [128, 88], 'toca-clara': [83, 88], 'toca-morena': [115, 92], 'toca-oscura': [119, 103], 'toca-triguena': [85, 85]};
    const urlPose = (pose, tono) => BASE + 'manos/pose-' + pose + '-' + tono + '.webp';
    const SVG_POSES = ['abierta', 'pinza', 'senala'];      // dibujadas en código (respaldo si no carga la foto)
    function svgPose(pose, tono) {
        const [piel, borde] = PIELES[tono] || PIELES.clara, una = 'rgba(255,255,255,.55)';
        const dedo = (x, y, w, l, giro) => `<g transform="translate(${x} ${y}) rotate(${giro || 0})"><rect x="${-w / 2}" y="0" width="${w}" height="${l}" rx="${w / 2}" fill="${piel}" stroke="${borde}" stroke-width="3.5"/>` +
            `<rect x="${-w / 2 + 4}" y="4" width="${w - 8}" height="${Math.min(14, w * 0.7)}" rx="${(w - 8) / 2}" fill="${una}" stroke="${borde}" stroke-width="1.5" stroke-opacity=".5"/>` +
            `<path d="M${-w / 2 + 4} ${l * 0.42} q${w / 2 - 4} 4 ${w - 8} 0 M${-w / 2 + 4} ${l * 0.7} q${w / 2 - 4} 4 ${w - 8} 0" fill="none" stroke="${borde}" stroke-width="2" stroke-opacity=".55" stroke-linecap="round"/></g>`;
        const manga = `<path d="M-46 168 L54 168 L60 330 L-52 330 Z" fill="#3b5bdb" stroke="#1e3a8a" stroke-width="4" stroke-linejoin="round"/><path d="M-48 168 L56 168 L57 186 L-49 186 Z" fill="#4c6ef5" stroke="#1e3a8a" stroke-width="3"/>`;
        const muneca = `<path d="M-38 120 L46 120 L50 172 L-42 172 Z" fill="${piel}" stroke="${borde}" stroke-width="3.5" stroke-linejoin="round"/>`;
        let cuerpo = '';
        const palma = (y0) => `<path d="M-50 ${y0 + 8} C-50 ${y0 - 6} 54 ${y0 - 8} 58 ${y0 + 10} L60 132 C58 152 -44 152 -48 132 Z" fill="${piel}" stroke="${borde}" stroke-width="3.5" stroke-linejoin="round"/>`;
        const pulgar = (x, y, giro, l) => `<g transform="translate(${x} ${y}) rotate(${giro})"><rect x="-12.5" y="${-l}" width="25" height="${l + 6}" rx="12.5" fill="${piel}" stroke="${borde}" stroke-width="3.5"/><rect x="-7" y="${-l + 4}" width="14" height="15" rx="7" fill="${una}"/></g>`;
        if (pose === 'abierta') {
            // Palma hacia abajo: se ven el dorso, los nudillos y las uñas; los dedos estirados, apoyados sobre el objeto.
            cuerpo = manga + muneca + pulgar(-46, 104, -38, 70) +
                dedo(-33, 14, 21, 86, 7) + dedo(-9, 0, 23, 96) + dedo(15, 6, 22, 90, -4) + dedo(37, 26, 19, 72, -11) +
                palma(70) +
                `<path d="M-38 80 q6 -6 13 0 M-15 76 q6 -6 13 0 M9 77 q6 -6 13 0 M31 84 q5 -5 11 0" fill="none" stroke="${borde}" stroke-width="2.5" stroke-linecap="round" stroke-opacity=".55"/>` +
                `<path d="M-20 112 q14 8 34 2" fill="none" stroke="${borde}" stroke-width="2" stroke-opacity=".35" stroke-linecap="round"/>`;
        } else if (pose === 'pinza') {
            // Pulgar e índice se juntan en la punta y sostienen el objeto; los otros dedos van doblados.
            cuerpo = manga + muneca + palma(66) +
                dedo(-4, 2, 21, 66, -13) + pulgar(-40, 100, 20, 96) +
                `<path d="M14 62 q11 -13 21 -1 q9 -11 19 1 q6 -6 10 6 L62 96 L12 96 Z" fill="${piel}" stroke="${borde}" stroke-width="3.5" stroke-linejoin="round"/>` +
                `<path d="M35 62 v22 M54 63 v20" stroke="${borde}" stroke-width="2" stroke-opacity=".5" stroke-linecap="round"/>`;
        } else {
            // Puño con el índice estirado que empuja el objeto; el pulgar va recogido sobre los dedos.
            cuerpo = manga + muneca + palma(66) + dedo(0, 0, 22, 84) +
                `<path d="M12 64 q11 -13 21 -1 q9 -11 19 1 q6 -6 10 6 L62 100 L10 100 Z" fill="${piel}" stroke="${borde}" stroke-width="3.5" stroke-linejoin="round"/>` +
                `<path d="M33 64 v24 M52 65 v22" stroke="${borde}" stroke-width="2" stroke-opacity=".5" stroke-linecap="round"/>` +
                `<path d="M-44 118 C-30 96 2 92 30 100" fill="none" stroke="${borde}" stroke-width="3.5" stroke-linecap="round"/>`;
        }
        return 'data:image/svg+xml;charset=utf-8,' + encodeURIComponent(
            `<svg xmlns="http://www.w3.org/2000/svg" width="300" height="300" viewBox="0 0 300 300"><g transform="translate(40 40) rotate(-45)">${cuerpo}</g></svg>`);
    }

    // Puntos de un trazo SVG (para que la mano lo recorra). Se mide con un <path> escondido.
    let svgMedidor = null;
    const cacheTrazos = {};
    function muestrear(d) {
        if (cacheTrazos[d]) return cacheTrazos[d];
        if (!svgMedidor) {
            svgMedidor = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
            svgMedidor.setAttribute('width', '0'); svgMedidor.setAttribute('height', '0');
            svgMedidor.style.position = 'absolute'; svgMedidor.style.left = '-9999px';
            document.body.appendChild(svgMedidor);
        }
        const p = document.createElementNS('http://www.w3.org/2000/svg', 'path');
        p.setAttribute('d', d);
        svgMedidor.appendChild(p);
        const largo = p.getTotalLength();
        const n = Math.max(8, Math.ceil(largo / 1.5));
        const puntos = [];
        for (let k = 0; k <= n; k++) { const q = p.getPointAtLength(largo * k / n); puntos.push([q.x, q.y]); }
        svgMedidor.removeChild(p);
        return (cacheTrazos[d] = puntos);
    }
    function largoDe(puntos) {
        let L = 0;
        for (let k = 1; k < puntos.length; k++) L += Math.hypot(puntos[k][0] - puntos[k - 1][0], puntos[k][1] - puntos[k - 1][1]);
        return L;
    }

    // Trazos de las formas, en coordenadas del elemento (0..w, 0..h).
    function trazosForma(el) {
        const w = el.w, h = el.h, out = [];
        const arco = (cx, cy, rx, ry, a0, a1, n) => Array.from({length: n + 1}, (_, k) => {
            const a = a0 + (a1 - a0) * k / n; return [cx + rx * Math.cos(a), cy + ry * Math.sin(a)];
        });
        switch (el.forma) {
            case 'elipse': out.push(arco(w / 2, h / 2, w / 2, h / 2, -Math.PI / 2, 1.5 * Math.PI, 96)); break;
            case 'redondeado': case 'globo': {
                const alto = el.forma === 'globo' ? h * 0.78 : h, r = Math.min(w, alto) * 0.2, p = [];
                p.push(...arco(w - r, r, r, r, -Math.PI / 2, 0, 10));
                p.push(...arco(w - r, alto - r, r, r, 0, Math.PI / 2, 10));
                if (el.forma === 'globo') p.push([w * 0.42, alto], [w * 0.22, h], [w * 0.28, alto]);
                p.push(...arco(r, alto - r, r, r, Math.PI / 2, Math.PI, 10));
                p.push(...arco(r, r, r, r, Math.PI, 1.5 * Math.PI, 10));
                p.push([w - r, 0]);
                out.push(p); break;
            }
            case 'triangulo': out.push([[w / 2, 0], [w, h], [0, h], [w / 2, 0]]); break;
            case 'estrella': {
                const p = [];
                for (let k = 0; k <= 10; k++) {
                    const a = -Math.PI / 2 + Math.PI * k / 5, r = k % 2 ? 0.4 : 1;
                    p.push([w / 2 + w / 2 * r * Math.cos(a), h / 2 + h / 2 * r * Math.sin(a)]);
                }
                out.push(p); break;
            }
            case 'linea': out.push([[0, h / 2], [w, h / 2]]); break;
            case 'flecha': {
                const cab = Math.min(h * 0.9, w * 0.35);
                out.push([[0, h / 2], [w, h / 2]]);
                out.push([[w - cab, h / 2 - cab * 0.6], [w, h / 2], [w - cab, h / 2 + cab * 0.6]]);
                break;
            }
            default: out.push([[0, 0], [w, 0], [w, h], [0, h], [0, 0]]);
        }
        return out;
    }

    // Líneas de un texto que caben en el ancho del elemento.
    function partirLineas(ctx, texto, ancho) {
        const lineas = [];
        String(texto || '').split('\n').forEach(parrafo => {
            const palabras = parrafo.split(/([^\S\u00a0\u202f]+)/);      // el espacio no separable no parte la línea
            let actual = '';
            palabras.forEach(p => {
                const prueba = actual + p;
                if (actual && ctx.measureText(prueba.trimEnd()).width > ancho && p.trim()) {
                    lineas.push(actual.trimEnd()); actual = p.trimStart();
                } else actual = prueba;
            });
            lineas.push(actual.trimEnd());
        });
        return lineas;
    }

    // --- Escritura por el contorno de las letras ------------------------------------------------------------
    // Adelgaza la tinta hasta dejar el «esqueleto» de cada letra (Zhang-Suen): por ahí pasa la punta del lápiz.
    function adelgazar(b, W, H) {
        const quitar = [];
        for (let vuelta = 0, cambio = true; cambio && vuelta < 60; vuelta++) {
            cambio = false;
            for (let paso = 0; paso < 2; paso++) {
                quitar.length = 0;
                for (let y = 1; y < H - 1; y++) for (let x = 1; x < W - 1; x++) {
                    const i = y * W + x;
                    if (!b[i]) continue;
                    const p2 = b[i - W], p3 = b[i - W + 1], p4 = b[i + 1], p5 = b[i + W + 1], p6 = b[i + W], p7 = b[i + W - 1], p8 = b[i - 1], p9 = b[i - W - 1];
                    const n = p2 + p3 + p4 + p5 + p6 + p7 + p8 + p9;
                    if (n < 2 || n > 6) continue;
                    const t = (!p2 && p3) + (!p3 && p4) + (!p4 && p5) + (!p5 && p6) + (!p6 && p7) + (!p7 && p8) + (!p8 && p9) + (!p9 && p2);
                    if (t !== 1) continue;
                    if (paso === 0 ? (p2 && p4 && p6) || (p4 && p6 && p8) : (p2 && p4 && p8) || (p2 && p6 && p8)) continue;
                    quitar.push(i);
                }
                if (quitar.length) { cambio = true; for (const i of quitar) b[i] = 0; }
            }
        }
    }

    // Recorre el esqueleto de UNA letra como lo haría una mano. El esqueleto se vuelve un grafo (puntas, cruces y
    // tramos), se podan las «espinitas» que deja el adelgazado en las esquinas y se juntan los tramos partidos, así
    // cada letra sale en pocos trazos largos. Se empieza por donde se empieza a escribir (arriba a la izquierda, o
    // según INICIO_LETRA) y en cada cruce se sigue derecho. Las partes pequeñas (puntos, tildes) van al final.
    // Inicio del primer trazo de las letras que no empiezan arriba a la izquierda: [x, y] en la caja de la letra
    // (0..1) y la dirección de salida. Las letras con tilde usan la de su letra base.
    const INICIO_LETRA = {
        a: [0.85, 0.2, -1, 0], d: [0.7, 0.42, -1, 0], g: [0.85, 0.06, -1, 0], q: [0.85, 0.06, -1, 0], o: [0.55, 0, -1, 0],
        c: [0.95, 0.12, -1, -0.3], e: [0.05, 0.55, 1, 0], f: [0.95, 0.05, -1, 0], s: [0.95, 0.1, -1, 0],
        O: [0.55, 0, -1, 0], Q: [0.55, 0, -1, 0], C: [0.95, 0.12, -1, -0.3], G: [0.95, 0.12, -1, -0.3], S: [0.95, 0.1, -1, 0],
        0: [0.55, 0, -1, 0], 6: [0.85, 0.02, -1, 0.4], 8: [0.62, 0.03, -1, 0], 9: [0.85, 0.15, -1, 0], 2: [0.05, 0.22, 0.3, -1],
        3: [0.1, 0.08, 1, 0], '@': [0.7, 0.35, -1, 0],
    };
    function vecinosEsq(sk, W, j) {       // vecinos sin las diagonales que ya se alcanzan por un lado (escalones)
        const out = [], ar = sk[j - W], ab = sk[j + W], iz = sk[j - 1], de = sk[j + 1];
        if (ar) out.push(j - W); if (ab) out.push(j + W); if (iz) out.push(j - 1); if (de) out.push(j + 1);
        if (sk[j - W - 1] && !ar && !iz) out.push(j - W - 1);
        if (sk[j - W + 1] && !ar && !de) out.push(j - W + 1);
        if (sk[j + W - 1] && !ab && !iz) out.push(j + W - 1);
        if (sk[j + W + 1] && !ab && !de) out.push(j + W + 1);
        return out;
    }
    function trazosLetra(sk, W, H, grueso, ch) {
        const n = W * H, vec = new Map(), nodo = new Int32Array(n).fill(-1), nodos = [], tramos = [];
        for (let j = 0; j < n; j++) if (sk[j]) vec.set(j, vecinosEsq(sk, W, j));
        if (!vec.size) return [];
        const P = j => [j % W, (j / W) | 0];
        // Nodos: puntas (1 vecino), puntos sueltos (0) y cruces (3 o más, los pegados forman un solo cruce).
        for (const [j, v] of vec) {
            if (v.length === 2 || nodo[j] >= 0) continue;
            const id = nodos.length, px = [j];
            nodo[j] = id;
            if (v.length >= 3) for (let k = 0; k < px.length; k++) for (const w of vec.get(px[k])) if (nodo[w] < 0 && vec.get(w).length >= 3) { nodo[w] = id; px.push(w); }
            nodos.push({px});
        }
        // Tramos entre nodos.
        const visto = new Uint8Array(n), pares = new Set();
        nodos.forEach((N, id) => N.px.forEach(q => vec.get(q).forEach(v => {
            if (nodo[v] === id) return;
            if (nodo[v] >= 0) {
                const k = Math.min(q, v) + ':' + Math.max(q, v);
                if (!pares.has(k)) { pares.add(k); tramos.push({a: id, b: nodo[v], px: [q, v]}); }
                return;
            }
            if (visto[v]) return;
            const px = [q, v]; visto[v] = 1;
            let ant = q, act = v, fin = -1;
            for (;;) {
                const sig = vec.get(act).find(w => w !== ant && !(w === q && px.length < 3));
                if (sig === undefined) break;
                if (nodo[sig] >= 0) { px.push(sig); fin = nodo[sig]; break; }
                if (visto[sig]) break;
                visto[sig] = 1; px.push(sig); ant = act; act = sig;
            }
            if (fin < 0) { const id2 = nodos.length; nodos.push({px: [act]}); nodo[act] = id2; fin = id2; }
            tramos.push({a: id, b: fin, px});
        })));
        // Lazos sin cruces ni puntas (la o, el cero): un nodo en su punto más alto.
        for (const [j, v] of vec) {
            if (v.length !== 2 || visto[j] || nodo[j] >= 0) continue;
            const ciclo = [j]; visto[j] = 1;
            let ant = -1, act = j;
            for (;;) {
                const sig = vec.get(act).find(w => w !== ant && !visto[w]);
                if (sig === undefined) break;
                visto[sig] = 1; ciclo.push(sig); ant = act; act = sig;
            }
            let k0 = 0; ciclo.forEach((q, k) => { if (q < ciclo[k0]) k0 = k; });
            const px = ciclo.slice(k0).concat(ciclo.slice(0, k0));
            const id = nodos.length; nodos.push({px: [px[0]]}); nodo[px[0]] = id;
            tramos.push({a: id, b: id, px: px.concat([px[0]])});
        }
        nodos.forEach((N, id) => { if (N.px.length === 1 && vec.get(N.px[0]).length === 0) tramos.push({a: id, b: id, px: [N.px[0]]}); });
        const vivos = () => tramos.filter(t => !t.muerto);
        const gradoDe = () => { const g = new Int32Array(nodos.length); vivos().forEach(t => { g[t.a]++; g[t.b]++; }); return g; };
        // Se podan las espinitas (tramos cortos de un cruce a una punta) y se unen los tramos que quedan partidos.
        const corto = Math.max(2.5, grueso * 0.95);
        for (let vuelta = 0; vuelta < 3; vuelta++) {
            let g = gradoDe(), cambio = false;
            vivos().forEach(t => {
                if (t.a === t.b || t.px.length > corto) return;
                if ((g[t.a] === 1 && g[t.b] >= 3) || (g[t.b] === 1 && g[t.a] >= 3)) { t.muerto = true; g[t.a]--; g[t.b]--; cambio = true; }
            });
            g = gradoDe();
            nodos.forEach((N, id) => {
                if (g[id] !== 2) return;
                const [t1, t2] = vivos().filter(t => t.a === id || t.b === id);
                if (!t1 || !t2 || t1 === t2 || t1.a === t1.b || t2.a === t2.b) return;
                const p1 = t1.b === id ? t1.px : t1.px.slice().reverse(), p2 = t2.a === id ? t2.px : t2.px.slice().reverse();
                const o1 = t1.b === id ? t1.a : t1.b, o2 = t2.a === id ? t2.b : t2.a;
                t1.muerto = t2.muerto = true;
                tramos.push({a: o1, b: o2, px: p1.concat(p2.slice(1))});
                g[id] = 0; cambio = true;
            });
            if (!cambio) break;
        }
        const ts = vivos();
        if (!ts.length) return nodos.length ? [[P(nodos[0].px[0])]] : [];
        // Partes de la letra (componentes): las grandes de izquierda a derecha; los puntos y las tildes al final.
        const parte = new Int32Array(nodos.length).fill(-1), partes = [];
        ts.forEach(t => {
            if (parte[t.a] >= 0 && parte[t.b] >= 0 && parte[t.a] !== parte[t.b]) {
                const a = parte[t.a], b = parte[t.b];
                for (let k = 0; k < parte.length; k++) if (parte[k] === b) parte[k] = a;
                partes[b] = null;
            }
            const id = parte[t.a] >= 0 ? parte[t.a] : parte[t.b] >= 0 ? parte[t.b] : partes.push({}) - 1;
            parte[t.a] = parte[t.b] = id;
        });
        const grupos = [];
        partes.forEach((x, id) => {
            if (!x) return;
            const tt = ts.filter(t => parte[t.a] === id);
            if (!tt.length) return;
            let x0 = W, y0 = H, x1 = 0, y1 = 0;
            tt.forEach(t => t.px.forEach(j => { const [x, y] = P(j); if (x < x0) x0 = x; if (x > x1) x1 = x; if (y < y0) y0 = y; if (y > y1) y1 = y; }));
            grupos.push({tt, x0, y0, x1, y1, largo: tt.reduce((n, t) => n + t.px.length, 0)});
        });
        // Puntos, tildes y virgulillas: las partes mucho más pequeñas que el cuerpo de la letra.
        const mayor = Math.max(...grupos.map(c => c.largo));
        grupos.forEach(c => { c.marca = grupos.length > 1 && c.largo < mayor * 0.45; });
        grupos.sort((a, b) => (a.marca - b.marca) || (Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0) > 0.5 * Math.min(a.x1 - a.x0, b.x1 - b.x0) ? a.y0 - b.y0 : a.x0 - b.x0));
        const dirDe = (px, alFinal) => {
            const k = Math.min(px.length - 1, 5);
            const [ax, ay] = P(alFinal ? px[px.length - 1 - k] : px[0]), [bx, by] = P(alFinal ? px[px.length - 1] : px[k]);
            const d = Math.hypot(bx - ax, by - ay) || 1;
            return [(bx - ax) / d, (by - ay) / d];
        };
        const areaDe = px => { let s = 0; for (let k = 1; k < px.length; k++) { const [x0, y0] = P(px[k - 1]), [x1, y1] = P(px[k]); s += x0 * y1 - x1 * y0; } return s; };
        const plantilla = INICIO_LETRA[ch] || INICIO_LETRA[(ch || '').normalize('NFD')[0]];
        const salida = [];
        let pluma = null;
        grupos.forEach((c, ig) => {
            const anchoC = Math.max(1, c.x1 - c.x0), altoC = Math.max(1, c.y1 - c.y0);
            const libres = id => c.tt.filter(t => !t.usado && (t.a === id || t.b === id));
            // Primer trazo con plantilla: se parte el tramo en el punto más cercano al inicio de la letra.
            let inicio = -1, dirIni = null;
            if (ig === 0 && plantilla) {
                const tx = c.x0 + plantilla[0] * anchoC, ty = c.y0 + plantilla[1] * altoC;
                let mejor = null;
                c.tt.forEach(t => t.px.forEach((j, k) => { const [x, y] = P(j), d = Math.hypot(x - tx, y - ty); if (!mejor || d < mejor.d) mejor = {t, k, d}; }));
                if (mejor) {
                    const {t, k} = mejor;
                    if (k <= 2) inicio = t.a; else if (k >= t.px.length - 3) inicio = t.b;
                    else {
                        const id = nodos.length; nodos.push({px: [t.px[k]]});
                        t.muerto = true; c.tt.splice(c.tt.indexOf(t), 1);
                        const t1 = {a: t.a, b: id, px: t.px.slice(0, k + 1)}, t2 = {a: id, b: t.b, px: t.px.slice(k)};
                        c.tt.push(t1, t2); inicio = id;
                    }
                    dirIni = [plantilla[2], plantilla[3]];
                }
            }
            for (let vuelta = 0; vuelta < 200; vuelta++) {
                if (inicio < 0) {
                    // El siguiente trazo: arriba a la izquierda primero, mejor desde una punta, y no lejos del lápiz.
                    const g = new Map();
                    c.tt.forEach(t => { if (!t.usado) { g.set(t.a, (g.get(t.a) || 0) + 1); g.set(t.b, (g.get(t.b) || 0) + 1); } });
                    let mejor = Infinity;
                    for (const [id, gr] of g) {
                        const [x, y] = P(nodos[id].px[0]);
                        const s = (x - c.x0) / altoC + 1.6 * (y - c.y0) / altoC + (gr === 1 ? 0 : gr % 2 ? 0.5 : 0.8)
                            + (pluma ? 0.25 * Math.hypot(x - pluma[0], y - pluma[1]) / altoC : 0);
                        if (s < mejor) { mejor = s; inicio = id; }
                    }
                    if (inicio < 0) break;
                }
                const trazo = [];
                let act = inicio, dir = dirIni || [0.25, 0.97];
                inicio = -1; dirIni = null;
                for (let paso = 0; paso < 400; paso++) {
                    // Entre los tramos libres de este nodo, el que sigue más derecho (los lazos, en el sentido de la escritura).
                    let elegido = null, mejor = -Infinity;
                    libres(act).forEach(t => {
                        const opciones = t.a === t.b ? [t.px, t.px.slice().reverse()] : [t.a === act ? t.px : t.px.slice().reverse()];
                        opciones.forEach(px => {
                            const d = dirDe(px, false);
                            let q = d[0] * dir[0] + d[1] * dir[1];
                            if (t.a === t.b) q += areaDe(px) < 0 ? 0.3 : 0;      // lazos contra el reloj, como se escribe la o
                            if (q > mejor) { mejor = q; elegido = {t, px}; }
                        });
                    });
                    if (!elegido) break;
                    const {t, px} = elegido;
                    t.usado = true;
                    (trazo.length ? px.slice(1) : px).forEach(j => trazo.push(P(j)));
                    act = t.a === act ? t.b : t.a;
                    dir = dirDe(px, true);
                }
                if (trazo.length) { salida.push(trazo); pluma = trazo[trazo.length - 1]; }
                if (!c.tt.some(t => !t.usado)) break;
            }
        });
        return salida;
    }

    // Suaviza y aligera un trazo de píxeles.
    function suavizarTrazo(t) {
        if (t.length < 3) return t;
        const r = t.map((p, i) => {
            const a = t[Math.max(0, i - 2)], b = t[Math.min(t.length - 1, i + 2)];
            return i === 0 || i === t.length - 1 ? p : [(a[0] + 2 * p[0] + b[0]) / 4, (a[1] + 2 * p[1] + b[1]) / 4];
        });
        return r.filter((p, i) => i % 2 === 0 || i === r.length - 1);
    }

    // Boceto de una imagen (bordes en gris) para que la mano la «dibuje» antes de colorearla.
    function bocetoDe(img) {
        const lado = 360, k = Math.min(1, lado / Math.max(img.naturalWidth, img.naturalHeight));
        const w = Math.max(2, Math.round(img.naturalWidth * k)), h = Math.max(2, Math.round(img.naturalHeight * k));
        const c = document.createElement('canvas'); c.width = w; c.height = h;
        const x = c.getContext('2d', {willReadFrequently: true});
        x.drawImage(img, 0, 0, w, h);
        let datos;
        try { datos = x.getImageData(0, 0, w, h); } catch (e) { return null; }
        const g = new Float32Array(w * h), a = datos.data;
        for (let i = 0; i < w * h; i++) g[i] = a[4 * i + 3] < 20 ? 255 : (0.3 * a[4 * i] + 0.59 * a[4 * i + 1] + 0.11 * a[4 * i + 2]);
        const salida = x.createImageData(w, h), s = salida.data;
        for (let yy = 1; yy < h - 1; yy++) for (let xx = 1; xx < w - 1; xx++) {
            const i = yy * w + xx;
            const gx = -g[i - w - 1] - 2 * g[i - 1] - g[i + w - 1] + g[i - w + 1] + 2 * g[i + 1] + g[i + w + 1];
            const gy = -g[i - w - 1] - 2 * g[i - w] - g[i - w + 1] + g[i + w - 1] + 2 * g[i + w] + g[i + w + 1];
            const m = Math.min(255, Math.hypot(gx, gy) * 0.9);
            if (m > 45) { s[4 * i] = s[4 * i + 1] = s[4 * i + 2] = 40; s[4 * i + 3] = m; }
        }
        x.putImageData(salida, 0, 0);
        return c;
    }

    class MotorPresentacion {
        constructor(canvas, contenido, opciones) {
            this.canvas = canvas;
            this.ctx = canvas ? canvas.getContext('2d') : null;
            this.op = Object.assign({urlImagen: id => '', duracionAudio: {}, mostrarMano: true}, opciones || {});
            this.imagenes = {}; this.bocetos = {}; this.manos = {}; this.bancoImg = {}; this.tintes = {}; this.guiones = {};
            this.extras = {}; this.envolventes = {};
            this.creado = Date.now();
            // Cuando termina de cargar una letra, los «guiones» hechos con la letra de reemplazo ya no sirven: se rehacen.
            if (typeof document !== 'undefined' && document.fonts && document.fonts.addEventListener) {
                document.fonts.addEventListener('loadingdone', () => { this.guiones = {}; if (this.op.alCargar) this.op.alCargar(); });
            }
            this.poner(contenido);
        }

        poner(contenido) {
            this.c = contenido || {escenas: []};
            this.c.tema = this.c.tema || {};
            this.c.escenas = this.c.escenas || [];
            this.estilo = this.c.estilo || 'diapositivas';
            // Pizarra «página por página»: cada escena en su hoja, como diapositivas, pero con la mano.
            this.porPaginas = ['diapositivas', 'escenaplay'].includes(this.estilo) || (this.estilo === 'pizarra' && this.c.pizarra_modo === 'paginas');
            this.armarLinea();
        }

        // Cómo se presenta una escena: la forma de toda la presentación o, en la mixta, la que escogió cada escena.
        formaDe(s) { return this.forma_fija || (this.estilo === 'mixta' ? (s && s.forma) || 'diapositivas' : this.estilo); }

        // Fuentes, imágenes y la mano, antes de dibujar.
        async cargar() {
            const fuentes = new Set([this.c.tema.fuente || 'Nunito', this.c.tema.fuente_titulo || 'Caveat']);
            this.c.escenas.forEach(s => s.elementos.forEach(el => { if (el.fuente) fuentes.add(el.fuente); }));
            if (document.fonts) {
                await Promise.all([...fuentes].flatMap(f => [`400 40px "${f}"`, `700 40px "${f}"`].map(
                    q => document.fonts.load(q).catch(() => null))));
            }
            const ids = new Set();
            this.c.escenas.forEach(s => s.elementos.forEach(el => { if (el.tipo === 'imagen' && el.imagen) ids.add(el.imagen); }));
            await Promise.all([...ids].map(id => this.imagen(id)));
            const banco = new Set();
            this.c.escenas.forEach(s => s.elementos.forEach(el => { if (el.tipo === 'icono' && esBanco(el.icono)) banco.add(el.icono); }));
            await Promise.all([...banco].map(k => this.banco(k)));
            const pers = new Set(), bocas = new Set(), voces = new Set();
            this.c.escenas.forEach(s => s.elementos.forEach(el => {
                if (el.tipo !== 'personaje' || !PERSONAJES[el.personaje]) return;
                pers.add(el.personaje); bocas.add(el.boca === 'ilustrada' ? 'ilustrada' : 'caricatura');
                (el.enfasis || []).forEach(x => { if (x.efecto === 'pose' && PERSONAJES[x.personaje]) pers.add(x.personaje); });
                if (el.voz) voces.add(el.voz); else if (s.voz && el.voz_escena !== false) voces.add(s.voz);
            }));
            await Promise.all([...pers].map(k => this.cargarImg('p:' + k, urlPersonaje(k))).concat(
                [...bocas].flatMap(e => VISEMAS.map(v => this.cargarImg('b:' + e + ':' + v, urlBoca(e, v)))),
                [...voces].map(id => this.envolvente(id))));
            await this.mano();
            this.armarLinea();
        }

        cargarImg(clave, url) {
            this.extras = this.extras || {};
            if (clave in this.extras) return Promise.resolve(this.extras[clave]);
            return new Promise(res => {
                const img = new Image();
                img.onload = () => { this.extras[clave] = img; res(img); };
                img.onerror = () => { this.extras[clave] = null; res(null); };
                img.src = url;
            });
        }

        // Volumen de la voz cada 25 ms (0..1): con él la boca se abre cuando suena y se cierra en los silencios.
        async envolvente(id) {
            this.envolventes = this.envolventes || {};
            if (id in this.envolventes || !this.op.urlAudio) return;
            this.envolventes[id] = null;
            const Ctx = window.OfflineAudioContext || window.webkitOfflineAudioContext;
            if (!Ctx || !window.fetch) return;
            try {
                const r = await fetch(this.op.urlAudio(id), {credentials: 'same-origin'});
                if (!r.ok) return;
                const buf = await r.arrayBuffer();
                const audio = await new Promise((ok, mal) => {
                    const p = new Ctx(1, 44100, 44100).decodeAudioData(buf, ok, mal);
                    if (p && p.then) p.then(ok, mal);
                });
                const d = audio.getChannelData(0), paso = Math.max(1, Math.round(audio.sampleRate * 0.025));
                const env = new Float32Array(Math.ceil(d.length / paso));
                for (let k = 0; k < env.length; k++) {
                    let suma = 0, n = 0;
                    for (let j = k * paso; j < Math.min(d.length, (k + 1) * paso); j++) { suma += d[j] * d[j]; n++; }
                    env[k] = Math.sqrt(suma / Math.max(1, n));
                }
                const orden = Array.from(env).sort((a, b) => a - b), tope = orden[Math.floor(orden.length * 0.95)] || 1;
                for (let k = 0; k < env.length; k++) env[k] = Math.min(1, env[k] / (tope || 1));
                this.envolventes[id] = {env, dur: audio.duration};
            } catch (e) { /* sin voz analizada: la boca sigue el texto */ }
        }

        imagen(id) {
            if (this.imagenes[id]) return Promise.resolve(this.imagenes[id]);
            return new Promise(res => {
                const img = new Image();
                img.onload = () => { this.imagenes[id] = img; res(img); };
                img.onerror = () => res(null);
                img.src = this.op.urlImagen(id);
            });
        }

        // Un dibujo del banco: la imagen y, por cada fila, desde dónde hasta dónde hay tinta (para que la mano no
        // pase por el vacío).
        banco(clave) {
            if (this.bancoImg[clave]) return Promise.resolve(this.bancoImg[clave]);
            return new Promise(res => {
                const img = new Image();
                img.onload = () => {
                    const n = 128, cv = document.createElement('canvas'); cv.width = cv.height = n;
                    const x = cv.getContext('2d', {willReadFrequently: true}); x.drawImage(img, 0, 0, n, n);
                    let a = null; try { a = x.getImageData(0, 0, n, n).data; } catch (e) { /* sin datos: barrido completo */ }
                    const filas = [], FILAS = 12, alto = n / FILAS;
                    for (let f = 0; f < FILAS; f++) {
                        let x0 = n, x1 = -1;
                        if (a) for (let yy = Math.floor(f * alto); yy < Math.floor((f + 1) * alto); yy++)
                            for (let xx = 0; xx < n; xx++) if (a[4 * (yy * n + xx) + 3] > 40) { if (xx < x0) x0 = xx; if (xx > x1) x1 = xx; }
                        if (!a) { x0 = 0; x1 = n - 1; }
                        if (x1 >= x0) filas.push({y0: f / FILAS, y1: (f + 1) / FILAS, x0: Math.max(0, x0 - 2) / n, x1: Math.min(n, x1 + 3) / n});
                    }
                    this.bancoImg[clave] = {img, filas};
                    res(this.bancoImg[clave]);
                    if (this.op.alCargar) this.op.alCargar();
                };
                img.onerror = () => res(null);
                img.src = urlBanco(clave);
            });
        }

        tinte(clave, color) {
            const k = clave + color;
            if (this.tintes[k]) return this.tintes[k];
            const b = this.bancoImg[clave], cv = document.createElement('canvas');
            cv.width = b.img.naturalWidth; cv.height = b.img.naturalHeight;
            const x = cv.getContext('2d');
            x.fillStyle = color; x.fillRect(0, 0, cv.width, cv.height);
            x.globalCompositeOperation = 'destination-in'; x.drawImage(b.img, 0, 0);
            return (this.tintes[k] = cv);
        }

        pintarBanco(ctx, s, el, p) {
            const b = this.bancoImg[el.icono];
            if (!b) { this.banco(el.icono); return null; }
            const k = Math.min(el.w, el.h), dx = (el.w - k) / 2, dy = (el.h - k) / 2;
            const info = (window.BANCO_PRESENTACION || {})[el.icono] || {};
            if (info.c) return this.pintarBancoColor(ctx, s, el, p, b, k, dx, dy);
            const cv = this.tinte(el.icono, el.color || this.colorTexto(s));
            if (p >= 1) { ctx.drawImage(cv, dx, dy, k, k); return null; }
            // La mano repasa la tinta fila por fila, de ida y vuelta.
            return this.barridoFilas(ctx, b, k, dx, dy, p / 0.95, () => ctx.drawImage(cv, dx, dy, k, k));
        }

        // Revela por filas (solo por donde hay dibujo) lo que pinte «dibujar»; q es el avance (0..1).
        barridoFilas(ctx, b, k, dx, dy, q, dibujar) {
            const largos = b.filas.map(f => f.x1 - f.x0), total = largos.reduce((m, v) => m + v, 0) || 1;
            let falta = lim(q, 0, 1) * total, punta = null;
            ctx.save();
            ctx.beginPath();
            b.filas.forEach((f, i) => {
                if (falta <= 0) return;
                const parte = Math.min(1, falta / largos[i]), ida = i % 2 === 0;
                const xa = ida ? f.x0 : f.x1 - (f.x1 - f.x0) * parte, ancho = (f.x1 - f.x0) * parte;
                ctx.rect(dx + xa * k, dy + f.y0 * k - 1, ancho * k, (f.y1 - f.y0) * k + 2);
                punta = [dx + (ida ? f.x0 + ancho : f.x1 - ancho) * k, dy + (f.y0 + f.y1) / 2 * k];
                falta -= largos[i];
            });
            ctx.clip();
            dibujar();
            ctx.restore();
            return punta;
        }

        // Dibujo ilustrado a color: la mano hace el boceto y después lo colorea.
        pintarBancoColor(ctx, s, el, p, b, k, dx, dy) {
            const soloTrazo = this.efecto(el) === 'trazo';
            if (!soloTrazo && (p >= 1 || this.efecto(el) === 'ninguno')) { ctx.drawImage(b.img, dx, dy, k, k); return null; }
            if (!(el.icono in this.bocetos)) this.bocetos[el.icono] = bocetoDe(b.img);
            let boceto = this.bocetos[el.icono];
            // El boceto toma el color de la letra del papel (claro sobre tablero o pizarra oscura).
            const tinta = this.colorTexto(s), kb = el.icono + '|boceto|' + tinta;
            if (boceto && !this.tintes[kb]) {
                const cv = document.createElement('canvas'); cv.width = boceto.width; cv.height = boceto.height;
                const x = cv.getContext('2d'); x.drawImage(boceto, 0, 0);
                x.globalCompositeOperation = 'source-in'; x.fillStyle = tinta; x.fillRect(0, 0, cv.width, cv.height);
                this.tintes[kb] = cv;
            }
            if (boceto) boceto = this.tintes[kb];
            if (soloTrazo && p >= 1) { if (boceto) ctx.drawImage(boceto, dx, dy, k, k); return null; }
            const corte = soloTrazo ? 0.95 : 0.5;
            let punta = this.barridoFilas(ctx, b, k, dx, dy, p / corte, () => {
                if (boceto) ctx.drawImage(boceto, dx, dy, k, k); else { ctx.globalAlpha *= 0.35; ctx.drawImage(b.img, dx, dy, k, k); }
            });
            if (!soloTrazo && p > corte) punta = this.barridoFilas(ctx, b, k, dx, dy, (p - corte) / 0.45, () => ctx.drawImage(b.img, dx, dy, k, k));
            return p < 0.95 ? punta : null;
        }

        claveMano() {
            if (this.c.mano_img && MANOS_IMAGEN[this.c.mano_img]) return 'img/' + this.c.mano_img;
            return (this.c.mano || 'marcador') + '/' + (this.c.piel || 'clara');
        }

        mano() {
            const tipo = this.c.mano || 'marcador', clave = this.claveMano();
            if ((tipo === 'ninguna' && !this.c.mano_img) || this.manos[clave]) return Promise.resolve();
            return new Promise(res => {
                const img = new Image();
                img.onload = () => { this.manos[clave] = img; res(); };
                img.onerror = () => res();
                img.src = clave.startsWith('img/') ? urlMano(this.c.mano_img) : svgMano(tipo, this.c.piel);
            });
        }

        // --- Línea de tiempo -----------------------------------------------------------------------------------
        // Los tiempos de una escena, en segundos desde que se ve (anim). Hay dos maneras de armarlos:
        //  · en cadena (lo de siempre): cada elemento empieza cuando termina el anterior, más su espera;
        //  · libre (s.libre): cada elemento tiene su propio comienzo (entrada.t), como en un editor de video.
        // Además, cada elemento puede tener énfasis (moverse, saltar, cambiar de expresión…) y una salida, contados
        // desde que termina de entrar.
        tiemposEscena(s, anim) {
            let fin = anim, prevIni = anim;
            const tiempos = s.elementos.map(el => {
                const en = el.entrada || {};
                if (el.oculto) return {ini: fin, fin, oculto: true};
                const dur = this.efecto(el) === 'ninguno' ? 0 : (en.dur || 1.5);
                const comienzo = s.libre ? anim + (en.t || 0) : (en.junto ? prevIni : fin) + (en.retraso || 0);
                prevIni = comienzo;
                let habla = 0;
                if (el.tipo === 'personaje') {
                    if (el.voz) habla = this.op.duracionAudio[el.voz] || duracionHabla(el);
                    else if (!(s.voz && el.voz_escena !== false)) habla = duracionHabla(el);
                }
                fin = Math.max(fin, comienzo + dur + habla);
                return habla ? {ini: comienzo, fin: comienzo + dur, h0: comienzo + dur, h1: comienzo + dur + habla}
                    : {ini: comienzo, fin: comienzo + dur};
            });
            const voz = s.voz ? (this.op.duracionAudio[s.voz] || 0) : 0;
            // Ajustar a la voz (como VideoScribe): si la narración dura más que la animación, la mano escribe más
            // despacio para terminar casi junto con la voz, en vez de escribir rápido y quedarse esperando. En la
            // línea de tiempo libre mandan los tiempos que puso la persona.
            let f = 1;
            if (voz && !s.libre && this.c.ajustar_voz !== false && fin > anim && !s.elementos.some(el => el.voz)) {
                f = Math.min(3, (voz * 0.9) / (fin - anim));
                if (f > 1.05) {
                    const estirar = x => anim + (x - anim) * f;
                    tiempos.forEach(p => { for (const k of ['ini', 'fin', 'h0', 'h1']) if (p[k] != null) p[k] = estirar(p[k]); });
                    fin = estirar(fin);
                } else f = 1;
            }
            // Énfasis y salida de cada elemento.
            let finTodo = fin;
            s.elementos.forEach((el, j) => {
                const tm = tiempos[j];
                if (tm.oculto) return;
                if (el.enfasis && el.enfasis.length) {
                    tm.enf = el.enfasis.map(x => {
                        const a = tm.fin + (x.tras || 0) * f;
                        return {a, b: a + (x.efecto === 'pose' ? 0 : (x.dur || 0.8)), x};
                    });
                    tm.enf.forEach(e => { finTodo = Math.max(finTodo, e.b); });
                }
                if (el.salida && el.salida.efecto) {
                    tm.s0 = Math.max(tm.fin + (el.salida.tras || 0) * f, tm.h1 || 0);
                    tm.s1 = tm.s0 + (el.salida.efecto === 'corte' ? 0 : el.salida.dur || 0.6);
                    finTodo = Math.max(finTodo, tm.s1);
                }
            });
            const sonidos = (s.sonidos || []).map(x => ({ini: anim + (x.t || 0), fin: anim + (x.t || 0) + (this.op.duracionAudio[x.audio] || x.dur || 1), x}));
            sonidos.forEach(x => { finTodo = Math.max(finTodo, x.fin); });
            const espera = s.espera != null ? s.espera : 2;
            return {tiempos, sonidos, finAnim: finTodo, fin: Math.max(finTodo + espera, anim + voz + 0.3)};
        }

        armarLinea() {
            if (this.estilo === 'mixta') return this.armarMixta();
            const pasos = [], esLienzo = this.estilo === 'lienzo', diap = this.porPaginas;
            // TrazoVivo en tablero infinito: plano secuencia (la cámara nunca se queda quieta y se desliza de una idea
            // a la siguiente) y, al final, una panorámica que se aleja y muestra todo lo escrito.
            const trazo = this.estilo === 'pizarra' && !diap;
            this.secuencia = trazo && this.c.secuencia !== false;
            let t = 0;
            if (esLienzo && this.c.escenas.length) { pasos.push({tipo: 'general', ini: 0, fin: 1.6}); t = 1.6; }
            this.c.escenas.forEach((s, i) => {
                const vuelo = diap ? (s.transicion === 'corte' || i === 0 ? 0 : 0.8) : (i === 0 && !esLienzo ? 0 : 1.6);
                const ini = t, anim = t + vuelo;
                pasos.push(Object.assign({tipo: 'escena', i, ini, anim}, this.tiemposEscena(s, anim)));
                t = pasos[pasos.length - 1].fin;
            });
            if (esLienzo && this.c.escenas.length) { pasos.push({tipo: 'general', ini: t, fin: t + 2.4, final: true}); t += 2.4; }
            if (trazo && this.c.panoramica !== false && this.c.escenas.length > 1) {
                pasos.push({tipo: 'general', ini: t, fin: t + 4.6, final: true, vuelo: 2.8}); t += 4.6;
            }
            this.pasos = pasos;
            this.duracion = t;
        }

        // --- Presentación mixta ------------------------------------------------------------------------------------
        // Cada escena escoge su forma. Las escenas seguidas de la misma forma van en un solo «tramo» (así la cámara de
        // Órbita vuela entre ellas y la mano de TrazoVivo recorre el mismo tablero); entre tramo y tramo hay transición.
        // Cada tramo lo dibuja este mismo motor con su parte del contenido (comparte imágenes, letras y manos).
        armarMixta() {
            const grupo = s => { const f = this.formaDe(s); return f === 'lienzo' ? 'lienzo' : f === 'pizarra' ? 'pizarra' : 'paginas'; };
            const tramos = [], pasos = [];
            this.c.escenas.forEach((s, i) => {
                const g = grupo(s), u = tramos[tramos.length - 1];
                if (u && u.g === g) u.escenas.push(s); else tramos.push({g, i0: i, escenas: [s]});
            });
            let t = 0;
            tramos.forEach((tr, k) => {
                const sub = Object.create(this), tema = this.c.tema, orbita = tr.g === 'lienzo';
                sub.tramo = true;
                sub.forma_fija = tr.g === 'paginas' ? null : tr.g;
                sub.estilo = tr.g === 'paginas' ? 'diapositivas' : tr.g;
                sub.porPaginas = tr.g === 'paginas' || (tr.g === 'pizarra' && this.c.pizarra_modo === 'paginas');
                sub.c = Object.assign({}, this.c, {estilo: sub.estilo, escenas: this.ubicarTramo(tr.escenas, tr.g),
                    tema: orbita && (!tema.papel || tema.papel === 'blanco') ? Object.assign({}, tema, {papel: 'color', fondo: '#eef6ff'}) : tema});
                if (tr.g === 'paginas') sub.formaDe = s => (s && s.forma) || 'diapositivas';
                sub.ultimaMano = null; sub.manoEn = null;
                sub.armarLinea();
                const corte = k === 0 || tr.escenas[0].transicion === 'corte';
                tr.sub = sub; tr.ini = t; tr.off = t + (corte ? 0 : 0.9); tr.fin = tr.off + sub.duracion;
                const d = tr.off;
                sub.pasos.forEach((p, m) => {
                    const q = Object.assign({}, p, {ini: m === 0 ? tr.ini : p.ini + d, fin: p.fin + d});
                    if (p.tipo === 'escena') {
                        Object.assign(q, {i: p.i + tr.i0, anim: p.anim + d, finAnim: p.finAnim + d,
                            tiempos: p.tiempos.map(tm => {
                                const n = Object.assign({}, tm);
                                for (const c of ['ini', 'fin', 'h0', 'h1', 's0', 's1']) if (n[c] != null) n[c] += d;
                                if (n.enf) n.enf = n.enf.map(e => ({a: e.a + d, b: e.b + d, x: e.x}));
                                return n;
                            }),
                            sonidos: p.sonidos.map(x => ({ini: x.ini + d, fin: x.fin + d, x: x.x}))});
                    } else q.ref = p.final ? tr.i0 + tr.escenas.length - 1 : tr.i0;
                    pasos.push(q);
                });
                t = tr.fin;
            });
            this.tramos = tramos; this.pasos = pasos; this.duracion = t; this.secuencia = false;
        }

        // En la mixta las escenas se acomodan solas en el tablero (TrazoVivo) o alrededor de la primera (Órbita).
        ubicarTramo(escenas, g) {
            if (g === 'paginas') return escenas;
            if (g === 'pizarra') return escenas.map((s, k) => Object.assign({}, s, {x: (k % 3) * 1900, y: Math.floor(k / 3) * 1150, escala: 1, giro: 0}));
            const n = escenas.length - 1;
            return escenas.map((s, k) => {
                const fondo = s.fondo || (this.papel().tinta ? '' : '#ffffff');
                if (k === 0) return Object.assign({}, s, {x: 0, y: 0, escala: n ? 2.2 : 1, giro: 0, fondo});
                const a = -Math.PI / 2 + 2 * Math.PI * (k - 1) / n;
                return Object.assign({}, s, {x: 1760 + Math.cos(a) * 3300 - 800, y: 990 + Math.sin(a) * 2350 - 450, escala: 1, giro: [-4, 3, -2, 4][(k - 1) % 4], fondo});
            });
        }

        capaTramo(n, w, h) {
            const r = this.raizCapas = this.raizCapas || [];
            const cv = r[n] = r[n] || document.createElement('canvas');
            if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
            return cv;
        }

        dibujarMixta(t, ctx, w, h) {
            const k = Math.max(0, this.tramos.findIndex(x => t < x.fin)), fin = t >= this.duracion;
            const n = fin ? this.tramos.length - 1 : k, tr = this.tramos[n];
            if (!tr) return;
            if (n === 0 || t >= tr.off) { tr.sub.dibujar(t - tr.off, ctx, w, h); return; }
            const a = this.capaTramo(0, w, h), b = this.capaTramo(1, w, h), previo = this.tramos[n - 1];
            previo.sub.dibujar(previo.sub.duracion, a.getContext('2d'), w, h);
            tr.sub.dibujar(0, b.getContext('2d'), w, h);
            this.transicion(tr.escenas[0].transicion, suave((t - tr.ini) / (tr.off - tr.ini)), ctx, w, h,
                f => { ctx.save(); f(ctx); ctx.drawImage(a, 0, 0); ctx.restore(); },
                f => { ctx.save(); f(ctx); ctx.drawImage(b, 0, 0); ctx.restore(); });
        }

        // Todo lo que suena, con su momento: la voz de cada escena, la voz de cada personaje y los sonidos. Lo usan el
        // visor, el video y la vista previa del editor.
        clipsAudio() {
            const out = [];
            this.pasos.forEach((paso, k) => {
                if (paso.tipo !== 'escena') return;
                const s = this.c.escenas[paso.i];
                if (s.voz) { const d = this.op.duracionAudio[s.voz] || 0; out.push({clave: 'v' + k, audio: s.voz, ini: paso.anim, fin: d ? Math.min(paso.fin, paso.anim + d) : paso.fin, vol: 1, tipo: 'voz'}); }
                s.elementos.forEach((el, j) => {
                    const tm = paso.tiempos[j];
                    if (el.tipo === 'personaje' && el.voz && tm && tm.h0 != null) out.push({clave: 'p' + k + ':' + j, audio: el.voz, ini: tm.h0, fin: tm.h1, vol: 1, tipo: 'voz'});
                });
                (paso.sonidos || []).forEach((q, j) => { out.push({clave: 's' + k + ':' + j, audio: q.x.audio, ini: q.ini, fin: Math.min(q.fin, paso.fin), vol: q.x.volumen == null ? 1 : q.x.volumen, tipo: 'sonido'}); });
            });
            return out;
        }

        efecto(el) {
            const e = (el.entrada || {}).efecto || 'aparecer';
            return e;
        }

        pasoEn(t) {
            for (let k = 0; k < this.pasos.length; k++) if (t < this.pasos[k].fin) return k;
            return this.pasos.length - 1;
        }

        // --- Cámara ---------------------------------------------------------------------------------------------
        camaraEscena(s) {
            const e = s.escala || 1, a = (s.giro || 0) * Math.PI / 180;
            const cx = s.x + (ANCHO / 2 * Math.cos(a) - ALTO / 2 * Math.sin(a)) * e;
            const cy = s.y + (ANCHO / 2 * Math.sin(a) + ALTO / 2 * Math.cos(a)) * e;
            return {cx, cy, ancho: ANCHO * e, giro: s.giro || 0};
        }

        camaraGeneral() {
            let x0 = Infinity, y0 = Infinity, x1 = -Infinity, y1 = -Infinity;
            this.c.escenas.forEach(s => {
                const e = s.escala || 1, a = (s.giro || 0) * Math.PI / 180;
                [[0, 0], [ANCHO, 0], [0, ALTO], [ANCHO, ALTO]].forEach(([px, py]) => {
                    const x = s.x + (px * Math.cos(a) - py * Math.sin(a)) * e, y = s.y + (px * Math.sin(a) + py * Math.cos(a)) * e;
                    x0 = Math.min(x0, x); y0 = Math.min(y0, y); x1 = Math.max(x1, x); y1 = Math.max(y1, y);
                });
            });
            if (!isFinite(x0)) return {cx: ANCHO / 2, cy: ALTO / 2, ancho: ANCHO, giro: 0};
            const ancho = Math.max(x1 - x0, (y1 - y0) * ANCHO / ALTO) * 1.08;
            return {cx: (x0 + x1) / 2, cy: (y0 + y1) / 2, ancho, giro: 0};
        }

        // Plano secuencia: mientras la mano escribe, la cámara se abre apenas y se adelanta un poco hacia la idea
        // siguiente, así nunca queda quieta y el vuelo arranca sin salto (lo escrito no se corta: se abre más de lo que
        // se corre).
        camaraEscenaEn(p, t) {
            const s = this.c.escenas[p.i], base = this.camaraEscena(s);
            if (!this.secuencia || p.fin <= p.anim) return base;
            const q = suave(lim((t - p.anim) / (p.fin - p.anim), 0, 1));
            const sig = this.c.escenas[p.i + 1], nb = sig ? this.camaraEscena(sig) : null;
            const corre = nb ? 0.04 * q : 0;
            return {cx: base.cx + (nb ? (nb.cx - base.cx) * corre : 0), cy: base.cy + (nb ? (nb.cy - base.cy) * corre : 0),
                    ancho: base.ancho * (1 + 0.06 * q), giro: base.giro};
        }

        volar(a, b, t) {
            const q = suave(lim(t, 0, 1));
            const dist = Math.hypot(b.cx - a.cx, b.cy - a.cy);
            const base = Math.max(a.ancho, b.ancho);
            // Se aleja en el camino; en plano secuencia apenas (se desliza por el tablero, como una sola toma).
            const alejar = dist <= base * 0.3 ? 1 : this.secuencia ? 1 + Math.min(0.5, dist / base * 0.25)
                : 1 + Math.min(1.6, dist / base) * 0.55;
            const ancho = Math.exp(lerp(Math.log(a.ancho), Math.log(b.ancho), q)) * (1 + (alejar - 1) * Math.sin(Math.PI * q));
            let dg = ((b.giro - a.giro + 540) % 360) - 180;
            return {cx: lerp(a.cx, b.cx, q), cy: lerp(a.cy, b.cy, q), ancho, giro: a.giro + dg * q};
        }

        // Cámara dentro de la escena: cada elemento puede pedir que la cámara se acerque a él (o a una parte)
        // mientras aparece. Devuelve el cuadro en coordenadas de la escena, o null = la escena completa.
        cuadroFoco(el) {
            const c = el.camara;
            if (!c || !c.modo || c.modo === 'escena') return undefined;
            let x, y, w, h;
            if (c.modo === 'parte') ({x, y, w, h} = c);
            else {
                const m = c.cerca || 1.6;           // 1 = el elemento llena la pantalla; más = más aire alrededor
                w = el.w * m; h = el.h * m; x = el.x + el.w / 2 - w / 2; y = el.y + el.h / 2 - h / 2;
            }
            if (!(w > 0 && h > 0)) return undefined;
            // Mismo formato de la pantalla (16:9): se agranda el lado que falte.
            if (w / h > ANCHO / ALTO) { const nh = w * ALTO / ANCHO; y -= (nh - h) / 2; h = nh; }
            else { const nw = h * ANCHO / ALTO; x -= (nw - w) / 2; w = nw; }
            return {x, y, w, h};
        }

        focosDe(paso) {
            if (paso._focos) return paso._focos;
            const s = this.c.escenas[paso.i], focos = [];
            s.elementos.forEach((el, j) => {
                const r = this.cuadroFoco(el);
                if (r === undefined) return;
                const tm = paso.tiempos[j];
                focos.push({t: Math.max(paso.anim, tm.ini - 0.45), r, vuelve: (el.camara || {}).volver !== false ? tm.fin + 0.9 : null});
            });
            focos.sort((a, b) => a.t - b.t);
            // «Volver a la escena completa» solo si antes no empieza otro acercamiento (el siguiente manda).
            const ev = [];
            focos.forEach((f, n) => {
                ev.push({t: f.t, r: f.r});
                const sig = focos[n + 1];
                if (f.vuelve != null && (!sig || sig.t > f.vuelve)) ev.push({t: f.vuelve, r: null});
            });
            return (paso._focos = ev);
        }

        camaraDeCuadro(s, r) {
            if (!r) return this.camaraEscena(s);
            const e = s.escala || 1, a = (s.giro || 0) * Math.PI / 180, px = r.x + r.w / 2, py = r.y + r.h / 2;
            return {cx: s.x + (px * Math.cos(a) - py * Math.sin(a)) * e, cy: s.y + (px * Math.sin(a) + py * Math.cos(a)) * e,
                    ancho: r.w * e, giro: s.giro || 0};
        }

        // El cuadro de la escena que se ve en el instante t: {r, previo, q} (q = avance del movimiento).
        focoEn(paso, t) {
            const ev = this.focosDe(paso);
            let k = -1;
            for (let n = 0; n < ev.length; n++) if (ev[n].t <= t) k = n;
            if (k < 0) return null;
            const D = 0.9, q = lim((t - ev[k].t) / D, 0, 1);
            return {r: ev[k].r, previo: k > 0 ? ev[k - 1].r : null, q};
        }

        camaraEn(t) {
            const k = this.pasoEn(t), p = this.pasos[k];
            if (!p) return {cx: ANCHO / 2, cy: ALTO / 2, ancho: ANCHO, giro: 0};
            if (p.tipo === 'escena' && t >= p.anim) {
                const f = this.focoEn(p, t), s = this.c.escenas[p.i];
                // Sin acercamiento («escena completa») vale la cámara del plano secuencia, para que no salte.
                const cuadro = r => r ? this.camaraDeCuadro(s, r) : this.camaraEscenaEn(p, t);
                if (f) return f.q >= 1 ? cuadro(f.r) : this.volar(cuadro(f.previo), cuadro(f.r), f.q);
                return this.camaraEscenaEn(p, t);
            }
            const destino = p.tipo === 'general' ? this.camaraGeneral() : this.camaraEscena(this.c.escenas[p.i]);
            const pa = k === 0 ? null : this.pasos[k - 1];
            let anterior = !pa ? null : (pa.tipo === 'general' ? this.camaraGeneral() : this.camaraEscenaEn(pa, pa.fin));
            if (pa && pa.tipo === 'escena') { const f = this.focoEn(pa, pa.fin); if (f && f.r) anterior = this.camaraDeCuadro(this.c.escenas[pa.i], f.r); }
            const vuelo = p.tipo === 'general' ? (p.final ? (p.vuelo || 1.8) : 0) : (p.anim - p.ini);
            if (!anterior || vuelo <= 0 || t >= p.ini + vuelo) return destino;
            return this.volar(anterior, destino, (t - p.ini) / vuelo);
        }

        // --- Dibujo ---------------------------------------------------------------------------------------------
        papel() {
            const tema = this.c.tema, p = PAPEL[tema.papel] || PAPEL.blanco;
            return {fondo: p.fondo || tema.fondo || '#ffffff', tinta: p.tinta, tipo: tema.papel || 'blanco'};
        }

        colorTexto(s) {
            const pa = this.papel();
            if (s && s.escenario && window.Escenarios && Escenarios.esOscuro(s.escenario)) return '#f8fafc';
            if (s && s.escenario && window.Escenarios) return this.c.tema.color || '#1f2937';
            if (s && s.fondo) return this.c.tema.color || '#1f2937';
            return pa.tinta || this.c.tema.color || '#1f2937';
        }

        // Fondo del papel: en pizarra y lienzo el patrón se mueve con la cámara.
        dibujarPapel(ctx, w, h, transformar) {
            const pa = this.papel();
            ctx.save();
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            ctx.fillStyle = pa.fondo; ctx.fillRect(0, 0, w, h);
            ctx.restore();
            if (pa.tipo === 'blanco' || pa.tipo === 'color' || pa.tipo === 'oscuro' || pa.tipo === 'kraft') return;
            ctx.save();
            transformar(ctx);
            const m = ctx.getTransform(), inv = m.inverse();
            const esquinas = [[0, 0], [w, 0], [0, h], [w, h]].map(([x, y]) => [inv.a * x + inv.c * y + inv.e, inv.b * x + inv.d * y + inv.f]);
            const xs = esquinas.map(p => p[0]), ys = esquinas.map(p => p[1]);
            patronPapel(ctx, pa.tipo, Math.min(...xs), Math.min(...ys), Math.max(...xs), Math.max(...ys), Math.hypot(m.a, m.b));
            ctx.restore();
        }

        // El patrón del papel dentro de una escena (diapositivas, miniaturas y PDF).
        patronLocal(ctx) {
            const tipo = this.papel().tipo;
            if (tipo === 'tablero' || tipo === 'pizarra_negra') return;
            ctx.save();
            ctx.beginPath(); ctx.rect(0, 0, ANCHO, ALTO); ctx.clip();
            patronPapel(ctx, tipo, 0, 0, ANCHO, ALTO, 0.67);
            ctx.restore();
        }

        // El fondo de una escena en su hoja: el escenario dibujado (escenarios.js), un color o el papel.
        fondoEscena(ctx, s) {
            if (s.escenario && window.Escenarios) { Escenarios.pintar(ctx, s.escenario, this.tActual); return; }
            ctx.fillStyle = s.fondo || this.papel().fondo; ctx.fillRect(0, 0, ANCHO, ALTO);
            if (!s.fondo) this.patronLocal(ctx);
        }

        // Transformación de la escena s dentro del mundo.
        aplicarEscena(ctx, s) {
            ctx.translate(s.x || 0, s.y || 0);
            ctx.rotate((s.giro || 0) * Math.PI / 180);
            ctx.scale(s.escala || 1, s.escala || 1);
        }

        aplicarCamara(ctx, cam, w, h) {
            const k = w / cam.ancho;
            ctx.translate(w / 2, h / 2);
            ctx.scale(k, k);
            ctx.rotate(-cam.giro * Math.PI / 180);
            ctx.translate(-cam.cx, -cam.cy);
        }

        // Una escena terminada (miniaturas, editor, PDF).
        dibujarEscena(i, ctx, w, h, opciones) {
            ctx = ctx || this.ctx; w = w || this.canvas.width; h = h || this.canvas.height;
            const s = this.c.escenas[i];
            if (!s) return;
            this.tActual = null;            // quieto: los personajes no hablan
            ctx.save();
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            const k = w / ANCHO;
            const ocultar = (opciones && opciones.ocultar) || null, v = opciones && opciones.vista;
            if (!v) {
                ctx.scale(k, k);
                this.fondoEscena(ctx, s);
            } else {
                // Editor con lupa: se ve una parte (o más) de la escena; en la pantalla infinita, también lo de alrededor.
                const pa = this.papel(), e = k * v.z;
                ctx.fillStyle = v.mundo ? pa.fondo : '#94a3b8'; ctx.fillRect(0, 0, w, h);
                ctx.scale(e, e); ctx.translate(-v.ox, -v.oy);
                if (v.mundo) {
                    if (!['blanco', 'color', 'oscuro', 'kraft'].includes(pa.tipo)) patronPapel(ctx, pa.tipo, v.ox, v.oy, v.ox + w / e, v.oy + h / e, e);
                    const g = (s.giro || 0) * Math.PI / 180, es = s.escala || 1;
                    this.c.escenas.forEach((o, j) => {
                        if (j === i) return;
                        ctx.save();
                        ctx.globalAlpha = 0.45;
                        ctx.scale(1 / es, 1 / es); ctx.rotate(-g); ctx.translate(-(s.x || 0), -(s.y || 0));
                        this.aplicarEscena(ctx, o);
                        if (o.fondo) { ctx.fillStyle = o.fondo; ctx.fillRect(0, 0, ANCHO, ALTO); }
                        o.elementos.forEach(el => this.dibujarElemento(ctx, o, el, 1, null));
                        ctx.restore();
                    });
                    if (s.escenario) this.fondoEscena(ctx, s);
                    else if (s.fondo) { ctx.fillStyle = s.fondo; ctx.fillRect(0, 0, ANCHO, ALTO); }
                } else {
                    ctx.save(); ctx.shadowColor = 'rgba(15,23,42,0.35)'; ctx.shadowBlur = 20;
                    ctx.fillStyle = s.fondo || pa.fondo; ctx.fillRect(0, 0, ANCHO, ALTO); ctx.restore();
                    this.fondoEscena(ctx, s);
                }
            }
            // En miniaturas y PDF no se pinta lo que ya se fue cuando entra lo último (si no, quedaría encimado).
            const idos = opciones && opciones.todo ? null : this.idosAlFinal(s);
            s.elementos.forEach(el => { if ((!ocultar || !ocultar.has(el.id)) && (!idos || !idos.has(el.id))) this.dibujarElemento(ctx, s, el, 1, null); });
            if (v) {
                // El marco de lo que se ve al presentar esta escena.
                const e = k * v.z;
                ctx.save(); ctx.setLineDash([12 / e, 8 / e]); ctx.lineWidth = 2 / e; ctx.strokeStyle = 'rgba(124,58,237,0.85)';
                ctx.strokeRect(0, 0, ANCHO, ALTO); ctx.restore();
            }
            ctx.restore();
        }

        idosAlFinal(s) {
            if (!s.elementos.some(el => el.salida && el.salida.efecto)) return null;
            const {tiempos} = this.tiemposEscena(s, 0), ultima = Math.max(...tiempos.map(tm => tm.ini));
            return new Set(s.elementos.filter((el, j) => tiempos[j].s1 != null && tiempos[j].s1 <= ultima + 0.05).map(el => el.id));
        }

        // Un momento de la presentación (modo presentación y video).
        dibujar(t, ctx, w, h) {
            ctx = ctx || this.ctx; w = w || this.canvas.width; h = h || this.canvas.height;
            t = lim(t, 0, this.duracion);
            ctx.save();
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            this.manoEn = null;
            this.tActual = t;
            if (this.estilo === 'mixta') this.dibujarMixta(t, ctx, w, h);
            else if (this.porPaginas) this.dibujarDiapositivas(t, ctx, w, h);
            else this.dibujarMundo(t, ctx, w, h);
            ctx.restore();
            if (!this.tramo) this.avisarHabla(t);
            if (!this.op.mostrarMano) return;
            if (this.manoEn) { this.dibujarMano(ctx, this.manoEn, w, h); this.ultimaMano = {x: this.manoEn.x, y: this.manoEn.y, t, modo: this.manoEn.modo, mano: this.manoEn.mano}; }
            else if (this.natural() && this.ultimaMano && t > this.ultimaMano.t && t - this.ultimaMano.t < 0.45) {
                // Movimiento natural: al terminar, la mano se retira hacia la esquina en vez de desaparecer de golpe.
                const q = suave((t - this.ultimaMano.t) / 0.45);
                this.dibujarMano(ctx, {x: lerp(this.ultimaMano.x, w * 1.05, q), y: lerp(this.ultimaMano.y, h * 1.15, q), modo: this.ultimaMano.modo === 'arrastra' ? 'arrastra' : '', mano: this.ultimaMano.modo === 'arrastra' && ['', 'abierta', 'agarra'].includes(this.ultimaMano.mano || '') ? 'soltando' : this.ultimaMano.mano}, w, h, 1 - q * 0.3);
            }
        }

        natural() { return (this.c.movimiento || 'natural') === 'natural'; }

        // Voz del equipo: avisa una vez cuando un personaje con voz empieza a decir su texto.
        // Si alHablar devuelve false (p. ej. en pausa) no se marca como dicho.
        avisarHabla(t) {
            const f = this.op.alHablar;
            if (!f) return;
            if (!this.dichos || (this.tHabla != null && t < this.tHabla - 0.05)) this.dichos = new Set();
            this.tHabla = t;
            this.pasos.forEach((paso, k) => {
                if (paso.tipo !== 'escena') return;
                const s = this.c.escenas[paso.i];
                if (!s) return;
                s.elementos.forEach((el, j) => {
                    const tm = paso.tiempos[j], texto = (el.habla || '').trim();
                    if (!tm || tm.h0 == null || el.voz || !el.voz_eq || !texto || t < tm.h0 || t >= tm.h1) return;
                    const clave = k + ':' + j;
                    if (this.dichos.has(clave)) return;
                    if (f(el, texto, tm.h1 - t) !== false) this.dichos.add(clave);
                });
            });
        }
        reiniciarHabla() { this.dichos = new Set(); }

        progresoElemento(paso, j, t) {
            const tm = paso.tiempos[j];
            if (tm.oculto) return 0;
            if (this.yaVisible && tm.fin === tm.ini) return 1;      // editor: en Órbita lo que «ya está» se ve siempre
            if (t >= tm.fin) return 1;
            if (t <= tm.ini) return 0;
            const p = (t - tm.ini) / Math.max(0.001, tm.fin - tm.ini);
            // Natural: arranca despacio, toma ritmo y frena al final (como una persona), sin perder el tiempo total.
            return this.natural() ? 0.35 * p + 0.65 * suave(p) : p;
        }

        dibujarDiapositivas(t, ctx, w, h) {
            const k = this.pasoEn(t), p = this.pasos[k];
            const k0 = w / ANCHO;
            const pintar = (paso, tt, extra) => {
                const s = this.c.escenas[paso.i];
                ctx.save();
                extra(ctx);
                ctx.scale(k0, k0);
                this.fondoEscena(ctx, s);
                const tapa = this.mismoSitio(s), prog = j => this.progresoElemento(paso, j, tt);
                s.elementos.forEach((el, j) => {
                    if (tapa[j] && tapa[j].some(k => prog(k) > 0)) return;
                    this.dibujarElemento(ctx, s, el, prog(j), {camara: null, tm: paso.tiempos[j], t: tt});
                });
                ctx.restore();
            };
            const vuelo = p.anim - p.ini;
            if (k > 0 && vuelo > 0 && t < p.anim) {
                const previo = this.pasos[k - 1];
                this.transicion(this.c.escenas[p.i].transicion, suave((t - p.ini) / vuelo), ctx, w, h,
                    f => pintar(previo, Infinity, f), f => pintar(p, p.anim, f));
                return;
            }
            // Dentro de la hoja la cámara también puede acercarse a un elemento o a una parte.
            const f = p.tipo === 'escena' ? this.focoEn(p, t) : null;
            if (!f) { pintar(p, t, () => {}); return; }
            const completo = {x: 0, y: 0, w: ANCHO, h: ALTO}, a = f.previo || completo, b = f.r || completo, q = suave(f.q);
            const r = {x: lerp(a.x, b.x, q), y: lerp(a.y, b.y, q), w: Math.exp(lerp(Math.log(a.w), Math.log(b.w), q))};
            const cx = lerp(a.x + a.w / 2, b.x + b.w / 2, q), cy = lerp(a.y + a.h / 2, b.y + b.h / 2, q), z = ANCHO / r.w;
            pintar(p, t, c => { c.translate(w / 2, h / 2); c.scale(z, z); c.translate(-cx * k0, -cy * k0); });
        }

        // Paso de una hoja a la otra. viejo(f) y nuevo(f) pintan cada hoja después de acomodar el lienzo con f.
        transicion(tr, q, ctx, w, h, viejo, nuevo) {
            const nada = () => {}, centro = (c, z) => { c.translate(w / 2, h / 2); c.scale(z, z); c.translate(-w / 2, -h / 2); };
            const recorte = camino => { viejo(nada); ctx.save(); ctx.beginPath(); camino(ctx); ctx.clip(); nuevo(nada); ctx.restore(); };
            if (tr === 'borrar') {
                // La mano borra la hoja anterior de lado a lado y deja la nueva en blanco.
                viejo(nada);
                ctx.save();
                const punta = recorteZigzag(ctx, -w * 0.02, -h * 0.02, w * 1.04, h * 1.04, q, 4);
                nuevo(nada);
                ctx.restore();
                if (q < 0.98 && this.c.mano !== 'ninguna') this.manoEn = {x: punta[0], y: punta[1], modo: 'borra'};
            } else if (tr === 'empujar') { viejo(c => c.translate(-w * q, 0)); nuevo(c => c.translate(w * (1 - q), 0)); }
            else if (tr === 'subir') { viejo(c => c.translate(0, -h * q)); nuevo(c => c.translate(0, h * (1 - q))); }
            else if (tr === 'deslizar') { viejo(nada); nuevo(c => c.translate(w * (1 - salir(q)), 0)); }
            else if (tr === 'zoom') { viejo(c => { c.globalAlpha = 1 - q; centro(c, 1 + q * 0.4); }); nuevo(c => { c.globalAlpha = q; centro(c, 0.6 + 0.4 * q); }); }
            else if (tr === 'circulo') recorte(c => c.arc(w / 2, h / 2, Math.hypot(w, h) / 2 * q, 0, 2 * Math.PI));
            else if (tr === 'barrido') recorte(c => { const x = (w + h) * q; c.moveTo(0, 0); c.lineTo(x, 0); c.lineTo(x - h, h); c.lineTo(-h, h); });
            else if (tr === 'persianas') recorte(c => { const n = 8, a = w / n; for (let i = 0; i < n; i++) c.rect(i * a, 0, a * q + 0.5, h); });
            else if (tr === 'cortina') {
                // Las dos mitades de la hoja anterior se abren como un telón.
                nuevo(nada);
                [[0, -1], [w / 2, 1]].forEach(([x, d]) => { ctx.save(); ctx.translate(d * w / 2 * q, 0); ctx.beginPath(); ctx.rect(x, 0, w / 2, h); ctx.clip(); viejo(nada); ctx.restore(); });
            } else if (tr === 'voltear') {
                // La hoja gira sobre su eje, como una tarjeta.
                const cara = q < 0.5 ? viejo : nuevo, sx = Math.max(0.01, Math.abs(Math.cos(Math.PI * q)));
                ctx.fillStyle = '#0f172a'; ctx.fillRect(0, 0, w, h);
                cara(c => { c.translate(w / 2, h / 2); c.scale(sx, 0.9 + 0.1 * sx); c.translate(-w / 2, -h / 2); });
            } else { viejo(nada); nuevo(c => { c.globalAlpha = q; }); }
        }

        dibujarMundo(t, ctx, w, h) {
            const cam = this.camaraEn(t);
            const transformar = c => this.aplicarCamara(c, cam, w, h);
            this.dibujarPapel(ctx, w, h, transformar);
            ctx.save();
            transformar(ctx);
            const k = this.pasoEn(t), actual = this.pasos[k];
            const indiceActual = actual.tipo === 'escena' ? actual.i : (actual.final ? this.c.escenas.length : -1);
            const lienzo = this.estilo === 'lienzo';
            this.c.escenas.forEach((s, i) => {
                const paso = this.pasos.find(p => p.tipo === 'escena' && p.i === i);
                if (!lienzo && i > indiceActual) return;          // pizarra: lo que aún no se dibuja no está
                ctx.save();
                this.aplicarEscena(ctx, s);
                if (lienzo && s.escenario && window.Escenarios) {
                    ctx.save(); ctx.beginPath(); ctx.roundRect ? ctx.roundRect(0, 0, ANCHO, ALTO, 36) : ctx.rect(0, 0, ANCHO, ALTO); ctx.clip();
                    this.fondoEscena(ctx, s); ctx.restore();
                } else if (lienzo && s.fondo) {
                    ctx.fillStyle = s.fondo;
                    const r = 36;
                    ctx.beginPath(); ctx.roundRect ? ctx.roundRect(0, 0, ANCHO, ALTO, r) : ctx.rect(0, 0, ANCHO, ALTO);
                    ctx.shadowColor = 'rgba(15,23,42,0.18)'; ctx.shadowBlur = 30; ctx.fill();
                    ctx.shadowBlur = 0;
                }
                const avance = j => {
                    const el = s.elementos[j];
                    if (el.oculto) return 0;
                    // Órbita: lo que «ya está» se ve siempre, también mientras la cámara va volando hacia su tarjeta.
                    if (lienzo && this.efecto(el) === 'ninguno') return 1;
                    if (i < indiceActual) return 1;
                    if (i > indiceActual) return this.efecto(el) === 'ninguno' ? 1 : 0;     // lienzo: se ve lo fijo
                    return this.progresoElemento(paso, j, t);
                };
                const tapa = this.mismoSitio(s);
                s.elementos.forEach((el, j) => {
                    if (tapa[j] && tapa[j].some(k => avance(k) > 0)) return;
                    const p = avance(j);
                    if (p > 0) this.dibujarElemento(ctx, s, el, p, Object.assign({mano: i === indiceActual}, i > indiceActual ? {} : {tm: paso.tiempos[j], t: i < indiceActual ? Infinity : t}));
                });
                ctx.restore();
            });
            ctx.restore();
        }

        // Un personaje que vuelve a hablar desde el mismo sitio (o cambia de expresión) reemplaza al anterior:
        // {j: [k, ...]} = los personajes posteriores en el mismo cuadro que el personaje j.
        mismoSitio(s) {
            const tapa = {}, pers = [];
            s.elementos.forEach((el, j) => { if (el.tipo === 'personaje') pers.push(j); });
            if (pers.length < 2) return tapa;
            const caja = el => [el.x, el.y, el.w, el.h].map(Math.round).join(',');
            const grupo = el => (PERSONAJES[el.personaje] || {}).g || el.personaje;
            pers.forEach((j, n) => {
                const a = s.elementos[j];
                pers.slice(n + 1).forEach(k => {
                    const b = s.elementos[k];
                    if (grupo(a) === grupo(b) && caja(a) === caja(b)) (tapa[j] = tapa[j] || []).push(k);
                });
            });
            return tapa;
        }

        // Dibuja un elemento con su avance p (0..1) según su efecto de entrada.
        dibujarElemento(ctx, s, el, p, op) {
            if (p <= 0 || el.oculto) return;
            let efecto = this.efecto(el);
            if (el.tipo === 'personaje' && ['dibujar', 'trazo', 'contorno', 'maquina'].includes(efecto)) efecto = 'revelar';
            const v = this.momentoElemento(s, el, p, efecto, op);
            if (!v) return;                       // ya salió de la escena
            this.manoElemento = el.mano_el || '';
            this.pose = v.pose;
            ctx.save();
            ctx.translate(el.x + el.w / 2 + v.dx, el.y + el.h / 2 + v.dy);
            ctx.rotate((el.giro || 0) * Math.PI / 180);
            if (v.rot || v.sx !== 1 || v.sy !== 1) {
                ctx.translate(0, v.py); ctx.rotate(v.rot * Math.PI / 180); ctx.scale(v.sx, v.sy); ctx.translate(0, -v.py);
            }
            if (el.espejo_h || el.espejo_v) ctx.scale(el.espejo_h ? -1 : 1, el.espejo_v ? -1 : 1);
            ctx.translate(-el.w / 2, -el.h / 2);
            ctx.globalAlpha *= (el.opacidad == null ? 1 : el.opacidad) * v.alfa;
            if (v.brillo > 0.02) {
                const m = ctx.getTransform();
                ctx.shadowColor = this.c.tema.acento || '#2563eb'; ctx.shadowBlur = v.brillo * 45 * Math.hypot(m.a, m.b);
            }
            if (v.recorte) { ctx.beginPath(); ctx.rect(...v.recorte); ctx.clip(); }
            const conMano = op && op.mano !== false && p < 1 && el.mano_el !== 'ninguna' && (this.c.mano !== 'ninguna' || !!this.c.mano_img || !!POSES_MANO[el.mano_el] || (efecto === 'mano' && !el.mano_el));
            if (p >= 1 || efecto === 'ninguno' || ['entrar', 'rebotar', 'voltear', 'zoom', 'barrido'].includes(efecto)) this.pintar(ctx, s, el, 1);
            else if (['letras', 'palabras'].includes(efecto)) {
                if (el.tipo === 'texto') this.pintarTexto(ctx, s, el, p, null, efecto);
                else { ctx.globalAlpha *= salir(p); this.pintar(ctx, s, el, 1); }
            }
            else if (efecto === 'aparecer') { ctx.globalAlpha *= salir(p); this.pintar(ctx, s, el, 1); }
            else if (efecto === 'deslizar') { ctx.translate(0, (1 - salir(p)) * 90); ctx.globalAlpha *= salir(p); this.pintar(ctx, s, el, 1); }
            else if (efecto === 'crecer') {
                const z = 0.2 + 0.8 * rebote(p);
                ctx.translate(el.w / 2, el.h / 2); ctx.scale(z, z); ctx.translate(-el.w / 2, -el.h / 2);
                ctx.globalAlpha *= lim(p * 2, 0, 1); this.pintar(ctx, s, el, 1);
            } else if (efecto === 'girar') {
                const q = salir(p), z = 0.3 + 0.7 * q;
                ctx.translate(el.w / 2, el.h / 2); ctx.rotate((1 - q) * -Math.PI); ctx.scale(z, z); ctx.translate(-el.w / 2, -el.h / 2);
                ctx.globalAlpha *= lim(p * 2, 0, 1); this.pintar(ctx, s, el, 1);
            } else if (efecto === 'mano') {
                // La mano trae el elemento desde un borde y lo suelta en su sitio.
                const q = suave(lim(p / 0.8, 0, 1)), d = (el.entrada || {}).desde || 'abajo';
                const [vx, vy] = {abajo: [500, 900], izquierda: [-1700, 150], derecha: [1700, 150], arriba: [300, -1000]}[d] || [500, 900];
                ctx.translate((1 - q) * vx, (1 - q) * vy);
                this.pintar(ctx, s, el, 1);
                if (conMano && p < 0.92) this.marcarMano(ctx, el.w * 0.55, el.h * 0.85, 'arrastra');
            } else if (efecto === 'revelar') {
                // La mano pinta el elemento ya terminado, de lado a lado, como si lo coloreara.
                ctx.save();
                const punta = recorteZigzag(ctx, -10, -10, el.w + 20, el.h + 20, p / 0.95, Math.max(3, Math.min(8, Math.round(el.h / 90))));
                this.pintar(ctx, s, el, 1);
                ctx.restore();
                if (conMano && p < 0.95) this.marcarMano(ctx, punta[0], punta[1], 'dibuja');
            } else if (efecto === 'partes') {
                if (el.tipo === 'organizador') this.pintarOrganizador(ctx, s, el, p, 'partes');
                else { ctx.globalAlpha *= salir(p); this.pintar(ctx, s, el, 1); }
            } else if (efecto === 'maquina' && el.tipo === 'texto') {
                this.pintarTexto(ctx, s, el, p, null, true);
            } else if (efecto === 'maquina') {
                ctx.globalAlpha *= salir(p); this.pintar(ctx, s, el, 1);
            } else if (efecto === 'contorno' && el.tipo === 'imagen') {
                const punta = this.pintarImagen(ctx, el, p, true);
                if (conMano && punta) this.marcarMano(ctx, punta[0], punta[1], 'dibuja');
            } else {
                const punta = this.pintar(ctx, s, el, p);
                if (conMano && punta) this.marcarMano(ctx, punta[0], punta[1], punta.aire ? 'aire' : 'dibuja');
            }
            ctx.restore();
        }

        // Cómo está un elemento en este instante, además de su propio dibujo: la entrada que lo mueve completo, los
        // énfasis, los recorridos, el cambio de expresión, la «vida» de los personajes y la salida. null = ya salió.
        momentoElemento(s, el, p, efecto, op) {
            const v = {dx: 0, dy: 0, rot: 0, sx: 1, sy: 1, py: 0, alfa: 1, brillo: 0, recorte: null, pose: null};
            const tm = op && op.tm, t = op ? op.t : null;
            const afuera = lado => ({izquierda: [-(el.x + el.w + 60), 0], derecha: [ANCHO - el.x + 60, 0],
                arriba: [0, -(el.y + el.h + 60)], abajo: [0, ALTO - el.y + 60]}[lado] || [0, ALTO - el.y + 60]);
            const tapar = (lado, q) => {          // lo que se ve con un barrido que va por q
                const g = 30, w = el.w + 2 * g, h = el.h + 2 * g;
                return {izquierda: [-g, -g, w * q, h], derecha: [-g + w * (1 - q), -g, w * q, h],
                        arriba: [-g, -g, w, h * q], abajo: [-g, -g + h * (1 - q), w, h * q]}[lado] || [-g, -g, w * q, h];
            };
            const crecer = z => { v.sx *= z; v.sy *= z; };
            if (p < 1) {
                const lado = (el.entrada || {}).desde || 'abajo', q = salir(p);
                if (efecto === 'entrar') { const [x, y] = afuera(lado); v.dx += x * (1 - q); v.dy += y * (1 - q); }
                else if (efecto === 'rebotar') v.dy += afuera('arriba')[1] * (1 - botar(p));
                else if (efecto === 'voltear') { v.sx *= Math.max(0.01, rebote(p)); v.alfa *= lim(p * 4, 0, 1); }
                else if (efecto === 'zoom') { crecer(1 + (1 - q) * 1.6); v.alfa *= q; }
                else if (efecto === 'barrido') v.recorte = tapar(lado, q);
            }
            if (!tm || t == null) return v;
            (tm.enf || []).forEach(({a, b, x}) => {
                if (t < a) return;
                if (x.efecto === 'pose') { v.pose = x.personaje; return; }
                const q = b > a ? lim((t - a) / (b - a), 0, 1) : 1, n = x.veces || 1;
                if (x.efecto === 'mover') {
                    const u = suave(q);
                    v.dx += (x.dx || 0) * u; v.dy += (x.dy || 0) * u; crecer(lerp(1, x.zoom || 1, u)); v.rot += (x.rot || 0) * u;
                    if (q < 1 && el.tipo === 'personaje') {          // da pasitos mientras va de un lado a otro
                        v.dy -= Math.abs(Math.sin((t - a) * 9)) * el.h * 0.018; v.rot += Math.sin((t - a) * 9) * 2; v.py = el.h / 2;
                    }
                    return;
                }
                if (q >= 1) return;
                const sube = (1 - Math.cos(2 * Math.PI * n * q)) / 2, onda = Math.sin(2 * Math.PI * n * q);
                if (x.efecto === 'pulso') crecer(1 + 0.16 * sube);
                else if (x.efecto === 'saltar') v.dy -= Math.abs(Math.sin(Math.PI * n * q)) * lim(el.h * 0.28, 24, 120);
                else if (x.efecto === 'sacudir') v.dx += Math.sin(2 * Math.PI * n * 3 * q) * lim(el.w * 0.05, 8, 26) * (1 - q * 0.5);
                else if (x.efecto === 'balancear') v.rot += onda * 9;
                else if (x.efecto === 'girar') v.rot += 360 * n * suave(q);
                else if (x.efecto === 'brillar') { v.brillo = Math.max(v.brillo, sube); crecer(1 + 0.04 * sube); }
            });
            // Un personaje de EscenaPlay respira, y mientras habla se mueve un poco: así no parece una foto.
            if (el.tipo === 'personaje' && this.tActual != null && el.vida !== false && (el.vida || this.formaDe(s) === 'escenaplay')) {
                const T = this.tActual + (el.x % 97) / 20, habla = tm.h0 != null && t >= tm.h0 && t < tm.h1;
                v.py = el.h / 2;
                v.sy *= 1 + 0.009 * Math.sin(T * 2.1);
                v.rot += 0.5 * Math.sin(T * 1.1) + (habla ? 1.3 * Math.sin(T * 3.3) : 0);
                if (habla) v.dy -= Math.abs(Math.sin(T * 5.2)) * el.h * 0.01;
            }
            if (tm.s0 != null && t >= tm.s0) {
                if (t >= tm.s1) return null;
                const q = (t - tm.s0) / (tm.s1 - tm.s0), u = q * q, e = el.salida.efecto, lado = el.salida.hacia || 'derecha';
                if (e === 'salir') { const [x, y] = afuera(lado); v.dx += x * u; v.dy += y * u; if (el.tipo === 'personaje' && y === 0) { v.dy -= Math.abs(Math.sin(t * 9)) * el.h * 0.018; } }
                else if (e === 'encoger') { crecer(Math.max(0.01, 1 - u)); v.alfa *= 1 - u; }
                else if (e === 'caer') { v.dy += afuera('abajo')[1] * u; v.rot += 25 * u; }
                else if (e === 'girar') { v.rot += 300 * u; crecer(Math.max(0.01, 1 - u)); v.alfa *= 1 - u; }
                else if (e === 'voltear') { v.sx *= Math.max(0.01, 1 - u); v.alfa *= 1 - u; }
                else if (e === 'deslizar') { v.dy += 90 * u; v.alfa *= 1 - q; }
                else if (e === 'zoom') { crecer(1 + u * 1.4); v.alfa *= 1 - q; }
                else if (e === 'barrido') v.recorte = tapar({izquierda: 'derecha', derecha: 'izquierda', arriba: 'abajo', abajo: 'arriba'}[lado], 1 - q);
                else v.alfa *= 1 - q;
            }
            return v;
        }

        marcarMano(ctx, x, y, modo) {
            const m = ctx.getTransform();
            this.manoEn = {x: m.a * x + m.c * y + m.e, y: m.b * x + m.d * y + m.f, modo, mano: this.manoElemento || ''};
        }

        // Tono de piel de la mano de la presentación (para que la mano que arrastra combine con la que escribe).
        tonoMano() {
            const m = /-(clara|triguena|morena|oscura)-/.exec(this.c.mano_img || '');
            return m ? m[1] : (this.c.piel || 'clara');
        }
        imagenPose(pose) {
            const clave = 'pose/' + pose + '/' + this.tonoMano();
            if (this.manos[clave]) return this.manos[clave].complete ? this.manos[clave] : null;
            if (typeof Image === 'undefined') return null;
            const img = new Image(), tono = this.tonoMano(), foto = !!POSES_FOTO[pose + '-' + tono];
            img.onload = () => { if (this.op.alCargar) this.op.alCargar(); };
            img.onerror = () => { if (img.dataset.foto !== '0' && SVG_POSES.includes(pose)) { img.dataset.foto = '0'; img.src = svgPose(pose, tono); } };
            img.dataset.foto = foto ? '1' : '0';
            img.src = foto ? urlPose(pose, tono) : svgPose(SVG_POSES.includes(pose) ? pose : 'abierta', tono);
            this.manos[clave] = img;
            return img.complete && img.naturalWidth ? img : null;
        }

        dibujarMano(ctx, pos, w, h, alfa) {
            if (pos.mano === 'ninguna') return;
            // Para colocar o arrastrar un objeto, la mano va abierta con la palma hacia abajo (o la que escogió en el objeto).
            const pose = pos.mano === 'escribe' ? '' : (POSES_MANO[pos.mano] || pos.mano === 'soltando') ? pos.mano : pos.modo === 'arrastra' ? 'abierta' : '';
            if (pose) {
                const im = this.imagenPose(pose);
                if (!im) return;
                ctx.save(); ctx.setTransform(1, 0, 0, 1, 0, 0);
                if (alfa != null) ctx.globalAlpha = alfa;
                const tam = h * 0.5, punta = im.dataset.foto === '1' && POSES_FOTO[pose + '-' + this.tonoMano()],
                      ox = punta ? punta[0] / 512 * tam : 40 / 300 * tam, oy = punta ? punta[1] / 512 * tam : 40 / 300 * tam;
                if (this.natural()) { const t = this.tActual || 0, giro = Math.sin(t * 1.7) * 1.5 * Math.PI / 180; ctx.translate(pos.x, pos.y); ctx.rotate(giro); ctx.translate(-pos.x, -pos.y); }
                ctx.drawImage(im, pos.x - ox, pos.y - oy, tam, tam);
                ctx.restore();
                return;
            }
            if (this.c.mano === 'ninguna' && !this.c.mano_img) return;
            const clave = this.claveMano(), img = this.manos[clave];
            if (!img) return;
            ctx.save();
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            if (alfa != null) ctx.globalAlpha = alfa;
            if (this.natural()) {
                // La muñeca se mece un poco alrededor de la punta: la punta queda donde va el trazo.
                const t = this.tActual || 0, giro = (Math.sin(t * 2.3) * 2.2 + Math.sin(t * 5.7) * 0.8) * Math.PI / 180;
                ctx.translate(pos.x, pos.y); ctx.rotate(giro); ctx.translate(-pos.x, -pos.y);
            }
            // Entre letra y letra la mano va un poquito levantada.
            if (pos.modo === 'aire') ctx.translate(h * 0.004, -h * 0.012);
            if (clave.startsWith('img/')) {
                const tam = h * 0.5, [px, py] = MANOS_IMAGEN[this.c.mano_img];
                ctx.drawImage(img, pos.x - px / 512 * tam, pos.y - py / 512 * tam, tam, tam);
            } else {
                const tam = h * 0.42, off = 8 / 300 * tam;
                ctx.drawImage(img, pos.x - off, pos.y - off, tam, tam);
            }
            ctx.restore();
        }

        // Pinta el contenido del elemento (en su cuadro 0..w × 0..h). Con p < 1 lo dibuja a mano y devuelve dónde va
        // la punta.
        pintar(ctx, s, el, p) {
            if (el.tipo === 'texto') return this.pintarTexto(ctx, s, el, p);
            if (el.tipo === 'imagen') return this.pintarImagen(ctx, el, p);
            if (el.tipo === 'icono') return this.pintarIcono(ctx, s, el, p);
            if (el.tipo === 'personaje') return this.pintarPersonaje(ctx, s, el);
            if (el.tipo === 'organizador') return this.pintarOrganizador(ctx, s, el, p);
            return this.pintarForma(ctx, s, el, p);
        }

        // --- Organizadores (mapas de Mappo: static/materiales/mappo/nucleo.js) ------------------------------------
        armadoMappo(el) {
            const M = typeof window !== 'undefined' && window.Mappo;
            if (!M || !el.mapa) return null;
            const fuente = el.mapa.fuente || '', clave = JSON.stringify(el.mapa) + '|' + this.c.tema.fuente;
            this.mappos = this.mappos || new Map();
            if (this.mappos.has(clave)) return this.mappos.get(clave);
            if (this.mappos.size > 40) this.mappos.clear();
            let medir = null;
            if (typeof document !== 'undefined') {
                const x = document.createElement('canvas').getContext('2d');
                medir = (t, tam, negrita) => { x.font = this.fuenteDe({negrita, fuente}, tam); return x.measureText(t).width; };
            }
            const arm = M.armar(el.mapa, {medir, claveFuente: (fuente || this.c.tema.fuente) + '/motor'});
            this.mappos.set(clave, arm);
            return arm;
        }
        // Dibuja el mapa dentro del elemento (centrado, sin deformar). Con p < 1 lo va armando idea por idea: la mano
        // dibuja cada forma, escribe su texto y traza cada línea (modo 'partes': cada parte aparece, sin mano).
        pintarOrganizador(ctx, s, el, p, modo) {
            const arm = this.armadoMappo(el);
            if (!arm || !arm.pasos.length) return null;
            const c = arm.caja, bw = c.x1 - c.x0, bh = c.y1 - c.y0, k = Math.min(el.w / bw, el.h / bh);
            const ox = (el.w - bw * k) / 2 - c.x0 * k, oy = (el.h - bh * k) / 2 - c.y0 * k;
            const tinta = this.colorTexto(s), fondo = s.fondo || this.papel().fondo || '#ffffff';
            ctx.save(); ctx.translate(ox, oy); ctx.scale(k, k);
            let acc = 0, punta = null;
            for (const paso of arm.pasos) {
                const q = p >= 1 ? 1 : lim((p * arm.peso - acc) / paso.peso, 0, 1);
                acc += paso.peso;
                if (q <= 0) break;
                if (modo === 'partes' && q < 1) {
                    const b = this.cajaPaso(paso), z = 0.6 + 0.4 * salir(q);
                    ctx.save(); ctx.globalAlpha *= salir(q);
                    ctx.translate(b[0], b[1]); ctx.scale(z, z); ctx.translate(-b[0], -b[1]);
                    this.pasoMappo(ctx, s, el, paso, 1, tinta, fondo);
                    ctx.restore();
                } else {
                    const pt = this.pasoMappo(ctx, s, el, paso, q, tinta, fondo);
                    if (q < 1 && pt) punta = pt;
                }
            }
            ctx.restore();
            if (!punta || p >= 1 || modo === 'partes') return null;
            const r = [ox + punta[0] * k, oy + punta[1] * k];
            if (punta.aire) r.aire = true;
            return r;
        }
        cajaPaso(paso) {
            if (paso.nodo) return [paso.nodo.x + paso.nodo.w / 2, paso.nodo.y + paso.nodo.h / 2];
            const t = paso.trazos[0] || [[0, 0]], m = t[Math.floor(t.length / 2)];
            return [m[0], m[1]];
        }
        pasoMappo(ctx, s, el, paso, q, tinta, fondo) {
            const fuente = el.mapa.fuente || '';
            let punta = null;
            ctx.save();
            ctx.lineCap = 'round'; ctx.lineJoin = 'round';
            const raya = g => ctx.setLineDash(paso.discontinuo ? [g * 3, g * 2.2] : []);
            if (paso.clase === 'nodo') {
                const qr = q >= 1 ? 1 : lim((q - 0.35) / 0.3, 0, 1), qs = q >= 1 ? 1 : lim(q / 0.45, 0, 1), qt = q >= 1 ? 1 : lim((q - 0.5) / 0.5, 0, 1);
                if (paso.cerrado && paso.relleno && qr > 0) {
                    ctx.save(); ctx.globalAlpha *= paso.opacidad;
                    const pr = this.rellenar(ctx, [paso.trazos[0]], {relleno: paso.relleno, pintado: 'liso', entrada: el.entrada, id: el.id + paso.id}, qr);
                    ctx.restore();
                    if (pr && qr < 1) punta = pr;
                }
                if (paso.banda && paso.banda.trazo.length && qr > 0) {
                    ctx.save(); ctx.globalAlpha *= qr; ctx.fillStyle = paso.banda.color;
                    ctx.beginPath(); paso.banda.trazo.forEach((z, j) => j ? ctx.lineTo(z[0], z[1]) : ctx.moveTo(z[0], z[1])); ctx.fill();
                    ctx.restore();
                }
                if (paso.grosor > 0 && paso.trazos.length && qs > 0) {
                    ctx.strokeStyle = paso.borde || tinta; ctx.lineWidth = paso.grosor; raya(paso.grosor);
                    const pt = this.trazar(ctx, paso.trazos, qs);
                    ctx.setLineDash([]);
                    if (qs < 1) punta = pt;
                }
                const textos = [paso.titulo, paso.texto].filter(Boolean);
                textos.forEach((t, j) => {
                    const parte = textos.length > 1 ? lim(qt * 2 - j, 0, 1) : qt;
                    if (parte <= 0) return;
                    const color = t === paso.titulo ? (t.color || tinta) : window.Mappo.colorTextoNodo(paso, tinta);
                    const pt = this.pintarTexto(ctx, s, {texto: t.lineas.join('\n'), tam: t.tam, fuente, negrita: t.negrita, color, alinear: t.alinear}, parte,
                        {x: t.x, y: t.y, w: t.w + 2, h: t.h, alinear: t.alinear, centrarV: t.va !== 'arriba', sinFondo: true});
                    if (parte < 1 && pt) punta = pt;
                });
            } else {
                const color = paso.color || tinta, ql = q >= 1 ? 1 : lim(q / 0.6, 0, 1);
                ctx.strokeStyle = color; ctx.lineWidth = paso.grosor || 3; raya(paso.grosor || 3);
                const pt = this.trazar(ctx, paso.trazos, ql);
                ctx.setLineDash([]);
                if (ql < 1) punta = pt;
                if (q >= 0.6 && paso.flechas.length) {
                    ctx.save(); ctx.globalAlpha *= q >= 1 ? 1 : lim((q - 0.6) / 0.08, 0, 1); ctx.fillStyle = color;
                    paso.flechas.forEach(f => { ctx.beginPath(); f.forEach((z, j) => j ? ctx.lineTo(z[0], z[1]) : ctx.moveTo(z[0], z[1])); ctx.closePath(); ctx.fill(); });
                    ctx.restore();
                }
                const e = paso.etiqueta, qe = q >= 1 ? 1 : lim((q - 0.62) / 0.38, 0, 1);
                if (e && qe > 0) {
                    ctx.save(); ctx.fillStyle = fondo; ctx.globalAlpha *= q >= 1 ? 1 : lim(qe * 4, 0, 1);
                    ctx.fillRect(e.cx - e.w / 2, e.cy - e.h / 2, e.w, e.h); ctx.restore();
                    const pe = this.pintarTexto(ctx, s, {texto: e.lineas.join('\n'), tam: e.tam, fuente, negrita: false, color: tinta, alinear: 'center'}, qe,
                        {x: e.cx - e.w / 2, y: e.cy - e.h / 2, w: e.w + 2, h: e.h, alinear: 'center', centrarV: true, sinFondo: true});
                    if (qe < 1 && pe) punta = pe;
                }
            }
            ctx.restore();
            return punta;
        }

        fuenteDe(el, tam) {
            const tema = this.c.tema;
            return `${el.cursiva ? 'italic ' : ''}${el.negrita ? 700 : 400} ${tam}px ${familia(el.fuente, tema.fuente)}`;
        }

        pintarTexto(ctx, s, el, p, caja, maquina) {
            caja = caja || {x: 0, y: 0, w: el.w, h: el.h, alinear: el.alinear || 'left'};
            const tam = el.tam || 48;
            ctx.font = this.fuenteDe(el, tam);
            ctx.textBaseline = 'top';
            const lineas = partirLineas(ctx, el.texto, caja.w);
            const alto = tam * 1.22;
            if (el.fondo && !caja.sinFondo) {
                ctx.save(); ctx.fillStyle = el.fondo; ctx.globalAlpha *= p >= 1 ? 1 : lim(p * 3, 0, 1);
                ctx.fillRect(-12, -8, el.w + 24, Math.max(el.h, lineas.length * alto) + 16); ctx.restore();
            }
            ctx.fillStyle = el.color || this.colorTexto(s);
            let y0 = caja.y;
            if (caja.centrarV) y0 = caja.y + (caja.h - lineas.length * alto) / 2;
            if (p < 1 && (maquina === 'letras' || maquina === 'palabras')) return this.textoPorPartes(ctx, lineas, caja, y0, alto, tam, p, maquina);
            if (p < 1 && !maquina) {
                // La mano escribe siguiendo el trazo de cada letra.
                const pos = lineas.map((linea, k) => {
                    const ancho = ctx.measureText(linea).width;
                    return [caja.alinear === 'center' ? caja.x + (caja.w - ancho) / 2 : caja.alinear === 'right' ? caja.x + caja.w - ancho : caja.x, y0 + k * alto];
                });
                const g = this.guionTexto(el, tam, lineas, pos, alto, caja);
                if (g) return this.escribirConGuion(ctx, g, p, x => {
                    x.font = this.fuenteDe(el, tam); x.textBaseline = 'top'; x.fillStyle = ctx.fillStyle;
                    lineas.forEach((l, k) => x.fillText(l, pos[k][0], pos[k][1]));
                });
            }
            const total = lineas.reduce((n, l) => n + l.length, 0) || 1;
            let restante = p >= 1 ? Infinity : (maquina ? Math.floor(total * p) : total * p), punta = null;
            lineas.forEach((linea, k) => {
                const ancho = ctx.measureText(linea).width;
                const x = caja.alinear === 'center' ? caja.x + (caja.w - ancho) / 2 : caja.alinear === 'right' ? caja.x + caja.w - ancho : caja.x;
                const y = y0 + k * alto;
                if (restante <= 0) return;
                if (restante >= linea.length) { ctx.fillText(linea, x, y); restante -= linea.length; if (restante <= 0) punta = [x + ancho, y + tam * 0.85]; return; }
                const parte = ctx.measureText(linea.slice(0, Math.floor(restante))).width;
                const frac = restante - Math.floor(restante);
                const sig = ctx.measureText(linea.slice(0, Math.floor(restante) + 1)).width;
                const corte = parte + (sig - parte) * frac;
                ctx.save(); ctx.beginPath(); ctx.rect(x - 4, y - tam * 0.3, corte + 4, alto + tam * 0.3); ctx.clip();
                ctx.fillText(linea, x, y); ctx.restore();
                punta = [x + corte, y + tam * 0.85];
                restante = 0;
            });
            return punta;
        }

        // El texto entra letra por letra (saltando) o palabra por palabra (subiendo).
        textoPorPartes(ctx, lineas, caja, y0, alto, tam, p, modo) {
            const partes = [];
            lineas.forEach((linea, k) => {
                const ancho = ctx.measureText(linea).width;
                let x = caja.alinear === 'center' ? caja.x + (caja.w - ancho) / 2 : caja.alinear === 'right' ? caja.x + caja.w - ancho : caja.x, antes = '';
                (modo === 'letras' ? Array.from(linea) : linea.split(/(\s+)/)).forEach(q => {
                    if (q.trim()) partes.push([q, x + ctx.measureText(antes).width, y0 + k * alto]);
                    antes += q;
                });
            });
            const sol = modo === 'letras' ? 5 : 2, alfa = ctx.globalAlpha;
            partes.forEach(([q, x, y], n) => {
                const u = lim((p * (partes.length - 1 + sol) - n) / sol, 0, 1);
                if (u <= 0) return;
                ctx.save();
                ctx.globalAlpha = alfa * lim(u * 2, 0, 1);
                if (modo === 'letras') {
                    const w = ctx.measureText(q).width, z = u >= 1 ? 1 : Math.max(0.05, rebote(u));
                    ctx.translate(x + w / 2, y + tam * 0.6); ctx.scale(z, z); ctx.fillText(q, -w / 2, -tam * 0.6);
                } else ctx.fillText(q, x, y + (1 - salir(u)) * tam * 0.7);
                ctx.restore();
            });
            return null;
        }

        // El «guion» de un texto: los trazos de cada letra, en orden, y los saltos de la mano en el aire entre uno y otro.
        guionTexto(el, tam, lineas, pos, alto, caja) {
            if (typeof document === 'undefined') return null;
            const fuente = this.fuenteDe(el, tam);
            const clave = [fuente, caja.w, lineas.join('\n'), pos.map(q => Math.round(q[0]) + ',' + Math.round(q[1])).join(';')].join('|');
            if (clave in this.guiones) return this.guiones[clave];
            if (!this.letraLista(fuente, el)) {
                document.fonts.load(fuente).then(() => { this.guiones = {}; if (this.op.alCargar) this.op.alCargar(); }).catch(() => {});
                return null;
            }
            // Cada letra se dibuja sola, se adelgaza hasta su esqueleto y se recorre como la escribiría una mano:
            // así la mano va letra por letra aunque la fuente las una, y los puntos y tildes van con su letra.
            const margen = tam * 0.45, med = document.createElement('canvas').getContext('2d');
            med.font = fuente;
            const x0 = Math.min(...pos.map(q => q[0])) - margen, y0 = Math.min(...pos.map(q => q[1])) - margen;
            const W0 = Math.max(...lineas.map((l, k) => pos[k][0] + med.measureText(l).width)) + margen - x0, H0 = lineas.length * alto + 2 * margen;
            const r = Math.min(1.4, 60 / tam), celda = tam * 0.7, cv = document.createElement('canvas');
            const x = cv.getContext('2d', {willReadFrequently: true});
            const trazos = [];
            let tinta = 0, largoEsq = 0;
            for (let k = 0; k < lineas.length; k++) {
                const letras = Array.from(lineas[k]);
                let prefijo = '';
                for (const ch of letras) {
                    const cx = pos[k][0] + med.measureText(prefijo).width;
                    prefijo += ch;
                    if (!ch.trim()) continue;
                    const X0 = cx - celda, Y0 = pos[k][1] - celda;
                    const W = Math.ceil((med.measureText(ch).width + 2 * celda) * r) + 4, H = Math.ceil((alto + 2 * celda) * r) + 4;
                    cv.width = W; cv.height = H;
                    x.setTransform(r, 0, 0, r, 2 - X0 * r, 2 - Y0 * r);
                    x.font = fuente; x.textBaseline = 'top'; x.fillStyle = '#000';
                    x.fillText(ch, cx, pos[k][1]);
                    let a;
                    try { a = x.getImageData(0, 0, W, H).data; } catch (e) { return (this.guiones[clave] = null); }
                    let mx = W, my = H, Mx = -1, My = -1;
                    for (let yy = 0; yy < H; yy++) for (let xx = 0; xx < W; xx++) if (a[4 * (yy * W + xx) + 3] > 110) { if (xx < mx) mx = xx; if (xx > Mx) Mx = xx; if (yy < my) my = yy; if (yy > My) My = yy; }
                    if (Mx < 0) continue;
                    const ox = mx - 1, oy = my - 1, Wc = Mx - mx + 3, Hc = My - my + 3, b = new Uint8Array(Wc * Hc);
                    let tl = 0, el2 = 0;
                    for (let yy = my; yy <= My; yy++) for (let xx = mx; xx <= Mx; xx++) if (a[4 * (yy * W + xx) + 3] > 110) { b[(yy - oy) * Wc + xx - ox] = 1; tl++; }
                    adelgazar(b, Wc, Hc);
                    for (let i = 0; i < b.length; i++) el2 += b[i];
                    tinta += tl; largoEsq += el2;
                    trazosLetra(b, Wc, Hc, el2 ? tl / el2 : 3, ch).forEach(t => trazos.push(
                        suavizarTrazo(t).map(([px, py]) => [(px + ox - 2) / r + X0, (py + oy - 2) / r + Y0])));
                }
            }
            if (!trazos.length) return (this.guiones[clave] = null);
            const grueso = largoEsq ? tinta / largoEsq / r : tam * 0.1;
            // Pasos: trazos con la punta en el papel y saltos por el aire (más rápidos) entre ellos.
            const pasos = [];
            let total = 0;
            trazos.forEach((t, k) => {
                if (k > 0) {
                    const a0 = trazos[k - 1][trazos[k - 1].length - 1], b0 = t[0], d = Math.hypot(b0[0] - a0[0], b0[1] - a0[1]);
                    const peso = d * 0.35 + grueso * 2.5;
                    pasos.push({aire: true, de: a0, a: b0, peso}); total += peso;
                }
                const largo = largoDe(t);
                const peso = largo + grueso * 1.5;
                pasos.push({pts: t, largo, peso}); total += peso;
            });
            return (this.guiones[clave] = {pasos, total, grueso, caja: [x0, y0, W0, H0]});
        }

        // ¿La letra ya está cargada de verdad? (document.fonts.check dice «sí» cuando la hoja de fuentes aún no llegó,
        // y entonces el guion saldría con la letra de reemplazo y la tinta no coincidiría con la letra real.)
        letraLista(fuente, el) {
            if (!document.fonts || !document.fonts.check) return true;
            if (!document.fonts.check(fuente)) return false;
            const nombre = (el.fuente || this.c.tema.fuente || 'Nunito').toLowerCase();
            const caras = [];
            document.fonts.forEach(f => { if (f.family.replace(/["']/g, '').toLowerCase() === nombre) caras.push(f); });
            if (caras.length) return caras.some(f => f.status === 'loaded');
            // Ninguna cara registrada todavía: se espera un momento a que llegue la hoja de fuentes (sin quedarse
            // esperando para siempre si la letra no existe).
            return !FAMILIAS[el.fuente || this.c.tema.fuente] || Date.now() - this.creado > 4000;
        }

        // Escribe con el guion hasta el avance p: lo ya trazado se ve; la punta sigue la letra (o vuela entre letras).
        escribirConGuion(ctx, g, p, pintarTinta) {
            if (!this.lienzoGuion) this.lienzoGuion = document.createElement('canvas');
            const m = ctx.getTransform(), sc = lim(Math.hypot(m.a, m.b), 0.25, 2.5);
            const [x0, y0, W0, H0] = g.caja, cv = this.lienzoGuion;
            const W = Math.max(2, Math.ceil(W0 * sc)), H = Math.max(2, Math.ceil(H0 * sc));
            if (cv.width < W || cv.height < H) { cv.width = Math.max(cv.width, W); cv.height = Math.max(cv.height, H); }
            const x = cv.getContext('2d');
            x.setTransform(1, 0, 0, 1, 0, 0); x.globalCompositeOperation = 'source-over'; x.clearRect(0, 0, W, H);
            x.setTransform(sc, 0, 0, sc, -x0 * sc, -y0 * sc);
            x.lineCap = x.lineJoin = 'round'; x.lineWidth = g.grueso * 2 + 2 / sc; x.strokeStyle = '#000';
            const natural = this.natural(), ritmo = u => natural ? 0.4 * u + 0.6 * suave(u) : u;
            let falta = lim(p / 0.96, 0, 1) * g.total, punta = null, enAire = false;
            x.beginPath();
            for (const paso of g.pasos) {
                if (falta <= 0) break;
                if (paso.aire) {
                    if (falta < paso.peso) {
                        const u = ritmo(falta / paso.peso);
                        punta = [lerp(paso.de[0], paso.a[0], u), lerp(paso.de[1], paso.a[1], u)];
                        enAire = true; falta = 0; break;
                    }
                    falta -= paso.peso; continue;
                }
                const t = paso.pts;
                let recorrer = falta >= paso.peso ? Infinity : ritmo(falta / paso.peso) * paso.largo;
                falta -= paso.peso;
                x.moveTo(t[0][0], t[0][1]); punta = t[0];
                if (t.length === 1) { x.lineTo(t[0][0] + 0.01, t[0][1]); continue; }
                for (let j = 1; j < t.length; j++) {
                    const d = Math.hypot(t[j][0] - t[j - 1][0], t[j][1] - t[j - 1][1]);
                    if (d >= recorrer) {
                        const q = recorrer / (d || 1);
                        punta = [lerp(t[j - 1][0], t[j][0], q), lerp(t[j - 1][1], t[j][1], q)];
                        x.lineTo(punta[0], punta[1]); recorrer = 0; break;
                    }
                    x.lineTo(t[j][0], t[j][1]); recorrer -= d; punta = t[j];
                }
                if (recorrer === 0) break;
            }
            x.stroke();
            // La tinta se pinta aparte y se recorta con la máscara de una sola vez: si cada renglón se pintara con
            // «source-in», cada fillText borraría lo ya escrito en los renglones anteriores.
            if (!this.lienzoTinta) this.lienzoTinta = document.createElement('canvas');
            const cvT = this.lienzoTinta;
            if (cvT.width < cv.width || cvT.height < cv.height) { cvT.width = Math.max(cvT.width, cv.width); cvT.height = Math.max(cvT.height, cv.height); }
            const xt = cvT.getContext('2d');
            xt.setTransform(1, 0, 0, 1, 0, 0); xt.clearRect(0, 0, W, H);
            xt.setTransform(sc, 0, 0, sc, -x0 * sc, -y0 * sc);
            pintarTinta(xt);
            x.setTransform(1, 0, 0, 1, 0, 0);
            x.globalCompositeOperation = 'source-in';
            x.drawImage(cvT, 0, 0, W, H, 0, 0, W, H);
            x.globalCompositeOperation = 'source-over';
            ctx.drawImage(cv, 0, 0, W, H, x0, y0, W / sc, H / sc);
            if (p > 0.96) { ctx.save(); ctx.globalAlpha *= (p - 0.96) / 0.04; pintarTinta(ctx); ctx.restore(); }
            if (!punta || p > 0.97) return null;
            punta = punta.slice();
            punta.aire = enAire;
            return punta;
        }

        trazar(ctx, trazos, p) {
            const largos = trazos.map(largoDe), total = largos.reduce((a, b) => a + b, 0) || 1;
            let falta = total * p, punta = null;
            ctx.beginPath();
            for (let k = 0; k < trazos.length && falta > 0; k++) {
                const t = trazos[k];
                ctx.moveTo(t[0][0], t[0][1]); punta = t[0];
                for (let j = 1; j < t.length; j++) {
                    const d = Math.hypot(t[j][0] - t[j - 1][0], t[j][1] - t[j - 1][1]);
                    if (d >= falta) {
                        const q = falta / (d || 1);
                        punta = [lerp(t[j - 1][0], t[j][0], q), lerp(t[j - 1][1], t[j][1], q)];
                        ctx.lineTo(punta[0], punta[1]); falta = 0; break;
                    }
                    ctx.lineTo(t[j][0], t[j][1]); falta -= d; punta = t[j];
                }
            }
            ctx.stroke();
            return punta;
        }

        pintarIcono(ctx, s, el, p) {
            if (esBanco(el.icono)) return this.pintarBanco(ctx, s, el, p);
            const ic = (window.ICONOS_PRESENTACION || {})[el.icono];
            if (!ic) return null;
            const k = Math.min(el.w, el.h) / 100, dx = (el.w - 100 * k) / 2, dy = (el.h - 100 * k) / 2;
            const trazos = ic.d.map(d => muestrear(d).map(([x, y]) => [dx + x * k, dy + y * k]));
            ctx.lineCap = 'round'; ctx.lineJoin = 'round';
            ctx.strokeStyle = el.color || this.colorTexto(s);
            ctx.lineWidth = (el.grosor || 3) * k;
            const puntaR = el.relleno && p > 0.75 ? this.rellenar(ctx, trazos, el, p >= 1 ? 1 : (p - 0.75) / 0.25) : null;
            let punta = this.trazar(ctx, trazos, p >= 1 ? 1 : lim(p / 0.85, 0, 1));
            if (puntaR && p >= 0.85) punta = puntaR;
            return p >= 1 ? null : punta;
        }

        pintarForma(ctx, s, el, p) {
            const trazos = trazosForma(el), color = el.color || this.colorTexto(s);
            const cerrada = !['linea', 'flecha'].includes(el.forma);
            const puntaR = cerrada && el.relleno && p > 0.6 ? this.rellenar(ctx, trazos, el, p >= 1 ? 1 : (p - 0.6) / 0.4) : null;
            let punta = null;
            if ((el.grosor || 0) > 0) {
                ctx.strokeStyle = color; ctx.lineWidth = el.grosor; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
                punta = this.trazar(ctx, trazos, p >= 1 ? 1 : lim(p / 0.7, 0, 1));
            }
            if (puntaR && p >= 0.7) punta = puntaR;
            if (el.texto) {
                const q = p >= 1 ? 1 : lim((p - 0.6) / 0.4, 0, 1);
                if (q > 0) {
                    const alto = el.forma === 'globo' ? el.h * 0.78 : el.h, margen = Math.min(el.w, alto) * 0.12;
                    const puntaT = this.pintarTexto(ctx, s, {...el, fondo: '', alinear: 'center'}, q,
                        {x: margen, y: margen, w: el.w - 2 * margen, h: alto - 2 * margen, alinear: 'center', centrarV: true, sinFondo: true});
                    if (q < 1 && puntaT) punta = puntaT;
                }
            }
            return p >= 1 ? null : punta;
        }

        // Relleno de una forma o un dibujo con su estilo de pintado; q es el avance (0..1). Devuelve la punta de la
        // mano mientras pinta (o null).
        rellenar(ctx, trazos, el, q) {
            if (q <= 0 || this.efecto(el) === 'trazo') return null;      // «solo el contorno»: sin relleno
            const estilo = el.pintado || 'liso', aMano = this.efecto(el) === 'contorno';
            const camino = () => { ctx.beginPath(); trazos.forEach(t => { ctx.moveTo(t[0][0], t[0][1]); t.forEach(z => ctx.lineTo(z[0], z[1])); ctx.closePath(); }); };
            const xs = trazos.flat().map(z => z[0]), ys = trazos.flat().map(z => z[1]);
            const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys), bw = x1 - x0, bh = y1 - y0;
            let punta = null;
            ctx.save();
            ctx.fillStyle = el.relleno; ctx.strokeStyle = el.relleno; ctx.lineCap = 'round'; ctx.lineJoin = 'round';
            if (estilo === 'liso') {
                if (q < 1 && aMano) { punta = recorteZigzag(ctx, x0 - 4, y0 - 4, bw + 8, bh + 8, q, Math.max(2, Math.min(6, Math.round(bh / 80)))); }
                else ctx.globalAlpha *= q >= 1 ? 1 : q;
                camino(); ctx.fill('evenodd');
            } else if (estilo === 'acuarela') {
                camino(); ctx.clip('evenodd');
                if (q < 1) { ctx.beginPath(); ctx.arc(x0 + bw / 2, y0 + bh / 2, Math.hypot(bw, bh) * 0.55 * salir(q), 0, 2 * Math.PI); ctx.clip(); }
                const al = Math.max(3, Math.min(bw, bh) * 0.03);
                [[0, 0, 0.45], [al, -al, 0.25], [-al, al * 0.6, 0.25], [al * 0.4, al, 0.2]].forEach(([dx, dy, a]) => {
                    ctx.save(); ctx.globalAlpha *= a; ctx.translate(dx, dy); camino(); ctx.fill('evenodd'); ctx.restore();
                });
                ctx.globalAlpha *= 0.35; ctx.lineWidth = al * 1.4; camino(); ctx.stroke();
            } else {
                camino(); ctx.clip('evenodd');
                if (estilo === 'rayado') {
                    const paso = Math.max(9, Math.min(bw, bh) / 14), lineas = [];
                    for (let c = x0 + y0; c <= x1 + y1 + paso; c += paso) lineas.push([[c - y0, y0 - 2], [c - y1, y1 + 2]]);
                    ctx.lineWidth = Math.max(2.5, paso * 0.32);
                    punta = this.trazar(ctx, lineas, q);
                } else {        // crayón: garabatos de lado a lado
                    const g = lim(Math.min(bw, bh) / 7, 8, 28), rnd = azar(el.id || 'x'), puntos = [];
                    let fila = 0;
                    for (let y = y0 + g * 0.4; y <= y1 + g * 0.3; y += g * 0.7, fila++) {
                        const xsF = []; for (let x = x0 - g * 0.3; x <= x1 + g * 0.3; x += g * 0.9) xsF.push(x);
                        if (fila % 2) xsF.reverse();
                        xsF.forEach((x, k) => puntos.push([x + (rnd() - 0.5) * g * 0.5, y + (k % 2 ? -1 : 1) * g * 0.45 + (rnd() - 0.5) * g * 0.3]));
                    }
                    ctx.globalAlpha *= 0.9; ctx.lineWidth = g * 1.15;
                    punta = this.trazar(ctx, [puntos], q);
                }
            }
            ctx.restore();
            return q >= 1 ? null : punta;
        }

        // Qué dice el personaje en el momento t: la boca (visema) y cuánto del texto ya dijo (para el globo).
        hablaEn(s, el, t) {
            const quieto = {v: el.gesto === 'sonrisa' ? 'sonrisa' : 'reposo', dicho: null};
            if (t == null) return quieto;
            const paso = this.pasos.find(q => q.tipo === 'escena' && this.c.escenas[q.i] === s);
            const j = s.elementos.indexOf(el), tm = paso && paso.tiempos[j];
            if (!tm || t < tm.fin) return quieto;
            const texto = (el.habla || '').trim(), propia = el.voz && tm.h0 != null;
            // El globo se puede ir solo cuando termina de hablar.
            if (el.globo_fin && tm.h1 != null && t >= tm.h1 + 0.7) return quieto;
            if (tm.h0 != null && !propia) {            // sin voz grabada: sigue el texto, letra por letra
                if (t >= tm.h1) return Object.assign(quieto, {dicho: texto.length ? 1 : null});
                const k = Math.floor((t - tm.h0) * LETRAS_POR_SEG);
                if (k >= texto.length) return Object.assign(quieto, {dicho: 1});
                return {v: visemaDe(texto[k]), dicho: k / Math.max(1, texto.length)};
            }
            const id = propia ? el.voz : s.voz, e = id && (this.envolventes || {})[id];
            const voz = propia ? tm.h1 - tm.h0 : id ? (this.op.duracionAudio[id] || (e && e.dur) || 0) : 0;
            const u = t - (propia ? tm.h0 : paso.anim);
            if (!voz || u < 0 || u > voz) return Object.assign(quieto, {dicho: voz && u > voz && texto ? 1 : null});
            const q = u / voz, dicho = texto ? q : null;
            let nivel = 0.6;
            if (e) { const i = Math.min(e.env.length - 1, Math.floor(u / 0.025)); nivel = (e.env[i] + e.env[Math.max(0, i - 1)]) / 2; }
            if (nivel < 0.12) return {v: 'reposo', dicho};
            if (texto) {
                const v = visemaDe(texto[Math.min(texto.length - 1, Math.floor(q * texto.length))]);
                if (v !== 'reposo') return {v, dicho};
            }
            // Solo con el volumen: más fuerte, más abierta (cambia cada ~90 ms para que no se vea fija).
            const turno = Math.floor(u / 0.09) % 3;
            return {v: nivel > 0.7 ? ['a', 'o', 'a'][turno] : nivel > 0.4 ? ['e', 'o', 'a'][turno] : ['e', 'l', 'mbp'][turno], dicho};
        }

        bocaImg(el, v) {
            const estilo = el.boca === 'ilustrada' ? 'ilustrada' : 'caricatura', img = (this.extras || {})['b:' + estilo + ':' + v];
            const tono = el.labios || (PERSONAJES[el.personaje] || {}).l || 'claro';
            if (!img || !TONOS_LABIOS[tono]) return img;
            const clave = estilo + v + tono;
            this.tintes = this.tintes || {};
            if (!this.tintes[clave]) {             // labios más oscuros: se multiplica por el tono (funciona en todo navegador)
                const cv = document.createElement('canvas'); cv.width = img.naturalWidth; cv.height = img.naturalHeight;
                const x = cv.getContext('2d');
                x.drawImage(img, 0, 0); x.globalCompositeOperation = 'multiply'; x.fillStyle = TONOS_LABIOS[tono];
                x.fillRect(0, 0, cv.width, cv.height); x.globalCompositeOperation = 'destination-in'; x.drawImage(img, 0, 0);
                this.tintes[clave] = cv;
            }
            return this.tintes[clave];
        }

        pintarPersonaje(ctx, s, el) {
            const quien = this.pose && PERSONAJES[this.pose] ? this.pose : el.personaje, otra = quien !== el.personaje;
            if (!((('p:' + quien) in this.extras))) this.cargarImg('p:' + quien, urlPersonaje(quien)).then(() => this.op.alCargar && this.op.alCargar());
            const img = this.extras['p:' + quien] || this.extras['p:' + el.personaje], lado = Math.min(el.w, el.h);
            const ox = (el.w - lado) / 2, oy = el.h - lado;           // abajo y centrado en su cuadro
            if (!img) { ctx.fillStyle = 'rgba(148,163,184,0.25)'; ctx.fillRect(0, 0, el.w, el.h); return null; }
            ctx.drawImage(img, ox, oy, lado, lado);
            const def = (PERSONAJES[quien] || {}).b || [0.5, 0.4, 0.09];
            const bx = el.bx == null || otra ? def[0] : el.bx, by = el.by == null || otra ? def[1] : el.by, bw = el.bw == null || otra ? def[2] : el.bw;
            const dice = this.hablaEn(s, el, this.tActual);
            const boca = this.bocaImg(el, dice.v) || this.bocaImg(el, 'reposo');
            if (boca) {
                const w = bw * lado, h = w * (boca.height || boca.naturalHeight) / (boca.width || boca.naturalWidth);
                ctx.drawImage(boca, ox + bx * lado - w / 2, oy + by * lado - h / 2, w, h);
            }
            if (el.globo && dice.dicho != null && (el.habla || '').trim()) {
                // El dibujo puede ir volteado, pero el globo y su texto se leen al derecho.
                ctx.save();
                if (el.espejo_h) { ctx.translate(el.w, 0); ctx.scale(-1, 1); }
                this.pintarGlobo(ctx, s, el, dice.dicho, ox, oy, lado);
                ctx.restore();
            }
            return null;
        }

        // Globo de diálogo junto a la cabeza; el texto aparece a medida que lo dice.
        pintarGlobo(ctx, s, el, dicho, ox, oy, lado) {
            const texto = el.habla.trim(), tam = Math.max(22, Math.min(40, lado * 0.075));
            ctx.save();
            ctx.font = `600 ${tam}px ${familia(el.fuente, this.c.tema.fuente)}`;
            const ancho = el.globo_w ? lim(el.globo_w, 200, 900) : Math.max(260, Math.min(620, lado * 1.25));
            const lineas = partirLineas(ctx, texto, ancho - tam * 1.4);
            const alto = lineas.length * tam * 1.25 + tam * 1.1;
            const izquierda = el.x + el.w * 0.6 + ancho > ANCHO && el.x - ancho * 0.4 > 0;
            const gx = izquierda ? ox + lado * 0.4 - ancho : ox + lado * 0.6, gy = oy + lado * 0.1 - alto;
            const tx = ox + lado * 0.5 + (izquierda ? -lado * 0.06 : lado * 0.06), ty = oy + lado * 0.18;
            ctx.fillStyle = '#ffffff'; ctx.strokeStyle = '#1f2937'; ctx.lineWidth = Math.max(2, tam * 0.1); ctx.lineJoin = 'round';
            ctx.beginPath();
            const r = tam * 0.6;
            ctx.moveTo(gx + r, gy); ctx.arcTo(gx + ancho, gy, gx + ancho, gy + alto, r); ctx.arcTo(gx + ancho, gy + alto, gx, gy + alto, r);
            const cola = izquierda ? gx + ancho - r * 2.2 : gx + r * 2.2;
            ctx.lineTo(cola + (izquierda ? 0 : tam * 0.9), gy + alto); ctx.lineTo(tx, ty); ctx.lineTo(cola - (izquierda ? tam * 0.9 : 0), gy + alto);
            ctx.arcTo(gx, gy + alto, gx, gy, r); ctx.arcTo(gx, gy, gx + ancho, gy, r); ctx.closePath();
            ctx.fill(); ctx.stroke();
            let quedan = Math.ceil(dicho * texto.length);
            ctx.fillStyle = '#1f2937'; ctx.textBaseline = 'top';
            lineas.forEach((ln, n) => {
                if (quedan <= 0) return;
                ctx.fillText(ln.slice(0, quedan), gx + tam * 0.7, gy + tam * 0.55 + n * tam * 1.25);
                quedan -= ln.length + 1;
            });
            ctx.restore();
        }

        pintarImagen(ctx, el, p, contorno) {
            const img = this.imagenes[el.imagen];
            if (!img) {
                ctx.fillStyle = 'rgba(148,163,184,0.25)'; ctx.fillRect(0, 0, el.w, el.h); return null;
            }
            // Cabe en su cuadro sin deformarse.
            const k = Math.min(el.w / img.naturalWidth, el.h / img.naturalHeight);
            const w = img.naturalWidth * k, h = img.naturalHeight * k, x = (el.w - w) / 2, y = (el.h - h) / 2;
            const soloTrazo = this.efecto(el) === 'trazo';
            if (p >= 1 && !soloTrazo) { ctx.drawImage(img, x, y, w, h); return null; }
            if (!(el.imagen in this.bocetos)) this.bocetos[el.imagen] = bocetoDe(img);
            const boceto = this.bocetos[el.imagen];
            if (soloTrazo) {
                // Solo el contorno: queda el boceto (el color lo pone después otro paso, «la mano lo pinta»).
                ctx.save();
                const punta = p >= 1 ? null : recorteZigzag(ctx, x, y, w, h, p / 0.95, 6);
                if (boceto) ctx.drawImage(boceto, x, y, w, h); else { ctx.globalAlpha *= 0.35; ctx.drawImage(img, x, y, w, h); }
                ctx.restore();
                return p < 0.95 ? punta : null;
            }
            if (contorno) {
                // Primero el contorno (boceto) y después la mano la colorea por encima.
                const filas = 6;
                ctx.save();
                let punta = recorteZigzag(ctx, x, y, w, h, p / 0.45, filas);
                if (boceto) ctx.drawImage(boceto, x, y, w, h); else { ctx.globalAlpha *= 0.35; ctx.drawImage(img, x, y, w, h); }
                ctx.restore();
                if (p > 0.45) {
                    ctx.save(); punta = recorteZigzag(ctx, x, y, w, h, (p - 0.45) / 0.5, filas); ctx.drawImage(img, x, y, w, h); ctx.restore();
                }
                return p < 0.95 ? punta : null;
            }
            const fase = lim(p / 0.7, 0, 1), filas = 7;
            // La mano barre la imagen en zigzag dejando el boceto; al final aparece el color.
            const avance = fase * filas, fila = Math.min(filas - 1, Math.floor(avance)), dentro = avance - fila;
            const altoFila = h / filas;
            ctx.save();
            ctx.beginPath();
            ctx.rect(x, y, w, altoFila * fila);
            const ida = fila % 2 === 0;
            ctx.rect(ida ? x : x + w * (1 - dentro), y + altoFila * fila, w * dentro, altoFila);
            ctx.clip();
            if (boceto) ctx.drawImage(boceto, x, y, w, h);
            else { ctx.globalAlpha *= 0.35; ctx.drawImage(img, x, y, w, h); }
            ctx.restore();
            if (p > 0.7) { ctx.save(); ctx.globalAlpha *= (p - 0.7) / 0.3; ctx.drawImage(img, x, y, w, h); ctx.restore(); }
            if (fase >= 1) return [x + w * 0.5, y + h * 0.5];
            return [ida ? x + w * dentro : x + w * (1 - dentro), y + altoFila * (fila + 0.6)];
        }

        // Dónde empieza cada escena (para «anterior» y «siguiente»).
        inicioEscena(i) {
            const p = this.pasos.find(q => q.tipo === 'escena' && q.i === i);
            return p ? p.ini : 0;
        }
        finAnimacion(i) {
            const p = this.pasos.find(q => q.tipo === 'escena' && q.i === i);
            return p ? p.finAnim : 0;
        }
        escenaEn(t) {
            const p = this.pasos[this.pasoEn(t)];
            return p && p.tipo === 'escena' ? p.i : p && p.ref != null ? p.ref : (p && p.final ? this.c.escenas.length - 1 : 0);
        }
    }

    MotorPresentacion.ANCHO = ANCHO;
    MotorPresentacion.ALTO = ALTO;
    MotorPresentacion.FAMILIAS = FAMILIAS;
    MotorPresentacion.familia = familia;
    MotorPresentacion.partirLineas = partirLineas;
    MotorPresentacion.svgMano = svgMano;
    MotorPresentacion.MANOS_IMAGEN = MANOS_IMAGEN;
    MotorPresentacion.urlMano = urlMano;
    MotorPresentacion.urlBanco = urlBanco;
    MotorPresentacion.PERSONAJES = PERSONAJES;
    MotorPresentacion.POSES_MANO = POSES_MANO;
    MotorPresentacion.svgPose = svgPose;
    MotorPresentacion.urlPose = urlPose;
    MotorPresentacion.urlPersonaje = urlPersonaje;
    MotorPresentacion.duracionHabla = duracionHabla;
    window.MotorPresentacion = MotorPresentacion;
})();
