/* Pizarra para hacer procesos a mano (como el borrador de Khan Academy). La usan Mi camino al saber y el concurso docente.
   PizarraMano.crear() devuelve {el, limpiar, redibujar}: el contenedor la agrega y la quita a su gusto. */
(function () {
const COLORES_PIZ = ['#1f2937', '#2563eb', '#dc2626', '#16a34a'];
function crearPizarra() {
  const el = document.createElement('aside');
  el.className = 'cm-piz'; el.setAttribute('aria-label', 'Pizarra');
  el.innerHTML = `<div class="cm-piz-barra">
      <b><i class="fas fa-pen-ruler"></i>Pizarra</b>
      <div class="cm-piz-herr">
        ${COLORES_PIZ.map((c, k) => `<button type="button" class="cm-piz-color${k ? '' : ' activo'}" data-piz="color" data-c="${c}" style="--pc:${c}" aria-label="Color ${k + 1}"></button>`).join('')}
        <button type="button" data-piz="borrar" title="Borrador" aria-label="Borrador"><i class="fas fa-eraser"></i></button>
        <button type="button" data-piz="deshacer" title="Deshacer" aria-label="Deshacer"><i class="fas fa-rotate-left"></i></button>
        <button type="button" data-piz="limpiar" title="Limpiar todo" aria-label="Limpiar todo"><i class="fas fa-trash-can"></i></button>
        <button type="button" data-accion="pizarra" class="cm-piz-cerrar" title="Cerrar pizarra" aria-label="Cerrar pizarra"><i class="fas fa-xmark"></i></button>
      </div>
    </div>
    <div class="cm-piz-lienzo"><canvas></canvas><p class="cm-piz-vacia">Haz aquí tus cuentas y dibujos con el dedo, el lápiz o el mouse.</p></div>`;
  const cv = el.querySelector('canvas'), ctx = cv.getContext('2d');
  const st = {el, cv, ctx, trazos: [], color: COLORES_PIZ[0], borra: false, actual: null, abierta: false};
  const dib = t => {
    ctx.globalCompositeOperation = t.borra ? 'destination-out' : 'source-over';
    ctx.strokeStyle = t.c; ctx.lineWidth = t.borra ? 22 : 3; ctx.lineCap = ctx.lineJoin = 'round';
    ctx.beginPath(); t.pts.forEach(([x, y], i) => i ? ctx.lineTo(x, y) : ctx.moveTo(x, y));
    if (t.pts.length === 1) ctx.lineTo(t.pts[0][0] + .1, t.pts[0][1]);
    ctx.stroke();
  };
  st.redibujar = () => {
    const r = cv.getBoundingClientRect(), dpr = window.devicePixelRatio || 1;
    if (!r.width) return;
    cv.width = Math.round(r.width * dpr); cv.height = Math.round(r.height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0); ctx.clearRect(0, 0, r.width, r.height);
    st.trazos.forEach(dib);
    el.classList.toggle('con-trazos', st.trazos.length > 0);
  };
  st.limpiar = () => { st.trazos = []; st.redibujar(); };
  const pos = e => { const r = cv.getBoundingClientRect(); return [e.clientX - r.left, e.clientY - r.top]; };
  cv.addEventListener('pointerdown', e => {
    e.preventDefault(); cv.setPointerCapture(e.pointerId);
    st.actual = {c: st.color, borra: st.borra, pts: [pos(e)]}; st.trazos.push(st.actual);
    el.classList.add('con-trazos'); dib(st.actual);
  });
  cv.addEventListener('pointermove', e => {
    if (!st.actual) return;
    const evs = e.getCoalescedEvents ? e.getCoalescedEvents() : [e];
    const t = st.actual, desde = t.pts[t.pts.length - 1];
    evs.forEach(x => t.pts.push(pos(x)));
    dib({c: t.c, borra: t.borra, pts: [desde, ...t.pts.slice(-evs.length)]});
  });
  const fin = () => { st.actual = null; };
  cv.addEventListener('pointerup', fin); cv.addEventListener('pointercancel', fin);
  el.addEventListener('click', e => {
    const b = e.target.closest('[data-piz]'); if (!b) return;
    const a = b.dataset.piz;
    if (a === 'color' || a === 'borrar') {
      st.borra = a === 'borrar'; if (a === 'color') st.color = b.dataset.c;
      el.querySelectorAll('[data-piz=color],[data-piz=borrar]').forEach(x => x.classList.toggle('activo', x === b));
    } else if (a === 'deshacer') { st.trazos.pop(); st.redibujar(); }
    else if (a === 'limpiar') st.limpiar();
  });
  new ResizeObserver(() => st.redibujar()).observe(el.querySelector('.cm-piz-lienzo'));
  return st;
}
window.PizarraMano = {crear: crearPizarra};
})();
