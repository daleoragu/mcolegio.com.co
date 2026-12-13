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
    const motor = new MotorPresentacion(canvas, c, {urlImagen, duracionAudio: duraciones, alCargar: () => { dibujar(); miniaturasLuego(); }});
    const dibujoInfo = k => (window.ICONOS_PRESENTACION || {})[k] || (window.BANCO_PRESENTACION || {})[k];

    const escena = () => c.escenas[actual];
    const elemento = () => (escena() && sel) ? escena().elementos.find(e => e.id === sel) : null;
    const uid = p => p + Math.random().toString(36).slice(2, 8);
    const escala = () => escenario.clientWidth / ANCHO;
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]));
    const mundo = () => c.estilo === 'lienzo' || (c.estilo === 'pizarra' && c.pizarra_modo !== 'paginas');
    // Las ventanas (modales) van al final de la página para que se vean también en pantalla completa.
    $$('.modal', raiz).forEach(m => document.body.appendChild(m));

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
    $('#pe-titulo').addEventListener('input', () => cambio('titulo', {sinDibujar: true, sinPanel: true}));

    // --- Dibujo del escenario ----------------------------------------------------------------------------------
    function dibujar() {
        if (viendo) return;
        motor.poner(c);
        if (modoMapa) return dibujarMapa();
        const ocultar = escribiendo ? new Set([escribiendo]) : null;
        motor.dibujarEscena(actual, canvas.getContext('2d'), canvas.width, canvas.height, {ocultar});
        seleccion();
        cabezal = null;
        if (!arrastreLinea) lineaTiempo();
    }

    function seleccion() {
        $$('.pe-sel', capa).forEach(n => n.remove());
        const el = elemento();
        if (!el || modoMapa) return;
        const k = escala(), d = document.createElement('div');
        d.className = 'pe-sel';
        Object.assign(d.style, {left: el.x * k + 'px', top: el.y * k + 'px', width: el.w * k + 'px', height: el.h * k + 'px',
            transform: `rotate(${el.giro || 0}deg)`});
        const n = escena().elementos.indexOf(el) + 1;
        const efectos = {dibujar: 'dibujar', trazo: 'solo contorno', contorno: 'contorno y color', mano: 'la mano lo trae', revelar: 'la mano lo pinta', maquina: 'máquina', aparecer: 'aparece', deslizar: 'desliza', crecer: 'crece', girar: 'gira', ninguno: 'ya está'};
        d.innerHTML = `<span class="t-orden">${n} · ${efectos[(el.entrada || {}).efecto] || ''}</span><span class="tirador t-tam" data-accion="tam"></span>` +
            (el.tipo === 'texto' ? '<span class="tirador t-ancho" data-accion="ancho"></span>' : '') + '<span class="tirador t-giro" data-accion="giro"></span>';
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
        if (c.estilo === 'pizarra') return 'dibujar';
        if (c.estilo === 'lienzo') return 'ninguno';
        return tipo === 'icono' || tipo === 'forma' ? 'crecer' : 'aparecer';
    }
    function duracionInicial(el) {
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
        if (tipo === 'imagen') {
            const r = (extra.ancho && extra.alto) ? extra.ancho / extra.alto : 4 / 3;
            let w = 700, h = w / r; if (h > 560) { h = 560; w = h * r; }
            const el = agregar({tipo: 'imagen', imagen: extra.id, x: (ANCHO - w) / 2, y: (ALTO - h) / 2, w, h});
            motor.imagen(extra.id).then(() => { dibujar(); miniaturas(); });
            return el;
        }
    }
    $('#pe-add-titulo').addEventListener('click', () => nuevoElemento('titulo'));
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
    $('#pe-modal-imagen').addEventListener('hidden.bs.modal', () => { reemplazarImagen = false; });
    $('#pe-modal-icono').addEventListener('hidden.bs.modal', () => { reemplazarIcono = false; });

    // --- Mover, cambiar tamaño y girar ----------------------------------------------------------------------------
    function puntoEscena(ev) {
        const r = escenario.getBoundingClientRect(), k = r.width / ANCHO;
        return [(ev.clientX - r.left) / k, (ev.clientY - r.top) / k];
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
        if (!tirador) {
            const els = escena().elementos;
            el = null;
            for (let k = els.length - 1; k >= 0; k--) if (dentro(els[k], x, y)) { el = els[k]; break; }
            if ((!el || el.id !== sel)) { sel = el ? el.id : null; seleccion(); panel(); }
            if (!el) return;
        }
        ev.preventDefault();
        capa.setPointerCapture(ev.pointerId);
        gesto = {accion: tirador ? tirador.dataset.accion : 'mover', x0: x, y0: y, el, ini: JSON.parse(JSON.stringify(el)), movido: false};
    });
    capa.addEventListener('pointermove', ev => {
        if (!gesto) return;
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
            // La esquina de arriba a la izquierda queda quieta (en los ejes del elemento).
            const cx0 = ini.x + ini.w / 2, cy0 = ini.y + ini.h / 2;
            const ax = cx0 + (-ini.w / 2) * cos - (-ini.h / 2) * sin, ay = cy0 + (-ini.w / 2) * sin + (-ini.h / 2) * cos;
            const vx = (x - ax) * cos + (y - ay) * sin, vy = -(x - ax) * sin + (y - ay) * cos;
            let w = Math.max(30, vx), h = Math.max(20, vy);
            if (gesto.accion === 'ancho') h = ini.h;
            else if (el.tipo === 'imagen' || el.tipo === 'icono' || el.tipo === 'texto' || ev.shiftKey) {
                const s = Math.max(w / ini.w, h / ini.h, 0.05); w = ini.w * s; h = ini.h * s;
                if (el.tipo === 'texto') el.tam = Math.max(8, Math.round(ini.tam * s));
            }
            const ncx = ax + (w / 2) * cos - (h / 2) * sin, ncy = ay + (w / 2) * sin + (h / 2) * cos;
            el.w = Math.round(w); el.h = Math.round(h); el.x = Math.round(ncx - w / 2); el.y = Math.round(ncy - h / 2);
        }
        dibujar();
    });
    capa.addEventListener('pointerup', () => {
        if (gesto && gesto.movido) cambio('gesto');
        gesto = null;
    });
    capa.addEventListener('dblclick', ev => {
        if (modoMapa) return;
        const el = elemento();
        if (el && (el.tipo === 'texto' || el.tipo === 'forma')) empezarEscritura(el);
    });

    // Escribir dentro del escenario.
    function empezarEscritura(el) {
        terminarEscritura();
        escribiendo = el.id;
        const k = escala(), t = document.createElement('textarea');
        t.className = 'pe-escribir';
        t.value = el.texto || '';
        const tema = c.tema;
        Object.assign(t.style, {left: el.x * k + 'px', top: el.y * k + 'px', width: el.w * k + 'px', height: Math.max(el.h, (el.tam || 48) * 1.3) * k + 'px',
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
        ['mano', 'La mano lo trae (lo mueve a su sitio)'], ['maquina', 'Máquina de escribir (letra por letra)'], ['aparecer', 'Aparecer'], ['deslizar', 'Deslizar'],
        ['crecer', 'Crecer'], ['girar', 'Girar'], ['ninguno', 'Sin animación (ya está)']];
    const DESDE = [['abajo', 'Desde abajo'], ['izquierda', 'Desde la izquierda'], ['derecha', 'Desde la derecha'], ['arriba', 'Desde arriba']];
    const PINTADOS = [['liso', 'Liso'], ['rayado', 'Rayado (líneas)'], ['crayon', 'Crayón (garabato)'], ['acuarela', 'Acuarela']];
    const AYUDA_EFECTO = {
        dibujar: 'Textos: se escriben con la letra elegida. Dibujos y formas: la mano traza cada línea. Imágenes: boceto y luego color.',
        trazo: 'Queda solo la línea, sin color. Para que después la mano lo pinte, use «Agregar el paso de pintarlo».',
        revelar: 'La mano pasa pintándolo de lado a lado. Si va después de un «solo el contorno», lo colorea encima.',
        contorno: 'Primero el contorno y después la mano colorea el relleno (o la imagen) por encima.',
        mano: 'La mano agarra el elemento y lo trae hasta su sitio. Ideal para fotos e imágenes.',
        maquina: 'Las letras salen una por una, sin mano.',
    };
    const FUENTES = Object.keys(MotorPresentacion.FAMILIAS);
    const opciones = (lista, valor) => lista.map(([v, t]) => `<option value="${v}"${v === valor ? ' selected' : ''}>${esc(t)}</option>`).join('');
    // Sin color propio, el selector muestra el que se ve (el del estilo) un poco apagado.
    const colorCampo = (prop, valor, quitar) => `<div class="pe-fila"><input type="color" class="form-control form-control-color" data-prop="${prop}" value="${valor || (prop === 'color' ? (motor.colorTexto(escena()) || '#1f2937') : '#ffffff')}"${valor ? '' : ' style="opacity:.45"'}>` +
        (quitar ? `<button type="button" class="btn btn-sm btn-link px-1" data-quitar="${prop}">${valor ? quitar : '<span class="text-muted">(ninguno)</span>'}</button>` : '') + '</div>';

    function panel() {
        const caja = $('#pe-props'), el = elemento();
        let h = '';
        if (!el) {
            h = '<div class="pe-vacio">Toque un elemento del escenario para cambiarlo, o agregue uno con la barra de arriba.</div>';
        } else {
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
            } else {
                h += `<button type="button" class="btn btn-sm btn-outline-secondary mb-2" id="pe-cambiar-imagen"><i class="far fa-image me-1"></i>Cambiar imagen</button>`;
            }
            h += `<label class="form-label small mb-1">Transparencia</label><input type="range" class="form-range" min="0.1" max="1" step="0.05" data-prop="opacidad" value="${el.opacidad == null ? 1 : el.opacidad}">` +
                `<hr class="my-2"><div class="small fw-semibold mb-1"><i class="fas fa-wand-magic-sparkles me-1"></i>Cómo entra</div>` +
                `<select class="form-select form-select-sm mb-1" data-entrada="efecto">${opciones(EFECTOS, en.efecto)}</select>` +
                (AYUDA_EFECTO[en.efecto] ? `<div class="form-text mt-0 mb-2">${AYUDA_EFECTO[en.efecto]}</div>` : '<div class="mb-2"></div>') +
                (en.efecto === 'mano' ? `<select class="form-select form-select-sm mb-2" data-entrada="desde">${opciones(DESDE, en.desde || 'abajo')}</select>` : '') +
                `<div class="row g-2 mb-2"><div class="col"><label class="form-label small mb-1">Dura (s)</label><input type="number" class="form-control form-control-sm" min="0.1" max="30" step="0.1" data-entrada="dur" value="${en.dur}"></div>` +
                `<div class="col"><label class="form-label small mb-1">Espera antes (s)</label><input type="number" class="form-control form-control-sm" min="0" max="30" step="0.1" data-entrada="retraso" value="${en.retraso || 0}"></div></div>` +
                (el.tipo !== 'texto' && !(dibujoInfo(el.icono) || {}).c ? `<button type="button" class="btn btn-sm btn-outline-primary w-100 mb-2" id="pe-paso-pintar" title="Deja este elemento como contorno y agrega encima una copia que la mano pinta después"><i class="fas fa-paint-roller me-1"></i>Agregar el paso de pintarlo</button>` : '') +
                `<div class="form-check mb-2"><input class="form-check-input" type="checkbox" id="pe-junto" data-entrada="junto"${en.junto ? ' checked' : ''}><label class="form-check-label small" for="pe-junto">Al mismo tiempo que el anterior</label></div>` +
                `<div class="d-flex flex-wrap gap-1"><button type="button" class="btn btn-sm btn-outline-secondary" data-orden="-1" title="Aparece antes (y queda detrás)"><i class="fas fa-arrow-up"></i> Antes</button>` +
                `<button type="button" class="btn btn-sm btn-outline-secondary" data-orden="1" title="Aparece después (y queda delante)"><i class="fas fa-arrow-down"></i> Después</button>` +
                `<button type="button" class="btn btn-sm btn-outline-secondary" id="pe-dup-el"><i class="far fa-copy"></i></button>` +
                `<button type="button" class="btn btn-sm btn-outline-danger ms-auto" id="pe-del-el"><i class="far fa-trash-can"></i></button></div>`;
        }
        // Orden de aparición de la escena.
        const els = escena() ? escena().elementos : [];
        if (els.length) {
            const nombres = {texto: 'Texto', imagen: 'Imagen', icono: 'Dibujo', forma: 'Forma'};
            h += '<hr class="my-2"><div class="small fw-semibold mb-1">Orden en que aparecen</div><ol class="small ps-3 mb-0">' +
                els.map(e => `<li><a href="#" data-ir="${e.id}"${e.id === sel ? ' class="fw-bold"' : ''}>${esc(nombres[e.tipo])}${e.texto ? ': ' + esc(e.texto.slice(0, 28)) : (e.tipo === 'icono' ? ': ' + esc((dibujoInfo(e.icono) || {}).t || '') : '')}</a></li>`).join('') + '</ol>';
        }
        caja.innerHTML = h;
    }

    const props = $('#pe-props');
    props.addEventListener('input', ev => {
        const el = elemento(), t = ev.target;
        if (!el) return;
        if (t.dataset.prop) {
            const p = t.dataset.prop;
            el[p] = ['tam', 'grosor', 'opacidad'].includes(p) ? parseFloat(t.value) || 0 : t.value;
            cambio('prop-' + el.id + p, {sinPanel: true});
            if (p === 'grosor') t.previousElementSibling.textContent = t.previousElementSibling.textContent.replace(/[\d.]+$/, t.value);
        } else if (t.dataset.entrada) {
            const p = t.dataset.entrada;
            el.entrada = el.entrada || {};
            el.entrada[p] = p === 'junto' ? t.checked : (p === 'efecto' || p === 'desde') ? t.value : parseFloat(t.value) || 0;
            cambio('entrada-' + el.id + p, {sinPanel: true});
        }
    });
    props.addEventListener('change', ev => { if (ev.target.dataset.entrada === 'efecto' || ev.target.dataset.prop === 'forma') panel(); });
    props.addEventListener('click', ev => {
        const el = elemento(), b = ev.target.closest('button,a');
        if (!b) return;
        if (b.dataset.ir) { ev.preventDefault(); sel = b.dataset.ir; seleccion(); panel(); return; }
        if (!el) return;
        if (b.dataset.alternar) { el[b.dataset.alternar] = !el[b.dataset.alternar]; cambio('alt'); }
        else if (b.dataset.alinear) { el.alinear = b.dataset.alinear; cambio('alinear'); }
        else if (b.dataset.quitar) { el[b.dataset.quitar] = ''; cambio('quitar'); }
        else if (b.dataset.orden) moverOrden(parseInt(b.dataset.orden, 10));
        else if (b.id === 'pe-dup-el') duplicarElemento();
        else if (b.id === 'pe-paso-pintar') pasoDePintar();
        else if (b.id === 'pe-del-el') borrarElemento();
        else if (b.id === 'pe-cambiar-icono') { reemplazarIcono = true; bootstrap.Modal.getOrCreateInstance('#pe-modal-icono').show(); }
        else if (b.id === 'pe-cambiar-imagen') { reemplazarImagen = true; bootstrap.Modal.getOrCreateInstance('#pe-modal-imagen').show(); }
    });

    // --- Panel de la escena -------------------------------------------------------------------------------------
    function panelEscena() {
        const s = escena(), caja = $('#pe-props-escena');
        if (!s) { caja.innerHTML = ''; return; }
        const durVoz = s.voz ? (duraciones[s.voz] || 0) : 0;
        let h = `<label class="form-label small mb-1">Nombre (solo para usted)</label><input class="form-control form-control-sm mb-2" data-esc="titulo" maxlength="120" value="${esc(s.titulo)}" placeholder="${esc(nombreEscena(s))}">`;
        if (!mundo()) h += `<label class="form-label small mb-1">${c.estilo === 'pizarra' ? 'Cómo cambia la hoja' : 'Transición al llegar'}</label><select class="form-select form-select-sm mb-2" data-esc="transicion">${opciones([['borrar', 'La mano borra la página'], ['fundido', 'Fundido'], ['deslizar', 'Deslizar (hoja nueva)'], ['empujar', 'Empujar'], ['zoom', 'Zoom'], ['corte', 'Sin transición']], s.transicion)}</select>`;
        else h += '<p class="small text-muted mb-2">La cámara vuela hasta esta escena. Ubíquela con el botón «Mapa».</p>';
        h += `<label class="form-label small mb-1">Se queda (s) después de animar</label><input type="number" class="form-control form-control-sm mb-2" min="0" max="120" step="0.5" data-esc="espera" value="${s.espera}">` +
            `<label class="form-label small mb-1">Fondo de esta escena</label>${colorCampo('fondo', s.fondo, 'Quitar').replace('data-prop', 'data-esc').replace('data-quitar', 'data-esc-quitar')}` +
            `<hr class="my-2"><div class="small fw-semibold mb-1"><i class="fas fa-microphone me-1"></i>Voz de la escena</div><div class="pe-voz mb-1">` +
            (s.voz ? `<audio controls preload="none" src="${urlAudio(s.voz)}" style="height:30px;max-width:100%"></audio><span class="small text-muted">${durVoz.toFixed(1)} s</span><button type="button" class="btn btn-sm btn-link text-danger" id="pe-voz-quitar">Quitar</button>`
                : `<button type="button" class="btn btn-sm btn-outline-danger" id="pe-grabar"><i class="fas fa-circle me-1"></i>Grabar</button><label class="btn btn-sm btn-outline-secondary mb-0">Subir audio<input type="file" accept="audio/*" hidden id="pe-voz-archivo"></label>`) +
            `</div><p class="small text-muted">La escena dura por lo menos lo que dura la voz.</p>` +
            `<label class="form-label small mb-1">Notas para usted (salen en el PowerPoint)</label><textarea class="form-control form-control-sm mb-2" rows="3" data-esc="notas">${esc(s.notas)}</textarea>`;
        if (mundo()) h += `<div class="small fw-semibold mb-1">Ubicación en el ${c.estilo === 'lienzo' ? 'lienzo' : 'tablero'}</div><div class="row g-1 mb-1">` +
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

    // --- Ver cómo entra la escena -------------------------------------------------------------------------------
    $('#pe-ver-escena').addEventListener('click', () => {
        if (viendo) { viendo = false; return; }
        terminarEscritura();
        const s = JSON.parse(JSON.stringify(escena()));
        s.espera = 0.6;
        const prueba = Object.assign({}, c, {estilo: c.estilo === 'pizarra' ? 'pizarra' : 'diapositivas', escenas: [Object.assign(s, {x: 0, y: 0, escala: 1, giro: 0})]});
        const m = new MotorPresentacion(canvas, prueba, {urlImagen, duracionAudio: duraciones});
        m.imagenes = motor.imagenes; m.bocetos = motor.bocetos; m.bancoImg = motor.bancoImg; m.tintes = motor.tintes;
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
        for (const s of c.escenas) for (const el of s.elementos) if (el.tipo === 'icono') {
            const cv = document.createElement('canvas'), k = 2;
            cv.width = Math.max(2, Math.round(el.w * k)); cv.height = Math.max(2, Math.round(el.h * k));
            const x = cv.getContext('2d'); x.scale(k, k);
            motor.pintarIcono(x, s, el, 1);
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
        pantallaCompleta(si);
    });
    document.addEventListener('fullscreenchange', () => { if (!document.fullscreenElement && document.body.classList.contains('pe-pantalla-completa')) pantallaCompleta(false); });

    // --- Línea de tiempo de la escena ---------------------------------------------------------------------------
    // Cada elemento es una barra: dónde empieza y cuánto dura su animación. Se arrastra para moverla y el borde
    // derecho cambia la duración. Un clic en la regla muestra ese momento de la escena.
    const VERBOS = {dibujar: el => el.tipo === 'texto' ? 'escribe' : (el.tipo === 'imagen' ? 'dibuja y colorea' : 'dibuja'),
        trazo: () => 'contorno', contorno: () => 'contorno y color', revelar: () => 'pinta', mano: () => 'la trae', maquina: () => 'escribe',
        aparecer: () => 'aparece', deslizar: () => 'desliza', crecer: () => 'crece', girar: () => 'gira', ninguno: () => 'ya está'};
    const ICONOS_TIPO = {texto: 'fa-font', imagen: 'fa-image', icono: 'fa-shapes', forma: 'fa-square'};
    let arrastreLinea = null, cabezal = null;

    function motorEscena() {
        const s = JSON.parse(JSON.stringify(escena()));
        s.espera = 0.6;
        const prueba = Object.assign({}, c, {estilo: c.estilo === 'pizarra' ? 'pizarra' : 'diapositivas', pizarra_modo: 'paginas',
            escenas: [Object.assign(s, {x: 0, y: 0, escala: 1, giro: 0})]});
        const m = new MotorPresentacion(canvas, prueba, {urlImagen, duracionAudio: duraciones});
        m.imagenes = motor.imagenes; m.bocetos = motor.bocetos; m.manos = motor.manos; m.bancoImg = motor.bancoImg; m.tintes = motor.tintes;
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
        const nombre = e => e.texto ? esc(e.texto.split('\n')[0].slice(0, 22)) : (e.tipo === 'icono' ? esc((dibujoInfo(e.icono) || {}).t || 'Dibujo') : (e.tipo === 'imagen' ? 'Imagen' : 'Forma'));
        caja.innerHTML = `<div class="pe-linea-cab"><b><i class="fas fa-clock me-1"></i>Línea de tiempo</b><span class="text-muted">La escena se anima en <b>${seg(fin)}</b>. Arrastre una barra para moverla; su borde derecho cambia cuánto dura.</span></div>` +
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
        const pista = ev.target.closest('.pe-linea-pista');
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

    // --- Arranque -----------------------------------------------------------------------------------------------
    function visibles() {
        $$('.pe-solo-mundo').forEach(n => { n.style.display = mundo() ? '' : 'none'; });
        $$('.pe-solo-pizarra').forEach(n => { n.style.display = c.estilo === 'pizarra' ? '' : 'none'; });
    }
    function todo() { lista(); dibujar(); panel(); panelEscena(); panelTema(); visibles(); }
    if (!c.escenas.length) c.escenas.push({id: uid('s'), titulo: '', x: 0, y: 0, escala: 1, giro: 0, fondo: '', transicion: 'fundido', espera: 2, voz: null, notas: '', elementos: []});
    todo();
    motor.cargar().then(() => { dibujar(); miniaturas(); });
})();
