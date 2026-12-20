"""Narración premium de las presentaciones con ElevenLabs.

La clave va en la variable de entorno ELEVENLABS_API_KEY (DigitalOcean → la app → Settings → Environment
Variables, marcada como secreta). Sin clave, la plataforma solo ofrece la voz gratis del navegador.

Quién puede usarla: los superusuarios (sin cupo) y las cuentas con «Voz premium» activa en /super-admin/
(con cupo de caracteres por mes).

Voces: una por papel (narradora, narrador, profesora, profesor). Se pueden cambiar con la variable
ELEVENLABS_VOCES en formato JSON, por ejemplo {"narradora": ["Ninoska", "zl1Ut8dvwcVSuQSB9XkG"]}.
ELEVENLABS_VOCES_EXTRA ("Nombre:voice_id,Nombre2:voice_id2") agrega voces solo para los superusuarios (por
ejemplo, una voz clonada propia, que no debe quedar al alcance de otros docentes).
"""
import json
import logging
import os

import requests
from django.db import transaction
from django.utils import timezone

from .models import VozPremium
from .voz_texto import para_voz

log = logging.getLogger(__name__)

API = 'https://api.elevenlabs.io/v1/text-to-speech/{voz}?output_format=mp3_44100_64'
KBPS = 64
MAX_TEXTO = 3000
ROLES = ('narradora', 'narrador', 'profesora', 'profesor')
VOCES = {
    'narradora': ('Ninoska', 'zl1Ut8dvwcVSuQSB9XkG'),
    'narrador': ('David', 'dQ0C8BEdKF2odmELvNee'),
    'profesora': ('Paula (Bogotá)', 'UNIruiz09F4kWYjRpOvy'),
    'profesor': ('Arturo', 'jUzQhbFtXaz1IwDyMfJr'),
}


class ErrorVoz(Exception):
    pass


def clave():
    return os.environ.get('ELEVENLABS_API_KEY', '').strip()


def modelo():
    return os.environ.get('ELEVENLABS_MODELO', '').strip() or 'eleven_multilingual_v2'


def mes_actual():
    return timezone.localdate().strftime('%Y-%m')


def voces(usuario):
    """{clave: (nombre, voice_id)}: los cuatro papeles y, para los superusuarios, las voces extra."""
    lista = dict(VOCES)
    try:
        propias = json.loads(os.environ.get('ELEVENLABS_VOCES', '') or '{}')
        for rol, par in (propias.items() if isinstance(propias, dict) else []):
            if rol in ROLES and isinstance(par, (list, tuple)) and len(par) == 2:
                lista[rol] = (str(par[0])[:40], str(par[1])[:40])
    except ValueError:
        log.warning('ELEVENLABS_VOCES no es JSON válido')
    if usuario.is_superuser:
        for k, par in enumerate(os.environ.get('ELEVENLABS_VOCES_EXTRA', '').split(',')):
            nombre, _, vid = par.partition(':')
            if nombre.strip() and vid.strip():
                lista[f'extra{k}'] = (nombre.strip()[:40], vid.strip()[:40])
    return lista


def estado(usuario):
    """Lo que el editor necesita saber: si puede narrar con ElevenLabs, cuánto le queda y con qué voces."""
    if not clave():
        return {'activo': False}
    if usuario.is_superuser:
        quedan = None
    else:
        vp = VozPremium.objects.filter(usuario=usuario, activo=True).first()
        if vp is None:
            return {'activo': False}
        quedan = vp.quedan(mes_actual())
    return {'activo': True, 'quedan': quedan,
            'voces': [{'id': k, 'nombre': n} for k, (n, _) in voces(usuario).items()]}


def _cobrar(usuario, n):
    """Descuenta n caracteres del cupo del mes; ErrorVoz si no alcanza."""
    if usuario.is_superuser:
        return None
    mes = mes_actual()
    with transaction.atomic():
        vp = VozPremium.objects.select_for_update().filter(usuario=usuario, activo=True).first()
        if vp is None:
            raise ErrorVoz('Su cuenta no tiene voz premium.')
        if vp.mes != mes:
            vp.mes, vp.usados = mes, 0
        if vp.usados + n > vp.caracteres_mes:
            raise ErrorVoz(f'No alcanza el cupo de este mes: le quedan {vp.quedan(mes)} caracteres y este texto tiene {n}.')
        vp.usados += n
        vp.save(update_fields=['mes', 'usados'])
        return vp.quedan(mes)


def _devolver(usuario, n):
    if usuario.is_superuser:
        return
    with transaction.atomic():
        vp = VozPremium.objects.select_for_update().filter(usuario=usuario).first()
        if vp and vp.mes == mes_actual():
            vp.usados = max(0, vp.usados - n)
            vp.save(update_fields=['usados'])


def narrar(usuario, texto, voz):
    """Texto → (mp3 en bytes, duración en segundos, caracteres que quedan o None)."""
    if not clave():
        raise ErrorVoz('La voz premium no está configurada en la plataforma.')
    texto = para_voz(texto)[:MAX_TEXTO]
    if not texto:
        raise ErrorVoz('No hay texto para leer.')
    lista = voces(usuario)
    if voz not in lista:
        raise ErrorVoz('Esa voz no está disponible.')
    n = len(texto)
    quedan = _cobrar(usuario, n)
    try:
        r = requests.post(API.format(voz=lista[voz][1]), timeout=90, headers={
            'xi-api-key': clave(), 'accept': 'audio/mpeg', 'content-type': 'application/json',
        }, json={'text': texto, 'model_id': modelo(),
                 'voice_settings': {'stability': 0.5, 'similarity_boost': 0.75, 'style': 0.0, 'use_speaker_boost': True}})
    except requests.RequestException as e:
        _devolver(usuario, n)
        log.warning('ElevenLabs no respondió: %s', e)
        raise ErrorVoz('ElevenLabs no respondió. Intente de nuevo en un momento.')
    if r.status_code != 200 or not r.content:
        _devolver(usuario, n)
        detalle = ''
        try:
            detalle = (r.json().get('detail') or {})
            detalle = detalle.get('message', '') if isinstance(detalle, dict) else str(detalle)
        except ValueError:
            pass
        log.warning('ElevenLabs %s: %s', r.status_code, detalle[:300])
        if r.status_code in (401, 403):
            raise ErrorVoz('La clave de ElevenLabs no es válida o no tiene permiso de voz.')
        if r.status_code == 404 or 'voice' in detalle.lower():
            raise ErrorVoz('ElevenLabs no encontró esa voz. Agréguela a «My Voices» en ElevenLabs o cambie la voz.')
        if r.status_code == 429 or 'quota' in detalle.lower():
            raise ErrorVoz('Se acabaron los créditos de ElevenLabs de la plataforma o hay demasiadas solicitudes.')
        raise ErrorVoz('ElevenLabs no pudo leer este texto.')
    duracion = round(len(r.content) * 8 / (KBPS * 1000), 2)
    return r.content, duracion, quedan
