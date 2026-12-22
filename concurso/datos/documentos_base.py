"""Documentos oficiales del Proceso de Selección Docentes y Directivos Docentes 2026 (CNSC), con explicación propia.

No se copian los documentos: se enlaza la fuente oficial en www.cnsc.gov.co. Las cifras se tomaron del Anexo Técnico,
del Acuerdo 285 de 2026 (Tolima), de la Resolución 11673 de 2026 y de los avisos de la CNSC (consultados en diciembre
de 2026). Uso: python concurso/datos/documentos_base.py  ->  documentos_base.json
"""
import json
from pathlib import Path

CNSC = 'https://www.cnsc.gov.co'
PROCESO = f'{CNSC}/convocatorias/docentes-y-directivos-docentes-2026'

DOCS = [
    {
        'clave': 'd26-abc', 'categoria': 'convocatoria', 'orden': 1, 'fecha': '2026-10-21',
        'titulo': 'Proceso de Selección Docentes y Directivos Docentes 2026: lo esencial',
        'enlace': f'{PROCESO}?field_tipo_de_contenido_convocat_target_id=65',
        'explicacion': """
La CNSC convocó en octubre de 2026 el **Proceso de Selección Docentes y Directivos Docentes 2026** (Procesos de Selección Nos. 2917 a 3006 de 2026): un proceso por cada entidad territorial certificada en educación, con las mismas reglas generales.

## Cifras
- **31 211 vacantes** definitivas (después del ajuste de noviembre) en **89 entidades territoriales certificadas** y el Colegio de Boyacá.
- Empleos: docente de aula (preescolar, primaria y áreas), docente orientador, coordinador, rector y director rural.
- **2259 vacantes reservadas** para personas con discapacidad (7,24 %), con inscripción gratuita.

## Las etapas, en orden
1. Convocatoria y divulgación.
2. Compra de derechos de participación e inscripción en **SIMO** (primero la etapa para personas con discapacidad; después la de ciudadanía general).
3. **Pruebas escritas**: aptitudes y competencias básicas (eliminatoria) y psicotécnica, el mismo día y en la misma sesión.
4. Resultados y reclamaciones.
5. **Verificación de requisitos mínimos**, solo para quienes aprueben la prueba eliminatoria.
6. **Valoración de antecedentes** y **entrevista**.
7. Resultados consolidados, **listas de elegibles** y audiencia pública de escogencia de vacante.
8. Nombramiento en **periodo de prueba**.

> Ojo: en este proceso las pruebas escritas van **antes** de la verificación de requisitos. Aun así, inscríbase solo en un empleo para el que cumpla los requisitos: si no los cumple, queda por fuera después de la prueba.

## Cuánto pesa cada prueba
- **Aptitudes y competencias básicas:** 55 % (eliminatoria: mínimo **60/100 docentes** y **70/100 directivos docentes**).
- **Psicotécnica:** 5 % docentes, 10 % directivos.
- **Valoración de antecedentes:** 30 % docentes, 25 % directivos.
- **Entrevista:** 10 %.

## Dónde mirar
Las reglas están en el **acuerdo de su entidad territorial** y en el **Anexo Técnico**; las guías y tableros posteriores son solo explicativos. Los únicos canales oficiales son SIMO y www.cnsc.gov.co.
""",
    },
    {
        'clave': 'd26-anexo', 'categoria': 'convocatoria', 'orden': 2, 'fecha': '2026-10-22',
        'titulo': 'Anexo Técnico de los Procesos de Selección 2917 a 3006 de 2026',
        'enlace': f'{CNSC}/sites/default/files/2026-10/anexo-tecnico-docentes-y-directivos-docentes-2026.pdf',
        'explicacion': """
Es el documento que detalla **cómo funciona cada etapa**. Hace parte de todos los acuerdos de convocatoria, así que vale para cualquier entidad territorial. Tiene 43 páginas; esto es lo que más conviene leer.

## Prueba de aptitudes y competencias básicas (numeral 2.1)
Tiene cuatro componentes:
1. **Lectura crítica.**
2. **Razonamiento cuantitativo.**
3. **Competencias blandas:** liderazgo, ética, trabajo en equipo y ciudadanía.
4. **Conocimientos disciplinares** del empleo y **competencias pedagógicas** para evaluar, formar y enseñar.

La **psicotécnica** valora actitudes, habilidades, motivaciones e intereses frente a las funciones del cargo (Decreto Ley 1278 de 2002 y Resolución 3842 de 2022 del MEN, manual de funciones).

## El día de la prueba
- Las dos pruebas escritas se presentan **el mismo día, en una sola sesión**, en la ciudad que eligió al inscribirse.
- La citación sale en SIMO con **al menos 10 días calendario** de anticipación.
- **No se puede entrar** con celular (salvo para validar la cédula digital, y apagado), calculadora, reloj inteligente, audífonos, gorras, bolsos, libros ni apuntes. Incumplir esto lleva a la exclusión.

## Reclamaciones
- Se hacen **solo por SIMO**, dentro de los **5 días hábiles** siguientes a la publicación de resultados.
- Puede pedir **acceso a su prueba**; después tiene 2 días hábiles para completar la reclamación. No se permite copiar ni fotografiar el material.

## Valoración de antecedentes (numeral 5)
Se califica de 0 a 100 con seis factores: título mínimo, educación adicional en ciencias de la educación, educación en otras áreas, Saber Pro y segunda lengua, formación continua (cursos de más de 100 horas en los últimos 5 años) y experiencia.
- **Docente de aula:** posgrados en educación hasta 25 puntos, Saber Pro y segunda lengua hasta 15, experiencia hasta 40 (4 puntos por año en el cargo al que aspira, hasta 20).
- **Coordinador:** posgrados en educación hasta 25, Saber Pro y segunda lengua hasta 15, experiencia hasta 45 (5 puntos por año como directivo, hasta 25).
- **Rector:** posgrados en educación hasta 20, experiencia hasta 55.

## Entrevista (numeral 6)
Clasificatoria, pesa el **10 %** y evalúa competencias comportamentales del manual de funciones. Si no asiste, la nota es 0 y **no se reprograma**.
""",
    },
    {
        'clave': 'd26-acuerdos', 'categoria': 'convocatoria', 'orden': 3, 'fecha': '2026-10-21',
        'titulo': 'Acuerdos de convocatoria por entidad territorial',
        'enlace': f'{PROCESO}?field_tipo_de_contenido_convocat_target_id=65',
        'explicacion': """
Cada entidad territorial certificada en educación tiene **su propio acuerdo** (por ejemplo, el departamento del Tolima, Ibagué, Bogotá o Medellín). Todos tienen la misma estructura y las mismas reglas; cambia sobre todo la **tabla de empleos y vacantes** (artículo 8).

## Cómo saber cuál es el suyo
- Si el colegio donde quiere trabajar está en un **municipio no certificado**, el acuerdo es el del **departamento** (por ejemplo, Honda, Mariquita o Líbano → Tolima).
- Si está en un municipio o distrito **certificado**, el acuerdo es el de ese municipio (por ejemplo, Ibagué).

## Qué leer en su acuerdo
- **Artículo 3:** las etapas, en orden.
- **Artículo 7:** requisitos generales y causales de exclusión.
- **Artículo 8:** empleos y vacantes ofertados, y los reservados para personas con discapacidad.
- **Artículo 13:** pruebas, carácter, puntaje mínimo y peso de cada una.
- **Artículos 25 a 31:** listas de elegibles, desempates y audiencia de escogencia de vacante.

Todos los acuerdos están en la página del proceso, en la sección **Normatividad**.
""",
    },
    {
        'clave': 'd26-tolima', 'categoria': 'convocatoria', 'orden': 4, 'fecha': '2026-10-21',
        'titulo': 'Ejemplo: Acuerdo 285 de 2026, departamento del Tolima',
        'enlace': f'{CNSC}/sites/default/files/2026-10/20261021_tolima_acuerdo-no-285.pdf',
        'explicacion': """
Convoca el **Proceso de Selección No. 2943 de 2026** para los colegios oficiales de los municipios no certificados del Tolima. Sirve de ejemplo de cómo se lee cualquier acuerdo.

## Vacantes ofertadas (artículo 8)
- **1130 vacantes** en total.
- **Coordinador:** 46. **Rector:** 19.
- **Docente de aula de matemáticas:** 54.
- Preescolar 122, primaria 412, docente orientador 107, inglés 65, ciencias sociales 64, entre otras.
- Parte de ellas están reservadas para personas con discapacidad (por ejemplo, 3 de coordinador y 1 de rector).

## Pruebas (artículo 13)
Las mismas del proceso nacional: aptitudes y competencias básicas eliminatoria (**60/100 docentes, 70/100 directivos**) con peso del 55 %, psicotécnica, valoración de antecedentes y entrevista.

> Si su acuerdo es otro, busque las mismas secciones: las reglas son iguales y cambian las vacantes.
""",
    },
    {
        'clave': 'd26-res11673', 'categoria': 'convocatoria', 'orden': 5, 'fecha': '2026-11-06',
        'titulo': 'Resolución 11673 de 2026: inscripciones para personas con discapacidad',
        'enlace': f'{CNSC}/sites/default/files/2026-11/res-11673-del-6-de-noviembre-de-2026-inscripciones-pcd.pdf',
        'explicacion': """
Fija el inicio de las inscripciones para las **vacantes reservadas a personas con discapacidad** (Ley 2418 de 2024, que la Corte Constitucional extendió a la carrera docente en la Sentencia C-117 de 2026).

## Lo clave
- Inscripciones **del 23 de noviembre de 2026 al 15 de enero de 2027** (hasta las 23:59), en SIMO.
- **Gratuitas** para personas con discapacidad, con certificado de discapacidad vigente.
- Se pueden pedir **ajustes razonables** para presentar las pruebas.
- Cada persona se inscribe en **un solo empleo** del proceso.
- La etapa de inscripción para la **ciudadanía general** se anunció para **febrero de 2027**.
""",
    },
    {
        'clave': 'd26-ajuste', 'categoria': 'convocatoria', 'orden': 6, 'fecha': '2026-11-19',
        'titulo': 'Aviso: ajuste de la OPEC (Riohacha y Malambo)',
        'enlace': f'{PROCESO}?field_tipo_de_contenido_convocat_target_id=64',
        'explicacion': """
Ejemplo de por qué hay que revisar los **avisos informativos**: los acuerdos pueden modificarse.

- **Riohacha:** pasó de 28 a 76 vacantes (Acuerdo 325 de 2026, que modifica el Acuerdo 303).
- **Malambo:** un empleo cambió de director rural a rector (Acuerdo 324 de 2026, que modifica el Acuerdo 299).
- Con esto, el proceso pasó de **31 163 a 31 211 vacantes**.
""",
    },
    {
        'clave': 'd26-tablero', 'categoria': 'guia', 'orden': 1, 'fecha': '2026-11-05',
        'titulo': 'Tablero «Conozca el Proceso de Selección» (CNSC)',
        'enlace': f'{CNSC}/sites/default/files/2026-11/tablero_proceso_de_seleccion_docentes_y_directivos_docentes_2026-1.html',
        'explicacion': """
Tablero interactivo de la CNSC con las fases del concurso, la ponderación de las pruebas, las vacantes por departamento, las reglas de la entrevista y recomendaciones para inscribirse sin errores.

Es **orientador**: si algo no coincide, mandan el acuerdo y el Anexo Técnico.
""",
    },
    {
        'clave': 'd26-simulador', 'categoria': 'guia', 'orden': 2, 'fecha': '2026-11-09',
        'titulo': 'Simulador del proceso: a qué empleos puede aspirar (CNSC)',
        'enlace': f'{CNSC}/sites/default/files/2026-12/simulador_docentes_directivos_docentes_2026_20.html',
        'explicacion': """
Herramienta de la CNSC para consultar, con su título de pregrado:
- a qué empleos de la OPEC podría aspirar y dónde están las vacantes;
- cuánto podría obtener en la **valoración de antecedentes**;
- su posible ubicación en el escalafón con las tarifas de 2026.

Los resultados son **orientativos**: no reemplazan la verificación de requisitos mínimos ni la decisión de la CNSC.
""",
    },
    {
        'clave': 'd26-guia-pend', 'categoria': 'guia', 'orden': 3,
        'titulo': 'Guía de orientación de las pruebas escritas',
        'enlace': f'{PROCESO}?field_tipo_de_contenido_convocat_target_id=1410',
        'explicacion': """
La **guía de orientación al aspirante** explica la estructura de la prueba escrita y trae ejemplos de preguntas. La publica la CNSC (o el ICFES o la universidad contratada) **antes de la aplicación**.

> Al 21 de diciembre de 2026 la sección **Guías** del proceso seguía sin documentos: la guía de este concurso todavía no está publicada. Revise la sección **Guías** del proceso con frecuencia; cuando salga, aquí se actualizará la explicación.

Mientras tanto, estudie por los cuatro componentes que fija el Anexo Técnico: lectura crítica, razonamiento cuantitativo, competencias blandas, y saberes disciplinares y pedagógicos.
""",
    },
    {
        'clave': 'd-ejemplos-cnsc', 'categoria': 'guia', 'orden': 4,
        'titulo': 'Ejemplos oficiales de preguntas de concursos docentes anteriores (CNSC)',
        'enlace': 'https://historico.cnsc.gov.co/index.php/guias-601-a-623-de-2018-directivos-docentes-y-docentes-en-zonas-afectadas-por-el-conflicto-armado',
        'explicacion': """
En el **sitio histórico de la CNSC** están las guías de orientación de concursos docentes anteriores, entre ellas las de los **Procesos 601 a 623 de 2018** (directivos docentes y docentes en zonas afectadas por el conflicto). Entre sus archivos hay un anexo con **ejemplos de ítems** (preguntas de muestra con su respuesta).

## Para qué sirven
- Ver **cómo redacta** la CNSC un enunciado, un caso y sus opciones.
- Practicar la lectura de **casos situacionales** y de preguntas con contexto escolar.
- Comparar con las guías de otros procesos para ver qué cambia y qué se mantiene.

## Cuidado
- Son de **otros procesos**: la estructura, el número de preguntas y los componentes del concurso 2026 los fija su propio Anexo Técnico y la guía que se publique para él.
- mcolegio **no copia** esas preguntas: las enlaza para que las consulte en la fuente oficial.

## Cómo usarlos con la plataforma
1. Lea los ejemplos oficiales y fíjese en el tipo de pregunta.
2. Haga en mcolegio el **Simulacro tipo prueba escrita** (en la portada del curso, botón «Tipo prueba escrita»).
3. Revise las que falló con el porqué de cada opción y la guía del tema.
""",
    },
    {
        'clave': 'd-simulacros-web', 'categoria': 'guia', 'orden': 5,
        'titulo': 'Otros simulacros gratuitos en la web (no oficiales)',
        'enlace': 'https://www.acervodocente.co/concurso/preparacion',
        'explicacion': """
Además de los simulacros de mcolegio, en internet hay plataformas que ofrecen **práctica gratuita** (completa o de muestra) para el concurso docente 2026. **Ninguna es oficial**: la CNSC no publica las preguntas antes de la prueba.

## Algunas opciones (consultadas en diciembre de 2026)
- [Acervo Docente](https://www.acervodocente.co/concurso/preparacion): guía de preparación por cargo y simulacro diagnóstico gratuito.
- [Docentes1278](https://docentes1278.com/): noticias, perfiles del concurso y simulacro diagnóstico gratuito.
- [Simulacro de Edwin Ortiz](https://www.edwinortiz.net/herramientas/simulacro-concurso-docente/): simulacro gratuito con registro.
- [Fundales](https://fundales.com/): simulacro con cuenta gratuita; avisa que sus preguntas de juicio situacional son generadas con inteligencia artificial.
- [Simulacros Colombia](https://simulacroscolombia.com/): simulacros de juicio situacional por cargo.
- [Sabermas](https://sabermas.app/examen/ingreso_docente): unas 30 preguntas gratis al crear la cuenta.

## Antes de usarlas
- Desconfíe de quien diga que tiene **«las preguntas reales»** o un **«formato oficial»**: eso no es verificable.
- **Nunca** entregue su usuario o contraseña de **SIMO** a ninguna plataforma.
- Lea las condiciones: varias ofrecen una parte gratis y cobran el resto.
- Contraste lo que diga cualquier sitio con el **Anexo Técnico** y el **acuerdo de su entidad territorial**.

mcolegio no tiene relación con estos sitios ni responde por su contenido; los enlazamos como referencia.
""",
    },
    {
        'clave': 'd-conv-2016', 'categoria': 'guia', 'orden': 6, 'fecha': '2016-06-01',
        'titulo': 'Convocatoria pasada: concurso 2016 (Convocatorias 339 a 425 y Decreto 915 de 2016)',
        'enlace': 'https://www.funcionpublica.gov.co/eva/gestornormativo/norma.php?i=70453',
        'explicacion': """
En 2016 la CNSC convocó el concurso de **docentes, directivos docentes y líderes de apoyo** (Convocatorias N.° 339 a 425 de 2016). Las reglas de las pruebas venían del **Decreto 915 de 2016**, que modificó el Decreto 1075 de 2015.

## La prueba de aptitudes y competencias básicas en 2016 (art. 2.4.1.1.11)
- Era la **única prueba eliminatoria**, con un mínimo de **70/100 para docentes** y **80/100 para directivos docentes**.
- Debía contener, como mínimo: **1.** lectura crítica, **2.** razonamiento cuantitativo, **3.** valoración de competencias blandas como liderazgo, ética, trabajo en equipo y ciudadanía, y **4.** competencias pedagógicas para evaluar, formar y enseñar.
- Pesaba **no menos del 55 %** del concurso para docentes y **no menos del 45 %** para directivos.
- La **psicotécnica** era clasificatoria y pesaba **no más del 10 %** (docentes) y **no más del 15 %** (directivos).

## Qué cambió en 2026
Los cuatro componentes se mantienen, pero el Anexo Técnico 2026 fija mínimos de **60** (docentes) y **70** (directivos). Si se prepara con el modelo 2016, se está exigiendo un poco más.

## Practique con este modelo
En la portada del curso, escoja **«Modelo 2016 (Convocatorias 339 a 425)»** y pulse **«Tipo prueba escrita»**. Las preguntas son propias de mcolegio.
""",
    },
    {
        'clave': 'd-conv-2009', 'categoria': 'guia', 'orden': 7, 'fecha': '2009-05-09',
        'titulo': 'Convocatoria pasada: guía de orientación del concurso 2009 (CNSC-ICFES)',
        'enlace': 'https://www.mineducacion.gov.co/1621/articles-190397_archivo_pdf_guia.pdf',
        'explicacion': """
Es la **guía oficial para los aspirantes** del concurso docente de 2009, publicada por la CNSC (el archivo lo aloja el Ministerio de Educación). Tiene 137 páginas y trae **ejemplos de preguntas** de cada prueba.

## Cómo era la prueba escrita
El ICFES diseñaba y aplicaba **dos pruebas escritas**: la de **aptitudes y competencias básicas** y la **psicotécnica**. Después, la CNSC hacía la entrevista y la valoración de antecedentes.

La guía organiza las preguntas de muestra así:
- **Aptitudes:** aptitud numérica y aptitud verbal.
- **Psicotécnica.**
- **Pruebas básicas por área**, para preescolar, primaria y cada área de básica y media (de ciencias naturales a tecnología e informática, y en la media ciencias económicas y políticas, filosofía, física y química).

## Para qué le sirve hoy
- Ver ejemplos oficiales del estilo de las preguntas de aptitud y de saberes del área.
- Repasar los saberes de su área con preguntas de otra época, sabiendo que las normas y referentes cambiaron.

mcolegio **no copia** las preguntas de la guía: ábrala en el enlace oficial.

## Practique con este modelo
En la portada del curso, escoja **«Modelo 2009 (guía CNSC-ICFES)»** y pulse **«Tipo prueba escrita»**: aptitud numérica, aptitud verbal, saberes del área y juicio situacional, con preguntas propias de mcolegio.
""",
    },
    {
        'clave': 'd26-normas', 'categoria': 'normativa', 'orden': 1,
        'titulo': 'Normas que rigen el concurso',
        'enlace': f'{PROCESO}?field_tipo_de_contenido_convocat_target_id=65',
        'explicacion': """
Estas son las normas que citan los acuerdos y que conviene conocer:

- **Decreto Ley 1278 de 2002:** Estatuto de Profesionalización Docente. Define la carrera, el ingreso por concurso, el periodo de prueba y la evaluación.
- **Decreto 1075 de 2015:** Decreto Único Reglamentario del Sector Educación. Su capítulo sobre concursos (artículo 2.4.1.1.1 y siguientes, subrogado por el **Decreto 915 de 2016**) regula las etapas y las pruebas.
- **Resolución 3842 de 2022 del MEN:** manual de funciones, requisitos y competencias de docentes y directivos docentes. Allí están los **títulos válidos** para cada cargo y las competencias que se evalúan en la psicotécnica y la entrevista.
- **Ley 909 de 2004:** empleo público; de allí viene la **reserva de las pruebas**.
- **Ley 2418 de 2024:** reserva del 7 % de vacantes e inscripción gratuita para personas con discapacidad.
- **Ley 115 de 1994**, **Decreto 1290 de 2009**, **Ley 1620 de 2013** y **Decreto 1421 de 2017:** base de las preguntas pedagógicas y de gestión (vea las guías de estudio).
""",
    },
]

if __name__ == '__main__':
    destino = Path(__file__).resolve().parent / 'documentos_base.json'
    salida = [{**d, 'explicacion': d['explicacion'].strip() + '\n'} for d in DOCS]
    assert len({d['clave'] for d in salida}) == len(salida)
    destino.write_text(json.dumps(salida, ensure_ascii=False, indent=1), encoding='utf-8')
    print(len(salida), 'documentos')
