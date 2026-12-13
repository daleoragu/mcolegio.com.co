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
        atomo: {t: 'Átomo', g: 'Ciencias', d: [e(50, 50, 42, 14, 0), e(50, 50, 42, 14, 60), e(50, 50, 42, 14, -60), c(50, 50, 5)]},
        matraz: {t: 'Matraz', g: 'Ciencias', d: ['M38 10 L62 10', 'M43 10 L43 40 L18 84 C16 88 18 92 22 92 L78 92 C82 92 84 88 82 84 L57 40 L57 10', 'M27 70 L73 70']},
        lupa: {t: 'Lupa', g: 'Ciencias', d: [c(42, 40, 26), 'M61 59 L88 86']},
        cohete: {t: 'Cohete', g: 'Ciencias', d: ['M50 6 C64 20 66 44 62 68 L38 68 C34 44 36 20 50 6 Z', c(50, 32, 7), 'M38 54 L26 74 L38 70', 'M62 54 L74 74 L62 70', 'M44 74 L50 92 L56 74']},
        planeta: {t: 'Planeta', g: 'Ciencias', d: [c(50, 50, 24), e(50, 50, 44, 12, -20)]},
        globo_terraqueo: {t: 'Mundo', g: 'Ciencias', d: [c(50, 50, 40), 'M10 50 L90 50', 'M50 10 C30 30 30 70 50 90', 'M50 10 C70 30 70 70 50 90', 'M17 30 L83 30', 'M17 70 L83 70']},
        graficas: {t: 'Gráfica', g: 'Ciencias', d: ['M12 88 L90 88', 'M12 88 L12 10', 'M24 88 L24 60 L36 60 L36 88', 'M46 88 L46 40 L58 40 L58 88', 'M68 88 L68 22 L80 22 L80 88']},
        musica: {t: 'Música', g: 'Artes', d: ['M42 74 L42 22 L86 14 L86 66', 'M42 32 L86 24', e(32, 74, 10, 8, -15), e(76, 66, 10, 8, -15)]},
        paleta: {t: 'Arte', g: 'Artes', d: ['M50 12 C26 12 10 30 10 50 C10 72 28 88 48 88 C56 88 58 82 54 76 C50 70 54 64 62 64 L72 64 C84 64 90 56 90 46 C90 26 72 12 50 12 Z', c(32, 40, 6), c(50, 28, 6), c(70, 36, 6), c(30, 62, 6)]},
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

        // Matemáticas
        regla: {t: 'Regla', g: 'Matemáticas', d: ['M8 62 L92 62 L92 84 L8 84 Z', 'M18 62 L18 70', 'M28 62 L28 74', 'M38 62 L38 70', 'M48 62 L48 74', 'M58 62 L58 70', 'M68 62 L68 74', 'M78 62 L78 70']},
        compas: {t: 'Compás', g: 'Matemáticas', d: [c(50, 20, 7), 'M50 6 L50 13', 'M46 26 L22 88', 'M54 26 L78 88', 'M33 60 L67 60', 'M78 88 L80 94']},
        transportador: {t: 'Transportador', g: 'Matemáticas', d: ['M10 76 A40 40 0 0 1 90 76 Z', 'M30 76 A20 20 0 0 1 70 76', 'M50 36 L50 44', 'M22 48 L27 53', 'M78 48 L73 53', 'M50 76 L72 42']},
        operaciones: {t: 'Operaciones (+ − × ÷)', g: 'Matemáticas', d: ['M30 14 L30 42', 'M16 28 L44 28', 'M56 28 L84 28', 'M18 60 L42 84', 'M42 60 L18 84', 'M56 72 L84 72', c(70, 61, 3), c(70, 83, 3)]},
        fraccion: {t: 'Fracciones', g: 'Matemáticas', d: [c(50, 50, 38), 'M50 12 L50 88', 'M12 50 L88 50', 'M50 50 L77 23', 'M58 30 L66 36', 'M62 24 L72 32']},
        barras: {t: 'Gráfica de barras', g: 'Matemáticas', d: ['M10 10 L10 88 L90 88', 'M22 88 L22 60 L34 60 L34 88', 'M44 88 L44 40 L56 40 L56 88', 'M66 88 L66 22 L78 22 L78 88']},
        torta: {t: 'Gráfica circular', g: 'Matemáticas', d: [c(50, 50, 38), 'M50 50 L50 12', 'M50 50 L84 66', 'M50 50 L22 76']},
        plano: {t: 'Plano cartesiano', g: 'Matemáticas', d: ['M50 8 L50 92', 'M8 50 L92 50', 'M44 14 L50 8 L56 14', 'M86 44 L92 50 L86 56', 'M16 84 C34 80 46 34 84 18']},
        figuras: {t: 'Figuras geométricas', g: 'Matemáticas', d: [c(28, 30, 16), 'M58 14 L88 14 L88 44 L58 44 Z', 'M12 86 L30 56 L48 86 Z', 'M60 60 L88 60 L80 86 L52 86 Z']},
        cubo: {t: 'Cubo', g: 'Matemáticas', d: ['M18 34 L58 34 L58 86 L18 86 Z', 'M18 34 L40 14 L82 14 L58 34', 'M82 14 L82 64 L58 86']},
        pi: {t: 'Número pi', g: 'Matemáticas', d: ['M16 32 C22 24 30 22 40 22 L86 22', 'M38 22 L30 84', 'M66 22 L64 74 C64 84 76 86 82 78']},
        abaco: {t: 'Ábaco', g: 'Matemáticas', d: ['M12 12 L88 12 L88 88 L12 88 Z', 'M12 32 L88 32', 'M12 52 L88 52', 'M12 72 L88 72', c(26, 32, 6), c(40, 32, 6), c(68, 52, 6), c(28, 72, 6), c(42, 72, 6), c(56, 72, 6)]},
        porcentaje: {t: 'Porcentaje', g: 'Matemáticas', d: [c(28, 28, 11), c(72, 72, 11), 'M80 16 L20 84']},
        // Ciencias
        microscopio: {t: 'Microscopio', g: 'Ciencias', d: ['M24 90 L80 90', 'M34 90 C34 72 44 64 58 62', 'M42 16 L56 10 L72 46 L58 52 Z', 'M58 52 L62 62 L72 58 L68 48', 'M70 30 C86 40 86 66 70 78 L52 78']},
        iman: {t: 'Imán', g: 'Ciencias', d: ['M22 20 L22 56 C22 74 34 86 50 86 C66 86 78 74 78 56 L78 20 L62 20 L62 56 C62 64 56 70 50 70 C44 70 38 64 38 56 L38 20 Z', 'M22 34 L38 34', 'M62 34 L78 34']},
        termometro: {t: 'Termómetro', g: 'Ciencias', d: ['M42 66 L42 16 C42 6 58 6 58 16 L58 66', 'M42 66 A14 14 0 1 0 58 66', 'M50 72 L50 30', 'M64 24 L70 24', 'M64 36 L70 36', 'M64 48 L70 48']},
        celula: {t: 'Célula', g: 'Ciencias', d: [e(50, 50, 42, 30, 0), c(54, 46, 11), 'M20 58 C26 52 30 60 36 52', c(34, 34, 3), c(72, 66, 3), 'M66 30 C72 26 76 32 82 30']},
        adn: {t: 'ADN', g: 'Ciencias', d: ['M34 6 C66 30 34 70 66 94', 'M66 6 C34 30 66 70 34 94', 'M40 16 L60 16', 'M44 32 L56 32', 'M40 50 L60 50', 'M44 68 L56 68', 'M40 84 L60 84']},
        volcan: {t: 'Volcán', g: 'Ciencias', d: ['M6 90 L38 40 L46 46 L54 40 L62 46 L94 90 Z', 'M44 30 C40 22 46 16 42 8', 'M56 30 C60 22 54 16 58 8', 'M46 46 L42 62', 'M58 46 L62 60']},
        lluvia: {t: 'Lluvia', g: 'Ciencias', d: ['M24 58 C10 58 10 38 26 36 C28 20 50 16 58 28 C70 20 88 30 82 46 C92 50 88 60 78 58 Z', 'M30 70 L26 84', 'M48 70 L44 84', 'M66 70 L62 84']},
        mariposa: {t: 'Mariposa', g: 'Ciencias', d: ['M50 30 L50 78', 'M50 38 C34 14 8 20 14 42 C18 54 36 52 50 48', 'M50 38 C66 14 92 20 86 42 C82 54 64 52 50 48', 'M50 52 C36 56 24 70 32 80 C40 88 48 74 50 64', 'M50 52 C64 56 76 70 68 80 C60 88 52 74 50 64', 'M48 30 L40 16', 'M52 30 L60 16']},
        pez: {t: 'Pez', g: 'Ciencias', d: ['M18 50 C32 26 62 26 76 50 C62 74 32 74 18 50 Z', 'M76 50 L94 34 L94 66 Z', c(32, 46, 3), 'M50 34 C56 44 56 56 50 66']},
        flor: {t: 'Flor', g: 'Ciencias', d: [c(50, 32, 7), c(50, 16, 9), c(65, 27, 9), c(59, 45, 9), c(41, 45, 9), c(35, 27, 9), 'M50 54 L50 94', 'M50 76 C42 66 30 66 24 70 C32 80 42 80 50 76']},
        planta: {t: 'Planta en maceta', g: 'Ciencias', d: ['M30 64 L70 64 L64 92 L36 92 Z', 'M26 64 L74 64', 'M50 64 L50 30', 'M50 46 C40 36 26 38 22 42 C30 52 42 52 50 46', 'M50 36 C58 22 74 20 80 24 C74 36 60 38 50 36']},
        dinosaurio: {t: 'Dinosaurio', g: 'Ciencias', d: ['M8 78 C20 60 38 56 48 56 L54 40 C54 26 64 20 76 22 C88 24 90 34 84 38 L70 40 L68 56 C76 60 80 70 80 82 L70 82 L68 72 L56 74 L56 88 L46 88 L46 74 C32 74 20 78 8 78 Z', c(76, 30, 2)]},
        ciclo_agua: {t: 'Ciclo del agua', g: 'Ciencias', d: ['M6 88 L94 88', 'M10 88 C20 80 30 80 40 88', 'M60 88 L72 64 L84 88', c(20, 24, 9), 'M48 30 C40 30 40 18 50 18 C54 10 70 10 72 20 C82 20 82 30 74 30 Z', 'M30 46 L34 58', 'M28 70 L32 80', 'M62 38 L58 50', 'M70 40 L66 52']},
        // Sociales
        mapa: {t: 'Mapa', g: 'Sociales', d: ['M10 22 L36 12 L64 22 L90 12 L90 78 L64 88 L36 78 L10 88 Z', 'M36 12 L36 78', 'M64 22 L64 88', 'M18 52 C28 40 44 62 56 46 C62 38 72 44 80 40']},
        brujula: {t: 'Brújula', g: 'Sociales', d: [c(50, 50, 40), 'M50 20 L58 50 L50 80 L42 50 Z', 'M42 50 L58 50', 'M50 4 L50 10', 'M90 50 L96 50', 'M50 90 L50 96', 'M10 50 L4 50']},
        piramide: {t: 'Pirámide', g: 'Sociales', d: ['M6 86 L50 16 L94 86 Z', 'M50 16 L62 86', 'M28 52 L74 52', 'M18 70 L84 70']},
        castillo: {t: 'Castillo', g: 'Sociales', d: ['M8 88 L92 88', 'M14 88 L14 30 L24 30 L24 38 L34 38 L34 30 L44 30 L44 38 L56 38 L56 30 L66 30 L66 38 L76 38 L76 30 L86 30 L86 88', 'M40 88 L40 68 C40 56 60 56 60 68 L60 88', 'M26 52 L26 62', 'M74 52 L74 62']},
        barco: {t: 'Barco', g: 'Sociales', d: ['M8 64 L92 64 L78 84 L22 84 Z', 'M50 64 L50 8', 'M50 12 L78 34 L50 40', 'M50 18 L24 46 L50 52', 'M8 92 C18 88 28 96 38 92 C48 88 58 96 68 92 C78 88 88 96 94 92']},
        ciudad: {t: 'Ciudad', g: 'Sociales', d: ['M6 90 L94 90', 'M12 90 L12 46 L30 46 L30 90', 'M34 90 L34 18 L56 18 L56 90', 'M60 90 L60 56 L88 56 L88 90', 'M40 30 L50 30', 'M40 44 L50 44', 'M40 58 L50 58', 'M18 56 L24 56', 'M18 70 L24 70', 'M66 68 L82 68']},
        balanza: {t: 'Balanza (justicia)', g: 'Sociales', d: ['M50 12 L50 86', 'M30 88 L70 88', 'M14 26 L86 26', 'M14 26 L4 56 L24 56 Z', 'M86 26 L76 56 L96 56 Z', c(50, 12, 4)]},
        urna: {t: 'Votación', g: 'Sociales', d: ['M14 48 L86 48 L86 90 L14 90 Z', 'M36 58 L64 58', 'M32 48 L32 16 L68 16 L68 48', 'M42 30 L50 38 L60 24']},
        linea_tiempo: {t: 'Línea de tiempo', g: 'Sociales', d: ['M6 50 L94 50', c(20, 50, 5), c(50, 50, 5), c(80, 50, 5), 'M20 45 L20 24', 'M50 55 L50 76', 'M80 45 L80 24', 'M12 20 L28 20', 'M42 80 L58 80', 'M72 20 L88 20']},
        familia: {t: 'Familia', g: 'Sociales', d: [c(28, 24, 9), c(64, 22, 10), c(46, 52, 7), 'M14 88 L14 52 C14 40 42 40 42 52 L42 88', 'M48 88 L48 48 C48 34 80 34 80 48 L80 88', 'M38 88 L38 70 C38 62 54 62 54 70 L54 88']},
        // Lenguaje
        abc: {t: 'Abecedario', g: 'Lenguaje', d: ['M6 56 L34 56 L34 84 L6 84 Z', 'M36 20 L64 20 L64 48 L36 48 Z', 'M66 56 L94 56 L94 84 L66 84 Z', 'M12 78 L20 62 L28 78', 'M15 72 L25 72', 'M44 26 L44 42 L52 42 C58 42 58 34 52 34 L44 34 M44 26 L51 26 C56 26 56 34 51 34', 'M88 62 C80 56 72 62 74 70 C74 78 82 80 88 76']},
        comillas: {t: 'Cita', g: 'Lenguaje', d: ['M22 28 C12 36 12 52 22 56 C30 56 32 46 24 44', 'M52 28 C42 36 42 52 52 56 C60 56 62 46 54 44', 'M60 70 L88 70', 'M40 82 L88 82']},
        periodico: {t: 'Periódico', g: 'Lenguaje', d: ['M14 16 L86 16 L86 84 L14 84 Z', 'M22 26 L78 26', 'M22 36 L46 36 L46 58 L22 58 Z', 'M54 38 L78 38', 'M54 48 L78 48', 'M54 58 L78 58', 'M22 68 L78 68', 'M22 76 L64 76']},
        pluma_ave: {t: 'Pluma (escribir)', g: 'Lenguaje', d: ['M86 6 C50 16 30 44 22 82', 'M86 6 C82 40 58 60 30 66', 'M22 82 L14 94', 'M50 36 L62 42', 'M40 52 L52 56']},
        cuaderno: {t: 'Cuaderno', g: 'Lenguaje', d: ['M22 10 L82 10 L82 90 L22 90 Z', 'M32 10 L32 90', 'M14 22 L28 22', 'M14 38 L28 38', 'M14 54 L28 54', 'M14 70 L28 70', 'M42 30 L72 30', 'M42 42 L72 42']},
        mascara: {t: 'Teatro', g: 'Lenguaje', d: ['M12 18 C30 26 48 26 66 18 L66 46 C66 70 12 70 12 46 Z', 'M24 36 L32 36', 'M46 36 L54 36', 'M28 52 C34 58 44 58 50 52', 'M70 34 C78 34 88 30 92 26 L92 52 C92 70 72 76 62 66']},
        megafono: {t: 'Anuncio', g: 'Lenguaje', d: ['M14 40 L30 40 L70 18 L70 82 L30 60 L14 60 Z', 'M30 40 L30 60', 'M34 62 L40 86 L50 86 L46 66', 'M80 36 C86 44 86 56 80 64', 'M88 28 C98 40 98 60 88 72']},
        // Artes
        guitarra: {t: 'Guitarra', g: 'Artes', d: ['M44 56 C30 44 12 52 14 70 C16 88 42 94 52 80 C58 72 56 62 44 56 Z', c(34, 70, 6), 'M44 64 L84 20', 'M80 12 L92 24', 'M24 82 L32 74']},
        tambor: {t: 'Tambor', g: 'Artes', d: [e(50, 32, 32, 10, 0), 'M18 32 L18 72 C18 86 82 86 82 72 L82 32', 'M18 36 L34 76 L50 40 L66 78 L82 36', 'M26 8 L44 26', 'M74 8 L56 26']},
        pincel: {t: 'Pincel', g: 'Artes', d: ['M84 8 L46 52', 'M92 16 L54 60', 'M84 8 L92 16', 'M46 52 L54 60', 'M46 52 C30 54 26 68 14 88 C36 80 50 76 54 60']},
        camara: {t: 'Cámara', g: 'Artes', d: ['M10 30 L32 30 L38 20 L62 20 L68 30 L90 30 L90 80 L10 80 Z', c(50, 55, 16), c(50, 55, 7), 'M76 40 L82 40']},
        // Deportes
        balon: {t: 'Balón', g: 'Deportes', d: [c(50, 50, 40), 'M50 34 L65 45 L59 62 L41 62 L35 45 Z', 'M50 34 L50 10', 'M65 45 L88 38', 'M59 62 L72 82', 'M41 62 L28 82', 'M35 45 L12 38']},
        medalla: {t: 'Medalla', g: 'Deportes', d: ['M32 6 L44 38', 'M68 6 L56 38', c(50, 62, 24), 'M50 48 L54 58 L64 58 L56 64 L59 74 L50 68 L41 74 L44 64 L36 58 L46 58 Z']},
        silbato: {t: 'Silbato', g: 'Deportes', d: ['M14 42 L58 42 C76 42 86 54 86 66 C86 80 74 90 60 90 C48 90 40 82 38 70 L14 66 Z', c(60, 66, 6), 'M24 42 L24 30 L40 30 L40 42']},
        bicicleta: {t: 'Bicicleta', g: 'Deportes', d: [c(24, 66, 16), c(76, 66, 16), 'M24 66 L42 40 L68 40 L76 66', 'M42 40 L52 66 L68 40', 'M52 66 L24 66', 'M36 32 L48 32', 'M68 40 L64 28 L74 28']},
        // Tecnología
        celular: {t: 'Celular', g: 'Tecnología', d: ['M30 6 L70 6 L70 94 L30 94 Z', 'M30 18 L70 18', 'M30 80 L70 80', c(50, 87, 3)]},
        robot: {t: 'Robot', g: 'Tecnología', d: ['M26 30 L74 30 L74 70 L26 70 Z', c(40, 46, 6), c(60, 46, 6), 'M40 60 L60 60', 'M50 30 L50 18', c(50, 13, 5), 'M26 46 L16 46', 'M74 46 L84 46', 'M36 70 L36 88', 'M64 70 L64 88']},
        wifi: {t: 'Internet', g: 'Tecnología', d: ['M12 40 C34 18 66 18 88 40', 'M24 54 C40 38 60 38 76 54', 'M36 68 C46 58 54 58 64 68', c(50, 80, 4)]},
        codigo: {t: 'Programación', g: 'Tecnología', d: ['M10 14 L90 14 L90 86 L10 86 Z', 'M10 26 L90 26', 'M34 44 L22 56 L34 68', 'M66 44 L78 56 L66 68', 'M56 40 L44 72']},
        // Ajedrez
        ajedrez_peon: {t: 'Peón', g: 'Ajedrez', d: [c(50, 28, 11), 'M42 38 C42 48 46 54 46 60 L36 78 L64 78 L54 60 C54 54 58 48 58 38', 'M26 80 L74 80 L74 90 L26 90 Z']},
        ajedrez_torre: {t: 'Torre', g: 'Ajedrez', d: ['M26 80 L74 80 L74 90 L26 90 Z', 'M34 80 L38 40 L62 40 L66 80', 'M30 40 L30 16 L40 16 L40 24 L46 24 L46 16 L54 16 L54 24 L60 24 L60 16 L70 16 L70 40 Z']},
        ajedrez_caballo: {t: 'Caballo', g: 'Ajedrez', d: ['M26 80 L74 80 L74 90 L26 90 Z', 'M32 80 C32 66 42 60 44 52 C38 54 30 58 26 52 C22 46 28 38 34 32 C40 24 48 18 56 16 L58 10 L62 18 C72 24 74 40 70 56 C68 66 68 72 68 80', c(50, 30, 2)]},
        ajedrez_alfil: {t: 'Alfil', g: 'Ajedrez', d: ['M26 80 L74 80 L74 90 L26 90 Z', 'M38 80 C36 68 40 60 44 56 L56 56 C60 60 64 68 62 80', 'M50 16 C38 26 36 42 44 56 L56 56 C64 42 62 26 50 16 Z', 'M55 28 L47 40', c(50, 11, 4)]},
        ajedrez_dama: {t: 'Dama', g: 'Ajedrez', d: ['M26 80 L74 80 L74 90 L26 90 Z', 'M32 80 L22 38 L38 58 L50 30 L62 58 L78 38 L68 80', c(22, 32, 4), c(50, 24, 4), c(78, 32, 4)]},
        ajedrez_rey: {t: 'Rey', g: 'Ajedrez', d: ['M26 80 L74 80 L74 90 L26 90 Z', 'M34 80 C28 60 32 48 42 46 C48 44 52 44 58 46 C68 48 72 60 66 80', 'M50 8 L50 42', 'M40 18 L60 18']},
        ajedrez_tablero: {t: 'Tablero', g: 'Ajedrez', d: ['M10 10 L90 10 L90 90 L10 90 Z', 'M30 10 L30 90', 'M50 10 L50 90', 'M70 10 L70 90', 'M10 30 L90 30', 'M10 50 L90 50', 'M10 70 L90 70']},
        // Emociones
        feliz: {t: 'Feliz', g: 'Emociones', d: [c(50, 50, 40), c(36, 40, 3), c(64, 40, 3), 'M30 58 C38 74 62 74 70 58']},
        triste: {t: 'Triste', g: 'Emociones', d: [c(50, 50, 40), c(36, 40, 3), c(64, 40, 3), 'M32 72 C40 60 60 60 68 72']},
        sorpresa: {t: 'Sorpresa', g: 'Emociones', d: [c(50, 50, 40), c(36, 38, 4), c(64, 38, 4), c(50, 66, 9)]},
        pensando: {t: 'Pensando', g: 'Emociones', d: [c(50, 50, 40), 'M30 40 L42 40', 'M58 38 L70 40', 'M38 66 L62 62', c(82, 14, 3), c(90, 6, 2)]},
        pulgar: {t: 'Bien hecho', g: 'Emociones', d: ['M14 46 L30 46 L30 88 L14 88 Z', 'M30 50 L46 46 L56 12 C64 12 68 20 66 30 L62 44 L82 44 C90 44 90 56 84 57 C90 59 90 69 82 69 C88 71 86 81 80 81 C84 85 80 91 74 91 L30 86']},
    };

    // Banco de dibujos ilustrados (imágenes de tinta, static/materiales/presentaciones/banco/<clave>.webp). Se pintan
    // del color que se elija y la mano los repasa fila por fila, solo por donde hay tinta.
    window.BANCO_PRESENTACION = {
        'banco-mat-regla': {t: 'Regla', g: 'Matemáticas'}, 'banco-mat-escuadra': {t: 'Escuadra', g: 'Matemáticas'},
        'banco-mat-compas': {t: 'Compás', g: 'Matemáticas'}, 'banco-mat-transportador': {t: 'Transportador', g: 'Matemáticas'},
        'banco-mat-calculadora': {t: 'Calculadora', g: 'Matemáticas'}, 'banco-mat-abaco': {t: 'Ábaco', g: 'Matemáticas'},
        'banco-mat-fracciones': {t: 'Fracciones (pizza)', g: 'Matemáticas'}, 'banco-mat-cubo': {t: 'Cubo', g: 'Matemáticas'},
        'banco-mat-piramide': {t: 'Pirámide', g: 'Matemáticas'}, 'banco-mat-grafica': {t: 'Gráfica que sube', g: 'Matemáticas'},
        // Ilustrados a color (c: 1): la mano hace el boceto y luego los colorea.
        'banco-c-mat-cubo': {t: 'Cubo', g: 'Matemáticas', c: 1}, 'banco-c-mat-piramide': {t: 'Pirámide', g: 'Matemáticas', c: 1},
        'banco-c-mat-abaco': {t: 'Ábaco', g: 'Matemáticas', c: 1}, 'banco-c-mat-grafica': {t: 'Gráfica que sube', g: 'Matemáticas', c: 1},
        'banco-c-mat-calculadora': {t: 'Calculadora', g: 'Matemáticas', c: 1}, 'banco-c-mat-fracciones': {t: 'Fracciones (pizza)', g: 'Matemáticas', c: 1},
        'banco-c-mat-regla': {t: 'Regla', g: 'Matemáticas', c: 1}, 'banco-c-mat-compas': {t: 'Compás', g: 'Matemáticas', c: 1},
        'banco-c-mat-escuadra': {t: 'Escuadra', g: 'Matemáticas', c: 1}, 'banco-c-mat-transportador': {t: 'Transportador', g: 'Matemáticas', c: 1},
        'banco-c-cie-celula': {t: 'Célula', g: 'Ciencias', c: 1}, 'banco-c-cie-atomo': {t: 'Átomo', g: 'Ciencias', c: 1},
        'banco-c-cie-adn': {t: 'ADN', g: 'Ciencias', c: 1}, 'banco-c-cie-iman': {t: 'Imán', g: 'Ciencias', c: 1},
        'banco-c-cie-microscopio': {t: 'Microscopio', g: 'Ciencias', c: 1}, 'banco-c-cie-tubo-ensayo': {t: 'Tubos de ensayo', g: 'Ciencias', c: 1},
        'banco-c-cie-volcan': {t: 'Volcán', g: 'Ciencias', c: 1}, 'banco-c-cie-ciclo-agua': {t: 'Ciclo del agua', g: 'Ciencias', c: 1},
        'banco-c-cie-planta': {t: 'Planta', g: 'Ciencias', c: 1}, 'banco-c-cie-planeta': {t: 'Planeta', g: 'Ciencias', c: 1},
        'banco-c-cie-mariposa': {t: 'Mariposa', g: 'Ciencias', c: 1}, 'banco-c-cie-esqueleto': {t: 'Esqueleto', g: 'Ciencias', c: 1},
        'banco-c-cie-corazon': {t: 'Corazón humano', g: 'Ciencias', c: 1}, 'banco-c-cie-sol': {t: 'Sol', g: 'Ciencias', c: 1},
        'banco-c-cie-arbol': {t: 'Árbol', g: 'Ciencias', c: 1}, 'banco-c-soc-globo': {t: 'Globo terráqueo', g: 'Sociales', c: 1},
        'banco-c-soc-mapa': {t: 'Mapa', g: 'Sociales', c: 1}, 'banco-c-soc-brujula': {t: 'Rosa de los vientos', g: 'Sociales', c: 1},
        'banco-c-soc-casa': {t: 'Casa', g: 'Sociales', c: 1}, 'banco-c-soc-iglesia': {t: 'Iglesia colonial', g: 'Sociales', c: 1},
        'banco-c-soc-montana': {t: 'Montañas y río', g: 'Sociales', c: 1}, 'banco-c-soc-familia': {t: 'Familia', g: 'Sociales', c: 1},
        'banco-c-soc-balanza': {t: 'Balanza de la justicia', g: 'Sociales', c: 1}, 'banco-c-soc-urna': {t: 'Urna de votación', g: 'Sociales', c: 1},
        'banco-c-soc-bandera': {t: 'Bandera', g: 'Sociales', c: 1}, 'banco-c-soc-bus': {t: 'Bus escolar', g: 'Sociales', c: 1},
        'banco-c-soc-campesino': {t: 'Campesino', g: 'Sociales', c: 1}, 'banco-c-len-libro': {t: 'Libro abierto', g: 'Lenguaje', c: 1},
        'banco-c-len-lapiz': {t: 'Lápiz', g: 'Lenguaje', c: 1}, 'banco-c-len-cuaderno': {t: 'Cuaderno', g: 'Lenguaje', c: 1},
        'banco-c-len-globo-dialogo': {t: 'Globo de diálogo', g: 'Lenguaje', c: 1}, 'banco-c-len-pergamino': {t: 'Pergamino', g: 'Lenguaje', c: 1},
        'banco-c-len-megafono': {t: 'Megáfono', g: 'Lenguaje', c: 1}, 'banco-c-len-biblioteca': {t: 'Biblioteca', g: 'Lenguaje', c: 1},
        'banco-c-len-sobre': {t: 'Sobre', g: 'Lenguaje', c: 1}, 'banco-c-art-paleta': {t: 'Paleta de pintor', g: 'Artes', c: 1},
        'banco-c-art-notas': {t: 'Notas musicales', g: 'Artes', c: 1}, 'banco-c-art-guitarra': {t: 'Guitarra', g: 'Artes', c: 1},
        'banco-c-art-mascaras': {t: 'Máscaras de teatro', g: 'Artes', c: 1}, 'banco-c-art-tambor': {t: 'Tambor', g: 'Artes', c: 1},
        'banco-c-dep-balon': {t: 'Balón', g: 'Deportes', c: 1}, 'banco-c-dep-trofeo': {t: 'Trofeo', g: 'Deportes', c: 1},
        'banco-c-dep-cronometro': {t: 'Cronómetro', g: 'Deportes', c: 1}, 'banco-c-dep-medalla': {t: 'Medalla', g: 'Deportes', c: 1},
        'banco-c-dep-bicicleta': {t: 'Bicicleta', g: 'Deportes', c: 1}, 'banco-c-tec-computador': {t: 'Computador', g: 'Tecnología', c: 1},
        'banco-c-tec-robot': {t: 'Robot', g: 'Tecnología', c: 1}, 'banco-c-tec-bombillo': {t: 'Bombillo', g: 'Tecnología', c: 1},
        'banco-c-tec-engranajes': {t: 'Engranajes', g: 'Tecnología', c: 1}, 'banco-c-tec-tableta': {t: 'Tableta', g: 'Tecnología', c: 1},
        'banco-c-esc-colegio': {t: 'Colegio', g: 'Escuela', c: 1}, 'banco-c-esc-pupitre': {t: 'Pupitre', g: 'Escuela', c: 1},
        'banco-c-esc-tablero': {t: 'Tablero del salón', g: 'Escuela', c: 1}, 'banco-c-esc-mochila': {t: 'Morral', g: 'Escuela', c: 1},
        'banco-c-esc-campana': {t: 'Campana', g: 'Escuela', c: 1}, 'banco-c-esc-diploma': {t: 'Diploma', g: 'Escuela', c: 1},
        'banco-c-esc-birrete': {t: 'Birrete', g: 'Escuela', c: 1}, 'banco-c-esc-reloj': {t: 'Reloj de pared', g: 'Escuela', c: 1},
        'banco-c-emo-feliz': {t: 'Feliz', g: 'Emociones', c: 1}, 'banco-c-emo-triste': {t: 'Triste', g: 'Emociones', c: 1},
        'banco-c-emo-sorpresa': {t: 'Sorpresa', g: 'Emociones', c: 1}, 'banco-c-emo-enojado': {t: 'Enojado', g: 'Emociones', c: 1},
        'banco-c-emo-pensando': {t: 'Pensando', g: 'Emociones', c: 1}, 'banco-c-aje-rey': {t: 'Rey', g: 'Ajedrez', c: 1},
        'banco-c-aje-dama': {t: 'Dama', g: 'Ajedrez', c: 1}, 'banco-c-aje-torre': {t: 'Torre', g: 'Ajedrez', c: 1},
        'banco-c-aje-alfil': {t: 'Alfil', g: 'Ajedrez', c: 1}, 'banco-c-aje-caballo': {t: 'Caballo', g: 'Ajedrez', c: 1},
        'banco-c-aje-peon': {t: 'Peón', g: 'Ajedrez', c: 1}, 'banco-c-aje-tablero': {t: 'Tablero de ajedrez', g: 'Ajedrez', c: 1},
    };
})();
