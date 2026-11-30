"""Generador de horarios (Python puro, sin dependencias).

Recibe el problema ya armado (ver nucleo.armar) y devuelve dónde va cada clase.

Cómo trabaja:
1. Construcción con «expulsión»: ubica primero lo más difícil (clases
   simultáneas, bloques largos, docentes con poca disponibilidad). Si una clase
   no cabe, se ubica donde menos estorbe y saca a las que chocan, que vuelven a
   la cola (la idea de los generadores conocidos, como FET).
2. Si un bloque no cupo y se permite, se parte en horas sueltas y se intenta
   otra vez (queda en el informe).
3. Mejora: mueve e intercambia clases para quitar horas sueltas de docentes y
   cursos, repartir las materias y respetar las preferencias. Nunca rompe una
   condición obligatoria.

Una «unidad» es una clase (de 1 a 4 horas seguidas). Normalmente tiene una
sola parte (un curso con su docente); las clases simultáneas tienen varias
partes que van a la misma hora (inglés por niveles, media técnica…).

Obligatorias: un curso no tiene dos clases a la vez; un docente no está en dos
lugares a la vez (por hora real); la intensidad horaria; las horas en que el
docente no puede; las clases fijadas; el máximo por día de cada materia y de
cada docente; el máximo de horas seguidas del docente; los bloques van
seguidos, sin descanso en medio; la permanencia diaria (sin contar horas
extra); el tiempo para cambiar de sede; la capacidad de los espacios
compartidos (sala de sistemas, laboratorio, cancha…).
"""
import math
import random
import time
from collections import defaultdict

PESO_HUECO = 3.0          # hora suelta de un docente entre dos clases
PESO_HUECO_CURSO = 4.0    # hora libre de un curso que no está al final del día
PESO_REPETIDA = 2.0       # la misma materia dos veces el mismo día (sin ser bloque)
PESO_TARDE = 0.4          # materias que prefieren las primeras horas
PESO_ULTIMA = 1.5         # materias que mejor no van en la última hora
PESO_PREFIERE_NO = 2.5    # hora en que el docente prefiere no tener clase
PESO_EVITAR = 7.5         # hora que el docente pide evitar con fuerza («mejor no +»)
PESO_DIA_SUELTO = 1.0     # docente que va un día solo a dar una clase
PESO_EQUILIBRIO = 0.3     # repartir parejo las clases del docente en la semana
PESO_DIA_LIBRE = 6.0      # el docente pidió tener un día sin clases
PESO_EXCLUYENTE = 8.0     # el docente tiene el mismo día las dos horas que no deben juntarse (1.ª y 7.ª)
PESO_BLOQUE = 3.0         # horas de la misma materia el mismo día que no quedaron seguidas (bloque roto)
PESO_MINIMO = 6.0         # por cada clase que le falta a un docente para el mínimo del día
PESO_VIAJA = 6.0          # docente que viaja: por cada hora de compensación que no cae lunes temprano / viernes tarde
PESO_DIA_LARGO = 4.0      # día del docente más largo que su permanencia (por sus horas extra)
PESO_PREFERIDA = 4.0      # premio por cada clase en una hora «preferida» del docente (pesa más que «mejor no»)
PESO_DIFICILES = 0.5      # horas difíciles (última hora del día…): por docente, el cuadrado de cuántas tiene (reparte parejo)
PESO_SEMANAS = 3.0        # semana A y B: por cada hora de diferencia (de más de una) entre las dos semanas

# Los «criterios ponderables» (como en GHC): el coordinador mueve cada uno de 0 a
# 10 y el 5 es lo normal. Aquí quedan los pesos ya multiplicados.
PESOS = {'hueco': PESO_HUECO, 'hueco_curso': PESO_HUECO_CURSO, 'repetida': PESO_REPETIDA, 'tarde': PESO_TARDE,
         'ultima': PESO_ULTIMA, 'prefiere_no': PESO_PREFIERE_NO, 'evitar': PESO_EVITAR, 'dia_suelto': PESO_DIA_SUELTO,
         'equilibrio': PESO_EQUILIBRIO, 'dia_libre': PESO_DIA_LIBRE, 'excluyente': PESO_EXCLUYENTE,
         'bloque': PESO_BLOQUE, 'dia_largo': PESO_DIA_LARGO, 'viaja': PESO_VIAJA,
         'minimo': PESO_MINIMO, 'preferida': PESO_PREFERIDA, 'semanas': PESO_SEMANAS,
         'dificiles': PESO_DIFICILES}


