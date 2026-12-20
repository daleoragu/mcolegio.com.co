// Reproductor de los videos de pizarra del concurso. El motor de «Mis presentaciones» dibuja cada instante (la mano
// escribe, los personajes hablan), la voz del navegador lee la narración si la persona la deja encendida (el video
// la espera) y video.js pausa en las preguntas. Uso: const jugador = CDPizarra(caja, cfg, {alTerminar, alEstado}).
(function () {
    'use strict';
    const esc = t => String(t == null ? '' : t).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
    const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
    const guardar = (k, v) => { try { localStorage.setItem(k, v); } catch (e) { /* sin almacenamiento */ } };
    const leer = k => { try { return localStorage.getItem(k); } catch (e) { return null; } };
    const LETRAS_SEG = 14.5;
    const TONOS = {normal: 1, grave: 0.8, aguda: 1.25, nino: 1.5};
    // La narración en trozos cortos (frases y, si son largas, partes separadas por comas): así se leen como
    // subtítulos de una o dos líneas y la voz hace pausas naturales.
    const MAX_TROZO = 90;
    function partir(f) {
        if (f.length <= MAX_TROZO) return [f];
        const salida = [];
        let actual = '';
        f.replace(/([,;:])\s+/g, '$1\u0001').split('\u0001').forEach(parte => {
            if (actual && (actual + ' ' + parte).length > MAX_TROZO) { salida.push(actual); actual = parte; }
            else actual = actual ? actual + ' ' + parte : parte;
        });
        if (actual) salida.push(actual);
        return salida;
    }
    const frases = t => (String(t || '').match(/[^.!?…]+[.!?…]*["»”)]?\s*/g) || []).map(x => x.trim()).filter(Boolean).flatMap(partir);

    // --- Voz del navegador (con aviso de cuándo termina cada frase) ------------------------------------------------
    const hayVoz = () => typeof window.speechSynthesis !== 'undefined' && typeof window.SpeechSynthesisUtterance !== 'undefined';
    function vozEs() {
        if (!hayVoz()) return null;
        const todas = window.speechSynthesis.getVoices() || [];
        const es = todas.filter(v => /^es\b|^es[-_]/i.test(v.lang || ''));
        const puntaje = v => (/natural|online|neural/i.test(v.name) ? 4 : 0) + (/google/i.test(v.name) ? 2 : 0)
            + (/es[-_](CO|MX|US|419)/i.test(v.lang) ? 1 : 0);
        return es.sort((a, b) => puntaje(b) - puntaje(a))[0] || null;
    }
    // Hay voz solo si el navegador trae al menos una voz instalada (las listas llegan un momento después).
    const conVoces = () => hayVoz() && (window.speechSynthesis.getVoices() || []).length > 0;
    if (hayVoz()) { try { window.speechSynthesis.getVoices(); } catch (e) { /* nada */ } }

    window.CDPizarra = function (caja, cfg, op) {
        op = op || {};
        const marco = caja.parentNode, narracion = cfg.narracion || [];
        caja.classList.add('cd-pz');
        caja.innerHTML = `<canvas class="cd-pz-lienzo" role="img" aria-label="${esc('Video de pizarra: ' + (cfg.titulo || ''))}"></canvas>
            <div class="cd-pz-sub" aria-live="polite" hidden></div>
            <div class="cd-pz-carga"><i class="fas fa-spinner fa-spin me-2"></i>Preparando la pizarra…</div>
            <button type="button" class="cd-pz-grande" hidden aria-label="Ver el video"><i class="fas fa-play"></i></button>
            <div class="cd-pz-barra">
              <button type="button" data-pz="play" aria-label="Reproducir"><i class="fas fa-play"></i></button>
              <input type="range" min="0" max="1000" value="0" step="1" aria-label="Avance del video">
              <span class="cd-pz-t">0:00</span>
              <button type="button" data-pz="voz" title="Narración con la voz del navegador"><i class="fas fa-volume-high"></i></button>
              <button type="button" data-pz="sub" title="Subtítulos"><i class="fas fa-closed-captioning"></i></button>
              <button type="button" data-pz="pantalla" title="Pantalla completa"><i class="fas fa-expand"></i></button>
            </div>`;
        const $ = s => caja.querySelector(s);
        const lienzo = $('.cd-pz-lienzo'), ctx = lienzo.getContext('2d'), sub = $('.cd-pz-sub'), barra = $('.cd-pz-barra');
        const rango = barra.querySelector('input'), reloj = $('.cd-pz-t'), grande = $('.cd-pz-grande');
        let voz = leer('cd-pz-voz') !== '0', subt = leer('cd-pz-sub') !== '0';
        let t = 0, andando = false, ultimo = null, listo = false, terminado = false, sucio = true, arrastrando = false;
        // Lo que se está leyendo: [{fin: barrera}] y la escena narrada (con la frase en curso, para retomar tras la pausa).
        let pendientes = [], narrada = -1, fraseEnCurso = 0, fraseVista = '';

        const m = new MotorPresentacion(lienzo, cfg.pizarra, {
            mostrarMano: true,
            alCargar: () => { sucio = true; },
            alHablar: (el, texto, resta) => {
                if (!andando) return false;
                if (!voz || !conVoces()) return true;
                decir([texto], t + resta, {tono: el.voz_tono});
                return true;
            },
        });

        function decir(lista, barrera, o) {
            const v = vozEs();
            lista.forEach((txt, k) => {
                const u = new SpeechSynthesisUtterance(txt);
                if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'es-CO';
                u.pitch = TONOS[(o || {}).tono] || 1;
                u.rate = 1.02;
                // Si la voz no arranca o se queda colgada, el video no espera para siempre.
                const item = {fin: barrera, limite: performance.now() + (txt.length / 8 + 6) * 1000};
                pendientes.push(item);
                const quitar = () => { pendientes = pendientes.filter(x => x !== item); };
                u.onstart = () => {
                    item.limite = performance.now() + (txt.length / 9 + 3) * 1000;
                    if (o && o.narra) { fraseEnCurso = o.desde + k; mostrarFrase(txt); }
                };
                u.onend = quitar; u.onerror = quitar;
                window.speechSynthesis.speak(u);
            });
        }
        function callar() { pendientes = []; if (hayVoz()) window.speechSynthesis.cancel(); }

        // --- Tamaño del lienzo (nítido en pantallas de alta densidad) ---------------------------------------------
        function medir() {
            const r = Math.min(window.devicePixelRatio || 1, 2), w = Math.max(320, Math.min(1920, Math.round(caja.clientWidth * r)));
            if (lienzo.width !== w) { lienzo.width = w; lienzo.height = Math.round(w * 9 / 16); sucio = true; }
        }
        window.addEventListener('resize', medir);

        // --- Narración por escena -----------------------------------------------------------------------------------
        const pasoEscena = i => m.pasos.find(p => p.tipo === 'escena' && p.i === i);
        function narrar(desde) {
            const i = m.escenaEn(t), paso = pasoEscena(i);
            if (!paso || t < paso.anim || t >= paso.fin) return;
            if (narrada === i && desde == null) return;
            narrada = i; fraseEnCurso = desde || 0;
            const lista = frases(narracion[i]);
            if (voz && conVoces() && lista.length > (desde || 0)) decir(lista.slice(desde || 0), paso.fin - 0.05, {narra: true, desde: desde || 0});
        }
        const sinSub = new Set(cfg.sin_sub || []);
        function mostrarFrase(txt) {
            if (txt && sinSub.has(m.escenaEn(t))) txt = '';
            if (txt === fraseVista) return;
            fraseVista = txt;
            sub.textContent = txt;
            sub.hidden = !subt || !txt;
        }
        // Sin voz, los subtítulos avanzan frase por frase al ritmo de lectura.
        function subtituloSinVoz() {
            const i = m.escenaEn(t), paso = pasoEscena(i), lista = frases(narracion[i]);
            if (!paso || !lista.length || t < paso.anim) return mostrarFrase('');
            let u = (t - paso.anim) * LETRAS_SEG, k = 0;
            while (k < lista.length - 1 && u > lista[k].length + 1) { u -= lista[k].length + 1; k++; }
            mostrarFrase(t > paso.fin - 0.1 ? '' : lista[k]);
        }

        // --- Bucle de dibujo ---------------------------------------------------------------------------------------
        function cuadro(ahora) {
            requestAnimationFrame(cuadro);
            if (!listo) { ultimo = ahora; return; }
            if (andando) {
                const dt = ultimo == null ? 0 : Math.min(0.1, (ahora - ultimo) / 1000);
                let nt = t + dt;
                // Mientras la voz siga leyendo, el video espera en el final de lo que se está diciendo.
                if (pendientes.length) pendientes = pendientes.filter(x => x.limite > ahora);
                if (voz && pendientes.length) {
                    const barrera = Math.min(...pendientes.map(x => x.fin));
                    if (nt > barrera) nt = Math.max(t, barrera);
                }
                t = Math.min(nt, m.duracion);
                narrar();
                if (t >= m.duracion) { andando = false; terminado = true; pintarBoton(); if (op.alEstado) op.alEstado(false); if (op.alTerminar) op.alTerminar(); }
                sucio = true;
            }
            ultimo = ahora;
            if (!sucio) return;
            sucio = false;
            m.dibujar(t, ctx, lienzo.width, lienzo.height);
            if (!voz || !andando || !conVoces()) subtituloSinVoz();
            if (!arrastrando) rango.value = Math.round(1000 * t / Math.max(0.01, m.duracion));
            reloj.textContent = `${fmt(t)} / ${fmt(m.duracion)}`;
        }

        function pintarBoton() {
            const b = barra.querySelector('[data-pz="play"]');
            b.innerHTML = `<i class="fas fa-${andando ? 'pause' : terminado ? 'rotate-left' : 'play'}"></i>`;
            b.setAttribute('aria-label', andando ? 'Pausar' : 'Reproducir');
            grande.hidden = andando || !listo;
            caja.classList.toggle('andando', andando);
            const bv = barra.querySelector('[data-pz="voz"]');
            bv.innerHTML = `<i class="fas fa-volume-${voz ? 'high' : 'xmark'}"></i>`;
            bv.setAttribute('aria-pressed', String(voz)); bv.hidden = !conVoces();
            const bs = barra.querySelector('[data-pz="sub"]');
            bs.setAttribute('aria-pressed', String(subt)); bs.classList.toggle('apagado', !subt);
        }
        function seguir() {
            if (!listo) return;
            if (terminado || t >= m.duracion - 0.05) { ir(0); terminado = false; }
            andando = true; ultimo = null; pintarBoton();
            narrar(fraseEnCurso && narrada === m.escenaEn(t) ? fraseEnCurso : null);
            if (op.alEstado) op.alEstado(true);
        }
        function pausar() {
            if (!andando) return;
            andando = false; callar(); pintarBoton(); sucio = true;
            if (op.alEstado) op.alEstado(false);
        }
        function ir(s) {
            callar();
            t = Math.max(0, Math.min(m.duracion, s)); narrada = -1; fraseEnCurso = 0; terminado = false;
            m.reiniciarHabla(); sucio = true;
        }

        barra.addEventListener('click', e => {
            const b = e.target.closest('[data-pz]');
            if (!b) return;
            const k = b.dataset.pz;
            if (k === 'play') andando ? pausar() : seguir();
            else if (k === 'voz') {
                voz = !voz; guardar('cd-pz-voz', voz ? '1' : '0');
                if (!voz) callar(); else if (andando) { narrada = -1; narrar(); }
                pintarBoton(); sucio = true;
            } else if (k === 'sub') { subt = !subt; guardar('cd-pz-sub', subt ? '1' : '0'); sub.hidden = !subt || !fraseVista; pintarBoton(); }
            else if (k === 'pantalla') {
                const el = marco;
                if (document.fullscreenElement) document.exitFullscreen();
                else if (el.requestFullscreen) el.requestFullscreen().catch(() => {});
            }
        });
        grande.addEventListener('click', seguir);
        lienzo.addEventListener('click', () => (andando ? pausar() : seguir()));
        rango.addEventListener('input', () => { arrastrando = true; ir(m.duracion * rango.value / 1000); });
        rango.addEventListener('change', () => { arrastrando = false; });
        caja.addEventListener('keydown', e => {
            if (e.key === ' ' && !/^(input|button)$/i.test(e.target.tagName)) { e.preventDefault(); andando ? pausar() : seguir(); }
        });
        caja.tabIndex = 0;
        document.addEventListener('fullscreenchange', () => { setTimeout(medir, 50); });
        if (hayVoz() && window.speechSynthesis.addEventListener) window.speechSynthesis.addEventListener('voiceschanged', pintarBoton);

        medir();
        requestAnimationFrame(cuadro);
        m.cargar().catch(() => null).then(() => {
            listo = true; sucio = true;
            $('.cd-pz-carga').remove();
            pintarBoton();
            if (op.alListo) op.alListo(m);
        });

        return {
            tiempo: () => t, pausar, seguir, ir, andando: () => andando, motor: m,
            // El segundo en que debe pausar cada pregunta: cuando la mano termina de escribirla.
            tiempoEscena: i => m.finAnimacion(i) + 0.3,
        };
    };
})();
