// Video de un tema con preguntas: al llegar al segundo de cada pregunta el video se pausa, aparece la situación
// encima y sigue cuando la persona responde (con la explicación). Funciona con YouTube, Drive, un archivo .mp4 o un
// video de pizarra (video_pizarra.js). La página trae #cd-video-config (json_script)
// {id, yt, drive, src, pizarra, narracion, preguntas:[{t | escena, e, o:[4], k, ex}]} y #cd-video.
(function () {
    'use strict';
    const nodo = document.getElementById('cd-video-config');
    if (!nodo) return;
    const cfg = JSON.parse(nodo.textContent);
    const caja = document.getElementById('cd-video');
    const capa = document.getElementById('cd-video-capa');
    const marcas = document.getElementById('cd-video-marcas');
    const esc = t => String(t == null ? '' : t).replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
    const preguntas = (cfg.preguntas || []).slice().sort((a, b) => a.t - b.t);
    const hechas = new Set();
    let jugador = null, abierta = null, aciertos = 0, terminado = false;
    const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;

    // Lista de pausas debajo del video: se van marcando al responder.
    function pintarMarcas() {
        if (!marcas) return;
        marcas.innerHTML = preguntas.length ? preguntas.map((p, i) => `<span class="${hechas.has(i) ? 'hecha' : ''}" title="${esc(p.e)}">
            <i class="fas ${hechas.has(i) ? 'fa-circle-check' : 'fa-circle-question'}"></i>${fmt(p.t)}</span>`).join('') +
            `<small class="text-muted ms-1">${hechas.size}/${preguntas.length} preguntas</small>` : '';
    }
    function abrir(i) {
        abierta = i;
        jugador.pausar();
        const p = preguntas[i], letras = 'ABCD';
        capa.innerHTML = `<div class="cd-vq">
            <div class="cd-etq mb-1"><i class="fas fa-circle-pause me-1"></i>${jugador.drive ? `Cuando el video llegue a ${fmt(p.t)}, páuselo y responda` : `Pausa · ${fmt(p.t)}`}</div>
            <div class="fw-semibold mb-2">${esc(p.e)}</div>
            <div class="cd-ops">${p.o.map((o, j) => `<button class="cd-op" data-vop="${j}"><span class="l">${letras[j]}</span><span>${esc(o)}</span></button>`).join('')}</div>
            <div class="cd-vq-fb"></div></div>`;
        capa.hidden = false;
        if (capa.classList.contains('abajo')) capa.scrollIntoView({behavior: 'smooth', block: 'nearest'});
        const b = capa.querySelector('.cd-op'); if (b) b.focus({preventScroll: true});
    }
    function responder(j) {
        const p = preguntas[abierta], bien = j === p.k, letras = 'ABCD';
        capa.querySelectorAll('[data-vop]').forEach(b => {
            const n = +b.dataset.vop; b.disabled = true;
            b.classList.add(n === p.k ? 'correcta' : n === j ? 'mal' : 'apagada');
        });
        if (bien) aciertos++;
        hechas.add(abierta);
        capa.querySelector('.cd-vq-fb').innerHTML = `<div class="cd-fb ${bien ? 'bien' : 'mal'}"><b>${bien ? '<i class="fas fa-check me-1"></i>¡Correcto!' : `<i class="fas fa-xmark me-1"></i>La respuesta es la ${letras[p.k]}.`}</b>
            ${p.ex ? `<div class="mt-1">${esc(p.ex)}</div>` : ''}</div>
            <div class="d-flex gap-2 mt-2 justify-content-end">
              ${bien ? '' : jugador.drive ? `<span class="small text-muted me-auto align-self-center">Si quiere, retroceda el video hasta ${fmt(Math.max(0, p.t - 25))} y vuelva a ver esa parte.</span>` : '<button class="btn btn-sm btn-outline-secondary" data-vacc="repetir"><i class="fas fa-rotate-left me-1"></i>Ver otra vez esa parte</button>'}
              <button class="btn btn-sm btn-primary" data-vacc="seguir">${jugador.drive ? 'Siguiente' : 'Continuar el video'} <i class="fas fa-${jugador.drive ? 'arrow-right' : 'play'} ms-1"></i></button></div>`;
        capa.querySelector('[data-vacc="seguir"]').focus();
        pintarMarcas();
    }
    function cerrar(repetir) {
        const p = preguntas[abierta];
        if (jugador.drive) { abierta = null; jugador.siguiente(); return; }
        capa.hidden = true; capa.innerHTML = ''; abierta = null;
        if (repetir) { hechas.delete(preguntas.indexOf(p)); pintarMarcas(); jugador.ir(Math.max(0, p.t - 25)); }
        jugador.seguir();
    }
    capa.addEventListener('click', e => {
        const o = e.target.closest('[data-vop]');
        if (o && !o.disabled) return responder(+o.dataset.vop);
        const a = e.target.closest('[data-vacc]');
        if (a && a.dataset.vacc === 'fin') { capa.hidden = true; return fin(); }
        if (a) cerrar(a.dataset.vacc === 'repetir');
    });
    capa.addEventListener('keydown', e => {
        const n = 'abcd'.indexOf(e.key.toLowerCase());
        if (n >= 0) { const b = capa.querySelector(`[data-vop="${n}"]:not([disabled])`); if (b) { e.preventDefault(); b.click(); } }
    });
    function vigilar() {
        if (!jugador || abierta !== null) return;
        const t = jugador.tiempo();
        // No deja adelantarse más allá de la siguiente pregunta pendiente.
        const pend = preguntas.findIndex((p, i) => !hechas.has(i));
        if (pend >= 0 && t > preguntas[pend].t + 1.5) { jugador.ir(preguntas[pend].t - 0.5); return; }
        if (pend >= 0 && t >= preguntas[pend].t - 0.2 && jugador.andando()) abrir(pend);
    }
    function fin() {
        if (terminado) return;
        terminado = true;
        if (window.CDTiempo) { window.CDTiempo.video(false); window.CDTiempo.enviar({video: cfg.id}); }
        const aviso = document.getElementById('cd-video-fin');
        if (aviso) {
            aviso.hidden = false;
            const r = aviso.querySelector('[data-res]');
            if (r) r.textContent = preguntas.length ? `Respondió bien ${aciertos} de ${preguntas.length} preguntas del video.` : '';
        }
    }
    const estado = v => { if (window.CDTiempo) window.CDTiempo.video(v); };

    // En pantallas pequeñas la pregunta va debajo del video pausado, para que se lea completa.
    const movil = window.matchMedia && window.matchMedia('(max-width: 600px)').matches;
    if (movil && !cfg.drive) { capa.classList.add('abajo'); capa.parentNode.after(capa); }

    if (cfg.yt) {
        window.onYouTubeIframeAPIReady = () => {
            const yt = new YT.Player('cd-video', {
                host: 'https://www.youtube-nocookie.com', videoId: cfg.yt,
                playerVars: {rel: 0, fs: 0, playsinline: 1, modestbranding: 1, origin: location.origin},
                events: {
                    onReady: () => setInterval(vigilar, 250),
                    onStateChange: ev => { estado(ev.data === 1); if (ev.data === 0) fin(); },
                },
            });
            jugador = {tiempo: () => yt.getCurrentTime ? yt.getCurrentTime() : 0, pausar: () => yt.pauseVideo(), seguir: () => yt.playVideo(),
                       ir: s => yt.seekTo(s, true), andando: () => yt.getPlayerState && yt.getPlayerState() === 1};
        };
        const api = document.createElement('script');
        api.src = 'https://www.youtube.com/iframe_api';
        document.head.appendChild(api);
    } else if (cfg.drive) {
        // Google Drive no deja controlar el reproductor desde la página: el video se ve dentro del marco y las
        // preguntas quedan debajo, en orden, con el minuto en que toca detenerse a responder.
        const f = document.createElement('iframe');
        f.src = 'https://drive.google.com/file/d/' + encodeURIComponent(cfg.drive) + '/preview';
        f.allow = 'autoplay; fullscreen'; f.allowFullscreen = true; f.title = 'Video del tema';
        f.referrerPolicy = 'strict-origin-when-cross-origin';
        caja.appendChild(f);
        capa.classList.add('abajo');
        capa.parentNode.after(capa);
        jugador = {tiempo: () => 0, pausar: () => {}, seguir: () => {}, ir: () => {}, andando: () => false, drive: true};
        const sig = () => {
            const pend = preguntas.findIndex((p, i) => !hechas.has(i));
            if (pend >= 0) { abrir(pend); return; }
            capa.hidden = false;
            capa.innerHTML = `<div class="cd-vq"><div class="d-flex flex-wrap align-items-center gap-2">
                <span class="flex-grow-1">${preguntas.length ? 'Respondió todas las preguntas.' : 'Cuando termine de ver el video, márquelo como visto.'}</span>
                <button class="btn btn-sm btn-primary" data-vacc="fin"><i class="fas fa-circle-check me-1"></i>Terminé el video</button></div></div>`;
        };
        jugador.siguiente = sig;
        // Al hacer clic en el video de Drive el foco pasa al marco: desde ahí cuenta como estudio hasta 15 minutos.
        let tope = null;
        window.addEventListener('blur', () => setTimeout(() => {
            if (document.activeElement !== f || !window.CDTiempo) return;
            window.CDTiempo.video(true); clearTimeout(tope);
            tope = setTimeout(() => window.CDTiempo.video(false), 15 * 60000);
        }, 0));
        sig();
    } else if (cfg.pizarra && window.CDPizarra) {
        // Video de pizarra hecho con el motor de presentaciones: cada pregunta pausa cuando la mano termina de escribirla.
        jugador = window.CDPizarra(caja, cfg, {
            alEstado: estado, alTerminar: fin,
            alListo: () => {
                preguntas.forEach(p => { if (p.escena != null) p.t = jugador.tiempoEscena(p.escena); });
                pintarMarcas();
            },
        });
        setInterval(vigilar, 100);
    } else if (cfg.src) {
        const v = document.createElement('video');
        v.src = cfg.src; v.controls = true; v.playsInline = true; v.preload = 'metadata';
        v.setAttribute('controlsList', 'nofullscreen nodownload'); v.disablePictureInPicture = true;
        caja.replaceWith(v); v.id = 'cd-video'; v.className = 'cd-video-mp4';
        v.addEventListener('play', () => estado(true));
        v.addEventListener('pause', () => estado(false));
        v.addEventListener('ended', fin);
        v.addEventListener('timeupdate', vigilar);
        jugador = {tiempo: () => v.currentTime, pausar: () => v.pause(), seguir: () => v.play(), ir: s => { v.currentTime = s; }, andando: () => !v.paused};
        setInterval(vigilar, 250);
    }
    pintarMarcas();
    window.CDVideo = {abrir: i => abrir(i), estado: () => ({abierta, hechas: [...hechas], aciertos, terminado}), ir: s => jugador && jugador.ir(s),
                      jugador: () => jugador, preguntas: () => preguntas};
})();