class Problema:
    """Datos del horario (todo con ids y números, sin Django).

    franjas:   {franja_id: (jornada_id, orden, inicio_min, fin_min)}  (solo horas de clase)
    siguiente: {franja_id: franja_id de la clase que sigue sin descanso en medio}
    slots:     {curso_id: [(dia, franja_id), …]}
    unidades:  [{'id', 'asig', 'partes': [{'curso','docente','materia','sede','asig'}], 'largo', 'extra',
                 'dividir', 'espacio'}]
    fijas:     [{'asig', 'curso', 'docente', 'materia', 'dia', 'franja', 'sede', 'extra', 'espacio'}]
    """

    def __init__(self, franjas, siguiente, slots, unidades, fijas=(), no_puede=None, prefiere_no=None,
                 max_materia_dia=None, max_docente_dia=None, max_seguidas=None, primeras=None, dobles=None,
                 ultimas=None, permanencia=None, desplazamiento=0, espacios=None, pesos=None, evitar=None,
                 dia_libre=None, dias_docente=None, excluyentes=None, excluyente_duro=True, sin_excluyente=None,
                 reuniones_doc=None, siguiente_bloque=None, permanencia_extra=None, dias_largos_max=None,
                 compensar=None, dias_de_docente=None, viajan=None, bloqueo_materia=None, mejor_no_materia=None,
                 espacio_menos=None, min_docente_dia=None, preferida=None, compensar_max_dias=None, semana_de=None,
                 preferida_materia=None, dificiles=None, bloqueo_asig=None, mejor_no_asig=None, preferida_asig=None):
        self.franjas = franjas
        # Horas difíciles {(dia, franja)} (la última de cada día…): que les toquen parejo a todos los docentes
        self.dificiles = set(dificiles or ())
        self.dias_dificiles = sorted({d for d, _ in self.dificiles})
        self.siguiente = siguiente
        self.anterior = {b: a for a, b in siguiente.items()}
        # Para armar bloques: igual a `siguiente`, o saltando el descanso si el colegio lo permite
        self.siguiente_bloque = siguiente_bloque if siguiente_bloque is not None else siguiente
        self.anterior_bloque = {b: a for a, b in self.siguiente_bloque.items()}
        self.slots = slots
        self.unidades = list(unidades)
        self.fijas = list(fijas)
        self.no_puede = no_puede or {}
        self.prefiere_no = prefiere_no or {}
        self.max_materia_dia = max_materia_dia or {}
        self.max_docente_dia = max_docente_dia or {}
        # Mínimo de clases de un docente los días que viene (si viene, que no sea por una sola clase…)
        self.min_docente_dia = min_docente_dia or {}
        self.max_seguidas = max_seguidas or {}
        self.primeras = primeras or set()
        self.ultimas = ultimas or set()
        self.dobles = dobles or set()
        self.permanencia = permanencia or {}
        self.desplazamiento = desplazamiento or 0
        self.espacios = espacios or {}               # {espacio: capacidad} (también salones 'S:id' y agrupaciones 'G:x')
        self.espacio_menos = espacio_menos or {}     # {espacio: {(dia, franja): capacidad que se pierde}}
        self.w = dict(PESOS, **(pesos or {}))
        self.evitar = evitar or {}                   # {docente: {(dia, franja)}} «mejor no» fuerte
        self.dia_libre = set(dia_libre or ())        # docentes que piden un día sin clases
        self.dias_docente = dias_docente or {}       # {docente: {días en que podría tener clase}}
        # Horas que un docente no puede tener el mismo día: [(hora_a, hora_b)] con números de
        # hora de clase desde 1 (si la jornada tiene menos horas, se toma la última).
        self.excluyentes = list(excluyentes or [])
        self.excluyente_duro = excluyente_duro
        self.sin_excluyente = set(sin_excluyente or ())
        # Reuniones de área ya ubicadas: {(docente, dia): [franja…]}. Cuentan dentro de la
        # permanencia y para la regla de la 1.ª y la 7.ª hora, como si fueran una clase fija.
        self.reuniones_doc = reuniones_doc or {}
        # Con horas extra el día puede alargarse hasta permanencia + esto (minutos), contando todo
        self.permanencia_extra = permanencia_extra or {}
        # Cuántos días «largos» puede tener el docente (uno por cada hora extra): días que pasan de su
        # permanencia o que tienen la 1.ª y la última hora. Mejor si no los usa.
        self.dias_largos_max = dias_largos_max or {}
        # Docentes SIN horas extra: un día puede pasar de la permanencia hasta estos minutos (o tener la
        # 1.ª y la última) si la semana no pasa de permanencia × días (ej.: 6 h × 5 = 30 h).
        self.compensar = compensar or {}
        # Cuántos días largos puede tener (como máximo) un docente que compensa: {docente: n}
        self.compensar_max_dias = compensar_max_dias or {}
        # Horas en que el docente prefiere tener clase: {docente: {(dia, franja)}}; cada clase ahí resta costo
        self.preferida = preferida or {}
        # Proyecto de dos semanas: {dia: 0 (A) | 1 (B)}; se reparten parejo las horas entre las dos
        self.semana_de = semana_de or {}
        self.dias_de_docente = dias_de_docente or {}
        # Docentes que no viven en el municipio: si tienen días largos, que lo que se compensa caiga
        # el primer día entrando más tarde o el último día saliendo más temprano.
        # {docente: 'ambos' | 'lunes' | 'viernes'} (el primer día o el último del docente)
        self.viajan = dict(viajan or {}) if isinstance(viajan, dict) else {d: 'ambos' for d in (viajan or ())}
        # Horas bloqueadas por área: {materia: {(dia, franja)}} no van · «mejor no» cuesta
        self.bloqueo_materia = bloqueo_materia or {}
        self.mejor_no_materia = mejor_no_materia or {}
        # Horas «preferibles» de una materia o de su área (azules): premio si la clase cae ahí
        self.preferida_materia = preferida_materia or {}
        # Lo mismo, pero solo para una materia en un curso (la asignación): {asig: {(dia, franja)}}
        self.bloqueo_asig = bloqueo_asig or {}
        self.mejor_no_asig = mejor_no_asig or {}
        self.preferida_asig = preferida_asig or {}
        self.por_jornada = defaultdict(list)
        for fid, (jid, orden, ini, fin) in franjas.items():
            self.por_jornada[jid].append((orden, fid))
        self.indice, self.ultimo = {}, {}
        for jid, lst in self.por_jornada.items():
            lst.sort()
            for i, (_, fid) in enumerate(lst):
                self.indice[fid] = i
            self.ultimo[jid] = len(lst) - 1


