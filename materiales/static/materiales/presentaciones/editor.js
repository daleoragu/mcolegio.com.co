/* Editor de Mis presentaciones. Todo el dibujo lo hace MotorPresentacion (motor.js); aquí se edita el contenido. */
(function () {
    'use strict';
    const $ = (s, r) => (r || document).querySelector(s);
    const $$ = (s, r) => Array.from((r || document).querySelectorAll(s));
    const raiz = $('#pe');
    if (!raiz) return;
    const datos = JSON.parse($('#pe-datos').textContent);
    const csrf = $('[name=csrfmiddlewaretoken]', raiz).value;
    const ANCHO = MotorPresentacion.ANCHO, ALTO = MotorPresentacion.ALTO;
    const base = raiz.dataset.base;
    const urlImagen = id => base + 'img/' + id + '/';
    const urlAudio = id => base + 'audio/' + id + '/';

    let c = datos.contenido;
    const duraciones = datos.audios || {};
    let version = parseInt(raiz.dataset.version, 10) || 0;
    let actual = 0, sel = null, escribiendo = null, modoMapa = false, viendo = false;
    const canvas = $('#pe-canvas'), capa = $('#pe-capa'), escenario = $('#pe-escenario');
    const motor = new MotorPresentacion(canvas, c, {urlImagen, urlAudio, duracionAudio: duraciones, alCargar: () => { dibujar(); miniaturasLuego(); }});
    const dibujoInfo = k => (window.ICONOS_PRESENTACION || {})[k] || (window.BANCO_PRESENTACION || {})[k];

    const escena = () => c.escenas[actual];
    const elemento = () => (escena() && sel) ? escena().elementos.find(e => e.id === sel) : null;
    const uid = p => p + Math.random().toString(36).slice(2, 8);
    const escala = () => escenario.clientWidth / ANCHO;
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]));
    // Cómo se ve una escena: la forma de la presentación o, en la mixta, la que escogió esa escena.
    const forma = s => c.estilo === 'mixta' ? ((s || escena() || {}).forma || 'diapositivas') : c.estilo;
    const mundo = () => c.estilo === 'lienzo' || (c.estilo === 'pizarra' && c.pizarra_modo !== 'paginas');
    const lim = (x, a, b) => Math.max(a, Math.min(b, x));
    // Lupa y desplazamiento: qué parte de la escena se ve (z = aumento; ox, oy = esquina de arriba a la izquierda).
    let vista = {z: 1, ox: 0, oy: 0};
    const kz = () => escala() * vista.z;                 // px de pantalla por unidad de la escena
    const vistaNormal = () => vista.z === 1 && !vista.ox && !vista.oy;
    const usaVista = () => !modoMapa && (mundo() || !vistaNormal());
    // Las ventanas (modales) van al final de la página para que se vean también en pantalla completa.
    $$('.modal', raiz).forEach(m => document.body.appendChild(m));
    const rapido = document.createElement('div');
    rapido.id = 'pe-rapido'; rapido.className = 'pe-rapido'; rapido.hidden = true;
    document.body.appendChild(rapido);

    // --- Deshacer / rehacer y guardado -----------------------------------------------------------------------
    let historial = [JSON.stringify(c)], pos = 0, ultimaClave = '', ultimaVez = 0;
    let sucio = false, temporizador = null, guardando = false;

    function cambio(clave, opciones) {
        const ahora = Date.now(), foto = JSON.stringify(c);
        if (clave && clave === ultimaClave && ahora - ultimaVez < 900) historial[pos] = foto;
        else { historial = historial.slice(0, pos + 1); historial.push(foto); if (historial.length > 80) historial.shift(); pos = historial.length - 1; }
        ultimaClave = clave || ''; ultimaVez = ahora;
        sucio = true; estado('Sin guardar');
        clearTimeout(temporizador); temporizador = setTimeout(guardar, 1500);
        if (!opciones || !opciones.sinDibujar) dibujar();
        miniaturasLuego();
        if (!opciones || !opciones.sinPanel) panel();
    }

    function volverA(k) {
        if (k < 0 || k >= historial.length) return;
        pos = k; c = JSON.parse(historial[pos]); motor.poner(c);
        actual = Math.min(actual, c.escenas.length - 1); sel = null;
        sucio = true; estado('Sin guardar'); clearTimeout(temporizador); temporizador = setTimeout(guardar, 1500);
        todo();
    }

    function estado(t) { $('#pe-estado').textContent = t; }

    async function guardar() {
        if (guardando) { clearTimeout(temporizador); temporizador = setTimeout(guardar, 800); return; }
        if (!sucio) return;
        guardando = true; sucio = false; estado('Guardando…');
        try {
            const r = await fetch(raiz.dataset.guardar, {method: 'POST', headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
                body: JSON.stringify({titulo: $('#pe-titulo').value, estilo: c.estilo, contenido: c, version})});
            const d = await r.json().catch(() => ({}));
            if (r.ok && d.ok) { version = d.version; estado(sucio ? 'Sin guardar' : 'Guardado'); }
            else if (d.conflicto) {
                estado('En conflicto');
                if (confirm(d.error + '\n\n¿Guardar de todas formas lo que tiene en esta ventana?')) {
                    const r2 = await fetch(raiz.dataset.guardar, {method: 'POST', headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
                        body: JSON.stringify({titulo: $('#pe-titulo').value, estilo: c.estilo, contenido: c, forzar: true})});
                    const d2 = await r2.json().catch(() => ({}));
                    if (d2.ok) { version = d2.version; estado('Guardado'); }
                }
            } else { sucio = true; estado('No se pudo guardar'); temporizador = setTimeout(guardar, 5000); }
        } catch (e) { sucio = true; estado('Sin conexión'); temporizador = setTimeout(guardar, 5000); }
        guardando = false;
    }
    window.addEventListener('beforeunload', e => { if (sucio || guardando) { guardar(); e.preventDefault(); e.returnValue = ''; } });
    // El nombre se escribe dentro del editor: mientras la portada siga diciendo el nombre anterior, cambia con él.
    let tituloAntes = $('#pe-titulo').value;
    $('#pe-titulo').addEventListener('input', () => {
        const nuevo = $('#pe-titulo').value, portada = c.escenas && c.escenas[0];
        const el = portada && (portada.elementos || []).find(e => e.tipo === 'texto' && e.texto === tituloAntes);
        tituloAntes = nuevo;
        if (el && nuevo.trim()) { el.texto = nuevo; cambio('titulo'); }
        else cambio('titulo', {sinDibujar: true, sinPanel: true});
    });

    // --- Dibujo del escenario ----------------------------------------------------------------------------------
    function dibujar() {
        if (viendo) return;
        motor.poner(c);
        if (modoMapa) { lineaTiempo(); return dibujarMapa(); }
        if (!linea.ocupado()) lineaTiempo();
        const ocultar = fueraDeVista();
        if (escribiendo) ocultar.add(escribiendo);
        motor.dibujarEscena(actual, canvas.getContext('2d'), canvas.width, canvas.height,
            {ocultar, todo: true, vista: usaVista() ? Object.assign({mundo: mundo()}, vista) : null});
        seleccion();
        barras();
    }
    // Lo que no se ve al editar: lo oculto, lo que tapa otro igual en el mismo sitio y, con la línea roja puesta en una
    // escena de tiempos libres, lo que en ese momento no está. El elemento seleccionado se ve siempre.
    function fueraDeVista() {
        const s = escena(), fuera = new Set(), t = linea.nuevoEn(), T = linea.tiempos();
        if (!s) return fuera;
        if (s.libre && t != null && T && T.filas.length === s.elementos.length) {
            T.filas.forEach((f, j) => { if (t < f.ini - 0.001 || (f.s1 != null && t >= f.s1 - 0.001)) fuera.add(s.elementos[j].id); });
        } else Object.keys(motor.mismoSitio(s)).forEach(j => fuera.add(s.elementos[j].id));
        fuera.delete(sel);
        return fuera;
    }

    function seleccion() {
        $$('.pe-sel', capa).forEach(n => n.remove());
        const el = elemento();
        if (!el || modoMapa) return;
        const k = kz(), d = document.createElement('div');
        d.className = 'pe-sel';
        Object.assign(d.style, {left: (el.x - vista.ox) * k + 'px', top: (el.y - vista.oy) * k + 'px', width: el.w * k + 'px', height: el.h * k + 'px',
            transform: `rotate(${el.giro || 0}deg)`});
        const n = escena().elementos.indexOf(el) + 1;
        const efectos = {dibujar: 'dibujar', trazo: 'solo contorno', contorno: 'contorno y color', mano: 'la mano lo trae', revelar: 'la mano lo pinta', maquina: 'máquina', aparecer: 'aparece', deslizar: 'desliza', crecer: 'crece', girar: 'gira', ninguno: 'ya está',
            entrar: 'entra', rebotar: 'rebota', voltear: 'se voltea', zoom: 'zoom', barrido: 'barrido', letras: 'letra por letra', palabras: 'palabra por palabra', partes: 'por partes'};
        // Esquinas: estiran parejo (sin deformar). Lados: estiran solo hacia ese lado. Con Alt, desde el centro.
        const TIRADORES = [['nw', -1, -1], ['n', 0, -1], ['ne', 1, -1], ['e', 1, 0], ['se', 1, 1], ['s', 0, 1], ['sw', -1, 1], ['w', -1, 0]];
        if (el.bloqueado) d.classList.add('bloqueado');
        movimientos(el).forEach(m => {                  // a dónde llega con cada «Moverse»
            const g = document.createElement('div');
            g.className = 'pe-sel pe-mov';
            Object.assign(g.style, {left: (m.x - vista.ox) * k + 'px', top: (m.y - vista.oy) * k + 'px', width: m.w * k + 'px', height: m.h * k + 'px', transform: `rotate(${(el.giro || 0) + m.rot}deg)`});
            g.dataset.mov = m.k;
            g.innerHTML = '<span class="t-orden">llega aquí</span><span class="tirador t-se t-esq" data-mov-tam="1" title="Llega más grande o más pequeño"></span>';
            capa.appendChild(g);
        });
        d.innerHTML = `<span class="t-orden">${el.bloqueado ? '<i class="fas fa-lock"></i> ' : ''}${n} · ${efectos[(el.entrada || {}).efecto] || ''}${el.giro ? ' · ' + Math.round(el.giro) + '°' : ''}</span>` +
            TIRADORES.map(([c2, sx, sy]) => `<span class="tirador t-${c2}${sx && sy ? ' t-esq' : ' t-lado'}" data-accion="tam" data-sx="${sx}" data-sy="${sy}" title="${sx && sy ? 'Estirar parejo (Mayús: libre, Alt: desde el centro)' : 'Estirar hacia este lado'}"></span>`).join('') +
            '<span class="tirador t-giro" data-accion="giro" title="Girar (se acomoda cada 15°)"></span>';
        capa.appendChild(d);
    }

    // Dónde queda el elemento después de cada énfasis «Moverse» (se van sumando).
    function movimientos(el) {
        let dx = 0, dy = 0, z = 1, rot = 0;
        return (el.enfasis || []).map((x, k) => [x, k]).filter(([x]) => x.efecto === 'mover').map(([x, k]) => {
            const base = {dx, dy, z};
            dx += x.dx || 0; dy += x.dy || 0; z *= x.zoom || 1; rot += x.rot || 0;
            const w = el.w * z, h = el.h * z;
            return {k, base, x: el.x + dx + (el.w - w) / 2, y: el.y + dy + (el.h - h) / 2, w, h, rot};
        });
    }

    new ResizeObserver(() => dibujar()).observe(escenario);

    // --- Miniaturas y lista de escenas ---------------------------------------------------------------------------
    let tMini = null;
    function miniaturasLuego() { clearTimeout(tMini); tMini = setTimeout(miniaturas, 350); }
    function miniaturas() {
        $$('#pe-lista canvas').forEach((cv, i) => motor.dibujarEscena(i, cv.getContext('2d'), cv.width, cv.height));
        $$('#pe-lista .nombre').forEach((n, i) => { n.textContent = c.escenas[i].titulo || nombreEscena(c.escenas[i]); });
    }
    function nombreEscena(s) {
        const t = s.elementos.find(e => e.tipo === 'texto' && e.texto);
        return t ? t.texto.split('\n')[0].slice(0, 40) : 'Escena';
    }

    let arrastrada = null;
    function lista() {
        const ol = $('#pe-lista');
        ol.innerHTML = '';
        c.escenas.forEach((s, i) => {
            const li = document.createElement('li');
            li.className = i === actual ? 'activa' : '';
            li.draggable = true;
            li.innerHTML = `<canvas width="240" height="135"></canvas><span class="num">${i + 1}${c.estilo === 'mixta' ? ` <i class="fas ${FORMAS[forma(s)][1]}" title="${FORMAS[forma(s)][0]}"></i>` : ''}</span>` +
                `<span class="acc"><button type="button" data-a="dup" title="Duplicar"><i class="far fa-copy"></i></button>` +
                `<button type="button" data-a="del" title="Eliminar"><i class="far fa-trash-can"></i></button></span><div class="nombre"></div>`;
            li.addEventListener('click', ev => {
                const a = ev.target.closest('[data-a]');
                if (a && a.dataset.a === 'dup') return duplicarEscena(i);
                if (a && a.dataset.a === 'del') return eliminarEscena(i);
                irA(i);
            });
            MenuContextual.escuchar(li, ev => { irA(i); MenuContextual.abrir(ev.clientX, ev.clientY, menuMiniatura(i)); });
            li.addEventListener('dragstart', () => { arrastrada = i; li.classList.add('arrastrando'); });
            li.addEventListener('dragend', () => { li.classList.remove('arrastrando'); $$('#pe-lista li').forEach(x => x.classList.remove('sobre')); });
            li.addEventListener('dragover', ev => { ev.preventDefault(); li.classList.add('sobre'); });
            li.addEventListener('dragleave', () => li.classList.remove('sobre'));
            li.addEventListener('drop', ev => {
                ev.preventDefault();
                if (arrastrada === null || arrastrada === i) return;
                const [s2] = c.escenas.splice(arrastrada, 1);
                c.escenas.splice(i, 0, s2);
                actual = i; arrastrada = null;
                lista(); cambio('orden-escenas');
            });
            ol.appendChild(li);
        });
        miniaturas();
    }

    function irA(i) {
        terminarEscritura();
        actual = Math.max(0, Math.min(c.escenas.length - 1, i)); sel = null;
        vista = {z: 1, ox: 0, oy: 0};
        if (modoMapa) salirMapa();
        $$('#pe-lista li').forEach((li, k) => li.classList.toggle('activa', k === actual));
        dibujar(); panel(); panelEscena();
    }

    function ubicarNueva(i) {
        const n = c.escenas.length, prev = c.escenas[i] || c.escenas[n - 1];
        if (c.estilo === 'pizarra') return {x: (n % 3) * 1900, y: Math.floor(n / 3) * 1150, escala: 1, giro: 0};
        if (c.estilo === 'lienzo' && prev) return {x: prev.x + 1800 * (prev.escala || 1), y: prev.y, escala: prev.escala || 1, giro: 0};
        return {x: n * 1800, y: 0, escala: 1, giro: 0};
    }

    // Las cuatro formas de una escena.
    const FORMAS = {diapositivas: ['Diapositiva', 'fa-display'], pizarra: ['TrazoVivo', 'fa-pen-nib'], lienzo: ['Presentación Órbita', 'fa-atom'], escenaplay: ['EscenaPlay', 'fa-clapperboard']};
    $('#pe-nueva').addEventListener('click', ev => {
        if (c.estilo !== 'mixta') { nuevaEscena(); return; }
        const r = ev.currentTarget.getBoundingClientRect();
        MenuContextual.abrir(r.left, r.bottom + 4, [{t: 'La escena nueva es de', titulo: true}, ...Object.entries(FORMAS).map(([k, [t, i]]) => ({t, i, ac: () => nuevaEscena(k)}))]);
    });
    function nuevaEscena(f) {
        f = f || c.estilo;
        const nueva = Object.assign({id: uid('s'), titulo: '', fondo: '', transicion: {diapositivas: 'deslizar', escenaplay: 'circulo'}[f] || (c.estilo === 'mixta' ? 'fundido' : 'zoom'),
            espera: 2, voz: null, notas: '', elementos: []}, ubicarNueva(actual));
        if (c.estilo === 'mixta') nueva.forma = f;
        if (f === 'escenaplay') { nueva.libre = true; nueva.escenario = (escena() || {}).escenario || 'formas'; }
        c.escenas.splice(actual + 1, 0, nueva);
        actual += 1; sel = null;
        lista(); cambio('nueva-escena'); panelEscena();
        nuevoElemento('titulo');
    }

    function duplicarEscena(i) {
        const copia = JSON.parse(JSON.stringify(c.escenas[i]));
        copia.id = uid('s');
        copia.elementos.forEach(e => { e.id = uid('e'); });
        if (mundo()) { copia.x += 1800 * (copia.escala || 1) * (c.estilo === 'lienzo' ? 1 : 0); if (c.estilo === 'pizarra') Object.assign(copia, ubicarNueva(i)); }
        c.escenas.splice(i + 1, 0, copia);
        actual = i + 1; sel = null;
        lista(); cambio('dup-escena'); panelEscena();
    }

    function eliminarEscena(i) {
        if (c.escenas.length <= 1) { alert('La presentación necesita al menos una escena.'); return; }
        c.escenas.splice(i, 1);
        actual = Math.min(actual, c.escenas.length - 1); sel = null;
        lista(); cambio('del-escena'); panelEscena();
        linea.avisar('Escena eliminada. Para recuperarla, toque deshacer (Ctrl+Z).');
    }

    // --- Elementos nuevos ----------------------------------------------------------------------------------------
    function efectoInicial(tipo) {
        const f = forma();
        if (f === 'pizarra' && tipo !== 'personaje') return 'dibujar';
        if (tipo === 'organizador' && (f === 'diapositivas' || f === 'escenaplay')) return 'partes';
        if (f === 'lienzo') return 'ninguno';
        if (f === 'escenaplay') return {texto: 'palabras', personaje: 'entrar', icono: 'rebotar', imagen: 'zoom'}[tipo] || 'crecer';
        if (tipo === 'personaje') return 'aparecer';
        return tipo === 'icono' || tipo === 'forma' ? 'crecer' : 'aparecer';
    }
    function duracionInicial(el) {
        if (el.tipo === 'organizador' && window.Mappo && ['dibujar', 'partes', 'trazo', 'contorno'].includes(el.entrada.efecto)) {
            const n = Mappo.armar(el.mapa).pasos.length;
            return Math.round(lim(n * (el.entrada.efecto === 'partes' ? 0.4 : 0.75), 2, 30) * 10) / 10;
        }
        if (['letras', 'palabras', 'maquina'].includes(el.entrada.efecto)) return Math.round(lim(((el.texto || el.habla || '').length) * 0.05, 0.8, 8) * 10) / 10;
        if (!DE_MANO.includes(el.entrada.efecto)) return 0.8;
        if (el.tipo === 'texto') return Math.max(1, Math.min(6, (el.texto || '').length * 0.06));
        if (el.tipo === 'imagen') return 3;
        if (el.tipo === 'icono') return 2;
        return 1.2;
    }
    let agregarEn = null;               // el momento de la escena en que debe entrar lo próximo que se agregue
    function agregar(el) {
        el.id = uid('e');
        el.giro = el.giro || 0;
        el.entrada = el.entrada || {efecto: efectoInicial(el.tipo), retraso: 0, junto: false};
        if (el.entrada.efecto === 'entrar' && !el.entrada.desde) el.entrada.desde = el.x + el.w / 2 > ANCHO / 2 ? 'derecha' : 'izquierda';
        if (escena().libre && el.entrada.t == null) {          // en la línea roja o, si no la han puesto, cuando termina de entrar lo último
            const T = linea.calcular(), t = agregarEn != null ? agregarEn : linea.nuevoEn();
            el.entrada.t = Math.round((t != null ? t : T.filas.reduce((m, f) => Math.max(m, f.fin, f.h1 || 0), 0)) * 100) / 100;
        } else if (agregarEn != null && escena().elementos.length) { linea.aLibre(); el.entrada.t = agregarEn; }
        agregarEn = null;
        el.entrada.dur = el.entrada.dur || duracionInicial(el);
        // Que no caiga exactamente encima del anterior.
        const otros = escena().elementos;
        while (otros.some(o => Math.abs(o.x - el.x) < 4 && Math.abs(o.y - el.y) < 4)) { el.x += 30; el.y += 30; }
        otros.push(el);
        sel = el.id;
        cambio('nuevo');
        return el;
    }
    function nuevoElemento(tipo, extra) {
        const tema = c.tema;
        if (tipo === 'titulo') return agregar({tipo: 'texto', x: 160, y: 70, w: 1280, h: 140, texto: 'Título', tam: 96, fuente: tema.fuente_titulo,
            negrita: true, alinear: 'center', color: '', cursiva: false, fondo: ''});
        if (tipo === 'texto') return agregar({tipo: 'texto', x: 400, y: 330, w: 800, h: 200, texto: 'Escriba aquí', tam: 52, fuente: '',
            negrita: false, alinear: 'left', color: '', cursiva: false, fondo: ''});
        if (tipo === 'forma') {
            const plana = extra === 'linea' || extra === 'flecha';
            return agregar({tipo: 'forma', forma: extra, x: 600, y: plana ? 420 : 320, w: 400, h: plana ? 60 : 260, color: tema.acento || '#2563eb',
                relleno: plana ? '' : '#dbeafe', grosor: 5, texto: '', tam: 40, fuente: ''});
        }
        if (tipo === 'icono') return agregar({tipo: 'icono', icono: extra, x: 650, y: 300, w: 300, h: 300, color: '', relleno: '', grosor: 3});
        if (tipo === 'personaje') {
            const el = agregar({tipo: 'personaje', personaje: extra, x: 1060, y: 380, w: 480, h: 480, boca: 'caricatura',
                habla: '¡Hola! Hoy vamos a aprender algo nuevo.', gesto: 'sonrisa', labios: '', globo: !escena().voz, voz_escena: true, globo_fin: forma() === 'escenaplay'});
            recargar();
            return el;
        }
        if (tipo === 'organizador') {
            // Debajo del título de la escena (si lo tiene), del tamaño que quepa sin deformarse.
            const caja = Mappo.armar(extra).caja, r = (caja.x1 - caja.x0) / (caja.y1 - caja.y0);
            const arriba = escena().elementos.filter(o => o.y + o.h <= 300).reduce((m, o) => Math.max(m, o.y + o.h), 0);
            const y0 = arriba ? arriba + 20 : 50, alto = ALTO - y0 - 30;
            let w = 1440, h = w / r; if (h > alto) { h = alto; w = h * r; }
            return agregar({tipo: 'organizador', mapa: extra, x: Math.round((ANCHO - w) / 2), y: Math.round(y0 + (alto - h) / 2), w: Math.round(w), h: Math.round(h)});
        }
        if (tipo === 'imagen') {
            const r = (extra.ancho && extra.alto) ? extra.ancho / extra.alto : 4 / 3;
            let w = 700, h = w / r; if (h > 560) { h = 560; w = h * r; }
            const el = agregar({tipo: 'imagen', imagen: extra.id, x: (ANCHO - w) / 2, y: (ALTO - h) / 2, w, h});
            motor.imagen(extra.id).then(() => { dibujar(); miniaturas(); });
            return el;
        }
    }
    $('#pe-add-titulo').addEventListener('click', () => nuevoElemento('titulo'));

    // Mapa u organizador (Mappo): nuevo, editar el que está en la escena o guardar una copia en Mis mapas.
    function abrirMappo(el) {
        if (!window.Mappo || !Mappo.abrirVentana) { alert('No cargó Mappo. Recargue la página.'); return; }
        terminarEscritura(); cerrarRapido();
        Mappo.abrirVentana(el ? el.mapa : null, {
            titulo: el ? 'Editar el mapa de la escena' : 'Mapa u organizador para la escena ' + (actual + 1), elegir: !el,
            textoListo: el ? 'Listo' : 'Insertar en la escena', urlLista: raiz.dataset.mappoLista,
            alListo: m => {
                if (!m.nodos.length) throw new Error('El mapa está vacío.');
                if (!el) { nuevoElemento('organizador', m); return; }
                const viejo = Mappo.armar(el.mapa).caja, nuevo = Mappo.armar(m).caja;
                const r0 = (viejo.x1 - viejo.x0) / (viejo.y1 - viejo.y0), r1 = (nuevo.x1 - nuevo.x0) / (nuevo.y1 - nuevo.y0);
                el.mapa = m;
                if (Math.abs(r0 - r1) > 0.02) {           // conserva el ancho y ajusta el alto a la nueva proporción
                    const cy = el.y + el.h / 2;
                    el.h = Math.round(el.w / r1); if (el.h > 860) { el.h = 860; el.w = Math.round(el.h * r1); }
                    el.y = Math.round(cy - el.h / 2);
                }
                cambio('mapa-' + el.id);
            },
        });
    }
    async function copiaMappo(el) {
        const r = await fetch(raiz.dataset.mappoCopia, {method: 'POST', headers: {'X-CSRFToken': csrf, 'Content-Type': 'application/json'},
            body: JSON.stringify({titulo: (escena().titulo || $('#pe-titulo').value || 'Mapa') + ' (mapa)', datos: el.mapa})});
        const d = await r.json().catch(() => ({}));
        if (d.ok) estado('Guardado en Mis mapas (Mappo)'); else alert(d.error || 'No se pudo guardar en Mis mapas.');
    }
    const botonMappo = $('#pe-add-mapa');
    if (botonMappo) botonMappo.addEventListener('click', () => abrirMappo(null));
    $('#pe-add-texto').addEventListener('click', () => nuevoElemento('texto'));
    $$('#pe-formas [data-forma]').forEach(b => b.addEventListener('click', () => nuevoElemento('forma', b.dataset.forma)));

    // Imagen: de la galería, subida o pegada.
    let reemplazarImagen = false;
    function usarImagen(info) {
        bootstrap.Modal.getOrCreateInstance('#pe-modal-imagen').hide();
        const el = elemento();
        if (reemplazarImagen && el && el.tipo === 'imagen') {
            el.imagen = info.id;
            motor.imagen(info.id).then(() => { dibujar(); miniaturas(); });
            cambio('img');
        } else nuevoElemento('imagen', info);
        reemplazarImagen = false;
    }
    $('#pe-galeria').addEventListener('click', ev => {
        const b = ev.target.closest('[data-imagen]');
        if (b) usarImagen({id: +b.dataset.imagen, ancho: +b.dataset.ancho, alto: +b.dataset.alto});
    });
    async function subirImagen(archivo) {
        const fd = new FormData(); fd.append('imagen', archivo);
        estado('Subiendo imagen…');
        const r = await fetch(raiz.dataset.subirImagen, {method: 'POST', headers: {'X-CSRFToken': csrf}, body: fd});
        const d = await r.json().catch(() => ({}));
        if (!d.ok) { alert(d.error || 'No se pudo subir la imagen.'); estado(sucio ? 'Sin guardar' : 'Guardado'); return; }
        const img = new Image();
        img.onload = () => {
            const b = document.createElement('button');
            b.type = 'button'; b.dataset.imagen = d.id; b.dataset.ancho = img.naturalWidth; b.dataset.alto = img.naturalHeight;
            b.innerHTML = `<img src="${urlImagen(d.id)}" alt="">`;
            $('#pe-galeria').prepend(b);
            usarImagen({id: d.id, ancho: img.naturalWidth, alto: img.naturalHeight});
        };
        img.src = urlImagen(d.id);
    }
    $('#pe-archivo-imagen').addEventListener('change', ev => { if (ev.target.files[0]) subirImagen(ev.target.files[0]); ev.target.value = ''; });
    document.addEventListener('paste', ev => {
        if (ev.target.closest && ev.target.closest('input,textarea')) return;
        const f = Array.from(ev.clipboardData ? ev.clipboardData.files : []).find(x => x.type.startsWith('image/'));
        if (f) { ev.preventDefault(); subirImagen(f); }
        else if (!modoMapa && !viendo && !document.querySelector('.modal.show') && linea.hayCopia()) { ev.preventDefault(); linea.pegar(escena().libre && linea.nuevoEn() != null ? linea.cabezal() : null); }
    });
    // Al copiar un elemento, el portapapeles del equipo queda con una marca (si no, Ctrl+V pegaría la última imagen copiada).
    document.addEventListener('copy', ev => {
        if ((ev.target.closest && ev.target.closest('input,textarea')) || !elemento() || String(getSelection())) return;
        ev.clipboardData.setData('text/plain', 'Elemento de mcolegio'); ev.preventDefault();
    });

    // Dibujos (íconos).
    let reemplazarIcono = false;
    function rejillaIconos(filtro) {
        const ic = window.ICONOS_PRESENTACION || {}, grupos = {};
        const f = (filtro || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
        Object.entries(ic).forEach(([k, v]) => {
            const nombre = v.t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
            if (f && !nombre.includes(f) && !k.includes(f)) return;
            (grupos[v.g] = grupos[v.g] || []).push([k, v]);
        });
        const ilustrados = {};
        Object.entries(window.BANCO_PRESENTACION || {}).forEach(([k, v]) => {
            const nombre = v.t.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');
            if (f && !nombre.includes(f) && !k.includes(f)) return;
            const g = (v.c ? 'Ilustrados a color · ' : 'Ilustrados en tinta · ') + v.g;
            (ilustrados[g] = ilustrados[g] || []).push([k, v]);
        });
        const ordenIlustrados = Object.entries(ilustrados).sort((x, y) => (y[1][0][1].c || 0) - (x[1][0][1].c || 0));
        $('#pe-iconos').innerHTML = ordenIlustrados.map(([g, items]) =>
            `<div class="pe-iconos-grupo"><i class="fas fa-star text-warning me-1"></i>${esc(g)}</div><div class="pe-iconos-rejilla pe-ilustrados">` + items.map(([k, v]) =>
                `<button type="button" data-icono="${k}"><img src="${MotorPresentacion.urlBanco(k)}" alt="" loading="lazy">${esc(v.t)}</button>`).join('') + '</div>').join('') +
            Object.entries(grupos).map(([g, items]) =>
            `<div class="pe-iconos-grupo">${esc(g)}</div><div class="pe-iconos-rejilla">` + items.map(([k, v]) =>
                `<button type="button" data-icono="${k}"><svg viewBox="0 0 100 100" fill="none" stroke="#334155" stroke-width="4" stroke-linecap="round" stroke-linejoin="round">${v.d.map(d => `<path d="${d}"/>`).join('')}</svg>${esc(v.t)}</button>`).join('') +
            '</div>').join('') || (Object.keys(ilustrados).length ? '' : '<div class="pe-vacio">No hay dibujos con ese nombre.</div>');
    }
    rejillaIconos('');
    $('#pe-buscar-icono').addEventListener('input', ev => rejillaIconos(ev.target.value));
    $('#pe-iconos').addEventListener('click', ev => {
        const b = ev.target.closest('[data-icono]');
        if (!b) return;
        bootstrap.Modal.getOrCreateInstance('#pe-modal-icono').hide();
        const el = elemento();
        if (reemplazarIcono && el && el.tipo === 'icono') { el.icono = b.dataset.icono; cambio('icono'); }
        else nuevoElemento('icono', b.dataset.icono);
        reemplazarIcono = false;
    });
    // Personajes que hablan.
    function recargar() { motor.cargar().then(() => { dibujar(); miniaturas(); }); }
    let reemplazarPersonaje = false;
    // Un botón por personaje: de los que tienen varias expresiones se muestra la primera y la expresión se cambia en sus propiedades.
    const gruposVistos = new Set();
    $('#pe-personajes').innerHTML = Object.entries(MotorPresentacion.PERSONAJES).filter(([k, v]) => !v.g || (!gruposVistos.has(v.g) && gruposVistos.add(v.g)))
        .map(([k, v]) => `<button type="button" data-personaje="${k}"><img src="${MotorPresentacion.urlPersonaje(k)}" alt="" loading="lazy">${esc(v.n)}${v.g ? '<small class="d-block text-muted">4 expresiones</small>' : ''}</button>`).join('');
    $('#pe-personajes').addEventListener('click', ev => {
        const b = ev.target.closest('[data-personaje]');
        if (!b) return;
        bootstrap.Modal.getOrCreateInstance('#pe-modal-personaje').hide();
        const el = elemento();
        if (reemplazarPersonaje && el && el.tipo === 'personaje') {
            el.personaje = b.dataset.personaje; delete el.bx; delete el.by; delete el.bw;
            cambio('personaje'); recargar();
        } else nuevoElemento('personaje', b.dataset.personaje);
        reemplazarPersonaje = false;
    });
    $('#pe-modal-personaje').addEventListener('hidden.bs.modal', () => { reemplazarPersonaje = false; });
    $('#pe-modal-imagen').addEventListener('hidden.bs.modal', () => { reemplazarImagen = false; });
    $('#pe-modal-icono').addEventListener('hidden.bs.modal', () => { reemplazarIcono = false; });

    // --- Mover, cambiar tamaño y girar ----------------------------------------------------------------------------
    function puntoEscena(ev) {
        const r = escenario.getBoundingClientRect(), k = r.width / ANCHO * vista.z;
        return [(ev.clientX - r.left) / k + vista.ox, (ev.clientY - r.top) / k + vista.oy];
    }
    function dentro(el, x, y) {
        const cx = el.x + el.w / 2, cy = el.y + el.h / 2, a = -(el.giro || 0) * Math.PI / 180;
        const dx = (x - cx) * Math.cos(a) - (y - cy) * Math.sin(a), dy = (x - cx) * Math.sin(a) + (y - cy) * Math.cos(a);
        return Math.abs(dx) <= el.w / 2 + 6 && Math.abs(dy) <= el.h / 2 + 6;
    }
    let gesto = null;
    capa.addEventListener('pointerdown', ev => {
        if (viendo && ev.button === 0) { detener(); return; }
        if (modoMapa || viendo || ev.button === 2) return;
        if (escribiendo) { if (ev.target.closest('.pe-escribir')) return; terminarEscritura(); }
        const [x, y] = puntoEscena(ev);
        const mov = ev.target.closest('[data-mov]');
        if (mov) {                                       // a dónde llega con «Moverse»
            const el = elemento(), m = movimientos(el).find(q => q.k === +mov.dataset.mov);
            ev.preventDefault(); ev.stopPropagation(); capa.setPointerCapture(ev.pointerId);
            gesto = {accion: ev.target.dataset.movTam ? 'mov-tam' : 'mov', x0: x, y0: y, el, m, x: el.enfasis[m.k], ini: JSON.parse(JSON.stringify(el.enfasis[m.k])), movido: false};
            return;
        }
        const tirador = ev.target.closest('[data-accion]');
        let el = elemento();
        if (ev.button === 1 || espacio) { ev.preventDefault(); empezarPaneo(ev); return; }
        if (!tirador) {
            const els = escena().elementos;
            el = null;
            const fuera = fueraDeVista(), libre = e => !e.bloqueado && !e.oculto && !fuera.has(e.id);
            for (let k = els.length - 1; k >= 0; k--) if (libre(els[k]) && dentro(els[k], x, y)) { el = els[k]; break; }
            if ((!el || el.id !== sel)) { linea.marcados.clear(); sel = el ? el.id : null; seleccion(); panel(); lineaTiempo(); }
            // En el fondo: si se puede recorrer (pantalla infinita o con lupa), arrastrar mueve la vista.
            if (!el) { if (usaVista()) empezarPaneo(ev); return; }
        }
        ev.preventDefault();
        capa.setPointerCapture(ev.pointerId);
        gesto = {accion: tirador ? tirador.dataset.accion : 'mover', x0: x, y0: y, el, ini: JSON.parse(JSON.stringify(el)), movido: false,
            sx: tirador ? +tirador.dataset.sx || 0 : 0, sy: tirador ? +tirador.dataset.sy || 0 : 0};
    });
    capa.addEventListener('pointermove', ev => {
        if (!gesto) return;
        if (gesto.accion === 'pan') {
            vista.ox = gesto.ox - (ev.clientX - gesto.cx) / kz(); vista.oy = gesto.oy - (ev.clientY - gesto.cy) / kz();
            limitarVista(); dibujar(); return;
        }
        const [x, y] = puntoEscena(ev), el = gesto.el, ini = gesto.ini;
        gesto.movido = true;
        if (gesto.accion === 'mov') { gesto.x.dx = Math.round((ini.dx || 0) + x - gesto.x0); gesto.x.dy = Math.round((ini.dy || 0) + y - gesto.y0); seleccion(); return; }
        if (gesto.accion === 'mov-tam') {
            const m = gesto.m, cx = m.x + m.w / 2, cy = m.y + m.h / 2, f = Math.hypot(x - cx, y - cy) / Math.max(20, Math.hypot(gesto.x0 - cx, gesto.y0 - cy));
            gesto.x.zoom = Math.round(lim((ini.zoom || 1) * f, 0.1, 8) * 100) / 100; seleccion(); return;
        }
        if (el.bloqueado) return;
        const a = (ini.giro || 0) * Math.PI / 180, cos = Math.cos(a), sin = Math.sin(a);
        if (gesto.accion === 'mover') {
            el.x = Math.round(ini.x + x - gesto.x0); el.y = Math.round(ini.y + y - gesto.y0);
        } else if (gesto.accion === 'giro') {
            const cx = ini.x + ini.w / 2, cy = ini.y + ini.h / 2;
            let g = Math.atan2(y - cy, x - cx) * 180 / Math.PI + 90;
            g = ((g + 540) % 360) - 180;
            const cerca = Math.round(g / 15) * 15;
            el.giro = Math.abs(g - cerca) < 4 ? cerca : Math.round(g);
        } else {
            // Estirar desde un tirador: queda quieto el lado (o la esquina) opuesto, o el centro con Alt.
            const sx = gesto.sx, sy = gesto.sy, desdeCentro = ev.altKey;
            const cx0 = ini.x + ini.w / 2, cy0 = ini.y + ini.h / 2;
            const lx = (x - cx0) * cos + (y - cy0) * sin, ly = -(x - cx0) * sin + (y - cy0) * cos;
            let w = ini.w, h = ini.h;
            if (sx) w = desdeCentro ? 2 * sx * lx : sx * lx + ini.w / 2;
            if (sy) h = desdeCentro ? 2 * sy * ly : sy * ly + ini.h / 2;
            w = Math.max(20, w); h = Math.max(16, h);
            const parejo = sx && sy && (el.tipo === 'forma' ? ev.shiftKey : !ev.shiftKey);
            if (parejo) { const f = Math.max(w / ini.w, h / ini.h, 0.05); w = ini.w * f; h = ini.h * f; }
            if (el.tipo === 'texto' && parejo) el.tam = Math.max(8, Math.round(ini.tam * w / ini.w));
            const lcx = desdeCentro || !sx ? 0 : sx * (w - ini.w) / 2, lcy = desdeCentro || !sy ? 0 : sy * (h - ini.h) / 2;
            const ncx = cx0 + lcx * cos - lcy * sin, ncy = cy0 + lcx * sin + lcy * cos;
            el.w = Math.round(w); el.h = Math.round(h); el.x = Math.round(ncx - w / 2); el.y = Math.round(ncy - h / 2);
        }
        dibujar();
    });
    capa.addEventListener('pointerup', () => {
        if (gesto && gesto.movido && gesto.accion !== 'pan') cambio('gesto');
        if (gesto && gesto.accion === 'pan') capa.classList.remove('paneando');
        gesto = null;
    });
    MenuContextual.escuchar(capa, ev => {
        if (modoMapa || viendo || (ev.target.closest && ev.target.closest('.pe-escribir'))) return;
        const [x, y] = puntoEscena(ev), fuera = fueraDeVista(), els = escena().elementos;
        let el = elemento();
        if (!el || !dentro(el, x, y)) { el = null; for (let k = els.length - 1; k >= 0; k--) if (!els[k].oculto && !fuera.has(els[k].id) && dentro(els[k], x, y)) { el = els[k]; break; } }
        linea.calcular();
        const t = linea.cabezal();
        if (el) { if (!linea.marcados.has(el.id)) linea.marcados.clear(); elegir(el.id); MenuContextual.abrir(ev.clientX, ev.clientY, linea.menuElemento(el, t)); }
        else MenuContextual.abrir(ev.clientX, ev.clientY, linea.menuEscena(t));
    }, () => { if (gesto && !gesto.movido) gesto = null; });
    // Doble clic: abre la edición rápida del elemento (y en textos, además, se escribe ahí mismo).
    capa.addEventListener('dblclick', ev => {
        if (modoMapa) return;
        const el = elemento();
        if (!el) return;
        if (el.tipo === 'organizador') { abrirMappo(el); return; }
        abrirRapido(el.id, ev.clientX, ev.clientY);
        if (el.tipo === 'texto' || el.tipo === 'forma') empezarEscritura(el);
    });
    function empezarPaneo(ev) {
        capa.setPointerCapture(ev.pointerId);
        capa.classList.add('paneando');
        gesto = {accion: 'pan', cx: ev.clientX, cy: ev.clientY, ox: vista.ox, oy: vista.oy};
    }
    let espacio = false;
    // Un toque a la barra espaciadora reproduce o para; oprimida, sirve para correr la vista.
    let espacioT = 0;
    document.addEventListener('pointerdown', () => { espacioT = 0; }, true);
    document.addEventListener('keydown', ev => { if (ev.code === 'Space' && !ev.repeat && !(ev.target.closest && ev.target.closest('input,textarea,select,button,a,[contenteditable]')) && !document.querySelector('.modal.show')) { espacioT = Date.now(); ev.preventDefault(); } });
    document.addEventListener('keyup', ev => { if (ev.code === 'Space' && espacioT && Date.now() - espacioT < 350 && !modoMapa) linea.alternarPlay(); espacioT = 0; });
    document.addEventListener('keydown', ev => { if (ev.code === 'Space' && !(ev.target.closest && ev.target.closest('input,textarea,select,[contenteditable]'))) { if (usaVista()) ev.preventDefault(); espacio = true; capa.classList.add('panear'); } });
    document.addEventListener('keyup', ev => { if (ev.code === 'Space') { espacio = false; capa.classList.remove('panear'); } });

    // Escribir dentro del escenario.
    function empezarEscritura(el) {
        terminarEscritura();
        escribiendo = el.id;
        const k = kz(), t = document.createElement('textarea');
        t.className = 'pe-escribir';
        t.value = el.texto || '';
        const tema = c.tema;
        Object.assign(t.style, {left: (el.x - vista.ox) * k + 'px', top: (el.y - vista.oy) * k + 'px', width: el.w * k + 'px', height: Math.max(el.h, (el.tam || 48) * 1.3) * k + 'px',
            transform: `rotate(${el.giro || 0}deg)`, font: `${el.cursiva ? 'italic ' : ''}${el.negrita ? 700 : 400} ${(el.tam || 48) * k}px ${MotorPresentacion.familia(el.fuente, tema.fuente)}`,
            color: el.color || (['tablero', 'pizarra_negra', 'oscuro', 'plano'].includes(tema.papel) ? '#0f172a' : tema.color), textAlign: el.tipo === 'forma' ? 'center' : (el.alinear || 'left')});
        t.addEventListener('input', () => { el.texto = t.value; cambio('texto-' + el.id, {sinDibujar: true, sinPanel: true}); });
        t.addEventListener('keydown', ev => { if (ev.key === 'Escape') { ev.preventDefault(); terminarEscritura(); } ev.stopPropagation(); });
        capa.appendChild(t);
        dibujar();
        t.focus(); t.select();
    }
    function terminarEscritura() {
        if (!escribiendo) return;
        escribiendo = null;
        $$('.pe-escribir', capa).forEach(n => n.remove());
        dibujar(); panel(); miniaturasLuego();
    }

    // Teclado.
    document.addEventListener('keydown', ev => {
        const enCampo = ev.target.closest && ev.target.closest('input,textarea,select,[contenteditable]');
        const ctrl = ev.ctrlKey || ev.metaKey;
        if (ev.key === 'Escape' && !rapido.hidden && !escribiendo) { cerrarRapido(); return; }
        if (ctrl && !enCampo && !modoMapa && ['+', '=', '-', '0'].includes(ev.key)) {
            ev.preventDefault();
            if (ev.key === '0') ajustarVista(); else zoomEn(vista.z * (ev.key === '-' ? 1 / 1.25 : 1.25));
            return;
        }
        if (ctrl && ev.key.toLowerCase() === 'z' && !enCampo) { ev.preventDefault(); volverA(pos - 1); return; }
        if (ctrl && (ev.key.toLowerCase() === 'y' || (ev.shiftKey && ev.key.toLowerCase() === 'z')) && !enCampo) { ev.preventDefault(); volverA(pos + 1); return; }
        if (enCampo || viendo || modoMapa || document.querySelector('.modal.show')) return;
        if (linea.tecla(ev)) { ev.preventDefault(); return; }
        const el = elemento();
        if (!el) return;
        if (ev.key === 'Delete' || ev.key === 'Backspace') { ev.preventDefault(); borrarElemento(); }
        else if (ctrl && ev.key.toLowerCase() === 'd') { ev.preventDefault(); duplicarElemento(); }
        else if (ev.key === 'Enter') { ev.preventDefault(); if (el.tipo === 'texto' || el.tipo === 'forma') empezarEscritura(el); }
        else if (ev.key.startsWith('Arrow')) {
            ev.preventDefault();
            if (el.bloqueado) return;
            const d = ev.shiftKey ? 20 : 4;
            if (ev.key === 'ArrowLeft') el.x -= d; if (ev.key === 'ArrowRight') el.x += d;
            if (ev.key === 'ArrowUp') el.y -= d; if (ev.key === 'ArrowDown') el.y += d;
            cambio('flechas-' + el.id);
        }
    });
    $('#pe-deshacer').addEventListener('click', () => volverA(pos - 1));
    $('#pe-rehacer').addEventListener('click', () => volverA(pos + 1));

    function borrarElemento() {
        if (elemento()) linea.eliminar();
    }
    function duplicarElemento() {
        if (elemento()) linea.duplicar();
    }
    // Dos pasos: este elemento queda «solo el contorno» y justo después una copia en el mismo sitio que la mano pinta.
    function pasoDePintar() {
        const el = elemento();
        if (!el) return;
        const els = escena().elementos, k = els.indexOf(el);
        el.entrada = el.entrada || {};
        el.entrada.efecto = 'trazo';
        const copia = JSON.parse(JSON.stringify(el));
        copia.id = uid('e');
        copia.entrada = {efecto: 'revelar', dur: Math.max(1.2, el.entrada.dur || 1.5), retraso: 0, junto: false};
        if (escena().libre) copia.entrada.t = Math.round(((el.entrada.t || 0) + (el.entrada.dur || 1.5) + 0.1) * 100) / 100;
        els.splice(k + 1, 0, copia);
        sel = copia.id;
        cambio('paso-pintar');
    }
    function moverOrden(d) {
        const els = escena().elementos, k = els.findIndex(e => e.id === sel), j = k + d;
        if (k < 0 || j < 0 || j >= els.length) return;
        [els[k], els[j]] = [els[j], els[k]];
        cambio('orden');
    }

    // --- Panel del elemento -------------------------------------------------------------------------------------
    const DE_MANO = ['dibujar', 'trazo', 'contorno', 'revelar', 'mano'];
    const EFECTOS = [['dibujar', 'La mano lo dibuja'], ['trazo', 'La mano dibuja solo el contorno (sin color)'], ['contorno', 'La mano dibuja el contorno y luego lo colorea'], ['revelar', 'La mano lo pinta de lado a lado'],
        ['mano', 'La mano lo trae (lo mueve a su sitio)'], ['aparecer', 'Aparecer'], ['deslizar', 'Deslizar'], ['entrar', 'Entrar desde afuera'], ['rebotar', 'Rebotar'], ['crecer', 'Crecer'], ['zoom', 'Llegar de cerca (zoom)'],
        ['girar', 'Girar'], ['voltear', 'Voltearse'], ['barrido', 'Barrido (se destapa)'], ['palabras', 'Palabra por palabra'], ['letras', 'Letra por letra, con saltico'], ['maquina', 'Máquina de escribir'],
        ['partes', 'Por partes: idea por idea (mapas)'], ['ninguno', 'Sin animación (ya está)']];
    const nombreEfecto = v => (EFECTOS.find(e => e[0] === v) || ['', v])[1];
    function gruposEfectos(el) {
        const g = (titulo, claves) => [titulo, claves.map(v => [v, nombreEfecto(v)])];
        const mano = g('Con la mano', DE_MANO), mueve = g('Animadas', ['aparecer', 'deslizar', 'entrar', 'rebotar', 'crecer', 'zoom', 'girar', 'voltear', 'barrido']);
        const texto = el.tipo === 'texto' ? [g('Para textos', ['palabras', 'letras', 'maquina'])] : [], partes = el.tipo === 'organizador' ? [g('Para mapas', ['partes'])] : [];
        const lista = forma() === 'pizarra' ? [mano, ...partes, ...texto, mueve] : [...partes, ...texto, mueve, mano];
        return [...lista, g('Sin animación', ['ninguno'])];
    }
    const ENFASIS = [['pulso', 'Latir', 'fa-heart-pulse'], ['saltar', 'Saltar', 'fa-arrow-up-from-ground-water'], ['sacudir', 'Sacudirse', 'fa-arrows-left-right'], ['balancear', 'Balancearse', 'fa-bell'],
        ['girar', 'Dar una vuelta', 'fa-rotate-right'], ['brillar', 'Brillar', 'fa-sun'], ['mover', 'Moverse a otro sitio', 'fa-route'], ['pose', 'Cambiar de expresión', 'fa-face-smile']];
    const SALIDAS = [['desvanecer', 'Desvanecerse'], ['salir', 'Salir de la escena'], ['deslizar', 'Deslizarse'], ['encoger', 'Encogerse'], ['zoom', 'Irse de cerca (zoom)'], ['caer', 'Caerse'], ['girar', 'Girar'], ['voltear', 'Voltearse'], ['barrido', 'Barrido (se tapa)'], ['corte', 'De una (sin animación)']];
    const HACIA = [['derecha', 'Hacia la derecha'], ['izquierda', 'Hacia la izquierda'], ['arriba', 'Hacia arriba'], ['abajo', 'Hacia abajo']];
    const TRANSICIONES = [['borrar', 'La mano borra la página'], ['fundido', 'Fundido'], ['deslizar', 'Deslizar (hoja nueva)'], ['subir', 'Subir'], ['empujar', 'Empujar'], ['zoom', 'Zoom'], ['circulo', 'Círculo que se abre'],
        ['barrido', 'Barrido'], ['persianas', 'Persianas'], ['cortina', 'Cortina de teatro'], ['voltear', 'Voltear la hoja'], ['corte', 'Sin transición']];
    const DESDE = [['abajo', 'Desde abajo'], ['izquierda', 'Desde la izquierda'], ['derecha', 'Desde la derecha'], ['arriba', 'Desde arriba']];
    function ponerEfecto(el, v) {
        const en = el.entrada = el.entrada || {retraso: 0, junto: false}, clase = e => DE_MANO.includes(e) ? 'mano' : ['letras', 'palabras', 'maquina'].includes(e) ? 'texto' : e;
        const igual = clase(en.efecto) === clase(v);
        en.efecto = v;
        if (!en.dur || (!igual && v !== 'ninguno')) en.dur = duracionInicial(el);
        if (v === 'entrar' && !en.desde) en.desde = el.x + el.w / 2 > ANCHO / 2 ? 'derecha' : 'izquierda';
    }
    const PINTADOS = [['liso', 'Liso'], ['rayado', 'Rayado (líneas)'], ['crayon', 'Crayón (garabato)'], ['acuarela', 'Acuarela']];
    const AYUDA_EFECTO = {
        dibujar: 'Textos: se escriben con la letra elegida. Dibujos y formas: la mano traza cada línea. Imágenes: boceto y luego color.',
        trazo: 'Queda solo la línea, sin color. Para que después la mano lo pinte, use «Agregar el paso de pintarlo».',
        revelar: 'La mano pasa pintándolo de lado a lado. Si va después de un «solo el contorno», lo colorea encima.',
        contorno: 'Primero el contorno y después la mano colorea el relleno (o la imagen) por encima.',
        mano: 'La mano agarra el elemento y lo trae hasta su sitio. Ideal para fotos e imágenes.',
        maquina: 'Las letras salen una por una, sin mano.',
        entrar: 'Llega desde afuera de la escena hasta su sitio. Ideal para personajes.',
        letras: 'Cada letra llega con un saltico.', palabras: 'Las palabras aparecen una por una, como en los videos animados.',
        partes: 'En un mapa u organizador, cada idea y cada línea aparece en orden, sin mano. En otros elementos es como «Aparecer».',
    };
    const FUENTES = Object.keys(MotorPresentacion.FAMILIAS);
    const opciones = (lista, valor) => lista.map(([v, t]) => `<option value="${v}"${v === valor ? ' selected' : ''}>${esc(t)}</option>`).join('');
    // Sin color propio, el selector muestra el que se ve (el del estilo) un poco apagado.
    const colorCampo = (prop, valor, quitar) => `<div class="pe-fila"><input type="color" class="form-control form-control-color" data-prop="${prop}" value="${valor || (prop === 'color' ? (motor.colorTexto(escena()) || '#1f2937') : '#ffffff')}"${valor ? '' : ' style="opacity:.45"'}>` +
        (quitar ? `<button type="button" class="btn btn-sm btn-link px-1" data-quitar="${prop}">${valor ? quitar : '<span class="text-muted">(ninguno)</span>'}</button>` : '') + '</div>';

    // Los campos de un elemento (se usan en el panel de la derecha y en la edición rápida del doble clic).
    // La mano de este objeto: la predeterminada (escribe con la herramienta de la presentación y arrastra con la mano abierta)
    // u otra escogida solo para él.
    const MANOS_EL = [['', 'Predeterminada'], ...Object.entries(MotorPresentacion.POSES_MANO),
        ['escribe', 'La mano que escribe (con su herramienta)'], ['ninguna', 'Sin mano']];
    function htmlManoElemento(el) {
        const m = /-(clara|triguena|morena|oscura)-/.exec(c.mano_img || ''), tono = m ? m[1] : (c.piel || 'clara');
        return `<label class="form-label small mb-1"><i class="far fa-hand me-1"></i>Mano de este objeto</label>` +
            `<select class="form-select form-select-sm mb-1" data-prop="mano_el">${opciones(MANOS_EL, el.mano_el || '')}</select>` +
            `<div class="pe-manos-muestra mb-2">${Object.keys(MotorPresentacion.POSES_MANO).map(p => `<button type="button" class="${el.mano_el === p ? 'activa' : ''}" data-mano-el="${p}" title="${MotorPresentacion.POSES_MANO[p]}"><img src="${MotorPresentacion.urlPose(p, tono)}" alt="" loading="lazy"></button>`).join('')}</div>`;
    }
    function htmlElemento(el) {
        let h = '';
        const en = el.entrada || {};
        if (el.tipo === 'texto') {
            h += `<label class="form-label small mb-1">Texto</label><textarea class="form-control form-control-sm mb-2" rows="3" data-prop="texto">${esc(el.texto)}</textarea>` +
                `<div class="row g-2 mb-2"><div class="col-5"><label class="form-label small mb-1">Tamaño</label><input type="number" class="form-control form-control-sm" min="8" max="400" data-prop="tam" value="${el.tam}"></div>` +
                `<div class="col-7"><label class="form-label small mb-1">Letra</label><select class="form-select form-select-sm" data-prop="fuente"><option value="">La del estilo</option>${opciones(FUENTES.map(f => [f, f]), el.fuente)}</select></div></div>` +
                `<div class="btn-group btn-group-sm mb-2 w-100">` +
                `<button type="button" class="btn btn-outline-secondary${el.negrita ? ' active' : ''}" data-alternar="negrita"><b>N</b></button>` +
                `<button type="button" class="btn btn-outline-secondary${el.cursiva ? ' active' : ''}" data-alternar="cursiva"><i>C</i></button>` +
                ['left', 'center', 'right'].map(a => `<button type="button" class="btn btn-outline-secondary${el.alinear === a ? ' active' : ''}" data-alinear="${a}"><i class="fas fa-align-${a}"></i></button>`).join('') + '</div>' +
                `<div class="row g-2 mb-2"><div class="col"><label class="form-label small mb-1">Color</label>${colorCampo('color', el.color, 'Del estilo')}</div>` +
                `<div class="col"><label class="form-label small mb-1">Resaltado</label>${colorCampo('fondo', el.fondo, 'Quitar')}</div></div>`;
        } else if (el.tipo === 'forma') {
            h += `<label class="form-label small mb-1">Forma</label><select class="form-select form-select-sm mb-2" data-prop="forma">${opciones([['rect', 'Rectángulo'], ['redondeado', 'Redondeado'], ['elipse', 'Elipse'], ['globo', 'Globo de diálogo'], ['triangulo', 'Triángulo'], ['estrella', 'Estrella'], ['flecha', 'Flecha'], ['linea', 'Línea']], el.forma)}</select>` +
                `<div class="row g-2 mb-2"><div class="col"><label class="form-label small mb-1">Borde</label>${colorCampo('color', el.color, 'Del estilo')}</div>` +
                `<div class="col"><label class="form-label small mb-1">Relleno</label>${colorCampo('relleno', el.relleno, 'Quitar')}</div></div>` +
                `<label class="form-label small mb-1">Cómo se pinta el relleno</label><select class="form-select form-select-sm mb-2" data-prop="pintado">${opciones(PINTADOS, el.pintado || 'liso')}</select>` +
                `<label class="form-label small mb-1">Grosor del borde: ${el.grosor}</label><input type="range" class="form-range" min="0" max="30" data-prop="grosor" value="${el.grosor}">` +
                `<label class="form-label small mb-1">Texto dentro</label><textarea class="form-control form-control-sm mb-2" rows="2" data-prop="texto">${esc(el.texto)}</textarea>` +
                `<div class="row g-2 mb-2"><div class="col-5"><input type="number" class="form-control form-control-sm" min="8" max="300" data-prop="tam" value="${el.tam}" title="Tamaño del texto"></div>` +
                `<div class="col-7"><select class="form-select form-select-sm" data-prop="fuente"><option value="">La del estilo</option>${opciones(FUENTES.map(f => [f, f]), el.fuente)}</select></div></div>`;
        } else if (el.tipo === 'icono') {
            const ic = dibujoInfo(el.icono);
            if (ic && ic.c) h += `<div class="mb-2"><b>${esc(ic.t)}</b> <button type="button" class="btn btn-sm btn-link" id="pe-cambiar-icono">Cambiar dibujo</button></div>` +
                '<div class="small text-muted mb-2">Este dibujo ya trae sus colores: la mano primero hace el boceto y después lo colorea. Con «La mano dibuja solo el contorno» se queda en boceto.</div>';
            else if (el.icono.startsWith('banco-')) h += `<div class="mb-2"><b>${esc(ic ? ic.t : el.icono)}</b> <button type="button" class="btn btn-sm btn-link" id="pe-cambiar-icono">Cambiar dibujo</button></div>` +
                `<label class="form-label small mb-1">Color de la tinta</label>${colorCampo('color', el.color, 'Del estilo')}`;
            else h += `<div class="mb-2"><b>${esc(ic ? ic.t : el.icono)}</b> <button type="button" class="btn btn-sm btn-link" id="pe-cambiar-icono">Cambiar dibujo</button></div>` +
                `<div class="row g-2 mb-2"><div class="col"><label class="form-label small mb-1">Color</label>${colorCampo('color', el.color, 'Del estilo')}</div>` +
                `<div class="col"><label class="form-label small mb-1">Relleno</label>${colorCampo('relleno', el.relleno, 'Quitar')}</div></div>` +
                `<label class="form-label small mb-1">Cómo se pinta el relleno</label><select class="form-select form-select-sm mb-2" data-prop="pintado">${opciones(PINTADOS, el.pintado || 'liso')}</select>` +
                `<label class="form-label small mb-1">Grosor del trazo: ${el.grosor}</label><input type="range" class="form-range" min="1" max="12" step="0.5" data-prop="grosor" value="${el.grosor}">`;
        } else if (el.tipo === 'organizador') {
            const nombre = window.Mappo && (Mappo.PLANTILLAS[el.mapa.tipo] || {}).t || 'Mapa';
            h += `<div class="mb-2"><b><i class="fas fa-diagram-project me-1" style="color:#0f766e"></i>${esc(nombre)}</b>` +
                `<div class="small text-muted">${el.mapa.nodos.length} ideas · ${el.mapa.enlaces.length} líneas</div></div>` +
                `<button type="button" class="btn btn-sm btn-primary w-100 mb-1" id="pe-editar-mapa" style="background:#0f766e;border-color:#0f766e"><i class="fas fa-pen me-1"></i>Editar el mapa (Mappo)</button>` +
                `<button type="button" class="btn btn-sm btn-outline-secondary w-100 mb-2" id="pe-mapa-copia"><i class="far fa-floppy-disk me-1"></i>Guardar una copia en Mis mapas</button>` +
                `<div class="form-text mt-0 mb-2">${forma() === 'pizarra' ? 'La mano dibuja cada idea, escribe su texto y traza las líneas, en orden.' : 'Con «Por partes» las ideas aparecen una por una; con «La mano lo dibuja», se dibujan a mano.'}</div>`;
        } else if (el.tipo === 'personaje') {
            const info = MotorPresentacion.PERSONAJES[el.personaje] || {}, def = info.b || [0.5, 0.4, 0.09];
            const conVoz = !!escena().voz;
            const deslizador = (prop, txt, min, max, paso) => `<div class="col-4"><label class="form-label small mb-0">${txt}</label>` +
                `<input type="range" class="form-range" min="${min}" max="${max}" step="${paso}" data-prop="${prop}" value="${el[prop] == null ? def[{bx: 0, by: 1, bw: 2}[prop]] : el[prop]}"></div>`;
            const expresiones = info.g ? Object.entries(MotorPresentacion.PERSONAJES).filter(([, v]) => v.g === info.g).map(([k, v]) => [k, v.e]) : [];
            h += `<div class="mb-2"><b>${esc(info.n || el.personaje)}</b> <button type="button" class="btn btn-sm btn-link" id="pe-cambiar-personaje">Cambiar personaje</button></div>` +
                (expresiones.length > 1 ? `<label class="form-label small mb-1">Expresión</label><select class="form-select form-select-sm mb-2" id="pe-expresion">${opciones(expresiones, el.personaje)}</select>` : '') +
                `<label class="form-label small mb-1">Lo que dice</label><textarea class="form-control form-control-sm mb-1" rows="3" maxlength="600" data-prop="habla">${esc(el.habla)}</textarea>` +
                `<div class="form-text mt-0 mb-2">${conVoz ? 'Esta escena tiene voz: la boca se mueve con la voz y este texto ayuda a formar cada sílaba.' : 'Habla a ritmo de lectura (unas 13 letras por segundo) después de aparecer.'}</div>` +
                (conVoz ? `<div class="form-check mb-1"><label class="form-check-label small"><input class="form-check-input" type="checkbox" data-prop="voz_escena"${el.voz_escena !== false ? ' checked' : ''}> Mover la boca con la voz de la escena</label></div>` : '') +
                `<div class="form-check mb-2"><label class="form-check-label small"><input class="form-check-input" type="checkbox" data-prop="globo"${el.globo ? ' checked' : ''}> Mostrar lo que dice en un globo</label></div>` +
                `<div class="form-check mb-2"><label class="form-check-label small"><input class="form-check-input" type="checkbox" data-prop="globo_fin"${el.globo_fin ? ' checked' : ''}> Quitar el globo cuando termine de hablar</label></div>` +
                htmlVozPersonaje(el) + (el.voz ? '' : panelVozEquipo(el, conVoz)) +
                `<div class="row g-2 mb-2"><div class="col-6"><label class="form-label small mb-1">Boca</label><select class="form-select form-select-sm" data-prop="boca">${opciones([['caricatura', 'Caricatura'], ['ilustrada', 'Ilustrada']], el.boca || 'caricatura')}</select></div>` +
                `<div class="col-6"><label class="form-label small mb-1">Callado</label><select class="form-select form-select-sm" data-prop="gesto">${opciones([['sonrisa', 'Sonríe'], ['reposo', 'Boca cerrada']], el.gesto || 'reposo')}</select></div></div>` +
                `<label class="form-label small mb-1">Color de los labios</label><select class="form-select form-select-sm mb-2" data-prop="labios">${opciones([['', 'El del personaje'], ['claro', 'Claro'], ['medio', 'Medio'], ['oscuro', 'Oscuro']], el.labios || '')}</select>` +
                `<div class="small fw-semibold mb-0">Dónde va la boca</div><div class="row g-2 mb-1">${deslizador('bx', 'Lado', 0.2, 0.8, 0.005)}${deslizador('by', 'Altura', 0.1, 0.9, 0.005)}${deslizador('bw', 'Tamaño', 0.03, 0.3, 0.005)}</div>` +
                `<button type="button" class="btn btn-sm btn-link px-0 mb-2" id="pe-boca-original">Volver a la ubicación original</button>`;
        } else {
            h += `<button type="button" class="btn btn-sm btn-outline-secondary mb-2" id="pe-cambiar-imagen"><i class="far fa-image me-1"></i>Cambiar imagen</button>`;
        }
        h += `<label class="form-label small mb-1">Transparencia</label><input type="range" class="form-range" min="0.1" max="1" step="0.05" data-prop="opacidad" value="${el.opacidad == null ? 1 : el.opacidad}">` +
            `<hr class="my-2"><div class="small fw-semibold mb-1"><i class="fas fa-wand-magic-sparkles me-1"></i>Cómo entra</div>` +
            `<select class="form-select form-select-sm mb-1" data-entrada="efecto">${gruposEfectos(el).map(([g, l]) => `<optgroup label="${g}">${opciones(l, en.efecto)}</optgroup>`).join('')}</select>` +
            (AYUDA_EFECTO[en.efecto] ? `<div class="form-text mt-0 mb-2">${AYUDA_EFECTO[en.efecto]}</div>` : '<div class="mb-2"></div>') +
            (['mano', 'entrar', 'barrido'].includes(en.efecto) ? `<select class="form-select form-select-sm mb-2" data-entrada="desde">${opciones(DESDE, en.desde || 'abajo')}</select>` : '') +
            (DE_MANO.includes(en.efecto) ? htmlManoElemento(el) : '') +
            `<div class="row g-2 mb-2"><div class="col"><label class="form-label small mb-1">Dura (s)</label><input type="number" class="form-control form-control-sm" min="0.1" max="30" step="0.1" data-entrada="dur" value="${en.dur}"></div>` +
            (escena().libre ? `<div class="col"><label class="form-label small mb-1">Empieza en (s)</label><input type="number" class="form-control form-control-sm" min="0" max="600" step="0.1" data-entrada="t" value="${en.t || 0}"></div></div>`
                : `<div class="col"><label class="form-label small mb-1">Espera antes (s)</label><input type="number" class="form-control form-control-sm" min="0" max="30" step="0.1" data-entrada="retraso" value="${en.retraso || 0}"></div></div>`) +
            (el.tipo !== 'texto' && el.tipo !== 'personaje' && el.tipo !== 'organizador' && !(dibujoInfo(el.icono) || {}).c ? `<button type="button" class="btn btn-sm btn-outline-primary w-100 mb-2" id="pe-paso-pintar" title="Deja este elemento como contorno y agrega encima una copia que la mano pinta después"><i class="fas fa-paint-roller me-1"></i>Agregar el paso de pintarlo</button>` : '') +
            (escena().libre ? '' : `<div class="form-check mb-2"><label class="form-check-label small"><input class="form-check-input" type="checkbox" data-entrada="junto"${en.junto ? ' checked' : ''}> Al mismo tiempo que el anterior</label></div>`) +
            htmlEnfasis(el) + htmlSalida(el) + htmlCamara(el) +
            `<div class="d-flex flex-wrap gap-1"><button type="button" class="btn btn-sm btn-outline-secondary" data-orden="-1" title="Aparece antes (y queda detrás)"><i class="fas fa-arrow-up"></i> Antes</button>` +
            `<button type="button" class="btn btn-sm btn-outline-secondary" data-orden="1" title="Aparece después (y queda delante)"><i class="fas fa-arrow-down"></i> Después</button>` +
            `<button type="button" class="btn btn-sm btn-outline-secondary" id="pe-dup-el"><i class="far fa-copy"></i></button>` +
            `<button type="button" class="btn btn-sm btn-outline-danger ms-auto" id="pe-del-el"><i class="far fa-trash-can"></i></button></div>`;
        return h;
    }

    // Lo que hace mientras está en la escena.
    const poses = el => { const g = (MotorPresentacion.PERSONAJES[el.personaje] || {}).g; return el.tipo === 'personaje' && g ? Object.entries(MotorPresentacion.PERSONAJES).filter(([, v]) => v.g === g).map(([k, v]) => [k, v.e]) : []; };
    const nombreEnfasis = x => x.efecto === 'pose' ? 'Expresión: ' + ((MotorPresentacion.PERSONAJES[x.personaje] || {}).e || '') : (ENFASIS.find(e => e[0] === x.efecto) || ['', x.efecto])[1];
    function htmlEnfasis(el) {
        const lista = el.enfasis || [], ps = poses(el), num = (k, p, v, min, max, paso, t) => `<label class="pe-mini">${t}<input type="number" class="form-control form-control-sm" min="${min}" max="${max}" step="${paso}" data-enf="${k}" data-enf-prop="${p}" value="${v}"></label>`;
        return `<hr class="my-2"><div class="small fw-semibold mb-1"><i class="fas fa-bolt me-1"></i>Qué hace mientras está</div>` +
            lista.map((x, k) => `<div class="pe-enf"><div class="d-flex align-items-center gap-1"><i class="fas ${(ENFASIS.find(e => e[0] === x.efecto) || [])[2] || 'fa-bolt'}"></i><b class="small flex-grow-1 text-truncate">${esc(nombreEnfasis(x))}</b>` +
                `<button type="button" class="btn btn-sm btn-link text-danger p-0" data-enf-quitar="${k}" title="Quitar"><i class="fas fa-xmark"></i></button></div><div class="pe-minis">` +
                num(k, 'tras', x.tras, 0, 600, 0.1, 'Después de (s)') + (x.efecto === 'pose' ? `<label class="pe-mini" style="flex:2">Expresión<select class="form-select form-select-sm" data-enf="${k}" data-enf-prop="personaje">${opciones(ps, x.personaje)}</select></label>`
                    : num(k, 'dur', x.dur, 0.1, 60, 0.1, 'Dura (s)') + (x.efecto === 'mover' ? num(k, 'zoom', x.zoom || 1, 0.1, 8, 0.1, 'Tamaño ×') + num(k, 'rot', x.rot || 0, -720, 720, 5, 'Giro (°)') : num(k, 'veces', x.veces || 1, 1, 12, 1, 'Veces'))) + '</div>' +
                (x.efecto === 'mover' ? '<div class="form-text mt-0">En la escena, arrastre el cuadro «llega aquí» hasta donde debe llegar.</div>' : '') + '</div>').join('') +
            `<select class="form-select form-select-sm mb-2" data-enf-nuevo><option value="">+ Agregar algo que haga…</option>${ENFASIS.filter(e => e[0] !== 'pose' || ps.length > 1).map(e => `<option value="${e[0]}">${e[1]}</option>`).join('')}</select>`;
    }
    function htmlSalida(el) {
        const sa = el.salida || {};
        return `<div class="small fw-semibold mb-1"><i class="fas fa-right-from-bracket me-1"></i>Cómo sale</div><select class="form-select form-select-sm mb-1" data-salida="efecto">${opciones([['', 'No sale (se queda hasta el final)'], ...SALIDAS], sa.efecto || '')}</select>` +
            (sa.efecto ? '<div class="pe-minis mb-2">' + (['salir', 'deslizar', 'barrido'].includes(sa.efecto) ? `<label class="pe-mini" style="flex:2">Hacia<select class="form-select form-select-sm" data-salida="hacia">${opciones(HACIA, sa.hacia || 'derecha')}</select></label>` : '') +
                `<label class="pe-mini">Se queda (s)<input type="number" class="form-control form-control-sm" min="0" max="600" step="0.1" data-salida="tras" value="${sa.tras}"></label>` +
                (sa.efecto === 'corte' ? '' : `<label class="pe-mini">Dura (s)<input type="number" class="form-control form-control-sm" min="0.1" max="30" step="0.1" data-salida="dur" value="${sa.dur}"></label>`) + '</div>' : '<div class="mb-2"></div>');
    }
    // El cambio de un campo de énfasis o de salida. Devuelve true si era de aquí.
    function campoAnimacion(el, t) {
        if (t.dataset.enfNuevo != null) {
            if (!t.value) return true;
            const v = t.value, T = linea.calcular(), f = T.filas[escena().elementos.indexOf(el)], ps = poses(el);
            const tras = Math.max(0, Math.round(((linea.nuevoEn() != null && linea.cabezal() > f.fin ? linea.cabezal() : f.fin + 0.3) - f.fin) * 100) / 100);
            (el.enfasis = el.enfasis || []).push(Object.assign({efecto: v, tras, dur: v === 'mover' ? 1.5 : 0.8, veces: 1}, v === 'mover' ? {dx: el.x > 800 ? -400 : 400, dy: 0, zoom: 1, rot: 0} : v === 'pose' ? {personaje: (ps.find(p => p[0] !== el.personaje) || ps[0])[0]} : null));
            el.enfasis.sort((a, b) => a.tras - b.tras);
            cambio('enf-nuevo'); if (v === 'pose') recargar();
            return true;
        }
        if (t.dataset.enfProp) {
            const x = (el.enfasis || [])[+t.dataset.enf];
            if (!x) return true;
            x[t.dataset.enfProp] = t.dataset.enfProp === 'personaje' ? t.value : parseFloat(t.value) || 0;
            cambio('enf-' + el.id + t.dataset.enf + t.dataset.enfProp, {sinPanel: true}); if (t.dataset.enfProp === 'personaje') recargar();
            return true;
        }
        if (t.dataset.salida) {
            const p = t.dataset.salida;
            if (p === 'efecto') {
                if (!t.value) delete el.salida;
                else {
                    const T = linea.calcular(), f = T.filas[escena().elementos.indexOf(el)], t0 = linea.nuevoEn() != null && linea.cabezal() > f.fin ? linea.cabezal() : Math.max(f.h1 || 0, f.fin + 2);
                    el.salida = Object.assign({tras: Math.max(0, Math.round((t0 - f.fin) * 100) / 100), dur: 0.6, hacia: 'derecha'}, el.salida, {efecto: t.value});
                }
                cambio('salida-' + el.id);
            } else { el.salida[p] = p === 'hacia' ? t.value : parseFloat(t.value) || 0; cambio('salida-' + el.id + p, {sinPanel: true}); }
            return true;
        }
        return false;
    }

    // Cámara al grabar o presentar: qué se ve mientras aparece este elemento.
    function htmlCamara(el) {
        const cam = el.camara || {}, modo = cam.modo || 'escena';
        let h = `<div class="pe-camara mb-2"><div class="small fw-semibold mb-1"><i class="fas fa-video me-1"></i>Cámara al grabar o presentar</div>` +
            `<select class="form-select form-select-sm mb-1" data-camara-modo>${opciones([['escena', 'Ver la escena completa'], ['elemento', 'Acercarse a este elemento'], ['parte', 'Acercarse a una parte que yo marco']], modo)}</select>`;
        if (modo === 'elemento') h += `<label class="form-label small mb-0">Aire alrededor: <span>${(cam.cerca || 1.6).toFixed(1)}</span></label>` +
            `<input type="range" class="form-range" min="1" max="3.5" step="0.1" data-camara="cerca" value="${cam.cerca || 1.6}">` +
            '<div class="form-text mt-0">1 = el elemento llena la pantalla; más = se ve más de lo que lo rodea.</div>';
        if (modo === 'parte') h += '<div class="pe-cam-parte"><canvas></canvas></div><div class="form-text mt-0">Arrastre sobre la escena para marcar lo que se debe ver. El cuadro morado es lo que se grabará.</div>';
        if (modo !== 'escena') h += `<div class="form-check mt-1"><label class="form-check-label small"><input class="form-check-input" type="checkbox" data-camara="volver"${cam.volver !== false ? ' checked' : ''}> Al terminar, volver a la escena completa</label></div>` +
            '<button type="button" class="btn btn-sm btn-outline-primary w-100 mt-1" data-ver-camara><i class="fas fa-play me-1"></i>Ver cómo se graba esta escena</button>';
        return h + '</div>';
    }
    function marcoCamara(el) {
        const cam = el.camara || {};
        if (cam.modo === 'parte' && cam.w) return {x: cam.x, y: cam.y, w: cam.w, h: cam.h};
        const w = el.w * 1.6, h = Math.max(el.h * 1.6, w * ALTO / ANCHO);
        return {x: el.x + el.w / 2 - w / 2, y: el.y + el.h / 2 - h / 2, w, h};
    }
    function pintarCamaras() {
        const el = elemento();
        if (!el || !el.camara || el.camara.modo !== 'parte') return;
        $$('.pe-cam-parte canvas').forEach(cv => {
            const ancho = cv.clientWidth || 260, dpr = Math.min(2, window.devicePixelRatio || 1);
            cv.width = Math.round(ancho * dpr); cv.height = Math.round(ancho * dpr * ALTO / ANCHO);
            const ctx = cv.getContext('2d'), k = cv.width / ANCHO, r = marcoCamara(el);
            motor.dibujarEscena(actual, ctx, cv.width, cv.height);
            ctx.save(); ctx.fillStyle = 'rgba(15,23,42,0.35)';
            ctx.beginPath(); ctx.rect(0, 0, cv.width, cv.height); ctx.rect(r.x * k, r.y * k, r.w * k, r.h * k); ctx.fill('evenodd');
            ctx.strokeStyle = '#7c3aed'; ctx.lineWidth = 2 * dpr; ctx.strokeRect(r.x * k, r.y * k, r.w * k, r.h * k); ctx.restore();
        });
    }
    // Marcar la parte: arrastrar sobre la miniatura de la escena (el cuadro queda en formato de pantalla, 16:9).
    document.addEventListener('pointerdown', ev => {
        const cv = ev.target.closest && ev.target.closest('.pe-cam-parte canvas'), el = elemento();
        if (!cv || !el || !el.camara) return;
        ev.preventDefault();
        const caja = cv.getBoundingClientRect(), aEscena = e => [(e.clientX - caja.left) / caja.width * ANCHO, (e.clientY - caja.top) / caja.height * ALTO];
        const [x0, y0] = aEscena(ev);
        const mover = e => {
            const [x1, y1] = aEscena(e);
            let w = Math.max(60, Math.abs(x1 - x0)), h = w * ALTO / ANCHO;
            if (Math.abs(y1 - y0) > h) { h = Math.abs(y1 - y0); w = h * ANCHO / ALTO; }
            Object.assign(el.camara, {x: Math.round(x1 < x0 ? x0 - w : x0), y: Math.round(y1 < y0 ? y0 - h : y0), w: Math.round(w), h: Math.round(h)});
            pintarCamaras();
        };
        const soltar = () => {
            window.removeEventListener('pointermove', mover); window.removeEventListener('pointerup', soltar);
            cambio('camara-' + el.id, {sinPanel: true});
        };
        window.addEventListener('pointermove', mover); window.addEventListener('pointerup', soltar);
    });

    function panel(op) {
        const caja = $('#pe-props'), el = elemento();
        let h = '';
        if (!el) {
            h = '<div class="pe-vacio">Toque un elemento del escenario para cambiarlo, o agregue uno con la barra de arriba. Doble clic en un elemento abre la edición rápida.</div>';
        } else h = htmlElemento(el);
        // Orden de aparición de la escena.
        const els = escena() ? escena().elementos : [];
        if (els.length) {
            const nombres = {texto: 'Texto', imagen: 'Imagen', icono: 'Dibujo', forma: 'Forma', personaje: 'Personaje', organizador: 'Mapa'};
            h += '<hr class="my-2"><div class="small fw-semibold mb-1">Orden en que aparecen</div><ol class="small ps-3 mb-0">' +
                els.map(e => `<li><a href="#" data-ir="${e.id}"${e.id === sel ? ' class="fw-bold"' : ''}>${esc(nombres[e.tipo])}${e.habla ? ': ' + esc(e.habla.slice(0, 28)) : e.texto ? ': ' + esc(e.texto.slice(0, 28)) : (e.tipo === 'icono' ? ': ' + esc((dibujoInfo(e.icono) || {}).t || '') : '')}</a></li>`).join('') + '</ol>';
        }
        caja.innerHTML = h;
        pintarCamaras();
        if (!(op && op.sinRapido)) actualizarRapido();
    }

    const props = $('#pe-props');
    function alEntrar(ev) {
        const el = elemento(), t = ev.target, desdeRapido = ev.currentTarget === rapido;
        if (!el) return;
        if (t.dataset.geo || t.dataset.geoParejo != null) return cambiarGeo(el, t);
        if (campoAnimacion(el, t)) { if (desdeRapido) panel({sinRapido: true}); else if (t.dataset.enfProp || (t.dataset.salida && t.dataset.salida !== 'efecto')) actualizarRapido(); return; }
        if (t.dataset.vozPack != null) { el.voz_pack = t.value; cambio('voz-pack', {sinPanel: true}); return; }
        if (t.dataset.camaraModo != null) {
            if (t.value === 'escena') delete el.camara;
            else {
                el.camara = Object.assign({cerca: 1.6, volver: true}, el.camara || {}, {modo: t.value});
                if (t.value === 'parte' && !el.camara.w) Object.assign(el.camara, marcoCamara(Object.assign({}, el, {camara: {}})));
            }
            cambio('camara-' + el.id); return;
        }
        if (t.dataset.camara) {
            el.camara = el.camara || {modo: 'elemento'};
            if (t.dataset.camara === 'volver') el.camara.volver = t.checked;
            else {
                el.camara.cerca = parseFloat(t.value) || 1.6;
                const s = t.previousElementSibling && t.previousElementSibling.querySelector('span');
                if (s) s.textContent = el.camara.cerca.toFixed(1);
            }
            cambio('camara-' + el.id + t.dataset.camara, {sinPanel: true});
            if (desdeRapido) panel({sinRapido: true}); else actualizarRapido();
            return;
        }
        if (t.dataset.rapidoEsc) { escena()[t.dataset.rapidoEsc] = t.value; cambio('esc-' + escena().id + 'tr', {sinPanel: true}); panelEscena(); return; }
        if (t.dataset.prop) {
            const p = t.dataset.prop;
            el[p] = t.type === 'checkbox' ? t.checked : ['tam', 'grosor', 'opacidad', 'bx', 'by', 'bw'].includes(p) ? parseFloat(t.value) || 0 : t.value;
            if (p === 'boca' || p === 'voz_escena') recargar();
            cambio('prop-' + el.id + p, {sinPanel: true});
            if (p === 'grosor') t.previousElementSibling.textContent = t.previousElementSibling.textContent.replace(/[\d.]+$/, t.value);
        } else if (t.dataset.entrada) {
            const p = t.dataset.entrada;
            el.entrada = el.entrada || {};
            if (p === 'efecto') ponerEfecto(el, t.value);
            else el.entrada[p] = p === 'junto' ? t.checked : p === 'desde' ? t.value : parseFloat(t.value) || 0;
            cambio('entrada-' + el.id + p, {sinPanel: true});
        }
        // El otro lugar donde se edita el mismo elemento se pone al día (sin quitarle el cursor a este).
        if (desdeRapido) panel({sinRapido: true}); else actualizarRapido();
    }
    function alCambiar(ev) {
        if (ev.target.id === 'pe-expresion') {          // mismo personaje con otra expresión (cada dibujo trae su boca)
            const el = elemento();
            if (el && el.tipo === 'personaje' && MotorPresentacion.PERSONAJES[ev.target.value]) {
                el.personaje = ev.target.value; delete el.bx; delete el.by; delete el.bw;
                cambio('personaje'); recargar();
            }
            return;
        }
        if (ev.target.dataset.entrada === 'efecto' || ev.target.dataset.prop === 'forma') panel();
    }
    function alClic(ev) {
        const el = elemento(), b = ev.target.closest('button,a');
        if (!b) return;
        if (b.dataset.ir) { ev.preventDefault(); sel = b.dataset.ir; seleccion(); panel(); if (dobleToque(b.dataset.ir)) abrirRapido(b.dataset.ir, ev.clientX, ev.clientY); return; }
        if (b.hasAttribute('data-cerrar-rapido')) { cerrarRapido(); return; }
        if (b.hasAttribute('data-previa-otra')) { previa.t0 = performance.now(); return; }
        if (b.dataset.enfQuitar && el) { el.enfasis.splice(+b.dataset.enfQuitar, 1); cambio('enf-quitar'); return; }
        if (b.hasAttribute('data-ver-camara')) { cerrarRapido(); $('#pe-ver-escena').click(); return; }
        if (!el) return;
        if (b.dataset.estilo) { ponerEfecto(el, b.dataset.estilo); cambio('estilo-rapido'); return; }
        if (b.dataset.girar) { el.giro = Math.round(((el.giro || 0) + +b.dataset.girar + 540) % 360 - 180); cambio('girar-' + el.id); return; }
        if (b.dataset.manoEl) { el.mano_el = el.mano_el === b.dataset.manoEl ? '' : b.dataset.manoEl; cambio('mano-el-' + el.id); return; }
        if (b.dataset.voltear) { const k = b.dataset.voltear === 'h' ? 'espejo_h' : 'espejo_v'; el[k] = !el[k]; cambio('voltear'); return; }
        if (b.hasAttribute('data-centrar')) { el.x = Math.round((ANCHO - el.w) / 2); el.y = Math.round((ALTO - el.h) / 2); cambio('centrar'); return; }
        if (b.dataset.alternar) { el[b.dataset.alternar] = !el[b.dataset.alternar]; cambio('alt'); }
        else if (b.dataset.alinear) { el.alinear = b.dataset.alinear; cambio('alinear'); }
        else if (b.dataset.quitar) { el[b.dataset.quitar] = ''; cambio('quitar'); }
        else if (b.dataset.orden) moverOrden(parseInt(b.dataset.orden, 10));
        else if (b.id === 'pe-dup-el') duplicarElemento();
        else if (b.id === 'pe-paso-pintar') pasoDePintar();
        else if (b.id === 'pe-del-el') borrarElemento();
        else if (b.id === 'pe-cambiar-icono') { reemplazarIcono = true; bootstrap.Modal.getOrCreateInstance('#pe-modal-icono').show(); }
        else if (b.id === 'pe-cambiar-personaje') { reemplazarPersonaje = true; bootstrap.Modal.getOrCreateInstance('#pe-modal-personaje').show(); }
        else if (b.id === 'pe-boca-original') { delete el.bx; delete el.by; delete el.bw; cambio('boca-original'); }
        else if (b.id === 'pe-cambiar-imagen') { reemplazarImagen = true; bootstrap.Modal.getOrCreateInstance('#pe-modal-imagen').show(); }
        else if (b.id === 'pe-editar-mapa') abrirMappo(el);
        else if (b.id === 'pe-mapa-copia') copiaMappo(el);
    }
    [props, rapido].forEach(caja => {
        caja.addEventListener('input', alEntrar);
        caja.addEventListener('change', alCambiar);
        caja.addEventListener('click', alClic);
    });

    // Tamaño, giro y espejo con números (edición rápida).
    let parejo = true;
    function cambiarGeo(el, t) {
        if (t.dataset.geoParejo != null) { parejo = t.checked; return; }
        const g = t.dataset.geo, v = parseFloat(t.value);
        if (!isFinite(v)) return;
        if (g === 'giro') el.giro = Math.max(-360, Math.min(360, Math.round(v)));
        else {
            const cx = el.x + el.w / 2, cy = el.y + el.h / 2, n = Math.max(10, Math.min(8000, v));
            let w = el.w, h = el.h;
            if (g === 'w') { if (parejo) h = h * n / w; w = n; } else { if (parejo) w = w * n / h; h = n; }
            if (el.tipo === 'texto' && parejo) el.tam = Math.max(8, Math.round((el.tam || 48) * w / el.w));
            el.w = Math.round(w); el.h = Math.round(h); el.x = Math.round(cx - w / 2); el.y = Math.round(cy - h / 2);
        }
        cambio('geo-' + el.id + g, {sinPanel: true});
        const caja = t.closest('.pe-geo');
        if (caja) ['w', 'h'].forEach(k => { const i = caja.querySelector(`[data-geo=${k}]`); if (i && i !== t) i.value = Math.round(el[k]); });
    }

    // Doble toque (para listas que se redibujan entre un clic y otro).
    let ultimoToque = {id: null, t: 0};
    function dobleToque(id) {
        const ahora = Date.now(), doble = ultimoToque.id === id && ahora - ultimoToque.t < 420;
        ultimoToque = {id: doble ? null : id, t: ahora};
        return doble;
    }

    // --- Edición rápida (doble clic) ---------------------------------------------------------------------------
    function htmlRapido(el) {
        const en = el.entrada || {}, nombres = {texto: 'Texto', imagen: 'Imagen', icono: 'Dibujo', forma: 'Forma', organizador: 'Mapa', personaje: 'Personaje'};
        const estilos = [['dibujar', el.tipo === 'texto' ? 'Escribir' : 'Dibujar', 'fa-pen-nib'], ['revelar', 'Pintar', 'fa-paint-roller'],
            ['mano', 'Colocar con la mano', 'fa-hand'], ...(el.tipo === 'texto' ? [['maquina', 'Máquina', 'fa-keyboard']] : []),
            ...(el.tipo === 'organizador' ? [['partes', 'Por partes', 'fa-list-ol']] : []),
            ...(el.tipo === 'texto' ? [['palabras', 'Palabras', 'fa-align-left'], ['letras', 'Letras', 'fa-text-height']] : []),
            ['entrar', 'Entrar', 'fa-right-to-bracket'], ['rebotar', 'Rebotar', 'fa-basketball'], ['zoom', 'Zoom', 'fa-magnifying-glass-plus'],
            ['aparecer', 'Aparecer', 'fa-wand-magic-sparkles'], ['ninguno', 'Ya está', 'fa-thumbtack']];
        let h = `<div class="pe-rapido-cab"><b><i class="fas fa-sliders me-1"></i>${nombres[el.tipo]}${el.texto ? ': ' + esc(el.texto.split('\n')[0].slice(0, 24)) : ''}</b>` +
            `<button type="button" class="btn-close btn-sm" data-cerrar-rapido title="Cerrar (Esc)"></button></div><div class="pe-rapido-cuerpo">` +
            `<div class="pe-rapido-previa"><canvas aria-label="Vista previa de cómo aparece"></canvas>` +
            `<button type="button" class="btn btn-sm btn-light" data-previa-otra title="Ver otra vez"><i class="fas fa-rotate-right"></i></button>` +
            `<span class="pe-previa-tiempo"></span></div>` +
            `<div class="small fw-semibold mb-1">¿Cómo aparece?</div><div class="pe-rapido-estilos mb-2">` +
            estilos.map(([v, t, i]) => `<button type="button" class="btn btn-sm ${en.efecto === v ? 'btn-primary' : 'btn-outline-secondary'}" data-estilo="${v}"><i class="fas ${i} me-1"></i>${t}</button>`).join('') + '</div>' +
            htmlElemento(el) +
            `<div class="pe-geo"><hr class="my-2"><div class="small fw-semibold mb-1"><i class="fas fa-up-right-and-down-left-from-center me-1"></i>Tamaño, giro y espejo</div>` +
            `<div class="row g-1 mb-1"><div class="col-4"><label class="form-label small mb-0">Ancho</label><input type="number" class="form-control form-control-sm" data-geo="w" min="10" max="8000" value="${Math.round(el.w)}"></div>` +
            `<div class="col-4"><label class="form-label small mb-0">Alto</label><input type="number" class="form-control form-control-sm" data-geo="h" min="10" max="8000" value="${Math.round(el.h)}"></div>` +
            `<div class="col-4"><label class="form-label small mb-0">Giro (°)</label><input type="number" class="form-control form-control-sm" data-geo="giro" min="-360" max="360" value="${Math.round(el.giro || 0)}"></div></div>` +
            `<div class="form-check small mb-1"><label class="form-check-label"><input type="checkbox" class="form-check-input" data-geo-parejo${parejo ? ' checked' : ''}> Estirar parejo (sin deformar)</label></div>` +
            `<div class="d-flex flex-wrap gap-1 mb-1"><button type="button" class="btn btn-sm btn-outline-secondary" data-girar="-15" title="Girar a la izquierda"><i class="fas fa-rotate-left"></i> 15°</button>` +
            `<button type="button" class="btn btn-sm btn-outline-secondary" data-girar="15" title="Girar a la derecha"><i class="fas fa-rotate-right"></i> 15°</button>` +
            `<button type="button" class="btn btn-sm ${el.espejo_h ? 'btn-secondary' : 'btn-outline-secondary'}" data-voltear="h" title="Voltear de izquierda a derecha"><i class="fas fa-left-right"></i></button>` +
            `<button type="button" class="btn btn-sm ${el.espejo_v ? 'btn-secondary' : 'btn-outline-secondary'}" data-voltear="v" title="Voltear de arriba a abajo"><i class="fas fa-up-down"></i></button>` +
            `<button type="button" class="btn btn-sm btn-outline-secondary" data-centrar title="Llevar al centro de la escena"><i class="fas fa-crosshairs"></i></button></div>` +
            `<div class="form-text mt-0">En el escenario: las esquinas estiran parejo (Mayús: libre), los lados estiran hacia ese lado, Alt estira desde el centro y el punto de arriba gira.</div></div>`;
        if (!mundo()) h += `<hr class="my-2"><label class="form-label small mb-1">${forma() === 'pizarra' ? 'Cómo cambia la hoja (esta escena)' : 'Transición al llegar a esta escena'}</label>` +
            `<select class="form-select form-select-sm mb-1" data-rapido-esc="transicion">${opciones(TRANSICIONES, escena().transicion)}</select>`;
        return h + '</div>';
    }
    function abrirRapido(id, x, y) {
        sel = id; seleccion(); panel({sinRapido: true});
        rapido.hidden = false;
        pintarRapido();
        const r = rapido.getBoundingClientRect();
        rapido.style.left = Math.max(8, Math.min(innerWidth - r.width - 8, x + 18)) + 'px';
        rapido.style.top = Math.max(8, Math.min(innerHeight - r.height - 8, y - 40)) + 'px';
    }
    function pintarRapido() {
        const el = elemento();
        if (!el) return cerrarRapido();
        const cuerpo = $('.pe-rapido-cuerpo', rapido), arriba = cuerpo ? cuerpo.scrollTop : 0;
        rapido.innerHTML = htmlRapido(el);
        $('.pe-rapido-cuerpo', rapido).scrollTop = arriba;
        iniciarPrevia(); pintarCamaras();
    }
    function actualizarRapido() { if (!rapido.hidden) pintarRapido(); }
    function cerrarRapido() { rapido.hidden = true; rapido.innerHTML = ''; cancelAnimationFrame(previa.cuadro); previa.cuadro = 0; }

    // Vista previa: el elemento aparece solo, en bucle, con su efecto, su tiempo y la mano (se reinicia con cada cambio).
    const previa = {cuadro: 0, t0: 0};
    function iniciarPrevia() {
        cancelAnimationFrame(previa.cuadro);
        const cv = $('.pe-rapido-previa canvas', rapido);
        if (!cv) return;
        const dpr = Math.min(2, window.devicePixelRatio || 1), cw = cv.clientWidth || 300, ch = Math.round(cw * 9 / 16);
        cv.width = Math.round(cw * dpr); cv.height = Math.round(ch * dpr);
        previa.t0 = performance.now();
        const paso = ahora => {
            const el = elemento(), s = escena();
            if (!el || rapido.hidden || !cv.isConnected) return;
            const en = el.entrada || {}, efecto = motor.efecto(el), dur = efecto === 'ninguno' ? 0 : (en.dur || 1.5);
            const ciclo = dur + 1.4, t = ((ahora - previa.t0) / 1000) % ciclo, p = dur ? Math.min(1, t / dur) : 1;
            const ctx = cv.getContext('2d'), W = cv.width, H = cv.height;
            ctx.setTransform(1, 0, 0, 1, 0, 0);
            ctx.fillStyle = s.fondo || motor.papel().fondo || '#fff'; ctx.fillRect(0, 0, W, H);
            if (s.escenario && window.Escenarios) { ctx.save(); ctx.scale(W / ANCHO, H / ALTO); motor.fondoEscena(ctx, s); ctx.restore(); }
            // Encuadre: el elemento (girado) con un margen alrededor.
            const g = (el.giro || 0) * Math.PI / 180, bw = Math.abs(el.w * Math.cos(g)) + Math.abs(el.h * Math.sin(g)),
                bh = Math.abs(el.w * Math.sin(g)) + Math.abs(el.h * Math.cos(g));
            // «Colocar con la mano» y «deslizar» traen el elemento desde lejos: el cuadro abarca todo el recorrido.
            const viaje = efecto === 'mano' ? ({abajo: [500, 900], izquierda: [-1700, 150], derecha: [1700, 150], arriba: [300, -1000]}[en.desde || 'abajo'] || [500, 900])
                : efecto === 'entrar' ? ({abajo: [0, 600], izquierda: [-900, 0], derecha: [900, 0], arriba: [0, -600]}[en.desde || 'abajo']) : efecto === 'deslizar' ? [0, 90] : [0, 0];
            const k = Math.min(W / ((bw + Math.abs(viaje[0])) * 1.25), H / ((bh + Math.abs(viaje[1])) * 1.35));
            const cx = el.x + el.w / 2 + viaje[0] / 2, cy = el.y + el.h / 2 + viaje[1] / 2;
            ctx.save();
            ctx.setTransform(k, 0, 0, k, W / 2 - k * cx, H / 2 - k * cy);
            motor.manoEn = null; motor.tActual = t;
            try { motor.dibujarElemento(ctx, s, el, p, {}); } catch (e) { /* un elemento a medio cargar no rompe el editor */ }
            ctx.restore();
            if (motor.manoEn && p < 1) motor.dibujarMano(ctx, motor.manoEn, W, H);
            const etiqueta = $('.pe-previa-tiempo', rapido);
            if (etiqueta) etiqueta.textContent = dur ? `${Math.min(t, dur).toFixed(1)} / ${dur.toFixed(1)} s` : 'Ya está en la escena';
            previa.cuadro = requestAnimationFrame(paso);
        };
        previa.cuadro = requestAnimationFrame(paso);
    }
    // Se cierra al tocar fuera (menos el escenario, la línea de tiempo y las ventanas que abre).
    document.addEventListener('pointerdown', ev => {
        if (rapido.hidden || !ev.target.closest) return;
        if (ev.target.closest('#pe-rapido, #pe-capa, #pe-linea, .modal, #pe-props, .mc')) return;
        cerrarRapido();
    }, true);
    // Se puede arrastrar por la barra de arriba.
    rapido.addEventListener('pointerdown', ev => {
        const cab = ev.target.closest('.pe-rapido-cab');
        if (!cab || ev.target.closest('button')) return;
        const r = rapido.getBoundingClientRect(), dx = ev.clientX - r.left, dy = ev.clientY - r.top;
        const mover = e => { rapido.style.left = Math.max(0, Math.min(innerWidth - 60, e.clientX - dx)) + 'px'; rapido.style.top = Math.max(0, Math.min(innerHeight - 40, e.clientY - dy)) + 'px'; };
        const soltar = () => { removeEventListener('pointermove', mover); removeEventListener('pointerup', soltar); };
        addEventListener('pointermove', mover); addEventListener('pointerup', soltar);
        ev.preventDefault();
    });

    // --- Formas y escenarios -------------------------------------------------------------------------------------
    // Cambiar la forma de una escena adapta las entradas: la mano escribe en TrazoVivo, en Órbita todo está a la vista…
    function ponerForma(s, f) {
        if (c.estilo === 'mixta') s.forma = f;
        const estaba = c.escenas.indexOf(s), antes = actual;
        actual = estaba;
        s.elementos.forEach(el => {
            const v = efectoInicial(el.tipo);
            if (el.tipo === 'personaje' && (el.entrada || {}).efecto === 'aparecer' && f !== 'escenaplay' && f !== 'lienzo') return;
            ponerEfecto(el, v);
        });
        actual = antes;
        if (f === 'pizarra' && s.libre) { delete s.libre; s.elementos.forEach(el => { delete el.entrada.t; el.entrada.junto = false; }); }
        if (f === 'pizarra') s.escenario = '';
        if (f === 'escenaplay' && !s.escenario && !s.fondo) s.escenario = 'formas';
    }
    const nombreEscenario = k => ((window.Escenarios ? Escenarios.LISTA : []).find(e => e.clave === k) || {}).nombre || '';
    function pintarEscenario(cv, k) { if (!window.Escenarios || !k) return; const x = cv.getContext('2d'); x.save(); x.scale(cv.width / ANCHO, cv.height / ALTO); Escenarios.pintar(x, k, 0); x.restore(); }
    const modalEsc = document.getElementById('pe-modal-escenario');
    if (modalEsc && window.Escenarios) {
        modalEsc.addEventListener('show.bs.modal', () => {
            const grupos = {}; Escenarios.LISTA.forEach(e => { (grupos[e.grupo] = grupos[e.grupo] || []).push(e); });
            $('#pe-escenarios').innerHTML = Object.entries(grupos).map(([g, l]) => `<div class="pe-iconos-grupo">${esc(g)}</div><div class="pe-escenarios">` +
                l.map(e => `<button type="button" data-escenario="${e.clave}" class="${escena().escenario === e.clave ? 'activo' : ''}"><canvas width="320" height="180"></canvas><span>${esc(e.nombre)}</span></button>`).join('') + '</div>').join('');
            $$('[data-escenario]', modalEsc).forEach(b => { const cv = $('canvas', b); if (cv) pintarEscenario(cv, b.dataset.escenario); });
        });
        modalEsc.addEventListener('click', ev => {
            const b = ev.target.closest('[data-escenario]');
            if (!b) return;
            const todas = document.getElementById('pe-escenario-todas').checked;
            (todas ? c.escenas.filter(s => forma(s) !== 'pizarra') : [escena()]).forEach(s => { s.escenario = b.dataset.escenario; });
            cambio('escenario'); panelEscena();
            bootstrap.Modal.getOrCreateInstance(modalEsc).hide();
        });
    }

    // --- Panel de la escena -------------------------------------------------------------------------------------
    function panelEscena() {
        const s = escena(), caja = $('#pe-props-escena');
        if (!s) { caja.innerHTML = ''; return; }
        const durVoz = s.voz ? (duraciones[s.voz] || 0) : 0;
        let h = `<label class="form-label small mb-1">Nombre (solo para usted)</label><input class="form-control form-control-sm mb-2" data-esc="titulo" maxlength="120" value="${esc(s.titulo)}" placeholder="${esc(nombreEscena(s))}">`;
        if (c.estilo === 'mixta') h += `<label class="form-label small mb-1">Cómo se ve esta escena</label><div class="pe-formas mb-2">${Object.entries(FORMAS).map(([k, [t, i]]) => `<button type="button" data-forma-escena="${k}" class="${forma(s) === k ? 'activa' : ''}"><i class="fas ${i}"></i>${t}</button>`).join('')}</div>`;
        if (forma(s) !== 'pizarra') h += `<label class="form-label small mb-1">Escenario</label><button type="button" class="pe-escenario-btn mb-2" id="pe-escoger-escenario">${s.escenario ? '<canvas width="160" height="90" data-escenario-mini></canvas>' : '<i class="far fa-image"></i>'}<span>${s.escenario ? esc(nombreEscenario(s.escenario)) : 'Sin escenario'}<small>${s.escenario ? 'Cambiar' : 'Escoger uno'}</small></span></button>`;
        if (!mundo()) h += `<label class="form-label small mb-1">${forma() === 'pizarra' ? 'Cómo cambia la hoja' : 'Transición al llegar'}</label><select class="form-select form-select-sm mb-2" data-esc="transicion">${opciones(TRANSICIONES, s.transicion)}</select>`;
        else h += '<p class="small text-muted mb-2">La cámara vuela hasta esta escena. Ubíquela con el botón «Mapa».</p>';
        h += `<label class="form-label small mb-1">Se queda (s) después de animar</label><input type="number" class="form-control form-control-sm mb-2" min="0" max="120" step="0.5" data-esc="espera" value="${s.espera}">` +
            `<label class="form-label small mb-1">Fondo de esta escena</label>${colorCampo('fondo', s.fondo, 'Quitar').replace('data-prop', 'data-esc').replace('data-quitar', 'data-esc-quitar')}` +
            `<hr class="my-2"><div class="small fw-semibold mb-1"><i class="fas fa-microphone-lines me-1"></i>Guion (lo que se lee en voz alta)</div>` +
            `<textarea class="form-control form-control-sm mb-1" rows="4" maxlength="3000" data-esc="narracion" placeholder="Escriba lo que dice la voz en esta escena. Si lo deja vacío, se leen los textos que se ven.">${esc(s.narracion || '')}</textarea>` +
            `<select class="form-select form-select-sm mb-1" data-esc="voz_rol" title="Quién lee">${opciones(ROLES_VOZ, s.voz_rol || 'auto')}</select>` +
            `<button type="button" class="btn btn-sm btn-outline-danger w-100 mb-2" id="pe-narrar-una" title="Leer el guion de esta escena con las voces elegidas en «Narrar»"><i class="fas fa-wand-magic-sparkles me-1"></i>Narrar esta escena</button>` +
            `<div class="small fw-semibold mb-1"><i class="fas fa-microphone me-1"></i>Voz de la escena</div><div class="pe-voz mb-1">` +
            (s.voz ? `<audio controls preload="none" src="${urlAudio(s.voz)}" style="height:30px;max-width:100%"></audio><span class="small text-muted">${durVoz.toFixed(1)} s</span><button type="button" class="btn btn-sm btn-link text-danger" id="pe-voz-quitar">Quitar</button>`
                : `<button type="button" class="btn btn-sm btn-outline-danger" id="pe-grabar"><i class="fas fa-circle me-1"></i>Grabar</button><label class="btn btn-sm btn-outline-secondary mb-0">Subir audio<input type="file" accept="audio/*" hidden id="pe-voz-archivo"></label>`) +
            `</div><p class="small text-muted">La escena dura por lo menos lo que dura la voz, y la mano escribe a su ritmo.</p>` +
            `<label class="form-label small mb-1">Notas para usted (salen en el PowerPoint)</label><textarea class="form-control form-control-sm mb-2" rows="3" data-esc="notas">${esc(s.notas)}</textarea>`;
        setTimeout(() => $$('[data-escenario-mini]', caja).forEach(cv => pintarEscenario(cv, s.escenario)), 0);
        if (mundo()) h += `<div class="small fw-semibold mb-1">Ubicación en la ${c.estilo === 'lienzo' ? 'Órbita' : 'pizarra'}</div><div class="row g-1 mb-1">` +
            [['x', 'X', 10], ['y', 'Y', 10], ['escala', 'Tamaño', 0.1], ['giro', 'Giro', 1]].map(([k, t, paso]) =>
                `<div class="col-6"><label class="form-label small mb-0">${t}</label><input type="number" class="form-control form-control-sm" step="${paso}" data-esc="${k}" value="${s[k]}"></div>`).join('') + '</div>';
        caja.innerHTML = h;
    }
    const propsEsc = $('#pe-props-escena');
    propsEsc.addEventListener('input', ev => {
        const s = escena(), t = ev.target, k = t.dataset.esc;
        if (!s || !k) return;
        s[k] = ['espera', 'x', 'y', 'escala', 'giro'].includes(k) ? (parseFloat(t.value) || (k === 'escala' ? 1 : 0)) : t.value;
        cambio('esc-' + s.id + k, {sinPanel: true});
    });
    propsEsc.addEventListener('click', ev => {
        const s = escena(), b = ev.target.closest('button');
        if (!b || !s) return;
        if (b.dataset.formaEscena) { ponerForma(s, b.dataset.formaEscena); cambio('forma'); panelEscena(); lista(); visibles(); }
        else if (b.id === 'pe-escoger-escenario') bootstrap.Modal.getOrCreateInstance('#pe-modal-escenario').show();
        else if (b.dataset.escQuitar) { s[b.dataset.escQuitar] = ''; cambio('esc-quitar'); panelEscena(); }
        else if (b.id === 'pe-voz-quitar') { s.voz = null; cambio('voz'); panelEscena(); }
        else if (b.id === 'pe-grabar') grabar(b);
        else if (b.id === 'pe-narrar-una') narrarEscenas([actual], b);
    });
    propsEsc.addEventListener('change', ev => {
        if (ev.target.id === 'pe-voz-archivo' && ev.target.files[0]) subirAudio(ev.target.files[0], null).then(id => { if (id) { escena().voz = id; cambio('voz'); panelEscena(); } });
    });

    function duracionDe(blob) {
        return new Promise(res => {
            const a = new Audio(); a.preload = 'metadata';
            a.onloadedmetadata = () => res(isFinite(a.duration) ? a.duration : 0);
            a.onerror = () => res(0);
            a.src = URL.createObjectURL(blob);
        });
    }
    async function subirAudio(blob, duracion) {
        if (duracion == null) duracion = await duracionDe(blob);
        const fd = new FormData();
        fd.append('audio', blob, blob.name || 'voz.webm'); fd.append('duracion', duracion || 0);
        estado('Subiendo audio…');
        const r = await fetch(raiz.dataset.subirAudio, {method: 'POST', headers: {'X-CSRFToken': csrf}, body: fd});
        const d = await r.json().catch(() => ({}));
        if (!d.ok) { alert(d.error || 'No se pudo subir el audio.'); estado(sucio ? 'Sin guardar' : 'Guardado'); return null; }
        duraciones[d.id] = d.duracion;
        motor.op.duracionAudio = duraciones;
        return d.id;
    }
    let grabadora = null;
    async function grabar(boton) {
        if (grabadora) { grabadora.stop(); return; }
        let flujo;
        try { flujo = await navigator.mediaDevices.getUserMedia({audio: true}); }
        catch (e) { alert('No se pudo usar el micrófono. Revise el permiso del navegador.'); return; }
        const tipo = ['audio/webm;codecs=opus', 'audio/webm', 'audio/mp4', 'audio/ogg'].find(t => window.MediaRecorder && MediaRecorder.isTypeSupported(t)) || '';
        grabadora = new MediaRecorder(flujo, tipo ? {mimeType: tipo} : undefined);
        const partes = [], t0 = Date.now(), s = escena();
        grabadora.ondataavailable = e => { if (e.data.size) partes.push(e.data); };
        grabadora.onstop = async () => {
            flujo.getTracks().forEach(t => t.stop());
            const blob = new Blob(partes, {type: (grabadora.mimeType || 'audio/webm').split(';')[0]});
            grabadora = null;
            const id = await subirAudio(blob, (Date.now() - t0) / 1000);
            if (id) { s.voz = id; cambio('voz'); }
            panelEscena();
        };
        grabadora.start();
        boton.innerHTML = '<i class="fas fa-stop me-1"></i>Detener'; boton.classList.add('pe-grabando');
    }

    // --- Narración: la presentación se lee sola -------------------------------------------------------------------
    // Cada escena tiene su guion y quién lo lee. La voz (gratis en el navegador o premium con ElevenLabs) queda como
    // audio de la escena: suena al presentar, entra en el video y la mano escribe a su ritmo.
    const ROLES_VOZ = [['auto', 'Lee: según el personaje'], ['narradora', 'Lee: narradora'], ['narrador', 'Lee: narrador'], ['profesora', 'Lee: profesora'], ['profesor', 'Lee: profesor']];
    const PAPELES = [['narradora', 'Narradora'], ['narrador', 'Narrador'], ['profesora', 'Profesora'], ['profesor', 'Profesor']];
    const premium = (() => { try { return JSON.parse($('#pe-voz-premium').textContent) || {}; } catch (e) { return {}; } })();
    const VOZ_HOMBRE = /^(docente-hombre|rector-|coordinador-|docente-matematicas|padre-|abuelo|campesino|buho-profesor)/;
    const VOZ_MUJER = /^(docente-mujer|rectora|coordinadora-|orientadora|docente-rural|secretaria|madre-|abuela|medica|cientifica)/;
    function rolDe(s) {
        if (s.voz_rol && s.voz_rol !== 'auto') return s.voz_rol;
        const p = s.elementos.find(e => e.tipo === 'personaje' && (VOZ_HOMBRE.test(e.personaje) || VOZ_MUJER.test(e.personaje)));
        return p ? (VOZ_HOMBRE.test(p.personaje) ? 'profesor' : 'profesora') : 'narradora';
    }
    function guionDe(s, conTextos) {
        const g = (s.narracion || '').trim();
        if (g || !conTextos) return g;
        return s.elementos.filter(e => !e.oculto && ((e.tipo === 'texto' && e.texto) || (e.tipo === 'personaje' && e.habla && !e.voz)))
            .map(e => (e.tipo === 'texto' ? e.texto : e.habla).replace(/\s*\n\s*/g, '. ').trim())
            .map(t => /[.!?:;]$/.test(t) ? t : t + '.').join(' ');
    }
    const $n = id => document.getElementById(id);
    const motorVoz = () => (($n('pn-premium') || {}).checked && premium.activo) ? 'premium' : 'gratis';
    function listaVoces() {
        return motorVoz() === 'premium' ? (premium.voces || []).map(v => [v.id, v.nombre])
            : (window.VozGratis ? [...VozGratis.mias(), ...VozGratis.VOCES].map(v => [v.id, v.nombre]) : []);
    }
    let elegidas = {gratis: {}, premium: {}};
    try { elegidas = Object.assign(elegidas, JSON.parse(localStorage.getItem('pe-voces') || '{}')); } catch (e) { /* sin almacenamiento */ }
    function vozDe(rol) {
        const m = motorVoz(), lista = listaVoces().map(v => v[0]);
        const v = elegidas[m][rol];
        if (v && lista.includes(v)) return v;
        return m === 'premium' ? (lista.includes(rol) ? rol : lista[0]) : (window.VozGratis ? VozGratis.POR_ROL[rol] : '');
    }
    function pintarPapeles() {
        const caja = $n('pn-papeles');
        if (!caja) return;
        const voces = listaVoces(), gratis = motorVoz() !== 'premium';
        caja.innerHTML = PAPELES.map(([rol, nombre]) => `<div class="col-6 col-md-3"><label class="form-label mb-0 small">${nombre}</label>` +
            `<select class="form-select form-select-sm" data-papel="${rol}">${gratis ? opcionesVoces(vozDe(rol)) : opciones(voces, vozDe(rol))}</select></div>`).join('');
        $n('pn-vel-fila').style.display = motorVoz() === 'premium' ? 'none' : '';
    }
    function guardarElegidas() { try { localStorage.setItem('pe-voces', JSON.stringify(elegidas)); } catch (e) { /* sin almacenamiento */ } }
    const modalNarrar = $n('pe-modal-narrar');
    if (modalNarrar) {
        modalNarrar.addEventListener('show.bs.modal', () => { pintarPapeles(); pintarListaNarrar(); pintarHablantes(); });
        $n('pn-pj-hacer').addEventListener('click', ev => voz_a_todos(ev.currentTarget));
        modalNarrar.addEventListener('change', ev => {
            const t = ev.target;
            if (t.name === 'pn-motor') pintarPapeles();
            else if (t.dataset.papel) { elegidas[motorVoz()][t.dataset.papel] = t.value; guardarElegidas(); }
            if (t.id === 'pn-cuales' || t.id === 'pn-textos') pintarListaNarrar();
        });
        $n('pn-vel').addEventListener('input', ev => { $n('pn-vel-txt').textContent = (+ev.target.value).toFixed(2) + '×'; });
        $n('pn-narrar').addEventListener('click', () => {
            const todas = $n('pn-cuales').value === 'todas', conTextos = $n('pn-textos').checked;
            const cuales = c.escenas.map((s, i) => i).filter(i => (todas || !c.escenas[i].voz) && guionDe(c.escenas[i], conTextos));
            if (!cuales.length) { $n('pn-estado').textContent = 'No hay escenas para narrar (¿ya tienen voz o no tienen guion?).'; return; }
            narrarEscenas(cuales, $n('pn-narrar'));
        });
        $n('pn-probar').addEventListener('click', async () => {
            const b = $n('pn-probar');
            b.disabled = true;
            try {
                const r = await generarVoz('Hola. Así se escucha esta voz en sus presentaciones.', 'narradora', m => { $n('pn-estado').textContent = m; });
                $n('pn-estado').textContent = '';
                const a = new Audio(URL.createObjectURL(r.blob)); a.play().catch(() => {});
            } catch (e) { $n('pn-estado').textContent = e.message; }
            b.disabled = false;
        });
    }
    function pintarListaNarrar(marcas) {
        const ol = $n('pn-lista');
        if (!ol) return;
        const conTextos = $n('pn-textos').checked;
        ol.innerHTML = c.escenas.map((s, i) => {
            const g = guionDe(s, conTextos), m = (marcas || {})[i];
            const rol = PAPELES.find(p => p[0] === rolDe(s))[1];
            return `<li><b>${esc(s.titulo || nombreEscena(s))}</b> · <span class="text-muted">${rol}</span> · ` +
                (m || (s.voz ? `<span class="text-success">con voz (${(duraciones[s.voz] || 0).toFixed(1)} s)</span>` : g ? '<span class="text-muted">lista para narrar</span>' : '<span class="text-warning">sin guion</span>')) +
                (g ? `<div class="text-muted text-truncate" style="max-width:100%">${esc(g.slice(0, 160))}</div>` : '') + '</li>';
        }).join('');
    }
    // texto → {blob, duracion}. En premium el servidor ya guarda el audio y responde con su id.
    async function generarVoz(texto, rol, aviso) {
        if (motorVoz() === 'premium') {
            aviso && aviso('ElevenLabs está leyendo…');
            const r = await fetch(raiz.dataset.narrar, {method: 'POST', headers: {'X-CSRFToken': csrf, 'Content-Type': 'application/json'},
                body: JSON.stringify({texto, voz: vozDe(rol)})});
            const d = await r.json().catch(() => ({}));
            if (!d.ok) throw new Error(d.error || 'No se pudo narrar.');
            if (d.quedan != null && $n('pn-quedan')) $n('pn-quedan').textContent = d.quedan;
            duraciones[d.id] = d.duracion; motor.op.duracionAudio = duraciones;
            const blob = await (await fetch(urlAudio(d.id))).blob().catch(() => null);
            return {id: d.id, blob, duracion: d.duracion};
        }
        if (!window.VozGratis) throw new Error('La voz gratis no cargó. Recargue la página.');
        const mb = n => (n / 1048576).toFixed(0);
        return VozGratis.decir(texto, {voz: vozDe(rol), vel: +(($n('pn-vel') || {}).value || 1),
            avance: (que, llevo, total) => aviso && aviso(`Descargando ${que === 'voz' ? 'la voz' : 'el lector'} (solo la primera vez): ${mb(llevo)}${total ? ' de ' + mb(total) : ''} MB`)});
    }
    let narrando = false;
    async function narrarEscenas(indices, boton) {
        if (narrando) return;
        narrando = true;
        const conTextos = $n('pn-textos') ? $n('pn-textos').checked : true;
        const original = boton ? boton.innerHTML : '';
        const barra = $n('pn-barra'), marcas = {};
        if (barra) barra.classList.remove('d-none');
        let hechas = 0, error = '';
        for (const i of indices) {
            const s = c.escenas[i], texto = guionDe(s, conTextos);
            if (!texto) { marcas[i] = '<span class="text-warning">sin guion</span>'; continue; }
            const aviso = m => { estado(m); if (boton) boton.innerHTML = '<i class="fas fa-spinner fa-spin me-1"></i>' + esc(m.length > 40 ? 'Narrando…' : m); marcas[i] = `<span class="text-primary">${esc(m)}</span>`; pintarListaNarrar(marcas); };
            aviso(`Narrando ${hechas + 1} de ${indices.length}…`);
            try {
                const r = await generarVoz(texto, rolDe(s), aviso);
                const id = r.id || await subirAudio(new File([r.blob], 'voz.wav', {type: 'audio/wav'}), r.duracion);
                if (!id) throw new Error('No se pudo guardar la voz.');
                s.voz = id;
                marcas[i] = `<span class="text-success">narrada (${(r.duracion || 0).toFixed(1)} s)</span>`;
                hechas++;
                cambio('narrar-' + s.id, {sinPanel: true});
            } catch (e) {
                error = e.message || String(e);
                marcas[i] = `<span class="text-danger">${esc(error)}</span>`;
                pintarListaNarrar(marcas);
                break;
            }
            if (barra) barra.firstElementChild.style.width = Math.round(100 * (indices.indexOf(i) + 1) / indices.length) + '%';
            pintarListaNarrar(marcas);
        }
        motor.poner(c); dibujar(); panel();
        if (boton) boton.innerHTML = original;
        if (barra) setTimeout(() => barra.classList.add('d-none'), 1500);
        const msg = error ? `Se detuvo: ${error}` : `Listo: ${hechas} escena${hechas === 1 ? '' : 's'} con voz. Presente o descargue el video.`;
        if ($n('pn-estado')) $n('pn-estado').textContent = msg;
        estado(sucio ? 'Sin guardar' : 'Guardado');
        if (!$n('pe-modal-narrar').classList.contains('show') && error) alert(msg);
        narrando = false;
    }

    // Guion en Word y Excel: se guarda antes de bajarlo; el Excel editado se sube y la página se recarga con los cambios.
    $$('[data-guardar-antes]').forEach(a => a.addEventListener('click', async ev => {
        if (!sucio) return;
        ev.preventDefault();
        clearTimeout(temporizador); await guardar();
        location.href = a.href;
    }));
    const subirGuion = $('#pe-guion-subir');
    if (subirGuion) subirGuion.addEventListener('change', async () => {
        const f = subirGuion.files[0];
        if (!f) return;
        clearTimeout(temporizador); await guardar();
        const fd = new FormData(); fd.append('archivo', f);
        estado('Subiendo el guion…');
        const r = await fetch(subirGuion.dataset.url, {method: 'POST', headers: {'X-CSRFToken': csrf}, body: fd});
        const d = await r.json().catch(() => ({}));
        subirGuion.value = '';
        if (!d.ok) { alert(d.error || 'No se pudo leer el guion.'); estado(sucio ? 'Sin guardar' : 'Guardado'); return; }
        alert(`Guion actualizado: ${d.cambiadas} escena${d.cambiadas === 1 ? '' : 's'} cambiada${d.cambiadas === 1 ? '' : 's'}` +
            (d.nuevas ? ` y ${d.nuevas} nueva${d.nuevas === 1 ? '' : 's'}` : '') + '. Si cambió el guion, vuelva a «Narrar» esas escenas (elija «Todas»).');
        sucio = false; location.reload();
    });

    // --- Estilo (tema) ------------------------------------------------------------------------------------------
    function muestraMano() {
        const img = $('#pe-mano-muestra'), conImagen = !!c.mano_img, sin = !conImagen && c.mano === 'ninguna';
        if (img) {
            img.style.visibility = sin ? 'hidden' : 'visible';
            if (!sin) img.src = conImagen ? MotorPresentacion.urlMano(c.mano_img) : MotorPresentacion.svgMano(c.mano || 'marcador', c.piel);
        }
        const dib = $('#pe-mano-dibujada'); if (dib) dib.style.display = conImagen ? 'none' : '';
        const piel = $('#pe-piel'); if (piel) piel.disabled = c.mano === 'lapiz' || sin;
    }
    function panelTema() {
        $$('[data-tema]').forEach(n => { n.value = c.tema[n.dataset.tema] || (n.type === 'color' ? '#ffffff' : ''); });
        $$('[data-raiz]').forEach(n => { n.value = c[n.dataset.raiz] || (n.dataset.raiz === 'mano_img' ? '' : n.options[0].value); });
        $$('[data-raiz-si]').forEach(n => { n.checked = c[n.dataset.raizSi] !== false; });
        muestraMano();
        $$('.pe-si-color').forEach(n => { n.style.display = c.tema.papel === 'color' ? '' : 'none'; });
        const m = c.musica || {};
        $('#pe-musica').innerHTML = m.audio
            ? `<audio controls preload="none" src="${urlAudio(m.audio)}" style="height:30px;width:100%"></audio><label class="form-label small mb-0 mt-1">Volumen</label><input type="range" class="form-range" min="0" max="1" step="0.05" id="pe-musica-vol" value="${m.volumen}"><button type="button" class="btn btn-sm btn-link text-danger p-0" id="pe-musica-quitar">Quitar música</button>`
            : '<label class="btn btn-sm btn-outline-secondary mb-0">Subir música<input type="file" accept="audio/*" hidden id="pe-musica-archivo"></label><p class="small text-muted mb-0 mt-1">Use música libre o propia.</p>';
    }
    $('#pe-tab-tema').addEventListener('input', ev => {
        const t = ev.target;
        if (t.dataset.tema) { c.tema[t.dataset.tema] = t.value; cambio('tema-' + t.dataset.tema); panelTema(); }
        else if (t.dataset.raiz) {
            c[t.dataset.raiz] = t.value;
            if (t.dataset.raiz === 'pizarra_modo') {
                if (!mundo() && modoMapa) salirMapa();
                if (t.value === 'paginas' && c.escenas.every(s => s.transicion === 'zoom')) c.escenas.forEach(s => { s.transicion = 'borrar'; });
            }
            cambio('raiz-' + t.dataset.raiz); motor.mano(); muestraMano(); visibles(); panelEscena();
        }
        else if (t.dataset.raizSi) { c[t.dataset.raizSi] = t.checked; cambio('raiz-' + t.dataset.raizSi); }
        else if (t.id === 'pe-musica-vol') { c.musica.volumen = parseFloat(t.value); cambio('musica-vol', {sinDibujar: true, sinPanel: true}); }
    });
    $('#pe-tab-tema').addEventListener('change', ev => {
        if (ev.target.id === 'pe-musica-archivo' && ev.target.files[0]) subirAudio(ev.target.files[0], null).then(id => {
            if (id) { c.musica = {audio: id, volumen: (c.musica && c.musica.volumen) || 0.3}; cambio('musica', {sinDibujar: true}); panelTema(); }
        });
    });
    $('#pe-tab-tema').addEventListener('click', ev => {
        if (ev.target.id === 'pe-musica-quitar') { c.musica = {audio: null, volumen: 0.3}; cambio('musica', {sinDibujar: true}); panelTema(); }
        if (ev.target.id === 'pe-aplicar-efecto') {
            c.escenas.forEach(s => s.elementos.forEach(el => { el.entrada = el.entrada || {}; el.entrada.efecto = 'dibujar'; el.entrada.dur = duracionInicial(el); }));
            cambio('efecto-todos');
        }
    });

    let estiloAntes = c.estilo;
    $$('[name=pe-estilo]').forEach(r => r.addEventListener('change', () => {
        const antes = estiloAntes, v = r.value;
        estiloAntes = c.estilo = v;
        const PREGUNTA = {pizarra: '¿Poner a todos los elementos el efecto «dibujar a mano»? (Se puede cambiar después en cada uno.)',
            lienzo: '¿Dejar todo visible desde el principio, como un mapa? (La cámara vuela de una idea a otra sin animar cada elemento. Se puede cambiar después en cada uno.)',
            escenaplay: '¿Animar todo al estilo de EscenaPlay? (Escenario de fondo, textos que entran palabra por palabra, dibujos que rebotan y personajes que entran caminando. Se puede cambiar después en cada uno.)',
            diapositivas: antes === 'pizarra' || antes === 'escenaplay' ? '¿Cambiar las animaciones por entradas sencillas, como en una diapositiva? (Se puede cambiar después en cada uno.)' : ''};
        if (v === 'mixta') c.escenas.forEach(s => { s.forma = s.forma || (antes === 'mixta' ? 'diapositivas' : antes); });      // cada escena sigue viéndose igual
        // En el tablero y en la Órbita cada escena necesita su sitio.
        if (mundo() && c.escenas.length > 1 && c.escenas.some((s, i) => c.escenas.some((o, j) => j > i && (o.x || 0) === (s.x || 0) && (o.y || 0) === (s.y || 0))))
            motor.ubicarTramo(c.escenas, v).forEach((n, i) => { Object.assign(c.escenas[i], {x: n.x, y: n.y, escala: n.escala, giro: n.giro}); });
        if (!mundo() && modoMapa) salirMapa();
        visibles();
        cambio('estilo'); panelEscena(); panelTema(); lista();
        // Se pregunta con un menú y no con confirm(), que saca de la pantalla completa.
        if (!PREGUNTA[v] || antes === 'mixta' && v === 'diapositivas') return;
        const b = (document.querySelector(`label[for="${r.id}"]`) || r).getBoundingClientRect();
        MenuContextual.abrir(b.left, b.bottom + 6, [{t: PREGUNTA[v], titulo: true},
            {t: 'Sí, adaptar las animaciones', i: 'fa-wand-magic-sparkles', ac: () => { c.escenas.forEach(s => { ponerForma(s, v); if (v === 'escenaplay') { const T = tiemposDe(s); s.elementos.forEach((el, j) => { el.entrada.t = Math.round(T[j] * 100) / 100; }); s.libre = true; } }); cambio('estilo-animar'); recargar(); lista(); }},
            {t: 'No, dejarlas como están', i: 'fa-check', ac: () => {}}]);
    }));
    // Cuándo empezaría cada elemento si van uno detrás de otro.
    function tiemposDe(s) {
        let t = 0.2;
        return s.elementos.map(el => { const ini = t; t += (el.entrada.efecto === 'ninguno' ? 0 : el.entrada.dur || 0.8) * 0.7 + (el.habla && !el.voz_escena ? el.habla.length / 13 : 0); return ini; });
    }

    // --- Mapa del lienzo (ubicar las escenas) -----------------------------------------------------------------
    let camMapa = null;
    function dibujarMapa() {
        const ctx = canvas.getContext('2d'), w = canvas.width, h = canvas.height;
        if (!camMapa) camMapa = motor.camaraGeneral();
        const cam = Object.assign({}, camMapa, {ancho: camMapa.ancho * 1.15});
        ctx.save();
        ctx.setTransform(1, 0, 0, 1, 0, 0);
        motor.dibujarPapel(ctx, w, h, x => motor.aplicarCamara(x, cam, w, h));
        motor.aplicarCamara(ctx, cam, w, h);
        c.escenas.forEach(s => {
            ctx.save(); motor.aplicarEscena(ctx, s);
            if (s.fondo) { ctx.fillStyle = s.fondo; ctx.fillRect(0, 0, ANCHO, ALTO); }
            s.elementos.forEach(el => motor.dibujarElemento(ctx, s, el, 1, null));
            ctx.restore();
        });
        ctx.restore();
        // Marcos encima, para moverlos.
        $$('.pe-mapa-marco', capa).forEach(n => n.remove());
        const kc = escala() * (w / cam.ancho);         // px de pantalla por unidad del mundo
        const r = escenario.clientWidth, alto = escenario.clientHeight;
        c.escenas.forEach((s, i) => {
            const d = document.createElement('div');
            d.className = 'pe-mapa-marco' + (i === actual ? ' activa' : '');
            const x = (s.x - cam.cx) * kc + r / 2, y = (s.y - cam.cy) * kc + alto / 2;
            Object.assign(d.style, {left: x + 'px', top: y + 'px', width: ANCHO * (s.escala || 1) * kc + 'px', height: ALTO * (s.escala || 1) * kc + 'px',
                transform: `rotate(${s.giro || 0}deg)`});
            d.dataset.i = i;
            d.innerHTML = `<span class="num">${i + 1}</span><span class="t-tam" data-accion="escala"></span>`;
            capa.appendChild(d);
        });
        mapa.kc = kc;
    }
    const mapa = {kc: 1};
    let gestoMapa = null;
    capa.addEventListener('pointerdown', ev => {
        if (!modoMapa) return;
        const m = ev.target.closest('.pe-mapa-marco');
        if (!m) return;
        ev.preventDefault();
        const i = +m.dataset.i, s = c.escenas[i];
        actual = i; $$('#pe-lista li').forEach((li, k) => li.classList.toggle('activa', k === actual)); panelEscena();
        capa.setPointerCapture(ev.pointerId);
        gestoMapa = {s, x0: ev.clientX, y0: ev.clientY, ini: {x: s.x, y: s.y, escala: s.escala || 1}, accion: ev.target.dataset.accion || 'mover'};
    }, true);
    capa.addEventListener('pointermove', ev => {
        if (!gestoMapa) return;
        const g = gestoMapa, dx = (ev.clientX - g.x0) / mapa.kc, dy = (ev.clientY - g.y0) / mapa.kc;
        if (g.accion === 'escala') g.s.escala = Math.max(0.05, Math.round((g.ini.escala + dx / ANCHO) * 100) / 100);
        else { g.s.x = Math.round(g.ini.x + dx); g.s.y = Math.round(g.ini.y + dy); }
        dibujar();
    });
    capa.addEventListener('pointerup', () => { if (gestoMapa) { gestoMapa = null; cambio('mapa'); panelEscena(); } });
    capa.addEventListener('dblclick', ev => { const m = ev.target.closest('.pe-mapa-marco'); if (m) irA(+m.dataset.i); });

    function entrarMapa() {
        terminarEscritura(); sel = null; modoMapa = true; camMapa = null;
        $('#pe-mapa').classList.add('active'); $('#pe-mapa').innerHTML = '<i class="fas fa-pen me-1"></i>Editar';
        $$('.pe-sel', capa).forEach(n => n.remove());
        dibujar(); panel();
    }
    function salirMapa() {
        modoMapa = false; camMapa = null;
        $$('.pe-mapa-marco', capa).forEach(n => n.remove());
        $('#pe-mapa').classList.remove('active'); $('#pe-mapa').innerHTML = '<i class="fas fa-map me-1"></i>Mapa';
        dibujar();
    }
    $('#pe-mapa').addEventListener('click', () => modoMapa ? salirMapa() : entrarMapa());

    // La voz del personaje: de los paquetes de voces (gratis, en el navegador) o de «Mis voces». Queda guardada en él.
    const sumaTexto = s => { let h = 7; for (const ch of String(s || '')) h = (h * 31 + ch.charCodeAt(0)) % 1000000007; return h; };
    function gruposVoces() {
        if (!window.VozGratis) return [];
        const mias = VozGratis.mias();
        return [...(mias.length ? [['Mis voces', mias]] : []), ...VozGratis.PAQUETES.map(([k, n]) => [n, VozGratis.VOCES.filter(v => v.paquete === k)])];
    }
    const opcionesVoces = v => gruposVoces().map(([g, l]) => `<optgroup label="${esc(g)}">${opciones(l.map(x => [x.id, x.nombre]), v)}</optgroup>`).join('');
    const nombreVoz = id => ((window.VozGratis && VozGratis.voz(id)) || {}).nombre || '';
    function htmlVozPersonaje(el) {
        if (!window.VozGratis) return '';
        const auto = VozGratis.paraPersonaje(el.personaje), vieja = el.voz && el.voz_h && el.voz_h !== sumaTexto(el.habla);
        return `<div class="pe-voz-pj mb-2"><div class="small fw-semibold mb-1"><i class="fas fa-microphone-lines me-1"></i>Su voz</div>` +
            `<select class="form-select form-select-sm mb-1" data-voz-pack><option value="">La que le va (${esc(nombreVoz(auto))})</option>${opcionesVoces(el.voz_pack || '')}</select>` +
            `<div class="d-flex gap-1 mb-1"><button type="button" class="btn btn-sm btn-danger flex-grow-1" id="pe-voz-hacer"><i class="fas fa-wand-magic-sparkles me-1"></i>${el.voz ? 'Volver a hacer la voz' : 'Ponerle voz'}</button>` +
            `<button type="button" class="btn btn-sm btn-outline-secondary" id="pe-voz-oir" title="Escuchar sin guardar"><i class="fas fa-play"></i></button>` +
            `<button type="button" class="btn btn-sm btn-outline-secondary" data-bs-toggle="modal" data-bs-target="#pe-modal-voces" title="Ver y probar los paquetes de voces"><i class="fas fa-users-line"></i></button></div>` +
            (el.voz ? `<div class="pe-voz"><audio controls preload="none" src="${urlAudio(el.voz)}" style="height:28px;max-width:100%"></audio><button type="button" class="btn btn-sm btn-link text-danger p-0" id="pe-voz-borrar">Quitar</button></div>` +
                (vieja ? '<div class="small text-warning-emphasis"><i class="fas fa-triangle-exclamation me-1"></i>Cambió lo que dice: vuelva a hacer la voz.</div>' : '')
                : '<div class="form-text mt-0">Gratis, en su navegador. Queda guardada: suena al presentar y en el video.</div>') + '</div>';
    }
    const avanceVoz = aviso => (que, llevo, total) => aviso(`Descargando ${que === 'voz' ? 'la voz' : 'el lector'} (solo la primera vez): ${(llevo / 1048576).toFixed(0)}${total ? ' de ' + (total / 1048576).toFixed(0) : ''} MB`);
    async function vozPersonaje(el, aviso) {
        const texto = (el.habla || '').trim();
        if (!texto) throw new Error('Escriba primero lo que dice el personaje.');
        aviso('Haciendo la voz…');
        const r = await VozGratis.decir(texto, {voz: el.voz_pack || VozGratis.paraPersonaje(el.personaje), avance: avanceVoz(aviso)});
        const id = await subirAudio(new File([r.blob], 'personaje.wav', {type: 'audio/wav'}), r.duracion);
        if (!id) throw new Error('No se pudo guardar la voz.');
        el.voz = id; el.voz_h = sumaTexto(el.habla);
        return r;
    }
    let sonando = null;
    function sonar(blob) { if (sonando) sonando.pause(); sonando = new Audio(URL.createObjectURL(blob)); sonando.play().catch(() => {}); }
    document.addEventListener('click', async ev => {
        const b = ev.target.closest && ev.target.closest('#pe-voz-hacer, #pe-voz-oir, #pe-voz-borrar'), el = elemento();
        if (!b || !el) return;
        if (b.id === 'pe-voz-borrar') { delete el.voz; delete el.voz_h; cambio('voz-pj'); recargar(); return; }
        const antes = b.innerHTML; b.disabled = true;
        const aviso = m => { estado(m); b.innerHTML = '<i class="fas fa-spinner fa-spin"></i>'; };
        try {
            if (b.id === 'pe-voz-oir') { aviso('Haciendo la voz…'); sonar((await VozGratis.decir(el.habla || 'Hola, así sueno.', {voz: el.voz_pack || VozGratis.paraPersonaje(el.personaje), avance: avanceVoz(aviso)})).blob); }
            else { const r = await vozPersonaje(el, aviso); sonar(r.blob); cambio('voz-pj'); recargar(); }
        } catch (e) { alert(e.message || e); }
        b.disabled = false; b.innerHTML = antes; estado(sucio ? 'Sin guardar' : 'Guardado');
    });
    // Todas las voces de los personajes de la presentación, de una vez.
    const hablantes = () => c.escenas.flatMap((s, i) => s.elementos.filter(e => e.tipo === 'personaje' && (e.habla || '').trim() && !e.oculto).map(el => ({i, el})));
    function pintarHablantes(marcas) {
        const ol = document.getElementById('pn-personajes');
        if (!ol || !window.VozGratis) return;
        const lista = hablantes();
        document.getElementById('pn-caja-personajes').hidden = !lista.length;
        ol.innerHTML = lista.map(({i, el}, k) => `<li><b>${esc((MotorPresentacion.PERSONAJES[el.personaje] || {}).n || 'Personaje')}</b> <span class="text-muted">· escena ${i + 1}</span> · ` +
            ((marcas || {})[el.id] || (el.voz ? el.voz_h && el.voz_h !== sumaTexto(el.habla) ? '<span class="text-warning-emphasis">cambió el texto</span>' : '<span class="text-success">con voz</span>' : '<span class="text-muted">sin voz</span>')) +
            `<div class="d-flex gap-2 align-items-center"><select class="form-select form-select-sm" style="max-width:240px" data-voz-de="${el.id}"><option value="">La que le va (${esc(nombreVoz(VozGratis.paraPersonaje(el.personaje)))})</option>${opcionesVoces(el.voz_pack || '')}</select><span class="text-muted text-truncate">“${esc(el.habla.slice(0, 110))}”</span></div></li>`).join('');
    }
    document.addEventListener('change', ev => {
        const id = ev.target.dataset && ev.target.dataset.vozDe;
        if (!id) return;
        const h = hablantes().find(x => x.el.id === id);
        if (h) { h.el.voz_pack = ev.target.value; cambio('voz-pack-' + id); }
    });
    async function voz_a_todos(boton) {
        if (narrando) return;
        const todos = document.getElementById('pn-pj-todos').checked, lista = hablantes().filter(({el}) => todos || !el.voz || (el.voz_h && el.voz_h !== sumaTexto(el.habla)));
        const nota = $n('pn-estado'), marcas = {};
        if (!lista.length) { nota.textContent = 'Todos los personajes que hablan ya tienen su voz.'; return; }
        narrando = true; boton.disabled = true;
        let hechas = 0, error = '';
        for (const {el} of lista) {
            marcas[el.id] = '<span class="text-primary">haciendo la voz…</span>'; pintarHablantes(marcas);
            try { await vozPersonaje(el, m => { nota.textContent = `${hechas + 1} de ${lista.length}: ${m}`; estado(m); }); hechas++; marcas[el.id] = '<span class="text-success">lista</span>'; cambio('voz-pj-' + el.id, {sinPanel: true}); }
            catch (e) { error = e.message || String(e); marcas[el.id] = `<span class="text-danger">${esc(error)}</span>`; break; }
        }
        pintarHablantes(marcas); recargar(); panel();
        narrando = false; boton.disabled = false; estado(sucio ? 'Sin guardar' : 'Guardado');
        nota.textContent = error ? 'Se detuvo: ' + error : `Listo: ${hechas} voz${hechas === 1 ? '' : 'es'} de personajes.`;
    }

    // --- Paquetes de voces y «Mis voces» ----------------------------------------------------------------------------
    const modalVoces = document.getElementById('pe-modal-voces');
    if (modalVoces && window.VozGratis) {
        try { VozGratis.propias(JSON.parse(document.getElementById('pe-mis-voces').textContent)); } catch (e) { /* sin voces propias */ }
        const caja = $('#pv-lista', modalVoces), nota = $('#pv-estado', modalVoces), FRASE = 'Hola. Así sueno cuando hablo en sus presentaciones.';
        const mia = {base: 'claude', tono: 1, vel: 1, efecto: ''};
        const pintarVoces = () => {
            const el = elemento(), pj = el && el.tipo === 'personaje';
            caja.innerHTML = gruposVoces().map(([g, l]) => `<div class="pv-grupo"><h6>${esc(g)}</h6><div class="pv-rejilla">` + l.map(v =>
                `<div class="pv-voz${pj && (el.voz_pack || VozGratis.paraPersonaje(el.personaje)) === v.id ? ' puesta' : ''}"><button type="button" class="pv-oir" data-oir="${esc(v.id)}" title="Escuchar"><i class="fas fa-play"></i></button><span>${esc(v.nombre)}</span>` +
                (pj ? `<button type="button" class="btn btn-sm btn-outline-primary" data-usar="${esc(v.id)}">Usar</button>` : '') + (v.paquete === 'mias' ? `<button type="button" class="btn btn-sm btn-link text-danger p-0" data-borrar-voz="${esc(v.id)}" title="Eliminar esta voz"><i class="far fa-trash-can"></i></button>` : '') + '</div>').join('') + '</div></div>').join('');
            $('#pv-para', modalVoces).textContent = pj ? 'Para: ' + ((MotorPresentacion.PERSONAJES[el.personaje] || {}).n || 'el personaje seleccionado') : '';
        };
        $('#pv-base', modalVoces).innerHTML = Object.entries(VozGratis.BASES).map(([k, v]) => `<option value="${k}">${esc(nombreVoz(k) || k)}</option>`).join('');
        $('#pv-efecto', modalVoces).innerHTML = opciones(VozGratis.EFECTOS, '');
        const leerMia = () => { ['base', 'efecto'].forEach(k => { mia[k] = $('#pv-' + k, modalVoces).value; }); ['tono', 'vel'].forEach(k => { mia[k] = parseFloat($('#pv-' + k, modalVoces).value); $(`#pv-${k}-t`, modalVoces).textContent = mia[k].toFixed(2).replace('.', ','); }); };
        modalVoces.addEventListener('input', leerMia);
        modalVoces.addEventListener('show.bs.modal', () => { pintarVoces(); leerMia(); nota.textContent = ''; });
        let probando = false;
        const probar = async v => {
            if (probando) return;
            probando = true; nota.textContent = 'Preparando la voz…';
            try { const r = await VozGratis.decir(($('#pv-frase', modalVoces).value || FRASE).slice(0, 200), {voz: v, avance: avanceVoz(m => { nota.textContent = m; })}); nota.textContent = ''; sonar(r.blob); } catch (e) { nota.textContent = e.message || String(e); }
            probando = false;
        };
        modalVoces.addEventListener('click', async ev => {
            const b = ev.target.closest('button');
            if (!b) return;
            if (b.dataset.oir) probar(b.dataset.oir);
            else if (b.dataset.usar) { const el = elemento(); if (el) { el.voz_pack = b.dataset.usar; cambio('voz-pack'); pintarVoces(); nota.textContent = 'Lista. Con «Ponerle voz» queda grabada en el personaje.'; } }
            else if (b.id === 'pv-probar') { leerMia(); probar(Object.assign({}, mia)); }
            else if (b.id === 'pv-guardar') {
                leerMia();
                const r = await fetch(raiz.dataset.vozGuardar, {method: 'POST', headers: {'X-CSRFToken': csrf, 'Content-Type': 'application/json'}, body: JSON.stringify(Object.assign({nombre: $('#pv-nombre', modalVoces).value}, mia))});
                const d = await r.json().catch(() => ({}));
                if (!d.ok) { nota.textContent = d.error || 'No se pudo guardar la voz.'; return; }
                VozGratis.propias([...VozGratis.mias(), d.voz]); $('#pv-nombre', modalVoces).value = ''; nota.textContent = 'Voz guardada en «Mis voces».'; pintarVoces(); panel();
            } else if (b.dataset.borrarVoz) {
                if (!confirm('¿Eliminar esta voz de «Mis voces»? Lo que ya grabó con ella se conserva.')) return;
                const r = await fetch(raiz.dataset.vozEliminar.replace('/0/', '/' + b.dataset.borrarVoz.replace('mia-', '') + '/'), {method: 'POST', headers: {'X-CSRFToken': csrf}});
                if (r.ok) { VozGratis.propias(VozGratis.mias().filter(v => v.id !== b.dataset.borrarVoz)); pintarVoces(); panel(); }
            }
        });
        modalVoces.addEventListener('hidden.bs.modal', () => { if (sonando) sonando.pause(); panel(); });
    }

    // Voz del equipo (voces instaladas en el computador o celular) para lo que dice el personaje.
    function panelVozEquipo(el, conVoz) {
        if (!window.VozEquipo || !VozEquipo.hay()) return '';
        if (conVoz) return '<div class="form-text mt-0 mb-2">La voz del equipo no se usa en escenas que ya tienen voz grabada o subida.</div>';
        const lista = VozEquipo.voces().map(v => [v.name, v.name + ' (' + v.lang + ')']);
        if (el.voz_eq && el.voz_eq !== 'auto' && !lista.some(o => o[0] === el.voz_eq)) lista.unshift([el.voz_eq, el.voz_eq + ' (no está en este equipo)']);
        return `<div class="border rounded p-2 mb-2 bg-light"><div class="small fw-semibold mb-1"><i class="fas fa-volume-high me-1"></i>Voz del equipo</div>` +
            `<select class="form-select form-select-sm mb-1" data-prop="voz_eq">${opciones([['', 'Sin voz'], ['auto', 'La mejor voz en español del equipo']].concat(lista), el.voz_eq || '')}</select>` +
            `<div class="d-flex gap-2 align-items-center mb-1"><select class="form-select form-select-sm" data-prop="voz_tono">${opciones([['normal', 'Tono normal'], ['grave', 'Grave'], ['aguda', 'Aguda'], ['nino', 'De niño o niña']], el.voz_tono || 'normal')}</select>` +
            `<button type="button" class="btn btn-sm btn-outline-primary text-nowrap" id="pe-probar-voz-eq"><i class="fas fa-play me-1"></i>Probar</button></div>` +
            `<div class="form-text mt-0">Suena al presentar y en «Ver escena», con las voces de cada computador o celular (pueden cambiar de un equipo a otro). En el video descargado no queda: para el video, grabe o suba la voz de la escena.</div></div>`;
    }
    if (window.VozEquipo && VozEquipo.hay() && 'onvoiceschanged' in speechSynthesis) speechSynthesis.addEventListener('voiceschanged', () => { const el = elemento(); if (el && el.tipo === 'personaje' && !(document.activeElement && document.activeElement.closest('#pe-props'))) panel(); });
    document.addEventListener('click', ev => {
        if (!ev.target.closest('#pe-probar-voz-eq')) return;
        const el = elemento();
        if (!el) return;
        VozEquipo.callar();
        VozEquipo.decir(el.habla || 'Hola, así sueno.', {voz: el.voz_eq || 'auto', tono: el.voz_tono});
    });

    // --- Ver cómo entra la escena -------------------------------------------------------------------------------
    $('#pe-ver-escena').addEventListener('click', () => viendo ? detener() : reproducir(0));

    // Los audios se leen una sola vez: sirven para oír la escena en el editor y para pintar su onda en la línea de tiempo.
    let audioCtx = null, sonandoYa = [];
    const bufers = new Map();
    const contexto = () => (audioCtx = audioCtx || new (window.AudioContext || window.webkitAudioContext)());
    function bufer(id) {
        id = String(id);
        if (!bufers.has(id)) bufers.set(id, fetch(urlAudio(id)).then(r => { if (!r.ok) throw new Error('audio'); return r.arrayBuffer(); }).then(b => new Promise((si, no) => contexto().decodeAudioData(b, si, no))).catch(() => null));
        return bufers.get(id);
    }
    async function picos(id) {
        const b = await bufer(id);
        if (!b) return [];
        const d = b.getChannelData(0), n = 500, out = [], k = Math.max(1, Math.floor(d.length / n));
        for (let i = 0; i < n; i++) { let m = 0; for (let j = i * k; j < Math.min(d.length, (i + 1) * k); j += 4) m = Math.max(m, Math.abs(d[j])); out.push(m); }
        return out;
    }
    function tocar(b, cuando, desde, vol, hasta) {
        const f = contexto().createBufferSource(), g = contexto().createGain();
        f.buffer = b; g.gain.value = vol == null ? 1 : vol; f.connect(g); g.connect(contexto().destination);
        f.start(cuando, desde, hasta); sonandoYa.push(f);
    }
    async function escuchar(x) {
        contexto().resume(); callar();
        const b = await bufer(x.audio);
        if (b) tocar(b, 0, 0, x.volumen);
    }
    function callar() { sonandoYa.forEach(f => { try { f.stop(); } catch (e) { /* ya terminó */ } }); sonandoYa = []; if (window.VozEquipo) VozEquipo.callar(); }
    function detener() { if (!viendo) return; viendo = false; callar(); dibujar(); linea.botones(); }
    async function reproducir(desde) {
        if (viendo) { detener(); return; }
        contexto().resume();                            // dentro del toque: en el iPad el sonido solo arranca así
        terminarEscritura(); cerrarRapido();
        const m = motorEscena(true, true), paso = m.pasos.find(q => q.tipo === 'escena'), clips = m.clipsAudio();
        m.op.alHablar = (el, texto) => { if (!viendo || !window.VozEquipo) return false; VozEquipo.decir(texto, {voz: el.voz_eq, tono: el.voz_tono}); };
        viendo = true; linea.botones();
        $$('.pe-sel', capa).forEach(n => n.remove());
        const mu = c.musica && c.musica.audio, [, , musica, ...bs] = await Promise.all([m.mano(), m.cargar(), mu ? bufer(mu) : null, ...clips.map(q => bufer(q.audio))]);
        if (!viendo) return;
        const t1 = paso.anim + desde, ya = contexto().currentTime + 0.05, t0 = performance.now() + 50;
        clips.forEach((q, k) => { if (bs[k] && q.fin > t1) tocar(bs[k], ya + Math.max(0, q.ini - t1), Math.max(0, t1 - q.ini), q.vol); });
        if (musica) tocar(musica, ya, desde % musica.duration, c.musica.volumen);
        const cuadro = () => {
            if (!viendo) return;
            const t = t1 + Math.max(0, performance.now() - t0) / 1000;
            if (t >= paso.fin) { linea.ponerCabezal(paso.fin - paso.anim); detener(); return; }
            m.dibujar(t);
            linea.ponerCabezal(t - paso.anim, true);
            requestAnimationFrame(cuadro);
        };
        requestAnimationFrame(cuadro);
    }

    // --- Presentar, exportar y compartir ----------------------------------------------------------------------
    $('#pe-presentar').addEventListener('click', async ev => {
        if (sucio || guardando) { ev.preventDefault(); await guardar(); location.href = $('#pe-presentar').href; }
    });
    $$('.dropdown-menu a[href*="?video=1"]').forEach(a => a.addEventListener('click', async ev => {
        if (sucio || guardando) { ev.preventDefault(); await guardar(); location.href = a.href; }
    }));

    async function descargar(url, fd, nombre) {
        estado('Preparando…');
        const r = await fetch(url, {method: 'POST', headers: {'X-CSRFToken': csrf}, body: fd});
        if (!r.ok) { const d = await r.json().catch(() => ({})); alert(d.error || 'No se pudo preparar el archivo.'); estado(sucio ? 'Sin guardar' : 'Guardado'); return; }
        const blob = await r.blob(), cd = r.headers.get('Content-Disposition') || '';
        const m = cd.match(/filename="([^"]+)"/);
        const a = document.createElement('a');
        a.href = URL.createObjectURL(blob); a.download = m ? m[1] : nombre;
        document.body.appendChild(a); a.click(); a.remove();
        setTimeout(() => URL.revokeObjectURL(a.href), 10000);
        estado(sucio ? 'Sin guardar' : 'Guardado');
    }
    const comoBlob = (cv, tipo, q) => new Promise(res => cv.toBlob(res, tipo, q));

    $('#pe-pptx').addEventListener('click', async () => {
        await guardar();
        const fd = new FormData();
        for (const s of c.escenas) if (s.escenario && window.Escenarios) {       // el escenario va como fondo de la diapositiva
            const cv = document.createElement('canvas'); cv.width = ANCHO; cv.height = ALTO;
            pintarEscenario(cv, s.escenario);
            fd.append(`fondo_${s.id}`, await comoBlob(cv, 'image/png'), 'fondo.png');
        }
        for (const s of c.escenas) for (const el of s.elementos) if (el.tipo === 'icono' || el.tipo === 'organizador') {
            // Los mapas van como geometría y en el PowerPoint quedan con formas, textos y líneas editables.
            const arm = el.tipo === 'organizador' && window.Mappo && Mappo.aPptx ? motor.armadoMappo(el) : null;
            if (arm && arm.pasos.length) {
                const geo = Mappo.aPptx(arm, {x: el.x, y: el.y, w: el.w, h: el.h, tinta: motor.colorTexto(s), fondo: s.fondo || motor.papel().fondo});
                fd.append(`organizador_${s.id}__${el.id}`, new Blob([JSON.stringify(geo)], {type: 'application/json'}), 'mapa.json');
                continue;
            }
            const cv = document.createElement('canvas'), k = 2;
            cv.width = Math.max(2, Math.round(el.w * k)); cv.height = Math.max(2, Math.round(el.h * k));
            const x = cv.getContext('2d'); x.scale(k, k);
            if (el.tipo === 'organizador') motor.pintarOrganizador(x, s, el, 1); else motor.pintarIcono(x, s, el, 1);
            fd.append(`icono_${s.id}__${el.id}`, await comoBlob(cv, 'image/png'), 'icono.png');
        }
        descargar(raiz.dataset.pptx, fd, 'presentacion.pptx');
    });
    $('#pe-pdf').addEventListener('click', async () => {
        await guardar();
        const fd = new FormData(), cv = document.createElement('canvas');
        cv.width = ANCHO; cv.height = ALTO;
        for (let i = 0; i < c.escenas.length; i++) {
            motor.dibujarEscena(i, cv.getContext('2d'), ANCHO, ALTO);
            fd.append(`pagina_${i}`, await comoBlob(cv, 'image/jpeg', 0.9), `p${i}.jpg`);
        }
        descargar(raiz.dataset.pdf, fd, 'presentacion.pdf');
    });

    $('#pe-publica').addEventListener('change', async ev => {
        const fd = new FormData(); fd.append('activar', ev.target.checked ? '1' : '0');
        const r = await fetch(raiz.dataset.compartir, {method: 'POST', headers: {'X-CSRFToken': csrf}, body: fd});
        const d = await r.json().catch(() => ({}));
        $('#pe-enlace').value = d.enlace || '';
        $('#pe-enlace-grupo').classList.toggle('d-none', !d.publica);
    });
    $('#pe-copiar').addEventListener('click', () => {
        const t = $('#pe-enlace'); t.select();
        (navigator.clipboard ? navigator.clipboard.writeText(t.value) : Promise.reject()).catch(() => document.execCommand('copy'));
        $('#pe-copiar').innerHTML = '<i class="fas fa-check me-1"></i>Copiado';
    });


    // --- Pantalla completa ------------------------------------------------------------------------------------
    function pantallaCompleta(si) {
        document.body.classList.toggle('pe-pantalla-completa', si);
        $('#pe-completa').innerHTML = si ? '<i class="fas fa-compress"></i>' : '<i class="fas fa-expand"></i>';
        $('#pe-completa').title = si ? 'Salir de pantalla completa (Esc)' : 'Pantalla completa';
        setTimeout(() => { dibujar(); lineaTiempo(); }, 60);
    }
    $('#pe-completa').addEventListener('click', () => {
        const si = !document.body.classList.contains('pe-pantalla-completa');
        if (si && document.documentElement.requestFullscreen) document.documentElement.requestFullscreen().catch(() => {});
        if (!si && document.fullscreenElement) document.exitFullscreen().catch(() => {});
        if (!si) noForzarCompleta();
        pantallaCompleta(si);
    });
    document.addEventListener('fullscreenchange', () => {
        if (!document.fullscreenElement && document.body.classList.contains('pe-pantalla-completa')) { pantallaCompleta(false); noForzarCompleta(); }
    });
    // Al abrir, el editor ocupa toda la ventana; con el primer clic pasa a pantalla completa de verdad (el navegador
    // solo lo permite después de un toque). Si la persona sale, no se vuelve a forzar en esta pestaña.
    function noForzarCompleta() { try { sessionStorage.setItem('pe-sin-completa', '1'); } catch (e) { /* sin almacenamiento */ } }
    let forzarCompleta = true;
    try { forzarCompleta = sessionStorage.getItem('pe-sin-completa') !== '1'; } catch (e) { /* sin almacenamiento */ }
    if (forzarCompleta) {
        pantallaCompleta(true);
        const primerToque = ev => {
            document.removeEventListener('click', primerToque, true);
            if (ev.target.closest && ev.target.closest('#pe-completa, #pe-presentar, a[href]')) return;
            if (document.body.classList.contains('pe-pantalla-completa') && !document.fullscreenElement && document.documentElement.requestFullscreen)
                document.documentElement.requestFullscreen().catch(() => {});
        };
        document.addEventListener('click', primerToque, true);
    }

    // --- Línea de tiempo por pistas (linea_tiempo.js) ------------------------------------------------------------
    const VERBOS = {dibujar: el => el.tipo === 'texto' ? 'escribe' : (el.tipo === 'imagen' ? 'dibuja y colorea' : 'dibuja'),
        trazo: () => 'contorno', contorno: () => 'contorno y color', revelar: () => 'pinta', mano: () => 'la trae', maquina: () => 'escribe', palabras: () => 'palabras', letras: () => 'letras', partes: () => 'por partes',
        aparecer: () => 'aparece', deslizar: () => 'desliza', entrar: () => 'entra', rebotar: () => 'rebota', crecer: () => 'crece', zoom: () => 'zoom', voltear: () => 'se voltea', barrido: () => 'barrido', girar: () => 'gira', ninguno: () => 'ya está'};
    const ICONOS_TIPO = {texto: 'fa-font', imagen: 'fa-image', icono: 'fa-shapes', forma: 'fa-square', personaje: 'fa-face-smile', organizador: 'fa-diagram-project'};

    // Un motor con solo esta escena. real: con lo que se queda al final; comoEs: con la misma cámara y hoja de la presentación.
    function motorEscena(real, comoEs) {
        const s = JSON.parse(JSON.stringify(escena())), f = forma(s);
        if (!real) s.espera = 0.6;
        const prueba = Object.assign({}, c, {estilo: f === 'lienzo' ? 'diapositivas' : f, escenas: [Object.assign(s, {x: 0, y: 0, escala: 1, giro: 0})]});
        if (!comoEs) prueba.pizarra_modo = 'paginas';
        const m = new MotorPresentacion(canvas, prueba, {urlImagen, urlAudio, duracionAudio: duraciones});
        ['imagenes', 'bocetos', 'manos', 'bancoImg', 'tintes', 'extras', 'envolventes'].forEach(k => { m[k] = motor[k]; });
        m.yaVisible = f === 'lienzo';
        return m;
    }
    function nombreElemento(e) {
        return e.tipo === 'personaje' ? (MotorPresentacion.PERSONAJES[e.personaje] || {}).n || 'Personaje' : e.texto ? e.texto.split('\n')[0].slice(0, 40) : e.tipo === 'icono' ? (dibujoInfo(e.icono) || {}).t || 'Dibujo'
            : e.tipo === 'imagen' ? 'Imagen' : e.tipo === 'organizador' ? 'Mapa: ' + (((window.Mappo && Mappo.PLANTILLAS[e.mapa.tipo]) || {}).t || 'organizador') : e.tipo === 'texto' ? 'Texto' : 'Forma';
    }
    function elegir(id, sinPintar) {
        if (id !== sel && escribiendo) terminarEscritura();
        sel = id;
        if (sinPintar) return;
        seleccion(); panel(); lineaTiempo();
    }
    async function ponerSonido(clave, nombre, t) {
        const s = escena(), r = VozGratis.sonido(clave);
        escucharBlob(r.blob);
        // El mismo sonido no se sube dos veces.
        const igual = c.escenas.flatMap(x => x.sonidos || []).find(x => x.nombre === nombre);
        const id = igual ? igual.audio : await subirAudio(new File([r.blob], clave + '.wav', {type: 'audio/wav'}), r.duracion);
        if (id) agregarSonido(s, id, nombre, t);
        estado(sucio ? 'Sin guardar' : 'Guardado');
    }
    function escucharBlob(b) { callar(); sonar(b); }
    function agregarSonido(s, id, nombre, t) {
        (s.sonidos = s.sonidos || []).push({id: uid('z'), audio: id, t: Math.round((t || 0) * 100) / 100, volumen: 1, nombre});
        cambio('sonido-nuevo');
    }
    const archivoSonido = document.createElement('input');
    archivoSonido.type = 'file'; archivoSonido.accept = 'audio/*';
    let sonidoEn = 0;
    archivoSonido.addEventListener('change', async () => {
        const f = archivoSonido.files[0], s = escena();
        archivoSonido.value = '';
        if (!f) return;
        const id = await subirAudio(f, null);
        if (id) agregarSonido(s, id, f.name.replace(/\.[^.]+$/, '').slice(0, 50), sonidoEn);
        estado(sucio ? 'Sin guardar' : 'Guardado');
    });
    const modalDe = id => () => bootstrap.Modal.getOrCreateInstance(id).show();
    function menuAgregar(t) {
        const en = f => () => { agregarEn = t; f(); };
        const sesion = id => () => { agregarEn = t; modalDe(id)(); };
        return [{t: 'Título', i: 'fa-heading', ac: en(() => nuevoElemento('titulo'))}, {t: 'Texto', i: 'fa-font', ac: en(() => nuevoElemento('texto'))}, {t: 'Personaje que habla…', i: 'far fa-face-smile', ac: sesion('#pe-modal-personaje')},
            {t: 'Dibujo…', i: 'fa-shapes', ac: sesion('#pe-modal-icono')}, {t: 'Imagen…', i: 'far fa-image', ac: sesion('#pe-modal-imagen')}, {t: 'Mapa u organizador…', i: 'fa-diagram-project', ac: en(() => abrirMappo(null))},
            {t: 'Forma', i: 'far fa-square', sub: $$('#pe-formas [data-forma]').map(b => ({t: b.textContent.trim(), ac: en(() => nuevoElemento('forma', b.dataset.forma))}))}];
    }
    const menuTransicion = () => [{t: 'Al llegar a esta escena', titulo: true}, ...TRANSICIONES.map(([v, t]) => ({t, marca: escena().transicion === v, ac: () => { escena().transicion = v; cambio('esc-transicion'); panelEscena(); }}))];
    function menuDeEscena() {
        const s = escena(), out = [];
        if (!mundo()) out.push({t: 'Transición', i: 'fa-right-left', sub: menuTransicion});
        if (c.estilo === 'mixta') out.push({t: 'Cómo se ve esta escena', i: 'fa-masks-theater', sub: Object.entries(FORMAS).map(([k, [t]]) => ({t, marca: forma(s) === k, ac: () => { ponerForma(s, k); cambio('forma'); panelEscena(); lista(); visibles(); }}))});
        if (forma(s) !== 'pizarra') out.push({t: 'Escenario…', i: 'far fa-image', ac: modalDe('#pe-modal-escenario')});
        out.push({t: 'Narrar esta escena', i: 'fa-microphone-lines', ac: () => narrarEscenas([actual], null)});
        return out;
    }
    function menuMiniatura(i) {
        const mover = d => () => { const j = i + d, [s] = c.escenas.splice(i, 1); c.escenas.splice(j, 0, s); actual = j; lista(); cambio('orden-escenas'); panelEscena(); };
        return [{t: 'Escena ' + (i + 1), titulo: true}, {t: 'Nueva escena después', i: 'fa-plus', sub: c.estilo === 'mixta' ? Object.entries(FORMAS).map(([k, [t, ic]]) => ({t, i: ic, ac: () => nuevaEscena(k)})) : null, ac: () => nuevaEscena()},
            {t: 'Duplicar', i: 'far fa-clone', ac: () => duplicarEscena(i)}, {t: 'Subir', i: 'fa-arrow-up', apagado: i === 0, ac: mover(-1)}, {t: 'Bajar', i: 'fa-arrow-down', apagado: i === c.escenas.length - 1, ac: mover(1)}, '-', ...menuDeEscena(), '-',
            {t: 'Eliminar', i: 'far fa-trash-can', peligro: true, ac: () => eliminarEscena(i)}];
    }
    // Lo propio de cada elemento en el menú de clic derecho.
    function menuExtra(el) {
        const out = [], cam = (el.camara || {}).modo || 'escena', poner = (clave, fn) => () => { fn(); cambio(clave); };
        if (el.tipo === 'personaje') out.push({t: el.voz ? 'Volver a hacer su voz' : 'Ponerle voz', i: 'fa-microphone-lines', ac: async () => { try { const r = await vozPersonaje(el, estado); sonar(r.blob); cambio('voz-pj'); recargar(); } catch (e) { alert(e.message || e); } estado(sucio ? 'Sin guardar' : 'Guardado'); }});
        out.push({t: 'Cámara', i: 'fa-video', sub: [{t: 'Ver la escena completa', marca: cam === 'escena', ac: poner('camara-' + el.id, () => { delete el.camara; })}, {t: 'Acercarse a este elemento', marca: cam === 'elemento', ac: poner('camara-' + el.id, () => { el.camara = {modo: 'elemento', cerca: 1.6, volver: true}; })},
            {t: 'Acercarse a una parte que yo marco', marca: cam === 'parte', ac: poner('camara-' + el.id, () => { el.camara = Object.assign({cerca: 1.6, volver: true}, marcoCamara(Object.assign({}, el, {camara: {}})), {modo: 'parte'}); })}]});
        if (DE_MANO.includes((el.entrada || {}).efecto)) out.push({t: 'Mano', i: 'far fa-hand', sub: MANOS_EL.map(([v, t]) => ({t, marca: (el.mano_el || '') === v, ac: poner('mano-el', () => { el.mano_el = v; })}))});
        const cambiar = {icono: ['Cambiar dibujo…', () => { reemplazarIcono = true; modalDe('#pe-modal-icono')(); }], personaje: ['Cambiar personaje…', () => { reemplazarPersonaje = true; modalDe('#pe-modal-personaje')(); }],
            imagen: ['Cambiar imagen…', () => { reemplazarImagen = true; modalDe('#pe-modal-imagen')(); }], organizador: ['Editar el mapa…', () => abrirMappo(el)], texto: ['Escribir…', () => empezarEscritura(el)]}[el.tipo];
        if (cambiar) out.push({t: cambiar[0], i: 'fa-pen', ac: cambiar[1]});
        out.push({t: 'Tamaño y posición', i: 'fa-up-down-left-right', sub: [{t: 'Centrar', i: 'fa-crosshairs', ac: poner('centrar', () => { el.x = Math.round((ANCHO - el.w) / 2); el.y = Math.round((ALTO - el.h) / 2); })},
            ...(['imagen', 'forma'].includes(el.tipo) ? [{t: 'Usar como fondo de la escena', i: 'fa-expand', ac: poner('fondo', () => {
                const k = el.tipo === 'imagen' ? Math.max(ANCHO / el.w, ALTO / el.h) : 0, e = escena().elementos;
                if (k) { el.w = Math.round(el.w * k); el.h = Math.round(el.h * k); } else { el.w = ANCHO; el.h = ALTO; }
                el.giro = 0; el.x = Math.round((ANCHO - el.w) / 2); el.y = Math.round((ALTO - el.h) / 2);
                e.splice(e.indexOf(el), 1); e.unshift(el); el.entrada = {efecto: 'ninguno', dur: 0.5, retraso: 0, junto: false}; if (escena().libre) el.entrada.t = 0; el.bloqueado = true;
            })}] : []),
            {t: 'Voltear de izquierda a derecha', i: 'fa-left-right', marca: !!el.espejo_h, ac: poner('voltear', () => { el.espejo_h = !el.espejo_h; })}, {t: 'Voltear de arriba a abajo', i: 'fa-up-down', marca: !!el.espejo_v, ac: poner('voltear', () => { el.espejo_v = !el.espejo_v; })},
            {t: 'Girar 90°', i: 'fa-rotate-right', ac: poner('girar', () => { el.giro = ((el.giro || 0) + 270) % 360 - 180; })}, {t: 'Quitar el giro', i: 'fa-rotate-left', apagado: !el.giro, ac: poner('girar', () => { el.giro = 0; })}]});
        return out;
    }
    const linea = LineaTiempo($('#pe-linea'), {
        escena, indice: () => actual, sel: () => sel, elegir, cambio, uid, motorEscena, duraciones, abrirRapido, recargar: () => recargar(), enMapa: () => modoMapa, viendo: () => viendo, detener, reproducir,
        refrescar: () => motor.poner(c), nombre: nombreElemento, icono: el => ICONOS_TIPO[el.tipo], verbo: el => (VERBOS[(el.entrada || {}).efecto] || VERBOS.aparecer)(el),
        miniatura: el => el.tipo === 'personaje' ? MotorPresentacion.urlPersonaje(el.personaje) : el.tipo === 'imagen' && el.imagen ? urlImagen(el.imagen) : el.tipo === 'icono' && (window.BANCO_PRESENTACION || {})[el.icono] ? MotorPresentacion.urlBanco(el.icono) : '',
        gruposEfectos, ponerEfecto, DESDE, ENFASIS, SALIDAS, poses, imagenPose: k => MotorPresentacion.urlPersonaje(k), nombreEnfasis, iconoEnfasis: x => (ENFASIS.find(e => e[0] === x.efecto) || [])[2] || 'fa-bolt',
        nombreSalida: x => (SALIDAS.find(e => e[0] === x.efecto) || ['', ''])[1], salidaInicial: el => el.tipo === 'personaje' ? 'salir' : 'desvanecer',
        editarMovimiento: el => { elegir(el.id, true); }, menuExtra, menuAgregar, menuDeEscena, menuTransicion,
        rotuloTransicion: () => mundo() ? '<span class="lt-nom">La cámara vuela</span>' : `<button type="button" class="lt-trans" data-ac="transicion" title="Cómo llega esta escena"><i class="fas fa-right-left"></i> ${esc((TRANSICIONES.find(x => x[0] === escena().transicion) || ['', 'Fundido'])[1])}</button>`,
        musica: () => c.musica || {}, quitarMusica: () => { c.musica = {audio: null, volumen: 0.3}; cambio('musica'); panelTema(); }, sonidos: () => window.VozGratis ? VozGratis.SONIDOS : [], ponerSonido,
        subirSonido: t => { sonidoEn = t || 0; archivoSonido.click(); }, escuchar, picos, narrar: () => narrarEscenas([actual], null), panelEscena: () => panelEscena(), panelTema: () => panelTema(),
        alCambiarAlto: () => dibujar(),
        verMomento: (T, t) => { const s0 = escena(); T.m.mano().then(() => { if (viendo || escena() !== s0) return; $$('.pe-sel', capa).forEach(n => n.remove()); T.m.dibujar(T.paso.anim + Math.min(t, T.fin - 0.02)); }); },
    });
    function lineaTiempo() { linea.pintar(); }

    // --- Lupa y barras de desplazamiento ------------------------------------------------------------------------
    const aMundo = (s, x, y) => { const e = s.escala || 1, a = (s.giro || 0) * Math.PI / 180; return [s.x + (x * Math.cos(a) - y * Math.sin(a)) * e, s.y + (x * Math.sin(a) + y * Math.cos(a)) * e]; };
    const aLocal = (s, X, Y) => { const e = s.escala || 1, a = (s.giro || 0) * Math.PI / 180, dx = X - s.x, dy = Y - s.y; return [(dx * Math.cos(a) + dy * Math.sin(a)) / e, (-dx * Math.sin(a) + dy * Math.cos(a)) / e]; };
    // Hasta dónde hay algo: la escena, sus elementos y (en la pantalla infinita) las escenas vecinas, con margen.
    function extension(sinMargen) {
        const e = {x0: 0, y0: 0, x1: ANCHO, y1: ALTO};
        const inc = (x, y) => { e.x0 = Math.min(e.x0, x); e.y0 = Math.min(e.y0, y); e.x1 = Math.max(e.x1, x); e.y1 = Math.max(e.y1, y); };
        escena().elementos.forEach(el => { inc(el.x, el.y); inc(el.x + el.w, el.y + el.h); });
        if (mundo()) c.escenas.forEach((o, j) => {
            if (j === actual) return;
            [[0, 0], [ANCHO, 0], [0, ALTO], [ANCHO, ALTO]].forEach(([px, py]) => { const [X, Y] = aMundo(o, px, py); inc(...aLocal(escena(), X, Y)); });
        });
        if (!sinMargen) { const m = mundo() ? ANCHO * 0.5 : ANCHO * 0.06; e.x0 -= m; e.y0 -= m; e.x1 += m; e.y1 += m; }
        return e;
    }
    function limitarVista() {
        if (mundo()) return;                         // la pantalla infinita no tiene bordes
        const e = extension(), vw = ANCHO / vista.z, vh = ALTO / vista.z;
        vista.ox = vw >= e.x1 - e.x0 ? (ANCHO - vw) / 2 : lim(vista.ox, e.x0, e.x1 - vw);
        vista.oy = vh >= e.y1 - e.y0 ? (ALTO - vh) / 2 : lim(vista.oy, e.y0, e.y1 - vh);
        if (vista.z === 1 && Math.abs(vista.ox) < 1 && Math.abs(vista.oy) < 1) vista.ox = vista.oy = 0;
    }
    // Aumenta o disminuye dejando quieto el punto (px, py) del escenario (por defecto, el centro).
    function zoomEn(z, px, py) {
        if (modoMapa) return;
        if (px == null) { px = escenario.clientWidth / 2; py = escenario.clientHeight / 2; }
        const k0 = kz(), sx = vista.ox + px / k0, sy = vista.oy + py / k0;
        z = lim(z, 0.2, 6);
        vista.z = Math.abs(z - 1) < 0.03 ? 1 : Math.round(z * 1000) / 1000;
        const k1 = kz();
        vista.ox = sx - px / k1; vista.oy = sy - py / k1;
        limitarVista(); dibujar();
    }
    function ajustarVista() { vista = {z: 1, ox: 0, oy: 0}; dibujar(); }
    function verTodo() {
        const e = extension(true), m = 60;
        const z = Math.min(ANCHO / (e.x1 - e.x0 + 2 * m), ALTO / (e.y1 - e.y0 + 2 * m), 1);
        vista = {z: lim(z, 0.2, 1), ox: 0, oy: 0};
        vista.ox = (e.x0 + e.x1) / 2 - ANCHO / vista.z / 2; vista.oy = (e.y0 + e.y1) / 2 - ALTO / vista.z / 2;
        limitarVista(); dibujar();
    }
    let ext = null;
    function barras() {
        const ver = usaVista() && !viendo;
        escenario.classList.toggle('con-barras', ver);
        const valor = $('#pe-lupa-valor');
        if (valor) valor.textContent = Math.round(vista.z * 100) + '%';
        if (!ver) return;
        const e = extension(), vw = ANCHO / vista.z, vh = ALTO / vista.z;
        ext = {X0: Math.min(e.x0, vista.ox), X1: Math.max(e.x1, vista.ox + vw), Y0: Math.min(e.y0, vista.oy), Y1: Math.max(e.y1, vista.oy + vh)};
        const ph = $('#pe-barra-h .pe-pulgar'), pv = $('#pe-barra-v .pe-pulgar');
        ph.style.left = (vista.ox - ext.X0) / (ext.X1 - ext.X0) * 100 + '%'; ph.style.width = vw / (ext.X1 - ext.X0) * 100 + '%';
        pv.style.top = (vista.oy - ext.Y0) / (ext.Y1 - ext.Y0) * 100 + '%'; pv.style.height = vh / (ext.Y1 - ext.Y0) * 100 + '%';
        $('#pe-barra-h').classList.toggle('lleno', vw >= ext.X1 - ext.X0 - 1);
        $('#pe-barra-v').classList.toggle('lleno', vh >= ext.Y1 - ext.Y0 - 1);
    }
    // Arrastrar el pulgar de una barra (o tocar la barra para saltar a ese sitio).
    ['h', 'v'].forEach(eje => {
        const barra = $('#pe-barra-' + eje);
        if (!barra) return;
        barra.addEventListener('pointerdown', ev => {
            ev.preventDefault(); ev.stopPropagation();
            const r = barra.getBoundingClientRect(), largo = eje === 'h' ? r.width : r.height, e0 = Object.assign({}, ext);
            const tam = eje === 'h' ? e0.X1 - e0.X0 : e0.Y1 - e0.Y0, desde = eje === 'h' ? e0.X0 : e0.Y0, ver = eje === 'h' ? ANCHO / vista.z : ALTO / vista.z;
            const pos = c2 => eje === 'h' ? c2.clientX : c2.clientY;
            if (!ev.target.classList.contains('pe-pulgar')) {
                const u = (pos(ev) - (eje === 'h' ? r.left : r.top)) / largo;
                vista[eje === 'h' ? 'ox' : 'oy'] = desde + u * tam - ver / 2;
                limitarVista(); dibujar();
            }
            const p0 = pos(ev), o0 = vista[eje === 'h' ? 'ox' : 'oy'];
            barra.setPointerCapture(ev.pointerId);
            const mover = e => { vista[eje === 'h' ? 'ox' : 'oy'] = o0 + (pos(e) - p0) / largo * tam; limitarVista(); dibujar(); };
            const soltar = () => { barra.removeEventListener('pointermove', mover); barra.removeEventListener('pointerup', soltar); };
            barra.addEventListener('pointermove', mover); barra.addEventListener('pointerup', soltar);
        });
    });
    // Rueda: mueve la vista (Mayús: de lado). Ctrl + rueda (o pellizcar): lupa en el punto del puntero.
    escenario.addEventListener('wheel', ev => {
        if (modoMapa || viendo) return;
        const r = escenario.getBoundingClientRect();
        if (ev.ctrlKey || ev.metaKey) { ev.preventDefault(); zoomEn(vista.z * Math.exp(-ev.deltaY * 0.0018), ev.clientX - r.left, ev.clientY - r.top); return; }
        if (!usaVista()) return;
        ev.preventDefault();
        vista.ox += (ev.shiftKey ? ev.deltaY : ev.deltaX) / kz();
        if (!ev.shiftKey) vista.oy += ev.deltaY / kz();
        limitarVista(); dibujar();
    }, {passive: false});
    $('#pe-lupa-menos').addEventListener('click', () => zoomEn(vista.z / 1.25));
    $('#pe-lupa-mas').addEventListener('click', () => zoomEn(vista.z * 1.25));
    $('#pe-lupa-valor').addEventListener('click', ajustarVista);
    $('#pe-lupa-todo').addEventListener('click', verTodo);

    // --- Arranque -----------------------------------------------------------------------------------------------
    function visibles() {
        $$('.pe-solo-mundo').forEach(n => { n.style.display = mundo() ? '' : 'none'; });
        $$('.pe-solo-pizarra').forEach(n => { n.style.display = c.escenas.some(s => forma(s) === 'pizarra') ? '' : 'none'; });
        $$('.pe-solo-mixta').forEach(n => { n.style.display = c.estilo === 'mixta' ? '' : 'none'; });
        $$('.pe-solo-infinita').forEach(n => { n.style.display = c.estilo === 'pizarra' && c.pizarra_modo !== 'paginas' ? '' : 'none'; });
    }
    function todo() { lista(); dibujar(); panel(); panelEscena(); panelTema(); visibles(); }
    if (!c.escenas.length) c.escenas.push({id: uid('s'), titulo: '', x: 0, y: 0, escala: 1, giro: 0, fondo: '', transicion: 'fundido', espera: 2, voz: null, notas: '', elementos: []});
    try { const n = parseInt(new URLSearchParams(location.search).get('escena'), 10); if (n >= 0 && n < c.escenas.length) actual = n; } catch (e) { /* sin parámetro */ }
    todo();
    motor.cargar().then(() => { dibujar(); miniaturas(); });
})();
