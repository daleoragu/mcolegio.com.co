/* Mi camino al saber: presentación interactiva de una habilidad (lección).
   Diapositivas: portada, texto, lista, pasos (aparecen uno a uno), tema, ejemplo (responder, pistas, solución) y cierre.
   Se recorre con los botones, las flechas del teclado, la barra espaciadora o deslizando el dedo. */
(function () {
  const raiz = document.getElementById('lc');
  if (!raiz) return;
  const D = JSON.parse(document.getElementById('lc-datos').textContent);
  const escena = document.getElementById('lc-escena');
  const puntos = document.getElementById('lc-puntos');
  const prog = document.getElementById('lc-prog');
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const graf = g => (window.caminoGrafica && g ? window.caminoGrafica(g) : '');
  const L = 'ABCD';
  let i = 0, paso = 0;              // diapositiva actual y cuántos pasos se ven (en «pasos»)
  const ej = {};                    // estado de cada ejemplo: {elegida, pistas, resuelto}

  function lista(items, clase) {
    return `<ul class="lc-lista ${clase || ''}">${items.map(x => `<li>${esc(x)}</li>`).join('')}</ul>`;
  }

  function ejemplo(d, k) {
    const p = d.p, st = ej[k] || (ej[k] = {elegida: null, pistas: 0, resuelto: false});
    const pistas = (p.pistas || []).filter(x => !x.final);
    const fin = (p.pistas || []).find(x => x.final);
    const ops = p.ops.map((o, j) => {
      let c = '';
      if (st.resuelto && j === p.ok) c = 'ok';
      else if (st.elegida === j) c = j === p.ok ? 'ok' : 'mal';
      return `<button type="button" class="lc-op ${c}" data-op="${j}" ${st.resuelto ? 'disabled' : ''}><b>${L[j]}</b><span>${esc(o)}</span></button>`;
    }).join('');
    const vistas = pistas.slice(0, st.pistas).map((x, j) =>
      `<div class="lc-pista"><b><i class="fas fa-lightbulb"></i>Pista ${j + 1}</b>${x.t ? `<p>${esc(x.t)}</p>` : ''}${graf(x.graf)}</div>`).join('');
    const msg = st.resuelto ? `<div class="lc-sol"><b><i class="fas fa-check-circle"></i>Respuesta: ${L[p.ok]}</b><p>${esc(fin ? fin.t : p.expl)}</p></div>`
      : st.elegida !== null ? `<div class="lc-aviso ${st.elegida === p.ok ? 'bien' : ''}">${st.elegida === p.ok ? '¡Muy bien! Mira la solución para confirmar tu razonamiento.' : 'Todavía no. Pide una pista o intenta otra opción.'}</div>` : '';
    return `<div class="lc-ej">
      <div class="lc-ej-preg">
        ${p.lugar ? `<span class="lc-lugar"><i class="fas fa-location-dot"></i>${esc(p.lugar)}</span>` : ''}
        ${p.ctxh ? `<div class="lc-ctx">${p.ctxh}</div>` : ''}
        ${p.img ? `<img class="lc-img" src="${esc(p.img)}" alt="${esc(p.alt)}" loading="lazy">` : ''}
        ${graf(p.graf)}
        <p class="lc-enun">${esc(p.enun)}</p>
        <div class="lc-ops">${ops}</div>
      </div>
      <div class="lc-ej-ayuda">
        <p class="lc-ej-guia"><i class="fas fa-hand-pointer"></i>Primero intenta responder. Si te atascas, pide una pista.</p>
        ${vistas}${msg}
        <div class="lc-ej-bot">
          ${!st.resuelto && st.pistas < pistas.length ? `<button type="button" class="lc-b" data-pista><i class="fas fa-lightbulb"></i>Ver pista ${st.pistas + 1} de ${pistas.length}</button>` : ''}
          ${!st.resuelto ? '<button type="button" class="lc-b lc-b-sol" data-sol><i class="fas fa-eye"></i>Ver solución</button>' : ''}
        </div>
      </div>
    </div>`;
  }

  function pintar() {
    const d = D[i];
    let h = '';
    if (d.t === 'portada') {
      h = `<div class="lc-portada"><span class="lc-chip">${esc(d.area)} · ${esc(d.etapa)}</span>
        <h1>${esc(d.hab)}</h1>${d.idea ? `<p class="lc-idea">${esc(d.idea)}</p>` : ''}
        <div class="lc-datos">${d.peso ? `<span><i class="fas fa-chart-pie"></i>Cerca del ${d.peso} % de la prueba</span>` : ''}<span><i class="fas fa-list-check"></i>${d.n} preguntas para practicar</span></div>
        <p class="lc-tip"><i class="fas fa-keyboard"></i>Avanza con las flechas, la barra espaciadora o deslizando.</p></div>`;
    } else if (d.t === 'texto') {
      h = `<h2><i class="fas ${d.ic}"></i>${esc(d.tit)}</h2><p class="lc-grande">${esc(d.p)}</p>${d.extra ? `<p class="lc-extra"><b>En la prueba:</b> ${esc(d.extra)}</p>` : ''}`;
    } else if (d.t === 'lista') {
      h = `<h2><i class="fas ${d.ic}"></i>${esc(d.tit)}</h2>${lista(d.lista, d.clase)}`;
    } else if (d.t === 'pasos') {
      h = `<h2><i class="fas ${d.ic}"></i>${esc(d.tit)}</h2><ol class="lc-pasos">${d.lista.map((x, j) =>
        `<li class="${j < paso ? 'visto' : ''}"><span>${j + 1}</span><p>${esc(x)}</p></li>`).join('')}</ol>
        ${paso < d.lista.length ? '<p class="lc-tip"><i class="fas fa-hand-pointer"></i>Pulsa «Siguiente» para ver el siguiente paso.</p>' : ''}`;
    } else if (d.t === 'tema') {
      h = `<span class="lc-chip">Temática</span><h2><i class="fas ${d.ic}"></i>${esc(d.tit)}</h2>
        <p class="lc-sub">Lo que conviene saber antes de practicar (${d.n} preguntas de esta temática):</p>${lista(d.lista, 'ideas')}`;
    } else if (d.t === 'ejemplo') {
      h = `<h2><i class="fas fa-pen-to-square"></i>${esc(d.tit)}</h2>${ejemplo(d, i)}`;
    } else if (d.t === 'cierre') {
      h = `<div class="lc-portada"><span class="lc-medalla"><i class="fas fa-flag-checkered"></i></span><h1>¡Lección terminada!</h1>
        ${d.consejo ? `<p class="lc-idea">${esc(d.consejo)}</p>` : ''}
        <div class="lc-fin"><a class="lc-b lc-b-pri" href="${esc(raiz.dataset.practicar)}"><i class="fas fa-bolt"></i>Practicar ${esc(d.hab)}</a>
        ${raiz.dataset.siguiente ? `<a class="lc-b" href="${esc(raiz.dataset.siguiente)}"><i class="fas fa-forward"></i>Siguiente lección: ${esc(d.sig)}</a>` : ''}
        <button type="button" class="lc-b" data-ir-a="0"><i class="fas fa-rotate-left"></i>Ver de nuevo</button></div></div>`;
    }
    escena.innerHTML = `<div class="lc-diapo t-${d.t}">${h}</div>`;
    prog.style.width = `${Math.round(100 * (i + 1) / D.length)}%`;
    puntos.innerHTML = D.map((x, j) => `<button type="button" role="tab" class="${j === i ? 'activo' : ''}" data-ir-a="${j}" aria-label="Diapositiva ${j + 1}" aria-selected="${j === i}"></button>`).join('');
    raiz.querySelector('[data-ir="-1"]').disabled = i === 0 && paso === 0;
    raiz.querySelector('[data-ir="1"]').disabled = i === D.length - 1;
  }

  function mover(dir) {
    const d = D[i];
    if (dir > 0 && d.t === 'pasos' && paso < d.lista.length) { paso++; return pintar(); }
    const j = i + dir;
    if (j < 0 || j >= D.length) return;
    i = j;
    paso = dir < 0 && D[i].t === 'pasos' ? D[i].lista.length : 0;
    pintar();
    escena.scrollTop = 0;
  }

  raiz.addEventListener('click', ev => {
    const b = ev.target.closest('button, a');
    if (!b) return;
    if (b.dataset.ir) mover(+b.dataset.ir);
    else if (b.dataset.irA !== undefined) { i = +b.dataset.irA; paso = 0; pintar(); }
    else if (b.dataset.op !== undefined) { ej[i].elegida = +b.dataset.op; pintar(); }
    else if (b.hasAttribute('data-pista')) { ej[i].pistas++; pintar(); }
    else if (b.hasAttribute('data-sol')) { ej[i].resuelto = true; pintar(); }
  });
  document.addEventListener('keydown', ev => {
    if (ev.target.closest('input, textarea, select')) return;
    if (ev.key === 'ArrowRight' || ev.key === 'PageDown' || (ev.key === ' ' && !ev.target.closest('button'))) { ev.preventDefault(); mover(1); }
    else if (ev.key === 'ArrowLeft' || ev.key === 'PageUp') { ev.preventDefault(); mover(-1); }
  });
  let x0 = null;
  escena.addEventListener('touchstart', ev => { x0 = ev.touches[0].clientX; }, {passive: true});
  escena.addEventListener('touchend', ev => {
    if (x0 === null) return;
    const dx = ev.changedTouches[0].clientX - x0;
    x0 = null;
    if (Math.abs(dx) > 60 && !ev.target.closest('.lc-ops, .cmg-tabla-caja')) mover(dx < 0 ? 1 : -1);
  });
  pintar();
})();
