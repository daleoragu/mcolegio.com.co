"""Bancos ampliados de Mi camino al saber (30 preguntas por competencia, 10 por temática, con pistas y gráficas).

Cada entrada es (etiqueta de la clave, {etapa: {área: [preguntas]}}). La clave de cada pregunta es
«etapa-are-<etiqueta><número>», así que no se debe cambiar el orden de las preguntas ya publicadas: solo agregar al final.
"""
from .camino_banco_e11_mat import PREGUNTAS as E11_MAT
from .camino_banco_mat_grados import PREGUNTAS as MAT_GRADOS
from .camino_banco_lectura import PREGUNTAS as LECTURA
from .camino_banco_ciencias import PREGUNTAS as CIENCIAS
from .camino_banco_ciudadanas import PREGUNTAS as CIUDADANAS
from .camino_banco_saber11 import PREGUNTAS as SABER11
from .camino_regional import BANCO as REGIONAL

BANCOS = [
    ('b', E11_MAT),
    ('b', MAT_GRADOS),  # Matemáticas de 1.° a 9.° (e12, e3, e5, e7, e9): 90 por etapa.
    ('b', LECTURA),  # Lectura de 1.° a 11.°: 90 por etapa (15 textos propios, 6 preguntas cada uno).
    ('b', CIENCIAS),  # Ciencias de 4.° a 11.° (e5, e7, e9, e11): 90 por etapa.
    ('b', CIUDADANAS),  # Ciudadanas de 4.° a 9.° (e5, e7, e9): 120 por etapa.
    ('b', SABER11),  # Sociales y ciudadanas e Inglés de Saber 11: 90 cada una.
    ('r', REGIONAL),  # Contextos regionales: 6 regiones × 5.°, 9.° y 11.° × 3 áreas × 2 (alcance «region»).
]

EST, ALG, GEO = 'Estadística', 'Álgebra y cálculo', 'Geometría'

# Ajustes a preguntas ya publicadas: la temática (para contar 10 por temática) y gráficas que faltaban.
AJUSTES = {
    'e11-mat-i01': {'tema': EST, 'contexto': 'La gráfica muestra las ventas de una tienda en los primeros cuatro meses del año.',
                    'grafica': {'tipo': 'barras', 'titulo': 'Ventas de la tienda', 'x': ['Enero', 'Febrero', 'Marzo', 'Abril'],
                                'y': [2, 3, 2.5, 4], 'ejeY': 'Millones de pesos', 'valores': True},
                    'pistas': ['Calcula cuánto cambiaron las ventas de cada mes respecto al mes anterior.',
                               'Un aumento es una diferencia positiva: compara febrero − enero, marzo − febrero y abril − marzo.']},
    'e11-mat-i02': {'tema': ALG}, 'e11-mat-i03': {'tema': EST}, 'e11-mat-i04': {'tema': GEO}, 'e11-mat-i05': {'tema': ALG},
    'e11-mat-i06': {'tema': EST}, 'e11-mat-i07': {'tema': EST}, 'e11-mat-i08': {'tema': ALG}, 'e11-mat-i09': {'tema': EST},
    'e11-mat-i10': {'tema': ALG},
    'e11-mat-01': {'tema': ALG}, 'e11-mat-02': {'tema': ALG}, 'e11-mat-03': {'tema': EST}, 'e11-mat-04': {'tema': ALG},
    'e11-mat-05': {'tema': GEO},
}


# En 1.° a 9.° la temática de Matemáticas es el componente del Icfes; las preguntas ya publicadas tenían temas sueltos.
COMPONENTES_MAT = {
    'Numérico-variacional': ['Suma', 'Resta', 'Valor posicional', 'Patrones', 'Multiplicación', 'Pares e impares', 'Fracciones',
                             'División', 'Decimales', 'Porcentajes', 'Proporcionalidad', 'Funciones lineales',
                             'Proporcionalidad inversa', 'Pendiente', 'Porcentajes sucesivos'],
    'Geométrico-métrico': ['Medición', 'Figuras', 'Área', 'Geometría', 'Teorema de Pitágoras', 'Área y escala'],
    'Aleatorio': ['Datos', 'Promedio', 'Probabilidad', 'Aleatorio', 'Estadística', 'Conteo'],
}

# En Lectura la temática es el tipo de texto; las preguntas ya publicadas con un tipo claro pasan a esa temática.
PRIMARIA, SECUNDARIA = ['e12', 'e3', 'e5'], ['e7', 'e9', 'e11']
TEMAS_LECTURA = [
    (PRIMARIA, 'Textos narrativos', ['Cuento', 'Poema']),
    (PRIMARIA, 'Textos informativos', ['Texto informativo', 'Texto expositivo']),
    (PRIMARIA, 'Textos de la vida diaria', ['Carta']),
    (SECUNDARIA, 'Textos literarios', ['Literatura', 'Figuras literarias', 'Cuento', 'Poema']),
    (SECUNDARIA, 'Textos informativos', ['Texto informativo', 'Texto expositivo']),
    (SECUNDARIA, 'Textos argumentativos', ['Argumentación', 'Texto argumentativo', 'Posturas', 'Evaluación de evidencias',
                                           'Tesis', 'Estructura argumentativa', 'Evaluación de argumentos',
                                           'Validez de la evidencia']),
]

