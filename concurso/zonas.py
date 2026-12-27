"""Zonas de Colombia para las preguntas de contexto de «Mi camino al saber».

Cada departamento tiene una región principal. Algunos departamentos tienen territorio en dos regiones (por ejemplo,
Antioquia, Valle del Cauca, Cauca o Nariño); aquí se usa la región con la que más se identifican en la escuela.
La zona del colegio sale de los campos departamento y ciudad de su ficha; quien no tiene colegio la escoge.
"""
import re
import unicodedata

REGIONES = {
    'caribe': 'Región Caribe',
    'andina': 'Región Andina',
    'pacifica': 'Región Pacífica',
    'orinoquia': 'Región de la Orinoquía',
    'amazonia': 'Región de la Amazonía',
    'insular': 'Región Insular',
}

# código: (nombre, región)
DEPARTAMENTOS = {
    'amazonas': ('Amazonas', 'amazonia'),
    'antioquia': ('Antioquia', 'andina'),
    'arauca': ('Arauca', 'orinoquia'),
    'atlantico': ('Atlántico', 'caribe'),
    'bogota': ('Bogotá D. C.', 'andina'),
    'bolivar': ('Bolívar', 'caribe'),
    'boyaca': ('Boyacá', 'andina'),
    'caldas': ('Caldas', 'andina'),
    'caqueta': ('Caquetá', 'amazonia'),
    'casanare': ('Casanare', 'orinoquia'),
    'cauca': ('Cauca', 'pacifica'),
    'cesar': ('Cesar', 'caribe'),
    'choco': ('Chocó', 'pacifica'),
    'cordoba': ('Córdoba', 'caribe'),
    'cundinamarca': ('Cundinamarca', 'andina'),
    'guainia': ('Guainía', 'amazonia'),
    'guaviare': ('Guaviare', 'amazonia'),
    'huila': ('Huila', 'andina'),
    'la-guajira': ('La Guajira', 'caribe'),
    'magdalena': ('Magdalena', 'caribe'),
    'meta': ('Meta', 'orinoquia'),
    'narino': ('Nariño', 'pacifica'),
    'norte-de-santander': ('Norte de Santander', 'andina'),
    'putumayo': ('Putumayo', 'amazonia'),
    'quindio': ('Quindío', 'andina'),
    'risaralda': ('Risaralda', 'andina'),
    'san-andres': ('San Andrés, Providencia y Santa Catalina', 'insular'),
    'santander': ('Santander', 'andina'),
    'sucre': ('Sucre', 'caribe'),
    'tolima': ('Tolima', 'andina'),
    'valle-del-cauca': ('Valle del Cauca', 'pacifica'),
    'vaupes': ('Vaupés', 'amazonia'),
    'vichada': ('Vichada', 'orinoquia'),
}

# Formas en que se suele escribir el departamento (ya sin tildes y en minúscula).
_ALIAS = {
    'bogota d c': 'bogota', 'bogota dc': 'bogota', 'distrito capital': 'bogota', 'santa fe de bogota': 'bogota',
    'valle': 'valle-del-cauca', 'guajira': 'la-guajira', 'norte santander': 'norte-de-santander',
    'san andres y providencia': 'san-andres', 'archipielago de san andres': 'san-andres',
    'archipielago de san andres providencia y santa catalina': 'san-andres', 'san andres providencia y santa catalina': 'san-andres',
}


# Capitales: si la ficha del colegio solo tiene la ciudad, de ahí sale el departamento.
CAPITALES = {
    'leticia': 'amazonas', 'medellin': 'antioquia', 'arauca': 'arauca', 'barranquilla': 'atlantico', 'bogota': 'bogota',
    'cartagena': 'bolivar', 'cartagena-de-indias': 'bolivar', 'tunja': 'boyaca', 'manizales': 'caldas', 'florencia': 'caqueta',
    'yopal': 'casanare', 'popayan': 'cauca', 'valledupar': 'cesar', 'quibdo': 'choco', 'monteria': 'cordoba',
    'inirida': 'guainia', 'puerto-inirida': 'guainia', 'san-jose-del-guaviare': 'guaviare', 'neiva': 'huila',
    'riohacha': 'la-guajira', 'santa-marta': 'magdalena', 'villavicencio': 'meta', 'pasto': 'narino',
    'san-juan-de-pasto': 'narino', 'cucuta': 'norte-de-santander', 'san-jose-de-cucuta': 'norte-de-santander',
    'mocoa': 'putumayo', 'armenia': 'quindio', 'pereira': 'risaralda', 'san-andres': 'san-andres',
    'bucaramanga': 'santander', 'sincelejo': 'sucre', 'ibague': 'tolima', 'cali': 'valle-del-cauca',
    'santiago-de-cali': 'valle-del-cauca', 'mitu': 'vaupes', 'puerto-carreno': 'vichada',
}


def departamento_de_ciudad(texto):
    s = slug(texto)
    s = re.sub(r'-d-?c$', '', s)
    return CAPITALES.get(s, '')


def slug(texto):
    t = unicodedata.normalize('NFKD', str(texto or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-')


def departamento_de(texto):
    """Código del departamento escrito a mano en la ficha del colegio ('' si no se reconoce)."""
    s = slug(texto)
    if not s:
        return ''
    s = re.sub(r'^(departamento-del?-|depto-de-|dpto-de-)', '', s)
    if s in DEPARTAMENTOS:
        return s
    plano = s.replace('-', ' ')
    if plano in _ALIAS:
        return _ALIAS[plano]
    for clave in DEPARTAMENTOS:
        if plano.startswith(clave.replace('-', ' ')):
            return clave
    return ''


def describir(dep, municipio=''):
    if dep not in DEPARTAMENTOS:
        return 'Colombia'
    nombre, region = DEPARTAMENTOS[dep]
    partes = [REGIONES[region], nombre]
    if municipio and dep != 'bogota':
        partes.append(municipio)
    return ' · '.join(partes)
