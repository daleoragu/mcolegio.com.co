/* Atajos del editor de materiales y la ventana «Comandos».
 *
 *  - Alt + número agrega un bloque debajo del marcado (Alt+1 texto, Alt+2 título…) y Alt + letra abre una
 *    herramienta (Alt+V vista previa…). Se usa la tecla física (e.code): sirve en teclado español y en Mac.
 *  - Ctrl + / (o «/» en un renglón vacío) abre «Comandos»: se escribe lo que se quiere y Enter.
 *  - Al pasar el ratón por un botón de la barra de la izquierda sale su nombre y su atajo; en el menú
 *    Insertar, el atajo va a la derecha de cada opción.
 *  No inventa acciones: cada comando «toca» el botón que ya existe en la página.
 */
(function () {
    'use strict';
    var $ = function (s, r) { return (r || document).querySelector(s); };
    var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
    var MAC = /Mac|iPhone|iPad/.test(navigator.platform || '');
    var ALT = MAC ? '⌥' : 'Alt', CTRL = MAC ? '⌘' : 'Ctrl';

    // [tecla física, texto del atajo, nombre, selector del botón que se toca, palabras para buscarlo]
    var TECLAS = [
        ['Digit1', ALT + '+1', 'Texto', '#mm-agregar [data-nuevo="texto"]', 'parrafo escribir'],
        ['Digit2', ALT + '+2', 'Título', '#mm-agregar [data-nuevo="titulo"]', 'encabezado'],
        ['Digit3', ALT + '+3', 'Sección', '#mm-agregar [data-nuevo="seccion"]', 'franja momento parte'],
        ['Digit4', ALT + '+4', 'Imagen', '#mm-agregar [data-nuevo="imagen"]', 'foto subir'],
        ['Digit5', ALT + '+5', 'Pregunta', '#mm-agregar [data-nuevo="pregunta"]', 'seleccion multiple opcion'],
        ['Digit6', ALT + '+6', 'Tabla', '#mm-agregar [data-nuevo="tabla"]', 'cuadro filas columnas'],
        ['Digit7', ALT + '+7', 'Recuadro', '#mm-agregar [data-nuevo="recuadro"]', 'nota recuerda reto vocabulario'],
        ['Digit8', ALT + '+8', 'Líneas para escribir', '#mm-agregar [data-nuevo="lineas"]', 'renglones'],
        ['Digit9', ALT + '+9', 'Mi personaje', '#mm-agregar [data-nuevo="personaje"]', 'avatar muneco globo caricatura'],
        ['Digit0', ALT + '+0', 'Gráfica', '#mm-agregar [data-nuevo="grafica"]', 'funcion figura plano'],
        ['KeyD', ALT + '+D', 'Dibujo a mano alzada', '#mm-agregar [data-nuevo="dibujo"]', 'lapiz pintar'],
        ['KeyN', ALT + '+N', 'Nueva página', '#mm-agregar [data-nuevo="salto"]', 'salto hoja'],
        ['KeyP', ALT + '+P', 'Plantillas', '#mm-plantillas-btn', 'cambiar guia formato'],
        ['KeyV', ALT + '+V', 'Vista previa e impresión', '#mm-ver', 'imprimir pdf colorear copias'],
        ['KeyI', ALT + '+I', 'Asistente IA', '#mm-ia-abrir', 'inteligencia artificial rubrica'],
        ['KeyB', ALT + '+B', 'Ocultar o mostrar la barra', '#mm-barra-ocultar', 'herramientas espacio']
    ];
    // Sin atajo propio: se llegan por «Comandos»
    var OTROS = [
        ['Del banco de preguntas', '#mm-agregar [data-nuevo="banco"]', 'guardadas'],
        ['Hoja sobre un PDF o una imagen', '#mm-agregar [data-nuevo="hoja"]', 'ficha pdf campos'],
        ['Texto para varias preguntas', '#mm-agregar [data-nuevo="contexto"]', 'contexto lectura saber'],
        ['Separador', '#mm-agregar [data-nuevo="separador"]', 'linea division'],
        ['Descargar en Word', '#mm-word', 'docx'],
        ['Deshacer', '#mm-deshacer', 'atras'],
        ['Rehacer', '#mm-rehacer', 'adelante']
    ];
    // Los que ya tienen su atajo de siempre (solo se muestran)
    var DE_SIEMPRE = [
        [CTRL + '+Z', 'Deshacer'], [CTRL + '+Y', 'Rehacer'], [CTRL + '+B', 'Negrilla'], [CTRL + '+I', 'Cursiva'],
        [CTRL + '+U', 'Subrayado'], [CTRL + '+E', 'Centrar'], [CTRL + '+L', 'Alinear a la izquierda'],
        [CTRL + '+R', 'Alinear a la derecha'], [CTRL + '+J', 'Justificar'], [CTRL + '+C', 'Copiar'], [CTRL + '+V', 'Pegar']
    ];

    function sinTildes(s) { return (s || '').toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, ''); }
    function disponible(sel) { var b = $(sel); return b && !b.disabled ? b : null; }
    function tocar(sel) { var b = disponible(sel); if (b) { b.click(); return true; } return false; }

    // Todos los comandos que hay en esta página (los tipos de pregunta salen del menú Insertar)
    function comandos() {
        var lista = [];
        TECLAS.forEach(function (t) { if (disponible(t[3])) lista.push({ nombre: t[2], atajo: t[1], sel: t[3], buscar: t[4], grupo: 'Agregar y herramientas' }); });
        OTROS.forEach(function (t) { if (disponible(t[1])) lista.push({ nombre: t[0], atajo: '', sel: t[1], buscar: t[2], grupo: 'Agregar y herramientas' }); });
        $$('[data-ins-pregunta]').forEach(function (b) {
            lista.push({ nombre: 'Pregunta: ' + b.textContent.trim(), atajo: '', sel: '[data-ins-pregunta="' + b.getAttribute('data-ins-pregunta') + '"]', buscar: 'pregunta actividad', grupo: 'Preguntas y actividades' });
        });
        return lista;
    }

    // -------------------------------------------------------------- Ventana «Comandos»
    var caja, entrada, listaEl, filas = [], elegido = 0, volverA = null;
    function crear() {
        caja = document.createElement('div');
        caja.className = 'mm-cmd'; caja.hidden = true;
        caja.setAttribute('role', 'dialog'); caja.setAttribute('aria-label', 'Comandos');
        caja.innerHTML = '<div class="mm-cmd-caja"><div class="mm-cmd-arriba"><i class="fas fa-keyboard"></i>' +
            '<input type="text" class="mm-cmd-entrada" placeholder="¿Qué quiere agregar o hacer? (ej.: imagen, tabla, vista previa)" aria-label="Buscar un comando" autocomplete="off">' +
            '<kbd>Esc</kbd></div><div class="mm-cmd-lista" role="listbox"></div>' +
            '<div class="mm-cmd-pie">↑ ↓ para escoger · Enter para usarlo · Abra esta ventana con <kbd>' + CTRL + '+/</kbd> o escribiendo <kbd>/</kbd> en un renglón vacío</div></div>';
        document.body.appendChild(caja);
        entrada = $('.mm-cmd-entrada', caja); listaEl = $('.mm-cmd-lista', caja);
        entrada.addEventListener('input', function () { elegido = 0; pintarLista(); });
        entrada.addEventListener('keydown', function (e) {
            if (e.key === 'ArrowDown') { e.preventDefault(); mover(1); }
            else if (e.key === 'ArrowUp') { e.preventDefault(); mover(-1); }
            else if (e.key === 'Enter') { e.preventDefault(); usar(filas[elegido]); }
            else if (e.key === 'Escape') { e.preventDefault(); cerrar(true); }
        });
        caja.addEventListener('mousedown', function (e) { if (e.target === caja) cerrar(true); });
    }
    function mover(d) {
        if (!filas.length) return;
        elegido = (elegido + d + filas.length) % filas.length;
        $$('.mm-cmd-fila', listaEl).forEach(function (f, i) { f.classList.toggle('on', i === elegido); f.setAttribute('aria-selected', i === elegido ? 'true' : 'false'); if (i === elegido) f.scrollIntoView({ block: 'nearest' }); });
    }
    function pintarLista() {
        var q = sinTildes(entrada.value.trim());
        filas = comandos().filter(function (c) { return !q || q.split(/\s+/).every(function (p) { return sinTildes(c.nombre + ' ' + c.buscar).indexOf(p) >= 0; }); });
        listaEl.innerHTML = '';
        var grupo = null;
        filas.forEach(function (c, i) {
            if (c.grupo !== grupo) { grupo = c.grupo; var g = document.createElement('div'); g.className = 'mm-cmd-grupo'; g.textContent = grupo; listaEl.appendChild(g); }
            var f = document.createElement('button');
            f.type = 'button'; f.className = 'mm-cmd-fila' + (i === elegido ? ' on' : ''); f.setAttribute('role', 'option');
            var n = document.createElement('span'); n.textContent = c.nombre; f.appendChild(n);
            if (c.atajo) { var k = document.createElement('kbd'); k.textContent = c.atajo; f.appendChild(k); }
            f.addEventListener('mousedown', function (e) { e.preventDefault(); });
            f.addEventListener('click', function () { usar(c); });
            listaEl.appendChild(f);
        });
        if (!filas.length) listaEl.innerHTML = '<div class="mm-cmd-nada">No hay un comando con ese nombre.</div>';
        if (!q) {
            var t = document.createElement('div'); t.className = 'mm-cmd-grupo'; t.textContent = 'Atajos de siempre al escribir';
            listaEl.appendChild(t);
            var d = document.createElement('div'); d.className = 'mm-cmd-siempre';
            DE_SIEMPRE.forEach(function (a) { var s = document.createElement('span'); s.innerHTML = '<kbd></kbd> '; s.firstChild.textContent = a[0]; s.appendChild(document.createTextNode(a[1])); d.appendChild(s); });
            listaEl.appendChild(d);
        }
    }
    function abrir() {
        if (!caja) crear();
        volverA = document.activeElement;
        entrada.value = ''; elegido = 0; pintarLista();
        caja.hidden = false; entrada.focus();
    }
    function cerrar(devolver) {
        if (!caja || caja.hidden) return;
        caja.hidden = true;
        if (devolver && volverA && volverA.focus) volverA.focus();
    }
    function usar(c) {
        if (!c) return;
        cerrar(true);
        setTimeout(function () { tocar(c.sel); }, 0);
    }
    window.MMAtajos = { abrir: abrir, cerrar: cerrar };

    // -------------------------------------------------------------- Teclado
    document.addEventListener('keydown', function (e) {
        if (caja && !caja.hidden) return;
        if (document.querySelector('.modal.show')) return;   // con una ventana abierta, sus propias teclas
        if ((e.ctrlKey || e.metaKey) && !e.altKey && (e.key === '/' || e.code === 'Slash' || e.code === 'NumpadDivide')) {
            e.preventDefault(); abrir(); return;
        }
        // «/» al empezar un renglón vacío: como en otros editores
        if (e.key === '/' && !e.ctrlKey && !e.metaKey && !e.altKey) {
            var ed = e.target.closest && e.target.closest('.mm-edit');
            if (ed && ed.isContentEditable && !ed.textContent.trim()) { e.preventDefault(); abrir(); }
            return;
        }
        if (!e.altKey || e.ctrlKey || e.metaKey || e.shiftKey) return;
        var t = TECLAS.filter(function (x) { return x[0] === e.code; })[0];
        if (t && disponible(t[3])) { e.preventDefault(); tocar(t[3]); }
    });

    // -------------------------------------------------------------- Mostrar los atajos
    function atajoDe(sel) { var t = TECLAS.filter(function (x) { return x[3] === sel; })[0]; return t ? t[1] : ''; }
    function iniciar() {
        // Barra de la izquierda: al pasar el ratón (o llegar con Tab), el nombre y el atajo
        var tip = document.createElement('div');
        tip.className = 'mm-atajo-tip'; tip.hidden = true; tip.setAttribute('role', 'tooltip'); tip.id = 'mm-atajo-tip';
        document.body.appendChild(tip);
        $$('#mm-agregar [data-nuevo]').forEach(function (b) {
            var sel = '#mm-agregar [data-nuevo="' + b.getAttribute('data-nuevo') + '"]', atajo = atajoDe(sel), nombre = b.textContent.trim();
            b.setAttribute('aria-label', nombre + (atajo ? ' (' + atajo + ')' : ''));
            b.removeAttribute('title');
            function ver() {
                tip.innerHTML = ''; var n = document.createElement('b'); n.textContent = nombre; tip.appendChild(n);
                if (atajo) { var k = document.createElement('kbd'); k.textContent = atajo; tip.appendChild(k); }
                var r = b.getBoundingClientRect();
                tip.style.top = (r.top + r.height / 2) + 'px'; tip.style.left = (r.right + 10) + 'px'; tip.hidden = false;
            }
            b.addEventListener('mouseenter', ver); b.addEventListener('focus', ver);
            b.addEventListener('mouseleave', function () { tip.hidden = true; }); b.addEventListener('blur', function () { tip.hidden = true; });
        });
        // Menú Insertar: el atajo a la derecha
        $$('[data-ins]').forEach(function (b) {
            var atajo = atajoDe('#mm-agregar [data-nuevo="' + b.getAttribute('data-ins') + '"]');
            if (atajo && !b.querySelector('kbd')) { var k = document.createElement('kbd'); k.className = 'mm-ins-kbd'; k.textContent = atajo; b.appendChild(k); }
        });
        // Botones de la barra de arriba: el atajo en su ayuda
        TECLAS.forEach(function (t) {
            if (t[3].indexOf('#mm-agregar') === 0) return;
            var b = $(t[3]); if (!b) return;
            var tt = b.getAttribute('title') || t[2];
            if (tt.indexOf(t[1]) < 0) b.setAttribute('title', tt + ' (' + t[1] + ')');
        });
        var btn = $('#mm-comandos');
        if (btn) btn.addEventListener('click', abrir);
    }
    if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar); else iniciar();
})();
