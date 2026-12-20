/* Mis materiales · editor por bloques.
 * El documento vive en `datos` ({bloques, opciones}); cada cambio se guarda solo al servidor.
 * Las imágenes se pegan (Ctrl+V), se arrastran o se suben: van a la nube de la plataforma.
 */
(function () {
    'use strict';
    var CFG = window.MM;
    var datos = JSON.parse(document.getElementById('mm-contenido').textContent || '{}');
    var IMAGENES = JSON.parse(document.getElementById('mm-imagenes').textContent || '{}');
    var GRAFICAS = JSON.parse((document.getElementById('mm-graficas') || {}).textContent || '{}');
    var RECORTES = JSON.parse((document.getElementById('mm-recortes') || {}).textContent || '{}');
    var DIBUJOS = JSON.parse((document.getElementById('mm-dibujos') || {}).textContent || '{}');
    var PERSONAJES = JSON.parse((document.getElementById('mm-personajes') || {}).textContent || '{}');
    var MAPAS = JSON.parse((document.getElementById('mm-mapas') || {}).textContent || '{}');
    var NUBE = JSON.parse(document.getElementById('mm-nube-config').textContent || '{}');
    datos.bloques = datos.bloques || [];
    datos.opciones = Object.assign({ columnas: 1, letra: 11, modo: 'normal', nombre_estudiante: true, datos: true }, datos.opciones || {});

    var $ = function (s, r) { return (r || document).querySelector(s); };
    var EQ = window.MMEq || { aVista: function () {}, aTexto: function (e, plano) { return plano ? e.textContent : e.innerHTML; },
                              vista: function (t) { var d = document.createElement('div'); d.textContent = t; return d; } };
    var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
    var caja = $('#mm-bloques');
    var activo = null;            // id del bloque marcado: lo nuevo se agrega debajo
    var ESTILOS = { recuerda: 'Recuerda', reto: 'Reto', vocabulario: 'Vocabulario', nota: 'Nota' };
    var MODOS = JSON.parse(document.getElementById('mm-modos').textContent || '{}');

    function cambiarModo(b, modo) {
        b.modo = modo;
        if ((modo === 'unica' || modo === 'varias') && !(b.opciones && b.opciones.length)) b.opciones = ['', '', '', ''];
        if (modo === 'varias' && !b.correctas) b.correctas = [];
        if (modo === 'completar' && !b.texto) b.texto = '';
        if (modo === 'corta' && !b.aceptadas) b.aceptadas = [];
        if (modo === 'emparejar' && !b.pares) b.pares = [['', ''], ['', ''], ['', '']];
        if (modo === 'ordenar' && !b.elementos) b.elementos = ['', '', ''];
        if (modo === 'clasificar' && !b.grupos) b.grupos = [{ nombre: '', elementos: [] }, { nombre: '', elementos: [] }];
        if (modo === 'abierta' && !b.lineas) b.lineas = 3;
        if (modo === 'senalar') { b.zonas = b.zonas || []; b.ancho = b.ancho || 70; }
        if (modo === 'archivo' && !b.archivo) b.archivo = 'foto';
        if (modo === 'sopa' && !b.palabras) b.palabras = [];
        if (modo === 'crucigrama' && !b.pares) b.pares = [];
    }

    // Dibujar rectángulos encima de una imagen (zonas de «señalar» y campos de la hoja). Todo en %.
    function lienzoCajas(urlImagen, ancho, alDibujar) {
        var lienzo = el('div', { class: 'mm-lienzo', style: 'width:' + (ancho || 100) + '%' });
        var img = el('img', { src: urlImagen, alt: 'Imagen', draggable: 'false' });
        lienzo.appendChild(img);
        var inicio = null, temporal = null;
        function pct(ev) {
            var r = lienzo.getBoundingClientRect();
            return { x: Math.max(0, Math.min(100, (ev.clientX - r.left) * 100 / r.width)),
                     y: Math.max(0, Math.min(100, (ev.clientY - r.top) * 100 / r.height)) };
        }
        lienzo.addEventListener('pointerdown', function (ev) {
            if (ev.target !== img && ev.target !== lienzo) return;
            ev.preventDefault();
            inicio = pct(ev);
            temporal = el('div', { class: 'mm-caja temporal' });
            lienzo.appendChild(temporal);
            lienzo.setPointerCapture(ev.pointerId);
        });
        lienzo.addEventListener('pointermove', function (ev) {
            if (!inicio) return;
            var p = pct(ev);
            var c = { x: Math.min(inicio.x, p.x), y: Math.min(inicio.y, p.y), w: Math.abs(p.x - inicio.x), h: Math.abs(p.y - inicio.y) };
            posicionar(temporal, c);
        });
        lienzo.addEventListener('pointerup', function (ev) {
            if (!inicio) return;
            var p = pct(ev);
            var c = { x: Math.min(inicio.x, p.x), y: Math.min(inicio.y, p.y), w: Math.abs(p.x - inicio.x), h: Math.abs(p.y - inicio.y) };
            inicio = null;
            if (temporal) temporal.remove();
            temporal = null;
            if (c.w >= 1 && c.h >= 0.8) {
                ['x', 'y', 'w', 'h'].forEach(function (k) { c[k] = Math.round(c[k] * 10) / 10; });
                alDibujar(c);
            }
        });
        return lienzo;
    }
    function posicionar(nodo, c) {
        nodo.style.left = c.x + '%'; nodo.style.top = c.y + '%'; nodo.style.width = c.w + '%'; nodo.style.height = c.h + '%';
        return nodo;
    }
    var TIPOS_CAMPO = { texto: 'Escribir', marca: 'Casilla', lista: 'Lista' };
    var campoNuevo = 'texto';     // qué se dibuja en la hoja
    var campoMarcado = {};        // por hoja: el campo que se está editando

    function listaTexto(valores, ayuda, alCambiar, filas) {
        var t = el('textarea', { class: 'form-control form-control-sm', rows: String(filas || 4), placeholder: ayuda });
        t.value = (valores || []).join('\n');
        t.addEventListener('input', function () { alCambiar(t.value.split('\n').map(function (x) { return x.trim(); }).filter(Boolean)); cambio(); });
        return t;
    }

    // Lo que va debajo del enunciado según el tipo de pregunta
    var CUERPO = {
        unica: function (b) { return opcionesUI(b, false); },
        varias: function (b) { return opcionesUI(b, true); },
        vf: function (b) {
            var s2 = el('select', { class: 'form-select form-select-sm', style: 'width:auto' }, [
                el('option', { value: 'v', text: 'Es verdadera' }), el('option', { value: 'f', text: 'Es falsa' })]);
            s2.value = b.valor ? 'v' : 'f';
            s2.addEventListener('change', function () { b.valor = s2.value === 'v'; cambio(); });
            return el('div', { class: 'd-flex gap-2 align-items-center small' }, [el('span', { text: 'La afirmación' }), s2]);
        },
        completar: function (b) {
            var t = el('textarea', { class: 'form-control form-control-sm', rows: '3',
                placeholder: 'La capital de Colombia es [[Bogotá]] y el río más largo es el [[Magdalena|río Magdalena]].' });
            t.value = b.texto || '';
            t.addEventListener('input', function () { b.texto = t.value; cambio(); });
            var m = el('input', { type: 'checkbox', class: 'form-check-input', id: 'may-' + b.id });
            m.checked = !!b.mayusculas;
            m.addEventListener('change', function () { b.mayusculas = m.checked; cambio(); });
            return el('div', {}, [t, el('div', { class: 'small text-muted mt-1' }, [
                el('span', { html: 'Ponga cada espacio entre dobles corchetes: <b>[[respuesta]]</b>. Si vale de varias formas: <b>[[forma 1|forma 2]]</b>. ' }),
                el('span', { class: 'form-check d-inline-block ms-1' }, [m, el('label', { class: 'form-check-label', for: 'may-' + b.id, text: 'Exigir tildes y mayúsculas' })])])]);
        },
        numerica: function (b) {
            return el('div', { class: 'd-flex flex-wrap gap-2 align-items-center small' }, [
                el('span', { text: 'Respuesta' }), campo(b.respuesta, '3,5', function (v) { b.respuesta = v; }, 'form-control form-control-sm w-auto'),
                el('span', { text: 'Margen ±' }), campo(b.tolerancia, '0', function (v) { b.tolerancia = v; }, 'form-control form-control-sm w-auto'),
                el('span', { text: 'Unidad' }), campo(b.unidad, 'cm', function (v) { b.unidad = v; }, 'form-control form-control-sm w-auto')]);
        },
        corta: function (b) {
            return el('div', { class: 'small' }, [el('div', { class: 'text-muted', text: 'Respuestas que se aceptan (una por línea). Si el estudiante escribe otra cosa, usted la revisa.' }),
                listaTexto(b.aceptadas, 'fotosíntesis', function (v) { b.aceptadas = v; }, 2)]);
        },
        abierta: function (b) {
            var n = el('input', { type: 'number', min: '1', max: '20', class: 'form-control form-control-sm', style: 'width:70px' });
            n.value = b.lineas || 3;
            n.addEventListener('input', function () { b.lineas = Math.max(1, Math.min(20, +n.value || 3)); cambio(); });
            return el('div', { class: 'd-flex gap-2 align-items-center small text-muted' }, [el('span', { text: 'Líneas para responder' }), n,
                el('span', { text: '· la califica usted' })]);
        },
        emparejar: function (b) {
            var caja3 = el('div', { class: 'small' }, [el('div', { class: 'text-muted', text: 'Escriba cada pareja; al estudiante le salen en desorden.' })]);
            b.pares.forEach(function (par, i) {
                caja3.appendChild(el('div', { class: 'd-flex gap-1 my-1' }, [
                    campo(par[0], 'Concepto', function (v) { b.pares[i][0] = v; }),
                    el('span', { class: 'align-self-center', text: '↔' }),
                    campo(par[1], 'Su pareja', function (v) { b.pares[i][1] = v; }),
                    el('button', { type: 'button', class: 'btn btn-sm btn-link text-danger', html: '&times;', title: 'Quitar',
                        onclick: function () { b.pares.splice(i, 1); cambio(); pintar(); } })]));
            });
            if (b.pares.length < 12) caja3.appendChild(el('button', { type: 'button', class: 'btn btn-sm btn-link', text: '+ pareja',
                onclick: function () { b.pares.push(['', '']); cambio(); pintar(); } }));
            return caja3;
        },
        ordenar: function (b) {
            return el('div', { class: 'small' }, [el('div', { class: 'text-muted', text: 'Escriba los pasos en el orden correcto, uno por línea; al estudiante le salen en desorden.' }),
                listaTexto(b.elementos, 'Lava los mangos\nCorta la pulpa\nLicúa', function (v) { b.elementos = v; }, 4)]);
        },
        clasificar: function (b) {
            var caja3 = el('div', { class: 'small' }, [el('div', { class: 'text-muted', text: 'Cada grupo con sus elementos separados por comas.' })]);
            b.grupos.forEach(function (g, i) {
                var elems = el('input', { type: 'text', class: 'form-control form-control-sm', placeholder: 'perro, gato, vaca' });
                elems.value = (g.elementos || []).join(', ');
                elems.addEventListener('input', function () { g.elementos = elems.value.split(',').map(function (x) { return x.trim(); }).filter(Boolean); cambio(); });
                caja3.appendChild(el('div', { class: 'd-flex gap-1 my-1' }, [
                    campo(g.nombre, 'Grupo', function (v) { g.nombre = v; }, 'form-control form-control-sm w-25'), elems,
                    el('button', { type: 'button', class: 'btn btn-sm btn-link text-danger', html: '&times;', title: 'Quitar grupo',
                        onclick: function () { b.grupos.splice(i, 1); cambio(); pintar(); } })]));
            });
            if (b.grupos.length < 6) caja3.appendChild(el('button', { type: 'button', class: 'btn btn-sm btn-link', text: '+ grupo',
                onclick: function () { b.grupos.push({ nombre: '', elementos: [] }); cambio(); pintar(); } }));
            return caja3;
        },
        senalar: function (b) {
            b.zonas = b.zonas || [];
            if (!b.imagen || !IMAGENES[b.imagen]) {
                return el('div', { class: 'small text-muted' }, [el('span', { text: 'Suba o pegue la imagen (un mapa, un dibujo, una gráfica) y después encierre los lugares correctos. ' }),
                    el('button', { type: 'button', class: 'btn btn-sm btn-outline-primary', text: 'Subir la imagen',
                        onclick: function () { activo = b.id; destinoImagen = b; $('#mm-archivo').click(); } })]);
            }
            var lienzo = lienzoCajas(IMAGENES[b.imagen], b.ancho || 70, function (c) {
                if (b.zonas.length >= 12) { estado('Máximo 12 lugares por imagen', true); return; }
                b.zonas.push(c); cambio(); pintar();
            });
            b.zonas.forEach(function (z, i) {
                var caja = posicionar(el('div', { class: 'mm-caja zona' }), z);
                caja.appendChild(el('button', { type: 'button', class: 'mm-quitar', title: 'Quitar', html: '&times;',
                    onclick: function (ev) { ev.stopPropagation(); b.zonas.splice(i, 1); cambio(); pintar(); } }));
                lienzo.appendChild(caja);
            });
            var rango = el('input', { type: 'range', min: '20', max: '100', step: '5', class: 'form-range', style: 'max-width:180px' });
            rango.value = b.ancho || 70;
            rango.addEventListener('input', function () { b.ancho = +rango.value; lienzo.style.width = b.ancho + '%'; cambio(); });
            return el('div', { class: 'small' }, [
                el('div', { class: 'text-muted mb-1', text: 'Arrastre sobre la imagen para encerrar cada lugar correcto (' + b.zonas.length + ' de 12). El estudiante toca la imagen; cada lugar acertado suma y cada toque por fuera resta.' }),
                lienzo,
                el('div', { class: 'd-flex gap-2 align-items-center justify-content-center mt-1 text-muted' }, [el('span', { text: 'Tamaño' }), rango,
                    el('button', { type: 'button', class: 'btn btn-sm btn-link py-0', text: 'Cambiar imagen',
                        onclick: function () { activo = b.id; destinoImagen = b; $('#mm-archivo').click(); } })])]);
        },
        archivo: function (b) {
            var s2 = el('select', { class: 'form-select form-select-sm', style: 'width:auto' }, [
                el('option', { value: 'foto', text: 'Una foto (del cuaderno, una maqueta, un dibujo)' }),
                el('option', { value: 'audio', text: 'Un audio (lectura en voz alta, pronunciación)' }),
                el('option', { value: 'cualquiera', text: 'Foto o audio' })]);
            s2.value = b.archivo || 'foto';
            s2.addEventListener('change', function () { b.archivo = s2.value; cambio(); });
            return el('div', { class: 'd-flex flex-wrap gap-2 align-items-center small' }, [el('span', { class: 'text-muted', text: 'El estudiante manda' }), s2,
                el('span', { class: 'text-muted', text: '· en el aula; usted la califica' })]);
        },
        hoja: function (b) { return hojaUI(b); },
        sopa: function (b) {
            var dif = el('input', { type: 'checkbox', class: 'form-check-input', id: 'dif-' + b.id });
            dif.checked = !!b.dificil;
            dif.addEventListener('change', function () { b.dificil = dif.checked; cambio(); });
            return el('div', { class: 'small' }, [el('div', { class: 'text-muted', text: 'Una palabra por línea (de 2 a 15 letras, máximo 15 palabras). La cuadrícula la arma la plataforma; véala en la vista previa.' }),
                listaTexto(b.palabras, 'FRACCION\nNUMERADOR\nDENOMINADOR', function (v) { b.palabras = v; }, 5),
                el('span', { class: 'form-check d-inline-block mt-1' }, [dif, el('label', { class: 'form-check-label', for: 'dif-' + b.id, text: 'Nivel alto: palabras también al revés' })])]);
        },
        crucigrama: function (b) {
            return el('div', { class: 'small' }, [el('div', { class: 'text-muted', text: 'Una palabra por línea con su pista: «palabra: pista». La plataforma cruza las palabras; las que no crucen se avisan arriba al guardar.' }),
                listaTexto((b.pares || []).map(function (x) { return x[0] + ': ' + x[1]; }), 'rio: Corriente de agua\nmontaña: Gran elevación del terreno', function (v) {
                    b.pares = v.map(function (linea) { var k = linea.indexOf(':'); return k < 0 ? [linea.trim(), ''] : [linea.slice(0, k).trim(), linea.slice(k + 1).trim()]; });
                }, 6)]);
        }
    };

    function hojaUI(b) {
        b.campos = b.campos || [];
        if (!b.imagen || !IMAGENES[b.imagen]) return el('div', { class: 'small text-danger', text: 'Esta hoja perdió su imagen. Bórrela y súbala otra vez.' });
        var marcado = campoMarcado[b.id];
        var barra = el('div', { class: 'd-flex flex-wrap gap-1 align-items-center small mb-1' }, [el('span', { class: 'text-muted', text: 'Dibujar:' })]);
        Object.keys(TIPOS_CAMPO).forEach(function (k) {
            barra.appendChild(el('button', { type: 'button', class: 'btn btn-sm ' + (campoNuevo === k ? 'btn-primary' : 'btn-outline-primary'),
                html: { texto: '<i class="fas fa-i-cursor me-1"></i>', marca: '<i class="far fa-square-check me-1"></i>', lista: '<i class="fas fa-list me-1"></i>' }[k] + TIPOS_CAMPO[k],
                onclick: function () { campoNuevo = k; pintar(); } }));
        });
        var total = b.campos.reduce(function (t, c) { return t + (c.tipo !== 'marca' || c.correcta ? (+c.puntos || 0) : 0); }, 0);
        barra.appendChild(el('span', { class: 'ms-auto text-muted', text: b.campos.length + ' campo(s) · ' + total + ' punto(s)' }));
        var lienzo = lienzoCajas(IMAGENES[b.imagen], 100, function (c) {
            if (b.campos.length >= 80) { estado('Máximo 80 campos por página', true); return; }
            c.id = id().slice(0, 6); c.tipo = campoNuevo; c.puntos = 1;
            if (c.tipo === 'texto') c.correcta = '';
            if (c.tipo === 'marca') c.correcta = true;
            if (c.tipo === 'lista') { c.opciones = []; c.correcta = null; }
            b.campos.push(c); campoMarcado[b.id] = c.id; cambio(); pintar();
            var p = caja.querySelector('[data-id="' + b.id + '"] .mm-prop input');
            if (p) p.focus();
        });
        lienzo.classList.add('hoja');
        b.campos.forEach(function (c, i) {
            var nodo = posicionar(el('div', { class: 'mm-caja campo ' + c.tipo + (marcado === c.id ? ' marcado' : ''), title: TIPOS_CAMPO[c.tipo] }), c);
            nodo.appendChild(el('span', { class: 'mm-etq', text: c.tipo === 'marca' ? (c.correcta ? '✔' : '✗') : (c.tipo === 'lista' ? '▾ ' : '') + (c.tipo === 'texto' ? (c.correcta || '¿?') : (c.opciones && c.correcta != null ? c.opciones[c.correcta] : '¿?')) }));
            nodo.addEventListener('pointerdown', function (ev) {
                ev.stopPropagation(); campoMarcado[b.id] = c.id; activo = b.id; pintar();
                var f = caja.querySelector('[data-id="' + b.id + '"] .mm-prop'); if (f) f.focus({ preventScroll: true });
            });
            lienzo.appendChild(nodo);
        });
        var hijos = [barra, lienzo];
        var c = b.campos.filter(function (x) { return x.id === marcado; })[0];
        if (c) hijos.push(propiedadesCampo(b, c));
        else hijos.push(el('div', { class: 'small text-muted mt-1', text: 'Arrastre sobre la página para poner un campo; toque un campo para escribir su respuesta.' }));
        return el('div', {}, hijos);
    }

    function propiedadesCampo(b, c) {
        var fila = el('div', { class: 'mm-prop d-flex flex-wrap gap-2 align-items-center small mt-1' }, [el('b', { text: TIPOS_CAMPO[c.tipo] + ':' })]);
        if (c.tipo === 'texto') {
            fila.appendChild(campo(c.correcta, 'Respuesta (varias formas: forma 1|forma 2)', function (v) { c.correcta = v; }, 'form-control form-control-sm w-auto flex-grow-1'));
        } else if (c.tipo === 'marca') {
            var s2 = el('select', { class: 'form-select form-select-sm w-auto' }, [el('option', { value: '1', text: 'Va marcada' }), el('option', { value: '0', text: 'No va marcada (si la marca, resta)' })]);
            s2.value = c.correcta ? '1' : '0';
            s2.addEventListener('change', function () { c.correcta = s2.value === '1'; cambio(); pintar(); });
            fila.appendChild(s2);
        } else {
            var ops = campo((c.opciones || []).join(' | '), 'Opciones separadas por | (ej.: is | are | am)', function (v) {
                c.opciones = v.split('|').map(function (x) { return x.trim(); }).filter(Boolean).slice(0, 8);
                if (c.correcta != null && c.correcta >= c.opciones.length) c.correcta = null;
            }, 'form-control form-control-sm w-auto flex-grow-1');
            ops.addEventListener('change', function () { pintar(); });
            fila.appendChild(ops);
            var corr = el('select', { class: 'form-select form-select-sm w-auto', title: 'La correcta' }, [el('option', { value: '', text: 'Correcta…' })]);
            (c.opciones || []).forEach(function (o, k) { corr.appendChild(el('option', { value: String(k), text: o })); });
            corr.value = c.correcta == null ? '' : String(c.correcta);
            corr.addEventListener('change', function () { c.correcta = corr.value === '' ? null : +corr.value; cambio(); pintar(); });
            fila.appendChild(corr);
        }
        var pts = el('input', { type: 'number', min: '0', max: '20', class: 'form-control form-control-sm', style: 'width:64px', title: 'Puntos' });
        pts.value = c.puntos == null ? 1 : c.puntos;
        pts.addEventListener('input', function () { c.puntos = Math.max(0, Math.min(20, +pts.value || 0)); cambio(); });
        fila.appendChild(el('span', { class: 'text-muted', text: 'Puntos' }));
        fila.appendChild(pts);
        fila.appendChild(el('button', { type: 'button', class: 'btn btn-sm btn-outline-secondary', title: 'Copiar al lado', html: '<i class="far fa-copy"></i>',
            onclick: function () {
                var n = JSON.parse(JSON.stringify(c)); n.id = id().slice(0, 6);
                n.y = Math.min(100 - n.h, n.y + n.h + 0.5);
                b.campos.push(n); campoMarcado[b.id] = n.id; cambio(); pintar();
            } }));
        fila.appendChild(el('button', { type: 'button', class: 'btn btn-sm btn-outline-danger', title: 'Quitar campo', html: '<i class="far fa-trash-can"></i>',
            onclick: function () { b.campos = b.campos.filter(function (x) { return x !== c; }); campoMarcado[b.id] = null; cambio(); pintar(); } }));
        // Mover y ajustar con las flechas (Shift = cambiar tamaño)
        fila.appendChild(el('span', { class: 'text-muted', text: 'Flechas: mover · Shift+flechas: tamaño' }));
        fila.addEventListener('keydown', function (ev) {
            var d = { ArrowLeft: [-0.3, 0], ArrowRight: [0.3, 0], ArrowUp: [0, -0.3], ArrowDown: [0, 0.3] }[ev.key];
            if (!d || (ev.target.tagName === 'INPUT' && ev.target.type === 'text' && !ev.altKey)) return;
            ev.preventDefault();
            if (ev.shiftKey) { c.w = Math.max(1, Math.min(100 - c.x, c.w + d[0])); c.h = Math.max(0.8, Math.min(100 - c.y, c.h + d[1])); }
            else { c.x = Math.max(0, Math.min(100 - c.w, c.x + d[0])); c.y = Math.max(0, Math.min(100 - c.h, c.y + d[1])); }
            ['x', 'y', 'w', 'h'].forEach(function (k) { c[k] = Math.round(c[k] * 10) / 10; });
            var nodo = caja.querySelector('[data-id="' + b.id + '"] .mm-caja.marcado');
            if (nodo) posicionar(nodo, c);
            cambio();
        });
        fila.setAttribute('tabindex', '0');
        return fila;
    }

    // Cómo se reparten las opciones en la hoja: 0 = automático, 1 a 4 columnas, 9 = todas en una fila
    var COLS_OP = [[0, 'Automático'], [1, 'Una debajo de otra'], [2, '2 columnas'], [3, '3 columnas'], [4, '4 columnas'], [9, 'Todas en una fila']];
    function colsOp(b) { var c = +b.columnas_op || 0; return c === 9 ? Math.max(1, (b.opciones || []).length) : c; }
    function opcionesUI(b, varias) {
        var caja3 = el('div');
        var rejilla = el('div', { class: 'mm-ops-rejilla' });
        function ponerRejilla() {
            var n = colsOp(b);
            rejilla.style.gridTemplateColumns = n > 1 ? 'repeat(' + n + ', minmax(0, 1fr))' : '';
            rejilla.classList.toggle('en-columnas', n > 1);
        }
        ponerRejilla();
        caja3.appendChild(rejilla);
        var letras = 'ABCDEF';
        b.opciones = b.opciones || [];
        if (varias) b.correctas = b.correctas || [];
        b.opciones.forEach(function (op, i) {
            var marca = el('input', { type: varias ? 'checkbox' : 'radio', name: 'c-' + b.id, title: 'Respuesta correcta', class: 'form-check-input mt-0' });
            marca.checked = varias ? b.correctas.indexOf(i) >= 0 : b.correcta === i;
            marca.addEventListener('change', function () {
                if (varias) {
                    b.correctas = b.correctas.filter(function (x) { return x !== i; });
                    if (marca.checked) b.correctas.push(i);
                } else b.correcta = i;
                cambio();
            });
            var vistaOp = el('div');
            function verOp(v) { vistaOp.innerHTML = ''; if ((v || '').indexOf('\\(') >= 0) vistaOp.appendChild(EQ.vista(v)); }
            verOp(op);
            var celdaOp = el('div', { class: 'mm-op-celda' });
            rejilla.appendChild(celdaOp);
            celdaOp.appendChild(el('div', { class: 'mm-op' }, [marca, el('b', { text: letras[i] + '.' }),
                campo(op, 'Opción ' + letras[i], function (v) { b.opciones[i] = v; verOp(v); }, ''),
                el('button', { type: 'button', class: 'btn btn-sm btn-link text-danger py-0', title: 'Quitar opción', html: '&times;',
                    onclick: function () {
                        b.opciones.splice(i, 1);
                        if (varias) b.correctas = b.correctas.filter(function (x) { return x !== i; }).map(function (x) { return x > i ? x - 1 : x; });
                        else if (b.correcta === i) b.correcta = null; else if (b.correcta > i) b.correcta--;
                        cambio(); pintar();
                    } })]));
            celdaOp.appendChild(vistaOp);
        });
        var selCols = el('select', { class: 'form-select form-select-sm mm-ops-cols', title: 'Cómo se reparten las opciones en la hoja', 'aria-label': 'Columnas de las opciones' });
        COLS_OP.forEach(function (c) { var o = el('option', { value: String(c[0]), text: c[1] }); if ((+b.columnas_op || 0) === c[0]) o.selected = true; selCols.appendChild(o); });
        selCols.addEventListener('change', function () { b.columnas_op = +selCols.value; ponerRejilla(); cambio(); });
        caja3.appendChild(el('div', { class: 'd-flex gap-2 small' }, [
            b.opciones.length < 6 ? el('button', { type: 'button', class: 'btn btn-sm btn-link py-0', text: '+ opción',
                onclick: function () { b.opciones.push(''); cambio(); pintar(); } }) : null,
            el('span', { class: 'text-muted align-self-center', text: varias ? 'marque todas las correctas' : 'marque la correcta' }),
            el('span', { class: 'ms-auto d-flex align-items-center gap-1' }, [el('i', { class: 'fas fa-table-columns text-muted', title: 'Columnas' }), selCols])]));
        return caja3;
    }

    function id() { return Math.random().toString(36).slice(2, 10); }
    function el(tag, attrs, hijos) {
        var e = document.createElement(tag);
        Object.keys(attrs || {}).forEach(function (k) {
            if (k === 'text') e.textContent = attrs[k];
            else if (k === 'html') e.innerHTML = attrs[k];
            else if (k.slice(0, 2) === 'on') e.addEventListener(k.slice(2), attrs[k]);
            else e.setAttribute(k, attrs[k]);
        });
        (hijos || []).forEach(function (h) { if (h) e.appendChild(h); });
        return e;
    }
    function estado(t, mal) { var s = $('#mm-estado'); s.textContent = t; s.style.color = mal ? '#b02a37' : ''; }

    // -------------------------------------------------------------------
    // Guardar solo
    // -------------------------------------------------------------------
    var temporizador = null, guardando = false, pendiente = false;
    function cambio() {
        if (CFG.soloVer || CFG.bloqueado) return;
        anotar();
        sucio = true;
        estado('Cambios sin guardar…');
        clearTimeout(temporizador);
        temporizador = setTimeout(guardar, 1200);
    }
    // Sin conexión: cada guardada deja primero una copia en este equipo; si el servidor no responde, la copia
    // espera y se sube sola al volver la conexión (también si se cierra y se vuelve a abrir el editor).
    var LLAVE_BORRADOR = 'mm-borrador:' + CFG.doc;
    function cuerpoActual() {
        return {
            titulo: $('#mm-titulo').value, area: $('#mm-area').value, asignatura: ($('#mm-asignatura') || {}).value || '', grado: $('#mm-grado').value,
            periodo: $('#mm-periodo').value, contenido: datos, version: CFG.version, tipo: tipoActual
        };
    }
    function borrador(valor) {
        try {
            if (valor === undefined) return JSON.parse(localStorage.getItem(LLAVE_BORRADOR) || 'null');
            if (valor === null) localStorage.removeItem(LLAVE_BORRADOR);
            else localStorage.setItem(LLAVE_BORRADOR, JSON.stringify(valor));
        } catch (e) { /* sin almacenamiento o lleno */ }
        return null;
    }
    var sinRed = false, sucio = false, LLAVE_COPIA = 'mm-copia:' + CFG.doc;
    // Al cerrar la pestaña con cambios aún sin enviar, quedan en el equipo
    window.addEventListener('pagehide', function () { if (sucio && !CFG.soloVer) borrador({ cuerpo: cuerpoActual(), t: Date.now() }); });
    // La última versión guardada, para abrir el editor sin conexión con lo más nuevo (la página guardada puede ser vieja)
    function copiaGuardada(cuerpo) {
        var texto = JSON.stringify({ cuerpo: cuerpo, t: Date.now() });
        try { localStorage.setItem(LLAVE_COPIA, texto); }
        catch (e) {      // lleno: se borran las copias de otros documentos y se intenta otra vez
            try { Object.keys(localStorage).forEach(function (k) { if (k.indexOf('mm-copia:') === 0) localStorage.removeItem(k); }); localStorage.setItem(LLAVE_COPIA, texto); } catch (e2) { /* nada */ }
        }
    }
    window.addEventListener('online', function () { if (sinRed || borrador()) { sinRed = false; guardar(); } });
    function guardar() {
        if (CFG.soloVer || CFG.bloqueado) return Promise.resolve();
        if (guardando) { pendiente = true; return Promise.resolve(); }
        guardando = true;
        estado('Guardando…');
        var cuerpo = cuerpoActual();
        borrador({ cuerpo: cuerpo, t: Date.now() });
        return fetch(CFG.guardar, {
            method: 'POST', credentials: 'same-origin',
            headers: { 'Content-Type': 'application/json', 'X-CSRFToken': CFG.csrf }, body: JSON.stringify(cuerpo)
        }).then(function (r) { return r.json(); }).then(function (j) {
            if (j.ok && j.version !== undefined) CFG.version = j.version;
            if (j.conflicto) {      // otro docente del equipo guardó primero: no se le pisa su trabajo
                CFG.bloqueado = true;
                window.dispatchEvent(new CustomEvent('mm-conflicto', { detail: j }));
            }
            if (j.ok || !j.conflicto) borrador(null);       // ya está en el servidor (o el servidor lo rechazó por otra razón)
            if (j.ok) { sucio = false; cuerpo.version = CFG.version; copiaGuardada(cuerpo); }
            if (j.clave) window.dispatchEvent(new CustomEvent('mm-clave', { detail: j.clave }));   // examen de PuntoExacto
            sinRed = false;
            estado(j.ok ? (j.aviso ? 'Todo guardado · ' + j.aviso : 'Todo guardado') : (j.error || 'No se pudo guardar'), !j.ok || !!j.aviso);
        }).catch(function () {
            sinRed = true;
            estado('📴 Sin conexión: los cambios quedan guardados en este equipo y se suben solos al volver', true);
        })
            .then(function () {
                guardando = false;
                if (pendiente) { pendiente = false; setTimeout(guardar, 800); }
                else if (sinRed) setTimeout(function () { if (sinRed && !guardando) guardar(); }, navigator.onLine === false ? 20000 : 8000);
            });
    }
    ['#mm-titulo', '#mm-area', '#mm-asignatura', '#mm-grado', '#mm-periodo'].forEach(function (s) { if ($(s)) { $(s).addEventListener('input', cambio); $(s).addEventListener('change', cambio); } });
    // Al escoger una asignatura conocida (Danzas, Química…), el área se llena sola si estaba vacía
    if ($('#mm-asignatura')) $('#mm-asignatura').addEventListener('change', function () {
        var v = this.value.trim().toLowerCase(), op = [].find.call(document.querySelectorAll('#mm-asignaturas option'), function (o) { return o.value.toLowerCase() === v; });
        if (op && op.dataset.area && !$('#mm-area').value) { $('#mm-area').value = op.dataset.area; $('#mm-area').dispatchEvent(new Event('input')); }
    });
    window.addEventListener('beforeunload', function (e) {
        if (CFG.soloVer || CFG.bloqueado) return;
        if ($('#mm-estado').textContent.indexOf('Todo guardado') !== 0) { e.preventDefault(); e.returnValue = ''; }
    });

    // -------------------------------------------------------------------
    // Bloques
    // -------------------------------------------------------------------
    function nuevo(tipo) {
        var b = { id: id(), tipo: tipo };
        if (tipo === 'texto') b.html = '';
        if (tipo === 'titulo') { b.texto = ''; b.nivel = 1; }
        if (tipo === 'seccion') { b.titulo = ''; b.indicacion = ''; }
        if (tipo === 'recuadro') { b.estilo = 'recuerda'; b.titulo = 'Recuerda'; b.html = ''; }
        if (tipo === 'tabla') { b.filas = [['', '', ''], ['', '', '']]; b.encabezado = true; }
        if (tipo === 'lineas') b.n = 4;
        if (tipo === 'pregunta') { b.modo = 'unica'; b.puntos = 1; b.enunciado = ''; b.opciones = ['', '', '', '']; b.correcta = null; b.lineas = 0; b.imagen = null; }
        if (tipo === 'contexto') { b.titulo = ''; b.html = ''; b.imagen = null; b.ancho = 70; b.cubre = 0; }
        return b;
    }
    function indice(bid) { for (var i = 0; i < datos.bloques.length; i++) if (datos.bloques[i].id === bid) return i; return -1; }
    function insertar(b) {
        var i = activo ? indice(activo) : -1;
        datos.bloques.splice(i < 0 ? datos.bloques.length : i + 1, 0, b);
        activo = b.id;
        if (b.tipo === 'imagen') recien = b.id;          // imagen recién puesta: se pregunta dónde va
        pintar();
        cambio();
        var nodo = caja.querySelector('[data-id="' + b.id + '"] .mm-edit, [data-id="' + b.id + '"] input');
        if (nodo) nodo.focus();
    }

    function editable(valor, ayuda, alCambiar, plano) {
        var e = el('div', { contenteditable: 'true', class: 'mm-edit', 'data-ayuda': ayuda });
        if (plano) e.textContent = valor || ''; else e.innerHTML = valor || '';
        EQ.aVista(e);                        // las ecuaciones \( … \) se ven dibujadas
        e.addEventListener('input', function () { alCambiar(EQ.aTexto(e, plano)); cambio(); });
        return e;
    }
    function campo(valor, ayuda, alCambiar, clase) {
        var i = el('input', { type: 'text', class: clase || 'form-control form-control-sm', placeholder: ayuda });
        i.value = valor || '';
        i.addEventListener('input', function () { alCambiar(i.value); cambio(); });
        return i;
    }

    var DIBUJAR = {
        titulo: function (b) {
            var sel = el('select', { class: 'form-select form-select-sm', style: 'width:auto' }, [
                el('option', { value: '1', text: 'Título' }), el('option', { value: '2', text: 'Subtítulo' })]);
            sel.value = String(b.nivel || 1);
            sel.addEventListener('change', function () { b.nivel = +sel.value; cambio(); pintar(); });
            var t = campo(b.texto, 'Escriba el título', function (v) { b.texto = v; },
                          'form-control border-0 fw-bold ' + (b.nivel === 2 ? 'fs-6' : 'fs-5'));
            return el('div', { class: 'd-flex gap-2 align-items-center' }, [t, sel]);
        },
        seccion: function (b) {
            return el('div', {}, [
                el('div', { class: 'mm-seccion' }, [campo(b.titulo, 'Nombre de la sección (Ej.: 1. Exploración)', function (v) { b.titulo = v; },
                                                          'form-control form-control-sm bg-transparent border-0 text-white fw-bold')]),
                campo(b.indicacion, 'Indicación corta (opcional)', function (v) { b.indicacion = v; }, 'form-control form-control-sm border-0 fst-italic')]);
        },
        texto: function (b) { return editable(b.html, 'Escriba aquí…', function (v) { b.html = v; }); },
        imagen: function (b) { return bloqueImagen(b); },
        tabla: function (b) {
            var t = el('table', { class: 'mm-tabla mx-auto' + (b.privada ? ' mm-privada' : '') });
            b.filas.forEach(function (fila, i) {
                var tr = el('tr');
                fila.forEach(function (valor, j) {
                    var td = el('td', { contenteditable: 'true', style: i === 0 && b.encabezado ? 'font-weight:700;background:#e8eef9' : '' });
                    td.textContent = valor;
                    EQ.aVista(td);
                    td._celda = { b: b, i: i, j: j, td: td };
                    var est = (b.estilos || {})[i + '-' + j];
                    if (est && est.f) td.style.background = est.f;
                    if (est && est.c) td.style.color = est.c;
                    td.addEventListener('input', function () { b.filas[i][j] = EQ.aTexto(td, true); cambio(); });
                    tr.appendChild(td);
                });
                t.appendChild(tr);
            });
            function boton(texto, f) { return el('button', { type: 'button', class: 'btn btn-sm btn-link py-0', text: texto, onclick: function () { f(); cambio(); pintar(); } }); }
            var enc = el('input', { type: 'checkbox', class: 'form-check-input', id: 'enc-' + b.id });
            enc.checked = !!b.encabezado;
            enc.addEventListener('change', function () { b.encabezado = enc.checked; cambio(); pintar(); });
            return el('div', {}, [t, el('div', { class: 'd-flex flex-wrap gap-1 justify-content-center small' }, [
                boton('+ fila', function () { b.filas.push(b.filas[0].map(function () { return ''; })); }),
                boton('− fila', function () { if (b.filas.length > 1) b.filas.pop(); }),
                boton('+ columna', function () { if (b.filas[0].length < 8) b.filas.forEach(function (f) { f.push(''); }); }),
                boton('− columna', function () { if (b.filas[0].length > 1) b.filas.forEach(function (f) { f.pop(); }); }),
                el('span', { class: 'form-check ms-2' }, [enc, el('label', { class: 'form-check-label', for: 'enc-' + b.id, text: 'Primera fila de títulos' })]),
                (function () {
                    var pr = el('input', { type: 'checkbox', class: 'form-check-input', id: 'priv-' + b.id });
                    pr.checked = !!b.privada;
                    pr.addEventListener('change', function () { b.privada = pr.checked; cambio(); pintar(); });
                    return el('span', { class: 'form-check ms-2', title: 'Datos del estudiante: nunca se envían a la IA' }, [pr, el('label', { class: 'form-check-label', for: 'priv-' + b.id, text: '🔒 Privada (no va a la IA)' })]);
                })()])]);
        },
        recuadro: function (b) {
            var sel = el('select', { class: 'form-select form-select-sm', style: 'width:auto' });
            Object.keys(ESTILOS).forEach(function (k) { sel.appendChild(el('option', { value: k, text: ESTILOS[k] })); });
            sel.value = b.estilo;
            sel.addEventListener('change', function () {
                if (b.titulo === ESTILOS[b.estilo]) b.titulo = ESTILOS[sel.value];
                b.estilo = sel.value; cambio(); pintar();
            });
            return el('div', { class: 'mm-recuadro ' + b.estilo }, [
                el('div', { class: 'd-flex gap-2 align-items-center mb-1' }, [
                    campo(b.titulo, 'Título del recuadro', function (v) { b.titulo = v; }, 'form-control form-control-sm fw-bold bg-transparent border-0'), sel]),
                editable(b.html, 'Contenido del recuadro…', function (v) { b.html = v; })]);
        },
        lineas: function (b) {
            var n = el('input', { type: 'number', min: '1', max: '30', class: 'form-control form-control-sm', style: 'width:80px' });
            n.value = b.n;
            n.addEventListener('input', function () { b.n = Math.max(1, Math.min(30, +n.value || 1)); cambio(); pintar(); });
            var lineas = el('div');
            for (var k = 0; k < Math.min(b.n, 30); k++) lineas.appendChild(el('div', { class: 'mm-linea' }));
            return el('div', {}, [el('div', { class: 'd-flex gap-2 align-items-center small text-muted mb-1' }, [el('span', { text: 'Líneas para responder' }), n]), lineas]);
        },
        pregunta: function (b) {
            if (!b.modo) b.modo = (b.opciones && b.opciones.some(function (o) { return o; })) ? 'unica' : 'abierta';
            var caja2 = el('div');
            var sel = el('select', { class: 'form-select form-select-sm', style: 'width:auto', 'aria-label': 'Tipo de pregunta' });
            Object.keys(MODOS).forEach(function (k) { if (k !== 'hoja') sel.appendChild(el('option', { value: k, text: MODOS[k] })); });
            sel.value = b.modo;
            if (b.modo === 'hoja') {
                caja2.appendChild(editable(b.enunciado, 'Indicación (opcional): Completa la ficha', function (v) { b.enunciado = v; }, true));
                caja2.appendChild(hojaUI(b));
                return caja2;
            }
            sel.addEventListener('change', function () { cambiarModo(b, sel.value); cambio(); pintar(); });
            var pts = el('input', { type: 'number', min: '1', max: '100', class: 'form-control form-control-sm', style: 'width:70px', title: 'Puntos' });
            pts.value = b.puntos || 1;
            pts.addEventListener('input', function () { b.puntos = Math.max(1, Math.min(100, +pts.value || 1)); cambio(); });
            var ctl = el('input', { type: 'checkbox', class: 'form-check-input', id: 'ctl-' + b.id });
            ctl.checked = !!b.control;
            ctl.addEventListener('change', function () { b.control = ctl.checked; cambio(); });
            caja2.appendChild(el('div', { class: 'd-flex flex-wrap gap-2 align-items-center mb-1 small' }, [sel,
                el('span', { class: 'text-muted', text: 'Puntos' }), pts,
                el('span', { class: 'form-check ms-1' }, [ctl, el('label', { class: 'form-check-label text-muted', for: 'ctl-' + b.id, text: 'De control (no cuenta)' })])]));
            caja2.appendChild(editable(b.enunciado, b.modo === 'completar' ? 'Indicación (opcional): Completa con la palabra correcta' : 'Escriba la pregunta…', function (v) { b.enunciado = v; }, true));
            if (b.imagen && IMAGENES[b.imagen] && b.modo !== 'senalar') {
                caja2.appendChild(el('div', { class: 'mm-img text-center' }, [el('img', { src: IMAGENES[b.imagen], alt: 'Imagen de la pregunta', style: 'width:45%' }),
                    GRAFICAS[b.imagen] || DIBUJOS[b.imagen] || PERSONAJES[b.imagen] ? null : el('button', { type: 'button', class: 'btn btn-sm btn-link', html: '<i class="fas fa-crop-simple me-1"></i>Recortar', onclick: function () { recortarDe(b); } }),
                    el('button', { type: 'button', class: 'btn btn-sm btn-link text-danger', text: 'Quitar imagen', onclick: function () { b.imagen = null; cambio(); pintar(); } })]));
            }
            caja2.appendChild((CUERPO[b.modo] || CUERPO.abierta)(b));
            if (b.modo !== 'hoja') {
                var sol = el('textarea', { class: 'form-control form-control-sm mt-1 mm-solucion', rows: '1', maxlength: '2000',
                    placeholder: b.modo === 'abierta' ? 'Respuesta modelo (sale en la versión del docente y al terminar, si muestra las respuestas)' : 'Explicación de la respuesta (opcional, solo docente y al terminar)' });
                sol.value = b.solucion || '';
                sol.addEventListener('input', function () { b.solucion = sol.value; cambio(); });
                caja2.appendChild(sol);
            }
            caja2.appendChild(el('div', { class: 'd-flex flex-wrap gap-2 align-items-center small mt-1' }, [
                b.modo === 'senalar' ? null : el('button', { type: 'button', class: 'btn btn-sm btn-link py-0', text: 'Imagen para la pregunta',
                    onclick: function () { activo = b.id; destinoImagen = b; $('#mm-archivo').click(); } }),
                b.modo === 'senalar' || b.modo === 'hoja' ? null : el('button', { type: 'button', class: 'btn btn-sm btn-link py-0',
                    html: '<i class="fas fa-chart-line me-1"></i>' + (GRAFICAS[b.imagen] ? 'Editar la gráfica' : 'Gráfica para la pregunta'),
                    onclick: function () { activo = b.id; abrirGrafica(b); } }),
                b.modo === 'senalar' || b.modo === 'hoja' ? null : el('button', { type: 'button', class: 'btn btn-sm btn-link py-0',
                    html: '<i class="fas fa-pen-nib me-1"></i>' + (DIBUJOS[b.imagen] ? 'Editar el dibujo' : b.imagen && IMAGENES[b.imagen] ? 'Dibujar sobre la imagen' : 'Dibujo para la pregunta'),
                    onclick: function () { activo = b.id; abrirDibujo(b); } }),
                el('button', { type: 'button', class: 'btn btn-sm btn-link py-0 ms-auto', html: '<i class="fas fa-box-archive me-1"></i>Guardar en el banco',
                    onclick: function () { guardarEnBanco(b); } })]));
            return caja2;
        },
        contexto: function (b) {
            var cubre = el('input', { type: 'number', min: '0', max: '30', class: 'form-control form-control-sm', style: 'width:70px' });
            cubre.value = b.cubre || 0;
            cubre.addEventListener('input', function () { b.cubre = Math.max(0, Math.min(30, +cubre.value || 0)); cambio(); });
            var hijos = [el('div', { class: 'small fw-bold text-primary', text: 'Texto o imagen que comparten varias preguntas' }),
                campo(b.titulo, 'Título (opcional)', function (v) { b.titulo = v; }, 'form-control form-control-sm fw-bold text-center border-0')];
            if (b.imagen && IMAGENES[b.imagen]) {
                var img = el('img', { src: IMAGENES[b.imagen], alt: 'Imagen del texto', style: 'width:' + (b.ancho || 70) + '%' });
                var rango = el('input', { type: 'range', min: '10', max: '100', step: '5', class: 'form-range', style: 'max-width:200px' });
                rango.value = b.ancho || 70;
                rango.addEventListener('input', function () { b.ancho = +rango.value; img.style.width = b.ancho + '%'; cambio(); });
                hijos.push(el('div', { class: 'mm-img text-center' }, [img, el('div', {}, [rango]),
                    GRAFICAS[b.imagen] || DIBUJOS[b.imagen] || PERSONAJES[b.imagen] ? null : el('button', { type: 'button', class: 'btn btn-sm btn-link', html: '<i class="fas fa-crop-simple me-1"></i>Recortar', onclick: function () { recortarDe(b); } }),
                    el('button', { type: 'button', class: 'btn btn-sm btn-link text-danger', text: 'Quitar imagen', onclick: function () { b.imagen = null; cambio(); pintar(); } })]));
            }
            hijos.push(editable(b.html, 'El texto, la receta, la biografía o la explicación de la gráfica…', function (v) { b.html = v; }));
            hijos.push(el('div', { class: 'd-flex flex-wrap gap-2 align-items-center small text-muted mt-1' }, [
                el('button', { type: 'button', class: 'btn btn-sm btn-link py-0', text: b.imagen ? 'Cambiar imagen' : 'Agregar imagen',
                    onclick: function () { activo = b.id; destinoImagen = b; $('#mm-archivo').click(); } }),
                el('span', { class: 'ms-auto', text: 'Preguntas que cubre (0 = hasta el siguiente texto o sección)' }), cubre]));
            return el('div', { class: 'border-start border-4 border-primary ps-2' }, hijos);
        },
        separador: function () { return el('div', { class: 'text-center text-muted small', html: '— separador —' }); },
        salto: function () { return el('div', { class: 'text-center text-muted small', html: '<i class="fas fa-scissors"></i> Aquí empieza una página nueva' }); }
    };

    function herramientas(b, i) {
        function boton(icono, titulo, f) {
            return el('button', { type: 'button', title: titulo, 'aria-label': titulo, html: '<i class="' + icono + '"></i>', onclick: function (ev) { ev.stopPropagation(); f(); } });
        }
        return el('div', { class: 'mm-herr' }, [
            boton('fas fa-arrow-up', 'Subir', function () { if (i > 0) { datos.bloques.splice(i - 1, 0, datos.bloques.splice(i, 1)[0]); cambio(); pintar(); } }),
            boton('fas fa-arrow-down', 'Bajar', function () { if (i < datos.bloques.length - 1) { datos.bloques.splice(i + 1, 0, datos.bloques.splice(i, 1)[0]); cambio(); pintar(); } }),
            boton('far fa-copy', 'Duplicar', function () { var c = JSON.parse(JSON.stringify(b)); c.id = id(); datos.bloques.splice(i + 1, 0, c); cambio(); pintar(); }),
            boton('far fa-trash-can', 'Eliminar', function () { datos.bloques.splice(i, 1); if (activo === b.id) activo = null; cambio(); pintar(); })]);
    }

    function pintar() {
        caja.innerHTML = '';
        var n = 0;
        datos.bloques.forEach(function (b, i) {
            if (!DIBUJAR[b.tipo]) return;
            var nodo = el('div', { class: 'mm-bloque' + (activo === b.id ? ' activo' : ''), 'data-id': b.id, 'data-tipo': b.tipo });
            if (b.tipo === 'imagen' && b.ajuste === 'cuadrado') {
                nodo.classList.add(b.alinear === 'derecha' ? 'mm-flota-right' : 'mm-flota-left');
                nodo.style.width = (b.ancho || 60) + '%';
            } else if (b.tipo === 'imagen' && (b.ajuste === 'detras' || b.ajuste === 'delante')) nodo.classList.add('mm-libre');
            if (b.tipo === 'pregunta' && b.modo === 'hoja') nodo.appendChild(el('div', { class: 'small fw-bold text-primary', text: 'Hoja sobre el PDF' }));
            else if (b.tipo === 'pregunta') { n++; nodo.appendChild(el('div', { class: 'small fw-bold text-primary', text: 'Pregunta ' + n })); }
            nodo.appendChild(herramientas(b, i));
            nodo.appendChild(DIBUJAR[b.tipo](b));
            nodo.addEventListener('focusin', function () { marcar(b.id); });
            nodo.addEventListener('mousedown', function () { marcar(b.id); });
            // Una imagen con texto al lado empieza debajo de lo anterior (su texto no se sube junto a otra imagen)
            if (b.tipo === 'imagen' && b.ajuste === 'cuadrado') caja.appendChild(el('div', { class: 'mm-limpia', 'aria-hidden': 'true' }));
            caja.appendChild(nodo);
        });
    }
    function marcar(bid) {
        if (activo === bid) return;
        activo = bid;
        if (recien && recien !== bid) { recien = null; $$('.mm-pos-pregunta', caja).forEach(function (x) { x.remove(); }); }
        $$('.mm-bloque', caja).forEach(function (x) { x.classList.toggle('activo', x.getAttribute('data-id') === bid); });
    }

    $$('#mm-agregar [data-nuevo]').forEach(function (b) {
        b.addEventListener('click', function () {
            var tipo = b.getAttribute('data-nuevo');
            if (tipo === 'imagen') { destinoImagen = null; $('#mm-archivo').click(); return; }
            if (tipo === 'hoja') { $('#mm-archivo-hoja').click(); return; }
            if (tipo === 'grafica') { abrirGrafica(null); return; }
            if (tipo === 'dibujo') { abrirDibujo(null); return; }
            if (tipo === 'mapa') { abrirMapa(null); return; }
            if (tipo === 'personaje') { abrirPersonaje(null); return; }
            if (tipo === 'banco') { abrirBanco(); return; }
            insertar(nuevo(tipo));
        });
    });
    // -------------------------------------------------------------------
    // Imagen: recortar y dónde va (en línea, con el texto alrededor, detrás o delante del texto)
    // -------------------------------------------------------------------
    function recortarDe(b) {
        if (!window.MMImg || !b.imagen) return;
        window.MMImg.recortar({ id: b.imagen, url: IMAGENES[b.imagen], recorte: RECORTES[b.imagen] || null }, function (j) {
            IMAGENES[j.id] = j.url;
            if (j.recorte) RECORTES[j.id] = j.recorte;
            b.imagen = j.id; pintar(); cambio(); estado('Imagen recortada');
        });
    }
    // Dónde va la imagen y dónde se sigue escribiendo (los mismos ajustes que entienden el PDF y el Word)
    var recien = null;
    function dibujito(cual) {
        var img = '#3b82f6', ln = '#94a3b8', r = function (x, y, w, h, c, o) { return '<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="1.5" fill="' + c + '"' + (o ? ' opacity="' + o + '"' : '') + '/>'; };
        var lineas = function (x, w, ys) { return ys.map(function (y) { return r(x, y, w, 2.6, ln); }).join(''); };
        var d = { abajo: r(13, 3, 18, 13, img) + lineas(4, 36, [20, 25, 30]),
                  izq: r(4, 4, 16, 14, img) + lineas(23, 17, [5, 10, 15]) + lineas(4, 36, [22, 27]),
                  der: r(24, 4, 16, 14, img) + lineas(4, 17, [5, 10, 15]) + lineas(4, 36, [22, 27]),
                  fondo: r(8, 4, 28, 26, img, 0.3) + lineas(4, 36, [7, 13, 19, 25]),
                  frente: lineas(4, 36, [7, 13, 19, 25]) + r(10, 8, 22, 18, img) }[cual];
        return '<svg viewBox="0 0 44 34" width="44" height="34" aria-hidden="true">' + d + '</svg>';
    }
    var POSICIONES_IMG = [['abajo', 'Arriba, texto abajo'], ['izq', 'A la izquierda, texto al lado'], ['der', 'A la derecha, texto al lado'],
                          ['fondo', 'Al fondo, detrás del texto'], ['frente', 'Al frente, encima del texto']];
    function posicionDe(b) {
        if (b.ajuste === 'cuadrado') return b.alinear === 'derecha' ? 'der' : 'izq';
        if (b.ajuste === 'detras') return 'fondo';
        if (b.ajuste === 'delante') return 'frente';
        return 'abajo';
    }
    function ponerPosicion(b, cual) {
        recien = null;
        if (cual === 'abajo') { b.ajuste = 'linea'; b.alinear = 'centro'; }
        if (cual === 'izq' || cual === 'der') { b.ajuste = 'cuadrado'; b.alinear = cual === 'izq' ? 'izquierda' : 'derecha'; if (!b.ancho || b.ancho > 55) b.ancho = 40; }
        if (cual === 'fondo') { b.ajuste = 'detras'; if (!b.opacidad || b.opacidad >= 100) b.opacidad = 35; }
        if (cual === 'frente') { b.ajuste = 'delante'; b.opacidad = 100; }
        // Abajo o al lado: queda listo el párrafo para seguir escribiendo (si ya hay uno, se usa ese)
        var t = null;
        if (cual === 'abajo' || cual === 'izq' || cual === 'der') {
            var i = indice(b.id), sig = datos.bloques[i + 1];
            if (sig && sig.tipo === 'texto') t = sig;
            else { t = nuevo('texto'); datos.bloques.splice(i + 1, 0, t); }
            activo = t.id;
        }
        cambio(); pintar();
        if (t) {
            var e = caja.querySelector('[data-id="' + t.id + '"] .mm-edit');
            if (e) { e.focus(); estado(cual === 'abajo' ? 'Siga escribiendo debajo de la imagen' : 'Escriba al lado de la imagen'); }
        }
    }
    function botonesPosicion(b, grande) {
        var actual = recien === b.id ? null : posicionDe(b);
        return el('div', { class: 'mm-pos' + (grande ? ' mm-pos-grande' : ''), role: 'group', 'aria-label': '¿Dónde va la imagen?' },
            POSICIONES_IMG.map(function (p) {
                return el('button', { type: 'button', class: 'mm-pos-op' + (actual === p[0] ? ' active' : ''), title: p[1], 'aria-label': p[1],
                    'aria-pressed': actual === p[0] ? 'true' : 'false', 'data-pos': p[0],
                    html: dibujito(p[0]) + (grande ? '<span>' + p[1] + '</span>' : ''),
                    onclick: function () { ponerPosicion(b, p[0]); } });
            }));
    }
    function bloqueImagen(b) {
        b.ajuste = b.ajuste || 'linea'; b.alinear = b.alinear || 'centro';
        var libre = b.ajuste === 'detras' || b.ajuste === 'delante';
        var img = el('img', { src: IMAGENES[b.imagen] || '', alt: b.pie || 'Imagen', draggable: 'false' });
        var caja;
        if (libre) {
            img.style.cssText = 'left:' + (b.x || 0) + '%;top:' + (b.y || 0) + 'cqw;width:' + (b.ancho || 60) + '%;opacity:' + ((b.opacidad || 100) / 100) + ';z-index:' + (b.ajuste === 'detras' ? 0 : 5);
            caja = el('div', { class: 'mm-libre-caja' }, [img]);
            arrastrable(img, caja, b);
        } else {
            img.style.width = b.ajuste === 'cuadrado' ? '100%' : (b.ancho || 60) + '%';
            caja = el('div', { class: 'mm-img position-relative', style: 'text-align:' + ({ izquierda: 'left', derecha: 'right' }[b.alinear] || 'center') }, [img, botonGrafica(b)]);
        }
        var rango = el('input', { type: 'range', min: '10', max: '100', step: '5', class: 'form-range', style: 'max-width:140px', title: 'Tamaño' });
        rango.value = b.ancho || 60;
        rango.addEventListener('input', function () {
            b.ancho = +rango.value; cambio();
            if (b.ajuste === 'cuadrado') { var n = caja.closest('.mm-bloque'); if (n) n.style.width = b.ancho + '%'; } else img.style.width = b.ancho + '%';
        });
        function botonAlinear(valor, icono, titulo) {
            return el('button', { type: 'button', class: 'btn btn-outline-secondary' + (b.alinear === valor ? ' active' : ''), title: titulo, 'aria-label': titulo,
                html: '<i class="fas ' + icono + '"></i>', onclick: function () { b.alinear = valor; cambio(); pintar(); } });
        }
        var controles = [botonesPosicion(b, false), el('span', { text: 'Tamaño' }), rango];
        // Las de antes, en línea pero a un lado, conservan su botón para centrarlas
        if (b.ajuste === 'linea' && b.alinear !== 'centro') controles.push(el('div', { class: 'btn-group btn-group-sm', role: 'group', 'aria-label': 'Alinear' }, [
            botonAlinear('izquierda', 'fa-align-left', 'A la izquierda'), botonAlinear('centro', 'fa-align-center', 'Centrada'), botonAlinear('derecha', 'fa-align-right', 'A la derecha')]));
        if (libre) {
            var op = el('input', { type: 'range', min: '10', max: '100', step: '5', class: 'form-range', style: 'max-width:110px', title: 'Transparencia' });
            op.value = b.opacidad || 100;
            op.addEventListener('input', function () { b.opacidad = +op.value; img.style.opacity = b.opacidad / 100; cambio(); });
            controles.push(el('span', { text: 'Opacidad' }), op, el('span', { class: 'text-muted', text: 'Arrástrela a donde la quiera.' }));
        }
        if (PERSONAJES[b.imagen]) controles.push(el('button', { type: 'button', class: 'btn btn-sm btn-outline-primary py-0',
            html: '<i class="fas fa-user-astronaut me-1"></i>Editar personaje', onclick: function () { activo = b.id; abrirPersonaje(b); } }));
        if (MAPAS[b.imagen]) controles.push(el('button', { type: 'button', class: 'btn btn-sm btn-outline-primary py-0',
            html: '<i class="fas fa-diagram-project me-1"></i>Editar mapa', onclick: function () { activo = b.id; abrirMapa(b); } }));
        if (!GRAFICAS[b.imagen] && !DIBUJOS[b.imagen] && !PERSONAJES[b.imagen] && !MAPAS[b.imagen]) controles.push(el('button', { type: 'button', class: 'btn btn-sm btn-outline-primary py-0', html: '<i class="fas fa-crop-simple me-1"></i>Recortar',
            onclick: function () { recortarDe(b); } }));
        if (b.imagen && IMAGENES[b.imagen] && !PERSONAJES[b.imagen] && !MAPAS[b.imagen]) controles.push(el('button', { type: 'button', class: 'btn btn-sm btn-outline-primary py-0',
            html: '<i class="fas fa-pen-nib me-1"></i>' + (DIBUJOS[b.imagen] ? 'Editar dibujo' : 'Dibujar encima'),
            onclick: function () { activo = b.id; abrirDibujo(b); } }));
        var hijos = [caja, el('div', { class: 'mm-img-ajustes' }, controles)];
        if (recien === b.id) hijos.unshift(el('div', { class: 'mm-pos-pregunta' }, [
            el('div', { class: 'fw-bold small mb-1', html: '<i class="far fa-image me-1"></i>¿Dónde va la imagen? Así queda listo el texto para seguir escribiendo.' }),
            botonesPosicion(b, true),
            el('button', { type: 'button', class: 'btn btn-sm btn-link p-0 mt-1', text: 'Dejarla como está', onclick: function () { recien = null; pintar(); } })]));
        if (!libre) hijos.push(campo(b.pie, 'Pie de imagen (opcional)', function (v) { b.pie = v; }, 'form-control form-control-sm border-0 text-center fst-italic'));
        if (libre && GRAFICAS[b.imagen]) hijos.push(botonGrafica(b));
        return el('div', {}, hijos);
    }
    function arrastrable(img, caja, b) {
        var ini = null;
        img.addEventListener('pointerdown', function (ev) {
            ev.preventDefault(); marcar(b.id);
            var w = caja.getBoundingClientRect().width;
            ini = { px: ev.clientX, py: ev.clientY, x: b.x || 0, y: b.y || 0, w: w };
            img.setPointerCapture(ev.pointerId); img.style.cursor = 'grabbing';
        });
        img.addEventListener('pointermove', function (ev) {
            if (!ini) return;
            b.x = Math.round(Math.max(-50, Math.min(100, ini.x + (ev.clientX - ini.px) / ini.w * 100)));
            b.y = Math.round(Math.max(-150, Math.min(300, ini.y + (ev.clientY - ini.py) / ini.w * 100)));
            img.style.left = b.x + '%'; img.style.top = b.y + 'cqw';
        });
        function fin() { if (ini) { ini = null; img.style.cursor = ''; cambio(); } }
        img.addEventListener('pointerup', fin);
        img.addEventListener('pointercancel', fin);
    }

    // DBA al compartir: si el área y el grado del documento tienen DBA oficiales, se escoge de la lista;
    // si no (Ética, Artística…), se escribe la competencia o el desempeño.
    var selDba = $('#mm-dba-sel'), txtDba = $('#mm-dba-txt'), ayudaDba = $('#mm-dba-ayuda'), esperaDba = null;
    function cargarDba() {
        if (!selDba || !CFG.dba) return;
        var area = $('#mm-area').value, grado = $('#mm-grado').value;
        fetch(CFG.dba + '?area=' + encodeURIComponent(area) + '&grado=' + encodeURIComponent(grado), { credentials: 'same-origin' })
            .then(function (r) { return r.json(); }).then(function (j) {
                var antes = selDba.value;
                selDba.innerHTML = '';
                if (j.dbas && j.dbas.length) {
                    selDba.appendChild(el('option', { value: '', text: 'DBA (escoja de la lista oficial)' }));
                    j.dbas.forEach(function (d) { selDba.appendChild(el('option', { value: d.codigo, text: 'DBA ' + d.n + ': ' + d.enunciado.slice(0, 110) + (d.enunciado.length > 110 ? '…' : '') })); });
                    selDba.value = antes;
                }
                var hay = !!(j.dbas && j.dbas.length);
                selDba.classList.toggle('d-none', !hay);
                txtDba.classList.toggle('d-none', hay);
                ayudaDba.classList.toggle('d-none', hay || !j.tiene);
                ayudaDba.textContent = j.tiene && !hay ? 'Escriba el grado del documento (arriba) para escoger el DBA de la lista.' : '';
                txtDba.placeholder = j.tiene ? 'DBA o competencia (opcional)' : 'Competencia o desempeño (opcional; esta área no tiene DBA del MEN)';
            }).catch(function () {});
    }
    ['#mm-area', '#mm-grado'].forEach(function (s) { $(s).addEventListener('input', function () { clearTimeout(esperaDba); esperaDba = setTimeout(cargarDba, 500); }); });
    cargarDba();

    // Graficador: una gráfica nueva (bloque de imagen o la de una pregunta) o editar la que ya está
    function abrirGrafica(b) {
        if (!window.MMGraf) { estado('No cargó el graficador.', true); return; }
        var actual = b && b.imagen && GRAFICAS[b.imagen] ? { id: b.imagen, grafica: GRAFICAS[b.imagen] } : null;
        window.MMGraf.abrir(actual, function (j) {
            IMAGENES[j.id] = j.url; GRAFICAS[j.id] = j.grafica;
            if (b) { b.imagen = j.id; pintar(); cambio(); }
            else { var n = nuevo('imagen'); n.imagen = j.id; n.ancho = 70; n.pie = ''; insertar(n); }
            estado('Gráfica guardada');
        });
    }
    // Dibujo a mano alzada: nuevo (bloque de imagen), editar uno hecho aquí o dibujar encima de otra imagen
    function abrirDibujo(b) {
        if (!window.MMDibujo) { estado('No cargó el dibujo a mano alzada.', true); return; }
        var previo = null;
        if (b && b.imagen && DIBUJOS[b.imagen]) previo = { id: b.imagen, dibujo: DIBUJOS[b.imagen] };
        else if (b && b.imagen && IMAGENES[b.imagen]) previo = { base: b.imagen };
        window.MMDibujo.abrir(previo, function (j) {
            IMAGENES[j.id] = j.url; DIBUJOS[j.id] = j.dibujo;
            if (b) { b.imagen = j.id; if (b.tipo === 'imagen' && !b.ancho) b.ancho = 70; pintar(); cambio(); }
            else { var n = nuevo('imagen'); n.imagen = j.id; n.ancho = 70; n.pie = ''; insertar(n); }
            estado('Dibujo guardado');
        });
    }
    // Mapa u organizador (Mappo): queda como imagen en la guía y se puede volver a editar.
    function abrirMapa(b) {
        if (!window.Mappo || !window.Mappo.abrirVentana) { estado('No cargó Mappo.', true); return; }
        var previo = b && b.imagen && MAPAS[b.imagen] ? MAPAS[b.imagen] : null;
        window.Mappo.abrirVentana(previo, {
            titulo: previo ? 'Editar el mapa de la guía' : 'Mapa u organizador para la guía', elegir: !previo,
            textoListo: previo ? 'Guardar el mapa' : 'Insertar en la guía', urlLista: CFG.mappo.lista,
            alListo: function (mapa, ed) {
                if (!mapa.nodos.length) throw new Error('El mapa está vacío.');
                return ed.png(2).then(function (cv) {
                    return fetch(CFG.mappo.guardar, { method: 'POST', headers: { 'X-CSRFToken': CFG.csrf, 'Content-Type': 'application/json' },
                        body: JSON.stringify({ png: cv.toDataURL('image/png'), mapa: mapa, imagen: previo ? b.imagen : null }) });
                }).then(function (r) { return r.json().catch(function () { return {}; }); }).then(function (j) {
                    if (!j.ok) throw new Error(j.error || 'No se pudo guardar el mapa.');
                    IMAGENES[j.id] = j.url; MAPAS[j.id] = j.mapa;
                    if (b) { b.imagen = j.id; pintar(); cambio(); }
                    else { var n = nuevo('imagen'); n.imagen = j.id; n.ancho = 90; n.pie = ''; insertar(n); }
                    estado('Mapa guardado');
                });
            }
        });
    }
    // «Mi personaje»: el muñeco del docente con su pose y su globo (nuevo, o editar uno que ya está en la guía)
    function abrirPersonaje(b) {
        if (!window.MMPersonaje) { estado('No cargó «Mi personaje».', true); return; }
        var previo = b && b.imagen && PERSONAJES[b.imagen] ? { id: b.imagen, personaje: PERSONAJES[b.imagen] } : null;
        window.MMPersonaje.abrir(previo, function (j) {
            IMAGENES[j.id] = j.url; PERSONAJES[j.id] = j.personaje;
            if (b) { b.imagen = j.id; pintar(); cambio(); }
            else { var n = nuevo('imagen'); n.imagen = j.id; n.ancho = j.personaje.escena.globo === 'no' ? 30 : 70; n.pie = ''; insertar(n); }
            estado('Personaje guardado');
        });
    }
    function botonGrafica(b) {
        if (!GRAFICAS[b.imagen]) return null;
        return el('button', { type: 'button', class: 'btn btn-sm btn-light border shadow-sm mm-graf-editar', html: '<i class="fas fa-chart-line me-1"></i>Editar gráfica',
            onclick: function () { activo = b.id; abrirGrafica(b); } });
    }
    var botonGraf = $('#mm-grafica-btn');
    if (botonGraf) botonGraf.addEventListener('click', function () {
        var b = activo && datos.bloques[indice(activo)];
        abrirGrafica(b && b.tipo === 'imagen' && GRAFICAS[b.imagen] ? b : null);
    });

    $$('[data-cmd]').forEach(function (b) {
        b.addEventListener('mousedown', function (e) { e.preventDefault(); });
        // Sin CSS: negrilla, cursiva… quedan como etiquetas (<b>, <i>, <s>) que se guardan bien
        b.addEventListener('click', function () { document.execCommand('styleWithCSS', false, false); document.execCommand(b.getAttribute('data-cmd'), false, null); marcarAlineacion(); });
    });
    // Ctrl+L / E / R / J: alinear, como en Word
    document.addEventListener('keydown', function (e) {
        if (!(e.ctrlKey || e.metaKey) || e.altKey || e.shiftKey || !e.target.closest || !e.target.closest('.mm-edit')) return;
        var cmd = { l: 'justifyLeft', e: 'justifyCenter', r: 'justifyRight', j: 'justifyFull' }[e.key.toLowerCase()];
        if (!cmd) return;
        e.preventDefault(); document.execCommand(cmd, false, null); marcarAlineacion();
    });
    // El botón de la alineación del párrafo donde está el cursor queda marcado
    function marcarAlineacion() {
        var s = window.getSelection(), n = s.rangeCount ? s.getRangeAt(0).startContainer : null, valor = '';
        n = n && (n.nodeType === 1 ? n : n.parentElement);
        if (n && n.closest('.mm-edit')) valor = getComputedStyle(n).textAlign.replace('start', 'left').replace('end', 'right');
        $$('[data-alinear]').forEach(function (b) { b.classList.toggle('active', b.getAttribute('data-alinear') === valor); });
        // y el tipo y el tamaño de letra de ese texto
        if (n && n.closest('.mm-edit')) {
            var cs = getComputedStyle(n), fam = (cs.fontFamily.split(',')[0] || '').replace(/["']/g, '').trim().toLowerCase();
            var selF = $('#mm-fuente'), selT = $('#mm-tam');
            if (selF) selF.value = Array.prototype.slice.call(selF.options).map(function (o) { return o.value; }).filter(function (v) { return v && v.toLowerCase() === fam; })[0] || '';
            if (selT) { var pt = Math.round(parseFloat(cs.fontSize) * 0.75 * 2) / 2; selT.value = Array.prototype.slice.call(selT.options).some(function (o) { return +o.value === pt; }) ? String(pt) : ''; }
        }
    }
    document.addEventListener('selectionchange', function () { clearTimeout(marcarAlineacion.t); marcarAlineacion.t = setTimeout(marcarAlineacion, 120); });
    // Tipo y tamaño de letra: se aplican al texto seleccionado (como en Word). El navegador solo sabe poner
    // <font face> y tamaños del 1 al 7: se pone el 7 de marca y se cambia por el tamaño en puntos.
    var FUENTES_CSS = {};
    Array.prototype.forEach.call(($('#mm-fuente') || { options: [] }).options, function (o) { if (o.value) FUENTES_CSS[o.value] = o.style.fontFamily || o.value; });
    function aplicarLetra(tipo, valor) {
        if (!valor) return;
        if (!ultimoRango) { estado('Seleccione primero el texto al que le quiere cambiar la letra'); return; }
        var s = window.getSelection(); s.removeAllRanges(); s.addRange(ultimoRango);
        var ed = ultimoRango.commonAncestorContainer;
        ed = ed && (ed.nodeType === 1 ? ed : ed.parentElement);
        ed = ed && ed.closest('.mm-edit');
        if (!ed) return;
        document.execCommand('styleWithCSS', false, false);
        if (tipo === 'fuente') document.execCommand('fontName', false, 'MMFUENTE');
        else document.execCommand('fontSize', false, '7');
        Array.prototype.forEach.call(ed.querySelectorAll(tipo === 'fuente' ? 'font[face="MMFUENTE"]' : 'font[size="7"]'), function (f) {
            var sp = document.createElement('span');
            if (tipo === 'fuente') sp.style.fontFamily = FUENTES_CSS[valor] || valor; else sp.style.fontSize = valor + 'pt';
            while (f.firstChild) sp.appendChild(f.firstChild);
            f.parentNode.replaceChild(sp, f);
            // lo de adentro que tenía otro tamaño u otro tipo de letra toma el nuevo
            Array.prototype.forEach.call(sp.querySelectorAll('span'), function (x) { if (tipo === 'fuente') x.style.fontFamily = ''; else x.style.fontSize = ''; });
        });
        ed.dispatchEvent(new Event('input', { bubbles: true }));
        marcarAlineacion();
    }
    ['fuente', 'tam'].forEach(function (k) {
        var sel = $('#mm-' + k); if (!sel) return;
        sel.addEventListener('change', function () { aplicarLetra(k === 'fuente' ? 'fuente' : 'tam', sel.value); });
    });

    // Color de letra y relleno (como en Word): sobre el texto seleccionado o sobre la celda de la tabla donde está el cursor
    var ultimaCelda = null, ultimoRango = null;
    document.addEventListener('focusin', function (ev) {
        if (!ev.target.closest) return;
        if (ev.target.closest('.mm-colorbtn')) return;
        var td = ev.target.closest('.mm-tabla td');
        ultimaCelda = td && td._celda ? td._celda : null;
    });
    document.addEventListener('selectionchange', function () {
        var s = window.getSelection();
        if (s && s.rangeCount && !s.isCollapsed) {
            var nodo = s.anchorNode && (s.anchorNode.nodeType === 1 ? s.anchorNode : s.anchorNode.parentElement);
            if (nodo && nodo.closest('.mm-edit')) { ultimoRango = s.getRangeAt(0).cloneRange(); ultimaCelda = null; }
        }
    });
    function aplicarColor(tipo, color) {
        if (ultimaCelda) {
            var c = ultimaCelda, b = c.b, k = c.i + '-' + c.j;
            b.estilos = b.estilos || {};
            var e = b.estilos[k] || {};
            if (color) e[tipo] = color; else delete e[tipo];
            if (Object.keys(e).length) b.estilos[k] = e; else delete b.estilos[k];
            if (tipo === 'f') c.td.style.background = color || ''; else c.td.style.color = color || '';
            cambio();
            return;
        }
        if (!ultimoRango) { estado('Seleccione un texto o haga clic en una celda'); return; }
        var s = window.getSelection(); s.removeAllRanges(); s.addRange(ultimoRango);
        document.execCommand('styleWithCSS', false, true);
        document.execCommand(tipo === 'c' ? 'foreColor' : 'hiliteColor', false, color || (tipo === 'c' ? '#000000' : 'transparent'));
        var ed = ultimoRango.commonAncestorContainer;
        ed = ed && (ed.nodeType === 1 ? ed : ed.parentElement);
        ed = ed && ed.closest('.mm-edit');
        if (ed) ed.dispatchEvent(new Event('input', { bubbles: true }));
    }
    $$('.mm-colorbtn').forEach(function (g) {
        var tipo = g.getAttribute('data-tipo'), barra = g.querySelector('.mm-barrita');
        var actual = tipo === 'c' ? '#dc2626' : '#fef08a';
        g.addEventListener('mousedown', function (e) { if (!e.target.matches('input')) e.preventDefault(); });
        g.querySelector('.mm-color-aplicar').addEventListener('click', function () { aplicarColor(tipo, actual); });
        g.querySelectorAll('[data-color]').forEach(function (m) {
            m.addEventListener('click', function () {
                var c = m.getAttribute('data-color');
                if (c) { actual = c; barra.style.background = c; }
                aplicarColor(tipo, c);
                var dd = window.bootstrap && bootstrap.Dropdown.getInstance(g.querySelector('.dropdown-toggle'));
                if (dd) dd.hide();
            });
        });
        g.querySelector('.mm-color-libre').addEventListener('change', function () {
            actual = this.value; barra.style.background = actual; aplicarColor(tipo, actual);
        });
    });

    // -------------------------------------------------------------------
    // Imágenes: pegar, arrastrar o subir
    // -------------------------------------------------------------------
    var destinoImagen = null;     // una pregunta, si la imagen es para ella
    function subirImagen(archivo, alListo) {
        estado('Subiendo imagen…');
        var f = new FormData();
        f.append('imagen', archivo, archivo.name || 'pegada.png');
        return fetch(CFG.imagen, { method: 'POST', credentials: 'same-origin', headers: { 'X-CSRFToken': CFG.csrf }, body: f })
            .then(function (r) { return r.json(); })
            .then(function (j) {
                if (!j.ok) { estado(j.error || 'No se pudo subir la imagen', true); return; }
                IMAGENES[j.id] = j.url;
                if (j.nube) {
                    $('#mm-nube-texto') && ($('#mm-nube-texto').textContent = j.nube.usado_mb + ' MB de ' + j.nube.cuota_mb + ' MB');
                }
                if (alListo) { alListo(j); return; }
                if (destinoImagen) { destinoImagen.imagen = j.id; destinoImagen = null; pintar(); cambio(); }
                else { var b = nuevo('imagen'); b.imagen = j.id; b.ancho = 60; b.pie = ''; insertar(b); }
            }).catch(function () { estado('No se pudo subir la imagen', true); });
    }
    function imagenesDe(lista) {
        return Array.prototype.filter.call(lista || [], function (f) { return f && f.type && f.type.indexOf('image/') === 0; });
    }
    $('#mm-archivo').addEventListener('change', function () {
        var archivos = imagenesDe(this.files);
        archivos.reduce(function (p, f) { return p.then(function () { return subirImagen(f); }); }, Promise.resolve());
        this.value = '';
    });
    document.addEventListener('paste', function (e) {
        var cd = e.clipboardData;
        if (!cd) return;
        var archivos = [];
        Array.prototype.forEach.call(cd.items || [], function (it) { if (it.kind === 'file' && it.type.indexOf('image/') === 0) archivos.push(it.getAsFile()); });
        if (archivos.length) {
            e.preventDefault();
            var b = activo && datos.bloques[indice(activo)];
            destinoImagen = b && (b.tipo === 'pregunta' || b.tipo === 'contexto') && !b.imagen ? b : null;
            archivos.reduce(function (p, f) { return p.then(function () { return subirImagen(f); }); }, Promise.resolve());
            return;
        }
        // Texto pegado de Word o de internet: solo el texto, sin estilos ajenos (las ecuaciones \( … \) se dibujan).
        if (e.target && e.target.isContentEditable) {
            e.preventDefault();
            pegarTexto(e.target, cd.getData('text/plain'));
        }
    });
    var hoja = $('#mm-hoja');
    hoja.addEventListener('dragover', function (e) { e.preventDefault(); hoja.classList.add('mm-soltar'); });
    hoja.addEventListener('dragleave', function () { hoja.classList.remove('mm-soltar'); });
    hoja.addEventListener('drop', function (e) {
        hoja.classList.remove('mm-soltar');
        var archivos = imagenesDe(e.dataTransfer && e.dataTransfer.files);
        if (!archivos.length) return;
        e.preventDefault();
        destinoImagen = null;
        archivos.reduce(function (p, f) { return p.then(function () { return subirImagen(f); }); }, Promise.resolve());
    });

    // -------------------------------------------------------------------
    // Acomodar: modo, columnas, letra
    // -------------------------------------------------------------------
    function pintarOpciones() {
        var o = datos.opciones;
        $$('#mm-modo [data-modo]').forEach(function (b) { b.classList.toggle('active', b.getAttribute('data-modo') === o.modo); });
        $$('#mm-columnas [data-col]').forEach(function (b) { b.classList.toggle('active', +b.getAttribute('data-col') === +o.columnas); });
        $('#mm-letra').value = o.letra; $('#mm-letra-v').textContent = o.letra;
        $('#mm-datos').checked = o.datos !== false; $('#mm-nombre').checked = o.nombre_estudiante !== false;
        var pub = $('#mm-publicar [name=modo]'); if (pub) pub.value = o.modo;
    }
    $$('#mm-modo [data-modo]').forEach(function (b) { b.addEventListener('click', function () { datos.opciones.modo = b.getAttribute('data-modo'); pintarOpciones(); cambio(); }); });
    $$('#mm-columnas [data-col]').forEach(function (b) { b.addEventListener('click', function () { datos.opciones.columnas = +b.getAttribute('data-col'); pintarOpciones(); cambio(); }); });
    $('#mm-letra').addEventListener('input', function () { datos.opciones.letra = +this.value; pintarOpciones(); cambio(); });
    // ---- Tamaño de hoja: carta, oficio, A4 o personalizado (mm, cm, pulgadas o píxeles) ----
    var PAPELES = {carta: [215.9, 279.4, 'Carta'], oficio: [215.9, 330.2, 'Oficio'], a4: [210, 297, 'A4']};
    var UNIDAD = {mm: 1, cm: 10, 'in': 25.4, px: 25.4 / 96};
    function papelMM() {
        var p = datos.opciones.papel || {tipo: 'carta'};
        if (PAPELES[p.tipo]) return PAPELES[p.tipo];
        var f = UNIDAD[p.unidad] || 10, a = parseFloat(String(p.ancho).replace(',', '.')), h = parseFloat(String(p.alto).replace(',', '.'));
        return [Math.min(600, Math.max(70, (a > 0 ? a : 21.59) * f)), Math.min(1200, Math.max(70, (h > 0 ? h : 27.94) * f)), 'Personalizado'];
    }
    function aplicarPapel() {
        var m = papelMM(), hoja = $('#mm-hoja'), px = 96 / 25.4;
        hoja.style.setProperty('--mm-ancho', Math.round(m[0] * px) + 'px');
        var ancho = hoja.clientWidth || m[0] * px;
        hoja.style.setProperty('--mm-alto', Math.round(ancho * m[1] / m[0]) + 'px');
        var cm = function (v) { return (Math.round(v) / 10).toLocaleString('es-CO', {maximumFractionDigits: 1}); };
        $('#mm-papel-etq').textContent = m[2] + ' · ' + cm(m[0]) + ' × ' + cm(m[1]) + ' cm · la raya azul marca, más o menos, dónde termina cada hoja';
    }
    function pintarPapel() {
        var p = datos.opciones.papel || {tipo: 'carta'};
        $('#mm-papel').value = PAPELES[p.tipo] || p.tipo === 'personalizado' ? p.tipo : 'carta';
        $('#mm-papel-pers').hidden = p.tipo !== 'personalizado';
        if (p.tipo === 'personalizado') { $('#mm-papel-ancho').value = p.ancho || ''; $('#mm-papel-alto').value = p.alto || ''; $('#mm-papel-unidad').value = p.unidad || 'cm'; }
        aplicarPapel();
    }
    $('#mm-papel').addEventListener('change', function () {
        var t = this.value, antes = papelMM();
        if (t === 'personalizado') {
            // arranca con la medida que tenía, en centímetros
            datos.opciones.papel = {tipo: t, unidad: 'cm', ancho: Math.round(antes[0]) / 10, alto: Math.round(antes[1]) / 10};
        } else datos.opciones.papel = {tipo: t};
        pintarPapel(); cambio();
    });
    ['#mm-papel-ancho', '#mm-papel-alto'].forEach(function (id) {
        $(id).addEventListener('input', function () {
            var p = datos.opciones.papel; if (!p || p.tipo !== 'personalizado') return;
            p[id === '#mm-papel-ancho' ? 'ancho' : 'alto'] = this.value; aplicarPapel(); cambio();
        });
    });
    $('#mm-papel-unidad').addEventListener('change', function () {
        // al cambiar la unidad se convierte la medida (la hoja sigue del mismo tamaño)
        var p = datos.opciones.papel; if (!p || p.tipo !== 'personalizado') return;
        var m = papelMM(), f = UNIDAD[this.value], r = function (v) { return Math.round(v / f * 100) / 100; };
        p.unidad = this.value; p.ancho = r(m[0]); p.alto = r(m[1]);
        pintarPapel(); cambio();
    });
    window.addEventListener('resize', aplicarPapel);
    pintarPapel();
    // ---- El editor ocupa toda la pestaña; el botón ⛶ pone además pantalla completa ----
    document.body.classList.add('mm-completo');
    var bPant = $('#mm-pantalla');
    if (bPant) bPant.addEventListener('click', function () {
        if (document.fullscreenElement) document.exitFullscreen(); else if (document.documentElement.requestFullscreen) document.documentElement.requestFullscreen();
    });
    document.addEventListener('fullscreenchange', function () {
        if (bPant) bPant.innerHTML = document.fullscreenElement ? '<i class="fas fa-compress"></i>' : '<i class="fas fa-expand"></i>';
        aplicarPapel();
    });
    // Color de los títulos, franjas y recuadros del documento
    var selColor = window.MMColores && MMColores.iniciar('mm-colores', datos.opciones.color || '#1f3a68', function (c) {
        datos.opciones.color = c; document.documentElement.style.setProperty('--mm-doc', c); cambio();
    });
    // Color por área: al escribir el área, el documento toma el color que el docente le asignó en «Mi encabezado»
    var reglasColor = [];
    try { reglasColor = JSON.parse(document.getElementById('mm-colores-area').textContent) || []; } catch (e) { /* sin reglas */ }
    if (selColor && reglasColor.length) $('#mm-area').addEventListener('change', function () {
        var c = MMColores.regla(reglasColor, this.value);
        if (c && c !== datos.opciones.color) { datos.opciones.color = c; selColor.poner(c); document.documentElement.style.setProperty('--mm-doc', c); cambio(); }
    });
    document.documentElement.style.setProperty('--mm-doc', datos.opciones.color || '#1f3a68');
    $('#mm-datos').addEventListener('change', function () { datos.opciones.datos = this.checked; cambio(); });
    // Cuadernillo: portada y datos de la sesión
    var CAMPOS_CUAD = ['sesion', 'duracion', 'horario', 'aviso', 'fin'];
    CAMPOS_CUAD.forEach(function (k) {
        var c = $('#mm-c-' + k);
        if (!c) return;
        c.value = datos.opciones[k] || '';
        c.addEventListener('input', function () { datos.opciones[k] = c.value; cambio(); });
    });
    var portada = $('#mm-c-portada');
    if (portada) {
        portada.checked = !!datos.opciones.portada;
        portada.addEventListener('change', function () { datos.opciones.portada = portada.checked; cambio(); });
    }
    $('#mm-nombre').addEventListener('change', function () { datos.opciones.nombre_estudiante = this.checked; cambio(); });

    $('#mm-contar').addEventListener('click', function () {
        var out = $('#mm-paginas');
        out.textContent = 'Contando…';
        guardar().then(function () { return fetch(CFG.paginas, { credentials: 'same-origin' }); })
            .then(function (r) { return r.json(); })
            .then(function (p) {
                out.innerHTML = '';
                out.appendChild(el('div', { text: 'Normal: ' + p.normal + ' · Compacto: ' + p.compacto + ' · Máximo ahorro: ' + p.maximo + ' página(s)' }));
                var copias = el('input', { type: 'number', min: '1', max: '200', value: '35', class: 'form-control form-control-sm d-inline-block', style: 'width:70px' });
                var res = el('div', { class: 'fw-semibold mt-1' });
                function calcular() {
                    var c = Math.max(1, +copias.value || 1);
                    var ahorro = (p.normal - p.maximo) * c;
                    res.textContent = ahorro > 0 ? 'Con máximo ahorro se ahorran ' + ahorro + ' hojas para ' + c + ' copias.' : 'Ya está en el mínimo de páginas.';
                }
                copias.addEventListener('input', calcular);
                out.appendChild(el('div', { class: 'mt-1' }, [el('span', { text: 'Copias: ' }), copias]));
                out.appendChild(res);
                calcular();
            }).catch(function () { out.textContent = 'No se pudo contar.'; });
    });

    // -------------------------------------------------------------------
    // Vista previa, descargas y nube del docente
    // -------------------------------------------------------------------
    // Vista previa e impresión (materiales/impresion.js): primero se guarda y luego se arma el PDF
    var IMP = window.ImpresionMM({ pdf: CFG.pdf });
    function abrirPrevia(imp) {
        guardar().then(function () {
            IMP.cargar(imp);
            if (window.bootstrap) bootstrap.Modal.getOrCreateInstance($('#mm-previa')).show(); else window.open(CFG.pdf, '_blank');
        });
    }
    $('#mm-ver').addEventListener('click', function () { abrirPrevia(IMP.actual()); });
    $$('.mm-pv-abre').forEach(function (b) { b.addEventListener('click', function () { abrirPrevia(b.dataset.imp); }); });
    ['#mm-pdf', '#mm-word'].forEach(function (s) {
        $(s).addEventListener('click', function (e) {
            e.preventDefault();
            var url = this.href;
            guardar().then(function () { location.href = url; });
        });
    });
    $$('.mm-guardar-antes').forEach(function (a) {
        a.addEventListener('click', function (e) { e.preventDefault(); var url = a.href; guardar().then(function () { location.href = url; }); });
    });
    $$('.mm-form-guardar').forEach(function (f) {
        f.addEventListener('submit', function (e) { e.preventDefault(); guardar().then(function () { f.submit(); }); });
    });
    var formPub = $('#mm-publicar');
    if (formPub) formPub.addEventListener('submit', function (e) {
        e.preventDefault();
        guardar().then(function () { formPub.submit(); });
    });

    var NOMBRE_NUBE = { google: 'Google Drive', onedrive: 'OneDrive' };
    var CARPETA = 'mcolegio-materiales';
    var esperando = null;
    function token(p) {
        try { var t = JSON.parse(sessionStorage.getItem('cu-token-' + p) || 'null'); return t && t.expira > Date.now() ? t.token : null; }
        catch (e) { return null; }
    }
    function recibirPermiso(d) {
        if (!d || (d.tipo !== 'token' && d.tipo !== 'error')) return;
        if (d.tipo === 'error') { estado('No se conectó ' + NOMBRE_NUBE[d.proveedor] + ': ' + d.error, true); return; }
        try { sessionStorage.setItem('cu-token-' + d.proveedor, JSON.stringify({ token: d.token, expira: d.expira })); } catch (e) {}
        if (esperando) { var f = esperando; esperando = null; f(); }
    }
    try { new BroadcastChannel('mcolegio-nube').onmessage = function (ev) { recibirPermiso(ev.data); }; } catch (e) {}
    window.addEventListener('message', function (ev) { if (ev.origin === location.origin) recibirPermiso(ev.data); });
    function api(url, opciones, p) {
        opciones = opciones || {};
        opciones.headers = Object.assign({ Authorization: 'Bearer ' + token(p) }, opciones.headers || {});
        return fetch(url, opciones).then(function (r) {
            if (!r.ok) throw new Error(NOMBRE_NUBE[p] + ' respondió ' + r.status);
            return r;
        });
    }
    function carpetaGoogle() {
        var q = encodeURIComponent("name='" + CARPETA + "' and mimeType='application/vnd.google-apps.folder' and trashed=false");
        return api('https://www.googleapis.com/drive/v3/files?q=' + q + '&fields=files(id)', {}, 'google')
            .then(function (r) { return r.json(); })
            .then(function (d) {
                if (d.files && d.files.length) return d.files[0].id;
                return api('https://www.googleapis.com/drive/v3/files?fields=id', {
                    method: 'POST', headers: { 'Content-Type': 'application/json' },
                    body: JSON.stringify({ name: CARPETA, mimeType: 'application/vnd.google-apps.folder' })
                }, 'google').then(function (r) { return r.json(); }).then(function (f) { return f.id; });
            });
    }
    function subir(p, blob, nombre) {
        if (p === 'google') {
            return carpetaGoogle().then(function (carpeta) {
                var cuerpo = new FormData();
                cuerpo.append('metadata', new Blob([JSON.stringify({ name: nombre, parents: [carpeta] })], { type: 'application/json' }));
                cuerpo.append('file', blob);
                return api('https://www.googleapis.com/upload/drive/v3/files?uploadType=multipart&fields=id', { method: 'POST', body: cuerpo }, 'google');
            });
        }
        return api('https://graph.microsoft.com/v1.0/me/drive/root:/' + CARPETA + '/' + encodeURIComponent(nombre) +
                   ':/content?@microsoft.graph.conflictBehavior=rename',
                   { method: 'PUT', headers: { 'Content-Type': blob.type || 'application/octet-stream' }, body: blob }, 'onedrive');
    }
    function guardarEnNube(p, formato) {
        if (!token(p)) {
            esperando = function () { guardarEnNube(p, formato); };
            window.open(CFG.ayudante.replace('PROV', p), 'mm-nube', 'width=520,height=680');
            estado('Conecte su ' + NOMBRE_NUBE[p] + ' en la ventana que se abrió…');
            return;
        }
        var url = formato === 'word' ? CFG.word : CFG.pdf + '?descargar=1';
        var nombre = ($('#mm-titulo').value || 'material').replace(/[\\/:*?"<>|]/g, '').slice(0, 60) + (formato === 'word' ? '.docx' : '.pdf');
        estado('Guardando en ' + NOMBRE_NUBE[p] + '…');
        guardar().then(function () { return fetch(url, { credentials: 'same-origin' }); })
            .then(function (r) { if (!r.ok) throw new Error('No se pudo generar el archivo'); return r.blob(); })
            .then(function (blob) { return subir(p, blob, nombre); })
            .then(function () { estado('Copia guardada en ' + NOMBRE_NUBE[p] + ' · carpeta ' + CARPETA); })
            .catch(function (e) { estado(e.message, true); });
    }
    $$('[data-nube]').forEach(function (b) {
        b.addEventListener('click', function () { guardarEnNube(b.getAttribute('data-nube'), b.getAttribute('data-formato')); });
    });

    // -------------------------------------------------------------------
    // Hoja sobre un PDF (estilo Liveworksheets): cada página se vuelve una imagen con campos encima
    // -------------------------------------------------------------------
    var PDFJS = 'https://cdnjs.cloudflare.com/ajax/libs/pdf.js/3.11.174/';
    function cargarPdfJs() {
        if (window.pdfjsLib) return Promise.resolve(window.pdfjsLib);
        return new Promise(function (ok, mal) {
            var s = document.createElement('script');
            s.src = PDFJS + 'pdf.min.js';
            s.onload = function () { window.pdfjsLib.GlobalWorkerOptions.workerSrc = PDFJS + 'pdf.worker.min.js'; ok(window.pdfjsLib); };
            s.onerror = function () { mal(new Error('No se pudo abrir el lector de PDF. Revise la conexión.')); };
            document.head.appendChild(s);
        });
    }
    function paginasDelPdf(archivo) {
        return cargarPdfJs().then(function (lib) { return archivo.arrayBuffer().then(function (buf) { return lib.getDocument({ data: buf }).promise; }); })
            .then(function (pdf) {
                var total = Math.min(pdf.numPages, 30), blobs = [];
                if (pdf.numPages > 30) estado('El PDF tiene ' + pdf.numPages + ' páginas: se toman las primeras 30.', true);
                var cadena = Promise.resolve();
                for (var k = 1; k <= total; k++) (function (k) {
                    cadena = cadena.then(function () { return pdf.getPage(k); }).then(function (pagina) {
                        estado('Preparando la página ' + k + ' de ' + total + '…');
                        var base = pagina.getViewport({ scale: 1 });
                        var vista = pagina.getViewport({ scale: Math.min(3, 1500 / base.width) });
                        var lienzo = document.createElement('canvas');
                        lienzo.width = Math.round(vista.width); lienzo.height = Math.round(vista.height);
                        var ctx = lienzo.getContext('2d');
                        ctx.fillStyle = '#fff'; ctx.fillRect(0, 0, lienzo.width, lienzo.height);
                        return pagina.render({ canvasContext: ctx, viewport: vista }).promise.then(function () {
                            return new Promise(function (ok) { lienzo.toBlob(function (b) { blobs.push(new File([b], 'pagina-' + k + '.jpg', { type: 'image/jpeg' })); ok(); }, 'image/jpeg', 0.88); });
                        });
                    });
                })(k);
                return cadena.then(function () { return blobs; });
            });
    }
    function nuevaHoja(imagenId) {
        return { id: id(), tipo: 'pregunta', modo: 'hoja', enunciado: '', imagen: imagenId, campos: [], puntos: 1, lineas: 0 };
    }
    $('#mm-archivo-hoja').addEventListener('change', function () {
        var archivos = Array.prototype.slice.call(this.files || []);
        this.value = '';
        if (!archivos.length) return;
        var listas = archivos.reduce(function (p, f) {
            return p.then(function (acum) {
                if (f.type === 'application/pdf' || /\.pdf$/i.test(f.name)) return paginasDelPdf(f).then(function (ps) { return acum.concat(ps); });
                if (f.type.indexOf('image/') === 0) return acum.concat([f]);
                return acum;
            });
        }, Promise.resolve([]));
        listas.then(function (paginas) {
            var hechas = 0;
            return paginas.reduce(function (p, f) {
                return p.then(function () {
                    return subirImagen(f, function (j) {
                        hechas++;
                        estado('Página ' + hechas + ' de ' + paginas.length + ' lista');
                        var b = nuevaHoja(j.id);
                        var i = activo ? indice(activo) : -1;
                        datos.bloques.splice(i < 0 ? datos.bloques.length : i + 1, 0, b);
                        activo = b.id;
                    });
                });
            }, Promise.resolve()).then(function () { pintar(); cambio(); });
        }).catch(function (e) { estado(e.message || 'No se pudo leer el archivo', true); });
    });

    // -------------------------------------------------------------------
    // Banco de preguntas
    // -------------------------------------------------------------------
    function postJSON(url, cuerpo) {
        return fetch(url, { method: 'POST', credentials: 'same-origin', headers: { 'Content-Type': 'application/json', 'X-CSRFToken': CFG.csrf },
            body: JSON.stringify(cuerpo) }).then(function (r) { return r.json(); });
    }
    function guardarEnBanco(b) {
        var tema = window.prompt('Tema de la pregunta (para encontrarla después):', '');
        if (tema === null) return;
        var compartir = CFG.colegio && window.confirm('¿Compartirla con los docentes del colegio?');
        postJSON(CFG.banco.guardar, { bloque: b, area: $('#mm-area').value, grado: $('#mm-grado').value, tema: tema, compartida: !!compartir })
            .then(function (j) { estado(j.ok ? j.mensaje : (j.error || 'No se pudo guardar'), !j.ok); })
            .catch(function () { estado('No se pudo guardar en el banco', true); });
    }
    function abrirBanco() {
        var modal = $('#mm-banco');
        $('#mm-banco-area').value = $('#mm-banco-area').value || $('#mm-area').value;
        buscarBanco();
        if (window.bootstrap) new bootstrap.Modal(modal).show();
    }
    var esperaBanco = null;
    function buscarBanco() {
        var lista = $('#mm-banco-lista');
        var q = new URLSearchParams({ q: $('#mm-banco-q').value, area: $('#mm-banco-area').value, grado: $('#mm-banco-grado').value,
            modo: $('#mm-banco-modo').value, alcance: $('#mm-banco-alcance') ? $('#mm-banco-alcance').value : '' });
        lista.innerHTML = '<div class="text-muted small p-2">Buscando…</div>';
        fetch(CFG.banco.buscar + '?' + q.toString(), { credentials: 'same-origin' }).then(function (r) { return r.json(); }).then(function (j) {
            lista.innerHTML = '';
            if (!j.preguntas.length) { lista.appendChild(el('div', { class: 'text-muted small p-2', text: 'No hay preguntas con esa búsqueda. Guarde preguntas con el botón «Guardar en el banco» de cada pregunta.' })); return; }
            j.preguntas.forEach(function (p) {
                lista.appendChild(el('div', { class: 'mm-banco-item d-flex gap-2 align-items-start' }, [
                    el('div', { class: 'flex-grow-1' }, [el('div', { text: p.resumen }),
                        el('div', { class: 'small text-muted', text: [p.modo, p.area, p.grado && 'Grado ' + p.grado, p.tema, p.mia ? '' : 'de ' + p.autor, p.imagen ? 'con imagen' : ''].filter(Boolean).join(' · ') })]),
                    el('button', { type: 'button', class: 'btn btn-sm mm-oro', text: 'Insertar', onclick: function (ev) {
                        var boton = ev.currentTarget; boton.disabled = true;
                        postJSON(CFG.banco.usar, { id: p.id }).then(function (r) {
                            boton.disabled = false;
                            if (!r.ok) { estado(r.error || 'No se pudo insertar', true); return; }
                            Object.keys(r.imagenes || {}).forEach(function (k) { IMAGENES[k] = r.imagenes[k]; });
                            insertar(r.bloque);
                            boton.textContent = 'Insertada ✔';
                        });
                    } })]));
            });
        }).catch(function () { lista.innerHTML = '<div class="text-danger small p-2">No se pudo buscar.</div>'; });
    }
    ['#mm-banco-q', '#mm-banco-area', '#mm-banco-grado'].forEach(function (s) {
        var x = $(s); if (x) x.addEventListener('input', function () { clearTimeout(esperaBanco); esperaBanco = setTimeout(buscarBanco, 400); });
    });
    ['#mm-banco-modo', '#mm-banco-alcance'].forEach(function (s) { var x = $(s); if (x) x.addEventListener('change', buscarBanco); });
    var todas = $('#mm-banco-todas');
    if (todas) todas.addEventListener('click', function () {
        var tema = window.prompt('Tema para todas las preguntas de este documento (opcional):', '');
        if (tema === null) return;
        var compartir = CFG.colegio && window.confirm('¿Compartirlas con los docentes del colegio?');
        guardar().then(function () { return postJSON(CFG.banco.guardar, { documento: CFG.doc, tema: tema, compartida: !!compartir }); })
            .then(function (j) { estado(j.ok ? j.mensaje : (j.error || 'No se pudo guardar'), !j.ok); buscarBanco(); });
    });

    // -------------------------------------------------------------------
    // Asistente con IA: acciones fijas con su costo en créditos
    // -------------------------------------------------------------------
    var MED = JSON.parse((document.getElementById('mm-medidor-datos') || {}).textContent || '{}');
    var COSTOS = JSON.parse((document.getElementById('mm-ia-costos') || {}).textContent || '{}');
    var iaAccion = 'guia';
    function costoIA() {
        if (iaAccion === 'actividad') {
            var tipo = $('[data-form="actividad"] [data-c="tipo"]').value;
            if (tipo === 'sopa' || tipo === 'crucigrama') return 2;
            return (+$('[data-form="actividad"] [data-c="cantidad"]').value || 10) <= 10 ? 5 : 8;
        }
        return COSTOS[iaAccion] || 1;
    }
    function disponibles() { return (MED.dia || 0) + (MED.mes || 0) + (MED.extra || 0); }
    function pintarMedidor(m) {
        if (m) MED = m;
        $$('#mm-medidor [data-m]').forEach(function (x) { x.textContent = MED[x.getAttribute('data-m')]; });
        var extra = $('#mm-medidor [data-m="extra"]');
        if (extra) extra.parentNode.classList.toggle('d-none', !MED.extra);
        var c = costoIA(), quedan = disponibles();
        var t = 'Usa ' + c + ' crédito' + (c === 1 ? '' : 's') + ' · ';
        if (MED.dia >= c || MED.mes >= c || MED.extra >= c) t += 'le quedan ' + (quedan - c);
        else t += 'no le alcanzan los créditos; con su saldo vale $' + (c * CFG.pesosCredito).toLocaleString('es-CO') + ' (saldo $' + (MED.saldo || 0).toLocaleString('es-CO') + ')';
        var out = $('#mm-ia-costo'); if (out) out.textContent = t;
    }
    function elegirIA(accion) {
        iaAccion = accion;
        $$('#mm-ia-acciones [data-ia]').forEach(function (b) {
            var si = b.getAttribute('data-ia') === accion;
            b.classList.toggle('btn-primary', si); b.classList.toggle('btn-outline-primary', !si);
        });
        $$('.mm-ia-form').forEach(function (f) { f.classList.toggle('d-none', f.getAttribute('data-form') !== accion); });
        $('#mm-ia-resultado').innerHTML = '';
        pintarMedidor();
    }
    $$('#mm-ia-acciones [data-ia]').forEach(function (b) { b.addEventListener('click', function () { elegirIA(b.getAttribute('data-ia')); }); });
    $$('.mm-ia-form [data-c]').forEach(function (x) { x.addEventListener('input', function () { pintarMedidor(); }); x.addEventListener('change', function () { pintarMedidor(); }); });
    var abrirIA = $('#mm-ia-abrir');
    if (abrirIA) abrirIA.addEventListener('click', function () {
        var tema = $('[data-form="guia"] [data-c="tema"]');
        if (tema && !tema.value) tema.value = $('#mm-titulo').value;
        pintarMedidor();
        if (window.bootstrap) new bootstrap.Modal($('#mm-ia')).show();
    });
    function datosIA() {
        var d = { grado: $('#mm-grado').value, area: $('#mm-area').value, documento: CFG.doc, indicaciones: $('#mm-ia-extra').value };
        $$('[data-form="' + iaAccion + '"] [data-c]').forEach(function (x) { d[x.getAttribute('data-c')] = x.value; });
        if (iaAccion === 'piar') d.ajustes = $$('[data-form="piar"] [data-ajuste]').filter(function (x) { return x.checked; }).map(function (x) { return x.getAttribute('data-ajuste'); });
        return d;
    }
    function insertarVarios(lista) {
        var i = activo ? indice(activo) : -1;
        var pos = i < 0 ? datos.bloques.length : i + 1;
        lista.forEach(function (b, k) { datos.bloques.splice(pos + k, 0, b); });
        if (lista.length) activo = lista[lista.length - 1].id;
        pintar(); cambio();
    }
    function mostrarCambios(cambios) {
        var caja = $('#mm-ia-resultado');
        caja.innerHTML = '';
        if (!cambios.length) { caja.appendChild(el('div', { class: 'alert alert-success small', text: 'No encontró nada que corregir.' })); return; }
        function aplicar(c) {
            var b = datos.bloques[indice(c.id)];
            if (!b) return;
            if (c.campo.indexOf('opciones.') === 0) b.opciones[+c.campo.split('.')[1]] = c.corregido;
            else b[c.campo] = c.corregido;
        }
        caja.appendChild(el('div', { class: 'd-flex justify-content-between align-items-center mb-2' }, [
            el('b', { class: 'small', text: cambios.length + ' corrección(es) sugerida(s)' }),
            el('button', { type: 'button', class: 'btn btn-sm btn-success', text: 'Aceptar todas', onclick: function () {
                cambios.forEach(aplicar); pintar(); cambio(); caja.innerHTML = '<div class="alert alert-success small">Correcciones aplicadas.</div>'; } })]));
        cambios.forEach(function (c) {
            var fila = el('div', { class: 'mm-cambio small' }, [
                el('div', {}, [el('del', { text: c.original.replace(/<[^>]+>/g, ' ') })]),
                el('div', {}, [el('ins', { text: c.corregido.replace(/<[^>]+>/g, ' ') })]),
                c.motivo ? el('div', { class: 'text-muted', text: c.motivo }) : null]);
            fila.appendChild(el('button', { type: 'button', class: 'btn btn-sm btn-outline-success mt-1', text: 'Aceptar', onclick: function () {
                aplicar(c); pintar(); cambio(); fila.remove(); } }));
            caja.appendChild(fila);
        });
    }
    function generarIA(usarSaldo) {
        var boton = $('#mm-ia-generar'), caja = $('#mm-ia-resultado');
        var cuerpo = datosIA(); cuerpo.usar_saldo = !!usarSaldo;
        boton.disabled = true;
        caja.innerHTML = '<div class="small text-muted"><span class="spinner-border spinner-border-sm me-1"></span>La IA está trabajando… puede tardar hasta un minuto.</div>';
        guardar().then(function () { return postJSON(CFG.ia.replace('ACCION', iaAccion), cuerpo); }).then(function (j) {
            boton.disabled = false;
            if (j.medidor) pintarMedidor(j.medidor);
            if (!j.ok) {
                caja.innerHTML = '';
                if (j.sin_creditos && j.puede_saldo && window.confirm(j.error + '\n\n¿Usar su saldo?')) { generarIA(true); return; }
                caja.appendChild(el('div', { class: 'alert alert-warning small' }, [el('span', { text: j.error || 'No se pudo.' }), j.sin_creditos ? el('a', { href: '/materiales/creditos/', class: 'ms-1', text: 'Mis créditos' }) : null]));
                return;
            }
            if (j.redirect) { estado(j.mensaje || 'Listo'); location.href = j.redirect; return; }
            if (j.cambios) { mostrarCambios(j.cambios); return; }
            if (j.reemplazar) {
                datos.bloques = j.reemplazar; pintar(); cambio();
                caja.innerHTML = '<div class="alert alert-success small">Listo: la IA llenó ' + (j.llenas || 0) + ' celda(s) vacía(s). Revíselas y ajuste lo que quiera.</div>';
                return;
            }
            if (j.bloques) {
                insertarVarios(j.bloques);
                caja.innerHTML = '<div class="alert alert-success small">Listo: ' + j.bloques.length + ' bloque(s) agregados al documento. Revíselos antes de usarlos.</div>';
                setTimeout(function () { var m = window.bootstrap && bootstrap.Modal.getInstance($('#mm-ia')); if (m) m.hide(); }, 1200);
            }
        }).catch(function () { boton.disabled = false; caja.innerHTML = '<div class="alert alert-danger small">No hubo respuesta. Revise la conexión.</div>'; });
    }
    var botonIA = $('#mm-ia-generar');
    if (botonIA) botonIA.addEventListener('click', function () { generarIA(false); });

    // -------------------------------------------------------------------
    // Deshacer y rehacer (todo el documento: textos, bloques, opciones…)
    // Cada cambio deja una «foto»; lo que se escribe seguido queda en una sola.
    // -------------------------------------------------------------------
    var historial = [], futuro = [], foto = null, esperaFoto = null, restaurando = false, tipoActual = CFG.tipo || 'libre';
    var btnDeshacer = $('#mm-deshacer'), btnRehacer = $('#mm-rehacer');
    function fotoActual() { return JSON.stringify({ bloques: datos.bloques, opciones: datos.opciones, anotaciones: datos.anotaciones || [], tipo: tipoActual }); }
    function botonesHist() {
        if (btnDeshacer) btnDeshacer.disabled = !(historial.length || esperaFoto);
        if (btnRehacer) btnRehacer.disabled = !futuro.length;
    }
    function anotar() {
        if (restaurando || foto == null) return;
        clearTimeout(esperaFoto);
        esperaFoto = setTimeout(cerrarFoto, 700);
        botonesHist();
    }
    function cerrarFoto() {
        clearTimeout(esperaFoto); esperaFoto = null;
        var f = fotoActual();
        if (f !== foto) { historial.push(foto); if (historial.length > 100) historial.shift(); foto = f; futuro = []; }
        botonesHist();
    }
    function restaurar(f) {
        restaurando = true;
        var d = JSON.parse(f);
        datos.bloques = d.bloques; datos.opciones = d.opciones; datos.anotaciones = d.anotaciones || []; foto = f;
        if (d.tipo && d.tipo !== tipoActual) { tipoActual = d.tipo; pintarTipo(); }
        pintarOpciones(); pintar(); cambio();
        document.dispatchEvent(new Event('mm-restaurado'));
        restaurando = false;
        botonesHist();
    }
    function deshacer() { cerrarFoto(); if (!historial.length) return; futuro.push(foto); restaurar(historial.pop()); estado('Deshecho · guardando…'); }
    function rehacer() { cerrarFoto(); if (!futuro.length) return; historial.push(foto); restaurar(futuro.pop()); estado('Rehecho · guardando…'); }
    // -------------------------------------------------------------------
    // Plantillas: cambiar el documento a otra plantilla, o agregar sus secciones al final.
    // Es un cambio más de la hoja: queda en el historial y Ctrl+Z lo quita.
    // -------------------------------------------------------------------
    function pintarTipo() {
        var llenar = $('#mm-ia-acciones [data-ia="llenar"]');
        if (llenar) llenar.classList.toggle('d-none', (CFG.formatos || []).indexOf(tipoActual) < 0);
        var cuad = $('#mm-cuad-panel');
        if (cuad) {
            cuad.classList.toggle('d-none', tipoActual !== 'cuadernillo');
            ['sesion', 'duracion', 'horario', 'aviso', 'fin'].forEach(function (k) { var c = $('#mm-c-' + k); if (c) c.value = datos.opciones[k] || ''; });
            var p = $('#mm-c-portada'); if (p) p.checked = !!datos.opciones.portada;
        }
    }
    var modalPl = $('#mm-plantillas');
    if (modalPl) {
        var btnPl = $('#mm-pl-aplicar'), errPl = $('#mm-pl-error');
        modalPl.addEventListener('change', function () { btnPl.disabled = !modalPl.querySelector('input[name=mm-pl]:checked'); });
        modalPl.addEventListener('show.bs.modal', function () { errPl.textContent = ''; });
        btnPl.addEventListener('click', function () {
            var op = modalPl.querySelector('input[name=mm-pl]:checked');
            if (!op) return;
            var agregar = modalPl.querySelector('input[name=mm-pl-modo]:checked').value === 'agregar';
            var cuerpo = new FormData();
            cuerpo.append('tipo', op.value);
            if (op.getAttribute('data-base')) cuerpo.append('base', op.getAttribute('data-base'));
            btnPl.disabled = true; errPl.textContent = '';
            fetch(CFG.plantilla, { method: 'POST', body: cuerpo, credentials: 'same-origin', headers: { 'X-CSRFToken': CFG.csrf } })
                .then(function (r) { return r.json(); })
                .then(function (p) {
                    if (!p.ok) throw new Error(p.error || 'No se pudo traer la plantilla.');
                    cerrarFoto();                          // lo de antes queda como un paso de deshacer
                    if (agregar) {
                        datos.bloques = datos.bloques.concat(p.bloques);
                    } else {
                        // Se queda lo que es del documento y no de la plantilla: su color y su tamaño de hoja
                        var o = p.opciones || {};
                        if (datos.opciones.color) o.color = datos.opciones.color;
                        if (datos.opciones.papel) o.papel = datos.opciones.papel;
                        datos.bloques = p.bloques; datos.opciones = o; datos.anotaciones = [];
                        tipoActual = p.tipo;
                    }
                    pintarOpciones(); pintarTipo(); pintar(); cambio(); cerrarFoto();
                    document.dispatchEvent(new Event('mm-restaurado'));
                    if (window.bootstrap) bootstrap.Modal.getOrCreateInstance(modalPl).hide();
                    estado((agregar ? 'Secciones de «' + p.nombre + '» agregadas' : 'Ahora con la plantilla «' + p.nombre + '»') + ' · Ctrl+Z para deshacer');
                    if (agregar) { var ult = caja.querySelector('[data-id="' + p.bloques[0].id + '"]'); if (ult) ult.scrollIntoView({ behavior: 'smooth', block: 'start' }); }
                    else window.scrollTo({ top: 0, behavior: 'smooth' });
                })
                .catch(function (e) { errPl.textContent = e.message || 'No se pudo traer la plantilla. Revise la conexión.'; })
                .then(function () { btnPl.disabled = false; });
        });
    }
    if (btnDeshacer) { btnDeshacer.addEventListener('mousedown', function (e) { e.preventDefault(); }); btnDeshacer.addEventListener('click', deshacer); }
    if (btnRehacer) { btnRehacer.addEventListener('mousedown', function (e) { e.preventDefault(); }); btnRehacer.addEventListener('click', rehacer); }
    document.addEventListener('keydown', function (e) {
        if (!(e.ctrlKey || e.metaKey) || e.altKey) return;
        var t = e.target;
        if (t.closest && (t.closest('.modal') || t.closest('#mm-titulo, #mm-area, #mm-grado, #mm-periodo'))) return;   // ahí, el de siempre
        var k = (e.key || '').toLowerCase();
        if (k === 'z' && !e.shiftKey) { e.preventDefault(); deshacer(); }
        else if (k === 'y' || (k === 'z' && e.shiftKey)) { e.preventDefault(); rehacer(); }
    });

    // -------------------------------------------------------------------
    // Cortar, copiar y pegar (botones; con el teclado funcionan Ctrl+X, Ctrl+C y Ctrl+V)
    // Al copiar, las ecuaciones viajan como \( … \) y al pegarlas se vuelven a dibujar.
    // -------------------------------------------------------------------
    function enElEditor(n) { n = n && n.nodeType === 3 ? n.parentNode : n; return !!(n && n.closest && n.closest('.mm-bloque')); }
    function copiarConEcuaciones(e) {
        var s = window.getSelection();
        if (!s.rangeCount || !enElEditor(s.anchorNode) || !e.clipboardData) return;
        var d = document.createElement('div');
        d.appendChild(s.getRangeAt(0).cloneContents());
        if (!d.querySelector('.mm-eqv')) return;
        e.clipboardData.setData('text/plain', EQ.aTexto(d, true));
        e.preventDefault();
        if (e.type === 'cut') document.execCommand('delete');
    }
    document.addEventListener('copy', copiarConEcuaciones);
    document.addEventListener('cut', copiarConEcuaciones);
    function pegarTexto(destino, texto) {
        if (destino && destino.isContentEditable) {
            document.execCommand('insertText', false, texto);
            var ed = destino.closest('[contenteditable="true"]') || destino;
            if (texto.indexOf('\\(') >= 0 && EQ.aVista(ed)) ed.dispatchEvent(new Event('input', { bubbles: true }));
        } else if (destino && (destino.tagName === 'TEXTAREA' || (destino.tagName === 'INPUT' && destino.type === 'text'))) {
            destino.setRangeText(texto, destino.selectionStart, destino.selectionEnd, 'end');
            destino.dispatchEvent(new Event('input', { bubbles: true }));
        }
    }
    $$('.mm-porta').forEach(function (b) {
        b.addEventListener('mousedown', function (e) { e.preventDefault(); });          // que no se pierda la selección
        b.addEventListener('click', function () {
            var accion = b.getAttribute('data-porta'), destino = document.activeElement;
            if (accion !== 'paste') {
                if (!document.execCommand(accion)) alert('Seleccione primero el texto. También puede usar Ctrl+' + (accion === 'copy' ? 'C' : 'X') + '.');
                return;
            }
            if (!enElEditor(destino) && !(destino && /^mm-(titulo|area|grado|periodo)$/.test(destino.id))) { alert('Haga clic primero donde quiere pegar.'); return; }
            if (!navigator.clipboard || !navigator.clipboard.readText) { alert('Este navegador no deja pegar con el botón: use Ctrl+V (en el celular, mantenga presionado y «Pegar»).'); return; }
            navigator.clipboard.readText().then(function (t) { if (t) pegarTexto(destino, t); })
                .catch(function () { alert('El navegador no dio permiso para leer el portapapeles. Use Ctrl+V (en el celular, mantenga presionado y «Pegar»).'); });
        });
    });

    // ¿Quedaron cambios hechos sin conexión en este equipo? Se recuperan y se suben
    (function () {
        var b = borrador();
        if (!b || !b.cuerpo) {
            // Sin cambios pendientes: si la copia del equipo es más nueva que la página (abierta sin conexión), se usa
            try { b = JSON.parse(localStorage.getItem(LLAVE_COPIA) || 'null'); } catch (e) { b = null; }
            if (b && b.cuerpo && b.cuerpo.contenido && b.cuerpo.version > CFG.version) {
                var k = b.cuerpo; datos.bloques = k.contenido.bloques || []; datos.opciones = Object.assign(datos.opciones, k.contenido.opciones || {});
                datos.anotaciones = k.contenido.anotaciones || []; CFG.version = k.version;
                ['titulo', 'area', 'asignatura', 'grado', 'periodo'].forEach(function (x) { var e = $('#mm-' + x); if (e && k[x] !== undefined) e.value = k[x]; });
            }
            return;
        }
        if (!b.cuerpo.contenido || CFG.soloVer) return;
        var c = b.cuerpo, d = c.contenido;
        if (JSON.stringify(d) === JSON.stringify(datos) && c.titulo === $('#mm-titulo').value) { borrador(null); return; }
        if (c.version < CFG.version && !confirm('En este equipo hay cambios de este documento hechos sin conexión (' +
            new Date(b.t).toLocaleString() + '), pero el documento se guardó después desde otro lado.\n\n' +
            '¿Recuperar los cambios de este equipo? (Aceptar = usar los de este equipo · Cancelar = descartarlos)')) { borrador(null); return; }
        datos.bloques = d.bloques || []; datos.opciones = Object.assign(datos.opciones, d.opciones || {}); datos.anotaciones = d.anotaciones || [];
        ['titulo', 'area', 'asignatura', 'grado', 'periodo'].forEach(function (k) { var e = $('#mm-' + k); if (e && c[k] !== undefined) e.value = c[k]; });
        estado('Se recuperaron los cambios hechos sin conexión · subiendo…');
        setTimeout(guardar, 600);
    })();
    pintarOpciones();
    pintar();
    foto = fotoActual();
    botonesHist();
    // Para el menú «Insertar», la vista de impresión y el panel de navegación (vistas.js)
    window.MMEditor = {
        datos: datos,
        bloque: function (tipo) {
            if (tipo === 'imagen') { destinoImagen = null; $('#mm-archivo').click(); return; }
            if (tipo === 'hoja') { $('#mm-archivo-hoja').click(); return; }
            if (tipo === 'grafica') { abrirGrafica(null); return; }
            if (tipo === 'dibujo') { abrirDibujo(null); return; }
            if (tipo === 'mapa') { abrirMapa(null); return; }
            if (tipo === 'personaje') { abrirPersonaje(null); return; }
            if (tipo === 'banco') { abrirBanco(); return; }
            insertar(nuevo(tipo));
        },
        pregunta: function (modo) { var b = nuevo('pregunta'); cambiarModo(b, modo); insertar(b); },
        ir: function (bid) {
            marcar(bid);
            var n = caja.querySelector('[data-id="' + bid + '"]');
            if (n) n.scrollIntoView({behavior: 'smooth', block: 'center'});
        },
        papel: papelMM,
        // Marcas a mano sobre la hoja: cada trazo es un paso de deshacer
        cambio: function () { cambio(); cerrarFoto(); },
        guardarYa: function () { clearTimeout(temporizador); return guardar(); },
        deshacer: function () { deshacer(); },
        rehacer: function () { rehacer(); },
    };
    document.dispatchEvent(new Event('mm-editor-listo'));
})();
