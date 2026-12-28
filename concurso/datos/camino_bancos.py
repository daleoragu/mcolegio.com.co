"""Bancos ampliados de Mi camino al saber (30 preguntas por competencia, 10 por temática, con pistas y gráficas).

Cada entrada es (etiqueta de la clave, {etapa: {área: [preguntas]}}). La clave de cada pregunta es
«etapa-are-<etiqueta><número>», así que no se debe cambiar el orden de las preguntas ya publicadas: solo agregar al final.
"""
from .camino_banco_e11_mat import PREGUNTAS as E11_MAT
from .camino_banco_mat_grados import PREGUNTAS as MAT_GRADOS

BANCOS = [
    ('b', E11_MAT),
    ('b', MAT_GRADOS),  # Matemáticas de 1.° a 9.° (e12, e3, e5, e7, e9): 90 por etapa.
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


def aplicar_ajustes(modelo):
    for clave, cambios in AJUSTES.items():
        modelo.objects.filter(clave=clave).update(**cambios)
    for componente, temas in COMPONENTES_MAT.items():
        modelo.objects.filter(etapa__in=['e12', 'e3', 'e5', 'e7', 'e9'], area='matematicas', tema__in=temas).update(tema=componente)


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
                                             tema=p.get('tema', ''), grafica=p.get('graf') or {}, pistas=p.get('pistas') or []))
    modelo.objects.bulk_create(nuevas)
    return len(nuevas)
