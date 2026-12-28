"""Lectura de 8.° y 9.° (e9): 15 textos propios, 6 preguntas cada uno (L, L, I, I, C, C).
Tipo de texto: 0 = literario, 1 = informativo, 2 = argumentativo. La primera opción es la correcta."""

TEXTOS = [
    # ---------------------------------------------------------------- Textos literarios
    (0, 'La maleta', """
Mi abuelo llegó a Medellín en 1962 con una maleta de cartón y una dirección escrita en un papel. La dirección era de un primo que, cuando por fin lo encontró, ya se había mudado.

Durmió tres noches en la terminal. Trabajó cargando bultos en la plaza de mercado, después en una ferretería, y años más tarde abrió la suya. Nunca habló mucho de esos días. Cuando alguien le preguntaba, sonreía y decía: «Uno no llega a una ciudad; la ciudad lo va dejando entrar».

Cuando murió, encontramos la maleta debajo de su cama. Adentro no había nada. Mi madre lloró al verla vacía. Yo entendí que mi abuelo no la había guardado por lo que tenía, sino por lo que le había costado llenarla de otra manera.
""", [
        ('L', '¿En qué año llegó el abuelo a Medellín?', ['1962.', '1926.', '1972.', '1952.'],
         'La primera oración lo dice.', 'Lee la primera oración.'),
        ('L', '¿Dónde durmió las primeras noches?', ['En la terminal.', 'Donde el primo.', 'En la ferretería.', 'En la plaza de mercado.'],
         'Dice: «Durmió tres noches en la terminal».', 'Lee el segundo párrafo.'),
        ('I', '¿Qué significa «la ciudad lo va dejando entrar»?', ['Que adaptarse a un lugar nuevo es un proceso lento.',
                                                                    'Que hay que pagar un permiso para poder vivir en la ciudad.',
                                                                    'Que las ciudades grandes tienen puertas que se cierran de noche.', 'Que Medellín era una ciudad pequeña en esa época.'],
         'La frase sugiere que la integración ocurre poco a poco, con esfuerzo.', 'Piensa en todo lo que vivió antes de tener su ferretería.'),
        ('I', '¿Por qué el narrador dice que la maleta se llenó «de otra manera»?', ['Porque se llenó de esfuerzo, trabajo y logros, no de objetos.',
                                                                                     'Porque la usó después para guardar ropa nueva que compró en Medellín.', 'Porque la usaban en la ferretería para guardar herramientas.',
                                                                                     'Porque estaba llena de cartas del primo que nunca encontró.'],
         'La maleta vacía simboliza todo lo que el abuelo construyó desde cero.', 'Relaciona la maleta con la historia del abuelo.'),
        ('C', '¿Qué función cumple la maleta en el relato?', ['Es un símbolo del origen humilde y del camino recorrido.',
                                                              'Es solo un objeto viejo que nadie se atrevió a botar.', 'Es una pista de un misterio que la familia debe resolver al final.',
                                                              'Es un regalo que el abuelo le había prometido a la madre.'],
         'El narrador le da un significado que va más allá del objeto.', 'Lee la última oración.'),
        ('C', '¿Qué diferencia hay entre la reacción de la madre y la del narrador?', ['La madre se conmueve; el narrador interpreta el sentido de la maleta.',
                                                                                         'Ambos se ríen al recordar cómo llegó el abuelo a la ciudad.', 'La madre decide botar la maleta y el narrador prefiere guardarla para siempre.',
                                                                                         'El narrador llora en silencio y la madre no muestra ninguna emoción.'],
         'La madre llora; el narrador entiende por qué el abuelo la guardaba.', 'Compara las dos últimas oraciones.'),
    ]),
    (0, 'Microcuento: el espejo', """
Todas las mañanas, Daniela le preguntaba al espejo si era bonita. El espejo, que era honesto, solo le mostraba lo que había.

Un día no le preguntó nada. Se lavó la cara, se peinó deprisa y salió corriendo porque tenía una exposición sobre los volcanes que llevaba semanas preparando.

Esa tarde volvió feliz. Pasó frente al espejo y ni lo miró. El espejo, por primera vez, sintió que no hacía falta.
""", [
        ('L', '¿Qué le preguntaba Daniela al espejo?', ['Si era bonita.', 'Qué hora era.', 'Cómo le iría en la exposición.', 'Dónde estaba el peine.'],
         'La primera oración lo dice.', 'Lee la primera oración.'),
        ('L', '¿Sobre qué era la exposición?', ['Sobre los volcanes.', 'Sobre los espejos.', 'Sobre la belleza.', 'Sobre los ríos.'],
         'Dice: «una exposición sobre los volcanes».', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué Daniela volvió feliz?', ['Porque le fue bien en algo en lo que se había esforzado.', 'Porque el espejo por fin le dijo que era bonita.',
                                                 'Porque no tuvo clase y pudo quedarse a descansar en la casa.', 'Porque compró un espejo nuevo que la hacía ver mejor.'],
         'Había preparado la exposición por semanas; su alegría viene de ese logro.', '¿Qué hizo Daniela ese día?'),
        ('I', '¿Qué sugiere que el espejo «sintió que no hacía falta»?', ['Que Daniela ya no necesitaba su aprobación para sentirse bien.',
                                                                         'Que el espejo se rompió de tanto que Daniela le preguntaba lo mismo.', 'Que Daniela era fea y el espejo prefería no mostrársela.',
                                                                         'Que el espejo estaba triste porque nadie lo limpiaba.'],
         'Su seguridad ya no dependía de la apariencia.', 'Compara el comienzo y el final.'),
        ('C', '¿Qué tema plantea el microcuento?', ['La autoestima que nace de lo que hacemos y no solo de la apariencia.',
                                                     'La importancia de tener un espejo honesto en la casa.', 'Cómo se forman los volcanes, tema de la exposición de Daniela.',
                                                     'La puntualidad para llegar a tiempo a las exposiciones del colegio.'],
         'El cambio de Daniela muestra otra fuente de valor personal.', 'Piensa en qué cambió en Daniela.'),
        ('C', '¿Qué recurso usa el autor al darle sentimientos al espejo?', ['Personificación, para mostrar el cambio desde otro punto de vista.',
                                                                            'Una metáfora sobre el agua que refleja la cara de Daniela.', 'Una comparación con «como» entre el espejo y una amiga de Daniela.',
                                                                            'Un dato científico sobre cómo los espejos reflejan la luz.'],
         'El espejo siente: es un objeto personificado.', '¿Los espejos sienten?'),
    ]),
    (0, 'Poema: Barrio', """
Mi barrio no sale en las postales:
tiene cables cruzados como letras sin terminar,
una tienda que fía hasta el viernes,
y un perro que cuida a todos sin que nadie se lo pida.

Aquí la lluvia baja por las escaleras
como si también viniera de trabajar.
Aquí las señoras se saludan de balcón a balcón
y se cuentan la vida en dos minutos.

Que digan lo que quieran los noticieros:
yo sé que en estas calles empinadas
también se aprende a subir.
""", [
        ('L', '¿Hasta cuándo fía la tienda?', ['Hasta el viernes.', 'Hasta fin de mes.', 'Hasta el lunes.', 'No fía.'],
         'El verso dice: «una tienda que fía hasta el viernes».', 'Lee la primera estrofa.'),
        ('L', '¿Cómo se saludan las señoras?', ['De balcón a balcón.', 'Por teléfono.', 'En la tienda.', 'En la iglesia, los domingos.'],
         'Lo dice la segunda estrofa.', 'Lee la segunda estrofa.'),
        ('I', '¿Qué figura hay en «la lluvia baja por las escaleras como si también viniera de trabajar»?', ['Una comparación que humaniza la lluvia.',
                                                                                                           'Una pregunta retórica sobre el clima del barrio.', 'Una enumeración de datos sobre las lluvias de la ciudad.',
                                                                                                           'Una rima consonante entre la lluvia y el trabajo.'],
         '«Como si» introduce una comparación y le atribuye a la lluvia algo humano.', 'Busca la palabra «como».'),
        ('I', '¿Qué doble sentido tiene «en estas calles empinadas también se aprende a subir»?', ['Subir las calles y salir adelante en la vida.',
                                                                                                   'Subir escaleras en la mañana y bajar rampas en la tarde.',
                                                                                                   'Subir a un bus en la esquina y bajar en el centro.', 'Aprender a escalar montañas desde pequeños.'],
         'Las calles son literalmente empinadas, y «subir» también significa progresar.', 'Piensa en el sentido literal y en el figurado.'),
        ('C', '¿Contra qué imagen del barrio reacciona la voz poética?', ['La que dan los noticieros, que solo muestran lo negativo.',
                                                                         'La de los turistas que lo visitan cada año y no conocen a sus vecinos.',
                                                                         'La de los vecinos que quisieran irse a vivir a otro lugar.', 'La del perro que cuida las calles sin que nadie se lo pida.'],
         '«Que digan lo que quieran los noticieros» muestra una respuesta a otra visión del barrio.', 'Lee la última estrofa.'),
        ('C', '¿Qué valor destaca el poema en la comunidad?', ['La solidaridad y la cercanía entre vecinos.', 'La riqueza económica de las familias del barrio.',
                                                               'La tranquilidad del silencio en las calles empinadas.', 'La belleza de los cables cruzados como letras.'],
         'La tienda que fía, el perro que cuida y los saludos muestran solidaridad.', 'Revisa los detalles de las dos primeras estrofas.'),
    ]),
    (0, 'Fragmento de diario', """
*Diario de un estudiante imaginado.*

**Lunes.** Hoy en el colegio anunciaron que el grado noveno hará un intercambio con un colegio de La Guajira. Vendrán diez estudiantes wayuu durante una semana. Me tocó recibir a uno en mi casa. Mi mamá dice que hay que arreglar el cuarto. Yo no sé de qué vamos a hablar.

**Jueves.** Se llama Jasay. Habla wayuunaiki y español. Al principio hablamos poco. Hoy le mostré cómo se juega «Stop» y él me enseñó palabras en su lengua. Se ríe de cómo las pronuncio.

**Domingo.** Jasay se fue. Me regaló una mochila tejida por su tía y me explicó que cada figura tiene un significado. Le di mi cuaderno de dibujos. No pensé que una semana pudiera cambiar tanto lo que uno cree saber de los demás.
""", [
        ('L', '¿De dónde vienen los estudiantes del intercambio?', ['De La Guajira.', 'Del Amazonas.', 'De San Andrés.', 'Del Cauca.'],
         'La entrada del lunes lo dice.', 'Lee la entrada del lunes.'),
        ('L', '¿Qué le regaló Jasay al narrador?', ['Una mochila tejida.', 'Un cuaderno de dibujos.', 'Un libro.', 'Un juego.'],
         'La entrada del domingo lo dice.', 'Lee la entrada del domingo.'),
        ('I', '¿Cómo se sentía el narrador el lunes?', ['Inseguro sobre cómo sería la convivencia.', 'Muy confiado, porque ya conocía la cultura wayuu.',
                                                        'Enojado con su mamá por tener que arreglar el cuarto.', 'Aburrido porque el intercambio duraba toda una semana.'],
         'Dice: «Yo no sé de qué vamos a hablar».', 'Lee la última oración del lunes.'),
        ('I', '¿Qué muestra el intercambio de regalos?', ['Que construyeron una amistad.', 'Que estaban obligados a cambiar regalos por el colegio.',
                                                          'Que todavía no se conocían bien al final de la semana.', 'Que se pelearon y querían reconciliarse.'],
         'Cada uno entrega algo personal y valioso.', '¿Qué significado tienen los regalos?'),
        ('C', '¿Qué reflexión hace el narrador al final?', ['Que convivir con otros cambia los prejuicios que tenemos.',
                                                            'Que una semana es muy poco tiempo para conocer a alguien de otra región.', 'Que hay que arreglar el cuarto cada vez que llega una visita.',
                                                            'Que el wayuunaiki es una lengua muy difícil de pronunciar.'],
         'Reconoce que cambió lo que creía saber de los demás.', 'Lee la última oración.'),
        ('C', '¿Por qué la forma de diario es adecuada para este texto?', ['Porque permite ver cómo cambian los sentimientos día a día.',
                                                                          'Porque es un texto científico que registra datos de un experimento.', 'Porque da instrucciones para organizar un intercambio entre colegios.',
                                                                          'Porque es una noticia publicada en el periódico del colegio.'],
         'Las entradas fechadas muestran la evolución del narrador.', 'Compara el lunes con el domingo.'),
    ]),
    (0, 'Cuento: la apuesta', """
Felipe y Nicolás apostaron quién aguantaba más tiempo sin usar el celular. El que perdiera lavaría los platos un mes.

El primer día fue fácil. El segundo, Felipe sintió que el bolsillo le pesaba sin el teléfono; Nicolás revisaba la hora en el reloj de la cocina cada diez minutos. Al tercer día, Felipe sacó del armario una guitarra con dos cuerdas rotas. Nicolás empezó a leer un libro de misterio que su tía le había regalado hacía dos años.

Al séptimo día, su madre los encontró en la sala: Felipe tocaba mal una canción y Nicolás le leía en voz alta el capítulo final. Ninguno recordaba la apuesta. Esa noche, los platos los lavaron juntos.
""", [
        ('L', '¿Qué apostaron los hermanos?', ['Quién aguantaba más sin usar el celular.', 'Quién leía más libros durante las vacaciones.',
                                               'Quién tocaba mejor la guitarra del armario.', 'Quién lavaba más platos sin quejarse.'],
         'La primera oración lo dice.', 'Lee la primera oración.'),
        ('L', '¿Qué hizo Nicolás al tercer día?', ['Empezó a leer un libro de misterio.', 'Tocó la guitarra de cuerdas rotas.', 'Usó el celular a escondidas.', 'Lavó los platos para ganar la apuesta.'],
         'Lo dice el segundo párrafo.', 'Lee el segundo párrafo.'),
        ('I', '¿Qué revela que Felipe sintiera que «el bolsillo le pesaba»?', ['Que extrañaba el celular aunque no lo tuviera.',
                                                                              'Que tenía monedas sueltas en el bolsillo del pantalón.', 'Que estaba enfermo y le dolía todo el cuerpo.', 'Que tenía otro celular guardado en secreto.'],
         'Es una forma de expresar la ansiedad por la ausencia del teléfono.', '¿Qué faltaba en el bolsillo?'),
        ('I', '¿Por qué ninguno recordaba la apuesta al final?', ['Porque encontraron actividades que disfrutaban juntos.',
                                                                  'Porque los dos se enfermaron y olvidaron todo lo que pasó.', 'Porque la mamá canceló la apuesta desde el segundo día.',
                                                                  'Porque los dos perdieron y prefirieron no hablar más del tema.'],
         'La guitarra y el libro ocuparon su tiempo y su atención.', 'Lee el último párrafo.'),
        ('C', '¿Qué sentido tiene que lavaran los platos juntos?', ['Que la competencia se transformó en colaboración.',
                                                                    'Que los dos perdieron la apuesta al mismo tiempo.', 'Que la mamá los castigó por haber apostado.',
                                                                    'Que no había más platos sucios en la casa.'],
         'Ya no se trata de ganar, sino de compartir.', 'Compara la apuesta del inicio con el final.'),
        ('C', '¿Qué critica sutilmente el cuento?', ['La dependencia del celular, que nos aleja de otras experiencias.',
                                                     'Los libros de misterio, que distraen a los jóvenes de sus deberes.', 'Las guitarras viejas que se guardan sin cuerdas.', 'Lavar los platos como castigo para los hijos.'],
         'Sin el celular, los hermanos descubren otras actividades y se acercan.', '¿Qué apareció cuando dejaron el celular?'),
    ]),
    # ---------------------------------------------------------------- Textos informativos
    (1, 'El cambio climático en Colombia', """
El cambio climático es la alteración del clima del planeta durante largos periodos, causada principalmente por el aumento de gases de efecto invernadero, como el dióxido de carbono, que se liberan al quemar petróleo, carbón y gas, y al talar bosques.

En Colombia sus efectos ya se notan. Los glaciares de alta montaña se han reducido de manera notable en las últimas décadas, y varios han desaparecido. En la costa, el aumento del nivel del mar amenaza playas y viviendas. Además, las lluvias se han vuelto más irregulares: hay temporadas de sequía más largas y aguaceros más intensos.

Para enfrentarlo se habla de dos tipos de acciones: la mitigación, que busca reducir las emisiones, y la adaptación, que busca prepararse para los cambios que ya son inevitables, como construir reservorios de agua o proteger los manglares.
""", [
        ('L', '¿Qué causa principalmente el cambio climático, según el texto?', ['El aumento de gases de efecto invernadero.',
                                                                                 'Las erupciones volcánicas más frecuentes.', 'Los terremotos en las zonas de montaña.', 'Los cambios en la órbita de la luna.'],
         'La primera oración lo explica.', 'Lee el primer párrafo.'),
        ('L', '¿Qué ha pasado con los glaciares de Colombia?', ['Se han reducido y varios han desaparecido.', 'Han crecido por el aumento de las lluvias.',
                                                               'Se han mantenido iguales en los últimos años.', 'Se han desplazado hacia zonas más bajas.'],
         'El segundo párrafo lo dice.', 'Lee el segundo párrafo.'),
        ('I', '¿Proteger los manglares es una acción de mitigación o de adaptación, según el texto?', ['De adaptación.', 'De mitigación.',
                                                                                                       'De ninguna.', 'De ambas por igual.'],
         'El texto la pone como ejemplo de adaptación.', 'Lee los ejemplos del último párrafo.'),
        ('I', '¿Qué relación hay entre talar bosques y el cambio climático?', ['Libera gases que aumentan el efecto invernadero.',
                                                                              'Ninguna, porque los bosques no producen gases.', 'Enfría el planeta porque deja pasar el viento.', 'Aumenta la lluvia y por eso sube el nivel del mar.'],
         'El texto menciona la tala entre las causas.', 'Lee la primera oración completa.'),
        ('C', '¿Por qué el texto incluye ejemplos de Colombia?', ['Para mostrar que el problema afecta al país directamente.',
                                                                  'Para decir que el cambio climático solo pasa en Colombia.', 'Para promover la venta de seguros contra inundaciones.',
                                                                  'Para hablar de los destinos turísticos de montaña y playa.'],
         'Los ejemplos locales hacen el tema más cercano y concreto.', '¿Qué efectos describe?'),
        ('C', '¿Por qué se necesitan tanto la mitigación como la adaptación?', ['Porque hay que reducir el problema y además prepararse para lo inevitable.',
                                                                                'Porque en realidad son lo mismo, solo que con nombres diferentes.', 'Porque la adaptación es inútil si no se reducen primero todas las emisiones.',
                                                                                'Porque la mitigación ya no sirve y solo queda adaptarse.'],
         'Una ataca las causas y la otra responde a efectos que ya ocurren.', 'Compara las dos definiciones.'),
    ]),
    (1, 'Las noticias falsas', """
Una noticia falsa es una información inventada o manipulada que se presenta como si fuera real. Suele circular en redes sociales y cadenas de mensajes.

Las noticias falsas se difunden rápido porque apelan a las emociones: miedo, indignación o sorpresa. Cuando algo nos emociona, lo compartimos sin pensar.

Para detectarlas, conviene hacerse algunas preguntas: ¿quién lo publica?, ¿cita fuentes verificables?, ¿la fecha es actual?, ¿otros medios confiables dicen lo mismo? También ayuda desconfiar de los titulares exagerados y de las imágenes sin contexto.

Compartir una noticia falsa, aunque sea sin intención, puede causar daño real: pánico, discriminación o decisiones equivocadas sobre la salud.
""", [
        ('L', '¿Por qué se difunden rápido las noticias falsas?', ['Porque apelan a las emociones.', 'Porque son verdaderas.',
                                                                   'Porque las publican los periódicos.', 'Porque son largas.'],
         'El segundo párrafo lo explica.', 'Lee el segundo párrafo.'),
        ('L', '¿Qué daños puede causar compartir noticias falsas?', ['Pánico, discriminación o decisiones equivocadas sobre la salud.',
                                                                     'Ningún daño, porque todos saben que son falsas.', 'Más ventas en las tiendas por el miedo de la gente a quedarse sin productos.', 'Mejores notas para quienes las leen con atención.'],
         'El último párrafo los enumera.', 'Lee el último párrafo.'),
        ('I', '¿Por qué conviene revisar la fecha de una noticia?', ['Porque una noticia vieja puede presentarse como si fuera actual.',
                                                                     'Porque todas las noticias viejas son siempre falsas.',
                                                                     'Para saber en qué día de la semana se publicó la noticia y compartirla ese día.', 'Porque es obligatorio poner la fecha en todo lo que se comparte.'],
         'Sacar una noticia de su tiempo es una forma de manipularla.', 'Piensa en qué pasa si compartes algo de hace años.'),
        ('I', '¿Cuál de estos mensajes tiene más señales de ser falso?', ['«¡URGENTE! Compártelo antes de que lo borren», sin fuente.',
                                                                         'Un informe publicado con fuente, fecha y autor.', 'Una noticia que confirman varios medios reconocidos.',
                                                                         'Un comunicado oficial firmado por la entidad responsable.'],
         'Un titular exagerado y sin fuente es una señal típica.', 'Revisa las preguntas del tercer párrafo.'),
        ('C', '¿Qué propósito tiene el tercer párrafo?', ['Dar herramientas prácticas para verificar la información.',
                                                          'Contar una noticia falsa que circuló en redes sociales.', 'Criticar a los periodistas por publicar información sin verificar.', 'Prohibir el uso de las redes sociales a los jóvenes.'],
         'Presenta preguntas útiles para revisar lo que leemos.', 'Lee el tercer párrafo.'),
        ('C', '¿Por qué el texto dice «aunque sea sin intención»?', ['Para mostrar que también somos responsables de lo que compartimos.',
                                                                     'Para disculpar a quien comparte sin intención de hacer daño.', 'Para culpar a las redes sociales y no a las personas que comparten.',
                                                                     'Para decir que, si no hay intención, compartir no tiene importancia.'],
         'Insiste en que el daño ocurre aunque no queramos causarlo.', 'Relaciona la frase con el daño real.'),
    ]),
    (1, 'Infografía: el uso del tiempo libre', """
Una encuesta imaginada a 200 estudiantes de noveno preguntó qué hacen en su tiempo libre entre semana. Cada estudiante escogió una sola actividad principal.

Los resultados se muestran en la gráfica.

*Datos inventados para practicar la lectura de gráficas.*
""", [
        ('L', '¿Qué actividad eligieron más estudiantes?', ['Redes sociales y videos.', 'Deporte.', 'Ayudar en las tareas de la casa.', 'Otra actividad.'],
         'Es la barra más alta de la gráfica.', 'Busca la barra más alta.'),
        ('L', '¿Cuántos estudiantes eligieron la lectura?', ['16.', '24.', '40.', '8.'],
         'La barra de lectura marca 16.', 'Lee el valor de la barra de lectura.'),
        ('I', '¿Qué porcentaje de los encuestados eligió el deporte?', ['25 %.', '50 %.', '10 %.', '40 %.'],
         '50 de 200 es la cuarta parte: 25 %.', 'Divide 50 entre 200.'),
        ('I', '¿Cuántos estudiantes más eligieron redes y videos que deporte?', ['30.', '50.', '80.', '20.'],
         '80 − 50 = 30.', 'Resta los valores de las dos barras.'),
        ('C', '¿Qué conclusión NO se puede sacar de la gráfica?', ['Que todos los colegios del país tienen los mismos resultados.',
                                                                   'Que en esa encuesta las redes fueron la actividad más elegida.',
                                                                   'Que la lectura fue elegida por pocos estudiantes.',
                                                                   'Que el deporte superó a la lectura.'],
         'La encuesta es de 200 estudiantes: no se puede generalizar a todo el país.', '¿A cuántos estudiantes se preguntó?'),
        ('C', '¿Por qué la encuesta podría no mostrar todo lo que hacen los estudiantes?', ['Porque cada uno solo pudo escoger una actividad.',
                                                                                             'Porque los números de la gráfica son demasiado grandes.',
                                                                                             'Porque una gráfica de barras no sirve para mostrar actividades.',
                                                                                             'Porque 200 estudiantes son demasiados para una encuesta escolar.'],
         'Si alguien hace varias cosas, la encuesta solo registra una.', 'Lee cómo se hizo la encuesta.'),
    ], {'tipo': 'barras', 'titulo': 'Actividad principal en el tiempo libre (200 estudiantes)',
        'x': ['Redes y videos', 'Deporte', 'Ayudar en casa', 'Lectura', 'Otra'], 'y': [80, 50, 30, 16, 24],
        'ejeY': 'Estudiantes', 'valores': True}),
    (1, 'Reseña histórica: el Bogotazo', """
El 9 de abril de 1948 fue asesinado en Bogotá el líder político liberal Jorge Eliécer Gaitán, quien tenía un gran apoyo popular y aspiraba a la presidencia.

La noticia provocó una ola de protestas, disturbios e incendios en la capital, conocida como el Bogotazo. La violencia se extendió a otras ciudades y regiones del país.

Muchos historiadores consideran que este hecho agudizó el periodo conocido como La Violencia, un enfrentamiento entre seguidores de los partidos Liberal y Conservador que causó miles de muertes y el desplazamiento de muchas familias del campo a las ciudades.
""", [
        ('L', '¿Cuándo fue asesinado Jorge Eliécer Gaitán?', ['El 9 de abril de 1948.', 'El 20 de julio de 1810.',
                                                              'El 7 de agosto de 1819.', 'El 9 de abril de 1958.'],
         'La primera oración lo dice.', 'Lee la primera oración.'),
        ('L', '¿A qué partido pertenecía Gaitán?', ['Al Liberal.', 'Al Conservador.', 'A ninguno.', 'A un partido extranjero.'],
         'Dice: «el líder político liberal».', 'Lee la primera oración.'),
        ('I', '¿Por qué su asesinato causó tanta reacción?', ['Porque tenía un gran apoyo popular.', 'Porque era extranjero y eso generó polémica.',
                                                              'Porque era el presidente de Colombia en ese momento.', 'Porque casi nadie lo conocía fuera de Bogotá.'],
         'El texto destaca su gran apoyo popular.', 'Lee cómo describe el texto a Gaitán.'),
        ('I', '¿Qué consecuencia tuvo La Violencia en la población rural?', ['El desplazamiento de familias a las ciudades.',
                                                                             'Más cosechas, porque llegaron más trabajadores al campo.', 'La construcción de más escuelas rurales.', 'Ninguna, porque la violencia ocurrió solo en las ciudades.'],
         'El último párrafo menciona el desplazamiento del campo a las ciudades.', 'Lee el último párrafo.'),
        ('C', '¿Por qué el texto dice «muchos historiadores consideran»?', ['Porque presenta una interpretación, no un dato indiscutible.',
                                                                            'Porque el autor no sabe en qué fecha ocurrieron los hechos.', 'Porque los historiadores inventan los hechos que cuentan.',
                                                                            'Porque es una opinión personal del autor sin ningún respaldo.'],
         'La expresión indica que es una interpretación compartida por expertos.', '¿Es lo mismo un hecho que una interpretación?'),
        ('C', '¿Qué tipo de relación organiza el texto?', ['Causa y consecuencia.', 'Comparación de dos países.',
                                                           'Instrucciones paso a paso.', 'Problema y solución técnica.'],
         'Un hecho (el asesinato) provoca otros (protestas, violencia, desplazamiento).', 'Mira cómo se conectan los párrafos.'),
    ]),
    (1, 'La biodiversidad', """
La biodiversidad es la variedad de seres vivos que existen en un lugar: plantas, animales, hongos y microorganismos, y también la diversidad de ecosistemas y de genes dentro de cada especie.

Colombia es uno de los países más biodiversos del mundo. Ocupa el primer lugar en especies de aves y de orquídeas, y está entre los primeros en anfibios, mariposas y plantas. Esta riqueza se debe a su ubicación en el trópico, a sus tres cordilleras, a sus dos océanos y a la variedad de climas.

La biodiversidad nos da alimentos, medicinas, agua limpia y aire. Por eso, perderla no es solo un problema para los animales: también lo es para las personas.
""", [
        ('L', '¿En qué ocupa Colombia el primer lugar, según el texto?', ['En especies de aves y de orquídeas.', 'En especies de mamíferos.',
                                                                          'En peces de agua salada y de coral.', 'En especies de insectos y arañas.'],
         'El segundo párrafo lo dice.', 'Lee el segundo párrafo.'),
        ('L', '¿Qué incluye la biodiversidad, además de las especies?', ['La diversidad de ecosistemas y de genes.', 'Los edificios y parques de las ciudades.',
                                                                         'Los minerales y las rocas de las montañas.', 'Las ciudades donde viven las personas.'],
         'La definición del primer párrafo lo incluye.', 'Lee la definición completa.'),
        ('I', '¿Por qué las cordilleras favorecen la biodiversidad?', ['Porque crean muchos climas y ambientes diferentes.',
                                                                       'Porque son muy altas y los animales no pueden cruzarlas.', 'Porque en las montañas no hay agua y solo sobreviven algunas especies.',
                                                                       'Porque están lejos del mar y del calor del trópico.'],
         'Distintas alturas producen distintos climas y hábitats.', 'Relaciona cordilleras y variedad de climas.'),
        ('I', '¿Qué conector introduce la conclusión del último párrafo?', ['«Por eso».', '«Además».', '«También».', '«Esta».'],
         '«Por eso» indica una consecuencia o conclusión.', 'Busca un conector de consecuencia.'),
        ('C', '¿Cuál es el argumento central del último párrafo?', ['Que perder biodiversidad afecta también a las personas.',
                                                                     'Que los animales son más importantes que las personas.',
                                                                     'Que Colombia tiene dos océanos y tres cordilleras.', 'Que en el país hay muchas orquídeas y aves.'],
         'Conecta la biodiversidad con beneficios humanos.', 'Lee el último párrafo.'),
        ('C', '¿Qué información haría más completo el texto?', ['Las principales amenazas a la biodiversidad del país.',
                                                                'El nombre científico de todas las aves del país.', 'Una receta tradicional con productos de la región.', 'Un cuento de animales para niños pequeños.'],
         'El texto dice que perderla es grave, pero no explica qué la amenaza.', '¿Qué falta para entender el problema?'),
    ]),
    # ---------------------------------------------------------------- Textos argumentativos
    (2, 'Columna: el voto a los 16', """
En varios países se discute si los jóvenes de 16 años deberían poder votar. Pienso que sí.

A los 16 años, muchos jóvenes ya trabajan, pagan impuestos cuando compran y son afectados por decisiones como el presupuesto para la educación o el transporte. Si las decisiones los afectan, deberían poder opinar sobre ellas.

Se dice que a esa edad no tienen madurez para votar. Pero la madurez no llega de golpe el día que se cumplen 18 años. Además, votar temprano crea el hábito de participar: quien vota joven tiene más probabilidades de seguir votando.

Por supuesto, esto exige mejor educación ciudadana en los colegios. Votar a los 16 no debería ser un regalo, sino una responsabilidad preparada.
""", [
        ('L', '¿Qué posición defiende el autor?', ['Que los jóvenes de 16 años deberían poder votar.', 'Que nadie debería votar antes de terminar el colegio.',
                                                   'Que la edad para votar debe subir a 21 años.', 'Que el voto debe ser obligatorio para todos los mayores de edad.'],
         'La tesis está al final del primer párrafo.', 'Lee el primer párrafo.'),
        ('L', '¿Qué condición plantea el autor al final?', ['Mejor educación ciudadana en los colegios.', 'Que los jóvenes trabajen antes de poder votar.',
                                                            'Que los jóvenes paguen impuestos directos.', 'Que los jóvenes esperen hasta tener 18 años.'],
         'El último párrafo lo dice.', 'Lee el último párrafo.'),
        ('I', '¿Qué objeción refuta el autor?', ['Que a los 16 años no hay madurez para votar.', 'Que votar es muy caro para el Estado.',
                                                 'Que los jóvenes de 16 años no pagan impuestos.', 'Que los colegios no enseñan nada sobre política.'],
         'Introduce la objeción con «Se dice que» y luego la responde.', 'Busca «Se dice que».'),
        ('I', '¿Qué significa «no debería ser un regalo, sino una responsabilidad preparada»?', ['Que el derecho al voto requiere formación previa.',
                                                                                                 'Que los jóvenes no deberían votar todavía.', 'Que el voto se puede comprar con regalos.',
                                                                                                 'Que el voto es un premio por buen comportamiento.'],
         'El autor exige que el derecho venga acompañado de educación.', 'Relaciónalo con la condición del final.'),
        ('C', '¿Qué evidencia fortalecería el argumento del hábito de votar?', ['Datos de países donde se vota a los 16 que muestren más participación posterior.',
                                                                              'Una encuesta sobre los gustos musicales y las redes sociales que usan los jóvenes de 16 años.', 'Una opinión personal del autor sobre sus años de colegio.',
                                                                              'El número total de colegios que hay en el país.'],
         'Datos comparativos convertirían la afirmación en evidencia.', '¿Qué demostraría que votar joven crea el hábito?'),
        ('C', '¿Cuál es la principal debilidad del argumento?', ['Afirma que quien vota joven sigue votando, pero no da datos que lo prueben.',
                                                                 'No tiene tesis, porque el autor nunca dice qué piensa.', 'Está en contra del voto de los jóvenes, aunque diga lo contrario al inicio.', 'No reconoce ninguna objeción de quienes piensan distinto.'],
         'La afirmación es plausible, pero se presenta sin evidencia.', 'Revisa si hay datos o fuentes.'),
    ]),
    (2, 'Carta de lectores: la carretera y el bosque', """
Señores del periódico:

Leí la noticia sobre la nueva carretera que atravesará el bosque de la vereda El Retiro. La alcaldía dice que reducirá el viaje al municipio de dos horas a cuarenta minutos y que beneficiará a los campesinos que venden sus productos.

No me opongo al progreso, pero me preocupa que no se hayan presentado estudios ambientales. Ese bosque protege los nacimientos de agua que abastecen a tres veredas. ¿De qué servirá llegar más rápido al mercado si en unos años no hay agua para cultivar?

Propongo que se estudie un trazado alterno, aunque sea un poco más largo, y que se consulte a las comunidades antes de empezar la obra.

Atentamente,
Una lectora de la vereda El Retiro
""", [
        ('L', '¿Cuánto se reduciría el viaje con la carretera?', ['De dos horas a cuarenta minutos.', 'De una hora a diez minutos.',
                                                                  'De tres horas a una hora y media.', 'No se reduciría el tiempo de viaje.'],
         'El primer párrafo lo dice.', 'Lee el primer párrafo.'),
        ('L', '¿Qué protege el bosque, según la lectora?', ['Los nacimientos de agua de tres veredas.', 'Una escuela rural de la vereda El Retiro.', 'Una mina de oro abandonada.', 'Un resguardo indígena cercano.'],
         'El segundo párrafo lo dice.', 'Lee el segundo párrafo.'),
        ('I', '¿Qué función cumple la pregunta del segundo párrafo?', ['Hacer reflexionar al lector sobre las consecuencias a largo plazo.',
                                                                       'Pedir información a la alcaldía sobre el costo de la obra y el tiempo que tardará.', 'Cambiar de tema para hablar de los mercados del municipio.',
                                                                       'Mostrar que la lectora no sabe la respuesta y pide ayuda.'],
         'Es una pregunta retórica: busca que el lector piense, no que responda.', '¿Espera una respuesta?'),
        ('I', '¿Qué actitud tiene la lectora frente a la carretera?', ['Acepta la necesidad, pero pide que se haga sin dañar el agua.',
                                                                       'Rechaza cualquier carretera porque prefiere que la vereda siga aislada.', 'Apoya la obra sin condiciones porque reduce el viaje.',
                                                                       'Le es indiferente lo que pase con la carretera.'],
         '«No me opongo al progreso, pero...» muestra una posición matizada.', 'Lee el inicio del segundo párrafo.'),
        ('C', '¿Qué argumento de la alcaldía reconoce la lectora?', ['Que la carretera beneficiaría a los campesinos que venden sus productos.',
                                                                    'Que el bosque es pequeño y no vale la pena protegerlo.', 'Que en la vereda no hay agua suficiente para cultivar.', 'Que no hace falta consultar a las comunidades antes de empezar la obra.'],
         'Lo menciona en el primer párrafo sin negarlo.', 'Lee el primer párrafo.'),
        ('C', '¿Por qué la propuesta final es razonable?', ['Porque busca equilibrar el desarrollo con la protección del agua y la participación.',
                                                            'Porque cancela la obra y deja todo como está.', 'Porque pide más dinero a la alcaldía para hacer una carretera más ancha y moderna.', 'Porque culpa a los campesinos del daño al bosque.'],
         'Propone una alternativa que no niega la carretera, pero protege el agua y consulta.', 'Lee el tercer párrafo.'),
    ]),
    (2, 'Ensayo breve: ¿el fracaso enseña?', """
Solemos escuchar que «del fracaso se aprende». Es cierto, pero solo a medias.

Un fracaso enseña cuando nos detenemos a analizarlo: qué salió mal, qué dependía de nosotros y qué no. Un estudiante que pierde un examen y revisa sus errores aprende; otro que solo piensa «soy malo para esto» no aprende nada, y quizás deje de intentarlo.

Además, no todos pueden darse el lujo de fracasar. Para quien tiene apoyo económico y familiar, un error es una lección; para quien no lo tiene, puede ser una caída difícil de remontar.

Por eso, más que celebrar el fracaso, deberíamos enseñar a reflexionar sobre él y construir redes de apoyo que permitan levantarse.
""", [
        ('L', '¿Qué hace el estudiante que sí aprende del examen perdido?', ['Revisa sus errores.', 'Piensa que es malo.',
                                                                            'Deja de intentarlo.', 'Copia en el siguiente examen.'],
         'El segundo párrafo lo dice.', 'Lee el segundo párrafo.'),
        ('L', '¿Qué propone el autor al final?', ['Enseñar a reflexionar sobre el fracaso y crear redes de apoyo.',
                                                  'Celebrar todos los fracasos como si fueran triunfos.', 'Evitar los exámenes para que nadie tenga que fracasar.', 'Prohibir los errores en el colegio con reglas más estrictas.'],
         'El último párrafo presenta la propuesta.', 'Lee el último párrafo.'),
        ('I', '¿Qué quiere decir «Es cierto, pero solo a medias»?', ['Que la frase popular tiene algo de verdad, pero no siempre se cumple.',
                                                                     'Que la frase popular es totalmente falsa y hay que dejar de usarla.', 'Que la frase es totalmente cierta en todos los casos.',
                                                                     'Que el autor no sabe si la frase es verdadera.'],
         'El autor matiza: acepta una parte y cuestiona otra.', 'Lee lo que sigue en el texto.'),
        ('I', '¿Qué idea introduce el tercer párrafo?', ['Que las condiciones sociales influyen en lo que significa fracasar.',
                                                         'Que todos fracasan de la misma manera sin importar su situación.', 'Que el dinero no importa cuando alguien fracasa.', 'Que los exámenes son injustos con los estudiantes.'],
         'Compara a quien tiene apoyo con quien no lo tiene.', 'Lee el tercer párrafo.'),
        ('C', '¿Qué tipo de argumento usa con el ejemplo de los dos estudiantes?', ['Un ejemplo que contrasta dos actitudes.',
                                                                                    'Una cita de autoridad de un experto.', 'Una estadística sobre exámenes perdidos.', 'Una definición de la palabra fracaso.'],
         'Compara dos casos para mostrar la diferencia.', '¿Cómo se presentan los dos estudiantes?'),
        ('C', '¿Por qué el ensayo cuestiona una idea muy repetida?', ['Para mostrar que las frases populares pueden simplificar realidades complejas.',
                                                                      'Para burlarse de la gente que repite frases populares sin pensar en ellas.', 'Para decir que nunca hay que fracasar en nada.',
                                                                      'Para defender que el fracaso es bueno siempre.'],
         'El autor complejiza la frase con condiciones y matices.', 'Piensa en qué agrega el autor a la frase popular.'),
    ]),
    (2, 'Debate escrito: ¿tareas para la casa?', """
**Postura 1.** Las tareas refuerzan lo aprendido en clase y crean hábitos de estudio. Además, permiten que las familias se enteren de lo que aprenden sus hijos. Sin práctica en casa, lo visto en el aula se olvida rápido.

**Postura 2.** Muchas tareas son repetitivas y quitan tiempo para el descanso, el deporte y la familia. Además, no todos tienen las mismas condiciones en casa: unos tienen internet y ayuda; otros, no. Así, las tareas pueden aumentar la desigualdad.

**Postura 3.** El problema no es la tarea, sino su diseño. Pocas tareas, bien pensadas, que puedan hacerse sin recursos especiales y que se revisen en clase, pueden ser útiles para todos.
""", [
        ('L', '¿Qué beneficio para las familias menciona la postura 1?', ['Enterarse de lo que aprenden sus hijos.', 'Ahorrar dinero en clases particulares.',
                                                                          'Tener más tiempo libre en las tardes.', 'Ayudar a pagar el servicio de internet.'],
         'La postura 1 lo menciona.', 'Lee la postura 1.'),
        ('L', '¿Qué propone la postura 3?', ['Pocas tareas bien diseñadas, sin recursos especiales y revisadas en clase.',
                                             'Eliminar todas las tareas y dedicar ese tiempo al descanso, al deporte y a la familia.', 'Más tareas diarias para reforzar cada clase.', 'Tareas que se hagan solo con internet y computador.'],
         'La postura 3 lo describe.', 'Lee la postura 3.'),
        ('I', '¿Por qué la postura 2 dice que las tareas pueden aumentar la desigualdad?', ['Porque no todos tienen las mismas condiciones para hacerlas.',
                                                                                            'Porque las tareas son muy fáciles para algunos estudiantes.', 'Porque las familias no ayudan a sus hijos con las tareas de la casa.',
                                                                                            'Porque los profesores no revisan las tareas que dejan.'],
         'Unos tienen internet y ayuda; otros no.', 'Lee la segunda parte de la postura 2.'),
        ('I', '¿Qué relación tiene la postura 3 con las otras dos?', ['Recoge preocupaciones de ambas y propone una salida intermedia.',
                                                                      'Repite con otras palabras lo que dice la postura 1.', 'Repite con otras palabras lo que dice la postura 2 y le da la razón por completo.', 'No tiene ninguna relación con las otras dos posturas.'],
         'Acepta que la tarea puede servir (1) y busca que sea equitativa (2).', 'Compara las tres posturas.'),
        ('C', '¿Cuál de las posturas responde a la objeción de la desigualdad?', ['La postura 3.', 'La postura 1.', 'Ninguna.', 'La postura 2.'],
         'Propone tareas que puedan hacerse sin recursos especiales.', 'Busca la que habla de «recursos especiales».'),
        ('C', '¿Qué afirmación de la postura 1 necesitaría evidencia?', ['Que sin práctica en casa lo visto en el aula se olvida rápido.',
                                                                         'Que existen las tareas para la casa.', 'Que en los colegios hay profesores que dejan tareas para la casa todas las semanas.', 'Que en el colegio hay clases todos los días.'],
         'Es una afirmación sobre el aprendizaje que debería apoyarse en estudios.', '¿Qué dato no está demostrado?'),
    ]),
    (2, 'Discurso: la cafetería saludable', """
Compañeros y compañeras:

Me presento como candidata al consejo estudiantil con una propuesta: transformar la cafetería del colegio en una cafetería saludable.

Hoy, la mayoría de lo que se vende son paquetes, gaseosas y fritos. Según una encuesta que hicimos en el curso, siete de cada diez estudiantes compran algo de eso a diario. No se trata de prohibir, sino de ofrecer opciones: frutas picadas, jugos naturales, arepas asadas y sándwiches, a precios similares.

Sé que algunos piensan que lo saludable es caro o no sabe bien. Por eso propongo una prueba de un mes, con degustaciones gratis, y que al final decidamos entre todos si seguimos.

Votar por mí es votar por más opciones, no por menos.
""", [
        ('L', '¿Qué proporción de estudiantes compra paquetes, gaseosas o fritos a diario, según la encuesta?', ['Siete de cada diez.',
                                                                                                                  'Tres de cada diez.', 'Todos.', 'Uno de cada diez.'],
         'El segundo párrafo lo dice.', 'Lee el segundo párrafo.'),
        ('L', '¿Cuánto tiempo duraría la prueba propuesta?', ['Un mes.', 'Una semana.', 'Un año.', 'Un día.'],
         'El tercer párrafo lo dice.', 'Lee el tercer párrafo.'),
        ('I', '¿Por qué la candidata aclara «No se trata de prohibir»?', ['Para evitar que su propuesta se vea como una imposición.',
                                                                         'Porque en realidad quiere prohibir los fritos y las gaseosas.', 'Porque no sabe qué productos se podrían vender.',
                                                                         'Porque la cafetería es privada y no puede decidir.'],
         'Prohibir genera rechazo; ofrecer opciones genera menos resistencia.', '¿Cómo reaccionarían si dijera «prohibir»?'),
        ('I', '¿Qué estrategia usa al proponer degustaciones gratis?', ['Responder a la objeción de que lo saludable no sabe bien.',
                                                                        'Gastar el presupuesto del consejo estudiantil.', 'Prohibir los fritos sin que nadie lo note.', 'Obligar a los estudiantes a comer fruta todos los días.'],
         'Las degustaciones permiten comprobar el sabor.', 'Lee la objeción que menciona antes.'),
        ('C', '¿Qué limitación tiene el dato de la encuesta?', ['Se hizo solo en un curso, así que no representa a todo el colegio.',
                                                                'Que el número es muy alto para ser creíble.', 'Que la encuesta se hizo en otro país con otras costumbres de alimentación escolar.', 'Que no tiene números, solo opiniones de los estudiantes.'],
         'La muestra es pequeña para generalizar.', '¿A quiénes se encuestó?'),
        ('C', '¿Qué busca la frase final del discurso?', ['Resumir la propuesta en una idea fácil de recordar y positiva.',
                                                          'Criticar a los otros candidatos sin nombrarlos.', 'Pedir dinero a los estudiantes para la campaña.', 'Contar una historia personal de la candidata en la cafetería.'],
         'Es un cierre breve que refuerza el mensaje central.', 'Compárala con la idea de «no prohibir».'),
    ]),
]
