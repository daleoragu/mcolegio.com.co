/* Íconos de línea para Mis presentaciones (dibujados para mcolegio). Cada ícono es una lista de trazos SVG en un
   cuadro de 100 × 100; la mano de la pizarra los recorre en ese orden. */
(function () {
    function c(cx, cy, r) {               // círculo como trazo
        return `M${cx - r} ${cy} A${r} ${r} 0 1 0 ${cx + r} ${cy} A${r} ${r} 0 1 0 ${cx - r} ${cy}`;
    }
    function e(cx, cy, rx, ry, rot) {     // elipse (girada rot grados)
        const a = rot * Math.PI / 180, dx = rx * Math.cos(a), dy = rx * Math.sin(a);
        const p1 = [cx - dx, cy - dy], p2 = [cx + dx, cy + dy];
        return `M${p1[0].toFixed(2)} ${p1[1].toFixed(2)} A${rx} ${ry} ${rot} 1 0 ${p2[0].toFixed(2)} ${p2[1].toFixed(2)} ` +
               `A${rx} ${ry} ${rot} 1 0 ${p1[0].toFixed(2)} ${p1[1].toFixed(2)}`;
    }
    const rayos = (cx, cy, r1, r2, n) => Array.from({length: n}, (_, k) => {
        const a = 2 * Math.PI * k / n;
        return `M${(cx + r1 * Math.cos(a)).toFixed(1)} ${(cy + r1 * Math.sin(a)).toFixed(1)} L${(cx + r2 * Math.cos(a)).toFixed(1)} ${(cy + r2 * Math.sin(a)).toFixed(1)}`;
    });
    window.ICONOS_PRESENTACION = {
        // Escuela
        libro: {t: 'Libro', g: 'Escuela', d: ['M50 24 C40 16 24 16 12 20 L12 80 C24 76 40 76 50 84 C60 76 76 76 88 80 L88 20 C76 16 60 16 50 24 Z', 'M50 24 L50 84', 'M20 34 C28 32 36 32 42 36', 'M58 36 C64 32 72 32 80 34']},
        lapiz: {t: 'Lápiz', g: 'Escuela', d: ['M18 82 L24 62 L68 18 L82 32 L38 76 Z', 'M24 62 L38 76', 'M62 24 L76 38', 'M18 82 L30 79']},
        birrete: {t: 'Graduación', g: 'Escuela', d: ['M6 40 L50 20 L94 40 L50 60 Z', 'M26 50 L26 70 C26 80 74 80 74 70 L74 50', 'M86 44 L86 66', 'M82 66 L90 66 L88 74 L84 74 Z']},
        colegio: {t: 'Colegio', g: 'Escuela', d: ['M8 88 L92 88', 'M18 88 L18 44 L82 44 L82 88', 'M10 44 L50 16 L90 44', 'M42 88 L42 66 L58 66 L58 88', 'M26 54 L36 54 L36 64 L26 64 Z', 'M64 54 L74 54 L74 64 L64 64 Z', 'M50 16 L50 4 L62 8 L50 12']},
        calculadora: {t: 'Calculadora', g: 'Escuela', d: ['M24 8 L76 8 L76 92 L24 92 Z', 'M32 16 L68 16 L68 34 L32 34 Z', 'M34 48 L42 48', 'M48 48 L56 48', 'M62 48 L66 48', 'M34 62 L42 62', 'M48 62 L56 62', 'M62 62 L66 62', 'M34 76 L42 76', 'M48 76 L66 76']},
        calendario: {t: 'Calendario', g: 'Escuela', d: ['M12 20 L88 20 L88 88 L12 88 Z', 'M12 38 L88 38', 'M30 10 L30 28', 'M70 10 L70 28', 'M26 52 L34 52', 'M46 52 L54 52', 'M66 52 L74 52', 'M26 70 L34 70', 'M46 70 L54 70']},
        reloj: {t: 'Reloj', g: 'Escuela', d: [c(50, 50, 40), 'M50 26 L50 50 L68 60', 'M50 14 L50 18', 'M86 50 L82 50', 'M50 86 L50 82', 'M14 50 L18 50']},
        reloj_arena: {t: 'Reloj de arena', g: 'Escuela', d: ['M24 10 L76 10', 'M24 90 L76 90', 'M30 10 C30 38 50 42 50 50 C50 58 30 62 30 90', 'M70 10 C70 38 50 42 50 50 C50 58 70 62 70 90', 'M38 82 L62 82']},
        computador: {t: 'Computador', g: 'Escuela', d: ['M12 16 L88 16 L88 66 L12 66 Z', 'M50 66 L50 82', 'M34 84 L66 84']},
        correo: {t: 'Correo', g: 'Escuela', d: ['M12 26 L88 26 L88 76 L12 76 Z', 'M12 26 L50 56 L88 26']},
        // Ideas
        bombilla: {t: 'Bombilla', g: 'Ideas', d: ['M50 14 C33 14 22 27 22 41 C22 53 30 59 34 67 L34 74 L66 74 L66 67 C70 59 78 53 78 41 C78 27 67 14 50 14 Z', 'M38 82 L62 82', 'M42 90 L58 90', 'M44 58 L50 48 L56 58', 'M50 48 L50 74']},
        pregunta: {t: 'Pregunta', g: 'Ideas', d: ['M32 32 C32 14 68 12 68 32 C68 48 50 48 50 64 L50 70', 'M50 84 L50 88']},
        exclamacion: {t: 'Atención', g: 'Ideas', d: ['M50 12 L50 66', 'M50 82 L50 88']},
        dialogo: {t: 'Diálogo', g: 'Ideas', d: ['M12 18 L88 18 L88 64 L44 64 L26 84 L30 64 L12 64 Z', 'M26 34 L74 34', 'M26 48 L60 48']},
        objetivo: {t: 'Objetivo', g: 'Ideas', d: [c(46, 54, 36), c(46, 54, 22), c(46, 54, 8), 'M46 54 L86 14', 'M76 12 L88 12 L88 24']},
        trofeo: {t: 'Trofeo', g: 'Ideas', d: ['M30 14 L70 14 L70 36 C70 52 60 60 50 60 C40 60 30 52 30 36 Z', 'M30 22 C16 22 16 42 32 44', 'M70 22 C84 22 84 42 68 44', 'M50 60 L50 76', 'M34 88 L66 88 L62 76 L38 76 Z']},
        estrella: {t: 'Estrella', g: 'Ideas', d: ['M50 8 L61 38 L93 38 L67 57 L77 89 L50 70 L23 89 L33 57 L7 38 L39 38 Z']},
        corazon: {t: 'Corazón', g: 'Ideas', d: ['M50 86 C20 64 8 46 14 30 C20 14 40 12 50 28 C60 12 80 14 86 30 C92 46 80 64 50 86 Z']},
        check: {t: 'Correcto', g: 'Ideas', d: ['M16 52 L40 76 L86 24']},
        equis: {t: 'Incorrecto', g: 'Ideas', d: ['M22 22 L78 78', 'M78 22 L22 78']},
        rayo: {t: 'Rayo', g: 'Ideas', d: ['M56 6 L24 54 L48 54 L40 94 L76 42 L52 42 Z']},
        bandera: {t: 'Meta', g: 'Ideas', d: ['M24 92 L24 8', 'M24 10 L80 10 L68 28 L80 46 L24 46']},
        carita: {t: 'Carita feliz', g: 'Ideas', d: [c(50, 50, 40), 'M36 40 L36 44', 'M64 40 L64 44', 'M32 60 C40 72 60 72 68 60']},
        engranaje: {t: 'Engranaje', g: 'Ideas', d: [c(50, 50, 26), c(50, 50, 10), ...rayos(50, 50, 26, 38, 8)]},
        // Personas
        persona: {t: 'Persona', g: 'Personas', d: [c(50, 28, 15), 'M20 92 C20 62 34 50 50 50 C66 50 80 62 80 92']},
        grupo: {t: 'Grupo', g: 'Personas', d: [c(32, 34, 12), c(68, 34, 12), 'M8 88 C8 64 18 54 32 54 C42 54 48 58 50 64', 'M50 64 C52 58 58 54 68 54 C82 54 92 64 92 88']},
        casa: {t: 'Casa', g: 'Personas', d: ['M12 50 L50 16 L88 50', 'M22 42 L22 88 L78 88 L78 42', 'M42 88 L42 62 L58 62 L58 88']},
        dinero: {t: 'Moneda', g: 'Personas', d: [c(50, 50, 40), 'M60 36 C56 28 40 28 40 40 C40 50 60 48 60 60 C60 72 42 72 38 64', 'M50 22 L50 78']},
        // Ciencia
        atomo: {t: 'Átomo', g: 'Ciencia', d: [e(50, 50, 42, 14, 0), e(50, 50, 42, 14, 60), e(50, 50, 42, 14, -60), c(50, 50, 5)]},
        matraz: {t: 'Matraz', g: 'Ciencia', d: ['M38 10 L62 10', 'M43 10 L43 40 L18 84 C16 88 18 92 22 92 L78 92 C82 92 84 88 82 84 L57 40 L57 10', 'M27 70 L73 70']},
        lupa: {t: 'Lupa', g: 'Ciencia', d: [c(42, 40, 26), 'M61 59 L88 86']},
        cohete: {t: 'Cohete', g: 'Ciencia', d: ['M50 6 C64 20 66 44 62 68 L38 68 C34 44 36 20 50 6 Z', c(50, 32, 7), 'M38 54 L26 74 L38 70', 'M62 54 L74 74 L62 70', 'M44 74 L50 92 L56 74']},
        planeta: {t: 'Planeta', g: 'Ciencia', d: [c(50, 50, 24), e(50, 50, 44, 12, -20)]},
        globo_terraqueo: {t: 'Mundo', g: 'Ciencia', d: [c(50, 50, 40), 'M10 50 L90 50', 'M50 10 C30 30 30 70 50 90', 'M50 10 C70 30 70 70 50 90', 'M17 30 L83 30', 'M17 70 L83 70']},
        graficas: {t: 'Gráfica', g: 'Ciencia', d: ['M12 88 L90 88', 'M12 88 L12 10', 'M24 88 L24 60 L36 60 L36 88', 'M46 88 L46 40 L58 40 L58 88', 'M68 88 L68 22 L80 22 L80 88']},
        musica: {t: 'Música', g: 'Ciencia', d: ['M42 74 L42 22 L86 14 L86 66', 'M42 32 L86 24', e(32, 74, 10, 8, -15), e(76, 66, 10, 8, -15)]},
        paleta: {t: 'Arte', g: 'Ciencia', d: ['M50 12 C26 12 10 30 10 50 C10 72 28 88 48 88 C56 88 58 82 54 76 C50 70 54 64 62 64 L72 64 C84 64 90 56 90 46 C90 26 72 12 50 12 Z', c(32, 40, 6), c(50, 28, 6), c(70, 36, 6), c(30, 62, 6)]},
        // Naturaleza
        sol: {t: 'Sol', g: 'Naturaleza', d: [c(50, 50, 18), ...rayos(50, 50, 28, 42, 8)]},
        nube: {t: 'Nube', g: 'Naturaleza', d: ['M28 72 C14 72 10 56 22 50 C20 34 40 28 48 40 C54 26 76 28 76 44 C90 44 92 72 74 72 Z']},
        arbol: {t: 'Árbol', g: 'Naturaleza', d: ['M50 60 C28 64 18 44 30 34 C28 18 46 12 54 22 C66 12 82 24 76 38 C86 50 72 66 50 60 Z', 'M50 92 L50 58', 'M50 76 L40 66', 'M50 70 L60 62']},
        hoja: {t: 'Hoja', g: 'Naturaleza', d: ['M18 82 C18 42 48 16 86 14 C84 52 60 82 18 82 Z', 'M18 82 L62 38']},
        gota: {t: 'Gota', g: 'Naturaleza', d: ['M50 10 C50 10 22 46 22 62 C22 78 34 90 50 90 C66 90 78 78 78 62 C78 46 50 10 50 10 Z']},
        montana: {t: 'Montaña', g: 'Naturaleza', d: ['M6 84 L38 30 L56 58 L68 42 L94 84 Z', 'M30 44 L38 30 L46 44']},
        ubicacion: {t: 'Ubicación', g: 'Naturaleza', d: ['M50 92 C50 92 22 60 22 38 C22 22 34 10 50 10 C66 10 78 22 78 38 C78 60 50 92 50 92 Z', c(50, 38, 10)]},
        // Flechas
        flecha_derecha: {t: 'Flecha', g: 'Flechas', d: ['M10 50 L84 50', 'M62 28 L86 50 L62 72']},
        flecha_curva: {t: 'Flecha curva', g: 'Flechas', d: ['M12 72 C22 30 66 20 84 46', 'M70 42 L84 46 L86 32']},
        flecha_circular: {t: 'Ciclo', g: 'Flechas', d: ['M82 50 A32 32 0 1 1 64 21', 'M54 12 L66 20 L58 32']},
        subir: {t: 'Subir', g: 'Flechas', d: ['M14 80 L38 52 L56 66 L86 26', 'M70 24 L88 24 L88 42']},
    };
})();
