/**
 * Script for handling the grade entry page with a spreadsheet style.
 * @version 12.4 - Sincronización robusta con Modal PIAR y window._incData
 */
document.addEventListener('DOMContentLoaded', function () {
    // --- DOM ELEMENTS AND INITIAL DATA ---
    const container = document.querySelector('.container-notas');
    if (!container) return;

    const tablaCalificaciones = document.getElementById('tabla-calificaciones');
    const guardarTodoBtn = document.getElementById('guardarTodoBtn');
    const statusIndicator = document.getElementById('status-indicator');
    const estudiantesDataEl = document.getElementById('estudiantes-data-json');
    const urlInasistenciasEl = document.getElementById('url-get-inasistencias');
    const asignacionDetailsEl = document.getElementById('asignacion-details');
    
    // --- INICIO: LEER DATOS DE LA ESCALA DE VALORACIÓN ---
    const escalaDataEl = document.getElementById('escala-valoracion-json');
    let escalaValoracion = [];
    if (escalaDataEl) {
        try {
            escalaValoracion = JSON.parse(escalaDataEl.textContent.trim() || '[]');
        } catch (e) {
            console.error("Error parsing escala de valoración JSON:", e);
        }
    }

    // --- INICIO: LEER DATOS DE INCLUSIÓN ---
    const inclusionDataEl = document.getElementById('inclusion-data-json');
    let inclusionData = {};
    if (inclusionDataEl) {
        try {
            inclusionData = JSON.parse(inclusionDataEl.textContent.trim() || '{}');
        } catch (e) {
            console.error("Error parsing inclusion JSON:", e);
        }
    }
    // --- FIN: LEER DATOS ---

    if (!tablaCalificaciones || !estudiantesDataEl || !urlInasistenciasEl || !asignacionDetailsEl) {
        console.error("Faltan elementos HTML esenciales para la inicialización del script.");
        return;
    }

    const asignacionData = {
        id: container.dataset.asignacionId,
        periodoId: container.dataset.periodoId,
        csrfToken: container.dataset.csrfToken,
        guardarUrl: container.dataset.guardarUrl,
        inasistenciasUrl: urlInasistenciasEl.dataset.url
    };

    let estudiantesData = [];
    try {
        estudiantesData = JSON.parse(estudiantesDataEl.textContent.trim() || '[]');
        
        // Fusionar los datos de inclusión en el array principal de estudiantes al inicio
        estudiantesData.forEach(est => {
            if (inclusionData[est.id]) {
                est.es_inclusion = inclusionData[est.id].es_inclusion;
                est.observacion_inclusion = inclusionData[est.id].obs || "";
            }
        });
    } catch (e) {
        console.error("Error parsing student JSON:", e);
        return;
    }

    let hayCambiosSinGuardar = false;
    // --- COMPONENTES DEL COLEGIO -------------------------------------------
    // Ya no son fijos (SER, SABER, HACER): cada colegio tiene los suyos (1, 3,
    // 5…). Vienen del servidor con su nombre y porcentaje.
    let configMateria = {};
    try {
        const el = document.getElementById('config-materia-json');
        configMateria = JSON.parse((el && el.textContent.trim()) || '{}');
    } catch (e) { configMateria = {}; }
    const COMPONENTES = Array.isArray(configMateria.componentes) && configMateria.componentes.length
        ? configMateria.componentes
        : [{ tipo: 'ser', nombre: 'SER', peso: 0 }, { tipo: 'saber', nombre: 'SABER', peso: 0 }, { tipo: 'hacer', nombre: 'HACER', peso: 0 }];
    const TIPOS = COMPONENTES.map(c => c.tipo);
    const porTipo = () => Object.fromEntries(TIPOS.map(t => [t, {}]));
    const listasPorTipo = () => Object.fromEntries(TIPOS.map(t => [t, []]));

    let descripcionesColumnas = porTipo();

    // --- PLAN DE NOTAS: columnas de cada componente, con su nombre ---------
    // Las notas se guardan sin huecos (si falta la nota 2, se guarda [1, 3]).
    // Antes se pintaban por posición y la nota 3 caía en la columna 2. Ahora
    // cada nota va a la columna que tiene su mismo nombre.
    const planNotasEl = document.getElementById('plan-notas-json');
    let planNotas = null;
    if (planNotasEl) {
        try { planNotas = JSON.parse(planNotasEl.textContent.trim() || 'null'); }
        catch (e) { console.error('Error leyendo el plan de notas:', e); }
    }
    function escaparHtml(texto) {
        return String(texto == null ? '' : texto)
            .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
            .replace(/"/g, '&quot;').replace(/'/g, '&#39;');
    }
    if (planNotas) {
        for (const tipo of TIPOS) {
            const columnas = Array.isArray(planNotas[tipo]) ? planNotas[tipo] : [];
            if (!columnas.length) continue;
            columnas.forEach((nombre, i) => { descripcionesColumnas[tipo][i] = nombre; });
            estudiantesData.forEach(est => {
                const guardadas = (est.notas && est.notas[tipo]) || [];
                const ubicadas = columnas.map(nombre => ({ valor: '', descripcion: nombre }));
                const usadas = new Array(columnas.length).fill(false);
                const sinLugar = [];
                guardadas.forEach(nota => {
                    const i = columnas.findIndex((c, k) => !usadas[k] && c === nota.descripcion);
                    if (i >= 0) { ubicadas[i].valor = nota.valor; usadas[i] = true; }
                    else sinLugar.push(nota);
                });
                sinLugar.forEach(nota => {
                    const i = usadas.indexOf(false);
                    if (i >= 0) { ubicadas[i].valor = nota.valor; usadas[i] = true; }
                });
                if (!est.notas) est.notas = listasPorTipo();
                est.notas[tipo] = ubicadas;
            });
        }
    }

    // --- NODOS: partes de un componente con su porcentaje -----------------------
    // Ej.: ACADÉMICO 70 % = Tareas 40 % + Evaluaciones 30 %. Cada columna de notas
    // pertenece a un nodo (nodoCol) y las columnas de un nodo van juntas. El
    // promedio del componente = cada nodo promediado × su peso (igual que el servidor).
    let NODOS = {};
    try { NODOS = JSON.parse((document.getElementById('nodos-data') || {}).textContent || '{}') || {}; }
    catch (e) { NODOS = {}; }
    if (Array.isArray(NODOS)) NODOS = {};
    let nodoCol = porTipo();
    try {
        const pn = JSON.parse((document.getElementById('plan-nodos-json') || {}).textContent || '{}') || {};
        for (const tipo of TIPOS) nodoCol[tipo] = Array.isArray(pn[tipo]) ? pn[tipo].slice() : [];
    } catch (e) { /* sin nodos */ }
    const tieneNodos = tipo => Array.isArray(NODOS[tipo]) && NODOS[tipo].length > 1;
    const nombresNodos = tipo => (NODOS[tipo] || []).map(n => n.nombre);
    const pesoNodo = (tipo, nombre) => { const n = (NODOS[tipo] || []).find(x => x.nombre === nombre); return n ? parseFloat(n.peso) || 0 : 0; };
    function fmtPct(x) { return String(Math.round(x * 100) / 100).replace('.', ','); }
    window.hayCambiosPlanilla = () => hayCambiosSinGuardar;

    // Columnas de un componente como lista (descripcionesColumnas guarda un objeto por índice).
    function cantidadColumnas(tipo) {
        return tablaCalificaciones.querySelectorAll(`thead .th-nota[data-tipo="${tipo}"]`).length;
    }
    function asegurarNodos(tipo, n) {
        if (!tieneNodos(tipo)) return;
        const nombres = nombresNodos(tipo);
        const lista = nodoCol[tipo] || [];
        for (let i = 0; i < n; i++) if (!nombres.includes(lista[i])) lista[i] = nombres[nombres.length - 1];
        lista.length = n;
        nodoCol[tipo] = lista;
    }
    // Aplica un nuevo orden (perm[i] = índice viejo) a nombres, nodos y notas de cada estudiante.
    function reordenar(tipo, perm) {
        const desc = perm.map(i => descripcionesColumnas[tipo][i]);
        descripcionesColumnas[tipo] = {};
        desc.forEach((d, i) => { if (d !== undefined) descripcionesColumnas[tipo][i] = d; });
        if (tieneNodos(tipo)) nodoCol[tipo] = perm.map(i => nodoCol[tipo][i]);
        estudiantesData.forEach(est => {
            const viejas = est.notas[tipo] || [];
            est.notas[tipo] = perm.map(i => viejas[i] || { valor: '', descripcion: '' });
        });
    }
    function reagrupar(tipo, n) {
        if (!tieneNodos(tipo)) return;
        asegurarNodos(tipo, n);
        const orden = nombresNodos(tipo);
        const perm = Array.from({ length: n }, (_, i) => i)
            .sort((a, b) => (orden.indexOf(nodoCol[tipo][a]) - orden.indexOf(nodoCol[tipo][b])) || (a - b));
        if (perm.some((v, i) => v !== i)) reordenar(tipo, perm);
    }
    function insertarColumna(tipo, pos, nombre, nodo) {
        const n = cantidadColumnas(tipo);
        const perm = [];
        for (let i = 0; i <= n; i++) perm.push(i < pos ? i : (i === pos ? n : i - 1));
        // la columna n (nueva, vacía) queda en pos
        descripcionesColumnas[tipo][n] = nombre;
        if (tieneNodos(tipo)) nodoCol[tipo][n] = nodo;
        estudiantesData.forEach(est => {
            if (!est.notas[tipo]) est.notas[tipo] = [];
            while (est.notas[tipo].length < n) est.notas[tipo].push({ valor: '', descripcion: '' });
            est.notas[tipo][n] = { valor: '', descripcion: '' };
        });
        reordenar(tipo, perm);
    }
    function quitarColumna(tipo, pos) {
        const n = cantidadColumnas(tipo);
        const perm = Array.from({ length: n }, (_, i) => i).filter(i => i !== pos);
        reordenar(tipo, perm);
    }
    function nombreLibre(tipo, base) {
        const usados = new Set(Object.values(descripcionesColumnas[tipo]));
        let k = 1;
        while (usados.has(`${base} ${k}`)) k++;
        return `${base} ${k}`;
    }

    // --- COMPONENTES QUE SE MUESTRAN ------------------------------------------
    // Solo los que tienen porcentaje (> 0 %). Una materia programada con un
    // solo componente al 100 % muestra solo ese. Si todos están en 0 %
    // (materia informativa), se muestran todos.

    function porcentajesActuales() {
        const salida = {};
        TIPOS.forEach(tipo => {
            const input = document.getElementById(`p-${tipo}`);
            const comp = COMPONENTES.find(c => c.tipo === tipo);
            const dato = comp ? comp.peso : 0;
            salida[tipo] = (parseFloat(input ? input.value : dato) || 0) / 100;
        });
        return salida;
    }
    function tiposVisibles() {
        const p = porcentajesActuales();
        const activos = TIPOS.filter(t => p[t] > 0);
        return activos.length ? activos : TIPOS.slice();
    }
    function etiquetaComponente(tipo) {
        const propia = (configMateria['lbl_' + tipo] || '').trim();
        return (propia || tipo).toUpperCase();
    }
    let tiposPintados = [];

    // Helper para reemplazar los alert() nativos
    function mostrarNotificacion(mensaje, esError = false) {
        const div = document.createElement('div');
        div.className = `alert ${esError ? 'alert-danger' : 'alert-success'} alert-dismissible fade show position-fixed top-0 start-50 translate-middle-x mt-3 shadow-lg`;
        div.style.zIndex = '9999';
        div.innerHTML = `
            <strong>${esError ? '<i class="fas fa-exclamation-triangle me-2"></i>Error:' : '<i class="fas fa-check-circle me-2"></i>Éxito:'}</strong> ${mensaje}
            <button type="button" class="btn-close" data-bs-dismiss="alert" aria-label="Close"></button>
        `;
        document.body.appendChild(div);
        setTimeout(() => { if (div.parentNode) div.parentNode.removeChild(div); }, 4500);
    }

    function sincronizarDatosDesdeDOM() {
        if (!tablaCalificaciones) return;
        
        tablaCalificaciones.querySelectorAll('tbody tr[data-estudiante-id]').forEach(fila => {
            const estId = fila.dataset.estudianteId;
            const estudiante = estudiantesData.find(e => e.id.toString() === estId.toString());
            
            if (estudiante) {
                // Guardar inasistencias en memoria
                const inasistInput = fila.querySelector('.input-inasistencia');
                if (inasistInput) {
                    estudiante.inasistencias = inasistInput.value;
                }

                // Observación de la asignatura (opcional)
                const obsInput = fila.querySelector('.input-observacion');
                if (obsInput) {
                    estudiante.observacion = obsInput.value;
                }

                // Intentar leer el input oculto de inclusión si existe en la fila (como respaldo)
                const inputInclusion = fila.querySelector('.input-observacion-inclusion');
                if (inputInclusion) {
                    estudiante.observacion_inclusion = inputInclusion.value;
                }

                // Guardar notas digitadas en memoria
                for (const tipo of tiposPintados) {
                    const inputs = fila.querySelectorAll(`.input-nota[data-tipo="${tipo}"]`);
                    
                    if (!estudiante.notas[tipo]) {
                        estudiante.notas[tipo] = [];
                    }
                    
                    inputs.forEach((input, index) => {
                        if (!estudiante.notas[tipo][index]) {
                            estudiante.notas[tipo][index] = { valor: '', descripcion: '' };
                        }
                        estudiante.notas[tipo][index].valor = input.value;
                    });
                    
                    estudiante.notas[tipo].length = inputs.length;
                }
            }
        });
    }

    // Estilo de la planilla (lo escoge el docente): 'junto' = el promedio de cada componente después de sus notas;
    // 'final' = todas las notas y al final los promedios de los componentes. Los cálculos son los mismos.
    let estiloPlanilla = (tablaCalificaciones && tablaCalificaciones.dataset.estilo) || 'junto';
    document.querySelectorAll('[name=estilo-planilla]').forEach(radio => radio.addEventListener('change', () => {
        sincronizarDatosDesdeDOM();               // no perder lo que se ha digitado
        estiloPlanilla = radio.value;
        renderizarTabla();
        const token = (document.querySelector('[name=csrfmiddlewaretoken]') || {}).value
            || (document.cookie.match(/csrftoken=([^;]+)/) || [])[1] || '';
        const datos = new FormData(); datos.append('estilo', radio.value);
        fetch('/docente/planillas/estilo/', {method: 'POST', body: datos, credentials: 'same-origin', headers: {'X-CSRFToken': token}}).catch(() => {});
    }));

    function renderizarTabla() {
        const hayIndicadores = tablaCalificaciones.dataset.hayIndicadores === 'true';
        if (!hayIndicadores) return;
        const alFinal = estiloPlanilla === 'final';

        const maxNotas = Object.fromEntries(TIPOS.map(t => [t, 0]));
        estudiantesData.forEach(est => {
            for (const tipo in maxNotas) {
                if (!est.notas) est.notas = listasPorTipo();
                if (!est.notas[tipo]) est.notas[tipo] = [];
                const notasCount = est.notas[tipo]?.length || 0;
                if (notasCount > maxNotas[tipo]) maxNotas[tipo] = notasCount;
                est.notas[tipo]?.forEach((nota, i) => {
                    if (nota.descripcion && !descripcionesColumnas[tipo][i]) {
                        descripcionesColumnas[tipo][i] = nota.descripcion;
                    }
                });
            }
        });

        for (const tipo in maxNotas) {
            const delPlan = Object.keys(descripcionesColumnas[tipo]).length;
            if (delPlan > maxNotas[tipo]) maxNotas[tipo] = delPlan;
            if (maxNotas[tipo] === 0) maxNotas[tipo] = 1;
        }

        const visibles = tiposPintados = tiposVisibles();
        for (const tipo of visibles) {
            if (!tieneNodos(tipo)) continue;
            // Cada nodo con al menos una columna, y las de cada nodo juntas.
            asegurarNodos(tipo, maxNotas[tipo]);
            for (const nombre of nombresNodos(tipo)) {
                if (nodoCol[tipo].includes(nombre)) continue;
                descripcionesColumnas[tipo][maxNotas[tipo]] = nombreLibre(tipo, nombre);
                nodoCol[tipo][maxNotas[tipo]] = nombre;
                maxNotas[tipo]++;
            }
            estudiantesData.forEach(est => { while (est.notas[tipo].length < maxNotas[tipo]) est.notas[tipo].push({ valor: '', descripcion: '' }); });
            reagrupar(tipo, maxNotas[tipo]);
        }
        const conNodos = visibles.some(tieneNodos);
        const filasCab = conNodos ? 3 : 2;
        const thNota = (tipo, i, rowspan) => {
            const desc = escaparHtml(descripcionesColumnas[tipo][i] || '');
            const ayuda = tieneNodos(tipo) ? 'Clic para nombrar esta columna o pasarla a otro nodo' : 'Clic para describir esta columna';
            return `<th rowspan="${rowspan}" class="text-center th-nota" data-tipo="${tipo}" data-col-index="${i}" style="cursor: pointer;" title="${ayuda}">
                      <span class="col-title text-primary"><i class="fas fa-edit me-1 small"></i>n${i + 1}</span><br>
                      <span class="col-desc small fw-normal text-muted">${desc}</span>
                    </th>`;
        };
        let headerHtml = `<thead class="table-light"><tr><th rowspan="${filasCab}" class="text-center align-middle">#</th><th rowspan="${filasCab}" class="align-middle">Estudiante</th>`;
        for (const tipo of visibles) {
            const botones = tieneNodos(tipo) ? '' : ` <button class="btn btn-outline-success btn-sm btn-add-col ms-1" data-tipo="${tipo}" title="Añadir columna de nota">+</button><button class="btn btn-outline-danger btn-sm btn-remove-col ms-1" data-tipo="${tipo}" title="Quitar última columna">-</button>`;
            headerHtml += `<th colspan="${maxNotas[tipo] + (alFinal ? 0 : 1)}" class="text-center comp-${tipo}">${escaparHtml(etiquetaComponente(tipo))}${botones}</th>`;
        }
        if (alFinal) headerHtml += `<th colspan="${visibles.length}" class="text-center prom-grupo">Promedios por componente</th>`;
        headerHtml += `<th rowspan="${filasCab}" class="text-center align-middle">Definitiva</th><th rowspan="${filasCab}" class="text-center align-middle">Inasistencias</th><th rowspan="${filasCab}" class="text-center align-middle th-observacion">Observación<br><span class="small fw-normal text-muted">(opcional)</span></th></tr><tr>`;

        const resto = filasCab - 1;   // filas de encabezado debajo del nombre del componente
        let filaColumnasNodos = '';
        for (const tipo of visibles) {
            if (tieneNodos(tipo)) {
                // Fila 2: un título por nodo, con su porcentaje y sus botones; fila 3: sus columnas.
                let i = 0;
                while (i < maxNotas[tipo]) {
                    const nombre = nodoCol[tipo][i];
                    let j = i;
                    while (j + 1 < maxNotas[tipo] && nodoCol[tipo][j + 1] === nombre) j++;
                    headerHtml += `<th colspan="${j - i + 1}" class="text-center small th-nodo" style="background:#eef4ff">${escaparHtml(nombre)} <span class="fw-normal">${fmtPct(pesoNodo(tipo, nombre))} %</span><br>
                        <button class="btn btn-outline-success btn-sm py-0 px-1 btn-add-col-nodo" data-tipo="${tipo}" data-nodo="${escaparHtml(nombre)}" title="Añadir columna a ${escaparHtml(nombre)}">+</button><button class="btn btn-outline-danger btn-sm py-0 px-1 ms-1 btn-remove-col-nodo" data-tipo="${tipo}" data-nodo="${escaparHtml(nombre)}" title="Quitar la última columna de ${escaparHtml(nombre)}">-</button></th>`;
                    for (let k = i; k <= j; k++) filaColumnasNodos += thNota(tipo, k, 1);
                    i = j + 1;
                }
            } else {
                for (let i = 0; i < maxNotas[tipo]; i++) headerHtml += thNota(tipo, i, resto);
            }
            if (!alFinal) headerHtml += `<th rowspan="${resto}" class="text-center align-middle prom-header">Prom.</th>`;
        }
        if (alFinal) for (const tipo of visibles) headerHtml += `<th rowspan="${resto}" class="text-center align-middle prom-header">Prom.<br><span class="small fw-normal">${escaparHtml(etiquetaComponente(tipo))}</span></th>`;
        headerHtml += `</tr>`;
        if (conNodos) headerHtml += `<tr>${filaColumnasNodos}</tr>`;
        headerHtml += `</thead>`;

        let bodyHtml = `<tbody>`;
        if (estudiantesData.length === 0) {
            const colspan = 5 + visibles.reduce((n, t) => n + maxNotas[t] + 1, 0);
            bodyHtml += `<tr><td colspan="${colspan}" class="text-center text-muted py-4">No hay estudiantes en este curso.</td></tr>`;
        } else {
            estudiantesData.forEach((estudiante, index) => {
                // Marcador visual para estudiante de inclusión PIAR
                const badgeInclusion = estudiante.es_inclusion ? ' <span class="badge bg-info text-dark ms-1" title="Estudiante de Inclusión (PIAR)"><i class="fas fa-universal-access"></i></span>' : '';
                
                bodyHtml += `<tr data-estudiante-id="${estudiante.id}">
                                <td class="text-center align-middle">${index + 1}</td>
                                <td class="align-middle fw-bold">
                                    ${estudiante.nombre_completo}${badgeInclusion}
                                    <input type="hidden" class="input-observacion-inclusion" value="${estudiante.observacion_inclusion || ''}">
                                </td>`;
                for (const tipo of visibles) {
                    for (let i = 0; i < maxNotas[tipo]; i++) {
                        const nota = estudiante.notas[tipo]?.[i]?.valor || '';
                        bodyHtml += `<td><input type="text" class="form-control form-control-sm text-center input-nota" data-tipo="${tipo}" value="${nota}" inputmode="decimal"></td>`;
                    }
                    if (!alFinal) bodyHtml += `<td class="text-center align-middle fw-bold prom-celda" data-tipo="${tipo}">0.0</td>`;
                }
                if (alFinal) for (const tipo of visibles) bodyHtml += `<td class="text-center align-middle fw-bold prom-celda prom-final" data-tipo="${tipo}">0.0</td>`;
                bodyHtml += `<td class="text-center align-middle fw-bolder def-celda fs-6">0.0</td>
                             <td class="align-middle">
                               <div class="input-group input-group-sm">
                                 <input type="number" class="form-control text-center input-inasistencia" min="0" value="${estudiante.inasistencias || 0}">
                                 <button class="btn btn-outline-secondary sync-inasistencias" type="button" title="Sincronizar faltas automáticas">
                                   <i class="fas fa-sync-alt"></i>
                                 </button>
                               </div>
                             </td>
                             <td class="align-middle td-observacion">
                               <textarea class="form-control form-control-sm input-observacion" rows="2" maxlength="600"
                                         placeholder="Escriba una observación si la necesita…"
                                         title="Opcional. Sale en el boletín debajo de los indicadores de esta asignatura.">${escaparHtml(estudiante.observacion || '')}</textarea>
                             </td></tr>`;
            });
        }
        bodyHtml += `</tbody>`;
        tablaCalificaciones.innerHTML = headerHtml + bodyHtml;
        tablaCalificaciones.querySelectorAll('tbody tr[data-estudiante-id]').forEach(actualizarTodosLosPromedios);
    }

    // --- La escala de valoración que declaró el colegio manda -----------------
    // Sin escala propia se usa la de siempre (1 a 5), la misma que usa el servidor.
    const ESCALA = (escalaValoracion && escalaValoracion.length ? escalaValoracion : [
        { nombre_desempeno: 'BAJO', valor_minimo: 1.0, valor_maximo: 2.9 },
        { nombre_desempeno: 'BÁSICO', valor_minimo: 3.0, valor_maximo: 3.9 },
        { nombre_desempeno: 'ALTO', valor_minimo: 4.0, valor_maximo: 4.5 },
        { nombre_desempeno: 'SUPERIOR', valor_minimo: 4.6, valor_maximo: 5.0 },
    ]).map(e => ({ nombre: e.nombre_desempeno, min: parseFloat(e.valor_minimo), max: parseFloat(e.valor_maximo) }))
      .sort((a, b) => a.min - b.min);
    const NOTA_MIN = Math.min(...ESCALA.map(e => e.min));
    const NOTA_MAX = Math.max(...ESCALA.map(e => e.max));
    // Colores por posición en la escala (el más bajo en rojo, el más alto en azul),
    // así sirven para cualquier nombre de desempeño y cualquier número de niveles.
    const COLORES = [['#dc3545', '#fff'], ['#ffc107', '#212529'], ['#28a745', '#fff'], ['#0d6efd', '#fff']];
    // Preescolar: debajo de la definitiva, el desempeño tal como sale en el boletín (carita o letra).
    let PRE = null;
    const preEl = document.getElementById('pre-boletin-json');
    if (preEl) {
        try { PRE = JSON.parse(preEl.textContent); } catch (e) { PRE = null; }
        if (PRE) {
            PRE.svg = {};
            const tpl = document.getElementById('pre-caritas');
            if (tpl) tpl.content.querySelectorAll('span').forEach(s => { PRE.svg[s.dataset.v] = s.innerHTML; });
        }
    }
    function pintarBoletin(celda, nombre) {
        if (!PRE) return;
        const n = (PRE.niveles || {})[nombre];
        if (!n) return;
        const span = document.createElement('span');
        span.className = 'pre-boletin';
        span.innerHTML = (PRE.carita && PRE.svg[n.v]) ? PRE.svg[n.v] : '';
        span.appendChild(document.createTextNode(n.txt));
        celda.appendChild(span);
        celda.title = 'En el boletín: ' + n.txt;
    }
    function redondear(x, d) { const f = Math.pow(10, d); return Math.round((x + Number.EPSILON) * f) / f; }
    function nivelDe(nota) {
        // Con la nota a una décima (como se lee), el nivel es el último cuyo mínimo no la supera:
        // así no hay huecos entre 2,9 y 3,0.
        const n = redondear(nota, 1);
        let k = -1;
        ESCALA.forEach((e, i) => { if (n >= e.min) k = i; });
        return k;
    }
    window.rangoNotas = { min: NOTA_MIN, max: NOTA_MAX };

    function actualizarTodosLosPromedios(fila) {
        tiposPintados.forEach(tipo => {
            const inputs = fila.querySelectorAll(`.input-nota[data-tipo="${tipo}"]`);
            const promCelda = fila.querySelector(`.prom-celda[data-tipo="${tipo}"]`);
            let suma = 0, count = 0;
            inputs.forEach(input => {
                const valor = parseFloat(input.value.replace(',', '.'));
                const valida = !isNaN(valor) && valor >= NOTA_MIN && valor <= NOTA_MAX;
                if (valida) { suma += valor; count++; }
                // Lo escrito fuera de la escala no cuenta: se marca para que se note.
                input.classList.toggle('is-invalid', input.value.trim() !== '' && !valida);
                input.title = input.value.trim() !== '' && !valida
                    ? `Fuera de la escala del colegio (${NOTA_MIN} a ${NOTA_MAX}): no cuenta` : '';
            });
            // Igual que el servidor: promedio a 2 decimales; se muestra a 1.
            let prom = count > 0 ? redondear(suma / count, 2) : 0;
            if (tieneNodos(tipo)) {
                // Cada nodo se promedia y pesa lo suyo; un nodo sin notas cuenta 0.
                const porNodo = {};
                inputs.forEach((input, i) => {
                    const valor = parseFloat(input.value.replace(',', '.'));
                    if (isNaN(valor) || valor < NOTA_MIN || valor > NOTA_MAX) return;
                    const nodo = nodoCol[tipo][i];
                    (porNodo[nodo] = porNodo[nodo] || []).push(valor);
                });
                let total = 0, pesos = 0;
                const detalle = [];
                NODOS[tipo].forEach(n => {
                    const peso = parseFloat(n.peso) || 0;
                    const lista = porNodo[n.nombre] || [];
                    const p = lista.length ? redondear(lista.reduce((a, b) => a + b, 0) / lista.length, 2) : 0;
                    total += p * peso; pesos += peso;
                    detalle.push(`${n.nombre}: ${lista.length ? p.toFixed(2) : 'sin notas'}`);
                });
                prom = pesos > 0 ? redondear(total / pesos, 2) : 0;
                promCelda.title = detalle.join(' · ');
            }
            promCelda.dataset.valor = prom;
            promCelda.textContent = prom.toFixed(1);
        });
        actualizarDefinitiva(fila);
    }

    function actualizarDefinitiva(fila) {
        const defCelda = fila.querySelector('.def-celda');
        let definitiva = 0;

        // Misma regla del servidor: promedio de cada componente × su porcentaje.
        const porcentajes = porcentajesActuales();
        tiposPintados.forEach(tipo => {
            const celda = fila.querySelector(`.prom-celda[data-tipo="${tipo}"]`);
            const prom = parseFloat(celda.dataset.valor !== undefined ? celda.dataset.valor : celda.textContent);
            if (!isNaN(prom)) definitiva += prom * porcentajes[tipo];
        });
        definitiva = redondear(definitiva, 2);
        defCelda.textContent = definitiva.toFixed(1);

        defCelda.className = 'text-center align-middle fw-bolder def-celda fs-6';
        defCelda.style.backgroundColor = '';
        defCelda.style.color = '';
        const k = nivelDe(definitiva);
        if (k >= 0) {
            const pos = ESCALA.length > 1 ? Math.round(k * (COLORES.length - 1) / (ESCALA.length - 1)) : COLORES.length - 1;
            defCelda.style.backgroundColor = COLORES[pos][0];
            defCelda.style.color = COLORES[pos][1];
            defCelda.title = ESCALA[k].nombre;
            if (tiposPintados.length) pintarBoletin(defCelda, ESCALA[k].nombre);
        } else {
            defCelda.classList.add('desempeno-default');
            defCelda.title = '';
        }
    }

    // Exportar actualizarStatus globalmente para que el Modal PIAR lo pueda usar
    window.actualizarStatus = function(estado) {
        if (!statusIndicator) return;
        statusIndicator.className = 'status-indicator badge ms-3 fs-6 p-2';
        const periodoCerrado = document.querySelector('.card-footer .text-warning');
        switch (estado) {
            case 'pending':
                statusIndicator.classList.add('bg-warning', 'text-dark');
                statusIndicator.innerHTML = '<i class="fas fa-exclamation-triangle me-1"></i>Cambios sin guardar';
                hayCambiosSinGuardar = true;
                if (guardarTodoBtn && !periodoCerrado && tablaCalificaciones.dataset.hayIndicadores === 'true') {
                    guardarTodoBtn.disabled = false;
                }
                break;
            case 'saved':
                statusIndicator.classList.add('bg-success');
                statusIndicator.innerHTML = '<i class="fas fa-check-circle me-1"></i>Cambios guardados';
                hayCambiosSinGuardar = false;
                if (guardarTodoBtn) guardarTodoBtn.disabled = true;
                break;
            case 'error':
                statusIndicator.classList.add('bg-danger');
                statusIndicator.innerHTML = '<i class="fas fa-times-circle me-1"></i>Error al guardar';
                hayCambiosSinGuardar = true;
                if (guardarTodoBtn && !periodoCerrado) guardarTodoBtn.disabled = false;
                break;
        }
    };

    tablaCalificaciones.addEventListener('input', e => {
        if (e.target.classList.contains('input-nota') || e.target.classList.contains('input-inasistencia') || e.target.classList.contains('input-observacion') || e.target.classList.contains('input-observacion-inclusion')) {
            if (e.target.classList.contains('input-nota')) {
                actualizarTodosLosPromedios(e.target.closest('tr'));
            }
            window.actualizarStatus('pending');
        }
    });

    // Pegar desde Excel: un bloque de varias filas y/o columnas copiado de una
    // hoja de cálculo se reparte desde la casilla donde se pega (hacia la
    // derecha dentro del mismo componente y hacia abajo por los estudiantes).
    // Si el bloque es más ancho que las columnas que hay, se añaden solas.
    tablaCalificaciones.addEventListener('paste', e => {
        const destino = e.target.closest('.input-nota');
        if (!destino) return;
        const texto = (e.clipboardData || window.clipboardData)?.getData('text') || '';
        const limpio = texto.replace(/\r\n?/g, '\n').replace(/\n+$/, '');
        if (!/[\t\n]/.test(limpio)) return;   // un solo valor: pegado normal
        e.preventDefault();

        const matriz = limpio.split('\n').map(f => f.split('\t').map(v => v.trim()));
        const tipo = destino.dataset.tipo;
        const filaDestino = destino.closest('tr');
        const estIni = filaDestino.dataset.estudianteId;
        const colIni = Array.from(filaDestino.querySelectorAll(`.input-nota[data-tipo="${tipo}"]`)).indexOf(destino);
        const ancho = Math.max(...matriz.map(f => f.length));
        const actuales = tablaCalificaciones.querySelectorAll(`thead .th-nota[data-tipo="${tipo}"]`).length;
        const necesarias = colIni + ancho;

        if (necesarias > actuales && tablaCalificaciones.dataset.hayIndicadores === 'true') {
            sincronizarDatosDesdeDOM();
            for (let i = actuales; i < necesarias; i++) {
                if (!descripcionesColumnas[tipo][i]) descripcionesColumnas[tipo][i] = `Nota ${i + 1}`;
            }
            estudiantesData.forEach(est => {
                if (!est.notas[tipo]) est.notas[tipo] = [];
                while (est.notas[tipo].length < necesarias) est.notas[tipo].push({ valor: '', descripcion: '' });
            });
            renderizarTabla();
        }

        const filas = Array.from(tablaCalificaciones.querySelectorAll('tbody tr[data-estudiante-id]'));
        const filaIni = filas.findIndex(f => f.dataset.estudianteId === estIni);
        let puestas = 0, filasSobrantes = 0, columnasSobrantes = false, ultimo = null;
        matriz.forEach((valores, i) => {
            const fila = filas[filaIni + i];
            if (!fila) { filasSobrantes++; return; }
            const inputs = fila.querySelectorAll(`.input-nota[data-tipo="${tipo}"]`);
            valores.forEach((valor, j) => {
                const input = inputs[colIni + j];
                if (!input) { columnasSobrantes = true; return; }
                input.value = valor;
                ultimo = input;
                puestas++;
            });
            actualizarTodosLosPromedios(fila);
        });
        if (!puestas) return;
        window.actualizarStatus('pending');
        ultimo?.focus();

        let mensaje = `Se pegaron ${puestas} nota${puestas === 1 ? '' : 's'}. Revise y guarde.`;
        if (filasSobrantes) mensaje += ` ${filasSobrantes} fila${filasSobrantes === 1 ? '' : 's'} de más no se ${filasSobrantes === 1 ? 'pegó' : 'pegaron'} (no hay más estudiantes).`;
        if (columnasSobrantes) mensaje += ' Algunas columnas no cupieron.';
        mostrarNotificacion(mensaje, false);
    });

    const panelPonderacion = document.getElementById('panel-ponderacion');
    if (panelPonderacion) {
        panelPonderacion.addEventListener('input', () => {
            if (tiposVisibles().join() !== tiposPintados.join()) {
                sincronizarDatosDesdeDOM();
                renderizarTabla();
            } else {
                tablaCalificaciones.querySelectorAll('tbody tr[data-estudiante-id]').forEach(fila => {
                    actualizarDefinitiva(fila);
                });
            }
            window.actualizarStatus('pending');
        });
    }
    
    tablaCalificaciones.addEventListener('click', async e => {
        const btnAdd = e.target.closest('.btn-add-col');
        const btnRemove = e.target.closest('.btn-remove-col');
        const thNota = e.target.closest('.th-nota');
        const btnSync = e.target.closest('.sync-inasistencias');

        if (btnAdd) {
            sincronizarDatosDesdeDOM();
            const tipo = btnAdd.dataset.tipo;
            const nueva = tablaCalificaciones.querySelectorAll(`thead .th-nota[data-tipo="${tipo}"]`).length;
            if (!descripcionesColumnas[tipo][nueva]) descripcionesColumnas[tipo][nueva] = `Nota ${nueva + 1}`;
            if (estudiantesData.length > 0) {
                estudiantesData.forEach(est => {
                    if (!est.notas[tipo]) est.notas[tipo] = [];
                    while (est.notas[tipo].length < nueva) est.notas[tipo].push({ valor: '', descripcion: '' });
                    est.notas[tipo].push({ valor: '', descripcion: '' });
                });
            }
            renderizarTabla();
            window.actualizarStatus('pending');
        }
        if (btnRemove) {
            sincronizarDatosDesdeDOM();
            const tipo = btnRemove.dataset.tipo;
            estudiantesData.forEach(est => {
                if (est.notas[tipo]?.length > 1) est.notas[tipo].pop();
            });
            const lastIndex = Object.keys(descripcionesColumnas[tipo]).length - 1;
            if (lastIndex >= 0) delete descripcionesColumnas[tipo][lastIndex];
            renderizarTabla();
            window.actualizarStatus('pending');
        }
        const btnAddNodo = e.target.closest('.btn-add-col-nodo');
        const btnRemoveNodo = e.target.closest('.btn-remove-col-nodo');
        if (btnAddNodo || btnRemoveNodo) {
            sincronizarDatosDesdeDOM();
            const b = btnAddNodo || btnRemoveNodo;
            const tipo = b.dataset.tipo, nodo = b.dataset.nodo;
            const indices = nodoCol[tipo].map((x, i) => x === nodo ? i : -1).filter(i => i >= 0);
            if (btnAddNodo) {
                insertarColumna(tipo, indices[indices.length - 1] + 1, nombreLibre(tipo, nodo), nodo);
            } else {
                if (indices.length < 2) { mostrarNotificacion(`«${nodo}» necesita al menos una columna.`, true); return; }
                const ultima = indices[indices.length - 1];
                const conNotas = estudiantesData.some(est => ((est.notas[tipo] || [])[ultima] || {}).valor);
                if (conNotas && !confirm('Esa columna tiene notas. ¿Quitarla de todos modos?')) return;
                quitarColumna(tipo, ultima);
            }
            renderizarTabla();
            window.actualizarStatus('pending');
            return;
        }
        if (thNota && tieneNodos(thNota.dataset.tipo)) {
            editarColumnaConNodo(thNota.dataset.tipo, parseInt(thNota.dataset.colIndex, 10));
            return;
        }
        if (thNota) {
            const tipo = thNota.dataset.tipo;
            const colIndex = thNota.dataset.colIndex;
            const descSpan = thNota.querySelector('.col-desc');
            const descActual = descripcionesColumnas[tipo][colIndex] || '';
            const nuevaDesc = prompt(`Escriba el nombre o descripción para esta columna (ej: "Examen Final"):`, descActual);
            if (nuevaDesc !== null) {
                descripcionesColumnas[tipo][colIndex] = nuevaDesc.trim();
                descSpan.textContent = nuevaDesc.trim();
                window.actualizarStatus('pending');
            }
        }
        if (btnSync) {
            const fila = btnSync.closest('tr');
            const estudianteId = fila.dataset.estudianteId;
            const inasistenciaInput = fila.querySelector('.input-inasistencia');
            const icon = btnSync.querySelector('i');
            
            icon.classList.add('fa-spin');
            btnSync.disabled = true;

            const url = `${asignacionData.inasistenciasUrl}?asignacion_id=${asignacionData.id}&periodo_id=${asignacionData.periodoId}&estudiante_id=${estudianteId}`;
            
            try {
                const response = await fetch(url);
                const data = await response.json();
                if (data.status === 'success') {
                    inasistenciaInput.value = data.inasistencias_auto;
                    window.actualizarStatus('pending');
                } else {
                    mostrarNotificacion('Error al sincronizar: ' + data.message, true);
                }
            } catch (error) {
                console.error('Error en fetch de inasistencias:', error);
                mostrarNotificacion('No se pudo conectar con el servidor para obtener las inasistencias.', true);
            } finally {
                icon.classList.remove('fa-spin');
                btnSync.disabled = false;
            }
        }
    });

    // Nombre de la columna y a qué nodo pertenece (solo en componentes con nodos).
    function editarColumnaConNodo(tipo, i) {
        const fondo = document.createElement('div');
        fondo.style.cssText = 'position:fixed;inset:0;background:rgba(0,0,0,.35);z-index:2000;display:flex;align-items:center;justify-content:center';
        const opciones = nombresNodos(tipo).map(n =>
            `<option ${n === nodoCol[tipo][i] ? 'selected' : ''}>${escaparHtml(n)}</option>`).join('');
        fondo.innerHTML = `<div class="bg-white rounded shadow p-3" style="width:min(380px,92vw)" role="dialog" aria-label="Columna de notas">
            <h6 class="mb-3">Columna n${i + 1} de ${escaparHtml(etiquetaComponente(tipo))}</h6>
            <label class="form-label small mb-1">Nombre (p. ej. «Taller 2»)</label>
            <input class="form-control form-control-sm mb-2" data-campo="nombre" maxlength="60" value="${escaparHtml(descripcionesColumnas[tipo][i] || '')}">
            <label class="form-label small mb-1">Nodo</label>
            <select class="form-select form-select-sm mb-3" data-campo="nodo">${opciones}</select>
            <div class="d-flex justify-content-end gap-2">
              <button type="button" class="btn btn-sm btn-outline-secondary" data-accion="cancelar">Cancelar</button>
              <button type="button" class="btn btn-sm btn-primary" data-accion="aceptar">Aceptar</button>
            </div></div>`;
        document.body.appendChild(fondo);
        const nombre = fondo.querySelector('[data-campo=nombre]');
        nombre.focus(); nombre.select();
        const cerrar = () => fondo.remove();
        const aceptar = () => {
            sincronizarDatosDesdeDOM();
            const nuevoNombre = nombre.value.trim();
            const nuevoNodo = fondo.querySelector('[data-campo=nodo]').value;
            if (nuevoNombre) descripcionesColumnas[tipo][i] = nuevoNombre;
            const cambiaNodo = nuevoNodo !== nodoCol[tipo][i];
            if (cambiaNodo) {
                const quedan = nodoCol[tipo].filter(x => x === nodoCol[tipo][i]).length;
                if (quedan < 2) { mostrarNotificacion(`«${nodoCol[tipo][i]}» se quedaría sin columnas.`, true); cerrar(); return; }
                nodoCol[tipo][i] = nuevoNodo;
            }
            cerrar();
            renderizarTabla();
            window.actualizarStatus('pending');
        };
        fondo.addEventListener('click', ev => {
            const accion = ev.target.closest('[data-accion]')?.dataset.accion;
            if (ev.target === fondo || accion === 'cancelar') cerrar();
            if (accion === 'aceptar') aceptar();
        });
        fondo.addEventListener('keydown', ev => {
            if (ev.key === 'Enter') aceptar();
            if (ev.key === 'Escape') cerrar();
        });
    }

    // --- GUARDAR: lo usan el botón y el autoguardado -------------------------
    let guardando = false;
    let cambiosDuranteGuardado = false;

    async function guardar(silencioso) {
        if (!guardarTodoBtn) return false;
        if (guardando) { cambiosDuranteGuardado = true; return false; }
        if (!navigator.onLine) {
            mostrarEstadoConexion();
            if (!silencioso) mostrarNotificacion('No hay internet. Los cambios quedaron guardados en este equipo y se subirán al volver la conexión.', true);
            return false;
        }
        guardando = true;
        cambiosDuranteGuardado = false;
        guardarTodoBtn.disabled = true;
        guardarTodoBtn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Guardando...';
        if (silencioso) mostrarEstado('guardando');

        // Sincronizar todos los inputs visibles de la tabla
        sincronizarDatosDesdeDOM();
        
        const payload = {
            asignacion_id: asignacionData.id,
            periodo_id: asignacionData.periodoId,
            estudiantes: [],
            porcentajes: {},
            plan: {},
            plan_nodos: {}
        };
        // Las columnas tal como están en pantalla: se guardan como el plan de
        // notas, para que el Excel y la próxima apertura salgan iguales.
        for (const tipo of tiposPintados) {
            const n = tablaCalificaciones.querySelectorAll(`thead .th-nota[data-tipo="${tipo}"]`).length;
            payload.plan[tipo] = Array.from({ length: n }, (_, i) => descripcionesColumnas[tipo][i] || `Nota ${i + 1}`);
            if (tieneNodos(tipo)) payload.plan_nodos[tipo] = nodoCol[tipo].slice(0, n);
        }
        
        if (document.getElementById('panel-ponderacion')) {
            TIPOS.forEach(tipo => {
                const input = document.getElementById(`p-${tipo}`);
                if (input) payload.porcentajes[tipo] = input.value;
            });
        }

        estudiantesData.forEach(est => {
            // CORRECCIÓN CLAVE: Buscar forzosamente en `window._incData`
            // ya que el modal de PIAR almacena los cambios recientes allí.
            let obsFinal = est.observacion_inclusion || "";
            if (window._incData && window._incData[est.id]) {
                obsFinal = window._incData[est.id].obs || "";
            }

            const datosEst = {
                id: est.id.toString(),
                notas: listasPorTipo(),
                inasistencias: est.inasistencias || "0",
                observacion: est.observacion || "",
                observacion_inclusion: obsFinal // Enviamos el indicador PIAR actualizado
            };
            
            for (const tipo of TIPOS) {
                if (est.notas[tipo]) {
                    est.notas[tipo].forEach((nota, index) => {
                        const valor = (nota.valor || '').replace(',', '.').trim();
                        if (valor) {
                            const descripcion = descripcionesColumnas[tipo][index] || `Nota ${index + 1}`;
                            datosEst.notas[tipo].push({ descripcion, valor });
                        }
                    });
                }
            }
            payload.estudiantes.push(datosEst);
        });

        let ok = false;
        try {
            const response = await fetch(asignacionData.guardarUrl, {
                method: 'POST',
                headers: { 'Content-Type': 'application/json', 'X-CSRFToken': asignacionData.csrfToken },
                body: JSON.stringify(payload)
            });
            const result = await response.json();
            
            if (!response.ok) throw new Error(result.message || 'Error del servidor');
            ok = true;
            if (cambiosDuranteGuardado) {
                window.actualizarStatus('pending');      // se digitó algo mientras guardaba
            } else {
                window.actualizarStatus('saved');
                borrarBorrador();
            }
            if (silencioso) mostrarEstado('autoguardado');
            else mostrarNotificacion('Todas las calificaciones y observaciones PIAR fueron guardadas exitosamente.', false);
        } catch (error) {
            console.error('Error al guardar:', error);
            window.actualizarStatus('error');
            if (!navigator.onLine) mostrarEstadoConexion();
            else mostrarNotificacion('Error al guardar: ' + error.message +
                (silencioso ? ' Sus cambios siguen en este equipo; intente con «Guardar Cambios».' : ''), true);
        } finally {
            guardando = false;
            guardarTodoBtn.innerHTML = '<i class="fas fa-save me-2"></i>Guardar Cambios';
            guardarTodoBtn.disabled = !hayCambiosSinGuardar;
            if (cambiosDuranteGuardado) programarAutoguardado();
        }
        return ok;
    }

    guardarTodoBtn?.addEventListener('click', function () {
        clearTimeout(temporizadorAuto);
        guardar(false);
    });

    // --- AUTOGUARDADO Y RESPALDO EN ESTE EQUIPO -------------------------------
    // 1. Cada cambio se copia al navegador (localStorage) al instante: si se va
    //    la luz o el internet, al volver a abrir la planilla se ofrece recuperarlo.
    // 2. A los 20 segundos sin digitar, se guarda solo en la plataforma.
    // 3. Sin internet no se intenta: se avisa y se sube al volver la conexión.
    const SEGUNDOS_AUTOGUARDADO = 20;
    const claveBorrador = `mcolegio-planilla-${asignacionData.id}-${asignacionData.periodoId}`;
    let temporizadorAuto = null;
    let temporizadorBorrador = null;
    const puedeGuardar = !!guardarTodoBtn && tablaCalificaciones.dataset.hayIndicadores === 'true';

    function mostrarEstado(tipo) {
        if (!statusIndicator) return;
        const hora = new Date().toLocaleTimeString('es-CO', { hour: '2-digit', minute: '2-digit' });
        if (tipo === 'guardando') {
            statusIndicator.className = 'status-indicator badge ms-3 fs-6 p-2 bg-info text-dark';
            statusIndicator.innerHTML = '<span class="spinner-border spinner-border-sm me-1"></span>Guardando…';
        } else if (tipo === 'autoguardado') {
            statusIndicator.innerHTML = `<i class="fas fa-check-circle me-1"></i>Guardado solo · ${hora}`;
        }
    }
    function mostrarEstadoConexion() {
        if (!statusIndicator) return;
        if (!navigator.onLine) {
            statusIndicator.className = 'status-indicator badge ms-3 fs-6 p-2 bg-secondary';
            statusIndicator.innerHTML = '<i class="fas fa-wifi me-1"></i>Sin internet · los cambios quedan en este equipo';
        }
    }
    function programarAutoguardado() {
        if (!puedeGuardar) return;
        clearTimeout(temporizadorAuto);
        temporizadorAuto = setTimeout(() => { if (hayCambiosSinGuardar) guardar(true); }, SEGUNDOS_AUTOGUARDADO * 1000);
    }
    function guardarBorrador() {
        if (!puedeGuardar) return;
        clearTimeout(temporizadorBorrador);
        temporizadorBorrador = setTimeout(() => {
            sincronizarDatosDesdeDOM();
            const borrador = {
                fecha: Date.now(),
                columnas: descripcionesColumnas,
                estudiantes: estudiantesData.map(est => ({
                    id: est.id,
                    inasistencias: est.inasistencias,
                    observacion: est.observacion || '',
                    notas: Object.fromEntries(TIPOS.map(t =>
                        [t, (est.notas[t] || []).map(n => (n && n.valor) || '')]))
                }))
            };
            try { localStorage.setItem(claveBorrador, JSON.stringify(borrador)); } catch (e) { /* sin espacio o bloqueado */ }
        }, 800);
    }
    function borrarBorrador() {
        clearTimeout(temporizadorBorrador);
        try { localStorage.removeItem(claveBorrador); } catch (e) { /* nada */ }
    }
    function recuperarBorrador(borrador) {
        // Las columnas se emparejan por su nombre: si el plan cambió, cada nota
        // vuelve a la columna que se llama igual.
        for (const tipo of TIPOS) {
            const viejas = borrador.columnas?.[tipo] || {};
            const actuales = descripcionesColumnas[tipo];
            borrador.estudiantes.forEach(b => {
                const est = estudiantesData.find(e => String(e.id) === String(b.id));
                if (!est) return;
                if (!est.notas[tipo]) est.notas[tipo] = [];
                (b.notas?.[tipo] || []).forEach((valor, i) => {
                    if (!valor) return;
                    const nombre = viejas[i];
                    let destino = Object.keys(actuales).find(k => actuales[k] === nombre);
                    destino = destino !== undefined ? parseInt(destino, 10) : i;
                    while (est.notas[tipo].length <= destino) est.notas[tipo].push({ valor: '', descripcion: '' });
                    est.notas[tipo][destino].valor = valor;
                });
            });
        }
        borrador.estudiantes.forEach(b => {
            const est = estudiantesData.find(e => String(e.id) === String(b.id));
            if (est && b.inasistencias !== undefined) est.inasistencias = b.inasistencias;
            if (est && b.observacion !== undefined) est.observacion = b.observacion;
        });
        renderizarTabla();
        window.actualizarStatus('pending');
        programarAutoguardado();
    }
    function ofrecerBorrador() {
        if (!puedeGuardar) return;
        let borrador = null;
        try { borrador = JSON.parse(localStorage.getItem(claveBorrador) || 'null'); } catch (e) { borrador = null; }
        if (!borrador || !Array.isArray(borrador.estudiantes)) return;
        const fecha = new Date(borrador.fecha).toLocaleString('es-CO', { dateStyle: 'medium', timeStyle: 'short' });
        const aviso = document.createElement('div');
        aviso.className = 'alert alert-warning d-flex flex-wrap align-items-center gap-2 mx-3 mt-3 mb-0';
        aviso.innerHTML = `<div class="me-auto"><i class="fas fa-life-ring me-2"></i>En este equipo quedaron notas sin guardar del <strong>${fecha}</strong>.</div>
            <button type="button" class="btn btn-sm btn-warning" data-accion="recuperar">Recuperarlas</button>
            <button type="button" class="btn btn-sm btn-outline-secondary" data-accion="descartar">Descartarlas</button>`;
        tablaCalificaciones.closest('.card')?.insertBefore(aviso, tablaCalificaciones.closest('.table-responsive'));
        aviso.addEventListener('click', ev => {
            const accion = ev.target.closest('button')?.dataset.accion;
            if (accion === 'recuperar') { recuperarBorrador(borrador); aviso.remove(); }
            if (accion === 'descartar') { borrarBorrador(); aviso.remove(); }
        });
    }

    // Cada cambio: respaldo inmediato y autoguardado a los 20 s.
    const actualizarStatusOriginal = window.actualizarStatus;
    window.actualizarStatus = function (estado) {
        actualizarStatusOriginal(estado);
        if (estado === 'pending') {
            guardarBorrador();
            if (navigator.onLine) programarAutoguardado(); else mostrarEstadoConexion();
        }
        if (estado === 'saved') hayCambiosSinGuardar = false;
    };
    window.addEventListener('offline', mostrarEstadoConexion);
    window.addEventListener('online', () => {
        if (hayCambiosSinGuardar) guardar(true);
        else window.actualizarStatus('saved');
    });
    window.addEventListener('beforeunload', ev => {
        if (hayCambiosSinGuardar) { ev.preventDefault(); ev.returnValue = ''; }
    });

    // --- INITIALIZATION ---
    renderizarTabla();
    window.actualizarStatus('saved');
    ofrecerBorrador();
    
    // Exponer el array de estudiantes a nivel global (útil para debuggear)
    window.estudiantesData = estudiantesData;
});