"""Módulos que se encienden o apagan por colegio.

El núcleo (notas, planillas, asistencia, boletines, sábana y observador) está
siempre. Lo demás lo activa el dueño de la plataforma según lo que contrató
cada colegio, desde /plataforma/modulos/. Al apagar un módulo desaparece de
menús y paneles, sus direcciones muestran «Este servicio no está activo en su
colegio» y sus datos se conservan: al encenderlo, todo sigue como estaba.
"""
from collections import OrderedDict

# código: (nombre, descripción, prefijos de dirección que bloquea)
MODULOS = OrderedDict([
    ('portal', ('Portal del colegio', 'Página pública con noticias, galería, videos, documentos y sedes.',
                ('/admin/portal/configuracion/', '/admin/portal/documentos/', '/admin/portal/galeria/',
                 '/admin/portal/recursos/', '/admin/portal/videos/', '/admin/portal/noticias/',
                 '/admin/portal/carrusel/', '/admin/portal/diseno/'))),
    ('puntoexacto', ('PuntoExacto', 'Exámenes de selección múltiple calificados con la cámara del celular.',
                     ('/puntoexacto/',))),
    ('certificados', ('Certificados y libro final', 'Certificados con QR, notas de años anteriores y libro final.',
                      ('/certificados/',))),
    ('circulares', ('Circulares', 'Circulares a familias y docentes con confirmación de lectura.',
                    ('/circulares/',))),
    ('acuerdos', ('Acuerdo pedagógico', 'Acuerdo de cada asignatura por periodo con sus porcentajes, nodos e indicadores; '
                  'aprobación opcional de la administración.', ('/acuerdos/',))),
    ('calendario', ('Calendario escolar', 'Eventos del año (izadas, entregas, reuniones, festivos) con aviso y Google Calendar.',
                    ('/calendario/',))),
    ('actas', ('Actas', 'Actas de comisión de evaluación y actas libres.', ('/actas/',))),
    ('prematricula', ('Prematrícula', 'Inscripciones en línea desde el portal.', ('/prematricula/',))),
    ('estadisticas', ('Estadísticas y alertas tempranas', 'Estadísticas con conclusiones y alertas de pérdida.',
                      ('/estadisticas/', '/alertas-tempranas/', '/ajax/datos-graficos/'))),
    ('reporte_parcial', ('Reporte parcial con avisos', 'Reporte parcial, aviso a la familia e informe en PDF.',
                         ('/docente/reporte-parcial/', '/reporte-parcial/', '/familia/informe-parcial/'))),
    ('permisos', ('Permisos de salida', 'Pase de salida del salón con el carné: el docente lo da, cualquiera lo verifica '
                  'escaneando el carné y se ve quién está fuera de clase.', ('/permisos/',))),
    ('correo', ('Correo interno', 'Mensajería entre docentes, estudiantes y administración.', ('/mensajeria/',))),
    ('chat', ('Chat del colegio', 'Chat uno a uno y por grupos (curso, asignatura, reunión docente) con horario de silencio '
                       'y reportes. Los estudiantes no se escriben entre ellos en privado.', ('/chat/',))),
    ('piar', ('PIAR (inclusión)', 'Plan Individual de Ajustes Razonables (Decreto 1421) con acta de acuerdo.',
              ('/piar/',))),
    ('simat', ('SIMAT', 'Datos SIMAT de los estudiantes, archivo de cargue e importación del reporte de matrícula.',
               ('/simat/',))),
    ('horarios', ('Horarios de clase', 'Jornadas, importar el horario, publicarlo con aviso y «Mi horario» de cada uno.',
                  ('/horarios/',))),
    # El generador vive en una app de Windows; aquí solo se habilita la descarga.
    ('generador_horarios', ('Generador de horarios (Premium)', 'App de Windows que arma el horario con condiciones y alternativas.',
                            ())),
    ('cartera', ('Cartera y pensiones', 'Cobros, pagos con recibo, morosos, estado de cuenta y paz y salvo.',
                 ('/cartera/',))),
    # El módulo es /votaciones/ (gobierno escolar). /elecciones2026/ es otra app, aparte de los colegios.
    ('elecciones', ('Elecciones escolares', 'Personero, contralor, voceros de curso y otros cargos: tarjetón con fotos, '
                    'mesa de votación, voto secreto, resultados y acta de escrutinio.', ('/votaciones/',))),
    # Salón Digital es un producto aparte con cuentas propias: aquí solo se
    # muestra u oculta el acceso desde el menú del colegio.
    ('salon', ('Mi Salón Virtual (Premium)', 'Aula virtual de cada asignatura (muro, clase en vivo, material, tareas con '
                                   'rúbrica y paso a la planilla), Mis materiales y el salón personal del docente.',
                                   ('/aula/', '/materiales/'))),
])

TODOS = list(MODULOS)

PREMIUM = ['generador_horarios', 'salon']
COMPLETO = [m for m in TODOS if m not in PREMIUM]

PLANES = OrderedDict([
    ('basico', ('Básico', ['circulares', 'certificados'])),
    # Colegios oficiales (matrícula cero): todo menos el módulo de cobros.
    ('publico', ('Público', [m for m in COMPLETO if m != 'cartera'])),
    ('completo', ('Completo', COMPLETO)),
    ('premium', ('Premium', TODOS)),
])

# Direcciones que siguen funcionando aunque el módulo esté apagado: la
# verificación pública de un certificado ya entregado no puede dejar de servir.
# Direcciones públicas que no dependen de los módulos del colegio: verificar certificados y el enlace de los veedores
# de un evento (ven puntajes y ranking en vivo sin cuenta ni plan, aunque el colegio no tenga Mi Salón Virtual).
SIEMPRE_ABIERTAS = ('/certificados/verificar/', '/aula/eventos/v/', '/aula/eventos/colegios/')


def activos(colegio):
    """Conjunto de códigos de módulos activos. Sin colegio (o sin dato), todos."""
    if colegio is None:
        return set(TODOS)
    valor = getattr(colegio, 'modulos_activos', None)
    if valor is None:
        return set(TODOS)
    return {m for m in valor if m in MODULOS}


def esta_activo(colegio, codigo):
    return codigo in activos(colegio)


def modulo_de_ruta(ruta):
    """El módulo al que pertenece una dirección, o None si es del núcleo."""
    if ruta.startswith(SIEMPRE_ABIERTAS):
        return None
    for codigo, (_, _, prefijos) in MODULOS.items():
        if prefijos and ruta.startswith(prefijos):
            return codigo
    return None
