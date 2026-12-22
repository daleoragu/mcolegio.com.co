"""Guías de los temas que aún no tenían guía en el curso de matemáticas (y que comparten otros cursos):
razonamiento cuantitativo, problemas de matemáticas, normativa y juicio situacional.
Los datos de las normas salen del texto oficial guardado en concurso/datos/normas; ejemplos y casos son propios."""

GUIAS = [
    # --- Razonamiento cuantitativo ---------------------------------------------------------------------------------
    {
        'clave': 'cmn01', 'seccion': 'basicas', 'tema': 'Conteo y probabilidad',
        'titulo': 'Conteo y probabilidad: contar bien antes de calcular',
        'resumen': 'Principio de multiplicación, permutaciones, combinaciones y probabilidad con y sin reposición.',
        'contenido': """
## Lo esencial
- **Principio de multiplicación:** si una cosa se hace de m formas y otra de n formas, las dos juntas se hacen de m · n formas.
- **¿Importa el orden?** Si importa (cargos distintos, posiciones, claves) es una **permutación**. Si no importa (comités, grupos) es una **combinación**.
- Permutación de n elementos tomados de a r: n · (n − 1) · … (r factores). Combinación: la permutación dividida entre r!.

> **Ejemplo resuelto.** Entre 6 docentes se elige presidente, secretario y vocal: 6 · 5 · 4 = **120** maneras (el orden importa). Si solo se elige un comité de 3, sin cargos: 120 / (3 · 2 · 1) = **20** comités.

## Probabilidad
P(evento) = casos favorables / casos posibles, cuando todos los casos son igualmente probables.

- **Con reposición:** las extracciones son independientes; se multiplican probabilidades iguales.
- **Sin reposición:** la segunda probabilidad cambia porque hay un elemento menos.

> **Ejemplo resuelto.** Bolsa con 3 rojas y 2 azules. Dos rojas **con** reposición: 3/5 · 3/5 = **9/25**. Dos rojas **sin** reposición: 3/5 · 2/4 = **6/20 = 3/10**.

## Trampas frecuentes
- Usar permutación cuando el orden no importa (y contar el mismo comité varias veces).
- Olvidar que sin reposición cambian el numerador y el denominador.
- Sumar probabilidades de eventos que deben ocurrir juntos (se multiplican) o multiplicar eventos excluyentes (se suman).
""",
    },
    {
        'clave': 'cmn02', 'seccion': 'basicas', 'tema': 'Interpretación de tablas',
        'titulo': 'Interpretar tablas y datos de resultados',
        'resumen': 'Promedios combinados, cambios en porcentaje y puntos porcentuales, y conjuntos con intersección.',
        'contenido': """
Muchas preguntas presentan resultados de un colegio en una tabla o un texto corto. La clave es leer **qué representa cada número** antes de operar.

## Promedio de dos grupos
El promedio de todos no es el promedio de los promedios: hay que **ponderar** por el número de estudiantes.

> **Ejemplo resuelto.** 9A: 30 estudiantes, promedio 62. 9B: 20 estudiantes, promedio 72. Promedio de noveno = (30 · 62 + 20 · 72) / 50 = (1860 + 1440) / 50 = **66** (no 67).

## Puntos porcentuales y porcentaje de cambio
De 40 % a 45 % hay un aumento de **5 puntos porcentuales**, que es un **12,5 %** de aumento relativo (5/40). De 45 % a 54 % hay 9 puntos, un 20 % relativo.

## Dos características a la vez
Use la fórmula |A ∪ B| = |A| + |B| − |A ∩ B| o un diagrama de Venn.

> **Ejemplo resuelto.** 200 familias: 120 con computador, 90 con internet, 50 con ambos. Tienen al menos uno: 120 + 90 − 50 = 160. **Ninguno: 40**.

## Antes de responder
- Lea títulos, unidades y notas al pie de la tabla.
- Revise si la afirmación habla de cantidades o de porcentajes.
- Descarte las opciones que concluyen más de lo que los datos permiten (causas, predicciones seguras).

## Trampas frecuentes
- Promediar promedios de grupos de distinto tamaño.
- Confundir puntos porcentuales con porcentaje de cambio.
- Sumar A y B sin restar la intersección.
""",
    },
    # --- Saberes de matemáticas --------------------------------------------------------------------------------------
    {
        'clave': 'cmn03', 'seccion': 'disciplinar', 'tema': 'Problemas de matemáticas', 'rutas': ['matematicas'],
        'titulo': 'Resolver problemas: unidades, modelo y verificación',
        'resumen': 'Un método de cuatro pasos y el manejo de conversiones de unidades que más se preguntan.',
        'contenido': """
## Un método de cuatro pasos
1. **Comprender:** qué se pregunta, qué datos hay y en qué unidades están.
2. **Planear:** qué operación o modelo relaciona los datos (proporción, área, ecuación).
3. **Ejecutar:** calcular con unidades coherentes.
4. **Verificar:** ¿el resultado es razonable? ¿responde exactamente lo que se pregunta?

## Conversiones que debe dominar
- 1 L = 1 dm³ = **1000 cm³** (1 mL = 1 cm³).
- 1 m² = 10 000 cm²; 1 m³ = 1 000 000 cm³.
- 1 km = 1000 m; 1 h = 60 min = 3600 s.

> **Ejemplo resuelto.** Una jarra tiene 1,2 L de jugo y los vasos son de 150 cm³. 1,2 L = 1200 cm³; 1200 / 150 = **8 vasos** completos.

> **Ejemplo resuelto.** Un salón de 8 m por 6 m se va a cubrir con baldosas de 40 cm por 40 cm. Área del salón: 48 m² = 480 000 cm². Cada baldosa: 1600 cm². Se necesitan 480 000 / 1600 = **300 baldosas**.

## Cuando la respuesta debe ser entera
Si se pregunta por vasos completos, buses necesarios o cajas llenas, decida si se redondea hacia abajo (lo que alcanza) o hacia arriba (lo que se necesita para cubrir todo).

## Trampas frecuentes
- Operar con unidades distintas (litros con cm³, metros con centímetros).
- Convertir áreas multiplicando por 100 en vez de por 10 000.
- Dar el resultado de un paso intermedio en lugar del que se pregunta.
""",
    },
    # --- Normativa ---------------------------------------------------------------------------------------------------
    {
        'clave': 'cmn04', 'seccion': 'normativa', 'tema': 'Evaluación y promoción (Decreto 1290)',
        'titulo': 'Evaluación y promoción: el Decreto 1290 de 2009',
        'resumen': 'Escala nacional, el SIEE, promoción anticipada, cupo garantizado y reclamaciones.',
        'contenido': """
## La escala nacional (art. 5)
Desempeño **superior, alto, básico y bajo**. Cada colegio adopta su propia escala, pero debe expresar su equivalencia con la nacional para facilitar la movilidad de los estudiantes. Básico es superar los desempeños necesarios; bajo, no superarlos.

## El sistema institucional de evaluación, SIEE (art. 4)
Debe contener, entre otros: criterios de evaluación y promoción; la escala y su equivalencia; estrategias de valoración integral; acciones de seguimiento; autoevaluación de los estudiantes; estrategias de apoyo; periodicidad y estructura de los informes; y **las instancias y mecanismos de reclamación**.

## Cómo se crea (art. 8)
Se define, se socializa con la comunidad, **lo aprueba el consejo directivo** con acta, se incorpora al PEI y se divulga junto con sus mecanismos de reclamación.

## Promoción (arts. 6 y 7)
- Cada colegio fija sus criterios de promoción y el porcentaje de asistencia que incide.
- Si un estudiante no es promovido, **se le garantiza el cupo**.
- **Promoción anticipada:** en el primer período, el consejo académico, con consentimiento de los padres, la recomienda ante el consejo directivo, que decide y la consigna en su acta.

> **Caso.** En febrero, una familia pide que su hija pase de grado por su rendimiento superior. Lo correcto: el consejo académico estudia el caso con el consentimiento de los padres y recomienda al consejo directivo.

## Trampas frecuentes
- Creer que el decreto fija una escala numérica nacional (la numérica la define cada colegio).
- Pensar que el consejo académico aprueba el SIEE (lo aprueba el consejo directivo).
- Negar el cupo a un estudiante no promovido.
""",
    },
    {
        'clave': 'cmn05', 'seccion': 'normativa', 'tema': 'PEI y gobierno escolar',
        'titulo': 'El PEI y el gobierno escolar',
        'resumen': 'Artículo 73 de la Ley 115, cómo se adopta el PEI y quiénes forman el gobierno escolar.',
        'contenido': """
## El PEI (Ley 115, art. 73)
Para lograr la formación integral, cada establecimiento elabora y pone en práctica un **Proyecto Educativo Institucional** que especifica, entre otros, los principios y fines, los recursos docentes y didácticos, la estrategia pedagógica, el reglamento para docentes y estudiantes y el sistema de gestión.

## Cómo se adopta (Decreto 1860, art. 15)
1. **Formulación y deliberación:** el consejo directivo convoca grupos con participación equitativa de los estamentos.
2. **Adopción:** el **consejo directivo, en consulta con el consejo académico**, revisa la propuesta y la integra en un todo coherente.

## El gobierno escolar (Ley 115, arts. 142 a 145)
- En los colegios del Estado lo forman el **rector, el consejo directivo y el consejo académico**. Los privados lo establecen en su reglamento.
- **Consejo directivo:** el rector, que lo preside; dos representantes de los docentes; dos de los padres; uno de los estudiantes del último grado; uno de los exalumnos y uno del sector productivo.
- **Consejo académico:** los directivos docentes y **un docente por cada área o grado**.
- Los representantes se eligen para **períodos anuales** (Decreto 1860, art. 20).

> **Caso.** Los seis docentes de ciencias naturales piden entrar todos al consejo académico. No procede: el área tiene un representante.

## Trampas frecuentes
- Confundir quién adopta el PEI (consejo directivo) con quién estudia el currículo (consejo académico).
- Creer que todos los docentes integran el consejo académico.
- Olvidar que el representante estudiantil al consejo directivo cursa el último grado que ofrece el colegio.
""",
    },
    {
        'clave': 'cmn06', 'seccion': 'normativa', 'tema': 'Mapa normativo',
        'titulo': 'Mapa normativo: qué norma resuelve cada pregunta',
        'resumen': 'Un mapa de las normas que más se cruzan en el aula y cómo ubicar cada caso en la figura correcta.',
        'contenido': """
Muchas preguntas no piden un artículo exacto, sino **ubicar el caso en la norma o figura correcta**. Este mapa le ayuda.

## El mapa
- **Constitución de 1991:** derechos fundamentales; art. 67 (educación) y art. 68 (libertad de enseñanza, participación).
- **Ley 115 de 1994:** fines (art. 5), áreas obligatorias (art. 23), enseñanzas obligatorias (art. 14), PEI (art. 73), gobierno escolar (arts. 142 a 145).
- **Decreto 1860 de 1994:** PEI, gobierno escolar y **proyectos pedagógicos** (art. 36).
- **Ley 715 de 2001:** competencias y recursos; funciones del rector.
- **Decreto 1075 de 2015:** el decreto único que compila los reglamentos del sector (evaluación, inclusión, convivencia, fondos, Cátedra de la Paz…).
- **Decreto 1290 de 2009:** evaluación y promoción. **Decreto 1421 de 2017:** inclusión y PIAR.
- **Ley 1620 de 2013:** convivencia escolar. **Ley 1098 de 2006:** infancia y adolescencia.
- **Decreto Ley 1278 de 2002:** estatuto docente.

## Casos típicos
> **Proyecto interdisciplinario.** Matemáticas y ciencias montan un proyecto de reciclaje en el que se registran y grafican datos: encaja como **proyecto pedagógico** (Decreto 1860, art. 36), que integra varias áreas.

> **Cátedra de la Paz.** Según el Decreto 1038 de 2015 (compilado en el Decreto 1075), se incorpora al plan de estudios adscrita a ciencias sociales, ciencias naturales y educación ambiental, o ética y valores, y debe desarrollar **al menos dos** temáticas de la lista. Un acto cívico anual no la cumple.

> **Justificar una unidad.** Una unidad de estadística con datos del barrio puede apoyarse en los fines de la educación del art. 5 de la Ley 115, por ejemplo la adquisición de conocimientos científicos y técnicos.

## Trampas frecuentes
- Citar una ley derogada o un decreto ya compilado como si estuviera suelto.
- Confundir el área obligatoria (art. 23) con la enseñanza obligatoria que se cumple con proyectos (art. 14).
""",
    },
    # --- Juicio situacional ------------------------------------------------------------------------------------------
    {
        'clave': 'cmn07', 'seccion': 'situacional', 'tema': 'Decisiones en el aula y el colegio',
        'titulo': 'Decidir bien en el aula y en el colegio',
        'resumen': 'Cómo elegir la mejor opción en el juicio situacional: estudiantes primero, norma y espacios institucionales.',
        'contenido': """
## Tres preguntas para elegir
1. **¿Pone en el centro el aprendizaje y los derechos de los estudiantes?**
2. **¿Se ajusta a la norma y al PEI?** (SIEE, manual de convivencia, plan de estudios).
3. **¿Usa los espacios institucionales?** (área, consejo académico, comité de convivencia), sin saltarse el conducto regular.

La mejor opción suele ser **la que actúa, dialoga y documenta**; las peores, las que evaden, castigan sin proceso o deciden solas lo que corresponde a un órgano colegiado.

## Casos típicos
> **Pruebas externas.** Un colega propone trabajar solo ejercicios mecánicos porque eso sale en las pruebas. Mejor respuesta: proponer problemas en contexto que desarrollen comprensión y además preparen para las pruebas, acordándolo en el área.

> **Trabajo en parejas.** Un estudiante resuelve todo y el otro copia. Para aprovechar la zona de desarrollo próximo: asignar roles y pedir que quien domina explique y que el compañero resuelva con su apoyo.

> **Retroalimentación a una docente.** Buena relación con el grupo, pero 50 minutos de exposición sin verificar comprensión: reconocer lo positivo y acordar estrategias concretas de verificación (preguntas, salidas de clase).

> **Manual discriminatorio.** Un artículo sanciona solo a parejas del mismo sexo: no se aplica, porque vulnera la igualdad; se propone su ajuste por la vía de participación.

## Trampas frecuentes
- Elegir la opción más rápida en lugar de la más formativa.
- Tomar decisiones que corresponden al consejo directivo o académico.
""",
    },
    {
        'clave': 'cmn08', 'seccion': 'situacional', 'tema': 'Diálogo con las familias',
        'titulo': 'Diálogo con las familias',
        'resumen': 'Escuchar, informar con evidencias, acordar compromisos y mostrar el conducto regular.',
        'contenido': """
## La secuencia que funciona
1. **Escuchar** y reconocer la preocupación, sin ponerse a la defensiva.
2. **Informar con evidencias:** trabajos, criterios del SIEE, registros de seguimiento.
3. **Acordar compromisos** de la familia, del estudiante y del docente, por escrito.
4. Si no hay acuerdo, **explicar el conducto regular** de reclamación.

## La familia también tiene deberes
La Ley 1620 de 2013 (art. 22) pide a la familia, entre otras cosas, acompañar de forma permanente el proceso pedagógico y participar en la revisión del manual de convivencia por las instancias del PEI.

> **Caso.** Un padre llega molesto, sin cita, porque su hija perdió matemáticas. Mejor respuesta: atenderlo con respeto o acordar una cita cercana, revisar con él las evidencias y pactar un plan de apoyo.

> **Caso.** Una madre pide que a su hijo con discapacidad no lo evalúen para que pase. Mejor respuesta: explicar que la evaluación es un derecho y que se hace con los ajustes del PIAR, no eliminándola.

## Lo que hay que evitar
- Discutir delante del estudiante o de otras familias.
- Prometer lo que no depende del docente o cambiar una nota sin razones.
- Comparar con otros estudiantes o revelar sus datos.

## Trampas frecuentes
- Elegir la opción que remite de inmediato a rectoría sin intentar el diálogo.
- Elegir la opción que complace a la familia contra los criterios del SIEE.
""",
    },
    {
        'clave': 'cmn09', 'seccion': 'situacional', 'tema': 'Evaluación y reclamos',
        'titulo': 'Reclamos sobre evaluación y promoción',
        'resumen': 'El conducto regular, los derechos del estudiante y el consejo directivo como instancia final.',
        'contenido': """
## Lo que dice el Decreto 1290 de 2009
- El SIEE debe fijar **las instancias, procedimientos y mecanismos de atención y resolución de reclamaciones** (art. 4, num. 10).
- El colegio debe **divulgar** esos procedimientos (art. 8, num. 6).
- El estudiante tiene derecho a **conocer sus resultados y recibir oportunamente respuestas** a sus inquietudes (art. 12, num. 3).
- El establecimiento, **a través del consejo directivo**, sirve de instancia para decidir reclamaciones sobre evaluación o promoción (art. 11, num. 7).

## El conducto regular, en la práctica
1. El docente de la asignatura.
2. El director de grupo o la coordinación.
3. La comisión o instancia que fije el SIEE.
4. El consejo directivo.

> **Caso.** Una estudiante cree que su examen final está mal calificado. El coordinador la orienta a hablar primero con el docente, con el examen y los criterios a la vista; si no hay acuerdo, sigue las instancias del SIEE.

## Buenas prácticas del docente
- Dar a conocer los criterios desde el inicio del período.
- Devolver los trabajos calificados con retroalimentación.
- Responder por escrito cuando el reclamo es formal.

## Trampas frecuentes
- Ir directamente al consejo directivo sin agotar las instancias previas.
- Que el coordinador cambie una nota por su cuenta.
- Responder que las notas no se discuten.
""",
    },
    {
        'clave': 'cmn10', 'seccion': 'situacional', 'tema': 'Inclusión en situaciones reales',
        'titulo': 'Inclusión en situaciones reales',
        'resumen': 'PIAR fuera de tiempo, ajustes razonables sin esperar apoyos y evaluación con ajustes.',
        'contenido': """
## Lo que no se negocia (Decreto 1421 de 2017)
- El **PIAR** lo lideran los docentes de aula con el docente de apoyo, la familia y el estudiante; se elabora en el **primer trimestre** y se actualiza cada año.
- Si el estudiante llega tarde, hay **no más de 30 días** para elaborarlo y firmar el acta de acuerdo.
- El PIAR complementa el **Diseño Universal de los Aprendizajes (DUA)** y sus requerimientos van al plan de mejoramiento institucional.

## Casos típicos
> **Llega en agosto.** Una estudiante con discapacidad auditiva llega trasladada. No vale decir que el plazo del primer trimestre ya pasó: hay 30 días para su PIAR.

> **Sin docente de apoyo todavía.** Sofía tiene baja visión y el apoyo llega el mes siguiente. El docente no espera: amplía los gráficos, la ubica cerca, usa material en relieve o digital con zoom.

> **Evaluación con ajustes.** El PIAR de Julián prioriza proporcionalidad con material concreto. En la evaluación de funciones lineales, se evalúa lo priorizado, con los apoyos acordados, y no se le aplica la prueba estándar sin cambios.

> **No evaluar no es incluir.** Excluir a un estudiante de la evaluación vulnera su derecho; lo correcto es evaluar con ajustes.

## Del aula a la institución
Si la autoevaluación muestra que el plan de estudios no está articulado con los DBA, el ajuste curricular se trabaja en el área y en el consejo académico, con participación, no por decisión de una sola persona.

## Trampas frecuentes
- Esperar al docente de apoyo para empezar los ajustes.
- Confundir ajuste razonable con bajar el nivel para todos.
""",
    },
    {
        'clave': 'cmn11', 'seccion': 'situacional', 'tema': 'Trabajo con docentes y colegas',
        'titulo': 'Trabajo con docentes y colegas',
        'resumen': 'Diálogo directo, acuerdos de área, conducto regular y colaboración entre pares.',
        'contenido': """
## La secuencia que suele ser correcta
1. **Hablar directamente** con el colega, con respeto y en privado.
2. Llevar el tema a la **reunión de área** para acordar criterios comunes.
3. Si persiste, acudir a la **coordinación** por el conducto regular.

## Señales de una buena respuesta
- Pone en el centro el **aprendizaje de los estudiantes** y la equidad en la evaluación.
- Usa los espacios institucionales: área, consejo académico.
- **No expone ni desautoriza** a ningún colega frente a los estudiantes o las familias.

> **Caso.** Dos docentes de séptimo evalúan el mismo tema con criterios muy distintos. Mejor respuesta: conversar y proponer criterios comunes en el área, para que los estudiantes de los dos cursos sean evaluados con equidad.

> **Caso.** Un estudiante critica en clase la forma de enseñar de otro docente. Mejor respuesta: escucharlo sin desautorizar al colega y orientarlo a dialogar con él o con su director de grupo.

## Colaborar, no competir
- Compartir planeaciones, materiales y bancos de preguntas.
- Observar clases entre pares con un propósito de mejora acordado.
- Participar en comunidades de aprendizaje del área.

## Trampas frecuentes
- Quejarse por escrito ante la rectoría como primer paso.
- No hacer nada con el argumento de la autonomía docente cuando afecta la equidad.
- Comentar el desacuerdo con los estudiantes.
""",
    },
]
