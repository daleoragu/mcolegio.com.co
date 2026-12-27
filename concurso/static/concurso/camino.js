/* Mi camino al saber: práctica por área (con explicación inmediata) y simulacro con tiempo. */
(function () {
  const raiz = document.getElementById('camino');
  if (!raiz) return;
  const portada = document.getElementById('cm-portada');
  const juego = document.getElementById('cm-juego');
  const csrf = raiz.querySelector('[name=csrfmiddlewaretoken]').value;
  const LETRAS = ['A', 'B', 'C', 'D'];
  let datos = null, estado = null, reloj = null;

  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));

  async function cargar(area) {
    const url = raiz.dataset.preguntas + (area ? '?area=' + encodeURIComponent(area) : '');
    const r = await fetch(url, {credentials: 'same-origin'});
    datos = await r.json();
    return datos;
  }

  function abrir() { portada.hidden = true; juego.hidden = false; window.scrollTo({top: raiz.offsetTop - 20, behavior: 'smooth'}); }
  function cerrar() { clearInterval(reloj); location.reload(); }

  async function empezar(modo, area) {
    const d = await cargar(modo === 'practica' ? area : '');
    const lista = d.preguntas;
    if (!lista.length) return;
    estado = {modo, area, lista, i: 0, resp: [], ini: Date.now(), elegida: null};
    if (modo === 'simulacro') {
      estado.fin = Date.now() + parseInt(raiz.dataset.minSim, 10) * 60000;
      reloj = setInterval(tic, 1000);
    }
    abrir(); pintar();
  }

  function tic() {
    const quedan = Math.max(0, estado.fin - Date.now());
    const el = juego.querySelector('.cm-reloj');
    if (el) el.textContent = Math.floor(quedan / 60000) + ':' + String(Math.floor(quedan / 1000) % 60).padStart(2, '0');
    if (!quedan) terminar();
  }

  function pintar() {
    const p = estado.lista[estado.i], a = datos.areas[p.area];
    const sim = estado.modo === 'simulacro';
    juego.style.setProperty('--c', a.color);
    juego.innerHTML = `
      <div class="cm-j-barra">
        <button type="button" class="cm-btn cm-btn-sec" data-accion="salir"><i class="fas fa-xmark"></i>Salir</button>
        <span class="cm-j-area"><i class="fas ${esc(a.icono)}"></i>${esc(a.nombre)}${p.comp ? ' · ' + esc(p.comp) : ''}</span>
        <span class="cm-j-n">${estado.i + 1} de ${estado.lista.length}</span>
        ${sim ? '<span class="cm-reloj" aria-label="Tiempo restante"></span>' : ''}
      </div>
      <div class="cm-progreso"><span style="width:${100 * estado.i / estado.lista.length}%"></span></div>
      ${p.lugar ? `<span class="cm-lugar"><i class="fas fa-location-dot"></i>Contexto: ${esc(p.lugar)}</span>` : ''}
      ${p.img ? `<img class="cm-img" src="${esc(p.img)}" alt="${esc(p.alt)}" loading="lazy">` : ''}
      ${p.ctxh ? `<div class="cm-ctx">${p.ctxh}</div>` : ''}
      <p class="cm-enun">${esc(p.enun)}</p>
      <div class="cm-ops">${p.ops.map((o, k) => `<button type="button" class="cm-op" data-op="${k}"><b>${LETRAS[k]}</b><span>${esc(o)}</span></button>`).join('')}</div>
      <div class="cm-retro" hidden></div>
      <div class="cm-acciones">
        ${sim ? '' : '<button type="button" class="cm-btn" data-accion="comprobar" disabled>Comprobar</button>'}
        <button type="button" class="cm-btn" data-accion="siguiente" ${sim ? 'disabled' : 'hidden'}>${estado.i + 1 < estado.lista.length ? 'Siguiente' : 'Ver resultado'}</button>
      </div>`;
    estado.elegida = null;
    if (sim) tic();
  }

  function elegir(k) {
    if (estado.revisada) return;
    estado.elegida = k;
    juego.querySelectorAll('.cm-op').forEach(b => b.classList.toggle('elegida', +b.dataset.op === k));
    const btn = juego.querySelector(estado.modo === 'simulacro' ? '[data-accion=siguiente]' : '[data-accion=comprobar]');
    if (btn) btn.disabled = false;
  }

  function comprobar() {
    const p = estado.lista[estado.i], ok = estado.elegida === p.ok;
    estado.revisada = true;
    juego.querySelectorAll('.cm-op').forEach(b => {
      const k = +b.dataset.op; b.disabled = true;
      if (k === p.ok) b.classList.add('bien'); else if (k === estado.elegida) b.classList.add('mal');
    });
    const r = juego.querySelector('.cm-retro');
    r.hidden = false; r.className = 'cm-retro ' + (ok ? 'bien' : 'mal');
    r.innerHTML = `<b><i class="fas ${ok ? 'fa-circle-check' : 'fa-circle-xmark'}"></i>${ok ? '¡Correcto!' : 'La respuesta correcta es la ' + LETRAS[p.ok]}</b><p>${esc(p.expl)}</p>`;
    juego.querySelector('[data-accion=comprobar]').hidden = true;
    juego.querySelector('[data-accion=siguiente]').hidden = false;
    juego.querySelector('.cm-acciones').scrollIntoView({block: 'nearest', behavior: 'smooth'});
  }

  function siguiente() {
    estado.resp.push({id: estado.lista[estado.i].id, r: estado.elegida});
    estado.revisada = false;
    estado.i += 1;
    if (estado.i < estado.lista.length) pintar(); else terminar();
  }

  async function terminar() {
    clearInterval(reloj);
    // En el simulacro, las preguntas sin responder cuentan como incorrectas.
    estado.lista.slice(estado.resp.length).forEach(p => estado.resp.push({id: p.id, r: null}));
    juego.innerHTML = '<p class="cm-cargando"><i class="fas fa-spinner fa-spin"></i>Calificando…</p>';
    let res = null;
    try {
      const r = await fetch(raiz.dataset.guardar, {method: 'POST', credentials: 'same-origin',
        headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
        body: JSON.stringify({etapa: raiz.dataset.etapa, modo: estado.modo, area: estado.area, respuestas: estado.resp,
                              segundos: Math.round((Date.now() - estado.ini) / 1000)})});
      res = await r.json();
    } catch (e) { res = null; }
    if (!res || !res.ok) { juego.innerHTML = '<p class="cm-vacio">No se pudo guardar el resultado. Revise su conexión e intente de nuevo.</p><button type="button" class="cm-btn" data-accion="salir">Volver</button>'; return; }
    const barras = Object.entries(res.areas).map(([a, p]) => `
      <div class="cm-res-fila" style="--c:${datos.areas[a].color}"><span>${esc(datos.areas[a].nombre)}</span><div class="cm-barra"><span style="width:${p}%"></span></div><b>${p}</b></div>`).join('');
    const grande = res.global != null ? `${res.global}<small>/500</small>` : `${res.puntaje}<small>/100</small>`;
    const msg = res.puntaje >= 80 ? '¡Excelente! Vas muy bien en tu camino.' : res.puntaje >= 60 ? 'Buen trabajo. Repasa las explicaciones y vuelve a intentarlo.' : 'Cada intento cuenta: practica de nuevo y verás cómo mejoras.';
    juego.innerHTML = `
      <div class="cm-resultado">
        <i class="fas ${estado.modo === 'simulacro' ? 'fa-flag-checkered' : 'fa-star'} cm-res-ico"></i>
        <div class="cm-res-num">${grande}</div>
        <p>${msg}</p>
        <div class="cm-res-areas">${barras}</div>
        ${res.global != null ? '<p class="cm-nota">Puntaje global calculado como en Saber 11: las cuatro primeras pruebas pesan 3 e inglés pesa 1. Es una práctica, no un resultado oficial.</p>' : ''}
        <div class="cm-acciones">
          ${estado.modo === 'practica' ? `<button type="button" class="cm-btn" data-accion="practicar" data-area="${esc(estado.area)}">Practicar otra vez</button>` : ''}
          <button type="button" class="cm-btn cm-btn-sec" data-accion="salir">Volver al camino</button>
        </div>
      </div>`;
  }

  raiz.addEventListener('click', e => {
    const op = e.target.closest('.cm-op');
    if (op && !op.disabled) { elegir(+op.dataset.op); return; }
    const b = e.target.closest('[data-accion]');
    if (!b || b.disabled) return;
    const acc = b.dataset.accion;
    if (acc === 'practicar') empezar('practica', b.dataset.area);
    else if (acc === 'simulacro') { if (confirm('El simulacro tiene tiempo y verás los resultados al final. ¿Empezamos?')) empezar('simulacro'); }
    else if (acc === 'comprobar') comprobar();
    else if (acc === 'siguiente') siguiente();
    else if (acc === 'salir') { if (!estado || estado.i >= estado.lista.length || confirm('¿Salir? Se perderá este intento.')) cerrar(); }
  });
})();