# En Ciencias la temática es el componente (Entorno vivo, Entorno físico, CTS) o, en Saber 11, la disciplina.
BASICA_CIE = ['e5', 'e7', 'e9']
TEMAS_CIENCIAS = [
    (BASICA_CIE, 'Entorno vivo', ['Cuerpo humano', 'Ecosistemas', 'Célula', 'Genética']),
    (BASICA_CIE, 'Entorno físico', ['Estados de la materia', 'Tierra y universo', 'Atmósfera', 'Mezclas', 'Átomo', 'Fuerzas',
                                    'Reacciones químicas']),
    (['e11'], 'Biología', ['Biología celular', 'Ecología']),
    (['e11'], 'Física', ['Cinemática', 'Electrostática']),
    (['e11'], 'Química', ['Estequiometría', 'Ácidos y bases', 'Cambios de estado']),
]

# En Ciudadanas la temática es el eje: Convivencia y paz, Participación y democracia, Pluralidad e identidad.
TEMAS_CIUDADANAS = [
    ('Convivencia y paz', ['Convivencia', 'Conflictos', 'Falacias', 'Multiperspectiva', 'Perspectivas', '']),
    ('Participación y democracia', ['Participación', 'Democracia', 'Constitución', 'Derechos', 'Gobierno escolar',
                                    'Ramas del poder', 'Mecanismos de protección', 'Ambiente', 'Ambiente y economía',
                                    'Dimensiones de un problema']),
    ('Pluralidad e identidad', ['Pluralidad', 'Diversidad']),
]


TEMAS_SOCIALES_11 = [
    ('Historia y memoria', ['Historia de Colombia', 'Pensamiento histórico', 'Fuentes históricas']),
    ('Estado, Constitución y ciudadanía', ['Conocimientos', 'Constitución de 1991', 'Organización del Estado',
                                           'Análisis de posturas', 'Multiperspectiva', 'Intereses de los actores', '']),
    ('Economía, ambiente y territorio', ['Efectos de las decisiones', 'Pensamiento sistémico', 'Problemas urbanos']),
]
PARTES_INGLES = ['Parte 1: vocabulario', 'Parte 2: avisos', 'Parte 3: conversaciones', 'Parte 4: gramática en texto',
                 'Parte 5: lectura literal', 'Parte 6: lectura inferencial', 'Parte 7: vocabulario y gramática']


def aplicar_ajustes(modelo):
    for clave, cambios in AJUSTES.items():
        modelo.objects.filter(clave=clave).update(**cambios)
    for componente, temas in COMPONENTES_MAT.items():
        modelo.objects.filter(etapa__in=['e12', 'e3', 'e5', 'e7', 'e9'], area='matematicas', tema__in=temas).update(tema=componente)
    for etapas, tema, viejos in TEMAS_LECTURA:
        modelo.objects.filter(etapa__in=etapas, area='lectura', tema__in=viejos).update(tema=tema)
    for etapas, tema, viejos in TEMAS_CIENCIAS:
        modelo.objects.filter(etapa__in=etapas, area='ciencias', tema__in=viejos).update(tema=tema)
    for tema, viejos in TEMAS_CIUDADANAS:
        modelo.objects.filter(etapa__in=['e5', 'e7', 'e9'], area='ciudadanas', tema__in=viejos).update(tema=tema)
    for tema, viejos in TEMAS_SOCIALES_11:
        modelo.objects.filter(etapa='e11', area='sociales', tema__in=viejos).update(tema=tema)
    for parte in PARTES_INGLES:  # en Inglés la temática es la parte de la prueba
        modelo.objects.filter(etapa='e11', area='ingles', competencia=parte).exclude(tema=parte).update(tema=parte)


def cargar_bancos(modelo):
    """Agrega las preguntas de los bancos ampliados que falten (por su clave). Devuelve cuántas agregó."""
    existentes = set(modelo.objects.values_list('clave', flat=True))
    nuevas = []
    for etiqueta, banco in BANCOS:
        for etapa, areas in banco.items():
            for area, lista in areas.items():
                for i, p in enumerate(lista, 1):
                    clave = f'{etapa}-{area[:3]}-{etiqueta}{i:03d}'
                    if clave not in existentes:
                        existentes.add(clave)
                        nuevas.append(modelo(clave=clave, etapa=etapa, area=area, competencia=p['comp'], contexto=p.get('ctx', ''),
                                             enunciado=p['enun'], opciones=p['ops'], correcta=p['ok'], explicacion=p['expl'],
                                             tema=p.get('tema', ''), grafica=p.get('graf') or {}, pistas=p.get('pistas') or [],
                                             alcance=p.get('alcance', 'general'), zona=p.get('zona', '')))
    modelo.objects.bulk_create(nuevas)
    return len(nuevas)
