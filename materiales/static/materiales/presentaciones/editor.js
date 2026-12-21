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
        if (modoMapa) return dibujarMapa();
        const ocultar = escribiendo ? new Set([escribiendo]) : null;
        motor.dibujarEscena(actual, canvas.getContext('2d'), canvas.width, canvas.height,
            {ocultar, vista: usaVista() ? Object.assign({mundo: mundo()}, vista) : null});
        seleccion();
        barras();
        cabezal = null;
        if (!arrastreLinea) lineaTiempo();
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
        const efectos = {dibujar: 'dibujar', trazo: 'solo contorno', contorno: 'contorno y color', mano: 'la mano lo trae', revelar: 'la mano lo pinta', maquina: 'máquina', aparecer: 'aparece', deslizar: 'desliza', crecer: 'crece', girar: 'gira', ninguno: 'ya está'};
        // Esquinas: estiran parejo (sin deformar). Lados: estiran solo hacia ese lado. Con Alt, desde el centro.
        const TIRADORES = [['nw', -1, -1], ['n', 0, -1], ['ne', 1, -1], ['e', 1, 0], ['se', 1, 1], ['s', 0, 1], ['sw', -1, 1], ['w', -1, 0]];
        d.innerHTML = `<span class="t-orden">${n} · ${efectos[(el.entrada || {}).efecto] || ''}${el.giro ? ' · ' + Math.round(el.giro) + '°' : ''}</span>` +
            TIRADORES.map(([c2, sx, sy]) => `<span class="tirador t-${c2}${sx && sy ? ' t-esq' : ' t-lado'}" data-accion="tam" data-sx="${sx}" data-sy="${sy}" title="${sx && sy ? 'Estirar parejo (Mayús: libre, Alt: desde el centro)' : 'Estirar hacia este lado'}"></span>`).join('') +
            '<span class="tirador t-giro" data-accion="giro" title="Girar (se acomoda cada 15°)"></span>';
        capa.appendChild(d);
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
            li.innerHTML = `<canvas width="240" height="135"></canvas><span class="num">${i + 1}</span>` +
                `<span class="acc"><button type="button" data-a="dup" title="Duplicar"><i class="far fa-copy"></i></button>` +
                `<button type="button" data-a="del" title="Eliminar"><i class="far fa-trash-can"></i></button></span><div class="nombre"></div>`;
            li.addEventListener('click', ev => {
                const a = ev.target.closest('[data-a]');
                if (a && a.dataset.a === 'dup') return duplicarEscena(i);
                if (a && a.dataset.a === 'del') return eliminarEscena(i);
                irA(i);
            });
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

    $('#pe-nueva').addEventListener('click', () => {
        const nueva = Object.assign({id: uid('s'), titulo: '', fondo: '', transicion: c.estilo === 'diapositivas' ? 'deslizar' : 'zoom',
            espera: 2, voz: null, notas: '', elementos: []}, ubicarNueva(actual));
        c.escenas.splice(actual + 1, 0, nueva);
        actual += 1; sel = null;
        lista(); cambio('nueva-escena'); panelEscena();
        nuevoElemento('titulo');
    });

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
        if (!confirm(`¿Eliminar la escena ${i + 1}?`)) return;
        c.escenas.splice(i, 1);
        actual = Math.min(actual, c.escenas.length - 1); sel = null;
        lista(); cambio('del-escena'); panelEscena();
    }

    // --- Elementos nuevos ----------------------------------------------------------------------------------------
    function efectoInicial(tipo) {
        if (c.estilo === 'pizarra' && tipo !== 'personaje') return 'dibujar';
        if (tipo === 'organizador' && c.estilo === 'diapositivas') return 'partes';
        if (c.estilo === 'lienzo') return 'ninguno';
        if (tipo === 'personaje') return 'aparecer';
        return tipo === 'icono' || tipo === 'forma' ? 'crecer' : 'aparecer';
    }
    function duracionInicial(el) {
        if (el.tipo === 'organizador' && window.Mappo && ['dibujar', 'partes', 'trazo', 'contorno'].includes(el.entrada.efecto)) {
            const n = Mappo.armar(el.mapa).pasos.length;
            return Math.round(lim(n * (el.entrada.efecto === 'partes' ? 0.4 : 0.75), 2, 30) * 10) / 10;
        }
        if (el.entrada.efecto !== 'dibujar') return 0.8;
        if (el.tipo === 'texto') return Math.max(1, Math.min(6, (el.texto || '').length * 0.06));
        if (el.tipo === 'imagen') return 3;
        if (el.tipo === 'icono') return 2;
        return 1.2;
    }
    function agregar(el) {
        el.id = uid('e');
        el.giro = el.giro || 0;
        el.entrada = el.entrada || {efecto: efectoInicial(el.tipo), retraso: 0, junto: false};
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
                habla: '¡Hola! Hoy vamos a aprender algo nuevo.', gesto: 'sonrisa', labios: '', globo: !escena().voz, voz_escena: true});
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
        if (modoMapa || viendo) return;
        if (escribiendo) { if (ev.target.closest('.pe-escribir')) return; terminarEscritura(); }
        const [x, y] = puntoEscena(ev);
        const tirador = ev.target.closest('[data-accion]');
        let el = elemento();
        if (ev.button === 1 || espacio) { ev.preventDefault(); empezarPaneo(ev); return; }
        if (!tirador) {
            const els = escena().elementos;
            el = null;
            for (let k = els.length - 1; k >= 0; k--) if (dentro(els[k], x, y)) { el = els[k]; break; }
            if ((!el || el.id !== sel)) { sel = el ? el.id : null; seleccion(); panel(); }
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
        if (enCampo || viendo) return;
        const el = elemento();
        if (!el) return;
        if (ev.key === 'Delete' || ev.key === 'Backspace') { ev.preventDefault(); borrarElemento(); }
        else if (ctrl && ev.key.toLowerCase() === 'd') { ev.preventDefault(); duplicarElemento(); }
        else if (ev.key === 'Enter') { ev.preventDefault(); if (el.tipo === 'texto' || el.tipo === 'forma') empezarEscritura(el); }
        else if (ev.key.startsWith('Arrow')) {
            ev.preventDefault();
            const d = ev.shiftKey ? 20 : 4;
            if (ev.key === 'ArrowLeft') el.x -= d; if (ev.key === 'ArrowRight') el.x += d;
            if (ev.key === 'ArrowUp') el.y -= d; if (ev.key === 'ArrowDown') el.y += d;
            cambio('flechas-' + el.id);
        }
    });
    $('#pe-deshacer').addEventListener('click', () => volverA(pos - 1));
    $('#pe-rehacer').addEventListener('click', () => volverA(pos + 1));

    function borrarElemento() {
        const els = escena().elementos, k = els.findIndex(e => e.id === sel);
        if (k < 0) return;
        els.splice(k, 1); sel = null; cambio('borrar');
    }
    function duplicarElemento() {
        const el = elemento();
        if (!el) return;
        const copia = JSON.parse(JSON.stringify(el));
        copia.x += 30; copia.y += 30;
        agregar(copia);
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
    const EFECTOS = [['dibujar', 'La mano lo dibuja'], ['trazo', 'La mano dibuja solo el contorno (sin color)'], ['contorno', 'La mano dibuja el contorno y luego lo colorea'], ['revelar', 'La mano lo pinta de lado a lado'],
        ['mano', 'La mano lo trae (lo mueve a su sitio)'], ['maquina', 'Máquina de escribir (letra por letra)'], ['partes', 'Por partes: idea por idea (mapas)'], ['aparecer', 'Aparecer'], ['deslizar', 'Deslizar'],
        ['crecer', 'Crecer'], ['girar', 'Girar'], ['ninguno', 'Sin animación (ya está)']];
    const TRANSICIONES = [['borrar', 'La mano borra la página'], ['fundido', 'Fundido'], ['deslizar', 'Deslizar (hoja nueva)'], ['empujar', 'Empujar'], ['zoom', 'Zoom'], ['corte', 'Sin transición']];
    const DESDE = [['abajo', 'Desde abajo'], ['izquierda', 'Desde la izquierda'], ['derecha', 'Desde la derecha'], ['arriba', 'Desde arriba']];
    const PINTADOS = [['liso', 'Liso'], ['rayado', 'Rayado (líneas)'], ['crayon', 'Crayón (garabato)'], ['acuarela', 'Acuarela']];
    const AYUDA_EFECTO = {
        dibujar: 'Textos: se escriben con la letra elegida. Dibujos y formas: la mano traza cada línea. Imágenes: boceto y luego color.',
        trazo: 'Queda solo la línea, sin color. Para que después la mano lo pinte, use «Agregar el paso de pintarlo».',
        revelar: 'La mano pasa pintándolo de lado a lado. Si va después de un «solo el contorno», lo colorea encima.',
        contorno: 'Primero el contorno y después la mano colorea el relleno (o la imagen) por encima.',
        mano: 'La mano agarra el elemento y lo trae hasta su sitio. Ideal para fotos e imágenes.',
        maquina: 'Las letras salen una por una, sin mano.',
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
                `<div class="form-text mt-0 mb-2">${c.estilo === 'pizarra' ? 'La mano dibuja cada idea, escribe su texto y traza las líneas, en orden.' : 'Con «Por partes» las ideas aparecen una por una; con «La mano lo dibuja», se dibujan a mano.'}</div>`;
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
                panelVozEquipo(el, conVoz) +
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
            `<select class="form-select form-select-sm mb-1" data-entrada="efecto">${opciones(EFECTOS, en.efecto)}</select>` +
            (AYUDA_EFECTO[en.efecto] ? `<div class="form-text mt-0 mb-2">${AYUDA_EFECTO[en.efecto]}</div>` : '<div class="mb-2"></div>') +
            (en.efecto === 'mano' ? `<select class="form-select form-select-sm mb-2" data-entrada="desde">${opciones(DESDE, en.desde || 'abajo')}</select>` : '') +
            (en.efecto !== 'ninguno' && en.efecto !== 'aparecer' ? htmlManoElemento(el) : '') +
            `<div class="row g-2 mb-2"><div class="col"><label class="form-label small mb-1">Dura (s)</label><input type="number" class="form-control form-control-sm" min="0.1" max="30" step="0.1" data-entrada="dur" value="${en.dur}"></div>` +
            `<div class="col"><label class="form-label small mb-1">Espera antes (s)</label><input type="number" class="form-control form-control-sm" min="0" max="30" step="0.1" data-entrada="retraso" value="${en.retraso || 0}"></div></div>` +
            (el.tipo !== 'texto' && el.tipo !== 'personaje' && el.tipo !== 'organizador' && !(dibujoInfo(el.icono) || {}).c ? `<button type="button" class="btn btn-sm btn-outline-primary w-100 mb-2" id="pe-paso-pintar" title="Deja este elemento como contorno y agrega encima una copia que la mano pinta después"><i class="fas fa-paint-roller me-1"></i>Agregar el paso de pintarlo</button>` : '') +
            `<div class="form-check mb-2"><label class="form-check-label small"><input class="form-check-input" type="checkbox" data-entrada="junto"${en.junto ? ' checked' : ''}> Al mismo tiempo que el anterior</label></div>` +
            htmlCamara(el) +
            `<div class="d-flex flex-wrap gap-1"><button type="button" class="btn btn-sm btn-outline-secondary" data-orden="-1" title="Aparece antes (y queda detrás)"><i class="fas fa-arrow-up"></i> Antes</button>` +
            `<button type="button" class="btn btn-sm btn-outline-secondary" data-orden="1" title="Aparece después (y queda delante)"><i class="fas fa-arrow-down"></i> Después</button>` +
            `<button type="button" class="btn btn-sm btn-outline-secondary" id="pe-dup-el"><i class="far fa-copy"></i></button>` +
            `<button type="button" class="btn btn-sm btn-outline-danger ms-auto" id="pe-del-el"><i class="far fa-trash-can"></i></button></div>`;
        return h;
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
            el.entrada[p] = p === 'junto' ? t.checked : (p === 'efecto' || p === 'desde') ? t.value : parseFloat(t.value) || 0;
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
        if (b.hasAttribute('data-ver-camara')) { cerrarRapido(); $('#pe-ver-escena').click(); return; }
        if (!el) return;
        if (b.dataset.estilo) { el.entrada = el.entrada || {}; el.entrada.efecto = b.dataset.estilo; if (!el.entrada.dur) el.entrada.dur = duracionInicial(el); cambio('estilo-rapido'); return; }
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
        if (!mundo()) h += `<hr class="my-2"><label class="form-label small mb-1">${c.estilo === 'pizarra' ? 'Cómo cambia la hoja (esta escena)' : 'Transición al llegar a esta escena'}</label>` +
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
            // Encuadre: el elemento (girado) con un margen alrededor.
            const g = (el.giro || 0) * Math.PI / 180, bw = Math.abs(el.w * Math.cos(g)) + Math.abs(el.h * Math.sin(g)),
                bh = Math.abs(el.w * Math.sin(g)) + Math.abs(el.h * Math.cos(g));
            // «Colocar con la mano» y «deslizar» traen el elemento desde lejos: el cuadro abarca todo el recorrido.
            const viaje = efecto === 'mano' ? ({abajo: [500, 900], izquierda: [-1700, 150], derecha: [1700, 150], arriba: [300, -1000]}[en.desde || 'abajo'] || [500, 900])
                : efecto === 'deslizar' ? [0, 90] : [0, 0];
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
        if (ev.target.closest('#pe-rapido, #pe-capa, #pe-linea, .modal, #pe-props')) return;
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

    // --- Panel de la escena -------------------------------------------------------------------------------------
    function panelEscena() {
        const s = escena(), caja = $('#pe-props-escena');
        if (!s) { caja.innerHTML = ''; return; }
        const durVoz = s.voz ? (duraciones[s.voz] || 0) : 0;
        let h = `<label class="form-label small mb-1">Nombre (solo para usted)</label><input class="form-control form-control-sm mb-2" data-esc="titulo" maxlength="120" value="${esc(s.titulo)}" placeholder="${esc(nombreEscena(s))}">`;
        if (!mundo()) h += `<label class="form-label small mb-1">${c.estilo === 'pizarra' ? 'Cómo cambia la hoja' : 'Transición al llegar'}</label><select class="form-select form-select-sm mb-2" data-esc="transicion">${opciones(TRANSICIONES, s.transicion)}</select>`;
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
        if (b.dataset.escQuitar) { s[b.dataset.escQuitar] = ''; cambio('esc-quitar'); panelEscena(); }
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
        return s.elementos.filter(e => (e.tipo === 'texto' && e.texto) || (e.tipo === 'personaje' && e.habla))
            .map(e => (e.tipo === 'texto' ? e.texto : e.habla).replace(/\s*\n\s*/g, '. ').trim())
            .map(t => /[.!?:;]$/.test(t) ? t : t + '.').join(' ');
    }
    const $n = id => document.getElementById(id);
    const motorVoz = () => (($n('pn-premium') || {}).checked && premium.activo) ? 'premium' : 'gratis';
    function listaVoces() {
        return motorVoz() === 'premium' ? (premium.voces || []).map(v => [v.id, v.nombre])
            : (window.VozGratis ? VozGratis.VOCES.map(v => [v.id, v.nombre]) : []);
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
        const voces = listaVoces();
        caja.innerHTML = PAPELES.map(([rol, nombre]) => `<div class="col-6 col-md-3"><label class="form-label mb-0 small">${nombre}</label>` +
            `<select class="form-select form-select-sm" data-papel="${rol}">${opciones(voces, vozDe(rol))}</select></div>`).join('');
        $n('pn-vel-fila').style.display = motorVoz() === 'premium' ? 'none' : '';
    }
    function guardarElegidas() { try { localStorage.setItem('pe-voces', JSON.stringify(elegidas)); } catch (e) { /* sin almacenamiento */ } }
    const modalNarrar = $n('pe-modal-narrar');
    if (modalNarrar) {
        modalNarrar.addEventListener('show.bs.modal', () => { pintarPapeles(); pintarListaNarrar(); });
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

    $$('[name=pe-estilo]').forEach(r => r.addEventListener('change', () => {
        c.estilo = r.value;
        if (r.value === 'pizarra' && confirm('¿Poner a todos los elementos el efecto «dibujar a mano»? (Se puede cambiar después en cada uno.)')) {
            c.escenas.forEach(s => s.elementos.forEach(el => { el.entrada = el.entrada || {}; el.entrada.efecto = 'dibujar'; el.entrada.dur = duracionInicial(el); }));
        }
        if (r.value === 'lienzo' && confirm('¿Dejar todo visible desde el principio, como un mapa? (La cámara vuela de una idea a otra sin animar cada elemento. Se puede cambiar después en cada uno.)')) {
            c.escenas.forEach(s => s.elementos.forEach(el => { el.entrada = el.entrada || {}; el.entrada.efecto = 'ninguno'; }));
        }
        if (!mundo() && modoMapa) salirMapa();
        visibles();
        cambio('estilo'); panelEscena(); panelTema();
    }));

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
    $('#pe-ver-escena').addEventListener('click', () => {
        if (viendo) { viendo = false; if (window.VozEquipo) VozEquipo.callar(); return; }
        terminarEscritura();
        const s = JSON.parse(JSON.stringify(escena()));
        s.espera = 0.6;
        const prueba = Object.assign({}, c, {estilo: c.estilo === 'pizarra' ? 'pizarra' : 'diapositivas', escenas: [Object.assign(s, {x: 0, y: 0, escala: 1, giro: 0})]});
        const m = new MotorPresentacion(canvas, prueba, {urlImagen, urlAudio, duracionAudio: duraciones,
            alHablar: (el, texto) => { if (!viendo || !window.VozEquipo) return false; VozEquipo.decir(texto, {voz: el.voz_eq, tono: el.voz_tono}); }});
        if (window.VozEquipo) VozEquipo.callar();
        m.imagenes = motor.imagenes; m.bocetos = motor.bocetos; m.bancoImg = motor.bancoImg; m.tintes = motor.tintes; m.extras = motor.extras; m.envolventes = motor.envolventes;
        m.mano().then(() => {
            viendo = true;
            $$('.pe-sel', capa).forEach(n => n.remove());
            const t0 = performance.now();
            const paso = () => {
                const t = (performance.now() - t0) / 1000;
                if (!viendo || t > m.duracion) { viendo = false; dibujar(); return; }
                m.dibujar(t);
                const pasoE = m.pasos.find(q => q.tipo === 'escena');
                if (pasoE) moverCabezal(t - pasoE.anim, Math.max(4, Math.ceil(pasoE.finAnim - pasoE.anim + 1)));
                requestAnimationFrame(paso);
            };
            requestAnimationFrame(paso);
        });
    });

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

    // --- Línea de tiempo de la escena ---------------------------------------------------------------------------
    // Cada elemento es una barra: dónde empieza y cuánto dura su animación. Se arrastra para moverla y el borde
    // derecho cambia la duración. Un clic en la regla muestra ese momento de la escena.
    const VERBOS = {dibujar: el => el.tipo === 'texto' ? 'escribe' : (el.tipo === 'imagen' ? 'dibuja y colorea' : 'dibuja'),
        trazo: () => 'contorno', contorno: () => 'contorno y color', revelar: () => 'pinta', mano: () => 'la trae', maquina: () => 'escribe',
        aparecer: () => 'aparece', deslizar: () => 'desliza', crecer: () => 'crece', girar: () => 'gira', ninguno: () => 'ya está'};
    const ICONOS_TIPO = {texto: 'fa-font', imagen: 'fa-image', icono: 'fa-shapes', forma: 'fa-square', personaje: 'fa-face-smile', organizador: 'fa-diagram-project'};
    let arrastreLinea = null, cabezal = null;

    function motorEscena() {
        const s = JSON.parse(JSON.stringify(escena()));
        s.espera = 0.6;
        const prueba = Object.assign({}, c, {estilo: c.estilo === 'pizarra' ? 'pizarra' : 'diapositivas', pizarra_modo: 'paginas',
            escenas: [Object.assign(s, {x: 0, y: 0, escala: 1, giro: 0})]});
        const m = new MotorPresentacion(canvas, prueba, {urlImagen, urlAudio, duracionAudio: duraciones});
        m.imagenes = motor.imagenes; m.bocetos = motor.bocetos; m.manos = motor.manos; m.bancoImg = motor.bancoImg; m.tintes = motor.tintes; m.extras = motor.extras; m.envolventes = motor.envolventes;
        return m;
    }
    function tiemposEscena() {
        const m = motorEscena(), paso = m.pasos.find(p => p.tipo === 'escena');
        const t0 = paso.anim;
        const filas = paso.tiempos.map(tm => ({ini: tm.ini - t0, fin: tm.fin - t0}));
        const fin = Math.max(0, paso.finAnim - t0);
        return {m, paso, filas, fin, total: Math.max(4, Math.ceil(fin + 1))};
    }
    const seg = x => (Math.round(x * 10) / 10).toFixed(1).replace('.', ',') + ' s';

    function lineaTiempo() {
        const caja = $('#pe-linea');
        if (!caja || !escena() || modoMapa) { if (caja) caja.innerHTML = ''; return; }
        const els = escena().elementos;
        if (!els.length) { caja.innerHTML = '<div class="pe-linea-vacia">La línea de tiempo aparece cuando la escena tenga elementos.</div>'; return; }
        const {filas, fin, total} = tiemposEscena();
        const marcas = Array.from({length: total + 1}, (_, k) => `<span style="left:${k / total * 100}%">${k}s</span>`).join('');
        const nombre = e => e.tipo === 'personaje' ? esc((MotorPresentacion.PERSONAJES[e.personaje] || {}).n || 'Personaje') : e.texto ? esc(e.texto.split('\n')[0].slice(0, 22)) : (e.tipo === 'icono' ? esc((dibujoInfo(e.icono) || {}).t || 'Dibujo') : (e.tipo === 'imagen' ? 'Imagen' : e.tipo === 'organizador' ? 'Mapa: ' + esc(((window.Mappo && Mappo.PLANTILLAS[e.mapa.tipo]) || {}).t || 'organizador') : 'Forma'));
        caja.innerHTML = `<div class="pe-linea-cab"><b><i class="fas fa-clock me-1"></i>Línea de tiempo</b><span class="text-muted">La escena se anima en <b>${seg(fin)}</b>. Arrastre una barra para moverla; su borde derecho cambia cuánto dura. <b>Doble clic</b> para editarla.</span></div>` +
            `<div class="pe-linea-cuerpo"><div class="pe-linea-fila pe-linea-regla"><div class="pe-linea-nom"></div><div class="pe-linea-pista" data-regla="1">${marcas}</div></div>` +
            els.map((e, j) => {
                const en = e.entrada || {}, efecto = en.efecto || 'aparecer', f = filas[j] || {ini: 0, fin: 0}, dur = f.fin - f.ini;
                return `<div class="pe-linea-fila${e.id === sel ? ' activa' : ''}" data-id="${e.id}">` +
                    `<div class="pe-linea-nom" title="${nombre(e)}"><i class="fas ${ICONOS_TIPO[e.tipo]} me-1"></i>${j + 1}. ${nombre(e)}</div>` +
                    `<div class="pe-linea-pista"><div class="pe-linea-barra ef-${efecto}" style="left:${f.ini / total * 100}%;width:${Math.max(0.6, dur / total * 100)}%" data-barra="${e.id}">` +
                    `<span class="pe-linea-txt">${(VERBOS[efecto] || VERBOS.aparecer)(e)} · ${seg(dur)}</span><span class="pe-linea-borde" data-borde="${e.id}"></span></div></div></div>`;
            }).join('') + `<div class="pe-linea-cabezal" id="pe-cabezal" style="display:none"></div></div>`;
        if (cabezal != null) moverCabezal(cabezal, total);
    }

    function moverCabezal(t, total) {
        const cab = $('#pe-cabezal'), pista = $('#pe-linea .pe-linea-regla .pe-linea-pista');
        if (!cab || !pista) return;
        const cuerpo = $('#pe-linea .pe-linea-cuerpo').getBoundingClientRect(), r = pista.getBoundingClientRect();
        cab.style.display = '';
        cab.style.left = (r.left - cuerpo.left + Math.min(1, Math.max(0, t / total)) * r.width) + 'px';
    }

    function verMomento(t) {
        const {m, paso, total} = tiemposEscena();
        m.mano().then(() => {
            $$('.pe-sel', capa).forEach(n => n.remove());
            m.dibujar(paso.anim + t);
            cabezal = t; moverCabezal(t, total);
        });
    }

    $('#pe-linea').addEventListener('pointerdown', ev => {
        const barra = ev.target.closest('[data-barra]'), borde = ev.target.closest('[data-borde]');
        const pista = ev.target.closest('.pe-linea-pista'), fila = ev.target.closest('.pe-linea-fila[data-id]');
        // Doble clic en una fila (nombre o barra): edición rápida de ese elemento.
        if (fila && dobleToque(fila.dataset.id)) { ev.preventDefault(); abrirRapido(fila.dataset.id, ev.clientX, ev.clientY); return; }
        if (fila && !pista) { sel = fila.dataset.id; seleccion(); panel(); lineaTiempo(); return; }
        if (!pista) return;
        const ancho = pista.getBoundingClientRect().width, {total} = tiemposEscena();
        if (barra || borde) {
            const id = (borde || barra).dataset.borde || (borde || barra).dataset.barra;
            const el = escena().elementos.find(e => e.id === id);
            if (!el) return;
            el.entrada = el.entrada || {};
            sel = id; seleccion(); panel();
            arrastreLinea = {el, modo: borde ? 'dur' : 'mover', x0: ev.clientX, ancho, total,
                dur0: el.entrada.dur || 1.5, ret0: el.entrada.retraso || 0, movio: false};
            $('#pe-linea').setPointerCapture(ev.pointerId);
            ev.preventDefault();
        } else {
            const r = pista.getBoundingClientRect();
            verMomento(Math.max(0, (ev.clientX - r.left) / r.width * total));
        }
    });
    $('#pe-linea').addEventListener('pointermove', ev => {
        const a = arrastreLinea;
        if (!a) return;
        const d = Math.round((ev.clientX - a.x0) / a.ancho * a.total * 10) / 10;
        if (d === 0 && !a.movio) return;
        a.movio = true;
        if (a.modo === 'dur') a.el.entrada.dur = Math.max(0.1, Math.min(30, Math.round((a.dur0 + d) * 10) / 10));
        else a.el.entrada.retraso = Math.max(0, Math.min(30, Math.round((a.ret0 + d) * 10) / 10));
        motor.poner(c);
        lineaTiempo();
    });
    const soltarLinea = () => {
        if (!arrastreLinea) return;
        const a = arrastreLinea; arrastreLinea = null;
        if (a.movio) cambio('linea-' + a.el.id + a.modo);
        else lineaTiempo();
    };
    $('#pe-linea').addEventListener('pointerup', soltarLinea);
    $('#pe-linea').addEventListener('pointercancel', soltarLinea);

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
        $$('.pe-solo-pizarra').forEach(n => { n.style.display = c.estilo === 'pizarra' ? '' : 'none'; });
        $$('.pe-solo-infinita').forEach(n => { n.style.display = c.estilo === 'pizarra' && c.pizarra_modo !== 'paginas' ? '' : 'none'; });
    }
    function todo() { lista(); dibujar(); panel(); panelEscena(); panelTema(); visibles(); }
    if (!c.escenas.length) c.escenas.push({id: uid('s'), titulo: '', x: 0, y: 0, escala: 1, giro: 0, fondo: '', transicion: 'fundido', espera: 2, voz: null, notas: '', elementos: []});
    try { const n = parseInt(new URLSearchParams(location.search).get('escena'), 10); if (n >= 0 && n < c.escenas.length) actual = n; } catch (e) { /* sin parámetro */ }
    todo();
    motor.cargar().then(() => { dibujar(); miniaturas(); });
})();
