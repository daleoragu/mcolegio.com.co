/* Línea de tiempo por pistas del editor de presentaciones: cada elemento es un clip con su entrada, lo que hace mientras
   está, lo que dice y cómo se va; debajo van la voz, los sonidos y la música. Se mueve, se recorta, se divide y, con clic
   derecho (o dejando oprimido el dedo), abre menús con todo lo que se le puede hacer.

   Una escena puede ir «en cadena» (cada elemento espera al anterior) o con tiempos libres (s.libre: cada uno empieza en
   entrada.t). Al mover el primer clip pasa a tiempos libres sin que nada cambie de sitio. */
(function () {
    'use strict';
    const lim = (x, a, b) => Math.max(a, Math.min(b, x)), r2 = x => Math.round(x * 100) / 100;
    const esc = s => String(s == null ? '' : s).replace(/[&<>"']/g, ch => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[ch]));
    const copia = x => JSON.parse(JSON.stringify(x));
    const COLOR = {texto: '#8b5cf6', imagen: '#10b981', icono: '#f59e0b', forma: '#3b82f6', personaje: '#ec4899', organizador: '#14b8a6'};
    const PASOS = [0.1, 0.2, 0.5, 1, 2, 5, 10, 15, 30, 60];
    const leer = (k, d) => { try { const v = localStorage.getItem('pe-lt-' + k); return v == null ? d : JSON.parse(v); } catch (e) { return d; } };
    const anotar = (k, v) => { try { localStorage.setItem('pe-lt-' + k, JSON.stringify(v)); } catch (e) { /* sin almacenamiento */ } };
    const seg = x => r2(x).toFixed(Math.abs(x * 10 - Math.round(x * 10)) > 0.001 ? 2 : 1).replace('.', ',') + ' s';
    const reloj = t => Math.floor(t / 60) + ':' + String(Math.floor(t % 60)).padStart(2, '0') + ',' + Math.floor((t * 10 + 0.0001) % 10);

    window.LineaTiempo = function (caja, ed) {
        let T = null, pxs = 60, ajustado = true, cabezal = 0, puesto = false, arrastre = null, guia = null, ultimaEscena = null;
        let tocado = null;
        let iman = leer('iman', true), empujar = leer('empujar', false), claro = leer('claro', false), avisoT = null, tocar = null;
        const marcados = new Set(), picos = new Map();

        caja.classList.add('lt'); caja.classList.toggle('lt-claro', claro);
        caja.innerHTML = `<div class="lt-estirar" title="Arrastre para hacer más alta la línea de tiempo"></div>
            <div class="lt-barra">
              <button type="button" class="lt-b lt-play" data-ac="play" title="Reproducir desde la línea roja (barra espaciadora)"><i class="fas fa-play"></i></button>
              <button type="button" class="lt-b" data-ac="inicio" title="Ir al comienzo"><i class="fas fa-backward-step"></i></button>
              <span class="lt-hora"><b></b> / <span></span></span><span class="lt-sep"></span>
              <button type="button" class="lt-b" data-ac="dividir" title="Dividir en la línea roja (S)"><i class="fas fa-scissors"></i></button>
              <button type="button" class="lt-b" data-ac="duplicar" title="Duplicar (Ctrl+D)"><i class="far fa-copy"></i></button>
              <button type="button" class="lt-b" data-ac="eliminar" title="Eliminar (Supr)"><i class="far fa-trash-can"></i></button><span class="lt-sep"></span>
              <button type="button" class="lt-b" data-ac="iman" title="Imán: los clips se pegan a los bordes de los demás"><i class="fas fa-magnet"></i></button>
              <button type="button" class="lt-b" data-ac="empujar" title="Empujar: al mover o alargar un clip, los que siguen se corren con él"><i class="fas fa-angles-right"></i></button><span class="lt-sep"></span>
              <button type="button" class="lt-b lt-txt" data-ac="agregar"><i class="fas fa-plus"></i> <span>Agregar</span></button>
              <button type="button" class="lt-b lt-txt" data-ac="sonido"><i class="fas fa-music"></i> <span>Sonido</span></button>
              <button type="button" class="lt-b lt-txt" data-ac="voz" title="Repartir la animación en lo que dura la voz"><i class="fas fa-microphone-lines"></i> <span>Ajustar a la voz</span></button>
              <button type="button" class="lt-b lt-txt" data-ac="encadenar" title="Uno detrás de otro: cada elemento espera al anterior"><i class="fas fa-link"></i> <span>Encadenar</span></button>
              <span class="lt-aviso" aria-live="polite"></span>
              <span class="lt-zoom"><button type="button" class="lt-b" data-ac="menos" title="Alejar"><i class="fas fa-minus"></i></button>
              <input type="range" min="0" max="100" value="40" aria-label="Acercar la línea de tiempo"><button type="button" class="lt-b" data-ac="mas" title="Acercar"><i class="fas fa-plus"></i></button>
              <button type="button" class="lt-b" data-ac="ajustar" title="Ver toda la escena"><i class="fas fa-left-right"></i></button>
              <button type="button" class="lt-b" data-ac="menu" title="Más opciones"><i class="fas fa-ellipsis-vertical"></i></button></span>
            </div><div class="lt-rollo"><div class="lt-hoja"></div></div>`;
        const q = (s, r) => (r || caja).querySelector(s), rollo = q('.lt-rollo'), hoja = q('.lt-hoja'), deslizador = q('.lt-zoom input');
        const anchoCab = () => (innerWidth < 700 ? 104 : 178);
        const ponerAlto = h => { h = lim(h, 130, Math.max(160, innerHeight * 0.6)); document.documentElement.style.setProperty('--lt-alto', Math.round(h) + 'px'); return h; };
        ponerAlto(leer('alto', 236));

        // --- Tiempos -------------------------------------------------------------------------------------------------
        const s = () => ed.escena();
        const el = id => s().elementos.find(e => e.id === id);
        const indice = id => s().elementos.findIndex(e => e.id === id);
        function calcular() {
            const m = ed.motorEscena(true), paso = m.pasos.find(p => p.tipo === 'escena'), a = paso.anim;
            const filas = paso.tiempos.map((tm, j) => {
                const f = {enf: (tm.enf || []).map(x => ({a: x.a - a, b: x.b - a}))};
                for (const k of ['ini', 'fin', 'h0', 'h1', 's0', 's1']) if (tm[k] != null) f[k] = tm[k] - a;
                const o = s().elementos[j];
                if (tm.oculto) { f.oculto = true; if (s().libre) f.ini = o.entrada.t || 0; f.fin = f.ini + ((o.entrada || {}).dur || 1); }
                return f;
            });
            T = {m, paso, filas, sonidos: paso.sonidos.map(x => ({ini: x.ini - a, fin: x.fin - a})), finAnim: paso.finAnim - a, fin: paso.fin - a,
                voz: s().voz ? (ed.duraciones[s().voz] || 0) : 0};
            return T;
        }
        const final = f => f.s1 != null ? f.s1 : T.fin;             // hasta dónde se ve el clip
        // «Tiempos libres»: cada elemento queda empezando justo donde estaba.
        function aLibre() {
            const e = s();
            if (e.libre) return false;
            calcular();
            e.elementos.forEach((o, j) => {
                const f = T.filas[j], en = o.entrada = o.entrada || {efecto: 'aparecer', dur: 0.8};
                en.t = r2(f.ini); en.retraso = 0; en.junto = false;
                if (en.efecto !== 'ninguno' && !f.oculto) en.dur = lim(r2(f.fin - f.ini), 0.1, 30);
                (o.enfasis || []).forEach((x, k) => { if (f.enf[k]) x.tras = Math.max(0, r2(f.enf[k].a - f.fin)); });
                if (o.salida && f.s0 != null) o.salida.tras = Math.max(0, r2(f.s0 - f.fin));
            });
            e.libre = true;
            avisar('Tiempos libres: cada elemento empieza donde usted lo ponga.');
            return true;
        }
        function encadenar() {
            const e = s();
            delete e.libre;
            e.elementos.forEach(o => { if (o.entrada) { delete o.entrada.t; o.entrada.retraso = 0; o.entrada.junto = false; } });
            ed.cambio('encadenar'); avisar('En cadena: cada elemento espera a que termine el anterior.');
        }
        function ajustarAVoz() {
            const e = s(), d = ed.duraciones[e.voz] || 0;
            if (!d) { avisar('Esta escena no tiene voz.'); return; }
            aLibre(); calcular();
            const fin = Math.max(0.1, ...T.filas.map(f => Math.max(f.fin, f.h1 || 0, f.s0 || 0, ...f.enf.map(x => x.b)))), k = d * 0.94 / fin;
            e.elementos.forEach(o => {
                const en = o.entrada; en.t = r2(en.t * k);
                if (en.efecto !== 'ninguno') en.dur = lim(r2(en.dur * k), 0.1, 30);
                (o.enfasis || []).forEach(x => { x.tras = r2(x.tras * k); });
                if (o.salida) o.salida.tras = r2(o.salida.tras * k);
            });
            ed.cambio('ajustar-voz'); avisar(`La animación dura lo mismo que la voz (${seg(d)}).`);
        }
        function avisar(t) {
            const n = q('.lt-aviso'); n.textContent = t; n.classList.add('si');
            clearTimeout(avisoT); avisoT = setTimeout(() => n.classList.remove('si'), 5000);
        }

        // --- Pintar --------------------------------------------------------------------------------------------------
        const total = () => Math.max(T.fin + 0.6, 4, arrastre ? arrastre.total : 0);
        function escalaPx() {
            const W = Math.max(120, rollo.clientWidth - anchoCab() - 14);
            if (ajustado) pxs = W / total();
            pxs = lim(pxs, 4, 600);
            if (document.activeElement !== deslizador) deslizador.value = Math.round(Math.log(pxs / 4) / Math.log(150) * 100);
        }
        function regla(ancho) {
            const paso = PASOS.find(p => p * pxs >= 58) || 60, sub = paso / 5, n = Math.ceil(ancho / pxs / paso);
            let h = '';
            for (let k = 0; k <= n; k++) { const t = k * paso; h += `<span style="left:${t * pxs}px">${paso < 1 ? r2(t).toString().replace('.', ',') : t < 60 ? t : Math.floor(t / 60) + ':' + String(Math.round(t % 60)).padStart(2, '0')}${t < 60 ? 's' : ''}</span>`; }
            return {h, fondo: `repeating-linear-gradient(90deg,var(--lt-raya2) 0 1px,transparent 1px ${paso * pxs}px) left bottom/100% 11px no-repeat,repeating-linear-gradient(90deg,var(--lt-raya) 0 1px,transparent 1px ${sub * pxs}px) left bottom/100% 5px no-repeat`,
                rejilla: `repeating-linear-gradient(90deg,var(--lt-raya) 0 1px,transparent 1px ${paso * pxs}px)`};
        }
        const px = t => (t * pxs).toFixed(1) + 'px';
        function clip(o, f, j) {
            const en = o.entrada || {}, fin = Math.max(final(f), f.fin, f.ini + 0.15), d = f.fin - f.ini, verbo = ed.verbo(o);
            const rot = o.tipo === 'personaje' && o.habla ? '“' + o.habla + '”' : ed.nombre(o);
            let h = `<div class="lt-clip${o.bloqueado ? ' bloqueado' : ''}${f.oculto ? ' oculto' : ''}${marcados.has(o.id) ? ' marcado' : ''}" data-clip="${o.id}" style="left:${px(f.ini)};width:${px(fin - f.ini)};--c:${COLOR[o.tipo]}" title="${esc(ed.nombre(o))}: ${esc(verbo)} de ${seg(f.ini)} a ${seg(f.fin)}${f.s0 != null ? ' y sale en ' + seg(f.s0) : ''}">`;
            if (d > 0) h += `<div class="lt-ent" style="width:${px(d)}">${d * pxs > 54 ? `<span>${esc(verbo)}</span>` : ''}</div>`;
            h += `<span class="lt-rot" style="left:${(Math.max(0, d) * pxs + 8).toFixed(1)}px">${d * pxs <= 54 && d > 0 ? esc(verbo) + ' · ' : ''}${esc(rot)}</span>`;
            if (f.h0 != null) h += `<div class="lt-habla" style="left:${px(f.h0 - f.ini)};width:${px(f.h1 - f.h0)}" title="Habla ${seg(f.h1 - f.h0)}">${o.voz ? `<canvas class="lt-onda" data-audio="${o.voz}"></canvas>` : ''}<i class="far fa-comment-dots"></i></div>`;
            f.enf.forEach((x, k) => {
                const e = o.enfasis[k], pose = e.efecto === 'pose';
                h += `<div class="lt-enf${pose ? ' pose' : ''}" data-enf="${k}" style="left:${px(x.a - f.ini)};width:${pose ? '16px' : px(Math.max(10 / pxs, x.b - x.a))}" title="${esc(ed.nombreEnfasis(e))} en ${seg(x.a)}"><i class="fas ${ed.iconoEnfasis(e)}"></i>${pose ? '' : '<b data-enfdur="' + k + '"></b>'}</div>`;
            });
            if (f.s0 != null) h += `<div class="lt-sal" data-sal="1" style="left:${px(f.s0 - f.ini)};width:${px(Math.max(6 / pxs, f.s1 - f.s0))}" title="Sale: ${esc(ed.nombreSalida(o.salida))}"><b data-saldur="1"></b></div>`;
            if (!o.bloqueado) h += `<i class="lt-asa izq" data-asa="izq" title="Arrastre para cambiar cuándo entra"></i>${d > 0 ? `<i class="lt-asa ent" data-asa="ent" style="left:${px(d)}" title="Arrastre para que la entrada dure más o menos"></i>` : ''}<i class="lt-asa der" data-asa="der" title="Arrastre para que salga antes de terminar la escena"></i>`;
            return h + '</div>';
        }
        function cab(o, j) {
            const mini = ed.miniatura(o);
            return `<div class="lt-cab" data-cab="${o.id}" title="${esc(ed.nombre(o))} — arrastre hacia arriba o abajo para cambiar el orden"><span class="lt-num">${j + 1}</span>` +
                (mini ? `<img src="${esc(mini)}" alt="" draggable="false">` : `<i class="fas ${ed.icono(o)}" style="color:${COLOR[o.tipo]}"></i>`) +
                `<span class="lt-nom">${esc(ed.nombre(o))}</span><button type="button" data-ojo="${o.id}" title="${o.oculto ? 'Mostrar' : 'Ocultar'}" class="${o.oculto ? 'on' : ''}"><i class="far ${o.oculto ? 'fa-eye-slash' : 'fa-eye'}"></i></button>` +
                `<button type="button" data-candado="${o.id}" title="${o.bloqueado ? 'Desbloquear' : 'Bloquear (no se mueve por error)'}" class="${o.bloqueado ? 'on' : ''}"><i class="fas ${o.bloqueado ? 'fa-lock' : 'fa-lock-open'}"></i></button></div>`;
        }
        // Los sonidos que se encuentran van en renglones distintos de la misma pista.
        function carriles() {
            const fin = [];
            return T.sonidos.map(x => { let k = fin.findIndex(f => f <= x.ini + 0.001); if (k < 0) { k = fin.length; fin.push(0); } fin[k] = Math.max(x.fin, x.ini + 26 / pxs); return k; });
        }
        function pintar() {
            const e = s();
            if (!e || ed.enMapa()) { caja.hidden = true; return; }
            caja.hidden = false;
            if (ultimaEscena !== e.id) { ultimaEscena = e.id; cabezal = 0; puesto = false; marcados.clear(); ajustado = true; rollo.scrollLeft = 0; }
            marcados.forEach(id => { if (!el(id)) marcados.delete(id); });
            calcular(); escalaPx();
            const C = anchoCab(), W = Math.max(rollo.clientWidth - C - 2, total() * pxs), r = regla(W), sel = ed.sel(), x0 = rollo.scrollLeft, y0 = rollo.scrollTop;
            const pista = (dentro, extra) => `<div class="lt-pista" style="width:${W}px;background:${r.rejilla}"${extra || ''}>${dentro}</div>`;
            let h = `<div class="lt-fila lt-regla"><div class="lt-cab">${ed.rotuloTransicion()}</div><div class="lt-pista" data-regla="1" style="width:${W}px;background:${r.fondo}">${r.h}<b class="lt-finr" data-fin="1" style="left:${T.fin * pxs}px" title="Aquí termina la escena (${seg(T.fin)}). Arrastre para que dure más o menos.">fin</b><i class="lt-punta" style="left:${cabezal * pxs}px"></i></div></div>`;
            h += e.elementos.map((o, j) => `<div class="lt-fila${o.id === sel ? ' activa' : ''}" data-id="${o.id}">${cab(o, j)}${pista(clip(o, T.filas[j], j))}</div>`).join('');
            if (!e.elementos.length) h += `<div class="lt-fila lt-vacia"><div class="lt-cab"></div>${pista('<span>Agregue un texto, un dibujo o un personaje: aquí verá cuándo entra, qué hace y cuándo sale.</span>')}</div>`;
            if (e.voz) h += `<div class="lt-fila lt-audio"><div class="lt-cab"><i class="fas fa-microphone-lines" style="color:#22d3ee"></i><span class="lt-nom">Voz de la escena</span></div>` +
                pista(`<div class="lt-clip audio bloqueado" data-voz="1" style="left:0;width:${px(Math.max(0.4, T.voz))};--c:#0891b2" title="Voz de la escena (${seg(T.voz)})"><canvas class="lt-onda" data-audio="${e.voz}"></canvas><span class="lt-rot">Voz · ${seg(T.voz)}</span></div>`) + '</div>';
            if ((e.sonidos || []).length) {
                const car = carriles(), n = Math.max(...car) + 1;
                h += `<div class="lt-fila lt-audio" style="--n:${n}"><div class="lt-cab"><i class="fas fa-volume-high" style="color:#fb923c"></i><span class="lt-nom">Sonidos</span></div>` +
                    pista(e.sonidos.map((x, k) => `<div class="lt-clip audio" data-son="${x.id}" style="left:${px(T.sonidos[k].ini)};width:${px(Math.max(0.25, T.sonidos[k].fin - T.sonidos[k].ini))};top:${3 + car[k] * 26}px;--c:#ea580c" title="${esc(x.nombre || 'Sonido')} en ${seg(x.t)}"><canvas class="lt-onda" data-audio="${x.audio}"></canvas><span class="lt-rot">${esc(x.nombre || 'Sonido')}</span></div>`).join('')) + '</div>';
            }
            const mu = ed.musica();
            if (mu.audio) h += `<div class="lt-fila lt-audio"><div class="lt-cab"><i class="fas fa-music" style="color:#4ade80"></i><span class="lt-nom">Música</span></div>` +
                pista(`<div class="lt-clip audio bloqueado" data-musica="1" style="left:0;width:${px(T.fin)};--c:#15803d"><span class="lt-rot">Música de fondo · ${Math.round((mu.volumen == null ? 0.3 : mu.volumen) * 100)} % (toda la presentación)</span></div>`) + '</div>';
            h += `<div class="lt-fuera" style="left:${C + T.fin * pxs}px;width:${Math.max(0, W - T.fin * pxs)}px"></div>` +
                `<div class="lt-fin" style="left:${C + T.fin * pxs}px"></div>` +
                `<div class="lt-guia" style="left:${C + (guia || 0) * pxs}px"${guia == null ? ' hidden' : ''}></div>` +
                `<div class="lt-cabezal" style="left:${C + cabezal * pxs}px"></div>`;
            hoja.style.width = (C + W) + 'px'; hoja.style.setProperty('--cab', C + 'px');
            hoja.innerHTML = h;
            if (tocado && !tocado.isConnected) guardado.appendChild(tocado);
            rollo.scrollLeft = x0; rollo.scrollTop = y0;
            ponerHora(); ondas(); botones();
        }
        function ponerHora() {
            q('.lt-hora b').textContent = reloj(cabezal); q('.lt-hora span').textContent = reloj(T ? T.fin : 0);
        }
        function botones() {
            const e = s(), hay = !!ed.sel();
            q('[data-ac=iman]').classList.toggle('on', iman); q('[data-ac=empujar]').classList.toggle('on', empujar);
            q('[data-ac=encadenar]').hidden = !e.libre; q('[data-ac=voz]').hidden = !(e.voz && T.voz);
            ['dividir', 'duplicar', 'eliminar'].forEach(k => { q(`[data-ac=${k}]`).disabled = !hay; });
            const v = ed.viendo(); q('.lt-play').innerHTML = `<i class="fas ${v ? 'fa-stop' : 'fa-play'}"></i>`;
        }
        function ponerCabezal(t, sigue) {
            cabezal = Math.max(0, t);
            const n = q('.lt-cabezal'), p = q('.lt-punta');
            if (n) n.style.left = anchoCab() + cabezal * pxs + 'px';
            if (p) p.style.left = cabezal * pxs + 'px';
            ponerHora();
            if (sigue) {                                      // al reproducir, la línea roja no se sale de la vista
                const x = cabezal * pxs, v = rollo.clientWidth - anchoCab();
                if (x < rollo.scrollLeft || x > rollo.scrollLeft + v - 20) rollo.scrollLeft = Math.max(0, x - v * 0.15);
            }
        }

        // La onda de cada audio (se calcula una sola vez).
        function ondas() {
            hoja.querySelectorAll('canvas.lt-onda').forEach(cv => {
                const id = cv.dataset.audio, p = picos.get(id);
                if (p === undefined) { picos.set(id, null); ed.picos(id).then(v => { picos.set(id, v || []); pintarOndas(); }).catch(() => picos.set(id, [])); }
                else if (p && p.length) dibujarOnda(cv, p);
            });
        }
        function pintarOndas() { hoja.querySelectorAll('canvas.lt-onda').forEach(cv => { const p = picos.get(cv.dataset.audio); if (p && p.length) dibujarOnda(cv, p); }); }
        function dibujarOnda(cv, p) {
            const w = Math.min(1600, Math.round(cv.clientWidth)), h = Math.round(cv.clientHeight);
            if (w < 4 || !h) return;
            cv.width = w; cv.height = h;
            const x = cv.getContext('2d'); x.fillStyle = 'rgba(255,255,255,.55)';
            const max = Math.max(0.02, ...p);
            for (let k = 0; k < w; k += 2) { const a = p[Math.min(p.length - 1, Math.floor(k / w * p.length))] / max * h * 0.86; x.fillRect(k, (h - a) / 2, 1.3, Math.max(1, a)); }
        }

        // --- Mover, alargar y recortar ----------------------------------------------------------------------------------
        const tiempoEn = ev => (ev.clientX - rollo.getBoundingClientRect().left + rollo.scrollLeft - anchoCab()) / pxs;
        function bordes(sin) {                                  // a qué se pega el imán
            const out = [0, T.fin]; if (puesto) out.push(cabezal); if (T.voz) out.push(T.voz);
            T.filas.forEach((f, j) => { if (sin.has(s().elementos[j].id)) return; out.push(f.ini, f.fin); if (f.h1 != null) out.push(f.h1); if (f.s1 != null) out.push(f.s0, f.s1); });
            T.sonidos.forEach((x, k) => { if (!sin.has(s().sonidos[k].id)) out.push(x.ini, x.fin); });
            return out;
        }
        function pegar(d, puntos) {                            // el corrimiento d, pegado al borde más cercano
            guia = null;
            if (iman && !arrastre.alt) {
                let mejor = 9 / pxs, sale = null;
                puntos.forEach(p => arrastre.bordes.forEach(b => { const x = b - (p + d); if (Math.abs(x) < mejor) { mejor = Math.abs(x); sale = d + x; guia = b; } }));
                if (sale != null) return sale;
            }
            return Math.round(d * 20) / 20;
        }
        function empezar(ev, modo, extra) {
            const e = s();
            if (!['cabezal', 'fin'].includes(modo) && extra.id) { if (aLibre()) calcular(); }
            const ids = new Set(extra.ids || (extra.id ? [extra.id] : []));
            arrastre = Object.assign({modo, x0: tiempoEn(ev), px0: ev.clientX, py0: ev.clientY, total: total(), foto: copia({e: e.elementos.map(o => ({id: o.id, entrada: o.entrada, enfasis: o.enfasis, salida: o.salida})), z: e.sonidos || [], espera: e.espera}),
                F: copia(T.filas), Z: copia(T.sonidos), fin0: T.fin, finAnim0: T.finAnim, movio: false, bordes: bordes(ids)}, extra, {ids});
            try { caja.setPointerCapture(ev.pointerId); } catch (x) { /* el puntero ya se soltó */ }
            ev.preventDefault();
        }
        function restaurar() {
            const e = s(), a = arrastre;
            a.foto.e.forEach(x => { const o = el(x.id); if (!o) return; for (const k of ['entrada', 'enfasis', 'salida']) { if (x[k] === undefined) delete o[k]; else o[k] = copia(x[k]); } });
            if (e.sonidos) e.sonidos = copia(a.foto.z);
            e.espera = a.foto.espera;
        }
        // Corre todo lo que empieza en «desde» o después (menos lo que se está moviendo).
        function correr(desde, d) {
            if (!empujar || !d) return;
            s().elementos.forEach((o, j) => { const f = arrastre.F[j]; if (!arrastre.ids.has(o.id) && !o.bloqueado && f.ini >= desde - 0.001) o.entrada.t = Math.max(0, r2(f.ini + d)); });
            (s().sonidos || []).forEach((x, k) => { if (!arrastre.ids.has(x.id) && arrastre.Z[k].ini >= desde - 0.001) x.t = Math.max(0, r2(arrastre.Z[k].ini + d)); });
        }
        // El borde izquierdo y la duración de la entrada cambian sin mover lo que viene después en el mismo clip.
        function conservar(o, f, nuevoFin) {
            const d = nuevoFin - f.fin;
            (o.enfasis || []).forEach(x => { x.tras = Math.max(0, r2(x.tras - d)); });
            if (o.salida) o.salida.tras = Math.max(0, r2(o.salida.tras - d));
        }
        function alMover(ev) {
            const a = arrastre, e = s();
            if (!a) return;
            if (!a.movio && Math.hypot(ev.clientX - a.px0, ev.clientY - a.py0) < 4) return;
            a.movio = true; a.alt = ev.altKey;
            if (a.modo === 'orden') return arrastrarOrden(ev);
            // Cerca de la orilla, la línea de tiempo se corre.
            const r = rollo.getBoundingClientRect();
            if (ev.clientX > r.right - 26) rollo.scrollLeft += 14; else if (ev.clientX < r.left + anchoCab() + 16) rollo.scrollLeft -= 14;
            let d = tiempoEn(ev) - a.x0;
            if (a.modo === 'cabezal') { verEn(Math.max(0, tiempoEn(ev))); return; }
            restaurar();
            const o = a.id ? el(a.id) : null, j = a.id ? indice(a.id) : -1, f = a.F[j];
            if (a.modo === 'mover') {
                const min = Math.min(...[...a.ids].map(id => { const k = indice(id); return k >= 0 ? a.F[k].ini : a.Z[e.sonidos.findIndex(x => x.id === id)].ini; }));
                const puntos = []; a.ids.forEach(id => { const k = indice(id); if (k >= 0) { const g = a.F[k]; puntos.push(g.ini, g.fin); if (g.s1 != null) puntos.push(g.s1); if (g.h1 != null) puntos.push(g.h1); } });
                d = Math.max(-min, pegar(d, puntos));
                a.ids.forEach(id => { const k = indice(id); if (k >= 0) el(id).entrada.t = r2(a.F[k].ini + d); else { const x = e.sonidos.find(y => y.id === id); if (x) x.t = r2(a.Z[e.sonidos.indexOf(x)].ini + d); } });
                correr(min, d);
            } else if (a.modo === 'izq') {
                const tope = Math.max(0.1, final2(f, a) - 0.15);
                d = lim(pegar(d, [f.ini]), -f.ini, tope - f.ini);
                o.entrada.t = r2(f.ini + d); conservar(o, f, f.fin + d);
            } else if (a.modo === 'ent') {
                d = Math.max(0.1 - (f.fin - f.ini), pegar(d, [f.fin]));
                o.entrada.dur = lim(r2(f.fin - f.ini + d), 0.1, 30); conservar(o, f, f.ini + o.entrada.dur); correr(f.fin, d);
            } else if (a.modo === 'der') {
                const fin = final2(f, a), nuevo = Math.max(f.fin + 0.1, fin + pegar(d, [fin]));
                if (!o.salida) { if (nuevo >= a.fin0 - 0.05) { mostrar(); return; } o.salida = {efecto: ed.salidaInicial(o), tras: 0, dur: 0.5, hacia: 'derecha'}; }
                if (nuevo >= a.fin0 + 0.3 && !a.salidaAntes) { delete o.salida; mostrar(); return; }
                const dur = o.salida.efecto === 'corte' ? 0 : o.salida.dur;
                o.salida.tras = Math.max(0, r2(nuevo - dur - f.fin)); if (a.salidaAntes) correr(fin, nuevo - fin);
            } else if (a.modo === 'sal') {
                d = pegar(d, [f.s0, f.s1]); o.salida.tras = Math.max(0, r2(f.s0 + d - f.fin));
            } else if (a.modo === 'saldur') {
                const s0 = lim(f.s0 + pegar(d, [f.s0]), f.fin, f.s1 - 0.1);
                o.salida.tras = r2(s0 - f.fin); o.salida.dur = lim(r2(f.s1 - s0), 0.1, 30);
            } else if (a.modo === 'enf') {
                d = pegar(d, [f.enf[a.k].a, f.enf[a.k].b]); o.enfasis[a.k].tras = Math.max(0, r2(f.enf[a.k].a + d - f.fin));
            } else if (a.modo === 'enfdur') {
                d = pegar(d, [f.enf[a.k].b]); o.enfasis[a.k].dur = lim(r2(f.enf[a.k].b - f.enf[a.k].a + d), 0.1, 60);
            } else if (a.modo === 'sonido') {
                const k = e.sonidos.findIndex(x => x.id === a.son), g = a.Z[k];
                d = Math.max(-g.ini, pegar(d, [g.ini, g.fin])); e.sonidos[k].t = r2(g.ini + d); correr(g.ini, d);
            } else if (a.modo === 'fin') {
                d = pegar(d, [a.fin0]); e.espera = lim(r2(a.fin0 + d - a.finAnim0), 0, 120);
            }
            mostrar();
        }
        const final2 = (f, a) => f.s1 != null ? f.s1 : a.fin0;
        function mostrar() { if (arrastre && arrastre.modo !== 'fin') conservarFin(arrastre.fin0, ['der', 'sal', 'saldur'].includes(arrastre.modo) ? 0 : 0.3); ed.refrescar(); pintar(); }
        // Con tiempos libres el final de la escena no se corre solo: se queda donde está, salvo que algo lo empuje.
        function conservarFin(fin0, minimo) {
            const e = s();
            if (!e.libre) return;
            calcular(); e.espera = lim(r2(Math.max(minimo, fin0 - T.finAnim)), 0, 120);
        }
        function soltar() {
            const a = arrastre;
            if (!a) return;
            arrastre = null; guia = null;
            caja.classList.remove('lt-arrastrando');
            if (a.modo === 'orden') { soltarOrden(a); return; }
            if (a.modo === 'cabezal') { if (!a.movio) return; pintar(); return; }
            if (a.movio) { ed.cambio('linea-' + a.modo + '-' + (a.id || a.son || ''), {}); return; }
            if (a.alSoltar) a.alSoltar();
            pintar();
        }

        // Cambiar el orden arrastrando el nombre de la pista.
        function arrastrarOrden(ev) {
            caja.classList.add('lt-arrastrando');
            const filas = Array.from(hoja.querySelectorAll('.lt-fila[data-id]'));
            let k = filas.findIndex(n => { const r = n.getBoundingClientRect(); return ev.clientY < r.top + r.height / 2; });
            if (k < 0) k = filas.length;
            arrastre.destino = k;
            filas.forEach((n, j) => { n.classList.toggle('antes', j === k); n.classList.toggle('despues', k === filas.length && j === k - 1); });
        }
        function soltarOrden(a) {
            const e = s(), k = indice(a.id);
            if (!a.movio) { if (a.alSoltar) a.alSoltar(); pintar(); return; }
            let d = a.destino; if (d == null) { pintar(); return; }
            if (d > k) d--;
            if (d === k) { pintar(); return; }
            const [o] = e.elementos.splice(k, 1); e.elementos.splice(d, 0, o);
            ed.cambio('orden');
        }

        let ultimo = {id: '', t: 0};
        function doble(id) { const ya = Date.now(), d = ultimo.id === id && ya - ultimo.t < 420; ultimo = {id: d ? '' : id, t: ya}; return d; }
        // En iPad el gesto se pierde si lo que se tocó desaparece al volver a pintar: se guarda, escondido, hasta que se levante el dedo.
        const guardado = document.createElement('div'); guardado.hidden = true; caja.appendChild(guardado);
        caja.addEventListener('pointerdown', ev => {
            if (ev.button > 0 || arrastre) return;
            const t = ev.target;
            guardado.replaceChildren(); tocado = ev.pointerType === 'mouse' ? null : t;
            if (t.closest('.lt-estirar')) {
                const h0 = rollo.getBoundingClientRect().height, y0 = ev.clientY; let h = h0;
                const mover = e => { h = ponerAlto(h0 + y0 - e.clientY); ed.alCambiarAlto(); };
                const fin = () => { removeEventListener('pointermove', mover); removeEventListener('pointerup', fin); removeEventListener('pointercancel', fin); anotar('alto', h); };
                addEventListener('pointermove', mover); addEventListener('pointerup', fin); addEventListener('pointercancel', fin); ev.preventDefault(); return;
            }
            if (!t.closest('.lt-rollo') || t.closest('button')) return;
            if (ed.viendo()) ed.detener();
            const c = t.closest('.lt-clip'), nom = t.closest('[data-cab]');
            if (nom) {
                const id = nom.dataset.cab;
                if (doble(id)) { ev.preventDefault(); ed.abrirRapido(id, ev.clientX, ev.clientY); return; }
                ed.elegir(id);
                if (!T || indice(id) < 0) return;
                empezar(ev, 'orden', {id: null, ids: [], alSoltar: null}); arrastre.id = id; return;
            }
            if (t.closest('[data-fin]')) { empezar(ev, 'fin', {}); return; }
            if (c && c.dataset.clip) {
                const id = c.dataset.clip, o = el(id);
                if (!o) return;
                if (doble(id)) { ev.preventDefault(); ed.abrirRapido(id, ev.clientX, ev.clientY); return; }
                if (ev.ctrlKey || ev.metaKey || ev.shiftKey) { if (marcados.has(id)) marcados.delete(id); else { marcados.add(id); if (ed.sel()) marcados.add(ed.sel()); } ed.elegir(id); ev.preventDefault(); return; }
                if (!marcados.has(id)) marcados.clear();
                ed.elegir(id);
                if (o.bloqueado) { avisar('Este elemento está bloqueado (ábralo con el candado).'); return; }
                const asa = t.closest('[data-asa]'), enf = t.closest('[data-enf]'), ex = {id, salidaAntes: !!o.salida};
                if (asa) empezar(ev, asa.dataset.asa, ex);
                else if (t.dataset.enfdur != null) empezar(ev, 'enfdur', Object.assign(ex, {k: +t.dataset.enfdur}));
                else if (enf) empezar(ev, 'enf', Object.assign(ex, {k: +enf.dataset.enf}));
                else if (t.dataset.saldur) empezar(ev, 'saldur', ex);
                else if (t.closest('[data-sal]')) empezar(ev, 'sal', ex);
                else empezar(ev, 'mover', Object.assign(ex, {ids: marcados.size ? [...marcados].filter(x => { const m = el(x); return m && !m.bloqueado; }) : [id]}));
                return;
            }
            if (c && c.dataset.son) { empezar(ev, 'sonido', {son: c.dataset.son, ids: [c.dataset.son], alSoltar: () => ed.escuchar(s().sonidos.find(x => x.id === c.dataset.son))}); return; }
            if (t.closest('.lt-pista')) {
                if (ev.pointerType !== 'mouse' && !t.closest('[data-regla]')) { tocar = {x: ev.clientX, y: ev.clientY, t: tiempoEn(ev)}; return; }    // con el dedo se desplaza; un toque corto mueve la línea roja
                marcados.clear(); verEn(Math.max(0, tiempoEn(ev))); empezar(ev, 'cabezal', {});
            }
        });
        caja.addEventListener('pointermove', alMover);
        ['pointerup', 'pointercancel'].forEach(q2 => window.addEventListener(q2, () => { tocado = null; }));
        caja.addEventListener('pointerup', ev => { if (tocar) { if (Math.hypot(ev.clientX - tocar.x, ev.clientY - tocar.y) < 8) verEn(Math.max(0, tocar.t)); tocar = null; } soltar(); });
        caja.addEventListener('pointercancel', () => { tocar = null; soltar(); });
        function verEn(t) {
            if (iman && T) { const b = bordes(new Set()).filter(x => x !== cabezal).reduce((m, x) => Math.abs(x - t) < Math.abs(m - t) ? x : m, 1e9); if (Math.abs(b - t) < 5 / pxs) t = b; }
            puesto = true; ponerCabezal(lim(t, 0, Math.max(T.fin, 0)));
            ed.verMomento(T, cabezal);
        }

        // --- Acciones ------------------------------------------------------------------------------------------------
        const elegidos = o => marcados.has(o.id) && marcados.size > 1 ? [...marcados].map(el).filter(Boolean) : [o];
        function hacer(clave, fn, libre) { if (libre) { aLibre(); } calcular(); const fin0 = T.fin; fn(); conservarFin(fin0, 0.3); ed.cambio(clave); }
        function dividir(o, t) {
            if (!o) return;
            calcular();
            const f = T.filas[indice(o.id)];
            if (t <= f.fin + 0.05 || t >= final(f) - 0.05) { avisar('Ponga la línea roja sobre el clip, después de que termina de entrar.'); return; }
            if (f.h1 != null && t < f.h1) { avisar('El personaje está hablando en ese momento: divida cuando termine.'); return; }
            hacer('dividir', () => {
                const g = T.filas[indice(o.id)], n = copia(o), tras = r2(t - g.fin);
                n.id = ed.uid('e'); n.entrada = {efecto: 'ninguno', dur: 0.1, retraso: 0, junto: false, t: r2(t)};
                if (n.tipo === 'personaje') { n.habla = ''; n.globo = false; delete n.voz; }
                const antes = (o.enfasis || []).filter(x => x.tras < tras), despues = (n.enfasis || []).filter(x => x.tras >= tras);
                antes.forEach(x => { if (x.efecto === 'mover') { n.x = Math.round(n.x + (x.dx || 0)); n.y = Math.round(n.y + (x.dy || 0)); n.giro = (n.giro || 0) + (x.rot || 0); const z = x.zoom || 1, cx = n.x + n.w / 2, cy = n.y + n.h / 2; n.w = Math.round(n.w * z); n.h = Math.round(n.h * z); n.x = Math.round(cx - n.w / 2); n.y = Math.round(cy - n.h / 2); } if (x.efecto === 'pose') n.personaje = x.personaje; });
                despues.forEach(x => { x.tras = r2(x.tras - tras); });
                o.enfasis = antes; n.enfasis = despues;
                if (n.salida) n.salida.tras = r2(Math.max(0, n.salida.tras - tras));
                o.salida = {efecto: 'corte', tras, dur: 0.1, hacia: 'derecha'};
                s().elementos.splice(indice(o.id) + 1, 0, n);
                marcados.clear(); ed.elegir(n.id, true);
            }, true);
        }
        let portapapeles = null;
        function copiar(o, cortar) {
            const lista = elegidos(o); calcular();
            const t0 = Math.min(...lista.map(x => T.filas[indice(x.id)].ini));
            portapapeles = {v: 1, els: lista.map(x => ({o: copia(x), dt: r2(T.filas[indice(x.id)].ini - t0)})), escena: s().id};
            try { localStorage.setItem('pe-portapapeles', JSON.stringify(portapapeles)); } catch (e) { /* sin almacenamiento */ }
            if (cortar) eliminar(o); else avisar(lista.length > 1 ? `${lista.length} elementos copiados.` : 'Elemento copiado.');
        }
        const hayCopia = () => { if (!portapapeles) { try { portapapeles = JSON.parse(localStorage.getItem('pe-portapapeles') || 'null'); } catch (e) { portapapeles = null; } } return !!(portapapeles && portapapeles.els && portapapeles.els.length); };
        function pegarCopia(t) {
            if (!hayCopia()) return;
            if (t != null) aLibre();
            const e = s(), libre = !!e.libre, base = t != null ? t : puesto ? cabezal : null;
            marcados.clear();
            portapapeles.els.forEach(p => {
                const n = copia(p.o); n.id = ed.uid('e'); delete n.bloqueado;
                n.entrada = n.entrada || {efecto: 'aparecer', dur: 0.8};
                if (libre) n.entrada.t = r2((base == null ? (p.o.entrada || {}).t || 0 : base + p.dt)); else delete n.entrada.t;
                while (e.elementos.some(x => Math.abs(x.x - n.x) < 4 && Math.abs(x.y - n.y) < 4)) { n.x += 30; n.y += 30; }
                e.elementos.push(n); marcados.add(n.id); ed.elegir(n.id, true);
            });
            if (marcados.size < 2) marcados.clear();
            ed.cambio('pegar'); ed.recargar();
        }
        function duplicar(o) {
            const lista = elegidos(o), nuevos = [];
            lista.forEach(x => { const n = copia(x); n.id = ed.uid('e'); n.x += 30; n.y += 30; delete n.bloqueado; s().elementos.splice(indice(x.id) + 1, 0, n); nuevos.push(n.id); });
            marcados.clear(); if (nuevos.length > 1) nuevos.forEach(i => marcados.add(i));
            ed.elegir(nuevos[nuevos.length - 1], true); ed.cambio('duplicar');
        }
        function eliminar(o) {
            const ids = new Set(elegidos(o).map(x => x.id));
            s().elementos = s().elementos.filter(x => !ids.has(x.id));
            marcados.clear(); ed.elegir(null, true); ed.cambio('borrar');
        }
        function ordenar(o, d) {
            const e = s().elementos, k = e.indexOf(o), j = d === 'frente' ? e.length - 1 : d === 'fondo' ? 0 : lim(k + d, 0, e.length - 1);
            if (k < 0 || j === k) return;
            e.splice(k, 1); e.splice(j, 0, o); ed.cambio('orden');
        }

        // --- Menús ---------------------------------------------------------------------------------------------------
        function menuElemento(o, t) {
            calcular();
            const f = T.filas[indice(o.id)], en = o.entrada = o.entrada || {efecto: 'aparecer', dur: 0.8}, e = s(), k = indice(o.id);
            const cambiar = (clave, fn) => () => { elegidos(o).forEach(fn); ed.cambio(clave + o.id); };
            const conDesde = ['mano', 'entrar', 'deslizar', 'barrido'].includes(en.efecto);
            const enT = Math.max(0, r2(t - f.fin));
            const poner = (x, extra) => () => hacer('enfasis-' + o.id, () => { (o.enfasis = o.enfasis || []).push(Object.assign({efecto: x, tras: enT, dur: x === 'mover' ? 1.5 : 0.8, veces: x === 'pulso' || x === 'saltar' ? 2 : 1}, extra)); o.enfasis.sort((a, b) => a.tras - b.tras); if (x === 'mover') ed.editarMovimiento(o); });
            const empieza = (clave, v) => () => hacer('empieza-' + o.id, () => { const g = T.filas[k]; const d = v(g) - g.ini; elegidos(o).forEach(x => { x.entrada.t = Math.max(0, r2(T.filas[indice(x.id)].ini + d)); }); }, true);
            const poses = ed.poses(o), varios = elegidos(o).length;
            const items = [{t: varios > 1 ? varios + ' elementos' : ed.nombre(o), titulo: true}];
            if (varios === 1) items.push({t: 'Editar…', i: 'fa-sliders', atajo: 'Doble clic', ac: () => ed.abrirRapido(o.id)});
            items.push({t: 'Entrada', i: 'fa-right-to-bracket', sub: [
                ...ed.gruposEfectos(o).flatMap(([g, lista], n) => [n ? '-' : null, {t: g, titulo: true}, ...lista.map(([v, txt]) => ({t: txt, marca: en.efecto === v, ac: cambiar('efecto-', x => ed.ponerEfecto(x, v))}))]),
                ...(conDesde ? ['-', {t: 'Desde dónde entra', i: 'fa-arrows-to-dot', sub: ed.DESDE.map(([v, txt]) => ({t: txt, marca: (en.desde || 'abajo') === v, ac: cambiar('desde-', x => { x.entrada.desde = v; })}))}] : [])]});
            items.push({t: 'Énfasis', i: 'fa-bolt', sub: [{t: 'En ' + seg(f.fin + enT) + ' hace esto:', titulo: true}, ...ed.ENFASIS.filter(x => x[0] !== 'pose').map(([v, txt, ic]) => ({t: txt, i: ic, ac: poner(v, v === 'mover' ? {dx: 300, dy: 0, zoom: 1, rot: 0} : null)})),
                ...((o.enfasis || []).length ? ['-', ...o.enfasis.map((x, n) => ({t: 'Quitar: ' + ed.nombreEnfasis(x) + ' (' + seg(f.enf[n] ? f.enf[n].a : 0) + ')', i: 'fa-xmark', ac: () => hacer('enf-quitar', () => { o.enfasis.splice(n, 1); })})), {t: 'Quitar todos', i: 'fa-eraser', ac: () => hacer('enf-quitar', () => { o.enfasis = []; })}] : [])]});
            if (poses.length > 1) items.push({t: 'Expresión', i: 'far fa-face-smile', sub: [{t: 'Desde ' + seg(f.fin + enT), titulo: true}, ...poses.map(([v, txt]) => ({t: txt, img: ed.imagenPose(v), ac: poner('pose', {personaje: v})})), '-',
                {t: 'En toda la escena', i: 'fa-infinity', sub: poses.map(([v, txt]) => ({t: txt, img: ed.imagenPose(v), marca: o.personaje === v, ac: cambiar('pose-', x => { x.personaje = v; x.enfasis = (x.enfasis || []).filter(y => y.efecto !== 'pose'); })}))}]});
            items.push({t: 'Salida', i: 'fa-right-from-bracket', sub: [{t: 'No sale (se queda hasta el final)', marca: !o.salida, ac: cambiar('salida-', x => { delete x.salida; })}, '-',
                ...ed.SALIDAS.map(([v, txt]) => ({t: txt, marca: !!o.salida && o.salida.efecto === v, ac: () => hacer('salida-' + o.id, () => { elegidos(o).forEach(x => { const g = T.filas[indice(x.id)]; x.salida = x.salida ? Object.assign(x.salida, {efecto: v}) : {efecto: v, tras: Math.max(0, r2(Math.max(t, g.fin, g.h1 || 0) - g.fin)), dur: 0.6, hacia: 'derecha'}; }); })})),
                ...(o.salida && ['salir', 'deslizar', 'barrido'].includes(o.salida.efecto) ? ['-', {t: 'Hacia dónde sale', i: 'fa-arrow-up-right-from-square', sub: [['derecha', 'Hacia la derecha'], ['izquierda', 'Hacia la izquierda'], ['arriba', 'Hacia arriba'], ['abajo', 'Hacia abajo']].map(([v, txt]) => ({t: txt, marca: (o.salida.hacia || 'derecha') === v, ac: cambiar('hacia-', x => { if (x.salida) x.salida.hacia = v; })}))}] : [])]});
            items.push({t: 'Empieza', i: 'fa-hourglass-start', sub: [{t: 'Aquí (' + seg(t) + ')', i: 'fa-location-crosshairs', ac: empieza('aqui', () => t)}, {t: 'En la línea roja (' + seg(cabezal) + ')', i: 'fa-grip-lines-vertical', ac: empieza('cabezal', () => cabezal)}, {t: 'Al comienzo de la escena', i: 'fa-backward-step', ac: empieza('inicio', () => 0)},
                ...(k > 0 ? [{t: 'Al mismo tiempo que el anterior', i: 'fa-equals', ac: empieza('con', () => T.filas[k - 1].ini)}, {t: 'Cuando termine el anterior', i: 'fa-arrow-turn-down', ac: empieza('tras', () => Math.max(T.filas[k - 1].fin, T.filas[k - 1].h1 || 0))}] : [])]});
            items.push({t: 'Duración', i: 'fa-stopwatch', sub: [{t: 'La entrada dura', titulo: true}, ...[0.3, 0.5, 1, 1.5, 2, 3, 5].map(v => ({t: seg(v), marca: Math.abs((en.dur || 0) - v) < 0.01, ac: cambiar('dur-', x => { x.entrada.dur = v; })})), '-',
                {t: 'Que salga aquí (' + seg(t) + ')', i: 'fa-right-from-bracket', apagado: t <= f.fin, ac: () => hacer('dura-' + o.id, () => { const g = T.filas[indice(o.id)]; o.salida = Object.assign({efecto: ed.salidaInicial(o), dur: 0.5, hacia: 'derecha'}, o.salida); o.salida.tras = Math.max(0, r2(t - g.fin)); }, true)},
                {t: 'Hasta el final de la escena', i: 'fa-forward-step', marca: !o.salida, ac: cambiar('salida-', x => { delete x.salida; })}]});
            items.push({t: 'Orden', i: 'fa-layer-group', sub: [{t: 'Al frente', i: 'fa-angles-up', ac: () => ordenar(o, 'frente')}, {t: 'Adelante', i: 'fa-angle-up', ac: () => ordenar(o, 1)}, {t: 'Atrás', i: 'fa-angle-down', ac: () => ordenar(o, -1)}, {t: 'Al fondo', i: 'fa-angles-down', ac: () => ordenar(o, 'fondo')}]});
            items.push(...ed.menuExtra(o));
            items.push('-', {t: 'Dividir aquí', i: 'fa-scissors', atajo: 'S', apagado: varios > 1 || t <= f.fin + 0.05 || t >= final(f) - 0.05, ac: () => dividir(o, t)},
                {t: 'Copiar', i: 'far fa-copy', atajo: 'Ctrl+C', ac: () => copiar(o)}, {t: 'Cortar', i: 'fa-scissors', atajo: 'Ctrl+X', ac: () => copiar(o, true)},
                {t: 'Pegar aquí', i: 'far fa-paste', atajo: 'Ctrl+V', apagado: !hayCopia(), ac: () => pegarCopia(t)}, {t: 'Duplicar', i: 'far fa-clone', atajo: 'Ctrl+D', ac: () => duplicar(o)}, '-',
                {t: o.bloqueado ? 'Desbloquear' : 'Bloquear', i: o.bloqueado ? 'fa-lock-open' : 'fa-lock', ac: () => { const v = !o.bloqueado; elegidos(o).forEach(x => { x.bloqueado = v; }); ed.cambio('candado'); }},
                {t: o.oculto ? 'Mostrar' : 'Ocultar', i: o.oculto ? 'far fa-eye' : 'far fa-eye-slash', ac: () => { const v = !o.oculto; elegidos(o).forEach(x => { x.oculto = v; }); ed.cambio('ojo'); }}, '-',
                {t: 'Eliminar', i: 'far fa-trash-can', atajo: 'Supr', peligro: true, ac: () => eliminar(o)});
            return items;
        }
        function menuEnfasis(o, k) {
            const x = o.enfasis[k], pose = x.efecto === 'pose';
            return [{t: ed.nombreEnfasis(x), titulo: true},
                ...(pose ? ed.poses(o).map(([v, txt]) => ({t: txt, img: ed.imagenPose(v), marca: x.personaje === v, ac: () => { x.personaje = v; ed.cambio('pose'); ed.recargar(); }}))
                    : [{t: 'Cambiar por', i: 'fa-bolt', sub: ed.ENFASIS.filter(y => y[0] !== 'pose').map(([v, txt, ic]) => ({t: txt, i: ic, marca: x.efecto === v, ac: () => { x.efecto = v; if (v === 'mover' && x.dx == null) Object.assign(x, {dx: 300, dy: 0, zoom: 1, rot: 0}); ed.cambio('enf'); }}))},
                        {t: 'Dura', i: 'fa-stopwatch', sub: [0.4, 0.8, 1.2, 2, 3, 5].map(v => ({t: seg(v), marca: x.dur === v, ac: () => { x.dur = v; ed.cambio('enf'); }}))},
                        x.efecto === 'mover' ? {t: 'Editar el movimiento…', i: 'fa-route', ac: () => ed.editarMovimiento(o)} : {t: 'Cuántas veces', i: 'fa-repeat', sub: [1, 2, 3, 4, 6, 8].map(v => ({t: v === 1 ? '1 vez' : v + ' veces', marca: (x.veces || 1) === v, ac: () => { x.veces = v; ed.cambio('enf'); }}))}]),
                '-', {t: 'Quitar', i: 'far fa-trash-can', peligro: true, ac: () => { o.enfasis.splice(k, 1); ed.cambio('enf-quitar'); }}];
        }
        function menuSonido(x) {
            return [{t: x.nombre || 'Sonido', titulo: true}, {t: 'Escuchar', i: 'fa-play', ac: () => ed.escuchar(x)},
                {t: 'Volumen', i: 'fa-volume-low', sub: [1, 0.75, 0.5, 0.25, 0.1].map(v => ({t: v * 100 + ' %', marca: Math.abs((x.volumen == null ? 1 : x.volumen) - v) < 0.01, ac: () => { x.volumen = v; ed.cambio('volumen'); ed.escuchar(x); }}))},
                {t: 'Empieza en la línea roja', i: 'fa-grip-lines-vertical', ac: () => { x.t = r2(cabezal); ed.cambio('sonido-t'); }},
                {t: 'Duplicar', i: 'far fa-clone', ac: () => { s().sonidos.push(Object.assign(copia(x), {id: ed.uid('z'), t: r2(x.t + Math.max(0.5, ed.duraciones[x.audio] || 1))})); ed.cambio('sonido-dup'); }}, '-',
                {t: 'Eliminar', i: 'far fa-trash-can', peligro: true, ac: () => { s().sonidos = s().sonidos.filter(y => y.id !== x.id); ed.cambio('sonido-quitar'); }}];
        }
        const submenuSonidos = t => [...ed.sonidos().map(([v, txt]) => ({t: txt, i: 'fa-volume-high', ac: () => ed.ponerSonido(v, txt, t)})), '-', {t: 'Subir un sonido…', i: 'fa-upload', ac: () => ed.subirSonido(t)}];
        const submenuAgregar = t => ed.menuAgregar(t);
        function menuEscena(t) {
            const e = s();
            return [{t: 'Escena ' + (ed.indice() + 1) + ' · ' + seg(t), titulo: true},
                {t: 'Agregar aquí', i: 'fa-plus', sub: () => submenuAgregar(t)}, {t: 'Sonido aquí', i: 'fa-music', sub: () => submenuSonidos(t)},
                {t: 'Pegar aquí', i: 'far fa-paste', atajo: 'Ctrl+V', apagado: !hayCopia(), ac: () => pegarCopia(t)}, '-',
                {t: 'Reproducir desde aquí', i: 'fa-play', ac: () => { puesto = true; ponerCabezal(t); ed.reproducir(t); }},
                {t: 'La escena termina aquí', i: 'fa-flag-checkered', ac: () => { calcular(); e.espera = lim(r2(t - T.finAnim), 0, 120); if (t < T.finAnim) avisar('La escena termina cuando acaba lo último que se mueve.'); ed.cambio('espera'); }}, '-',
                ...ed.menuDeEscena(), '-',
                {t: 'Tiempos', i: 'fa-stopwatch', sub: [{t: 'Uno detrás de otro (en cadena)', marca: !e.libre, ac: encadenar}, {t: 'Tiempos libres', marca: !!e.libre, ac: () => { aLibre(); ed.cambio('libre'); }}, '-', {t: 'Ajustar la animación a la voz', i: 'fa-microphone-lines', apagado: !T || !T.voz, ac: ajustarAVoz},
                    {t: 'Todo entra al mismo tiempo', i: 'fa-equals', ac: () => hacer('juntos', () => e.elementos.forEach(o => { o.entrada.t = 0; }), true)}, {t: 'En escalera (cada 0,4 s)', i: 'fa-stairs', ac: () => hacer('escalera', () => e.elementos.forEach((o, j) => { o.entrada.t = r2(j * 0.4); }), true)}]},
                {t: 'Ver', i: 'fa-magnifying-glass', sub: [{t: 'Acercar', i: 'fa-plus', ac: () => zoom(1.5)}, {t: 'Alejar', i: 'fa-minus', ac: () => zoom(1 / 1.5)}, {t: 'Toda la escena', i: 'fa-left-right', ac: ajustar}, '-',
                    {t: 'Imán', marca: iman, ac: () => alternar('iman')}, {t: 'Empujar los que siguen', marca: empujar, ac: () => alternar('empujar')}, {t: 'Colores claros', marca: claro, ac: () => { claro = !claro; anotar('claro', claro); caja.classList.toggle('lt-claro', claro); }}]},
                {t: 'Atajos del teclado', i: 'far fa-keyboard', sub: [['Reproducir o parar', 'Espacio'], ['Dividir', 'S'], ['Paso atrás / adelante', ', .'], ['Ir al comienzo / al final', 'Inicio Fin'], ['Copiar, cortar, pegar', 'Ctrl+C X V'], ['Duplicar', 'Ctrl+D'], ['Escoger varios', 'Ctrl+clic'], ['Mover sin imán', 'Alt'], ['Deshacer', 'Ctrl+Z']].map(([a, b]) => ({t: a, atajo: b}))}];
        }
        function menuEn(ev) {
            const t = ev.target, c = t.closest('.lt-clip'), nom = t.closest('[data-cab]'), id = nom ? nom.dataset.cab : c && c.dataset.clip;
            if (!t.closest('.lt-rollo')) return;
            const x = Math.max(0, Math.min(r2(tiempoEn(ev)), T.fin));
            let items;
            if (id) {
                const o = el(id), enf = t.closest('[data-enf]');
                if (!o) return;
                if (!marcados.has(id)) marcados.clear();
                ed.elegir(id);
                items = enf ? menuEnfasis(o, +enf.dataset.enf) : menuElemento(o, nom ? cabezal : x);
            } else if (c && c.dataset.son) items = menuSonido(s().sonidos.find(y => y.id === c.dataset.son));
            else if (c && c.dataset.voz) items = [{t: 'Voz de la escena', titulo: true}, {t: 'Escuchar', i: 'fa-play', ac: () => ed.escuchar({audio: s().voz})}, {t: 'Ajustar la animación a la voz', i: 'fa-arrows-left-right-to-line', ac: ajustarAVoz}, {t: 'Narrar otra vez', i: 'fa-wand-magic-sparkles', ac: () => ed.narrar()}, '-', {t: 'Quitar la voz', i: 'far fa-trash-can', peligro: true, ac: () => { s().voz = null; ed.cambio('voz'); ed.panelEscena(); }}];
            else if (c && c.dataset.musica) items = [{t: 'Música de fondo', titulo: true}, {t: 'Volumen', i: 'fa-volume-low', sub: [0.1, 0.2, 0.3, 0.5, 0.75, 1].map(v => ({t: Math.round(v * 100) + ' %', marca: Math.abs(ed.musica().volumen - v) < 0.01, ac: () => { ed.musica().volumen = v; ed.cambio('musica-vol'); ed.panelTema(); }}))}, '-', {t: 'Quitar la música', i: 'far fa-trash-can', peligro: true, ac: () => ed.quitarMusica()}];
            else items = menuEscena(x);
            MenuContextual.abrir(ev.clientX, ev.clientY, items);
        }
        MenuContextual.escuchar(caja, menuEn, () => { if (arrastre) { if (arrastre.movio) restaurar(); arrastre = null; guia = null; } tocar = null; });

        // --- Barra -----------------------------------------------------------------------------------------------------
        function zoom(k, centro) {
            const c = centro == null ? (cabezal * pxs - rollo.scrollLeft) : centro, t = (rollo.scrollLeft + c) / pxs;
            ajustado = false; pxs = lim(pxs * k, 4, 600); pintar(); rollo.scrollLeft = Math.max(0, t * pxs - c);
        }
        function ajustar() { ajustado = true; pintar(); rollo.scrollLeft = 0; }
        function alternar(que) { if (que === 'iman') { iman = !iman; anotar('iman', iman); } else { empujar = !empujar; anotar('empujar', empujar); avisar(empujar ? 'Empujar encendido: los clips que siguen se corren.' : 'Empujar apagado: cada clip se mueve solo.'); } botones(); }
        const actual = () => el(ed.sel());
        const ACCIONES = {
            play: () => ed.viendo() ? ed.detener() : ed.reproducir(puesto && cabezal < T.fin - 0.1 ? cabezal : 0), inicio: () => { rollo.scrollLeft = 0; verEn(0); },
            dividir: () => dividir(actual(), cabezal), duplicar: () => actual() && duplicar(actual()), eliminar: () => actual() && eliminar(actual()),
            iman: () => alternar('iman'), empujar: () => alternar('empujar'), voz: ajustarAVoz, encadenar, menos: () => zoom(1 / 1.5), mas: () => zoom(1.5), ajustar,
        };
        const nuevoEn = () => puesto ? cabezal : null;
        caja.addEventListener('click', ev => {
            const b = ev.target.closest('button');
            if (!b) return;
            const r = b.getBoundingClientRect(), ac = b.dataset.ac;
            if (b.dataset.ojo) { const o = el(b.dataset.ojo); o.oculto = !o.oculto; ed.cambio('ojo'); return; }
            if (b.dataset.candado) { const o = el(b.dataset.candado); o.bloqueado = !o.bloqueado; ed.cambio('candado'); return; }
            if (ac === 'agregar') MenuContextual.abrir(r.left, r.bottom + 4, submenuAgregar(nuevoEn()));
            else if (ac === 'sonido') MenuContextual.abrir(r.left, r.bottom + 4, submenuSonidos(cabezal));
            else if (ac === 'menu') MenuContextual.abrir(r.right, r.bottom + 4, menuEscena(cabezal));
            else if (ac === 'transicion') MenuContextual.abrir(r.left, r.bottom + 4, ed.menuTransicion());
            else if (ACCIONES[ac]) ACCIONES[ac]();
            if (ac) b.blur();
        });
        deslizador.addEventListener('input', () => { const c = (rollo.clientWidth - anchoCab()) / 2, t = (rollo.scrollLeft + c) / pxs; ajustado = false; pxs = 4 * Math.pow(150, deslizador.value / 100); pintar(); rollo.scrollLeft = Math.max(0, t * pxs - c); });
        rollo.addEventListener('wheel', ev => {
            if (!(ev.ctrlKey || ev.metaKey)) return;
            ev.preventDefault(); zoom(Math.exp(-ev.deltaY * 0.002), ev.clientX - rollo.getBoundingClientRect().left - anchoCab());
        }, {passive: false});
        new ResizeObserver(() => { if (!arrastre && T && !caja.hidden) pintar(); }).observe(rollo);

        // Teclas propias de la línea de tiempo. Devuelve true si la usó.
        function tecla(ev) {
            const ctrl = ev.ctrlKey || ev.metaKey, k = ev.key.toLowerCase(), o = actual();
            if (ctrl && o && (k === 'c' || k === 'x')) { copiar(o, k === 'x'); return true; }
            if (ctrl || ev.altKey) return false;
            if (k === 's' && o) { dividir(o, cabezal); return true; }
            if (k === ',' || k === '.') { verEn(cabezal + (k === ',' ? -0.1 : 0.1)); return true; }
            if (k === 'home' || k === 'end') { verEn(k === 'home' ? 0 : T.fin); return true; }
            return false;
        }

        return {pintar, calcular: () => calcular(), tiempos: () => T, cabezal: () => cabezal, nuevoEn, ponerCabezal, tecla, menuElemento, menuEscena, copiar: () => actual() && copiar(actual()), pegar: pegarCopia, hayCopia,
            duplicar: () => actual() && duplicar(actual()), eliminar: () => actual() && eliminar(actual()), marcados, botones, aLibre, alternarPlay: ACCIONES.play, avisar, ocupado: () => !!arrastre, olvidarPico: id => picos.delete(String(id))};
    };
})();
