"""Color y dibujo de cada clase: los mismos en su tarjeta de «Mis aulas» y en el encabezado de la clase."""

PALETA = ['#2563eb', '#0f766e', '#7c3aed', '#c2410c', '#be185d', '#15803d', '#0369a1', '#a16207']
# El dibujo de cada clase sale de su nombre (el orden importa: «educación física» antes que «física»).
DIBUJOS = [(('educación física', 'educacion fisica', 'deporte', 'recreación'), 'dep-balon'),
            (('matem', 'cálculo', 'calculo', 'geometr', 'estadíst', 'aritm', 'álgebra', 'algebra'), 'mat-calculadora'),
            (('físic', 'fisic'), 'cie-iman'), (('químic', 'quimic'), 'cie-matraz'),
            (('econom', 'polític', 'politic'), 'mat-grafica'),
            (('social', 'histor', 'geograf', 'cátedra', 'catedra'), 'soc-globo'),
            (('biolog', 'natural', 'ciencia'), 'cie-microscopio'),
            (('ingl', 'english', 'idioma', 'extranjer'), 'ing-dialogo'),
            (('lengua', 'español', 'espanol', 'castellan', 'lectura', 'literat', 'lenguaje'), 'len-libro'),
            (('artíst', 'artist', 'arte', 'músic', 'music', 'danza', 'teatro'), 'art-paleta'),
            (('tecnolog', 'informát', 'informat', 'sistemas'), 'tec-computador'),
            (('ética', 'etica', 'valores'), 'eti-espejo'), (('religi',), 'rel-vela'), (('filosof',), 'fil-buho'),
            (('preescolar', 'transición', 'transicion', 'jardín', 'jardin', 'párvulos'), 'emo-feliz')]


def dibujo(nombre):
    from django.templatetags.static import static
    n = (nombre or '').lower()
    clave = next((d for palabras, d in DIBUJOS if any(p in n for p in palabras)), 'esc-pupitre')
    return static(f'materiales/presentaciones/banco/banco-c-{clave}.webp')


def de_aula(aula):
    """{'color', 'dibujo'} de un aula (la semilla es la asignación o el grupo, igual que en las tarjetas)."""
    if aula.asignacion_id:
        semilla, nombre = aula.asignacion_id, aula.asignacion.materia.nombre
    else:
        semilla, nombre = aula.grupo_id or aula.pk, aula.grupo.nombre if aula.grupo_id else ''
    return {'color': PALETA[semilla % len(PALETA)], 'dibujo': dibujo(nombre)}
