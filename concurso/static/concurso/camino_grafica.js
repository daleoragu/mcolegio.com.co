/* Gráficas de las preguntas de Mi camino al saber (barras, línea, puntos y tabla), dibujadas en SVG.
   Especificación: {tipo, titulo, x: [etiquetas], y: [valores] | series: [{nombre, v: [...]}], ejeX, ejeY, valores, unidad,
   pts: [[x, y], ...] (puntos), cols, filas (tabla)}. */
window.caminoGrafica = (function () {
  const SERIES = ['#257de0', '#f47230', '#00b894'];
  const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const num = v => (Math.round(v * 100) / 100).toLocaleString('es-CO');
  function paso(max) {   // escala «bonita»: 4 a 6 divisiones
    const bruto = max / 5, p = Math.pow(10, Math.floor(Math.log10(bruto || 1))), r = bruto / p;
    return (r <= 1 ? 1 : r <= 2 ? 2 : r <= 2.5 ? 2.5 : r <= 5 ? 5 : 10) * p;
  }
  function escala(min, max) {
    const lo = Math.min(0, min), d = paso((max - lo) || 1);
    return {lo: Math.floor(lo / d) * d, hi: Math.ceil(max / d) * d || d, d};
  }
  function tabla(g) {
    return `<div class="cmg-tabla-caja"><table class="cmg-tabla">${g.cols ? `<thead><tr>${g.cols.map(c => `<th>${esc(c)}</th>`).join('')}</tr></thead>` : ''}
      <tbody>${(g.filas || []).map(f => `<tr>${f.map((c, i) => i ? `<td>${esc(c)}</td>` : `<th scope="row">${esc(c)}</th>`).join('')}</tr>`).join('')}</tbody></table></div>`;
  }
  function plano(g) {
    const W = 480, H = 300, m = {i: 62, d: 18, a: g.valores ? 28 : 16, b: 52};
    const series = g.series || [{nombre: '', v: g.y || []}];
    const pts = g.pts || [];
    const todos = g.tipo === 'puntos' ? pts.map(p => p[1]) : series.flatMap(s => s.v);
    // Un plano cartesiano puede fijar su rango y su paso (min, max, paso) para leer coordenadas exactas.
    const fija = g.tipo === 'puntos' && g.paso ? {lo: g.min || 0, hi: g.max, d: g.paso} : null;
    const ey = fija || escala(Math.min(...todos), Math.max(...todos));
    const ancho = W - m.i - m.d, alto = H - m.a - m.b;
    const Y = v => m.a + alto * (1 - (v - ey.lo) / (ey.hi - ey.lo));
    let s = '';
    for (let v = ey.lo; v <= ey.hi + 1e-9; v += ey.d)
      s += `<line x1="${m.i}" x2="${W - m.d}" y1="${Y(v)}" y2="${Y(v)}" class="cmg-rej"/><text x="${m.i - 8}" y="${Y(v) + 4}" text-anchor="end" class="cmg-txt">${num(v)}</text>`;
    s += `<line x1="${m.i}" x2="${W - m.d}" y1="${Y(Math.max(0, ey.lo))}" y2="${Y(Math.max(0, ey.lo))}" class="cmg-base"/>`;
    if (g.tipo === 'puntos') {
      const xs = pts.map(p => p[0]), ex = fija || escala(Math.min(...xs), Math.max(...xs));
      const X = v => m.i + ancho * (v - ex.lo) / (ex.hi - ex.lo);
      for (let v = ex.lo; v <= ex.hi + 1e-9; v += ex.d) s += (fija ? `<line x1="${X(v)}" x2="${X(v)}" y1="${m.a}" y2="${H - m.b}" class="cmg-rej"/>` : '') + `<text x="${X(v)}" y="${H - m.b + 22}" text-anchor="middle" class="cmg-txt">${num(v)}</text>`;
      pts.forEach(p => { s += `<circle cx="${X(p[0])}" cy="${Y(p[1])}" r="5" class="cmg-pt" style="fill:${SERIES[0]}"><title>${p[2] ? esc(p[2]) : `(${num(p[0])}, ${num(p[1])})`}</title></circle>`
        + (p[2] ? `<text x="${X(p[0]) + 9}" y="${Y(p[1]) - 9}" class="cmg-txt cmg-etq">${esc(p[2])}</text>` : ''); });
    } else {
      const x = g.x || [], n = x.length, banda = ancho / Math.max(1, n);
      x.forEach((e, i) => { s += `<text x="${m.i + banda * (i + .5)}" y="${H - m.b + 22}" text-anchor="middle" class="cmg-txt">${esc(e)}</text>`; });
      series.forEach((se, k) => {
        const col = SERIES[k % SERIES.length];
        if (g.tipo === 'linea') {
          const P = se.v.map((v, i) => [m.i + banda * (i + .5), Y(v)]);
          s += `<polyline points="${P.map(p => p.join(',')).join(' ')}" fill="none" stroke="${col}" stroke-width="2"/>`;
          P.forEach((p, i) => { s += `<circle cx="${p[0]}" cy="${p[1]}" r="5" class="cmg-pt" style="fill:${col}"><title>${esc(x[i])}: ${num(se.v[i])}${esc(g.unidad || '')}</title></circle>`;
            if (g.valores) s += `<text x="${p[0]}" y="${p[1] - 10}" text-anchor="middle" class="cmg-val">${num(se.v[i])}</text>`; });
        } else {
          const nb = series.length, bw = Math.min(56, (banda - 12) / nb);
          se.v.forEach((v, i) => {
            const x0 = m.i + banda * (i + .5) - bw * nb / 2 + bw * k + 1, y0 = Y(Math.max(0, v)), y1 = Y(Math.min(0, v)), h = Math.max(1, y1 - y0);
            s += `<path d="M${x0},${y0 + h} V${y0 + 4} Q${x0},${y0} ${x0 + 4},${y0} H${x0 + bw - 6} Q${x0 + bw - 2},${y0} ${x0 + bw - 2},${y0 + 4} V${y0 + h} Z" fill="${col}"><title>${esc(x[i])}: ${num(v)}${esc(g.unidad || '')}</title></path>`;
            if (g.valores) s += `<text x="${x0 + (bw - 2) / 2}" y="${y0 - 6}" text-anchor="middle" class="cmg-val">${num(v)}</text>`;
          });
        }
      });
    }
    if (g.ejeY) s += `<text transform="translate(16 ${m.a + alto / 2}) rotate(-90)" text-anchor="middle" class="cmg-eje">${esc(g.ejeY)}</text>`;
    if (g.ejeX) s += `<text x="${m.i + ancho / 2}" y="${H - 4}" text-anchor="middle" class="cmg-eje">${esc(g.ejeX)}</text>`;
    const ley = series.length > 1 ? `<div class="cmg-ley">${series.map((se, k) => `<span><i style="background:${SERIES[k % SERIES.length]}"></i>${esc(se.nombre)}</span>`).join('')}</div>` : '';
    return `${ley}<svg viewBox="0 0 ${W} ${H}" class="cmg-svg" role="img" aria-label="${esc(g.titulo || 'Gráfica')}">${s}</svg>`;
  }
  return function (g) {
    if (!g || !g.tipo) return '';
    let cuerpo = '';
    try { cuerpo = g.tipo === 'tabla' ? tabla(g) : plano(g); } catch (e) { return ''; }
    return `<figure class="cmg">${g.titulo ? `<figcaption>${esc(g.titulo)}</figcaption>` : ''}${cuerpo}</figure>`;
  };
})();
