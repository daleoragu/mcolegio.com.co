// Voz gratis: voces neuronales Piper (licencias libres) que corren en el navegador del docente, sin servidor y sin
// costo. La primera vez se descarga la voz (unos 65 MB) y queda guardada en el navegador. El audio que sale queda
// como voz de la escena: suena en el video descargado y la escena dura lo que dura la voz.
//
// Voces (tarjetas de cada modelo): ald (Unlicense), claude (Apache-2.0), davefx (CC0), sharvard (CC BY 3.0:
// «Sharvard corpus», Universidad de Edimburgo) y daniela (CC BY-SA 4.0: corpus de español argentino, OpenSLR 61). Fonemas: piper-phonemize (espeak-ng). Motor: ONNX Runtime Web.
(function () {
    'use strict';
    const cfg = Object.assign({
        ort: 'https://cdnjs.cloudflare.com/ajax/libs/onnxruntime-web/1.18.0/',
        fonemas: 'https://cdn.jsdelivr.net/npm/@diffusionstudio/piper-wasm@1.0.0/build/',
        modelos: 'https://huggingface.co/rhasspy/piper-voices/resolve/main/',
    }, window.VOZ_GRATIS_CFG || {});

    // Las voces base: modelos que se descargan una sola vez.
    const BASES = {
        claude: {ruta: 'es/es_MX/claude/high/es_MX-claude-high'},
        ald: {ruta: 'es/es_MX/ald/medium/es_MX-ald-medium'},
        'sharvard-f': {ruta: 'es/es_ES/sharvard/medium/es_ES-sharvard-medium', sid: 1},
        'sharvard-m': {ruta: 'es/es_ES/sharvard/medium/es_ES-sharvard-medium', sid: 0},
        davefx: {ruta: 'es/es_ES/davefx/medium/es_ES-davefx-medium'},
        daniela: {ruta: 'es/es_AR/daniela/high/es_AR-daniela-high'},
    };
    // Paquetes de voces: cada voz parte de una base y le cambia el tono (1 = igual; más = más aguda, como la de un
    // niño; menos = más grave), el ritmo y, si se quiere, un efecto. Todo se hace en el navegador, sin costo.
    const PAQUETES = [['narracion', 'Narración'], ['colegio', 'Colegio'], ['ninos', 'Niños y jóvenes'], ['familia', 'Familia y abuelos'], ['fantasia', 'Fantasía y efectos']];
    const V = (id, paquete, nombre, genero, base, tono, vel, efecto) => ({id, paquete, nombre, genero, base, tono: tono || 1, vel: vel || 1, efecto: efecto || ''});
    const VOCES = [
        V('claude', 'narracion', 'Mujer · México', 'mujer', 'claude'),
        V('ald', 'narracion', 'Hombre · México', 'hombre', 'ald'),
        V('sharvard-f', 'narracion', 'Mujer · España', 'mujer', 'sharvard-f'),
        V('sharvard-m', 'narracion', 'Hombre grave · España', 'hombre', 'sharvard-m'),
        V('davefx', 'narracion', 'Hombre · España', 'hombre', 'davefx'),
        V('daniela', 'narracion', 'Mujer · Argentina', 'mujer', 'daniela'),
        V('locutor', 'narracion', 'Locutor profundo', 'hombre', 'davefx', 0.9, 0.96),
        V('locutora', 'narracion', 'Locutora serena', 'mujer', 'claude', 0.93, 0.94),
        V('maestra', 'colegio', 'Maestra alegre', 'mujer', 'claude', 1.06, 1.03),
        V('maestro', 'colegio', 'Maestro tranquilo', 'hombre', 'ald', 0.95, 0.96),
        V('rectora', 'colegio', 'Rectora firme', 'mujer', 'sharvard-f', 0.93, 0.98),
        V('rector', 'colegio', 'Rector formal', 'hombre', 'davefx', 0.94, 0.95),
        V('orientadora', 'colegio', 'Orientadora cálida', 'mujer', 'daniela', 0.97, 0.94),
        V('nina', 'ninos', 'Niña', 'mujer', 'claude', 1.34, 1.06),
        V('nino', 'ninos', 'Niño', 'hombre', 'sharvard-f', 1.27, 1.06),
        V('pequena', 'ninos', 'Niña pequeña', 'mujer', 'claude', 1.48, 0.98),
        V('pequeno', 'ninos', 'Niño pequeño', 'hombre', 'sharvard-f', 1.4, 0.98),
        V('joven-f', 'ninos', 'Estudiante (ella)', 'mujer', 'claude', 1.13, 1.08),
        V('joven-m', 'ninos', 'Estudiante (él)', 'hombre', 'ald', 1.09, 1.08),
        V('mama', 'familia', 'Mamá', 'mujer', 'sharvard-f', 1.02, 1),
        V('papa', 'familia', 'Papá', 'hombre', 'davefx', 1.03, 1),
        V('abuela', 'familia', 'Abuela', 'mujer', 'sharvard-f', 0.88, 0.86),
        V('abuelo', 'familia', 'Abuelo', 'hombre', 'sharvard-m', 0.9, 0.84),
        V('campesino', 'familia', 'Campesino', 'hombre', 'ald', 0.9, 0.92),
        V('robot', 'fantasia', 'Robot', '', 'ald', 1, 0.96, 'robot'),
        V('marciano', 'fantasia', 'Extraterrestre', '', 'claude', 1.25, 1, 'marciano'),
        V('duende', 'fantasia', 'Duende', '', 'ald', 1.6, 1.08),
        V('gigante', 'fantasia', 'Gigante', '', 'sharvard-m', 0.74, 0.88),
        V('sabio', 'fantasia', 'Búho sabio', '', 'sharvard-m', 0.96, 0.88, 'cueva'),
        V('loro', 'fantasia', 'Guacamaya', '', 'claude', 1.5, 1.15),
        V('megafono', 'fantasia', 'Megáfono', '', 'ald', 1, 1, 'megafono'),
        V('radio', 'fantasia', 'Radio antigua', '', 'davefx', 1, 1, 'radio'),
        V('cueva', 'fantasia', 'Eco de cueva', '', 'sharvard-m', 1, 0.95, 'cueva'),
    ];
    const EFECTOS = [['', 'Ninguno'], ['robot', 'Robot'], ['marciano', 'Extraterrestre'], ['megafono', 'Megáfono'], ['radio', 'Radio antigua'], ['cueva', 'Eco de cueva']];
    // La voz de cada papel, si el docente no elige otra.
    const POR_ROL = {narradora: 'claude', narrador: 'ald', profesora: 'sharvard-f', profesor: 'davefx'};
    // La voz que le va a cada personaje, si no se escoge otra (empieza por…).
    const POR_PERSONAJE = [['docente-mujer', 'maestra'], ['docente-hombre', 'maestro'], ['docente-matematicas', 'davefx'], ['docente-rural', 'maestra'],
        ['rectora', 'rectora'], ['rector', 'rector'], ['coordinadora', 'rectora'], ['coordinador', 'ald'], ['orientadora', 'orientadora'], ['secretaria', 'sharvard-f'],
        ['nina-preescolar', 'pequena'], ['nino-preescolar', 'pequeno'], ['nina', 'nina'], ['nino', 'nino'], ['adolescente-mujer', 'joven-f'], ['adolescente-hombre', 'joven-m'],
        ['estudiante-mujer', 'joven-f'], ['estudiante-hombre', 'joven-m'], ['estudiante-silla', 'joven-m'], ['personera', 'joven-f'], ['deportista', 'joven-m'],
        ['abuela', 'abuela'], ['abuelo', 'abuelo'], ['campesino', 'campesino'], ['padre', 'papa'], ['madre', 'mama'], ['medica', 'sharvard-f'], ['cientifica', 'claude'],
        ['buho', 'sabio'], ['gata', 'nina'], ['perro', 'duende'], ['guacamaya', 'loro'], ['robot', 'robot']];
    const paraPersonaje = p => (POR_PERSONAJE.find(([k]) => String(p || '').startsWith(k)) || [0, 'claude'])[1];

    // Las voces que creó el docente («Mis voces»): las pone el editor con VozGratis.propias([...]).
    let mias = [];
    const voz = id => VOCES.concat(mias).find(v => v.id === id) || VOCES[0];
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
        const v = BASES[(typeof id === 'object' ? id : voz(id)).base] || BASES.claude, clave = v.ruta;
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

    // --- Tono y efectos ------------------------------------------------------------------------------------------
    // Cambia el tono leyendo las muestras más rápido o más despacio (el modelo ya habló a la velocidad contraria, así
    // la duración queda igual). Antes de subir el tono se quitan los agudos que no caben, para que no silbe.
    function cambiarTono(x, k) {
        if (Math.abs(k - 1) < 0.01) return x;
        if (k > 1) {
            const n = 24, h = new Float32Array(2 * n + 1), fc = 0.47 / k;
            let suma = 0;
            for (let i = -n; i <= n; i++) { const s = i === 0 ? 2 * fc : Math.sin(2 * Math.PI * fc * i) / (Math.PI * i); h[i + n] = s * (0.54 + 0.46 * Math.cos(Math.PI * i / n)); suma += h[i + n]; }
            const y = new Float32Array(x.length);
            for (let i = 0; i < x.length; i++) { let s = 0; for (let j = -n; j <= n; j++) { const q = i + j; if (q >= 0 && q < x.length) s += x[q] * h[j + n]; } y[i] = s / suma; }
            x = y;
        }
        const out = new Float32Array(Math.floor(x.length / k));
        for (let i = 0; i < out.length; i++) {
            const p = i * k, a = Math.floor(p), f = p - a, y0 = x[a - 1] || 0, y1 = x[a] || 0, y2 = x[a + 1] || 0, y3 = x[a + 2] || 0;
            out[i] = y1 + 0.5 * f * (y2 - y0 + f * (2 * y0 - 5 * y1 + 4 * y2 - y3 + f * (3 * (y1 - y2) + y3 - y0)));
        }
        return out;
    }
    // Filtro sencillo de banda: deja pasar entre «a» y «b» hercios (como un parlante pequeño).
    function banda(x, fr, a, b) {
        const ka = Math.exp(-2 * Math.PI * a / fr), kb = Math.exp(-2 * Math.PI * b / fr), y = new Float32Array(x.length);
        for (let v = 0; v < 2; v++) {
            let bajo = 0, lp = 0;
            const de = v ? y.slice() : x;
            for (let i = 0; i < x.length; i++) { bajo = ka * bajo + (1 - ka) * de[i]; const q = de[i] - bajo; lp = kb * lp + (1 - kb) * q; y[i] = lp; }
        }
        return y;
    }
    function conEfecto(x, fr, efecto) {
        const TAU = 2 * Math.PI;
        if (efecto === 'robot') {
            const d = Math.round(fr * 0.011), y = new Float32Array(x.length);
            for (let i = 0; i < x.length; i++) { const m = x[i] * (0.35 + 0.65 * Math.sign(Math.sin(TAU * 62 * i / fr))); y[i] = m * 0.75 + (i >= d ? y[i - d] * 0.55 : 0); }
            return y;
        }
        if (efecto === 'marciano') {
            const y = new Float32Array(x.length);
            for (let i = 0; i < x.length; i++) { const p = i - fr * 0.004 * (1 + Math.sin(TAU * 6.5 * i / fr)), a = Math.max(0, Math.floor(p)), f = p - a; const v = (x[a] || 0) * (1 - f) + (x[a + 1] || 0) * f; y[i] = v * (0.55 + 0.45 * Math.sin(TAU * 150 * i / fr)); }
            return y;
        }
        if (efecto === 'radio' || efecto === 'megafono') {
            const meg = efecto === 'megafono', y = banda(x, fr, meg ? 500 : 380, meg ? 3200 : 2600);
            let pico = 0; for (let i = 0; i < y.length; i++) pico = Math.max(pico, Math.abs(y[i]));
            const g = (meg ? 4.5 : 2.6) / (pico || 1);
            for (let i = 0; i < y.length; i++) y[i] = Math.tanh(y[i] * g) * 0.8 + (meg ? 0 : (Math.random() - 0.5) * 0.012);
            return meg ? eco(y, fr, [[0.09, 0.28]]) : y;
        }
        if (efecto === 'cueva') return eco(x, fr, [[0.13, 0.38], [0.29, 0.24], [0.47, 0.14], [0.68, 0.08]]);
        return x;
    }
    function eco(x, fr, golpes) {
        const cola = Math.round(fr * Math.max(...golpes.map(g => g[0]))), y = new Float32Array(x.length + cola);
        y.set(x);
        golpes.forEach(([s, g]) => { const d = Math.round(s * fr); for (let i = 0; i < x.length; i++) y[i + d] += x[i] * g; });
        return y;
    }

    // texto → {blob (WAV), duracion (s)}. op: {voz (id o {base, tono, vel, efecto}), vel (0.7–1.4)}
    async function decir(texto, op) {
        op = op || {};
        const v = typeof op.voz === 'object' && op.voz ? op.voz : voz(op.voz), {b, config, sesion} = await preparar(v, op.avance);
        const partes = trozos(paraVoz(texto));
        if (!partes.length) throw new Error('No hay texto para leer.');
        const fr = config.audio.sample_rate, inf = config.inference || {};
        const tono = Math.max(0.6, Math.min(1.8, +v.tono || 1)), vel = Math.max(0.6, Math.min(1.6, (op.vel || 1) * (+v.vel || 1)));
        const pausa = new Float32Array(Math.round(fr * 0.28));
        const pcm = [];
        for (const parte of partes) {
            const ids = await fonemas(b, parte, (config.espeak || {}).voice || 'es');
            const feeds = {
                input: new ort.Tensor('int64', BigInt64Array.from(ids.map(BigInt)), [1, ids.length]),
                input_lengths: new ort.Tensor('int64', BigInt64Array.from([BigInt(ids.length)]), [1]),
                scales: new ort.Tensor('float32', Float32Array.from([inf.noise_scale ?? 0.667, (inf.length_scale ?? 1) * tono / vel, inf.noise_w ?? 0.8]), [3]),
            };
            if (config.num_speakers > 1) feeds.sid = new ort.Tensor('int64', BigInt64Array.from([BigInt((BASES[v.base] || {}).sid || 0)]), [1]);
            const salida = await sesion.run(feeds);
            pcm.push(cambiarTono(salida.output.data, tono), pausa);
        }
        const total = pcm.reduce((a, x) => a + x.length, 0) - pausa.length;
        let todo = new Float32Array(total);
        let i = 0;
        for (const x of pcm) { if (i + x.length > total) { todo.set(x.subarray(0, total - i), i); break; } todo.set(x, i); i += x.length; }
        todo = conEfecto(todo, fr, v.efecto);
        return {blob: wav(todo, fr), duracion: todo.length / fr};
    }

    // --- Efectos de sonido -----------------------------------------------------------------------------------------
    // Hechos aquí mismo con ondas (no se descarga nada): quedan como un audio corto de la presentación.
    const SONIDOS = [['pop', 'Pop'], ['aparece', 'Destello'], ['barrido', 'Barrido'], ['campana', 'Campana'], ['acierto', 'Acierto'], ['error', 'Error'], ['tambor', 'Redoble'],
        ['salto', 'Salto'], ['tictac', 'Tic-tac'], ['aplausos', 'Aplausos'], ['timbre', 'Timbre del colegio'], ['suspenso', 'Suspenso']];
    function sonido(clave) {
        const fr = 22050, TAU = 2 * Math.PI, hacer = (s, f) => { const y = new Float32Array(Math.round(s * fr)); for (let i = 0; i < y.length; i++) y[i] = f(i / fr, i); return y; };
        const nota = (t, f, a, d) => t < a ? 0 : Math.sin(TAU * f * (t - a)) * Math.exp(-(t - a) / d);
        const campana = (t, f, a, d) => nota(t, f, a, d) + 0.5 * nota(t, f * 2.76, a, d * 0.5) + 0.25 * nota(t, f * 5.4, a, d * 0.25);
        let fase = 0, filtro = 0;
        const barre = (t, f) => { fase += f / fr; return Math.sin(TAU * fase); };
        const ruido = k => { filtro += (Math.random() * 2 - 1 - filtro) * k; return filtro; };
        const y = {
            pop: () => hacer(0.16, t => barre(t, 380 + 2600 * t) * Math.exp(-t * 26)),
            aparece: () => hacer(0.9, t => [1319, 1568, 2093, 2637].reduce((s, f, k) => s + nota(t, f, k * 0.07, 0.22), 0) * 0.5),
            barrido: () => hacer(0.55, t => ruido(0.05 + 0.5 * Math.sin(Math.PI * t / 0.55)) * Math.sin(Math.PI * t / 0.55) * 1.4),
            campana: () => hacer(1.6, t => campana(t, 880, 0, 0.5)),
            acierto: () => hacer(0.9, t => nota(t, 784, 0, 0.16) + nota(t, 1047, 0.13, 0.16) + nota(t, 1568, 0.26, 0.3)),
            error: () => hacer(0.7, t => (Math.sign(Math.sin(TAU * (t < 0.28 ? 196 : 147) * t)) * 0.5) * (t < 0.24 || (t > 0.28 && t < 0.66) ? 1 : 0)),
            tambor: () => hacer(1.7, t => { const g = 1.35, n = 14 + 18 * t, u = (t * n) % 1; return t < g ? ruido(0.5) * Math.exp(-u * 5) * (0.35 + 0.65 * t / g) : (ruido(0.7) + Math.sin(TAU * 90 * t)) * Math.exp(-(t - g) * 9) * 1.3; }),
            salto: () => hacer(0.38, t => barre(t, 260 + 900 * t / 0.38) * Math.sin(Math.PI * t / 0.38)),
            tictac: () => hacer(2, t => { const u = t % 0.5, alto = Math.floor(t / 0.5) % 2; return Math.sin(TAU * (alto ? 1500 : 2100) * u) * Math.exp(-u * 90); }),
            aplausos: () => hacer(2.6, (t, i) => { if (i % 40 === 0 && Math.random() < 0.6) fase = 1; fase *= 0.985; return ruido(0.55) * (0.35 + fase) * Math.min(1, t * 4) * Math.min(1, (2.6 - t) * 1.4); }),
            timbre: () => hacer(1.9, t => (Math.sin(TAU * 1240 * t) + Math.sin(TAU * 1870 * t) * 0.7) * (0.5 + 0.5 * Math.sign(Math.sin(TAU * 21 * t))) * Math.min(1, (1.9 - t) * 4) * 0.6),
            suspenso: () => hacer(2.4, t => (Math.sin(TAU * 73 * t) + Math.sin(TAU * 110 * t + Math.sin(TAU * 5 * t) * 1.5) * 0.7 + Math.sin(TAU * 155 * t) * 0.4) * Math.min(1, t * 0.9) * Math.min(1, (2.4 - t) * 3)),
        }[clave];
        if (!y) return null;
        const m = y();
        return {blob: wav(m, fr), duracion: m.length / fr};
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

    window.VozGratis = {VOCES, PAQUETES, BASES, EFECTOS, SONIDOS, POR_ROL, paraPersonaje, voz, propias: l => { mias = l || []; }, mias: () => mias, preparar, decir, sonido, paraVoz, trozos, cfg};
})();