def _de(por_materia, por_asig, parte):
    """Horas marcadas para la materia (o su área) y, aparte, para esa materia en ese curso."""
    a = por_materia.get(parte['materia'])
    b = por_asig.get(parte.get('asig')) if por_asig else None
    if a and b:
        return a | b
    return a or b or ()


def _llaves(u):
    """Los espacios/salones que gasta una clase (texto de antes o lista)."""
    e = u.get('espacio')
    if not e:
        return []
    return [e] if isinstance(e, str) else list(e)


def unidad_simple(uid, asig, curso, docente, materia, largo=1, sede='', extra=False, dividir=True, espacio=''):
    return {'id': uid, 'asig': asig, 'largo': largo, 'extra': extra, 'dividir': dividir, 'espacio': espacio,
            'partes': [{'curso': curso, 'docente': docente, 'materia': materia, 'sede': sede, 'asig': asig}]}


class Estado:
    def __init__(self, p):
        self.p = p
        self.curso = {}                         # (curso, dia, franja) -> uid
        self.docente = defaultdict(list)        # (docente, dia) -> [(ini, fin, uid, franja)]
        self.espacio = defaultdict(list)        # (espacio, dia) -> [(ini, fin, uid)]
        self.cm = defaultdict(int)              # (curso, materia, dia) -> horas
        self.dd = defaultdict(int)              # (docente, dia) -> horas
        self.cd = defaultdict(set)              # (curso, dia) -> {franjas}
        self.cmf = defaultdict(list)            # (curso, materia, dia) -> [franjas]
        self.pos = {}
        self.u = {}
        self.fijas = set()
        self.w = p.w
        self.rechazos = defaultdict(int)        # uid -> veces que no cupo o la sacaron (dificultad)
        for (doc, dia), fs in p.reuniones_doc.items():
            for k, f in enumerate(fs):
                if f not in p.franjas:
                    continue
                uid = f'R{doc}-{dia}-{k}'
                self.u[uid] = {'id': uid, 'asig': None, 'largo': 1, 'extra': False, 'reunion': True,
                               'partes': [{'curso': None, 'docente': doc, 'materia': None, 'sede': '', 'asig': None}]}
                self.fijas.add(uid)
                _, _, ini, fin = p.franjas[f]
                self.docente[(doc, dia)].append((ini, fin, uid, f))

    def celdas(self, u, dia, franja):
        out = [franja]
        for _ in range(u['largo'] - 1):
            sig = self.p.siguiente_bloque.get(out[-1])
            if not sig:
                return None
            out.append(sig)
        return out

    def choques(self, u, dia, franja, ignorar=()):
        """(cabe, [uids que estorban]). cabe=False si hay algo que no se puede quitar."""
        p = self.p
        celdas = self.celdas(u, dia, franja)
        if not celdas:
            return False, []
        ign = set(ignorar) | {u['id']}
        estorban = set()

        def estorba(uid):
            if uid in self.fijas:
                return False
            estorban.add(uid)
            return True

        tramos = [(p.franjas[f][2], p.franjas[f][3], f) for f in celdas]
        ini_u, fin_u = tramos[0][0], tramos[-1][1]
        if p.bloqueo_materia or p.bloqueo_asig:     # horas bloqueadas para la materia, su área o ese curso
            for parte in u['partes']:
                bloq = _de(p.bloqueo_materia, p.bloqueo_asig, parte)
                if bloq and any((dia, f) in bloq for f in celdas):
                    return False, []
        for parte in u['partes']:
            doc = parte['docente']
            no_puede = p.no_puede.get(doc, ())
            for (ini, fin, f) in tramos:
                if (dia, f) in no_puede:
                    return False, []
                otro = self.curso.get((parte['curso'], dia, f))
                if otro is not None and otro not in ign and not estorba(otro):
                    return False, []
                for (a, b, uid, _) in self.docente[(doc, dia)]:
                    if uid not in ign and a < fin and ini < b and not estorba(uid):
                        return False, []
            # Cambio de sede
            if p.desplazamiento and parte.get('sede'):
                for (a, b, uid, _) in self.docente[(doc, dia)]:
                    if uid in ign or uid in estorban:
                        continue
                    sede = self._sede(uid, doc)
                    if sede and sede != parte['sede']:
                        hueco = ini_u - b if b <= ini_u else a - fin_u
                        if hueco < p.desplazamiento and not estorba(uid):
                            return False, []
            # Permanencia (las horas extra no cuentan)
            perm = p.permanencia.get(doc)
            if perm and not u.get('extra'):
                lst = [(a, b) for (a, b, uid, _) in self.docente[(doc, dia)]
                       if uid not in ign and uid not in estorban and not self.u[uid].get('extra')] + [(ini_u, fin_u)]
                ancho_hoy = max(b for _, b in lst) - min(a for a, _ in lst)
                if ancho_hoy > perm and not (doc in p.compensar and ancho_hoy <= perm + p.compensar[doc]):
                    return False, []
            # Con horas extra: todo el día (clases + extra) cabe en la permanencia más lo permitido
            mas = p.permanencia_extra.get(doc)
            largo_hoy = False
            if perm:
                lst = [(a, b) for (a, b, uid, _) in self.docente[(doc, dia)]
                       if uid not in ign and uid not in estorban] + [(ini_u, fin_u)]
                ancho = max(b for _, b in lst) - min(a for a, _ in lst)
                if mas and ancho > perm + mas:
                    return False, []
                largo_hoy = ancho > perm
            par_hoy = False
            # Horas que no van el mismo día (si tiene la 7.ª no tiene la 1.ª)
            if p.excluyentes and p.excluyente_duro and doc not in p.sin_excluyente:
                for (a, b, uid, f) in self.docente[(doc, dia)]:
                    if uid in ign or uid in estorban:
                        continue
                    if any(_excluye(p, x, f) for x in celdas):
                        if doc in p.dias_largos_max:
                            largo_hoy = True       # se permite como día largo (por sus horas extra)
                        elif doc in p.compensar:
                            par_hoy = True         # se permite si otro día lo compensa (se mira abajo)
                        elif not estorba(uid):
                            return False, []
            # Días largos: tantos como horas extra tenga el docente
            if largo_hoy and doc in p.dias_largos_max and not self.dia_largo(doc, dia):
                if self.dias_largos(doc, sin=dia) >= p.dias_largos_max[doc]:
                    return False, []
            # Día largo de un docente sin horas extra: otro día tiene que ser igual de corto
            if doc in p.compensar and not self.compensado(doc, dia, tramos, ign, estorban):
                return False, []
            # …y no más de tantos días largos a la semana (el coordinador escribe el número)
            tope_l = p.compensar_max_dias.get(doc)
            if tope_l is not None and doc in p.compensar and (largo_hoy or par_hoy) and not self.dia_largo(doc, dia):
                if self.dias_largos(doc, sin=dia) >= tope_l:
                    return False, []
            # Máximo de horas seguidas
            tope = p.max_seguidas.get(doc)
            if tope:
                mias = {f for (a, b, uid, f) in self.docente[(doc, dia)] if uid not in ign and uid not in estorban
                        and not self.u[uid].get('reunion')}
                mias.update(celdas)
                if _racha(p, mias) > tope:
                    return False, []
            # Máximos por día
            tope = p.max_materia_dia.get((parte['curso'], parte['materia']))
            if tope is not None:
                ya = self.cm[(parte['curso'], parte['materia'], dia)] - sum(
                    self.u[x]['largo'] for x in estorban
                    if any(q['curso'] == parte['curso'] and q['materia'] == parte['materia'] for q in self.u[x]['partes']))
                if ya + u['largo'] > tope:
                    mismos = [x for x, (d, _) in self.pos.items() if d == dia and x not in estorban and x not in ign
                              and x not in self.fijas and any(q['curso'] == parte['curso'] and q['materia'] == parte['materia']
                                                              for q in self.u[x]['partes'])]
                    if not mismos:
                        return False, []
                    estorban.add(mismos[0])
            tope = p.max_docente_dia.get(doc)
            if tope is not None:
                ya = self.dd[(doc, dia)] - sum(self.u[x]['largo'] for x in estorban
                                               if any(q['docente'] == doc for q in self.u[x]['partes']))
                if ya + u['largo'] > tope:
                    mismos = [x for x, (d, _) in self.pos.items() if d == dia and x not in estorban and x not in ign
                              and x not in self.fijas and any(q['docente'] == doc for q in self.u[x]['partes'])]
                    if not mismos:
                        return False, []
                    estorban.add(mismos[0])
        # Espacios compartidos y salones (una clase puede gastar varias llaves: el salón y su agrupación)
        pide = defaultdict(int)
        for esp in _llaves(u):
            if esp in p.espacios:
                pide[esp] += 1
        for esp, n in pide.items():
            for (ini, fin, f) in tramos:
                cap = p.espacios[esp] - p.espacio_menos.get(esp, {}).get((dia, f), 0)
                if cap < n:
                    return False, []
                usan = [uid for (a, b, uid) in self.espacio[(esp, dia)] if a < fin and ini < b and uid not in ign
                        and uid not in estorban]
                while len(usan) + n > cap:
                    x = usan.pop()
                    if not estorba(x):
                        return False, []
        return True, list(estorban)

    def _sede(self, uid, doc):
        for q in self.u[uid]['partes']:
            if q['docente'] == doc:
                return q.get('sede')
        return None

    def poner(self, u, dia, franja):
        uid = u['id']
        celdas = self.celdas(u, dia, franja)
        vistos = set()          # multigrado: el mismo docente con varios cursos a la vez cuenta una sola vez
        for parte in u['partes']:
            nuevo = parte['docente'] not in vistos
            vistos.add(parte['docente'])
            for f in celdas:
                self.curso[(parte['curso'], dia, f)] = uid
                _, _, ini, fin = self.p.franjas[f]
                if nuevo:
                    self.docente[(parte['docente'], dia)].append((ini, fin, uid, f))
                self.cd[(parte['curso'], dia)].add(f)
                self.cmf[(parte['curso'], parte['materia'], dia)].append(f)
            self.cm[(parte['curso'], parte['materia'], dia)] += u['largo']
            if nuevo:
                self.dd[(parte['docente'], dia)] += u['largo']
        for esp in _llaves(u):
            for f in celdas:
                _, _, ini, fin = self.p.franjas[f]
                self.espacio[(esp, dia)].append((ini, fin, uid))
        self.pos[uid] = (dia, franja)

    def quitar(self, uid):
        u = self.u[uid]
        dia, franja = self.pos.pop(uid)
        celdas = self.celdas(u, dia, franja)
        vistos = set()
        for parte in u['partes']:
            nuevo = parte['docente'] not in vistos
            vistos.add(parte['docente'])
            for f in celdas:
                self.curso.pop((parte['curso'], dia, f), None)
                self.cd[(parte['curso'], dia)].discard(f)
                lst = self.cmf[(parte['curso'], parte['materia'], dia)]
                if f in lst:
                    lst.remove(f)
            k = (parte['docente'], dia)
            self.docente[k] = [t for t in self.docente[k] if t[2] != uid]
            self.cm[(parte['curso'], parte['materia'], dia)] -= u['largo']
            if nuevo:
                self.dd[k] -= u['largo']
        for esp in set(_llaves(u)):
            k = (esp, dia)
            self.espacio[k] = [t for t in self.espacio[k] if t[2] != uid]

    # --- Calidad (menor es mejor) ---------------------------------------
    def costo_docente_dia(self, docente, dia):
        lst = self.docente.get((docente, dia))
        if not lst:
            return 0.0
        por_jornada = defaultdict(set)
        c = 0.0
        w = self.w
        prefiere_no = self.p.prefiere_no.get(docente, ())
        evitar = self.p.evitar.get(docente, ())
        preferida = self.p.preferida.get(docente, ())
        minimo = self.p.min_docente_dia.get(docente)
        if minimo:
            n = self.dd.get((docente, dia), 0)
            if 0 < n < minimo:
                c += w['minimo'] * (minimo - n)
        for (ini, fin, uid, f) in lst:
            por_jornada[self.p.franjas[f][0]].add(self.p.indice[f])
            if (dia, f) in prefiere_no:
                c += w['prefiere_no']
            if (dia, f) in evitar:
                c += w['evitar']
            if (dia, f) in preferida:
                c -= w['preferida']
        c += w['hueco'] * sum((max(i) - min(i) + 1) - len(i) for i in por_jornada.values())
        if len(lst) == 1:
            c += w['dia_suelto']
        c += w['equilibrio'] * len(lst) ** 2
        p = self.p
        if p.excluyentes and not p.excluyente_duro and docente not in p.sin_excluyente:
            fs = [f for (_, _, _, f) in lst]
            if any(_excluye(p, x, y) for i, x in enumerate(fs) for y in fs[i + 1:]):
                c += w['excluyente']
        if (docente in p.dias_largos_max or docente in p.compensar) and self.dia_largo(docente, dia):
            c += w['dia_largo']           # se puede, pero mejor que las horas extra queden dentro de la jornada
        return c

    def dia_largo(self, docente, dia):
        """¿Ese día el docente pasa de su permanencia o tiene la 1.ª y la última hora?"""
        p = self.p
        lst = self.docente.get((docente, dia))
        if not lst:
            return False
        perm = p.permanencia.get(docente)
        if perm and max(b for _, b, _, _ in lst) - min(a for a, _, _, _ in lst) > perm:
            return True
        if p.excluyentes and p.excluyente_duro and docente not in p.sin_excluyente:
            fs = [f for (_, _, _, f) in lst]
            return any(_excluye(p, x, y) for i, x in enumerate(fs) for y in fs[i + 1:])
        return False

    def semana(self, docente, dia=None, nuevos=(), ign=(), fuera=()):
        """(minutos de permanencia de cada día con clase, tope de la semana = permanencia × días)."""
        p = self.p
        perm = p.permanencia.get(docente)
        if not perm:
            return [], 0
        dias = set(p.dias_de_docente.get(docente) or ())
        if not dias:
            dias = {d for (x, d) in list(self.docente.keys()) if x == docente}
        anchos = []
        for d in dias | ({dia} if dia is not None else set()):
            lst = [(a, b) for (a, b, uid, f) in self.docente.get((docente, d), ())
                   if uid not in ign and not (d == dia and uid in fuera)]
            if d == dia:
                lst += [(a, b) for (a, b, f) in nuevos]
            if lst:
                anchos.append(max(b for _, b in lst) - min(a for a, _ in lst))
        return anchos, perm * max(1, len(dias))

    def compensado(self, docente, dia=None, tramos=(), ign=(), fuera=()):
        """¿La semana del docente cabe en su permanencia × días? (los días largos se pagan con días cortos)"""
        anchos, tope = self.semana(docente, dia, tramos, ign, fuera)
        return sum(anchos) <= tope

    def dias_largos(self, docente, sin=None):
        return sum(1 for (d, dia) in list(self.docente.keys()) if d == docente and dia != sin and self.dia_largo(d, dia))

    def costo_docente_semana(self, docente):
        """Día libre pedido (y tiene clase todos los días) · docente que viaja con compensación mal ubicada."""
        c = 0.0
        if docente in self.p.dia_libre:
            dias = self.p.dias_docente.get(docente) or ()
            if dias and all(self.docente.get((docente, d)) for d in dias):
                c += self.w['dia_libre']
        if docente in self.p.viajan:
            c += self.w['viaja'] * self.compensacion_faltante(docente)
        if self.p.semana_de:
            h = [0, 0]
            for d, k in self.p.semana_de.items():
                h[k] += self.dd.get((docente, d), 0)
            c += self.w['semanas'] * max(0, abs(h[0] - h[1]) - 1)
        if self.p.dificiles and self.w.get('dificiles'):
            n = self.dificiles_de(docente)
            c += self.w['dificiles'] * n * n
        return c

    def dificiles_de(self, docente):
        """Cuántas clases tiene el docente en horas difíciles en la semana."""
        dif = self.p.dificiles
        return sum(1 for dia in self.p.dias_dificiles for (_, _, _, f) in self.docente.get((docente, dia), ())
                   if (dia, f) in dif)

    def costo_semanas_materia(self, curso, materia):
        """Semana A y B: la materia del curso con más o menos las mismas horas las dos semanas."""
        if not self.p.semana_de:
            return 0.0
        h = [0, 0]
        for d, k in self.p.semana_de.items():
            h[k] += self.cm.get((curso, materia, d), 0)
        return self.w['semanas'] * max(0, abs(h[0] - h[1]) - 1)

    def compensacion_faltante(self, docente):
        """Horas de sus días largos que NO quedaron como horas libres al empezar el primer día (lunes)
        o al terminar el último (viernes). 0 si no tiene días largos."""
        p = self.p
        perm = p.permanencia.get(docente)
        if not perm:
            return 0
        dias = sorted(p.dias_de_docente.get(docente) or {d for (x, d) in list(self.docente.keys()) if x == docente})
        if not dias:
            return 0
        modo = p.viajan.get(docente, 'ambos')
        exceso = 0
        for d in dias:
            lst = self.docente.get((docente, d))
            if lst:
                exceso += max(0, max(b for _, b, _, _ in lst) - min(a for a, _, _, _ in lst) - perm)
        if not exceso:
            return 0
        horas = -(-exceso // 60)
        libres = 0
        for d, primero in ((dias[0], True), (dias[-1], False)):
            if (primero and modo == 'viernes') or (not primero and modo == 'lunes'):
                continue
            fs = [f for (_, _, _, f) in self.docente.get((docente, d)) or () if f in p.indice]
            if not fs:
                libres += horas                       # ese día no viene: compensa de sobra
            elif primero:
                libres += min(p.indice[f] for f in fs)
            else:
                f = max(fs, key=lambda x: p.indice[x])
                libres += p.ultimo[p.franjas[f][0]] - p.indice[f]
        return max(0, horas - libres)

    def costo_curso_dia(self, curso, dia):
        fs = self.cd.get((curso, dia))
        if not fs:
            return 0.0
        idx = [self.p.indice[f] for f in fs]
        return self.w['hueco_curso'] * ((max(idx) + 1) - len(idx))     # libres antes de la última clase

    def costo_unidad(self, uid):
        u = self.u[uid]
        dia, franja = self.pos[uid]
        c = 0.0
        for parte in u['partes']:
            mn = _de(self.p.mejor_no_materia, self.p.mejor_no_asig, parte)
            if mn and (dia, franja) in mn:
                c += self.w['prefiere_no']
            pm = _de(self.p.preferida_materia, self.p.preferida_asig, parte)
            if pm and (dia, franja) in pm:
                c -= self.w['preferida']
            if parte['materia'] in self.p.primeras:
                c += self.w['tarde'] * self.p.indice[franja]
            if parte['materia'] in self.p.ultimas:
                ult = self.celdas(u, dia, franja)[-1]
                if self.p.indice[ult] == self.p.ultimo[self.p.franjas[ult][0]]:
                    c += self.w['ultima']
        return c

    def costo_repeticion(self, curso, materia, dia):
        n = self.cm[(curso, materia, dia)]
        if materia in self.p.dobles:
            c = 0.0 if n <= 3 else self.w['repetida'] * (n - 3)
            # Bloques: las horas del día deben quedar seguidas; una hora sola cuenta un poco
            fs = set(self.cmf.get((curso, materia, dia)) or ())
            if len(fs) >= 2:
                tramos = sum(1 for f in fs if self.p.anterior_bloque.get(f) not in fs)
                c += self.w['bloque'] * (tramos - 1)
            elif len(fs) == 1:
                c += self.w['bloque'] * 0.3
            return c
        return self.w['repetida'] * max(0, n - 1)

    def costo_total(self):
        c = sum(self.costo_docente_dia(d, dia) for (d, dia) in list(self.docente.keys()))
        c += sum(self.costo_curso_dia(cu, dia) for (cu, dia) in list(self.cd.keys()))
        c += sum(self.costo_repeticion(cu, m, dia) for (cu, m, dia) in list(self.cm.keys()))
        c += sum(self.costo_unidad(uid) for uid in self.pos)
        semanales = set(self.p.dia_libre) | set(self.p.viajan)
        if self.p.semana_de or (self.p.dificiles and self.w.get('dificiles')):
            semanales |= {d for (d, _) in list(self.docente.keys())}
            c += sum(self.costo_semanas_materia(cu, m) for (cu, m) in {(cu, m) for (cu, m, _) in list(self.cm.keys())})
        c += sum(self.costo_docente_semana(d) for d in semanales)
        return c


def _numero_hora(p, f, n):
    """¿La franja f es la hora de clase número n (desde 1) de su jornada? Si la jornada tiene
    menos de n horas, cuenta la última."""
    jid = p.franjas[f][0]
    return p.indice[f] == min(n - 1, p.ultimo[jid])


def _excluye(p, f1, f2):
    """¿Esas dos horas no pueden ir el mismo día para un docente? (dentro de la misma jornada)"""
    if p.franjas[f1][0] != p.franjas[f2][0]:
        return False
    for a, b in p.excluyentes:
        if (_numero_hora(p, f1, a) and _numero_hora(p, f2, b)) or (_numero_hora(p, f1, b) and _numero_hora(p, f2, a)):
            return True
    return False


def _racha(p, franjas):
    """La mayor cantidad de horas seguidas (sin descanso en medio) dentro de ese conjunto."""
    mejor = 0
    for f in franjas:
        if p.anterior.get(f) in franjas:
            continue
        n, x = 0, f
        while x in franjas:
            n += 1
            x = p.siguiente.get(x)
        mejor = max(mejor, n)
    return mejor


def _posiciones(p, est, u):
    cursos = [q['curso'] for q in u['partes']]
    comunes = None
    for c in cursos:
        s = set(p.slots.get(c, []))
        comunes = s if comunes is None else comunes & s
    orden = p.slots.get(cursos[0], [])
    comunes = comunes or set()
    out = []
    bloq = set()
    for q in u['partes']:
        bloq |= set(_de(p.bloqueo_materia, p.bloqueo_asig, q))
    for (d, f) in orden:
        if (d, f) not in comunes:
            continue
        cs = est.celdas(u, d, f)
        # Todas las horas del bloque (no solo la primera) tienen que ser horas permitidas del curso (y del área)
        if cs and all((d, x) in comunes and (d, x) not in bloq for x in cs):
            out.append((d, f))
    return out


def _construir(p, est, cola, posibles, rnd, hasta, avance=None, total=1, tic=None):
    reciente = {}
    paso = 0
    trabadas = defaultdict(int)
    while cola and time.monotonic() < hasta:
        paso += 1
        if tic and tic(est):
            break
        uid = cola.pop(0)
        u = est.u[uid]
        mejores, mejor_c = [], None
        for (d, f) in posibles[uid]:
            cabe, estorban = est.choques(u, d, f)
            if not cabe:
                continue
            if estorban:
                c = sum(est.u[x]['largo'] * len(est.u[x]['partes']) * (1 + 4 * (reciente.get(x, -99) > paso - 40))
                        for x in estorban) * 10 + rnd.random() * 5
            else:
                c = rnd.random()
                w = p.w
                for q in u['partes']:
                    if q['materia'] in p.primeras:
                        c += w['tarde'] * p.indice[f]
                    if est.cm[(q['curso'], q['materia'], d)] > 0 and q['materia'] not in p.dobles:
                        c += w['repetida']
                    if (d, f) in p.prefiere_no.get(q['docente'], ()):
                        c += w['prefiere_no']
                    if (d, f) in p.evitar.get(q['docente'], ()):
                        c += w['evitar']
                    if (d, f) in p.preferida.get(q['docente'], ()):
                        c -= w['preferida']
                    if (d, f) in _de(p.preferida_materia, p.preferida_asig, q):
                        c -= w['preferida']
            if mejor_c is None or c < mejor_c - 1e-9:
                mejores, mejor_c = [(d, f, estorban)], c
            elif abs(c - mejor_c) < 1e-9:
                mejores.append((d, f, estorban))
        if not mejores:
            trabadas[uid] += 1
            est.rechazos[uid] += 3
            if trabadas[uid] <= 3:              # si ni sacando a otras cabe, queda sin ubicar
                cola.append(uid)
            continue
        d, f, estorban = rnd.choice(mejores)
        for x in estorban:
            est.quitar(x)
            cola.append(x)
            est.rechazos[x] += 1
        est.poner(u, d, f)
        reciente[uid] = paso
        if avance and paso % 200 == 0:
            avance(min(60, int(60 * (1 - len(cola) / max(1, total)))))


def _faltan(est):
    """Horas-curso que aún no tienen lugar."""
    return sum(u['largo'] * len(u['partes']) for uid, u in est.u.items() if uid not in est.pos and uid not in est.fijas)


def resolver(p, segundos=20, semilla=0, avance=None, vivo=None, parar=None):
    """{'ubicadas': {uid: (dia, franja)}, 'sin_ubicar': [uid], 'divididas': [asig], 'costo', 'estado', 'detenido'}.

    vivo(est): se llama más o menos cada segundo con el estado actual (para ir mostrándolo).
    parar(): si devuelve True, se detiene y entrega lo mejor que lleve.
    Para solo cuando ya no mejora: si pasa un buen rato sin avanzar, no gasta el resto del tiempo.
    """
    rnd = random.Random(semilla)
    est = Estado(p)
    inicio = time.monotonic()
    limite = inicio + segundos
    t_construir = inicio + segundos * 0.65
    quieto = min(180.0, max(15.0, segundos * 0.1))       # segundos sin mejorar para dar por terminado
    control = {'prox': 0.0, 'parado': False}

    def tic(e):
        if control['parado']:
            return True
        ahora = time.monotonic()
        if ahora >= control['prox']:
            control['prox'] = ahora + 0.8
            if parar and parar():
                control['parado'] = True
                return True
            if vivo:
                vivo(e)
        return False

    for i, fx in enumerate(p.fijas):
        u = unidad_simple(f'F{i}', fx['asig'], fx['curso'], fx['docente'], fx['materia'], 1, fx.get('sede', ''),
                          fx.get('extra', False), False, fx.get('espacio', ''))
        est.u[u['id']] = u
        est.fijas.add(u['id'])
        est.poner(u, fx['dia'], fx['franja'])
    for u in p.unidades:
        est.u[u['id']] = u

    posibles = {u['id']: _posiciones(p, est, u) for u in p.unidades}

    def dificultad(u):
        libres = [x for x in posibles[u['id']] if x not in p.no_puede.get(u['partes'][0]['docente'], ())]
        return (-len(u['partes']), -u['largo'], len(libres) + rnd.random())

    cola = [u['id'] for u in sorted(p.unidades, key=dificultad)]
    _construir(p, est, cola, posibles, rnd, t_construir, avance, len(p.unidades), tic)
    # Si quedaron clases por fuera y hay tiempo, vuelve a intentar (sacando otras) y se queda con
    # la mejor vuelta. Por eso «más tiempo» sí sirve para ubicar lo que falta.
    mejor_falta, mejor_pos_c = _faltan(est), dict(est.pos)
    ultima_mejora = time.monotonic()
    while (mejor_falta and not control['parado'] and time.monotonic() < t_construir
           and time.monotonic() - ultima_mejora < quieto):
        resto = [x for x in est.u if x not in est.pos and x not in est.fijas]
        rnd.shuffle(resto)
        _construir(p, est, resto, posibles, rnd, t_construir, None, 1, tic)
        f = _faltan(est)
        if f < mejor_falta:
            mejor_falta, mejor_pos_c, ultima_mejora = f, dict(est.pos), time.monotonic()
    if mejor_pos_c != est.pos:
        est = _reconstruir(p, est, mejor_pos_c)

    divididas = []
    nuevas = []
    for uid in [x for x in est.u if x not in est.pos and x not in est.fijas]:
        u = est.u[uid]
        if u['largo'] > 1 and u.get('dividir'):
            divididas.append(u['asig'])
            del est.u[uid]
            for k in range(u['largo']):
                nu = dict(u, id=f'{uid}.{k}', largo=1)
                est.u[nu['id']] = nu
                posibles[nu['id']] = _posiciones(p, est, nu)
                nuevas.append(nu['id'])
    if nuevas:
        resto = [x for x in est.u if x not in est.pos and x not in est.fijas]
        _construir(p, est, resto, posibles, rnd, max(t_construir, time.monotonic() + segundos * 0.15), tic=tic)

    movibles = [uid for uid in est.pos if uid not in est.fijas]
    t0 = time.monotonic()
    temp = 2.0
    intentos = 0
    actual = est.costo_total()
    mejor, mejor_pos = actual, dict(est.pos)
    ultima_mejora, ref = time.monotonic(), actual
    while movibles and time.monotonic() < limite:
        intentos += 1
        if intentos % 50 == 0:
            if tic(est):
                break
            if time.monotonic() - ultima_mejora > quieto:      # ya no mejora: termina antes
                break
        uid = rnd.choice(movibles)
        u = est.u[uid]
        d0, f0 = est.pos[uid]
        destino = rnd.choice(posibles[uid])
        if destino == (d0, f0):
            continue
        d1, f1 = destino
        est.quitar(uid)
        cabe, estorban = est.choques(u, d1, f1)
        otro = None
        if cabe and len(estorban) == 1 and len(u['partes']) == 1:
            otro = estorban[0]
            ou = est.u[otro]
            if (len(ou['partes']) != 1 or ou['partes'][0]['curso'] != u['partes'][0]['curso']
                    or ou['largo'] != u['largo'] or otro in est.fijas):
                cabe = False
        if not cabe or (estorban and otro is None):
            est.poner(u, d0, f0)
            continue
        est.poner(u, d0, f0)
        implicadas = [uid] + ([otro] if otro else [])
        dias = {d0, d1}
        antes = _costo_local(est, implicadas, dias)
        est.quitar(uid)
        if otro is not None:
            od, of = est.pos[otro]
            est.quitar(otro)
            est.poner(u, d1, f1)
            cabe2, est2 = est.choques(est.u[otro], d0, f0)
            if not cabe2 or est2:
                est.quitar(uid)
                est.poner(est.u[otro], od, of)
                est.poner(u, d0, f0)
                continue
            est.poner(est.u[otro], d0, f0)
        else:
            est.poner(u, d1, f1)
        delta = _costo_local(est, implicadas, dias) - antes
        frac = (time.monotonic() - t0) / max(0.001, limite - t0)
        t = temp * (1 - frac) + 0.01
        if delta > 0 and rnd.random() > math.exp(-delta / t):
            est.quitar(uid)
            if otro is not None:
                est.quitar(otro)
                est.poner(est.u[otro], od, of)
            est.poner(u, d0, f0)
        else:
            actual += delta
            if actual < ref * 0.99 - 0.5:            # mejora de verdad (más del 1 %), no de a poquitos
                ultima_mejora, ref = time.monotonic(), actual
            if actual < mejor - 1e-9:
                mejor, mejor_pos = actual, dict(est.pos)
        if avance and intentos % 2000 == 0:
            avance(60 + int(40 * min(1, frac)))

    if mejor_pos != est.pos:
        est = _reconstruir(p, est, mejor_pos)
    return {'ubicadas': {uid: est.pos[uid] for uid in est.pos if uid not in est.fijas},
            'sin_ubicar': [uid for uid in est.u if uid not in est.pos and uid not in est.fijas],
            'divididas': sorted(set(divididas)),
            'costo': round(est.costo_total(), 1), 'estado': est, 'detenido': control['parado'],
            'segundos_usados': round(time.monotonic() - inicio, 1)}


def _reconstruir(p, viejo, posiciones):
    est = Estado(p)
    est.u = viejo.u
    est.fijas = viejo.fijas
    est.rechazos = viejo.rechazos
    for uid, (d, f) in posiciones.items():
        est.poner(est.u[uid], d, f)
    return est


def _costo_local(est, uids, dias):
    docentes = {q['docente'] for x in uids for q in est.u[x]['partes']}
    cursos = {q['curso'] for x in uids for q in est.u[x]['partes']}
    cms = {(q['curso'], q['materia']) for x in uids for q in est.u[x]['partes']}
    c = 0.0
    for d in set(dias):
        for doc in docentes:
            c += est.costo_docente_dia(doc, d)
        for cu in cursos:
            c += est.costo_curso_dia(cu, d)
        for (cu, m) in cms:
            c += est.costo_repeticion(cu, m, d)
    for doc in docentes:
        c += est.costo_docente_semana(doc)
    if est.p.semana_de:
        for (cu, m) in cms:
            c += est.costo_semanas_materia(cu, m)
    for x in uids:
        if x in est.pos:
            c += est.costo_unidad(x)
    return c


def huecos_por_docente(est):
    salida = defaultdict(int)
    for (doc, dia), lst in list(est.docente.items()):
        por_jornada = defaultdict(set)
        for (ini, fin, uid, f) in lst:
            por_jornada[est.p.franjas[f][0]].add(est.p.indice[f])
        salida[doc] += sum((max(i) - min(i) + 1) - len(i) for i in por_jornada.values() if i)
    return dict(salida)
