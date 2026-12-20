/* Mappo · editor de mapas conceptuales y organizadores gráficos.
   Mappo.Editor(contenedor, mapa, op) arma el editor dentro del contenedor; Mappo.abrirVentana(mapa, op) lo abre a
   pantalla completa encima de la página (para las presentaciones y las plantillas de documentos).
   Se usa así:
     - doble clic en el fondo: idea nueva; doble clic en una idea o en una línea: escribir;
     - arrastrar el círculo azul de una idea hasta otra: las une; soltarlo en el vacío: crea una idea unida;
     - Tab: idea hija; Supr: borrar; Ctrl+Z / Ctrl+Y: deshacer / rehacer; Ctrl+C, Ctrl+V, Ctrl+D; flechas: mover. */
(function () {
    'use strict';
    const M = window.Mappo;
    if (!M) return;
    const NS = 'http://www.w3.org/2000/svg';
    const lim = (x, a, b) => Math.max(a, Math.min(b, x));
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]));
    const RELLENOS = ['#dbeafe', '#dcfce7', '#fef9c3', '#ffedd5', '#fee2e2', '#ede9fe', '#fce7f3', '#e0f2fe', '#f1f5f9', '#ffffff'];
    const TINTAS = ['#2563eb', '#16a34a', '#ca8a04', '#ea580c', '#dc2626', '#7c3aed', '#db2777', '#0284c7', '#475569', '#1f2937'];
    const FUENTES = ['Nunito', 'Caveat', 'Patrick Hand', 'Fredoka', 'Bebas Neue', 'Merriweather', 'Kalam', 'Indie Flower',
        'Gloria Hallelujah', 'Shadows Into Light', 'Amatic SC', 'Permanent Marker', 'Dancing Script', 'Schoolbell'];
    let portapapeles = null;

    const opciones = (lista, actual) => lista.map(([v, t]) => `<option value="${esc(v)}"${v === actual ? ' selected' : ''}>${esc(t)}</option>`).join('');

    // Miniatura de un mapa en un canvas (galería de plantillas, Mis mapas).
    function miniatura(canvas, mapa) {
        const r = window.devicePixelRatio || 1, w = canvas.clientWidth || 240, h = canvas.clientHeight || 135;
        canvas.width = Math.round(w * r); canvas.height = Math.round(h * r);
        const ctx = canvas.getContext('2d');
        ctx.scale(r, r);
        M.dibujar(ctx, mapa, w, h);
    }

    class Editor {
        constructor(raiz, mapa, op) {
            this.raiz = raiz;
            this.op = op || {};
            this.m = M.normalizar(mapa || M.plantilla('libre'));
            this.sel = new Set();
            this.vista = {x: 0, y: 0, z: 1};
            this.hist = [JSON.stringify(this.m)]; this.pos = 0; this.ultima = {clave: '', t: 0};
            this.punteros = new Map();
            this.construir();
            requestAnimationFrame(() => { this.ajustarVista(); this.pintar(); this.panel(); });
            if (document.fonts && document.fonts.load) document.fonts.load(`16px ${M.familiaCSS(this.m.fuente)}`).then(() => this.pintar()).catch(() => {});
        }

        mapa() { return JSON.parse(JSON.stringify(this.m)); }
        poner(mapa, sinHistoria) {
            this.m = M.normalizar(mapa); this.sel.clear();
            if (!sinHistoria) this.commit('poner');
            this.ajustarVista(); this.pintar(); this.panel();
        }

        // --- Armado del HTML -------------------------------------------------------------------------------
        construir() {
            const extra = this.op.botones || '';
            this.raiz.classList.add('mp-ed');
            this.raiz.tabIndex = 0;
            this.raiz.innerHTML = `
<div class="mp-barra">
  <button type="button" class="btn btn-sm btn-outline-primary" data-acc="plantillas" title="Empezar desde una plantilla"><i class="fas fa-shapes me-1"></i><span>Plantillas</span></button>
  <button type="button" class="btn btn-sm btn-primary" data-acc="nuevo" title="Idea nueva (también: doble clic en el fondo)"><i class="fas fa-plus me-1"></i><span>Idea</span></button>
  <button type="button" class="btn btn-sm btn-light" data-acc="hija" title="Idea hija de la seleccionada (Tab)"><i class="fas fa-turn-down fa-rotate-270 me-1"></i><span>Hija</span></button>
  <div class="dropdown d-inline-block">
    <button type="button" class="btn btn-sm btn-light dropdown-toggle" data-bs-toggle="dropdown" title="Acomodar todo automáticamente"><i class="fas fa-wand-magic-sparkles me-1"></i><span>Ordenar</span></button>
    <ul class="dropdown-menu">
      <li><button type="button" class="dropdown-item" data-orden="vertical"><i class="fas fa-sitemap me-2"></i>Árbol hacia abajo</button></li>
      <li><button type="button" class="dropdown-item" data-orden="horizontal"><i class="fas fa-sitemap fa-rotate-270 me-2"></i>Hacia la derecha (sinóptico)</button></li>
      <li><button type="button" class="dropdown-item" data-orden="radial"><i class="fas fa-circle-nodes me-2"></i>Alrededor del centro (mapa mental)</button></li>
    </ul>
  </div>
  <div class="dropdown d-inline-block">
    <button type="button" class="btn btn-sm btn-light dropdown-toggle" data-bs-toggle="dropdown" title="Alinear las ideas seleccionadas"><i class="fas fa-align-center me-1"></i><span>Alinear</span></button>
    <ul class="dropdown-menu">
      <li><button type="button" class="dropdown-item" data-alinear="izq">A la izquierda</button></li>
      <li><button type="button" class="dropdown-item" data-alinear="cx">Centradas (vertical)</button></li>
      <li><button type="button" class="dropdown-item" data-alinear="der">A la derecha</button></li>
      <li><button type="button" class="dropdown-item" data-alinear="arr">Arriba</button></li>
      <li><button type="button" class="dropdown-item" data-alinear="cy">En el medio (horizontal)</button></li>
      <li><button type="button" class="dropdown-item" data-alinear="aba">Abajo</button></li>
      <li><hr class="dropdown-divider"></li>
      <li><button type="button" class="dropdown-item" data-alinear="rh">Repartir a lo ancho</button></li>
      <li><button type="button" class="dropdown-item" data-alinear="rv">Repartir a lo alto</button></li>
      <li><button type="button" class="dropdown-item" data-alinear="igual">Igualar el tamaño</button></li>
    </ul>
  </div>
  <span class="mp-sep"></span>
  <button type="button" class="btn btn-sm btn-light" data-acc="deshacer" title="Deshacer (Ctrl+Z)"><i class="fas fa-rotate-left"></i></button>
  <button type="button" class="btn btn-sm btn-light" data-acc="rehacer" title="Rehacer (Ctrl+Y)"><i class="fas fa-rotate-right"></i></button>
  <span class="mp-sep"></span>
  <div class="btn-group btn-group-sm">
    <button type="button" class="btn btn-light" data-acc="alejar" title="Alejar"><i class="fas fa-magnifying-glass-minus"></i></button>
    <button type="button" class="btn btn-light fw-semibold mp-zoom" data-acc="ajustar" title="Ver todo el mapa">100%</button>
    <button type="button" class="btn btn-light" data-acc="acercar" title="Acercar"><i class="fas fa-magnifying-glass-plus"></i></button>
  </div>
  <div class="dropdown d-inline-block">
    <button type="button" class="btn btn-sm btn-light dropdown-toggle" data-bs-toggle="dropdown"><i class="fas fa-download me-1"></i><span>Exportar</span></button>
    <ul class="dropdown-menu dropdown-menu-end">
      <li><button type="button" class="dropdown-item" data-exportar="png"><i class="far fa-image me-2"></i>Imagen (PNG)</button></li>
      <li><button type="button" class="dropdown-item" data-exportar="svg"><i class="fas fa-bezier-curve me-2"></i>Imagen para ampliar (SVG)</button></li>
      <li><button type="button" class="dropdown-item" data-exportar="txt"><i class="far fa-file-lines me-2"></i>Proposiciones (texto)</button></li>
      ${this.op.urlPptx ? '<li><button type="button" class="dropdown-item" data-exportar="pptx"><i class="far fa-file-powerpoint me-2"></i>PowerPoint (editable)</button></li>' : ''}
    </ul>
  </div>
  <button type="button" class="btn btn-sm btn-light mp-solo-movil" data-acc="panel" title="Colores, forma y más"><i class="fas fa-sliders"></i></button>
  <span class="ms-auto d-flex gap-1 flex-wrap mp-extra">${extra}</span>
</div>
<div class="mp-cuerpo">
  <div class="mp-lienzo">
    <svg class="mp-svg" xmlns="${NS}"></svg>
    <textarea class="mp-escribir" hidden spellcheck="true" aria-label="Texto"></textarea>
    <div class="mp-pista">Doble clic en el fondo: idea nueva · Arrastre el <b>círculo azul</b> hasta otra idea para unirlas · <b>Tab</b>: idea hija</div>
  </div>
  <aside class="mp-panel"></aside>
</div>
<div class="mp-galeria" hidden></div>`;
            this.svg = this.raiz.querySelector('.mp-svg');
            this.lienzo = this.raiz.querySelector('.mp-lienzo');
            this.escribir = this.raiz.querySelector('.mp-escribir');
            this.panelEl = this.raiz.querySelector('.mp-panel');
            this.galeria = this.raiz.querySelector('.mp-galeria');
            this.eventos();
        }

        // --- Vista -----------------------------------------------------------------------------------------
        tamLienzo() { return [this.lienzo.clientWidth || 800, this.lienzo.clientHeight || 500]; }
        ajustarVista() {
            const c = M.armar(this.m).caja, [W, H] = this.tamLienzo(), bw = c.x1 - c.x0 + 60, bh = c.y1 - c.y0 + 60;
            const z = lim(Math.min(W / bw, H / bh), 0.08, 1.6);
            this.vista = {z, x: c.x0 - 30 - (W / z - bw) / 2, y: c.y0 - 30 - (H / z - bh) / 2};
            this.pintar();
        }
        zoom(f, px, py) {
            const [W, H] = this.tamLienzo(), v = this.vista;
            px = px == null ? W / 2 : px; py = py == null ? H / 2 : py;
            const ux = v.x + px / v.z, uy = v.y + py / v.z, z = lim(v.z * f, 0.08, 4);
            this.vista = {z, x: ux - px / z, y: uy - py / z};
            this.pintar();
        }
        punto(ev) {
            const r = this.svg.getBoundingClientRect();
            return [this.vista.x + (ev.clientX - r.left) / this.vista.z, this.vista.y + (ev.clientY - r.top) / this.vista.z];
        }
        nodo(id) { return this.m.nodos.find(n => n.id === id); }
        enlace(id) { return this.m.enlaces.find(e => e.id === id); }
        nodosSel() { return this.m.nodos.filter(n => this.sel.has(n.id)); }
        enlacesSel() { return this.m.enlaces.filter(e => this.sel.has(e.id)); }

        // --- Dibujo ------------------------------------------------------------------------------------------
        pintar() {
            const [W, H] = this.tamLienzo(), v = this.vista;
            this.svg.setAttribute('viewBox', `${v.x} ${v.y} ${W / v.z} ${H / v.z}`);
            this.arm = M.armar(this.m);
            const fondo = this.m.fondo || '#ffffff', tinta = M.tintaSobre(fondo);
            const op = {tinta, fondo, fuente: this.m.fuente, editor: true, sel: this.sel};
            const lineas = this.arm.pasos.filter(p => p.clase !== 'nodo').map(p => M.svgPaso(p, op)).join('');
            const nodos = this.arm.pasos.filter(p => p.clase === 'nodo').map(p => M.svgPaso(p, op)).join('');
            let marcas = '';
            const k = 1 / v.z, selN = this.nodosSel();
            selN.forEach(n => {
                marcas += `<rect class="mp-marco" x="${n.x - 5 * k}" y="${n.y - 5 * k}" width="${n.w + 10 * k}" height="${n.h + 10 * k}" rx="${6 * k}" stroke-width="${2 * k}" stroke-dasharray="${6 * k} ${4 * k}"/>`;
            });
            if (selN.length === 1 && !this.editando) {
                const n = selN[0];
                marcas += `<g class="mp-conectar" data-id="${esc(n.id)}" transform="translate(${n.x + n.w + 14 * k} ${n.y - 14 * k}) scale(${k})"><title>Arrastre hasta otra idea para unirlas (o al vacío para crear una)</title>` +
                    `<circle r="13"/><path d="M-5 5 L5 -5 M-1 -5 L5 -5 L5 1" /></g>` +
                    `<rect class="mp-tirador" data-id="${esc(n.id)}" x="${n.x + n.w - 2 * k}" y="${n.y + n.h - 2 * k}" width="${12 * k}" height="${12 * k}" rx="${2 * k}"><title>Cambiar el tamaño</title></rect>`;
            }
            const g = this.gesto;
            if (g && g.modo === 'conectar' && g.fin) {
                const a = this.nodo(g.id);
                marcas += `<line class="mp-goma" x1="${a.x + a.w / 2}" y1="${a.y + a.h / 2}" x2="${g.fin[0]}" y2="${g.fin[1]}" stroke-width="${3 * k}" stroke-dasharray="${8 * k} ${5 * k}"/>`;
            }
            if (g && g.modo === 'marco' && g.fin) {
                const x = Math.min(g.ini[0], g.fin[0]), y = Math.min(g.ini[1], g.fin[1]);
                marcas += `<rect class="mp-seleccion" x="${x}" y="${y}" width="${Math.abs(g.fin[0] - g.ini[0])}" height="${Math.abs(g.fin[1] - g.ini[1])}" stroke-width="${1.5 * k}"/>`;
            }
            if (g && g.guias) g.guias.forEach(([x1, y1, x2, y2]) => { marcas += `<line class="mp-guia" x1="${x1}" y1="${y1}" x2="${x2}" y2="${y2}" stroke-width="${1.5 * k}"/>`; });
            const r = 1e6;
            this.svg.innerHTML = `<rect class="mp-fondo" x="${-r}" y="${-r}" width="${2 * r}" height="${2 * r}" fill="${fondo}"/>` +
                `<g class="mp-capa-lineas">${lineas}</g><g class="mp-capa-nodos">${nodos}</g><g class="mp-marcas">${marcas}</g>`;
            const z = this.raiz.querySelector('.mp-zoom');
            if (z) z.textContent = Math.round(v.z * 100) + '%';
            this.raiz.querySelector('.mp-pista').hidden = this.m.nodos.length > 3;
            if (this.editando) this.ubicarEscritura();
        }

        // --- Historia ----------------------------------------------------------------------------------------
        commit(clave) {
            const ahora = Date.now(), foto = JSON.stringify(this.m);
            if (foto === this.hist[this.pos]) return;
            if (clave && clave === this.ultima.clave && ahora - this.ultima.t < 900) this.hist[this.pos] = foto;
            else { this.hist = this.hist.slice(0, this.pos + 1); this.hist.push(foto); if (this.hist.length > 120) this.hist.shift(); this.pos = this.hist.length - 1; }
            this.ultima = {clave: clave || '', t: ahora};
            if (this.op.alCambiar) this.op.alCambiar(this.mapa());
        }
        volver(k) {
            if (k < 0 || k >= this.hist.length) return;
            this.terminarEscritura(true);
            this.pos = k; this.m = M.normalizar(JSON.parse(this.hist[k]));
            this.sel = new Set([...this.sel].filter(id => this.nodo(id) || this.enlace(id)));
            this.pintar(); this.panel();
            if (this.op.alCambiar) this.op.alCambiar(this.mapa());
        }

        // --- Acciones ----------------------------------------------------------------------------------------
        seleccionar(ids, sumar) {
            if (!sumar) this.sel.clear();
            ids.forEach(id => { if (sumar && this.sel.has(id)) this.sel.delete(id); else this.sel.add(id); });
            this.pintar(); this.panel();
        }
        centroVista() { const [W, H] = this.tamLienzo(); return [this.vista.x + W / 2 / this.vista.z, this.vista.y + H / 2 / this.vista.z]; }
        nuevaIdea(x, y, editar) {
            if (x == null) {
                [x, y] = this.centroVista();
                while (this.m.nodos.some(n => Math.abs(n.x + n.w / 2 - x) < 20 && Math.abs(n.y + n.h / 2 - y) < 20)) { x += 30; y += 30; }
            }
            const n = M.nuevoNodo(this.m, x, y, editar ? '' : 'Idea', this.baseNodo());
            this.commit('nuevo');
            this.seleccionar([n.id]);
            if (editar) this.editarTexto(n.id);
            return n;
        }
        // Las ideas nuevas se parecen a la seleccionada (o a la última) en forma y colores.
        baseNodo(padre) {
            // Una idea hija se parece a sus hermanas (si ya tiene); si no, a la idea de la que sale.
            const hermanas = padre ? this.m.enlaces.filter(e => e.de === padre.id).map(e => this.nodo(e.a)).filter(n => n && n.forma !== 'punto') : [];
            const h = hermanas[hermanas.length - 1];
            if (h) return {forma: h.forma, relleno: h.relleno, borde: h.borde, grosor: h.grosor, tam: h.tam, color: h.color, negrita: h.negrita};
            const ref = padre || this.nodosSel()[0];
            if (!ref) return {forma: this.m.pref.forma};
            const hija = padre && this.m.tipo === 'red' ? {tam: Math.max(18, ref.tam - 6), grosor: Math.max(2, ref.grosor - 2)} : {};
            if (padre && ref.forma === 'elipse' && this.m.pref.forma !== 'elipse') return Object.assign({forma: this.m.pref.forma, borde: ref.borde}, hija);
            return Object.assign({forma: ref.forma === 'punto' ? this.m.pref.forma : ref.forma, relleno: ref.relleno, borde: ref.borde, grosor: ref.grosor, tam: ref.tam, color: ref.color}, hija);
        }
        hija(padreId) {
            const p = this.nodo(padreId || [...this.sel].find(id => this.nodo(id)));
            if (!p) { this.nuevaIdea(null, null, true); return; }
            const estilo = this.m.pref.estilo, hijos = this.m.enlaces.filter(e => e.de === p.id).map(e => this.nodo(e.a));
            const derecha = estilo === 'llave' || estilo === 'curva' || this.m.tipo === 'sinoptico' || this.m.tipo === 'red';
            const ult = hijos[hijos.length - 1];
            const n = M.nuevoNodo(this.m, 0, 0, '', this.baseNodo(p));
            if (derecha) {
                const raiz = this.m.nodos[0], izq = this.m.tipo === 'red' && raiz && p !== raiz && p.x + p.w / 2 < raiz.x + raiz.w / 2;
                const gap = estilo === 'llave' ? 130 : 110;
                n.x = Math.round(izq ? p.x - gap - n.w : p.x + p.w + gap);
                n.y = Math.round(ult ? ult.y + ult.h + 28 : p.y + p.h / 2 - n.h / 2);
            } else {
                n.x = Math.round(ult ? ult.x + ult.w + 40 : p.x + p.w / 2 - n.w / 2);
                n.y = Math.round(p.y + p.h + (estilo === 'codo' ? 90 : 150));
            }
            const previo = ult ? this.m.enlaces.find(l => l.de === p.id && l.a === ult.id) : this.m.enlaces.find(l => l.de === p.id);
            const e = M.nuevoEnlace(this.m, p.id, n.id, previo || {});
            if (e.estilo === 'llave' || this.m.tipo === 'red') e.texto = '';
            this.commit('hija');
            this.seleccionar([n.id]);
            this.editarTexto(n.id);
        }
        borrar() {
            if (!this.sel.size) return;
            const ns = new Set(this.nodosSel().map(n => n.id));
            this.m.nodos = this.m.nodos.filter(n => !ns.has(n.id));
            this.m.enlaces = this.m.enlaces.filter(e => !this.sel.has(e.id) && !ns.has(e.de) && !ns.has(e.a));
            this.sel.clear(); this.commit('borrar'); this.pintar(); this.panel();
        }
        copiar() {
            const ns = this.nodosSel();
            if (!ns.length) return false;
            const ids = new Set(ns.map(n => n.id));
            portapapeles = {nodos: JSON.parse(JSON.stringify(ns)), enlaces: JSON.parse(JSON.stringify(this.m.enlaces.filter(e => ids.has(e.de) && ids.has(e.a))))};
            return true;
        }
        pegar(dx, dy) {
            if (!portapapeles) return;
            const nuevos = {}, sel = [];
            portapapeles.nodos.forEach(n => {
                const c = Object.assign({}, n, {id: M.nuevoId(this.m, 'n'), x: n.x + (dx == null ? 40 : dx), y: n.y + (dy == null ? 40 : dy)});
                nuevos[n.id] = c.id; this.m.nodos.push(c); sel.push(c.id);
            });
            portapapeles.enlaces.forEach(e => { this.m.enlaces.push(Object.assign({}, e, {id: M.nuevoId(this.m, 'l'), de: nuevos[e.de], a: nuevos[e.a]})); });
            portapapeles = {nodos: portapapeles.nodos.map(n => Object.assign({}, n, {x: n.x + 40, y: n.y + 40})), enlaces: portapapeles.enlaces};
            this.commit('pegar'); this.seleccionar(sel);
        }
        unir(de, a) {
            if (de === a || this.m.enlaces.some(e => e.de === de && e.a === a)) return null;
            const previo = this.m.enlaces.find(e => e.de === de) || null;
            const e = M.nuevoEnlace(this.m, de, a, previo || {});
            this.commit('unir');
            return e;
        }
        ordenar(modo) {
            M.ordenar(this.m, modo);
            if (modo === 'horizontal') this.m.enlaces.forEach(e => { if (e.estilo === 'codo') e.estilo = this.m.tipo === 'sinoptico' ? 'llave' : 'codo'; });
            this.commit('ordenar'); this.ajustarVista(); this.panel();
        }
        alinear(modo) {
            const ns = this.nodosSel();
            if (ns.length < 2) { this.avisar('Seleccione dos o más ideas (Mayús + clic o arrastrando un recuadro con Mayús).'); return; }
            const minX = Math.min(...ns.map(n => n.x)), maxX = Math.max(...ns.map(n => n.x + n.w));
            const minY = Math.min(...ns.map(n => n.y)), maxY = Math.max(...ns.map(n => n.y + n.h));
            const cx = (minX + maxX) / 2, cy = (minY + maxY) / 2;
            if (modo === 'izq') ns.forEach(n => { n.x = minX; });
            if (modo === 'der') ns.forEach(n => { n.x = maxX - n.w; });
            if (modo === 'cx') ns.forEach(n => { n.x = Math.round(cx - n.w / 2); });
            if (modo === 'arr') ns.forEach(n => { n.y = minY; });
            if (modo === 'aba') ns.forEach(n => { n.y = maxY - n.h; });
            if (modo === 'cy') ns.forEach(n => { n.y = Math.round(cy - n.h / 2); });
            if (modo === 'rh' || modo === 'rv') {
                const h = modo === 'rh', orden = ns.slice().sort((a, b) => h ? a.x - b.x : a.y - b.y);
                const total = orden.reduce((s, n) => s + (h ? n.w : n.h), 0), hueco = ((h ? maxX - minX : maxY - minY) - total) / (orden.length - 1);
                let p = h ? minX : minY;
                orden.forEach(n => { if (h) n.x = Math.round(p); else n.y = Math.round(p); p += (h ? n.w : n.h) + hueco; });
            }
            if (modo === 'igual') { const w = Math.max(...ns.map(n => n.w)), hh = Math.max(...ns.map(n => n.h)); ns.forEach(n => { n.w = w; n.h = hh; n.auto = false; }); }
            this.commit('alinear'); this.pintar();
        }
        avisar(t) {
            let a = this.raiz.querySelector('.mp-aviso');
            if (!a) { a = document.createElement('div'); a.className = 'mp-aviso'; this.lienzo.appendChild(a); }
            a.textContent = t; a.hidden = false;
            clearTimeout(this.tAviso); this.tAviso = setTimeout(() => { a.hidden = true; }, 3500);
        }

        // --- Escribir ----------------------------------------------------------------------------------------
        editarTexto(id, campo) {
            this.terminarEscritura();
            const obj = this.nodo(id) || this.enlace(id);
            if (!obj) return;
            this.editando = {id, campo: campo || 'texto', nodo: !!this.nodo(id)};
            const t = this.escribir;
            t.value = obj[this.editando.campo] || '';
            t.hidden = false;
            this.pintar();
            t.focus(); t.select();
        }
        ubicarEscritura() {
            const ed = this.editando, t = this.escribir, v = this.vista;
            let caja, tam, alinear = 'center';
            if (ed.nodo) {
                const n = this.nodo(ed.id);
                if (!n) return;
                caja = M.cajaTexto(n); tam = n.tam; alinear = n.alinear;
                if (ed.campo === 'titulo') { caja = {x: n.x, y: n.y, w: n.w, h: Math.max(40, n.tam * 1.6)}; tam = n.tam * 1.1; }
                t.style.fontWeight = n.negrita || ed.campo === 'titulo' ? 700 : 400;
            } else {
                const p = this.arm.pasos.find(q => q.id === ed.id) || {};
                const e = p.etiqueta || {cx: (p.trazos ? p.trazos[0][Math.floor(p.trazos[0].length / 2)][0] : 0), cy: (p.trazos ? p.trazos[0][Math.floor(p.trazos[0].length / 2)][1] : 0), w: 160, h: 30};
                const ee = this.enlace(ed.id);
                tam = ee ? ee.tam : 19;
                caja = {x: e.cx - Math.max(e.w, 180) / 2, y: e.cy - Math.max(e.h, tam * 1.5) / 2, w: Math.max(e.w, 180), h: Math.max(e.h, tam * 1.5)};
                t.style.fontWeight = 400;
            }
            Object.assign(t.style, {left: (caja.x - v.x) * v.z + 'px', top: (caja.y - v.y) * v.z + 'px', width: Math.max(80, caja.w * v.z) + 'px',
                height: Math.max(28, caja.h * v.z) + 'px', fontSize: Math.max(10, tam * v.z) + 'px', fontFamily: M.familiaCSS(this.m.fuente), textAlign: alinear === 'left' ? 'left' : 'center'});
        }
        terminarEscritura(cancelar) {
            const ed = this.editando;
            if (!ed) return;
            this.editando = null;
            this.escribir.hidden = true;
            const obj = this.nodo(ed.id) || this.enlace(ed.id);
            if (obj && !cancelar) {
                obj[ed.campo] = this.escribir.value.slice(0, ed.nodo ? (ed.campo === 'titulo' ? 100 : 400) : 120);
                if (ed.nodo) M.ajustar(obj, this.m.fuente);
                this.commit('escribir');
            }
            this.pintar(); this.panel();
            this.raiz.focus({preventScroll: true});
        }

        // --- Eventos -----------------------------------------------------------------------------------------
        eventos() {
            const raiz = this.raiz, svg = this.svg;
            raiz.addEventListener('click', ev => {
                const b = ev.target.closest('[data-acc],[data-orden],[data-alinear],[data-exportar]');
                if (!b || !raiz.contains(b)) return;
                const acc = b.dataset.acc;
                if (acc === 'nuevo') this.nuevaIdea(null, null, true);
                else if (acc === 'hija') this.hija();
                else if (acc === 'deshacer') this.volver(this.pos - 1);
                else if (acc === 'rehacer') this.volver(this.pos + 1);
                else if (acc === 'acercar') this.zoom(1.25);
                else if (acc === 'alejar') this.zoom(0.8);
                else if (acc === 'ajustar') this.ajustarVista();
                else if (acc === 'plantillas') this.mostrarPlantillas();
                else if (acc === 'panel') this.raiz.classList.toggle('mp-con-panel');
                else if (b.dataset.orden) this.ordenar(b.dataset.orden);
                else if (b.dataset.alinear) this.alinear(b.dataset.alinear);
                else if (b.dataset.exportar) this.exportar(b.dataset.exportar);
            });
            svg.addEventListener('pointerdown', ev => this.abajo(ev));
            svg.addEventListener('pointermove', ev => this.mover(ev));
            svg.addEventListener('pointerup', ev => this.arriba(ev));
            svg.addEventListener('pointercancel', ev => { this.punteros.delete(ev.pointerId); this.gesto = null; this.pintar(); });
            svg.addEventListener('wheel', ev => {
                ev.preventDefault();
                const r = svg.getBoundingClientRect();
                if (ev.ctrlKey || ev.metaKey) this.zoom(Math.exp(-ev.deltaY * 0.0022), ev.clientX - r.left, ev.clientY - r.top);
                else { this.vista.x += ev.deltaX / this.vista.z; this.vista.y += ev.deltaY / this.vista.z; this.pintar(); }
            }, {passive: false});
            this.escribir.addEventListener('keydown', ev => {
                ev.stopPropagation();
                if (ev.key === 'Enter' && !ev.shiftKey) { ev.preventDefault(); this.terminarEscritura(); }
                else if (ev.key === 'Escape') { ev.preventDefault(); this.terminarEscritura(); }
                else if (ev.key === 'Tab') { ev.preventDefault(); const id = this.editando && this.editando.nodo ? this.editando.id : null; this.terminarEscritura(); if (id) this.hija(id); }
            });
            this.escribir.addEventListener('input', () => {
                const ed = this.editando, obj = ed && (this.nodo(ed.id) || this.enlace(ed.id));
                if (!obj) return;
                obj[ed.campo] = this.escribir.value;
                if (ed.nodo && obj.auto) M.ajustar(obj, this.m.fuente);
                this.pintar();
            });
            this.escribir.addEventListener('blur', () => { setTimeout(() => { if (this.editando && document.activeElement !== this.escribir) this.terminarEscritura(); }, 80); });
            raiz.addEventListener('keydown', ev => this.tecla(ev));
            this.panelEl.addEventListener('input', ev => this.alPanel(ev, false));
            this.panelEl.addEventListener('change', ev => this.alPanel(ev, true));
            this.panelEl.addEventListener('click', ev => this.clicPanel(ev));
            this.galeria.addEventListener('click', ev => {
                const b = ev.target.closest('[data-plantilla],[data-cerrar-galeria]');
                if (!b) return;
                if (b.dataset.plantilla) this.usarPlantilla(b.dataset.plantilla);
                this.galeria.hidden = true;
            });
            if (window.ResizeObserver) new ResizeObserver(() => this.pintar()).observe(this.lienzo);
        }
        enTitulo(id, p) { const n = this.nodo(id); return n && n.titulo && p[1] < n.y + Math.max(40, n.tam * 1.7); }

        abajo(ev) {
            if (this.editando) this.terminarEscritura();
            this.raiz.focus({preventScroll: true});
            this.punteros.set(ev.pointerId, [ev.clientX, ev.clientY]);
            if (this.punteros.size === 2) {           // dos dedos: lupa
                const [a, b] = [...this.punteros.values()];
                this.gesto = {modo: 'pellizco', d0: Math.hypot(a[0] - b[0], a[1] - b[1]), z0: this.vista.z};
                return;
            }
            const t = ev.target, p = this.punto(ev);
            const con = t.closest('.mp-conectar'), tir = t.closest('.mp-tirador'), gn = t.closest('.mp-nodo'), ge = t.closest('.mp-enlace');
            // Doble clic (o doble toque): escribir en la idea o la línea, o crear una idea en el fondo.
            const clave = con || tir ? '' : gn ? 'n:' + gn.dataset.id : ge ? 'l:' + ge.dataset.id : 'fondo', ahora = Date.now(), u = this.toque;
            this.toque = {clave, t: ahora, x: ev.clientX, y: ev.clientY};
            if (clave && u && u.clave === clave && ahora - u.t < 420 && Math.hypot(ev.clientX - u.x, ev.clientY - u.y) < 12) {
                this.toque = null; this.gesto = null;
                ev.preventDefault();
                if (gn) this.editarTexto(gn.dataset.id, this.enTitulo(gn.dataset.id, p) ? 'titulo' : 'texto');
                else if (ge) { const id = ge.dataset.id, e = this.enlace(id); if (e && e.estilo !== 'llave') this.editarTexto(id); }
                else this.nuevaIdea(p[0], p[1], true);
                return;
            }
            this.svg.setPointerCapture(ev.pointerId);
            if (con) { this.gesto = {modo: 'conectar', id: con.dataset.id, fin: p}; return; }
            if (tir) { const n = this.nodo(tir.dataset.id); this.gesto = {modo: 'tam', id: n.id, ini: p, w: n.w, h: n.h}; return; }
            if (gn) {
                const id = gn.dataset.id;
                if (ev.shiftKey || ev.ctrlKey || ev.metaKey) { this.seleccionar([id], true); this.gesto = null; return; }
                if (!this.sel.has(id)) this.seleccionar([id]);
                this.gesto = {modo: 'mover', ini: p, id, movido: false, pos: this.nodosSel().map(n => [n, n.x, n.y])};
                return;
            }
            if (ge) { this.seleccionar((ge.dataset.ids || ge.dataset.id).split(' '), ev.shiftKey); this.gesto = null; return; }
            if (ev.shiftKey) { this.gesto = {modo: 'marco', ini: p, fin: p}; return; }
            if (this.sel.size) this.seleccionar([]);
            this.gesto = {modo: 'paneo', x: ev.clientX, y: ev.clientY, v: Object.assign({}, this.vista)};
        }
        mover(ev) {
            if (this.punteros.has(ev.pointerId)) this.punteros.set(ev.pointerId, [ev.clientX, ev.clientY]);
            const g = this.gesto;
            if (!g) return;
            if (g.modo === 'pellizco' && this.punteros.size === 2) {
                const [a, b] = [...this.punteros.values()], r = this.svg.getBoundingClientRect();
                const f = Math.hypot(a[0] - b[0], a[1] - b[1]) / g.d0 * g.z0 / this.vista.z;
                this.zoom(f, (a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top);
                return;
            }
            const p = this.punto(ev);
            if (g.modo === 'paneo') { this.vista.x = g.v.x - (ev.clientX - g.x) / this.vista.z; this.vista.y = g.v.y - (ev.clientY - g.y) / this.vista.z; this.pintar(); return; }
            if (g.modo === 'conectar' || g.modo === 'marco') { g.fin = p; this.pintar(); return; }
            if (g.modo === 'tam') {
                const n = this.nodo(g.id);
                n.w = Math.round(Math.max(24, g.w + p[0] - g.ini[0])); n.h = Math.round(Math.max(20, g.h + p[1] - g.ini[1])); n.auto = false;
                this.pintar(); return;
            }
            if (g.modo === 'mover') {
                let dx = p[0] - g.ini[0], dy = p[1] - g.ini[1];
                if (!g.movido && Math.hypot(dx, dy) * this.vista.z < 3) return;
                g.movido = true;
                // Guías: centra con otras ideas cuando pasa cerca.
                const [n0, x0, y0] = g.pos.find(q => q[0].id === g.id) || g.pos[0], tol = 7 / this.vista.z, ids = new Set(g.pos.map(q => q[0].id));
                const cx = x0 + dx + n0.w / 2, cy = y0 + dy + n0.h / 2;
                g.guias = [];
                const otro = this.m.nodos.filter(o => !ids.has(o.id));
                const ox = otro.find(o => Math.abs(o.x + o.w / 2 - cx) < tol), oy = otro.find(o => Math.abs(o.y + o.h / 2 - cy) < tol);
                if (ox) { dx += ox.x + ox.w / 2 - cx; g.guias.push([ox.x + ox.w / 2, Math.min(ox.y, y0 + dy) - 20, ox.x + ox.w / 2, Math.max(ox.y + ox.h, y0 + dy + n0.h) + 20]); }
                if (oy) { dy += oy.y + oy.h / 2 - cy; g.guias.push([Math.min(oy.x, x0 + dx) - 20, oy.y + oy.h / 2, Math.max(oy.x + oy.w, x0 + dx + n0.w) + 20, oy.y + oy.h / 2]); }
                g.pos.forEach(([n, x, y]) => { n.x = Math.round(x + dx); n.y = Math.round(y + dy); });
                this.pintar();
            }
        }
        arriba(ev) {
            this.punteros.delete(ev.pointerId);
            const g = this.gesto;
            this.gesto = null;
            if (!g) return;
            if (g.modo === 'mover' && g.movido) { this.commit('mover'); this.pintar(); }
            else if (g.modo === 'tam') { this.commit('tam'); this.panel(); }
            else if (g.modo === 'conectar') {
                const bajo = document.elementFromPoint(ev.clientX, ev.clientY), gn = bajo && bajo.closest && bajo.closest('.mp-nodo');
                const p = this.punto(ev), de = this.nodo(g.id);
                if (gn && gn.dataset.id !== g.id) {
                    const e = this.unir(g.id, gn.dataset.id);
                    if (e) { this.seleccionar([e.id]); if (this.m.tipo === 'conceptual') this.editarTexto(e.id); }
                    else this.pintar();
                } else if (Math.hypot(p[0] - (de.x + de.w / 2), p[1] - (de.y + de.h / 2)) > Math.max(de.w, de.h) * 0.6) {
                    const n = M.nuevoNodo(this.m, p[0], p[1], '', this.baseNodo(de));
                    const previo = this.m.enlaces.find(e => e.de === de.id);
                    M.nuevoEnlace(this.m, de.id, n.id, previo || {});
                    this.commit('nuevo');
                    this.seleccionar([n.id]);
                    this.editarTexto(n.id);
                } else this.pintar();
            } else if (g.modo === 'marco') {
                const x0 = Math.min(g.ini[0], g.fin[0]), x1 = Math.max(g.ini[0], g.fin[0]), y0 = Math.min(g.ini[1], g.fin[1]), y1 = Math.max(g.ini[1], g.fin[1]);
                this.seleccionar(this.m.nodos.filter(n => n.x >= x0 && n.x + n.w <= x1 && n.y >= y0 && n.y + n.h <= y1).map(n => n.id), true);
            } else this.pintar();
        }
        tecla(ev) {
            const t = ev.target;
            if (this.editando || (t !== this.raiz && /INPUT|TEXTAREA|SELECT/.test(t.tagName))) return;
            const ctrl = ev.ctrlKey || ev.metaKey, k = ev.key;
            if (ctrl && (k === 'z' || k === 'Z') && !ev.shiftKey) { ev.preventDefault(); this.volver(this.pos - 1); }
            else if (ctrl && (k === 'y' || ((k === 'z' || k === 'Z') && ev.shiftKey))) { ev.preventDefault(); this.volver(this.pos + 1); }
            else if (ctrl && k === 'c') { if (this.copiar()) ev.preventDefault(); }
            else if (ctrl && k === 'x') { if (this.copiar()) { ev.preventDefault(); this.borrar(); } }
            else if (ctrl && k === 'v') { if (portapapeles) { ev.preventDefault(); this.pegar(); } }
            else if (ctrl && k === 'd') { ev.preventDefault(); if (this.copiar()) this.pegar(30, 30); }
            else if (ctrl && k === 'a') { ev.preventDefault(); this.seleccionar(this.m.nodos.map(n => n.id)); }
            else if (k === 'Delete' || k === 'Backspace') { if (this.sel.size) { ev.preventDefault(); this.borrar(); } }
            else if (k === 'Tab') { ev.preventDefault(); this.hija(); }
            else if (k === 'Enter' || k === 'F2') { const id = [...this.sel][0]; if (id) { ev.preventDefault(); this.editarTexto(id); } }
            else if (k === 'Escape') { if (this.sel.size) { ev.preventDefault(); this.seleccionar([]); } }
            else if (k.startsWith('Arrow') && this.nodosSel().length) {
                ev.preventDefault();
                const d = ev.shiftKey ? 10 : 1, dx = k === 'ArrowLeft' ? -d : k === 'ArrowRight' ? d : 0, dy = k === 'ArrowUp' ? -d : k === 'ArrowDown' ? d : 0;
                this.nodosSel().forEach(n => { n.x += dx; n.y += dy; });
                this.commit('flechas'); this.pintar();
            } else if (!ctrl && k.length === 1 && this.nodosSel().length === 1 && /\S/.test(k)) {
                // Escribir encima de una idea seleccionada reemplaza su texto (como en una hoja de cálculo).
                ev.preventDefault();
                const id = this.nodosSel()[0].id;
                this.editarTexto(id);
                this.escribir.value = k;
                this.escribir.dispatchEvent(new Event('input'));
                const L = this.escribir.value.length; this.escribir.setSelectionRange(L, L);
            }
        }

        // --- Panel -------------------------------------------------------------------------------------------
        muestras(prop, lista, actual, quitar) {
            return `<div class="mp-muestras">${lista.map(c => `<button type="button" class="mp-muestra${c === actual ? ' activa' : ''}" style="background:${c}" data-color="${prop}" data-valor="${c}" title="${c}"></button>`).join('')}` +
                `<input type="color" class="mp-color" data-p="${prop}" value="${/^#[0-9a-f]{6}$/i.test(actual || '') ? actual : '#ffffff'}" title="Otro color">` +
                (quitar ? `<button type="button" class="mp-muestra mp-sin${!actual ? ' activa' : ''}" data-color="${prop}" data-valor="" title="${quitar}"><i class="fas fa-ban"></i></button>` : '') + '</div>';
        }
        panel() {
            const ns = this.nodosSel(), es = this.enlacesSel(), m = this.m;
            let h = '';
            if (ns.length) {
                const n = ns[0], uno = ns.length === 1;
                h += `<div class="mp-titulo-panel"><i class="far fa-square me-1"></i>${uno ? 'Idea' : ns.length + ' ideas'}</div>`;
                if (uno) h += `<label class="mp-et">Texto</label><textarea class="form-control form-control-sm mb-2" rows="3" data-p="texto" maxlength="400">${esc(n.texto)}</textarea>` +
                    (['rect', 'redondeado', 'nota'].includes(n.forma) || n.titulo ? `<label class="mp-et">Título (banda de color arriba)</label><input class="form-control form-control-sm mb-2" data-p="titulo" maxlength="100" value="${esc(n.titulo)}" placeholder="Opcional">` : '');
                h += `<label class="mp-et">Forma</label><div class="mp-formas">${M.FORMAS.map(([v, t]) => `<button type="button" class="mp-forma${n.forma === v ? ' activa' : ''}" data-forma="${v}" title="${esc(t)}">${this.iconoForma(v)}</button>`).join('')}</div>` +
                    `<label class="mp-et">Relleno</label>${this.muestras('relleno', RELLENOS, n.relleno, 'Sin relleno')}` +
                    `<label class="mp-et">Borde</label>${this.muestras('borde', TINTAS, n.borde)}` +
                    `<label class="mp-et">Color de la letra</label>${this.muestras('color', TINTAS, n.color, 'Automático')}` +
                    `<div class="row g-2 mb-2 align-items-end"><div class="col-4"><label class="mp-et">Letra</label><input type="number" class="form-control form-control-sm" min="8" max="140" data-p="tam" value="${n.tam}"></div>` +
                    `<div class="col-8"><div class="btn-group btn-group-sm w-100">` +
                    `<button type="button" class="btn btn-outline-secondary${n.negrita ? ' active' : ''}" data-alternar="negrita" title="Negrita"><b>N</b></button>` +
                    ['left', 'center', 'right'].map(a => `<button type="button" class="btn btn-outline-secondary${n.alinear === a ? ' active' : ''}" data-val="alinear" data-valor="${a}" title="Alinear"><i class="fas fa-align-${a}"></i></button>`).join('') +
                    `<button type="button" class="btn btn-outline-secondary${n.va === 'arriba' ? ' active' : ''}" data-val="va" data-valor="${n.va === 'arriba' ? 'centro' : 'arriba'}" title="Texto arriba / en el medio"><i class="fas fa-arrow-up-short-wide"></i></button></div></div></div>` +
                    `<label class="mp-et">Grosor del borde: ${n.grosor}</label><input type="range" class="form-range" min="0" max="12" step="0.5" data-p="grosor" value="${n.grosor}">` +
                    `<label class="mp-et">Transparencia del relleno</label><input type="range" class="form-range" min="0.1" max="1" step="0.05" data-p="opacidad" value="${n.opacidad}">` +
                    `<div class="form-check mb-2"><label class="form-check-label small"><input type="checkbox" class="form-check-input" data-p="discontinuo"${n.discontinuo ? ' checked' : ''}> Borde punteado</label></div>` +
                    `<div class="d-flex flex-wrap gap-1"><button type="button" class="btn btn-sm btn-outline-primary" data-acc-panel="hija"><i class="fas fa-turn-down fa-rotate-270 me-1"></i>Idea hija</button>` +
                    `<button type="button" class="btn btn-sm btn-outline-secondary" data-acc-panel="duplicar" title="Ctrl+D"><i class="far fa-copy"></i></button>` +
                    `<button type="button" class="btn btn-sm btn-outline-secondary" data-acc-panel="estilo" title="Copiar este estilo a todas las ideas de la misma forma"><i class="fas fa-paint-roller"></i></button>` +
                    `<button type="button" class="btn btn-sm btn-outline-danger ms-auto" data-acc-panel="borrar" title="Supr"><i class="far fa-trash-can"></i></button></div>`;
            } else if (es.length) {
                const e = es[0], uno = es.length === 1;
                h += `<div class="mp-titulo-panel"><i class="fas fa-arrow-right-long me-1"></i>${uno ? 'Línea' : es.length + ' líneas'}</div>`;
                if (uno && e.estilo !== 'llave') h += `<label class="mp-et">Palabra de enlace</label><input class="form-control form-control-sm mb-2" data-p="texto" maxlength="120" value="${esc(e.texto)}" placeholder="Ej.: se divide en, produce, como">`;
                h += `<label class="mp-et">Tipo de línea</label><select class="form-select form-select-sm mb-2" data-p="estilo">${opciones(M.ESTILOS, e.estilo)}</select>` +
                    `<label class="mp-et">Flecha</label><select class="form-select form-select-sm mb-2" data-p="flecha">${opciones(M.FLECHAS, e.flecha)}</select>` +
                    `<label class="mp-et">Color</label>${this.muestras('color', TINTAS, e.color, 'Automático')}` +
                    `<label class="mp-et">Grosor: ${e.grosor}</label><input type="range" class="form-range" min="1" max="12" step="0.5" data-p="grosor" value="${e.grosor}">` +
                    `<div class="row g-2 mb-2 align-items-center"><div class="col-5"><label class="mp-et">Letra</label><input type="number" class="form-control form-control-sm" min="8" max="80" data-p="tam" value="${e.tam}"></div>` +
                    `<div class="col-7"><div class="form-check mt-3"><label class="form-check-label small"><input type="checkbox" class="form-check-input" data-p="discontinuo"${e.discontinuo ? ' checked' : ''}> Punteada</label></div></div></div>` +
                    `<div class="d-flex gap-1"><button type="button" class="btn btn-sm btn-outline-secondary" data-acc-panel="invertir" title="Cambiar el sentido"><i class="fas fa-right-left me-1"></i>Invertir</button>` +
                    `<button type="button" class="btn btn-sm btn-outline-danger ms-auto" data-acc-panel="borrar"><i class="far fa-trash-can"></i></button></div>`;
            } else {
                const nombre = (M.PLANTILLAS[m.tipo] || {}).t || 'Mapa';
                h += `<div class="mp-titulo-panel"><i class="fas fa-diagram-project me-1"></i>${esc(nombre)}</div>` +
                    `<label class="mp-et">Letra del mapa</label><select class="form-select form-select-sm mb-2" data-mapa="fuente"><option value="">Nunito (predeterminada)</option>${opciones(FUENTES.slice(1).map(f => [f, f]), m.fuente)}</select>` +
                    `<label class="mp-et">Fondo</label>${this.muestras('fondo', ['#ffffff', '#f8fafc', '#fffbeb', '#f0fdf4', '#eff6ff', '#1f3a2e', '#222629', '#111827'], m.fondo)}` +
                    `<div class="mp-et mt-2">Para las ideas y líneas nuevas</div>` +
                    `<select class="form-select form-select-sm mb-1" data-pref="forma">${opciones(M.FORMAS, m.pref.forma)}</select>` +
                    `<select class="form-select form-select-sm mb-1" data-pref="estilo">${opciones(M.ESTILOS, m.pref.estilo)}</select>` +
                    `<select class="form-select form-select-sm mb-2" data-pref="flecha">${opciones(M.FLECHAS, m.pref.flecha)}</select>` +
                    `<div class="mp-ayuda-panel"><b>Cómo se usa</b><ul>` +
                    '<li><b>Doble clic</b> en el fondo: idea nueva.</li><li><b>Doble clic</b> en una idea o línea: escribir.</li>' +
                    '<li>Arrastre el <b>círculo azul</b> de una idea hasta otra para unirlas, o al vacío para crear una idea unida.</li>' +
                    '<li><b>Tab</b>: idea hija · <b>Enter</b>: escribir · <b>Supr</b>: borrar.</li>' +
                    '<li><b>Mayús + arrastrar</b>: seleccionar varias. Arrastre el fondo para moverse; Ctrl + rueda: lupa.</li></ul></div>';
            }
            this.panelEl.innerHTML = h;
        }
        iconoForma(f) {
            const p = {rect: '<rect x="3" y="6" width="22" height="14"/>', redondeado: '<rect x="3" y="6" width="22" height="14" rx="5"/>',
                elipse: '<ellipse cx="14" cy="13" rx="11" ry="7.5"/>', rombo: '<path d="M14 3 L25 13 L14 23 L3 13Z"/>',
                hexagono: '<path d="M7 6 H21 L25 13 L21 20 H7 L3 13Z"/>', paralelogramo: '<path d="M8 6 H25 L20 20 H3Z"/>',
                nube: '<path d="M8 20 a5 5 0 0 1 0-9 a6 6 0 0 1 11-2 a5 5 0 0 1 3 11Z"/>', nota: '<path d="M4 5 H24 V16 L18 22 H4Z M18 22 V16 H24"/>',
                subrayado: '<path d="M3 20 H25" stroke-width="3"/><text x="14" y="15" font-size="9" text-anchor="middle" stroke="none" fill="currentColor">Aa</text>',
                ninguna: '<text x="14" y="18" font-size="12" text-anchor="middle" stroke="none" fill="currentColor">Aa</text>', punto: '<circle cx="14" cy="13" r="4" fill="currentColor"/>'}[f] || '';
            return `<svg viewBox="0 0 28 26" width="26" height="24" fill="none" stroke="currentColor" stroke-width="2">${p}</svg>`;
        }
        aplicar(prop, valor) {
            const ns = this.nodosSel(), es = this.enlacesSel();
            const lista = ns.length ? ns : es;
            lista.forEach(o => {
                o[prop] = valor;
                if (ns.length && ['texto', 'titulo', 'tam', 'forma', 'negrita'].includes(prop)) M.ajustar(o, this.m.fuente);
            });
            if (ns.length && prop === 'forma') ns.forEach(n => {
                if (valor === 'ninguna') { n.grosor = 0; n.relleno = ''; }
                else if (valor === 'subrayado') { n.relleno = ''; if (!n.grosor) n.grosor = 3; }
                else { if (!n.grosor) n.grosor = 3; if (!n.relleno && valor !== 'punto') n.relleno = '#dbeafe'; }
                if (valor === 'punto') { n.w = n.h = 18; n.texto = ''; }
            });
        }
        alPanel(ev, fin) {
            const t = ev.target;
            let prop = t.dataset.p, valor;
            if (t.dataset.mapa) { this.m[t.dataset.mapa] = t.value; this.commit('mapa'); this.pintar(); return; }
            if (t.dataset.pref) { this.m.pref[t.dataset.pref] = t.value; this.commit('pref'); return; }
            if (!prop) return;
            if (t.type === 'checkbox') valor = t.checked;
            else if (t.type === 'number' || t.type === 'range') { valor = parseFloat(t.value); if (!isFinite(valor)) return; }
            else valor = t.value;
            if (prop === 'fondo') { this.m.fondo = valor; this.commit('fondo'); this.pintar(); if (fin) this.panel(); return; }
            if (t.type === 'text' || t.tagName === 'TEXTAREA') { if (ev.type === 'change') return; }
            this.aplicar(prop, valor);
            this.commit('panel-' + prop);
            this.pintar();
            if (fin && (t.tagName === 'SELECT' || t.type === 'color' || t.type === 'range')) this.panel();
        }
        clicPanel(ev) {
            const b = ev.target.closest('button');
            if (!b) return;
            if (b.dataset.color) {
                if (b.dataset.color === 'fondo') { this.m.fondo = b.dataset.valor; this.commit('fondo'); }
                else { this.aplicar(b.dataset.color, b.dataset.valor); this.commit('color'); }
                this.pintar(); this.panel(); return;
            }
            if (b.dataset.forma) { this.aplicar('forma', b.dataset.forma); this.commit('forma'); this.pintar(); this.panel(); return; }
            if (b.dataset.alternar) { const v = !this.nodosSel()[0][b.dataset.alternar]; this.aplicar(b.dataset.alternar, v); this.commit('alternar'); this.pintar(); this.panel(); return; }
            if (b.dataset.val) { this.aplicar(b.dataset.val, b.dataset.valor); this.commit('val'); this.pintar(); this.panel(); return; }
            const acc = b.dataset.accPanel;
            if (acc === 'hija') this.hija();
            else if (acc === 'duplicar') { if (this.copiar()) this.pegar(30, 30); }
            else if (acc === 'borrar') this.borrar();
            else if (acc === 'invertir') { this.enlacesSel().forEach(e => { [e.de, e.a] = [e.a, e.de]; }); this.commit('invertir'); this.pintar(); }
            else if (acc === 'estilo') {
                const n = this.nodosSel()[0];
                this.m.nodos.forEach(o => { if (o.forma === n.forma && o !== n) Object.assign(o, {relleno: n.relleno, borde: n.borde, color: n.color, grosor: n.grosor, tam: n.tam, negrita: n.negrita, discontinuo: n.discontinuo}); });
                this.commit('estilo'); this.pintar();
            }
        }

        // --- Plantillas --------------------------------------------------------------------------------------
        mostrarPlantillas(primeraVez) {
            const g = this.galeria;
            g.innerHTML = `<div class="mp-galeria-caja"><div class="d-flex align-items-center mb-2"><h6 class="fw-bold mb-0"><i class="fas fa-shapes me-1"></i>${primeraVez ? '¿Qué quiere hacer?' : 'Plantillas'}</h6>` +
                `<button type="button" class="btn-close ms-auto" data-cerrar-galeria title="Cerrar"></button></div>` +
                (primeraVez ? '' : '<p class="small text-muted mb-2">La plantilla reemplaza lo que hay en el mapa (puede deshacer con Ctrl+Z).</p>') +
                `<div class="mp-plantillas">${Object.entries(M.PLANTILLAS).map(([k, p]) => `<button type="button" class="mp-plantilla" data-plantilla="${k}">` +
                    `<canvas data-mini="${k}"></canvas><b><i class="fas ${p.icono} me-1"></i>${esc(p.t)}</b><small>${esc(p.d)}</small></button>`).join('')}</div></div>`;
            g.hidden = false;
            g.querySelectorAll('canvas[data-mini]').forEach(cv => miniatura(cv, M.plantilla(cv.dataset.mini)));
        }
        usarPlantilla(k) {
            this.m = M.plantilla(k);
            this.sel.clear(); this.commit('plantilla');
            this.ajustarVista(); this.panel();
            if (this.op.alPlantilla) this.op.alPlantilla(k);
        }

        // --- Exportar ----------------------------------------------------------------------------------------
        async png(escala) {
            if (document.fonts && document.fonts.load) await document.fonts.load(`24px ${M.familiaCSS(this.m.fuente)}`).catch(() => {});
            const c = M.armar(this.m).caja, bw = c.x1 - c.x0, bh = c.y1 - c.y0;
            const k = Math.min(escala || 2, 4000 / bw, 4000 / bh), cv = document.createElement('canvas');
            cv.width = Math.max(2, Math.round(bw * k)); cv.height = Math.max(2, Math.round(bh * k));
            M.dibujar(cv.getContext('2d'), this.m, cv.width, cv.height);
            return cv;
        }
        descargar(blob, nombre) {
            const a = document.createElement('a');
            a.href = URL.createObjectURL(blob); a.download = nombre;
            document.body.appendChild(a); a.click(); a.remove();
            setTimeout(() => URL.revokeObjectURL(a.href), 10000);
        }
        async exportar(tipo) {
            const base = (this.op.nombre || 'mapa').replace(/[^\wáéíóúñ -]+/gi, '').trim().replace(/\s+/g, '-').toLowerCase() || 'mapa';
            if (tipo === 'png') { const cv = await this.png(2); cv.toBlob(b => this.descargar(b, base + '.png'), 'image/png'); }
            else if (tipo === 'svg') this.descargar(new Blob([M.svg(this.m)], {type: 'image/svg+xml'}), base + '.svg');
            else if (tipo === 'pptx') {
                // Cada idea queda como forma de PowerPoint con su texto; las líneas rectas, pegadas a las cajas.
                if (document.fonts && document.fonts.load) await document.fonts.load(`24px ${M.familiaCSS(this.m.fuente)}`).catch(() => {});
                const fondo = this.m.fondo || '#ffffff';
                const geo = M.aPptx(M.armar(this.m), {x: 60, y: 50, w: 1480, h: 800, tinta: M.tintaSobre(fondo), fondo});
                const r = await fetch(this.op.urlPptx, {method: 'POST', credentials: 'same-origin',
                    headers: {'X-CSRFToken': this.op.csrf || '', 'Content-Type': 'application/json'},
                    body: JSON.stringify({geo, mapa: this.mapa()})}).catch(() => null);
                if (!r || !r.ok) { alert('No se pudo armar el PowerPoint. Intente de nuevo.'); return; }
                this.descargar(await r.blob(), base + '.pptx');
            }
            else this.descargar(new Blob([M.proposiciones(this.m).join('\r\n') + '\r\n'], {type: 'text/plain;charset=utf-8'}), base + '-proposiciones.txt');
        }
    }

    // --- Ventana a pantalla completa (presentaciones y plantillas de documentos) ------------------------------
    // op: {titulo, textoListo, alListo(mapa), urlLista (Mis mapas en JSON), elegir (mostrar plantillas al abrir)}
    function abrirVentana(mapa, op) {
        op = op || {};
        const capa = document.createElement('div');
        capa.className = 'mp-ventana';
        capa.innerHTML = `<div class="mp-ventana-cab"><span class="mp-marca"><i class="fas fa-diagram-project"></i> Mappo</span>` +
            `<span class="mp-ventana-titulo">${esc(op.titulo || 'Mapa u organizador')}</span>` +
            (op.urlLista ? '<button type="button" class="btn btn-sm btn-outline-secondary" data-mis-mapas><i class="far fa-folder-open me-1"></i>Mis mapas</button>' : '') +
            `<button type="button" class="btn btn-sm btn-outline-secondary ms-auto" data-cancelar>Cancelar</button>` +
            `<button type="button" class="btn btn-sm btn-success" data-listo><i class="fas fa-check me-1"></i>${esc(op.textoListo || 'Listo')}</button></div><div class="mp-ventana-cuerpo"></div>`;
        document.body.appendChild(capa);
        document.body.classList.add('mp-abierto');
        // Las teclas y el pegar no llegan a la página de abajo (que también usa Supr, Ctrl+V…).
        ['keydown', 'keyup', 'paste', 'copy', 'cut'].forEach(t => capa.addEventListener(t, ev => ev.stopPropagation()));
        let cambiado = false;
        const ed = new Editor(capa.querySelector('.mp-ventana-cuerpo'), mapa, {nombre: op.titulo, alCambiar: () => { cambiado = true; }});
        if (op.elegir) setTimeout(() => ed.mostrarPlantillas(true), 30);
        const cerrar = () => { capa.remove(); document.body.classList.remove('mp-abierto'); };
        capa.querySelector('[data-cancelar]').addEventListener('click', () => { if (!cambiado || confirm('¿Salir sin guardar los cambios del mapa?')) cerrar(); });
        capa.querySelector('[data-listo]').addEventListener('click', async ev => {
            ed.terminarEscritura();
            const b = ev.currentTarget;
            b.disabled = true;
            try { await op.alListo(ed.mapa(), ed); cerrar(); } catch (e) { b.disabled = false; alert(e && e.message ? e.message : 'No se pudo guardar el mapa.'); }
        });
        const mis = capa.querySelector('[data-mis-mapas]');
        if (mis) mis.addEventListener('click', async () => {
            const g = ed.galeria;
            g.innerHTML = '<div class="mp-galeria-caja"><div class="text-muted small">Cargando sus mapas…</div></div>'; g.hidden = false;
            const r = await fetch(op.urlLista, {credentials: 'same-origin'}).catch(() => null);
            const d = r && r.ok ? await r.json() : {mapas: []};
            g.innerHTML = `<div class="mp-galeria-caja"><div class="d-flex align-items-center mb-2"><h6 class="fw-bold mb-0"><i class="far fa-folder-open me-1"></i>Mis mapas (Mappo)</h6>` +
                `<button type="button" class="btn-close ms-auto" data-cerrar-galeria></button></div>` +
                (d.mapas.length ? `<div class="mp-plantillas">${d.mapas.map((x, k) => `<button type="button" class="mp-plantilla" data-mio="${k}"><canvas data-mio-mini="${k}"></canvas><b>${esc(x.titulo)}</b><small>${esc(x.fecha || '')}</small></button>`).join('')}</div>`
                    : '<p class="small text-muted mb-0">Todavía no tiene mapas guardados en Mappo.</p>') + '</div>';
            g.querySelectorAll('canvas[data-mio-mini]').forEach(cv => miniatura(cv, d.mapas[+cv.dataset.mioMini].datos));
            g.querySelectorAll('[data-mio]').forEach(b => b.addEventListener('click', ev2 => { ev2.stopPropagation(); ed.poner(d.mapas[+b.dataset.mio].datos); g.hidden = true; }));
        });
        return ed;
    }

    M.Editor = Editor;
    M.abrirVentana = abrirVentana;
    M.miniatura = miniatura;
})();
