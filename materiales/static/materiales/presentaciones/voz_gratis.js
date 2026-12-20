// Voz gratis: voces neuronales Piper (licencias libres) que corren en el navegador del docente, sin servidor y sin
// costo. La primera vez se descarga la voz (unos 65 MB) y queda guardada en el navegador. El audio que sale queda
// como voz de la escena: suena en el video descargado y la escena dura lo que dura la voz.
//
// Voces (tarjetas de cada modelo): ald (Unlicense), claude (Apache-2.0), davefx (CC0) y sharvard (CC BY 3.0:
// «Sharvard corpus», Universidad de Edimburgo). Fonemas: piper-phonemize (espeak-ng). Motor: ONNX Runtime Web.
(function () {
    'use strict';
    const cfg = Object.assign({
        ort: 'https://cdnjs.cloudflare.com/ajax/libs/onnxruntime-web/1.18.0/',
        fonemas: 'https://cdn.jsdelivr.net/npm/@diffusionstudio/piper-wasm@1.0.0/build/',
        modelos: 'https://huggingface.co/rhasspy/piper-voices/resolve/main/',
    }, window.VOZ_GRATIS_CFG || {});

    const VOCES = [
        {id: 'claude', nombre: 'Mujer · México', genero: 'mujer', ruta: 'es/es_MX/claude/high/es_MX-claude-high'},
        {id: 'ald', nombre: 'Hombre · México', genero: 'hombre', ruta: 'es/es_MX/ald/medium/es_MX-ald-medium'},
        {id: 'sharvard-f', nombre: 'Mujer · España', genero: 'mujer', ruta: 'es/es_ES/sharvard/medium/es_ES-sharvard-medium', sid: 1},
        {id: 'sharvard-m', nombre: 'Hombre grave · España', genero: 'hombre', ruta: 'es/es_ES/sharvard/medium/es_ES-sharvard-medium', sid: 0},
        {id: 'davefx', nombre: 'Hombre · España', genero: 'hombre', ruta: 'es/es_ES/davefx/medium/es_ES-davefx-medium'},
    ];
    // La voz de cada papel, si el docente no elige otra.
    const POR_ROL = {narradora: 'claude', narrador: 'ald', profesora: 'sharvard-f', profesor: 'davefx'};

    const voz = id => VOCES.find(v => v.id === id) || VOCES[0];
    const scripts = {};
    function cargarScript(src) {
        if (!scripts[src]) scripts[src] = new Promise((ok, mal) => {
            const s = document.createElement('script');
            s.src = src; s.async = true; s.crossOrigin = 'anonymous';
            s.onload = ok; s.onerror = () => mal(new Error('No se pudo cargar ' + src));
            document.head.appendChild(s);
        });
        return scripts[src];
    }

    // Descarga con avance; lo grande (la voz) queda en la caché del navegador para la próxima vez.
    async function traer(url, avance) {
        let cache = null;
        try { cache = window.caches ? await caches.open('mcolegio-voces-v1') : null; } catch (e) { cache = null; }
        if (cache) {
            const r = await cache.match(url);
            if (r) return r.arrayBuffer();
        }
        const r = await fetch(url, {mode: 'cors'});
        if (!r.ok) throw new Error('No se pudo descargar la voz (' + r.status + ').');
        const total = +r.headers.get('content-length') || 0;
        let datos;
        if (r.body && r.body.getReader && avance) {
            const lector = r.body.getReader(), partes = [];
            let llevo = 0;
            for (;;) {
                const {done, value} = await lector.read();
                if (done) break;
                partes.push(value); llevo += value.length;
                avance(llevo, total);
            }
            datos = new Uint8Array(llevo);
            let i = 0;
            for (const p of partes) { datos.set(p, i); i += p.length; }
            datos = datos.buffer;
        } else datos = await r.arrayBuffer();
        if (cache) { try { await cache.put(url, new Response(datos.slice(0))); } catch (e) { /* sin espacio: no importa */ } }
        return datos;
    }

    let base = null;              // ONNX Runtime + fonemas (una vez)
    function preparar_base(avance) {
        if (!base) base = (async () => {
            if (!window.ort) await cargarScript(cfg.ort + 'ort.min.js');
            ort.env.wasm.wasmPaths = cfg.ort;
            ort.env.wasm.numThreads = 1;       // sin hilos: funciona en cualquier página, sin cabeceras especiales
            if (!window.createPiperPhonemize) await cargarScript(cfg.fonemas + 'piper_phonemize.js');
            const [wasm, datos] = await Promise.all([
                traer(cfg.fonemas + 'piper_phonemize.wasm'),
                traer(cfg.fonemas + 'piper_phonemize.data', (a, b) => avance && avance('fonemas', a, b)),
            ]);
            return {wasm, datos};
        })().catch(e => { base = null; throw e; });
        return base;
    }

    const sesiones = {};
    function preparar(id, avance) {
        const v = voz(id), clave = v.ruta;
        if (!sesiones[clave]) sesiones[clave] = (async () => {
            const b = await preparar_base(avance);
            const config = JSON.parse(new TextDecoder().decode(await traer(cfg.modelos + v.ruta + '.onnx.json')));
            const modelo = await traer(cfg.modelos + v.ruta + '.onnx', (a, t) => avance && avance('voz', a, t));
            const sesion = await ort.InferenceSession.create(modelo, {executionProviders: ['wasm']});
            return {b, config, sesion};
        })().catch(e => { delete sesiones[clave]; throw e; });
        return sesiones[clave];
    }

    function fonemas(b, texto, idioma) {
        return new Promise((ok, mal) => {
            let listo = false;
            const reloj = setTimeout(() => { if (!listo) mal(new Error('Los fonemas tardaron demasiado.')); }, 20000);
            createPiperPhonemize({
                print: d => { if (listo) return; listo = true; clearTimeout(reloj); try { ok(JSON.parse(d).phoneme_ids); } catch (e) { mal(e); } },
                printErr: () => {},
                wasmBinary: b.wasm,
                getPreloadedPackage: () => b.datos,
                locateFile: u => cfg.fonemas + u,
            }).then(m => m.callMain(['-l', idioma, '--input', JSON.stringify([{text: texto}]), '--espeak_data', '/espeak-ng-data']))
              .catch(e => { if (!listo) { listo = true; clearTimeout(reloj); mal(e); } });
        });
    }

    // Trozos de unas cuantas frases (el modelo lee mejor frases cortas).
    function trozos(texto, max = 260) {
        const frases = texto.match(/[^.!?;:]+[.!?;:]*\s*/g) || [texto];
        const out = [];
        let cur = '';
        for (const f of frases) {
            if ((cur + f).length > max && cur) { out.push(cur.trim()); cur = ''; }
            if (f.length > max) {
                const partes = f.split(/,\s*/);
                for (const p of partes) {
                    if ((cur + p).length > max && cur) { out.push(cur.trim()); cur = ''; }
                    cur += p + ', ';
                }
            } else cur += f;
        }
        if (cur.trim()) out.push(cur.trim().replace(/,\s*$/, '.'));
        return out.filter(x => /[\p{L}\p{N}]/u.test(x));
    }

    function wav(muestras, frecuencia) {
        const n = muestras.length, buf = new ArrayBuffer(44 + n * 2), d = new DataView(buf);
        const txt = (o, s) => { for (let i = 0; i < s.length; i++) d.setUint8(o + i, s.charCodeAt(i)); };
        txt(0, 'RIFF'); d.setUint32(4, 36 + n * 2, true); txt(8, 'WAVE'); txt(12, 'fmt ');
        d.setUint32(16, 16, true); d.setUint16(20, 1, true); d.setUint16(22, 1, true);
        d.setUint32(24, frecuencia, true); d.setUint32(28, frecuencia * 2, true); d.setUint16(32, 2, true); d.setUint16(34, 16, true);
        txt(36, 'data'); d.setUint32(40, n * 2, true);
        let pico = 0;
        for (let i = 0; i < n; i++) pico = Math.max(pico, Math.abs(muestras[i]));
        const g = pico > 0 ? Math.min(4, 0.92 / pico) : 1;       // volumen parejo entre escenas
        for (let i = 0; i < n; i++) d.setInt16(44 + i * 2, Math.max(-1, Math.min(1, muestras[i] * g)) * 32767, true);
        return new Blob([buf], {type: 'audio/wav'});
    }

    // texto → {blob (WAV), duracion (s)}. op: {voz, vel (0.7–1.4)}
    async function decir(texto, op) {
        op = op || {};
        const v = voz(op.voz), {b, config, sesion} = await preparar(v.id, op.avance);
        const partes = trozos(paraVoz(texto));
        if (!partes.length) throw new Error('No hay texto para leer.');
        const fr = config.audio.sample_rate, inf = config.inference || {};
        const vel = Math.max(0.7, Math.min(1.4, op.vel || 1));
        const pausa = new Float32Array(Math.round(fr * 0.28));
        const pcm = [];
        for (const parte of partes) {
            const ids = await fonemas(b, parte, (config.espeak || {}).voice || 'es');
            const feeds = {
                input: new ort.Tensor('int64', BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
                input_lengths: new ort.Tensor('int64', BigInt64Array.from([BigInt(ids.length)]), [1]),
                scales: new ort.Tensor('float32', Float32Array.from([inf.noise_scale ?? 0.667, (inf.length_scale ?? 1) / vel, inf.noise_w ?? 0.8]), [3]),
            };
            if (config.num_speakers > 1) feeds.sid = new ort.Tensor('int64', BigInt64Array.from([BigInt(v.sid || 0)]), [1]);
            const salida = await sesion.run(feeds);
            pcm.push(salida.output.data, pausa);
        }
        const total = pcm.reduce((a, x) => a + x.length, 0) - pausa.length;
        const todo = new Float32Array(total);
        let i = 0;
        for (const x of pcm) { if (i + x.length > total) { todo.set(x.subarray(0, total - i), i); break; } todo.set(x, i); i += x.length; }
        return {blob: wav(todo, fr), duracion: total / fr};
    }

    // --- Texto para leer en voz alta --------------------------------------------------------------------------
    // Normas por pares, como se dicen en Colombia: «Ley 1278» → «doce setenta y ocho»; las de tres cifras, completas.
    const UNI = ('cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciséis ' +
        'diecisiete dieciocho diecinueve veinte veintiuno veintidós veintitrés veinticuatro veinticinco veintiséis ' +
        'veintisiete veintiocho veintinueve').split(' ');
    const DEC = {3: 'treinta', 4: 'cuarenta', 5: 'cincuenta', 6: 'sesenta', 7: 'setenta', 8: 'ochenta', 9: 'noventa'};
    const dos = n => n < 30 ? UNI[n] : DEC[Math.floor(n / 10)] + (n % 10 ? ' y ' + UNI[n % 10] : '');
    const porPares = s => { const a = +s.slice(0, 2), b = +s.slice(2); return dos(a) + ' ' + (b === 0 ? 'cien' : b < 10 ? 'cero ' + UNI[b] : dos(b)); };
    const NORMA = /\b(Leyes|Ley|Decretos|Decreto|Resoluciones|Resolución|Acuerdo|Directiva|Circular|Estatuto)\s+(\d{4})\b((?:\s*(?:,|y|o)\s*\d{4}\b)*)/g;

    function paraVoz(t) {
        t = String(t || '').replace(/[\u00a0\u202f]/g, ' ').replace(/\s+/g, ' ').trim();
        t = t.replace(/(\d)\.(?=\d{3}\b)/g, '$1');                         // 1.500 → 1500
        t = t.replace(NORMA, (m, tipo, n, resto) => tipo + ' ' + porPares(n) + resto.replace(/\d{4}/g, porPares));
        t = t.replace(/\$\s?(\d[\d.,]*)/g, '$1 pesos');
        const cambios = [[/\barts\.\s?/gi, 'artículos '], [/\bart\.\s?/gi, 'artículo '], [/\bnum\.\s?/gi, 'numeral '],
            [/\bN\.?\s?°\s?/g, 'número '], [/(\d)\s?%/g, '$1 por ciento'], [/°/g, ' grados'], [/[«»“”"]/g, ''],
            [/…/g, '.'], [/\s*[()]\s*/g, ', '], [/\s?[–—]\s?/g, ', '], [/\s?\/\s?/g, ' o '], [/&/g, ' y '],
            [/\s?=\s?/g, ' igual a '], [/\s?\+\s?/g, ' más '], [/×/g, ' por '], [/÷/g, ' entre '], [/•/g, '. ']];
        for (const [a, b] of cambios) t = t.replace(a, b);
        return t.replace(/,\s*([,.;:?!])/g, '$1').replace(/\s+([,.;:?!])/g, '$1').replace(/\s{2,}/g, ' ').trim();
    }

    window.VozGratis = {VOCES, POR_ROL, preparar, decir, paraVoz, trozos, cfg};
})();
