// Voz del equipo: los personajes leen su texto con las voces instaladas en el computador o celular
// (como Balabolka). Suena solo al presentar; el navegador no deja grabarla dentro del video descargado.
(function () {
    'use strict';
    const TONOS = {normal: 1, grave: 0.75, aguda: 1.3, nino: 1.6};
    const hay = () => typeof window.speechSynthesis !== 'undefined' && typeof window.SpeechSynthesisUtterance !== 'undefined';

    function voces() {
        if (!hay()) return [];
        const todas = window.speechSynthesis.getVoices() || [];
        const es = todas.filter(v => /^es\b|^es[-_]/i.test(v.lang || ''));
        return es.length ? es : todas;
    }

    function escoger(nombre) {
        const lista = voces();
        if (nombre && nombre !== 'auto') {
            const v = lista.find(x => x.name === nombre);
            if (v) return v;
        }
        const puntaje = v => (/natural|online|neural/i.test(v.name) ? 4 : 0) + (/google/i.test(v.name) ? 2 : 0)
            + (/es[-_](CO|MX|US|419|AR)/i.test(v.lang) ? 1 : 0);
        return lista.slice().sort((a, b) => puntaje(b) - puntaje(a))[0] || null;
    }

    function callar() { if (hay()) window.speechSynthesis.cancel(); }

    // texto: lo que dice el personaje; op: {voz, tono, vel}
    function decir(texto, op) {
        op = op || {};
        texto = String(texto || '').replace(/\s+/g, ' ').trim();
        if (!hay() || !texto) return false;
        const u = new SpeechSynthesisUtterance(texto);
        const v = escoger(op.voz);
        if (v) { u.voice = v; u.lang = v.lang; } else u.lang = 'es-CO';
        u.pitch = TONOS[op.tono] || 1;
        u.rate = Math.max(0.5, Math.min(2, op.vel || 1));
        window.speechSynthesis.speak(u);
        return true;
    }

    if (hay()) { try { window.speechSynthesis.getVoices(); } catch (e) {} }
    window.VozEquipo = {voces, decir, callar, hay, TONOS};
})();
