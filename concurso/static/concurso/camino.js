/* Mi camino al saber: práctica por área o habilidad, simulacro de la etapa, simulacro armado y simulacro asignado. */
(function () {
  const raiz = document.getElementById('camino');
  if (!raiz) return;
  const portada = document.getElementById('cm-portada');
  const juego = document.getElementById('cm-juego');
  const csrf = raiz.querySelector('[name=csrfmiddlewaretoken]').value;
  const LETRAS = ['A', 'B', 'C', 'D'];
  let datos = null, estado = null, reloj = null;

  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const $ = s => raiz.querySelector(s);
  // Dibujos de mcolegio (adornos). Si no hay dirección, queda el ícono de siempre.
  const dibujo = (u, px, ic) => u ? `<img src="${esc(u)}" alt="" width="${px}" height="${px}">` : `<i class="fas ${ic}"></i>`;
  const DIB_PISTA = dibujo(raiz.dataset.dibPista, 24, 'fa-lightbulb'), DIB_PIZARRA = dibujo(raiz.dataset.dibPizarra, 26, 'fa-pen-ruler');
  const graf = g => (window.caminoGrafica && g ? window.caminoGrafica(g) : '');

  async function cargar(params) {
    const r = await fetch(raiz.dataset.preguntas + '?' + new URLSearchParams(params), {credentials: 'same-origin'});
    if (!r.ok) throw new Error('sin preguntas');
    return r.json();
  }

  // Modo foco: la pregunta ocupa toda la pantalla, sin menús ni distracciones; solo salir, el avance y la pregunta.
  function abrir() {
    if (portada) portada.hidden = true;
    juego.hidden = false; juego.classList.add('cm-foco'); document.body.classList.add('cm-foco-on');
  }
  function cerrar() {
    clearInterval(reloj);
    if (document.fullscreenElement && document.exitFullscreen) document.exitFullscreen().catch(() => {});
    location.reload();
  }
  const PANTALLA = !!(document.fullscreenEnabled && juego.requestFullscreen);
  function pantallaCompleta() {
    if (document.fullscreenElement) document.exitFullscreen().catch(() => {});
    else juego.requestFullscreen().catch(() => {});
  }
  document.addEventListener('fullscreenchange', () => {
    const b = juego.querySelector('[data-accion=pantalla] i');
    if (b) b.className = 'fas ' + (document.fullscreenElement ? 'fa-compress' : 'fa-expand');
  });

  // Barra de avance por segmentos: uno por pregunta, de color según cómo le fue (en simulacro no revela si acertó).
  function segmentos() {
    return estado.lista.map((_, k) => {
      const m = estado.marcas[k] || (k === estado.i ? 'actual' : '');
      return `<span class="${m}"></span>`;
    }).join('');
  }
  // Pizarra para hacer procesos a mano (como el borrador de Khan Academy), en las áreas con cuentas.
  const AREAS_PIZARRA = ['matematicas', 'ciencias'];
  const conPizarra = p => !!p && AREAS_PIZARRA.includes(p.area);
  let piz = null;
  const crearPizarra = () => window.PizarraMano.crear();
  function pizarra(abrirla) {
    if (!piz) piz = crearPizarra();
    piz.abierta = abrirla == null ? !piz.abierta : abrirla;
    if (piz.abierta && !piz.el.isConnected) juego.appendChild(piz.el);
    if (!piz.abierta) piz.el.remove();  // al cerrar se quita (los trazos se guardan hasta la siguiente pregunta)
    juego.classList.toggle('piz-on', piz.abierta);
    const b = juego.querySelector('.cm-f-cab [data-accion=pizarra]');
    if (b) b.classList.toggle('activo', piz.abierta);
    if (piz.abierta) requestAnimationFrame(ajustarPizarra);
  }
  function ajustarPizarra() {
    const cab = juego.querySelector('.cm-f-cab');
    if (cab) piz.el.style.top = cab.offsetHeight + 'px';
    piz.redibujar();
  }

  function cabecera(conN = true) {
    const p = estado.lista[estado.i];
    return `<header class="cm-f-cab">
        <button type="button" class="cm-f-ico" data-accion="salir" aria-label="Salir" title="Salir"><i class="fas fa-xmark"></i></button>
        <div class="cm-f-prog" role="progressbar" aria-valuemin="0" aria-valuemax="${estado.lista.length}" aria-valuenow="${Math.min(estado.i, estado.lista.length)}">${segmentos()}</div>
        ${conN ? `<span class="cm-j-n">${Math.min(estado.i + 1, estado.lista.length)}/${estado.lista.length}</span>` : ''}
        ${estado.fin ? '<span class="cm-reloj" aria-label="Tiempo restante"></span>' : ''}
        ${conN && conPizarra(p) ? `<button type="button" class="cm-f-piz${piz && piz.abierta ? ' activo' : ''}" data-accion="pizarra" title="Abrir una pizarra para hacer procesos a mano">${DIB_PIZARRA}<span>Pizarra</span></button>` : ''}
        ${PANTALLA ? `<button type="button" class="cm-f-ico" data-accion="pantalla" aria-label="Pantalla completa" title="Pantalla completa"><i class="fas ${document.fullscreenElement ? 'fa-compress' : 'fa-expand'}"></i></button>` : ''}
      </header>`;
  }

  // modo: practica | simulacro | armado | asignado
  async function empezar(modo, opc = {}) {
    let params = {}, seg = 0, retro = modo === 'practica';
    if (opc.repaso) params = {repaso: 1};
    else if (modo === 'practica') { params = {area: opc.area}; if (opc.comp) params.comp = opc.comp; }
    else if (modo === 'asignado') params = {sim: opc.sim};
    else if (modo === 'armado' && opc.preset) {
      const d = opc.preset;
      params = {armar: 1, areas: d.areas || '', comps: d.comps || '', n: d.n || 20};
      seg = +(d.t || 0);
      retro = d.retro === 'cada';
    }
    else if (modo === 'armado') {
      const f = $('#cm-armar');
      const areas = [...f.querySelectorAll('[name=areas]:checked')].map(x => x.value);
      const comps = [...f.querySelectorAll('[name=comps]:checked')].map(x => x.value);
      if (!areas.length) { alert('Escoja al menos un área.'); return; }
      params = {armar: 1, areas: areas.join(','), comps: comps.join(','), n: f.querySelector('[name=n]').value};
      seg = +f.querySelector('[name=t]').value;
      retro = f.querySelector('[name=retro]').value === 'cada';
    }
    try { datos = await cargar(params); } catch (e) { alert('No se pudieron cargar las preguntas.'); return; }
    const lista = datos.preguntas;
    if (!lista.length) { alert('Aún no hay preguntas para esa selección.'); return; }
    estado = {modo, area: opc.area || '', comp: opc.comp || '', lista, i: 0, resp: [], ini: Date.now(), elegida: null, retro, sim: datos.sim || null,
              titulo: datos.titulo || (opc.repaso ? 'Repaso de mis errores' : ''), repaso: !!opc.repaso, marcas: []};
    let ms = 0;
    if (modo === 'simulacro') ms = parseInt(raiz.dataset.minSim, 10) * 60000;
    else if (modo === 'armado' && seg) ms = seg * 1000 * lista.length;
    else if (modo === 'asignado' && datos.minutos) ms = datos.minutos * 60000;
    if (ms) { estado.fin = Date.now() + ms; reloj = setInterval(tic, 1000); }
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
    juego.style.setProperty('--c', a.color);
    juego.innerHTML = `
      ${cabecera()}
      <div class="cm-f-cuerpo"><article class="cm-f-hoja">
        <div class="cm-f-tema">
          <span class="cm-f-chip">${a.dib ? `<img src="${esc(a.dib)}" alt="" width="24" height="24">` : ''}${esc(a.nombre)}</span>
          ${p.comp ? `<span>${esc(p.comp)}</span>` : ''}${estado.titulo ? `<span class="cm-f-tit">${esc(estado.titulo)}</span>` : ''}
        </div>
        ${p.lugar ? `<span class="cm-lugar"><i class="fas fa-location-dot"></i>Contexto: ${esc(p.lugar)}</span>` : ''}
        ${p.img ? `<img class="cm-img" src="${esc(p.img)}" alt="${esc(p.alt)}" loading="lazy">` : ''}
        ${p.ctxh ? `<div class="cm-ctx">${p.ctxh}</div>` : ''}
        ${graf(p.graf)}
        <p class="cm-enun">${esc(p.enun)}</p>
        <div class="cm-ops">${p.ops.map((o, k) => `<button type="button" class="cm-op" data-op="${k}"><b>${LETRAS[k]}</b><span>${esc(o)}</span></button>`).join('')}</div>
        <div class="cm-pistas"></div>
      </article></div>
      <footer class="cm-f-pie">
        <div class="cm-retro" hidden></div>
        <div class="cm-acciones">
          ${conPistas(p) ? `<button type="button" class="cm-btn cm-btn-pista" data-accion="pista">${DIB_PISTA}Pedir una pista</button>` : ''}
          ${estado.retro ? '<button type="button" class="cm-btn" data-accion="comprobar" disabled>Comprobar</button>' : ''}
          <button type="button" class="cm-btn" data-accion="siguiente" ${estado.retro ? 'hidden' : 'disabled'}>${estado.i + 1 < estado.lista.length ? 'Siguiente' : 'Terminar'}<i class="fas fa-arrow-right"></i></button>
        </div>
      </footer>`;
    juego.querySelector('.cm-f-cuerpo').scrollTop = 0;
    // La pizarra se limpia en cada pregunta y sigue abierta si el estudiante la estaba usando.
    if (piz) { piz.limpiar(); if (conPizarra(p) && piz.abierta) { juego.appendChild(piz.el); juego.classList.add('piz-on'); requestAnimationFrame(ajustarPizarra); } else juego.classList.remove('piz-on'); }
    estado.elegida = null; estado.revisada = false; estado.pv = 0;
    if (estado.fin) tic();
  }

  // Pistas como en Khan Academy: se piden una a una y, si usa alguna, la pregunta no suma al dominio.
  const conPistas = p => estado.retro && p.pistas && p.pistas.length > 0;
  function pista() {
    const p = estado.lista[estado.i], ps = p.pistas || [];
    if (estado.revisada || estado.pv >= ps.length) return;
    estado.pv += 1;
    const caja = juego.querySelector('.cm-pistas');
    caja.innerHTML = (estado.pv === 1 ? '<p class="cm-pista-aviso"><i class="fas fa-circle-info"></i>Usaste una pista: esta pregunta ya no suma a tu dominio, pero te ayuda a aprender.</p>' : '') +
      ps.slice(0, estado.pv).map((x, i) => `<div class="cm-pista ${x.final ? 'final' : ''}"><b>${DIB_PISTA}${x.final ? 'Última pista' : 'Pista ' + (i + 1)}</b>${x.t ? `<p>${esc(x.t)}</p>` : ''}${graf(x.graf)}</div>`).join('');
    const b = juego.querySelector('[data-accion=pista]');
    if (estado.pv >= ps.length) b.remove();
    else b.innerHTML = `${DIB_PISTA}Otra pista (${estado.pv + 1} de ${ps.length})`;
    caja.lastElementChild.scrollIntoView({block: 'nearest', behavior: 'smooth'});
  }

  function elegir(k) {
    if (estado.revisada) return;
    estado.elegida = k;
    juego.querySelectorAll('.cm-op').forEach(b => b.classList.toggle('elegida', +b.dataset.op === k));
    const btn = juego.querySelector(estado.retro ? '[data-accion=comprobar]' : '[data-accion=siguiente]');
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
    estado.marcas[estado.i] = ok ? (estado.pv ? 'pista' : 'bien') : 'mal';
    juego.querySelector('.cm-f-pie').className = 'cm-f-pie ' + (ok ? 'bien' : 'mal');
    juego.querySelector('.cm-f-prog').innerHTML = segmentos();
    r.innerHTML = `<b><i class="fas ${ok ? 'fa-circle-check' : 'fa-circle-xmark'}"></i>${ok ? (estado.pv ? '¡Correcto, con pista!' : '¡Correcto!') : 'La respuesta correcta es la ' + LETRAS[p.ok]}</b>${ok && estado.pv ? '<small>Con pista no suma al dominio. Cuando la sepas sin ayuda, sí contará.</small>' : ''}<p>${esc(p.expl)}</p>`;
    juego.querySelector('[data-accion=comprobar]').hidden = true;
    const bp = juego.querySelector('[data-accion=pista]'); if (bp) bp.remove();
    const sig = juego.querySelector('[data-accion=siguiente]'); sig.hidden = false; sig.disabled = false; sig.focus({preventScroll: true});
  }

  function siguiente() {
    estado.resp.push({id: estado.lista[estado.i].id, r: estado.elegida, p: estado.pv || 0});
    if (!estado.marcas[estado.i]) estado.marcas[estado.i] = 'hecha';
    estado.i += 1;
    if (estado.i < estado.lista.length) pintar(); else terminar();
  }

  function revision() {
    const r = {}; estado.resp.forEach(x => { r[x.id] = x.r; });
    return estado.lista.map((p, i) => {
      const dada = r[p.id], ok = dada === p.ok;
      return `<li class="${ok ? 'bien' : 'mal'}"><div class="cm-rev-cab"><b>${i + 1}.</b> ${esc(p.enun)}<i class="fas ${ok ? 'fa-circle-check' : 'fa-circle-xmark'}"></i></div>
        <p>Tu respuesta: <b>${dada == null ? 'sin responder' : LETRAS[dada] + '. ' + esc(p.ops[dada])}</b>${ok ? '' : ` · Correcta: <b>${LETRAS[p.ok]}. ${esc(p.ops[p.ok])}</b>`}</p>
        ${graf(p.graf)}<p class="cm-rev-expl">${esc(p.expl)}</p></li>`;
    }).join('');
  }

  async function terminar() {
    clearInterval(reloj);
    // Las preguntas sin responder cuentan como incorrectas.
    estado.lista.slice(estado.resp.length).forEach(p => estado.resp.push({id: p.id, r: null}));
    estado.i = estado.lista.length;
    juego.classList.remove('piz-on');
    juego.innerHTML = cabecera(false) + '<div class="cm-f-cuerpo"><p class="cm-cargando"><i class="fas fa-spinner fa-spin"></i>Calificando…</p></div>';
    let res = null;
    try {
      const r = await fetch(raiz.dataset.guardar, {method: 'POST', credentials: 'same-origin',
        headers: {'Content-Type': 'application/json', 'X-CSRFToken': csrf},
        body: JSON.stringify({etapa: raiz.dataset.etapa, modo: estado.modo === 'asignado' ? 'armado' : estado.modo, area: estado.area,
                              sim: estado.sim, respuestas: estado.resp, segundos: Math.round((Date.now() - estado.ini) / 1000)})});
      res = await r.json();
    } catch (e) { res = null; }
    if (!res || !res.ok) { juego.innerHTML = cabecera(false) + '<div class="cm-f-cuerpo"><p class="cm-vacio">No se pudo guardar el resultado. Revise su conexión e intente de nuevo.</p><div class="cm-acciones"><button type="button" class="cm-btn" data-accion="salir">Volver</button></div></div>'; return; }
    const barras = Object.keys(datos.areas).filter(a => a in res.areas).map(a => [a, res.areas[a]]).map(([a, p]) => `
      <div class="cm-res-fila" style="--c:${datos.areas[a].color}"><span>${esc(datos.areas[a].nombre)}</span><div class="cm-barra"><span style="width:${p}%"></span></div><b>${p}</b></div>`).join('');
    const grande = res.global != null ? `${res.global}<small>/500</small>` : `${res.puntaje}<small>/100</small>`;
    const msg = res.puntaje >= 80 ? '¡Excelente! Vas muy bien en tu camino.' : res.puntaje >= 60 ? 'Buen trabajo. Repasa las explicaciones y vuelve a intentarlo.' : 'Cada intento cuenta: practica de nuevo y verás cómo mejoras.';
    const practica = estado.modo === 'practica';
    juego.innerHTML = `${cabecera(false)}<div class="cm-f-cuerpo"><div class="cm-f-hoja">
      <div class="cm-resultado">
        <i class="fas ${practica ? 'fa-star' : 'fa-flag-checkered'} cm-res-ico"></i>
        <div class="cm-res-num">${grande}</div>
        <p>${msg}</p>
        ${res.con_pista ? `<p class="cm-nota"><i class="fas fa-lightbulb"></i> ${res.con_pista} ${res.con_pista === 1 ? 'acierto fue' : 'aciertos fueron'} con pista: cuentan en el puntaje, pero no suben tu dominio. Vuelve a intentarlo sin ayuda.</p>` : ''}
        <div class="cm-res-areas">${barras}</div>
        ${res.global != null ? '<p class="cm-nota">Puntaje global calculado como en Saber 11: las cuatro primeras pruebas pesan 3 e inglés pesa 1. Es una práctica, no un resultado oficial.</p>' : ''}
        <div class="cm-acciones">
          ${practica ? `<button type="button" class="cm-btn" data-accion="otra">Practicar otra vez</button>` : ''}
          <button type="button" class="cm-btn cm-btn-sec" data-accion="salir">Volver</button>
        </div>
      </div>
      ${practica && estado.retro ? '' : `<section class="cm-revision"><h3>Revisa tus respuestas</h3><ol>${revision()}</ol></section>`}
      </div></div>`;
  }

  raiz.addEventListener('click', e => {
    const op = e.target.closest('.cm-op');
    if (op && !op.disabled) { elegir(+op.dataset.op); return; }
    if (e.target.closest('a[href]')) return;
    const b = e.target.closest('[data-accion]');
    if (!b || b.disabled) return;
    const acc = b.dataset.accion;
    if (acc === 'practicar') empezar('practica', {area: b.dataset.area, comp: b.dataset.comp || ''});
    else if (acc === 'otra') empezar('practica', estado.repaso ? {repaso: 1} : {area: estado.area, comp: estado.comp});
    else if (acc === 'repaso') empezar('practica', {repaso: 1});
    else if (acc === 'simulacro') { if (confirm('El simulacro tiene tiempo y verás los resultados al final. ¿Empezamos?')) empezar('simulacro'); }
    else if (acc === 'armar') { e.preventDefault(); empezar('armado'); }
    else if (acc === 'ensayo') empezar('armado', {preset: b.dataset});
    else if (acc === 'lado-movil') { const l = b.closest('.cd-lado'); const ab = !l.classList.contains('abierto'); l.classList.toggle('abierto', ab); b.setAttribute('aria-expanded', String(ab)); }
    else if (acc === 'asignado') { if (confirm('Vas a presentar «' + b.dataset.titulo + '». ¿Empezamos?')) empezar('asignado', {sim: b.dataset.sim}); }
    else if (acc === 'comprobar') comprobar();
    else if (acc === 'pista') pista();
    else if (acc === 'siguiente') siguiente();
    else if (acc === 'pantalla') pantallaCompleta();
    else if (acc === 'pizarra') pizarra();
    else if (acc === 'salir') { if (!estado || estado.i >= estado.lista.length || confirm('¿Salir? Se perderá este intento.')) cerrar(); }
  });
  // Desde la lección (presentación) se llega con ?reto=<habilidad>: el reto de esa habilidad empieza solo.
  (function () {
    const reto = new URLSearchParams(location.search).get('reto');
    const b = reto && [...raiz.querySelectorAll('[data-accion="practicar"][data-comp]')].find(x => x.dataset.comp === reto);
    if (b) { history.replaceState(null, '', location.pathname); empezar('practica', {area: b.dataset.area, comp: reto}); }
  })();
  // Teclado en el modo foco: A-D o 1-4 eligen; Enter comprueba o pasa a la siguiente.
  document.addEventListener('keydown', e => {
    if (!juego.classList.contains('cm-foco') || !estado || estado.i >= estado.lista.length) return;
    if (e.ctrlKey || e.metaKey || e.altKey || /INPUT|TEXTAREA|SELECT/.test(e.target.tagName)) return;
    if (e.key === 'Escape' && piz && piz.abierta) { pizarra(false); return; }
    const k = 'abcd'.indexOf(e.key.toLowerCase()), n = '1234'.indexOf(e.key);
    const op = k >= 0 ? k : n;
    if (op >= 0 && op < estado.lista[estado.i].ops.length) { e.preventDefault(); elegir(op); return; }
    if (e.key === 'Enter' && !e.target.closest('button')) {
      const b = [...juego.querySelectorAll('[data-accion=comprobar],[data-accion=siguiente]')].find(x => !x.hidden && !x.disabled);
      if (b) { e.preventDefault(); b.click(); }
    }
  });
  // En «Arma tu simulacro», al marcar un área se muestran sus habilidades.
  raiz.addEventListener('change', e => {
    const ch = e.target.closest('[name=areas]');
    if (ch) { const box = raiz.querySelector(`[data-comps-de="${ch.value}"]`); if (box) box.hidden = !ch.checked; }
  });
})();
