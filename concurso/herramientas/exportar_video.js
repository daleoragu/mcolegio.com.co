// Exporta un video de pizarra del concurso a MP4 (para subirlo a YouTube) dibujando cuadro por cuadro con el mismo
// motor de la plataforma, y escribe junto al video las líneas de «Preguntas del video» con su minuto exacto.
//
//   python manage.py videos_concurso --json /tmp/videos
//   node concurso/herramientas/exportar_video.js /tmp/videos/pedagogica-evaluacion.json salida.mp4 [--fps 30] [--ancho 1920] [--voces carpeta]
//
// Junto al MP4 deja: .srt (subtítulos), .preguntas.txt (minuto de cada pregunta) y .capitulos.txt (para la descripción).
// --voces: carpeta con un audio por escena (00.mp3, 01.mp3, …); cada escena espera a que termine su audio.
// Necesita Playwright (con Chromium) y ffmpeg.
const {chromium} = require('playwright');
const {spawn, execFileSync} = require('child_process');
const fs = require('fs'), path = require('path');

function opcion(nombre, defecto) {
    const i = process.argv.indexOf('--' + nombre);
    return i > 0 ? process.argv[i + 1] : defecto;
}
const fmt = s => `${Math.floor(s / 60)}:${String(Math.floor(s % 60)).padStart(2, '0')}`;
const srt = s => { const ms = Math.round(s * 1000); return new Date(ms).toISOString().slice(11, 23).replace('.', ','); };
// La narración en trozos de subtítulo (igual que el reproductor de la plataforma).
function trozos(t) {
    const frases = (String(t || '').match(/[^.!?…]+[.!?…]*["»”)]?\s*/g) || []).map(x => x.trim()).filter(Boolean);
    const partes = frases.flatMap(f => {
        if (f.length <= 90) return [f];
        const salida = []; let actual = '';
        f.replace(/([,;:])\s+/g, '$1\u0001').split('\u0001').forEach(parte => {
            if (actual && (actual + ' ' + parte).length > 90) { salida.push(actual); actual = parte; }
            else actual = actual ? actual + ' ' + parte : parte;
        });
        if (actual) salida.push(actual);
        return salida;
    });
    // Un trozo muy corto («Hola.») dura un instante en pantalla: se une al siguiente.
    const unidos = [];
    partes.forEach(p => {
        const ant = unidos[unidos.length - 1];
        if (ant !== undefined && ant.length < 25 && (ant + ' ' + p).length <= 110) unidos[unidos.length - 1] = ant + ' ' + p;
        else unidos.push(p);
    });
    return unidos;
}
const limpio = t => String(t).replace(/\|/g, '/').replace(/\s+/g, ' ').trim();

(async () => {
    const [entrada, salida] = process.argv.slice(2).filter(x => !x.startsWith('--') && !/^\d+$/.test(x));
    if (!entrada || !salida) { console.log('Uso: node exportar_video.js video.json salida.mp4 [--fps 30] [--ancho 1920] [--voces carpeta]'); process.exit(1); }
    const fps = +opcion('fps', 30), ancho = +opcion('ancho', 1920), dirVoces = opcion('voces', '');
    const datos = JSON.parse(fs.readFileSync(entrada, 'utf8'));
    const voces = {}, archivos = {};
    if (dirVoces) {
        datos.pizarra.escenas.forEach((s, k) => {
            const f = path.join(dirVoces, String(k).padStart(2, '0') + '.mp3');
            if (!fs.existsSync(f)) return;
            voces[k] = +execFileSync('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).toString().trim();
            archivos[k] = f;
        });
    }
    const navegador = await chromium.launch({args: ['--allow-file-access-from-files']});
    const p = await navegador.newPage({viewport: {width: 640, height: 360}});
    const errores = [];
    p.on('pageerror', e => errores.push(String(e)));
    await p.goto('file://' + path.join(__dirname, 'exportar.html'));
    const info = await p.evaluate(([d, a, v]) => window.preparar(d, a, v), [datos, ancho, voces]);
    const total = Math.ceil(info.duracion * fps);
    console.log(`${datos.titulo}: ${fmt(info.duracion)} · ${total} cuadros a ${fps} fps`);

    const soloVideo = Object.keys(archivos).length ? salida.replace(/\.mp4$/, '') + '.sin-voz.mp4' : salida;
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-i', '-',
        '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-preset', 'medium', '-crf', '20', '-movflags', '+faststart', soloVideo],
        {stdio: ['pipe', 'inherit', 'inherit']});
    const escribir = b => new Promise(ok => (ff.stdin.write(b) ? ok() : ff.stdin.once('drain', ok)));
    const LOTE = 15, inicio = Date.now();
    for (let n = 0; n < total; n += LOTE) {
        const ts = [];
        for (let k = n; k < Math.min(total, n + LOTE); k++) ts.push(k / fps);
        const lote = await p.evaluate(([t, q]) => window.cuadros(t, q), [ts, 0.92]);
        for (const b64 of lote) await escribir(Buffer.from(b64, 'base64'));
        if (n % (fps * 20) < LOTE) process.stdout.write(`\r  ${fmt(n / fps)} / ${fmt(info.duracion)}  (${Math.round((Date.now() - inicio) / 1000)} s)`);
    }
    ff.stdin.end();
    await new Promise(ok => ff.on('close', ok));
    await navegador.close();
    process.stdout.write('\n');

    // Con voces: cada audio entra cuando la cámara llega a su escena.
    if (soloVideo !== salida) {
        const ks = Object.keys(archivos).map(Number);
        const args = ['-y', '-loglevel', 'error', '-i', soloVideo];
        ks.forEach(k => args.push('-i', archivos[k]));
        const filtros = ks.map((k, j) => `[${j + 1}:a]adelay=${Math.round(info.anims[k] * 1000)}:all=1[a${j}]`);
        filtros.push(`${ks.map((k, j) => `[a${j}]`).join('')}amix=inputs=${ks.length}:normalize=0[voz]`);
        args.push('-filter_complex', filtros.join(';'), '-map', '0:v', '-map', '[voz]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', salida);
        execFileSync('ffmpeg', args);
        fs.unlinkSync(soloVideo);
    }

    // Subtítulos (.srt) con la narración: YouTube los acepta en «Subtítulos» al subir el video.
    const subs = [];
    (datos.narracion || []).forEach((texto, k) => {
        const lista = trozos(texto);
        if (!lista.length || (datos.sin_sub || []).includes(k)) return;
        const largo = lista.reduce((n, x) => n + x.length, 0);
        const dura = voces[k] || largo / 14.5;
        let t = info.anims[k];
        lista.forEach(x => {
            const d = dura * x.length / largo;
            subs.push(`${subs.length + 1}\n${srt(t)} --> ${srt(t + d)}\n${x}\n`);
            t += d;
        });
    });
    fs.writeFileSync(salida.replace(/\.mp4$/, '') + '.srt', subs.join('\n'));

    // Las preguntas con su minuto, listas para pegar en la guía (campo «Preguntas del video»).
    const lineas = datos.preguntas.map((q, i) => [fmt(info.preguntas[i]), limpio(q.e), ...q.o.map(limpio), 'ABCD'[q.k], limpio(q.ex)].join(' | '));
    fs.writeFileSync(salida.replace(/\.mp4$/, '') + '.preguntas.txt', lineas.join('\n') + '\n');
    // Capítulos para la descripción de YouTube: el primero en 0:00, al menos tres y cada uno de 10 s o más.
    const capitulos = [];
    datos.pizarra.escenas.forEach((s, k) => {
        const t = k ? info.anims[k] : 0, titulo = limpio(s.titulo || `Parte ${k + 1}`);
        const ant = capitulos[capitulos.length - 1];
        if (ant && t - ant.t < 10) return;
        capitulos.push({t, titulo});
    });
    while (capitulos.length > 1 && info.duracion - capitulos[capitulos.length - 1].t < 10) capitulos.pop();
    const desc = [datos.titulo || '', '', ...(capitulos.length >= 3 ? capitulos.map(c => `${fmt(c.t)} ${c.titulo}`) : [])];
    fs.writeFileSync(salida.replace(/\.mp4$/, '') + '.capitulos.txt', desc.join('\n').trim() + '\n');
    console.log(`Listo: ${salida}`);
    console.log(lineas.join('\n'));
    if (errores.length) console.log('Errores de la página:', errores.join(' | '));
})();
