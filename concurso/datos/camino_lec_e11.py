"""Lectura crítica de Saber 11 (e11): 15 textos propios, 6 preguntas cada uno.
L = contenidos locales, I = sentido global, C = reflexión y evaluación (dos de cada una por texto).
Tipo de texto: 0 = literario, 1 = informativo, 2 = argumentativo o filosófico. La primera opción es la correcta."""

TEXTOS = [
    # ---------------------------------------------------------------- Textos literarios
    (0, 'El inventario', """
Cuando murió la tía Amparo, me tocó hacer el inventario de su apartamento. La palabra me pareció fría, propia de una ferretería, pero no encontré otra.

Anoté: un comedor de cuatro puestos, aunque ella vivía sola desde hacía veinte años; un radio que solo sintonizaba una emisora; tres cajas de cartas sin abrir, todas con el mismo remitente; una planta de sábila que alguien había seguido regando.

Al final de la lista escribí «varios», como se hace con lo que no tiene precio. Ahí iban los recortes de periódico pegados en la nevera, el olor a café en las cortinas, la costumbre de dejar la puerta sin seguro «por si alguien llega».

Entregué la hoja al abogado. Él la leyó en voz alta, deteniéndose en cada objeto con la voz de quien dicta un número de cédula. Cuando llegó a «varios», levantó la vista y me preguntó qué incluía. Le dije que nada de valor. Mentí.
""", [
        ('L', 'En el texto, la expresión «como se hace con lo que no tiene precio» indica que lo incluido en «varios»', [
            'es valioso de una manera que no se puede medir en dinero.', 'carece de importancia y por eso no se anota de forma detallada.',
            'debe venderse antes que los demás objetos del apartamento.', 'fue olvidado por la tía Amparo en el último cambio de casa.'],
         'La expresión tiene doble sentido: en un inventario «sin precio» parece «sin valor», pero el narrador incluye recuerdos invaluables.',
         'Relaciona esa expresión con el final del texto.'),
        ('L', 'En el último párrafo, la comparación con «la voz de quien dicta un número de cédula» sugiere que el abogado lee', [
            'de manera impersonal, sin percibir el significado afectivo de los objetos.', 'con emoción contenida, como quien recuerda en voz alta a un familiar muy cercano.',
            'con dificultad, porque la letra de la hoja era casi ilegible.', 'en voz muy baja, para no incomodar al narrador en su duelo.'],
         'Dictar un número de cédula es un acto rutinario y neutro.', '¿Cómo se lee un número de cédula?'),
        ('I', '¿Cuál es el conflicto central del texto?', [
            'La tensión entre registrar objetos de forma fría y el valor afectivo de la vida que representan.',
            'La disputa por la herencia entre los familiares de la tía Amparo y el abogado que la representa.', 'La desconfianza del narrador hacia el abogado que recibe la hoja.',
            'La búsqueda del remitente de las cartas que nunca fueron abiertas.'],
         'Desde el inicio la palabra «inventario» le parece fría, y al final miente sobre lo que «no tiene valor».',
         'Compara la primera y la última frase.'),
        ('I', 'Detalles como el comedor de cuatro puestos y la puerta sin seguro sugieren que la tía Amparo', [
            'mantenía la esperanza de recibir compañía.', 'tenía muchos visitantes todos los días.',
            'desconfiaba de sus vecinos.', 'quería vender sus muebles.'],
         'Vivía sola, pero tenía puestos de más y dejaba la puerta abierta «por si alguien llega».', 'Lee el detalle entre comillas.'),
        ('C', '¿Por qué el narrador dice «Mentí» al final?', [
            'Porque «varios» incluía lo que para él tenía más valor, aunque no fuera económico.',
            'Porque había escondido objetos costosos que quería quedarse.', 'Porque en realidad no había terminado de hacer el inventario.', 'Porque quería engañar a la familia sobre el valor real de los objetos que dejó la tía Amparo.'],
         'Para el abogado, «valor» es económico; para el narrador, «varios» guarda lo más valioso.',
         'Piensa en los dos sentidos de la palabra «valor».'),
        ('C', '¿Qué efecto logra el autor al usar el formato de una lista o inventario para hablar de una persona?', [
            'Contrastar el lenguaje administrativo con la emoción que despiertan los objetos.',
            'Hacer el texto más técnico y objetivo, sin rastro de emoción.', 'Informar al lector el precio aproximado de cada objeto para calcular el valor total de la herencia.', 'Ocultar quién era la tía Amparo para mantener un misterio.'],
         'La forma fría de la lista resalta, por contraste, la carga emocional de cada objeto.', '¿Qué dicen los objetos sobre la tía?'),
    ]),
    (0, 'Poema: Herencia', """
Mi madre me dejó sus manos:
no las de las fotos, sino las otras,
las que remendaban sin mirar
mientras contaban historias de la guerra
como quien desgrana maíz.

Me dejó también el silencio
de las tardes en que no había comida
y ella decía «ya comí»
con la boca llena de mentira
y de amor, que a veces son lo mismo.

Hoy remiendo sin mirar.
Hoy cuento historias.
Hoy también digo «ya comí».
""", [
        ('L', 'En el primer verso de la segunda estrofa, «el silencio» se refiere a', [
            'la escasez que la madre no mencionaba para proteger a su hijo.', 'la tranquilidad de las tardes en el campo después del trabajo.',
            'la falta de conversación entre la madre y el hijo en la casa.', 'el momento de descanso que la familia tenía después de comer.'],
         'Las tardes sin comida y el «ya comí» muestran que la madre callaba la escasez.', 'Lee el resto de la estrofa.'),
        ('L', 'La comparación «como quien desgrana maíz» sugiere que la madre contaba historias de la guerra', [
            'con naturalidad, como una tarea cotidiana.', 'con miedo, deteniéndose en cada recuerdo doloroso.', 'para entretener a los vecinos en las tardes largas.', 'mientras cocinaba el maíz para la cena familiar.'],
         'Desgranar maíz es una labor habitual y repetida; así se volvieron cotidianas las historias.', '¿Qué tipo de actividad es desgranar maíz?'),
        ('I', '¿Cuál es el tema central del poema?', [
            'La herencia de gestos y sacrificios que pasa de una madre a su hijo.', 'La historia de la guerra en Colombia contada por una madre a sus hijos pequeños.',
            'La importancia de una buena alimentación en la infancia.', 'El oficio de remendar ropa como tradición del campo.'],
         'Lo heredado no son objetos, sino formas de vivir y de amar.', 'Mira el título y la última estrofa.'),
        ('I', '¿Qué revela la última estrofa?', [
            'Que la voz poética repite ahora lo que hacía su madre, incluido el sacrificio.',
            'Que la voz poética olvidó las enseñanzas de su madre y ya no repite ninguna de sus costumbres.', 'Que ya no hay escasez en su vida y por eso puede descansar.', 'Que la madre sigue viva y continúa enseñándole cada día.'],
         'La anáfora «Hoy...» enumera los gestos heredados, incluido decir «ya comí».', 'Compara la última estrofa con las anteriores.'),
        ('C', 'La afirmación «mentira y amor, que a veces son lo mismo» plantea que', [
            'una mentira puede ser un acto de amor cuando busca proteger a otro.', 'el amor siempre es falso cuando se expresa con palabras.',
            'mentir nunca está justificado, ni siquiera dentro de la familia.', 'la madre no quería a su hijo y por eso le ocultaba la verdad.'],
         'La madre mentía para que su hijo comiera: el engaño era una forma de cuidado.', 'Piensa por qué la madre decía «ya comí».'),
        ('C', '¿Qué efecto tiene la repetición de «Hoy» en la última estrofa?', [
            'Enfatiza la continuidad entre la vida de la madre y la del hijo.', 'Indica que todo el poema ocurre en un solo día de la semana.',
            'Muestra que el hijo está cansado de repetir lo que hacía la madre.', 'Introduce una crítica a la madre por las costumbres que dejó.'],
         'La anáfora une el presente del hijo con el pasado de la madre.', '¿Qué se repite y por qué?'),
    ]),
    (0, 'Fragmento teatral: la reunión', """
*Sala comunal. Noche. Cuatro sillas. ANA (presidenta de la junta), DON JAIRO (vecino antiguo), LUISA (joven) y PEDRO (tesorero).*

**ANA:** Tenemos dinero para una sola obra: arreglar el techo del salón o hacer la cancha.
**DON JAIRO:** El techo. Llevo treinta años en este barrio y en este salón se han velado a nuestros muertos y se han celebrado nuestros matrimonios.
**LUISA:** Con respeto, don Jairo, los muchachos no tienen dónde estar. Si no hay cancha, la calle se los lleva.
**PEDRO:** *(Revisando unos papeles.)* Con lo que hay, el techo queda completo. La cancha quedaría a medias.
**DON JAIRO:** ¿Ve? Los números hablan.
**LUISA:** Los números dicen cuánto cuesta. No dicen cuánto vale.
*(Silencio. ANA mira a ambos.)*
**ANA:** Entonces votemos. Pero antes, que cada uno escuche al otro sin interrumpir.
""", [
        ('L', 'En la intervención de Luisa, la expresión «la calle se los lleva» significa que los jóvenes', [
            'pueden terminar en situaciones de riesgo por falta de espacios.', 'se mudarán a otro barrio donde sí haya una cancha disponible.',
            'jugarán en la calle sin problema mientras se construye la cancha.', 'podrían ser arrastrados por el tráfico de las calles del barrio.'],
         'Es una expresión figurada sobre los riesgos de no tener espacios propios.', '¿Qué propone Luisa como solución?'),
        ('L', 'Las acotaciones entre paréntesis y en cursiva sirven para', [
            'indicar acciones y situaciones de los personajes.', 'expresar la opinión del autor sobre cada uno de los personajes.',
            'citar documentos oficiales de la junta de acción comunal.', 'traducir las palabras difíciles que usan los personajes.'],
         'En el teatro, las acotaciones describen escenario, gestos y acciones.', 'Mira qué dicen las partes en cursiva.'),
        ('I', '¿Cuál es el conflicto de la escena?', [
            'Decidir entre dos necesidades legítimas con recursos limitados.', 'Una pelea entre vecinos por un dinero que se perdió de la junta.',
            'La elección de una nueva presidenta para la junta del barrio.', 'La construcción de una iglesia en el lote del salón comunal.'],
         'Solo hay dinero para una obra, y ambas tienen razones.', 'Lee la primera intervención de Ana.'),
        ('I', 'La frase de Luisa «Los números dicen cuánto cuesta. No dicen cuánto vale» responde a Don Jairo', [
            'distinguiendo entre el costo económico y el valor social de la obra.', 'aceptando que el techo es más importante que la cancha.',
            'mostrando que Pedro hizo mal las cuentas del presupuesto que se presentó en la reunión.', 'proponiendo pedir más dinero a la alcaldía para ambas obras.'],
         'Diferencia precio y valor para defender la cancha.', 'Compárala con «Los números hablan».'),
        ('C', '¿Qué papel cumple Ana en la escena?', [
            'Mediar para que la decisión sea democrática y respetuosa.', 'Imponer su opinión para cerrar rápido la discusión del barrio.',
            'Apoyar a Don Jairo porque es el vecino con más años en el barrio.', 'Abandonar la reunión porque no logra poner de acuerdo a nadie.'],
         'Propone votar y escucharse sin interrumpir.', 'Lee su última intervención.'),
        ('C', '¿Qué limitación tiene el argumento de Don Jairo «Los números hablan»?', [
            'Reduce la decisión a lo económico y deja por fuera las necesidades sociales.',
            'Es falso, porque con el dinero disponible el techo del salón no alcanza a quedar completo.', 'No menciona el dinero ni las cuentas que presentó el tesorero.', 'Contradice lo que dijo Pedro sobre el costo de la cancha.'],
         'Los números informan el costo, pero no resuelven qué es más necesario.', 'Piensa en la respuesta de Luisa.'),
    ]),
    (0, 'Cuento: el traductor', """
Durante veinte años, Esteban tradujo manuales de electrodomésticos. Sabía decir «no sumergir en agua» en cuatro idiomas y «garantía limitada» en seis.

Un día le llegó un encargo distinto: las cartas de una mujer que había emigrado en los años setenta y le escribía a su hermana. La hija de la mujer quería leerlas en español, la lengua que su madre nunca le enseñó.

Esteban tardó tres meses en un trabajo que debía hacer en dos semanas. Se detenía en palabras como «saudade» o en bromas que solo tenían sentido en un pueblo que ya no existe. Llamaba a la hija para preguntarle cómo hablaba su madre, qué comidas extrañaba, si se reía fuerte.

Cuando entregó la traducción, la hija le preguntó cuánto le debía. Él le cobró lo de dos semanas. «El resto», le dijo, «fue aprender a traducir».
""", [
        ('L', 'En el primer párrafo, la mención de «no sumergir en agua» y «garantía limitada» sirve para', [
            'mostrar lo técnico y repetitivo del trabajo habitual de Esteban.', 'enseñar al lector frases útiles en varios idiomas extranjeros.',
            'advertir sobre el uso peligroso de los electrodomésticos en casa.', 'mostrar que Esteban era descuidado con los textos que traducía.'],
         'Son frases típicas de manuales: caracterizan su trabajo rutinario.', '¿Qué tienen en común esas frases?'),
        ('L', 'En la frase final, «El resto» se refiere a', [
            'el tiempo adicional que Esteban dedicó a comprender a la autora de las cartas.',
            'el dinero que la hija todavía le debía por la traducción.', 'las cartas que Esteban decidió no traducir porque le parecieron demasiado personales e íntimas.', 'los manuales de electrodomésticos que tenía pendientes de entregar.'],
         'Cobró dos semanas de tres meses; «el resto» es el tiempo extra.', 'Compara el tiempo trabajado con el cobrado.'),
        ('I', '¿Qué cambio vive Esteban a lo largo del relato?', [
            'Descubre que traducir no es solo cambiar palabras, sino comprender a una persona.',
            'Decide dejar de traducir manuales para dedicarse por completo a escribir sus propias cartas.', 'Aprende desde cero un idioma nuevo para poder leer las cartas.', 'Se vuelve más exigente con el pago de los encargos que recibe.'],
         'Las cartas lo obligan a conocer a la autora para traducirla bien.', 'Compara los manuales con las cartas.'),
        ('I', '¿Por qué Esteban llamaba a la hija para preguntar cómo era su madre?', [
            'Para captar el tono y la personalidad de la autora en la traducción.', 'Para pedirle más dinero por la dificultad que tenía el encargo.',
            'Para retrasar el trabajo a propósito y cobrar más semanas.', 'Porque no entendía el idioma en que estaban escritas las cartas.'],
         'Quería que la traducción conservara la voz de la madre.', 'Lee el tercer párrafo.'),
        ('C', '¿Qué idea sobre el trabajo plantea el cuento?', [
            'Que hay trabajos cuyo valor no se mide solo en tiempo o dinero.', 'Que traducir es fácil.',
            'Que siempre hay que cobrar más.', 'Que los manuales técnicos son más importantes y mejor pagados que las cartas personales.'],
         'Esteban no cobra todo porque obtuvo algo más valioso: aprender.', 'Lee la última frase.'),
        ('C', 'La palabra «saudade», que Esteban deja sin traducir en el texto, ilustra', [
            'que algunas palabras expresan experiencias difíciles de pasar a otra lengua.',
            'que Esteban no conocía bien el idioma en que estaban escritas las cartas de la mujer emigrante.', 'un error de ortografía de la autora que Esteban prefirió respetar.', 'una marca comercial que aparecía en los manuales que traducía.'],
         'Se detiene en ella porque expresa una nostalgia que no tiene equivalente exacto.', '¿Por qué se detenía en esa palabra?'),
    ]),
    (0, 'Microrrelato: la ciudad', """
En la ciudad donde vivo, cada persona camina con audífonos. Nadie oye las bocinas, ni los pájaros, ni los pasos del que viene detrás. Las calles están llenas de gente y vacías de conversación.

Un día se fue la luz en todo el barrio. Las baterías se agotaron una tras otra. Al tercer día, alguien sacó una guitarra a la puerta del edificio.

Cuando volvió la luz, muchos se pusieron de nuevo los audífonos. Pero algunos, sin decirlo, empezaron a dejar un oído libre.
""", [
        ('L', 'La expresión «llenas de gente y vacías de conversación» es una', [
            'paradoja que muestra la soledad en medio de la multitud.', 'comparación entre dos ciudades con costumbres muy diferentes.',
            'descripción literal del tráfico y del ruido de la ciudad.', 'exageración sobre el ruido que producen los audífonos.'],
         'Une dos ideas opuestas para revelar una verdad: hay gente, pero no comunicación.', '¿Pueden estar llenas y vacías a la vez?'),
        ('L', 'En el texto, «dejar un oído libre» significa', [
            'abrirse un poco a escuchar a los demás y al entorno.', 'tener un problema auditivo por el uso excesivo de audífonos.',
            'comprar audífonos nuevos que solo cubran uno de los oídos.', 'escuchar la música más fuerte para no oír a los vecinos.'],
         'Es un gesto simbólico de apertura a los otros.', 'Relaciónalo con lo que pasó durante el apagón.'),
        ('I', '¿Qué función cumple el apagón en el relato?', [
            'Interrumpe el aislamiento y propicia el encuentro entre vecinos.', 'Muestra la falta de servicios públicos que sufre todo el barrio.',
            'Provoca un conflicto violento entre los vecinos del edificio.', 'Explica por qué la gente de la ciudad usa audífonos todo el día.'],
         'Sin baterías, aparece la guitarra y la gente se reúne.', '¿Qué pasó al tercer día?'),
        ('I', '¿Cuál es la idea central del microrrelato?', [
            'La tecnología puede aislarnos, pero los cambios pequeños abren espacio al encuentro.',
            'Las ciudades deberían prohibir los audífonos en los espacios públicos para que la gente vuelva a hablar.', 'Los apagones son positivos porque obligan a la gente a descansar.', 'La música en vivo es siempre mejor que la que se oye en audífonos.'],
         'El final muestra un cambio pequeño pero significativo.', 'Lee el último párrafo.'),
        ('C', '¿Por qué el final es abierto y no dice que todos cambiaron?', [
            'Porque presenta el cambio como algo gradual y personal, no como una solución mágica.',
            'Porque el autor no alcanzó a terminar el texto que estaba escribiendo.', 'Porque en realidad nadie cambió: todos volvieron a sus audífonos apenas regresó la luz al barrio.', 'Porque el narrador quiere criticar a los vecinos que no cambiaron.'],
         '«Algunos, sin decirlo» sugiere un cambio sutil y realista.', 'Fíjate en «algunos» y «sin decirlo».'),
        ('C', 'Un lector afirma: «El texto dice que la tecnología es mala». ¿Es una lectura adecuada?', [
            'No del todo: el texto cuestiona el aislamiento, no la tecnología en sí.',
            'Sí, porque el texto pide eliminar los audífonos de la ciudad.', 'Sí, porque solo hubo encuentro entre los vecinos cuando se fue la luz y se agotaron las baterías.', 'No, porque el texto defiende la tecnología como forma de unión.'],
         'Al volver la luz, la gente sigue usando audífonos, pero con «un oído libre».', '¿El final rechaza los audífonos?'),
    ]),
    # ---------------------------------------------------------------- Textos informativos
    (1, 'El sueño y el aprendizaje', """
Durante mucho tiempo se pensó que dormir era simplemente «apagar» el cerebro. Hoy se sabe que, mientras dormimos, el cerebro trabaja intensamente: organiza la información del día y fortalece los recuerdos que considera importantes, un proceso llamado consolidación de la memoria.

Diversos estudios han encontrado que los estudiantes que duermen lo suficiente después de aprender algo nuevo lo recuerdan mejor que quienes se trasnochan. Por eso, estudiar toda la noche antes de un examen puede ser contraproducente: se gana tiempo de estudio, pero se pierde la etapa en que lo estudiado se fija.

Los especialistas recomiendan que los adolescentes duerman entre ocho y diez horas. Sin embargo, el uso de pantallas en la noche retrasa la producción de melatonina, la hormona que regula el sueño, lo que hace más difícil dormirse temprano.
""", [
        ('L', 'En el texto, la palabra «contraproducente» significa que estudiar toda la noche', [
            'produce un efecto contrario al que se busca.', 'es la mejor estrategia antes de una prueba.', 'no tiene ningún efecto sobre la memoria.', 'es obligatorio para aprobar los exámenes.'],
         'Se busca aprender más, pero se pierde la consolidación de la memoria.', 'Lee la explicación después de los dos puntos.'),
        ('L', 'Según el texto, la melatonina es', ['la hormona que regula el sueño.', 'un medicamento para estudiar.',
                                                   'una parte del cerebro.', 'un tipo de pantalla.'],
         'El último párrafo la define.', 'Lee el último párrafo.'),
        ('I', '¿Cuál es la idea principal del texto?', [
            'Dormir bien es parte fundamental del proceso de aprendizaje.', 'Las pantallas son peligrosas para la salud de los adolescentes.',
            'Los adolescentes duermen demasiado y eso afecta sus estudios.', 'El cerebro se apaga en la noche para recuperar su energía.'],
         'Todo el texto relaciona el sueño con la memoria y el estudio.', 'Mira qué tienen en común los tres párrafos.'),
        ('I', '¿Cómo está organizado el texto?', [
            'Contrasta una creencia antigua con el conocimiento actual y luego da recomendaciones.',
            'Narra la vida de un científico que estudió el sueño y la memoria.', 'Presenta un debate entre dos expertos en sueño que no se ponen de acuerdo sobre cuántas horas dormir.', 'Da instrucciones detalladas para hacer un experimento sobre el sueño.'],
         'Empieza con «se pensó» y sigue con «hoy se sabe».', 'Mira el inicio de cada párrafo.'),
        ('C', '¿Qué limitación tiene la expresión «diversos estudios han encontrado»?', [
            'No especifica cuáles estudios, lo que impide verificar la información.', 'Es una mentira, porque no existen estudios sobre el sueño.',
            'Usa demasiados datos y eso hace difícil comprender el texto.', 'Cita a un solo científico como si sus resultados representaran a todos los investigadores.'],
         'Mencionar estudios sin identificarlos debilita la verificabilidad.', '¿Podrías encontrar esos estudios?'),
        ('C', '¿Qué recomendación se deriva lógicamente del último párrafo?', [
            'Reducir el uso de pantallas antes de dormir.', 'Estudiar con el celular en la noche para aprovechar mejor el tiempo.',
            'Dormir menos de seis horas.', 'Tomar melatonina sin consultar.'],
         'Si las pantallas retrasan la melatonina, conviene evitarlas en la noche.', 'Relaciona pantallas y melatonina.'),
    ]),
    (1, 'Gráfica: lectura en Colombia (datos imaginados)', """
Un estudio imaginado preguntó a personas de distintas edades cuántos libros habían leído completos durante el último año. La gráfica muestra el promedio por grupo de edad.

El informe concluye: «Los jóvenes son quienes más leen, pero el hábito disminuye con la edad».

*Los datos son inventados para practicar la lectura de gráficas.*
""", [
        ('L', 'Según la gráfica, ¿qué grupo tiene el promedio más alto?', ['De 12 a 17 años.', 'De 18 a 25 años.',
                                                                           'De 26 a 40 años.', 'Más de 40 años.'],
         'Es la barra más alta.', 'Compara las barras.'),
        ('L', '¿Cuál es el promedio de libros del grupo de 26 a 40 años?', ['2,1.', '3,5.', '4,8.', '1,6.'],
         'Se lee en la barra correspondiente.', 'Busca la barra de 26 a 40.'),
        ('I', '¿Qué tendencia muestran los datos?', ['El promedio disminuye a medida que aumenta la edad.', 'El promedio aumenta a medida que aumenta la edad.',
                                                     'Todos los grupos de edad leen la misma cantidad de libros.', 'No hay ninguna tendencia clara entre los grupos.'],
         'Las barras bajan de izquierda a derecha.', 'Mira cómo cambian las barras.'),
        ('I', '¿Cuál podría ser una explicación del promedio alto entre 12 y 17 años que el informe NO menciona?', [
            'Que en el colegio se exige leer libros completos.', 'Que a los jóvenes de esa edad no les gusta leer.',
            'Que los adultos les regalan muchos libros a los jóvenes.', 'Que las barras de la gráfica están mal dibujadas.'],
         'Leer por obligación escolar puede elevar el promedio sin que haya un hábito.', 'Piensa en por qué leen los de 12 a 17.'),
        ('C', '¿Por qué la conclusión «el hábito disminuye con la edad» podría ser apresurada?', [
            'Porque compara grupos distintos en un mismo momento, no a las mismas personas a lo largo del tiempo.',
            'Porque los datos de los jóvenes son demasiado altos para ser reales.', 'Porque la gráfica no muestra las barras de todos los grupos de edad que respondieron la encuesta del estudio.', 'Porque solo hay un grupo de edad y no se puede comparar con otros.'],
         'Para hablar de un hábito que «disminuye» habría que seguir a las mismas personas en el tiempo.',
         '¿El estudio siguió a las mismas personas durante años?'),
        ('C', '¿Qué información adicional sería más útil para evaluar el estudio?', [
            'Cuántas personas se encuestaron en cada grupo y cómo se eligieron.', 'El color de las barras y el tipo de letra usado en la gráfica.',
            'El título de los libros más vendidos en el país ese año.', 'La edad y la profesión de la persona que escribió el informe.'],
         'El tamaño y la selección de la muestra determinan si los datos son confiables.', '¿Qué hace confiable una encuesta?'),
    ], {'tipo': 'barras', 'titulo': 'Promedio de libros leídos en el último año, por edad',
        'x': ['12 a 17', '18 a 25', '26 a 40', 'Más de 40'], 'y': [4.8, 3.5, 2.1, 1.6], 'ejeY': 'Libros (promedio)',
        'valores': True}),
    (1, 'La economía circular', """
Durante décadas, la economía ha funcionado de forma lineal: se extraen materias primas, se fabrican productos, se usan y se desechan. Este modelo supone que los recursos son ilimitados y que la naturaleza puede absorber todos los residuos.

La economía circular propone otra lógica: diseñar productos para que duren más, se puedan reparar y, al final de su vida útil, sus materiales vuelvan a la producción. En lugar de «usar y botar», se busca «usar, reparar, reutilizar y reciclar».

Sus defensores señalan que reduce la presión sobre los recursos y genera empleos en reparación y reciclaje. Sus críticos advierten que no basta con reciclar si el consumo sigue creciendo, y que muchos productos se diseñan para dañarse rápido, un fenómeno conocido como obsolescencia programada.
""", [
        ('L', 'En el primer párrafo, la palabra «supone» puede reemplazarse sin cambiar el sentido por', [
            'da por hecho.', 'demuestra.', 'rechaza.', 'calcula con cifras.'],
         'El modelo lineal parte de la idea, no comprobada, de que los recursos son ilimitados.', 'Lee la oración completa.'),
        ('L', 'Según el texto, la obsolescencia programada consiste en', [
            'diseñar productos para que se dañen rápido.', 'reparar productos viejos para alargar su vida útil.',
            'reciclar los materiales al final de su uso.', 'fabricar productos más duraderos y resistentes.'],
         'El último párrafo la define.', 'Lee la última oración.'),
        ('I', '¿Qué relación hay entre el primer y el segundo párrafo?', [
            'El segundo presenta una alternativa al modelo descrito en el primero.', 'El segundo repite con otras palabras lo que dice el primero.',
            'El segundo da ejemplos concretos de cómo funciona el modelo lineal descrito en el primero.', 'No tienen relación: cada uno trata un tema distinto.'],
         'Del modelo lineal se pasa a la propuesta circular.', 'Busca la expresión «propone otra lógica».'),
        ('I', '¿Cuál es la postura del autor frente a la economía circular?', [
            'Presenta argumentos a favor y en contra sin tomar partido explícito.', 'La rechaza totalmente porque considera que es imposible.',
            'La defiende sin ninguna crítica, como la única solución posible al problema de los residuos.', 'No la menciona y se centra solo en el modelo lineal.'],
         'El último párrafo expone defensores y críticos.', 'Lee el último párrafo.'),
        ('C', 'La crítica de que «no basta con reciclar si el consumo sigue creciendo» señala que', [
            'el reciclaje no resuelve el problema si no se reduce el consumo.', 'reciclar es inútil en cualquier caso y conviene abandonarlo.',
            'hay que consumir más para poder reciclar más materiales.', 'la economía lineal es mejor porque genera más empleo.'],
         'El reciclaje compensa solo una parte; el aumento del consumo puede anular sus beneficios.', 'Analiza la condición «si...».'),
        ('C', '¿Qué supuesto del modelo lineal cuestiona el texto?', [
            'Que los recursos son ilimitados.', 'Que los productos se usan durante mucho tiempo.', 'Que existen fábricas.', 'Que hay consumidores.'],
         'El texto presenta ese supuesto como problemático.', 'Lee el primer párrafo.'),
    ]),
    (1, 'Texto científico: la sexta extinción', """
A lo largo de la historia de la Tierra ha habido cinco extinciones masivas, periodos en los que desapareció una gran proporción de las especies en poco tiempo geológico. La más conocida ocurrió hace unos 66 millones de años, cuando desaparecieron los dinosaurios no avianos, probablemente tras el impacto de un asteroide.

Muchos científicos sostienen que estamos viviendo una sexta extinción. A diferencia de las anteriores, su causa principal sería la actividad humana: la destrucción de hábitats, la sobreexplotación, la contaminación, las especies invasoras y el cambio climático.

No todos los investigadores están de acuerdo con el término. Algunos señalan que, aunque la pérdida de especies es alarmante, todavía no alcanza las proporciones de las extinciones masivas anteriores. Sin embargo, coinciden en que la tendencia es preocupante y en que todavía es posible frenarla.
""", [
        ('L', 'La expresión «dinosaurios no avianos» indica que', [
            'algunos dinosaurios, los antecesores de las aves, sobrevivieron.', 'todos los dinosaurios desaparecieron sin excepción en el mismo momento.',
            'los dinosaurios eran aves.', 'las aves desaparecieron con los dinosaurios.'],
         'Precisar «no avianos» implica que el linaje de las aves continuó.', '¿Por qué el autor agrega «no avianos»?'),
        ('L', 'En el tercer párrafo, «Sin embargo» introduce', [
            'un punto de acuerdo después de presentar un desacuerdo.', 'un ejemplo concreto de lo que se dijo en la oración anterior.', 'una causa de la pérdida actual de especies.', 'una conclusión numérica sobre las extinciones.'],
         'Tras la discrepancia sobre el término, señala en qué sí coinciden.', 'Lee lo que viene antes y después.'),
        ('I', '¿Qué diferencia principal plantea el texto entre la sexta extinción y las anteriores?', [
            'Su causa principal sería la actividad humana.', 'Que es más antigua que la de los dinosaurios.', 'Que afecta solo a los reptiles y a los dinosaurios.',
            'Que fue causada por el impacto de un asteroide.'],
         'El segundo párrafo lo señala con «A diferencia de».', 'Busca «A diferencia de».'),
        ('I', '¿Cuál es la intención del texto?', [
            'Informar sobre un debate científico y su importancia.', 'Narrar la vida y la desaparición de los dinosaurios.',
            'Convencer de que la pérdida de especies no es un problema.', 'Promocionar un libro sobre extinciones masivas.'],
         'Presenta la idea, el desacuerdo y el consenso.', 'Mira cómo termina el texto.'),
        ('C', '¿Por qué el autor incluye la postura de quienes no aceptan el término?', [
            'Para mostrar que hay discusión científica y dar una visión más completa.', 'Para negar que exista un problema real con la pérdida de especies en la actualidad.',
            'Para confundir al lector con opiniones que se contradicen.', 'Para burlarse de los científicos que usan el término.'],
         'Presentar el desacuerdo hace el texto más riguroso.', '¿Qué gana el texto con esa postura?'),
        ('C', '¿Qué afirmación es compatible con TODO el texto?', [
            'La pérdida actual de especies es preocupante, aunque se discute si ya es una extinción masiva.',
            'Ya estamos en una extinción igual a la de los dinosaurios, y en eso coinciden todos los científicos.', 'La actividad humana no afecta de forma importante a las especies.',
            'No hay nada que hacer para frenar la pérdida actual de especies.'],
         'Recoge el desacuerdo y el consenso del último párrafo.', 'Revisa el último párrafo.'),
    ]),
    (1, 'Reseña: el primer periódico de la Nueva Granada', """
En 1791 apareció en Santafé el *Papel Periódico de la Ciudad de Santafé de Bogotá*, dirigido por el cubano Manuel del Socorro Rodríguez. Es considerado uno de los primeros periódicos del territorio que hoy es Colombia.

Sus páginas publicaban noticias, textos sobre ciencia, economía y moral, y anuncios. Aunque circulaba entre una minoría letrada, contribuyó a crear un espacio de discusión pública en una sociedad en la que pocos sabían leer.

Algunos historiadores ven en estas publicaciones un antecedente de las ideas que años después alimentaron los movimientos de independencia; otros advierten que el periódico tenía el respaldo de las autoridades coloniales y que su contenido era, en general, prudente.
""", [
        ('L', 'En el texto, «minoría letrada» se refiere a', [
            'el pequeño grupo de personas que sabía leer y escribir.', 'los periodistas que escribían en el periódico.',
            'las autoridades coloniales que respaldaban el periódico.', 'los lectores de otros países que recibían el periódico.'],
         'El texto agrega que en esa sociedad pocos sabían leer.', 'Relaciona con «pocos sabían leer».'),
        ('L', '¿Quién dirigía el periódico?', ['Manuel del Socorro Rodríguez.', 'Antonio Nariño.', 'Simón Bolívar.', 'Francisco José de Caldas y Tenorio.'],
         'El primer párrafo lo menciona.', 'Lee el primer párrafo.'),
        ('I', '¿Qué importancia le atribuye el texto al periódico?', [
            'Contribuyó a crear un espacio de discusión pública.', 'Fue el primer periódico publicado en el mundo.',
            'Provocó de manera directa el movimiento de independencia.', 'Enseñó a leer a toda la población de Santafé.'],
         'El segundo párrafo lo señala.', 'Lee el segundo párrafo.'),
        ('I', '¿Qué hace el último párrafo?', [
            'Presenta dos interpretaciones de historiadores sobre el papel del periódico.', 'Narra los hechos de la independencia que vinieron después.',
            'Describe el diseño y las secciones de cada número del periódico.', 'Critica al director del periódico por haber recibido el apoyo de las autoridades coloniales.'],
         'Contrasta «algunos historiadores» con «otros».', 'Busca «algunos» y «otros».'),
        ('C', '¿Por qué es importante el dato de que el periódico tenía respaldo de las autoridades coloniales?', [
            'Porque matiza la idea de que fue un medio revolucionario.', 'Porque demuestra que el periódico era abiertamente independentista.',
            'Porque explica cuánto costaba cada ejemplar del periódico.', 'Porque muestra que casi nadie leía el periódico en esa época.'],
         'Un periódico apoyado por el poder colonial difícilmente era abiertamente revolucionario.', 'Compara las dos interpretaciones.'),
        ('C', 'Un estudiante concluye: «El periódico causó la independencia». ¿Es una conclusión válida según el texto?', [
            'No, el texto habla de «antecedente» según algunos historiadores, no de causa directa.',
            'Sí, porque el texto afirma claramente que el periódico fue la causa principal de la independencia.', 'Sí, porque circulaba mucho entre toda la población de Santafé.', 'No, porque el texto dice que el periódico nunca llegó a publicarse.'],
         'El texto es cauto: «antecedente» y solo según algunos.', 'Revisa las palabras exactas del último párrafo.'),
    ]),
    # ---------------------------------------------------------------- Textos argumentativos y filosóficos
    (2, 'Filosofía: la caverna y las pantallas', """
En un conocido relato de la filosofía griega, unos prisioneros viven encadenados en una caverna desde niños. Solo pueden mirar la pared del fondo, donde ven sombras proyectadas por objetos que pasan detrás de ellos. Para los prisioneros, esas sombras son toda la realidad. Si uno de ellos se liberara y saliera a la luz, al principio quedaría encandilado; con el tiempo comprendería que las sombras eran solo imágenes. Y si regresara a contarlo, probablemente nadie le creería.

Hoy algunos usan esta alegoría para pensar en las redes sociales: los algoritmos nos muestran lo que confirma lo que ya creemos, y podríamos confundir ese reflejo con el mundo entero. Sin embargo, la comparación tiene límites. Los prisioneros no eligen su situación; nosotros, en cambio, podemos buscar otras fuentes, contrastar y salir —al menos en parte— de nuestra propia caverna.
""", [
        ('L', 'En el texto, «encandilado» significa', [
            'deslumbrado por una luz intensa.', 'muy contento.', 'enojado.', 'confundido por el ruido de la caverna.'],
         'Al salir de la oscuridad a la luz, los ojos se deslumbran.', 'Piensa en salir de un lugar oscuro.'),
        ('L', 'La expresión «al menos en parte», entre rayas, sirve para', [
            'matizar la afirmación de que podemos salir de nuestra caverna.', 'dar un ejemplo concreto de cómo funcionan los algoritmos en las redes.',
            'cambiar de tema y pasar a hablar de los griegos.', 'introducir una cita textual del filósofo griego.'],
         'El autor limita el alcance: no es posible salir por completo.', 'Lee la oración sin esa expresión.'),
        ('I', '¿Qué representan las sombras en la alegoría?', [
            'Una versión limitada de la realidad que se toma por verdadera.', 'Los objetos reales que pasan por detrás de los prisioneros encadenados.',
            'La luz del sol que encandila al prisionero liberado.', 'A los filósofos que intentan liberar a los prisioneros.'],
         'Los prisioneros creen que las sombras son toda la realidad.', 'Lee el primer párrafo.'),
        ('I', '¿Qué estructura tiene el texto?', [
            'Presenta una alegoría, la aplica a la actualidad y señala los límites de la comparación.',
            'Narra la vida del filósofo griego que inventó la alegoría.', 'Da instrucciones para usar las redes sociales de forma segura y evitar los algoritmos que nos encierran.', 'Compara dos países según el uso que hacen de las redes.'],
         'Primer párrafo: alegoría; segundo: aplicación y límites.', 'Mira qué hace cada párrafo.'),
        ('C', '¿Cuál es la diferencia clave que el autor señala entre los prisioneros y los usuarios de redes?', [
            'Los usuarios pueden elegir buscar otras fuentes; los prisioneros no.', 'Los prisioneros tienen acceso a más fuentes de información que los usuarios de redes.',
            'Los usuarios no ven imágenes, sino solo textos escritos.', 'No hay ninguna diferencia: ambos están igual de atrapados.'],
         'El autor destaca la posibilidad de elegir.', 'Lee después de «Sin embargo».'),
        ('C', '¿Qué supuesto sobre los algoritmos asume el texto?', [
            'Que tienden a mostrarnos contenidos que confirman lo que ya pensamos.', 'Que siempre muestran la verdad completa, sin ningún tipo de filtro ni de selección.',
            'Que no influyen en los contenidos que vemos en las redes.', 'Que fueron inventados por los antiguos filósofos griegos.'],
         'El texto parte de esa idea para hacer la comparación.', 'Lee la primera oración del segundo párrafo.'),
    ]),
    (2, 'Columna: la jornada única', """
La jornada única, que extiende el tiempo de los estudiantes en el colegio, se ha presentado como una solución a la baja calidad educativa. Pero más horas no significan, por sí solas, mejor educación.

Si las horas adicionales se llenan con más de lo mismo —clases magistrales, copiar del tablero—, el resultado será cansancio, no aprendizaje. Además, muchos colegios no tienen comedores adecuados, ni espacios para el deporte o las artes, ni docentes suficientes para cubrir la jornada.

Para que funcione, la jornada única debe venir acompañada de infraestructura, alimentación escolar de calidad y una propuesta pedagógica que aproveche el tiempo extra en actividades distintas: proyectos, lectura, deporte, arte, refuerzo personalizado.

No se trata de rechazar la medida, sino de exigir que se haga bien. De lo contrario, tendremos estudiantes más tiempo en el colegio, pero no más tiempo aprendiendo.
""", [
        ('L', 'En el segundo párrafo, la expresión «más de lo mismo» se refiere a', [
            'repetir las mismas prácticas de clase tradicionales.', 'dar más vacaciones a los estudiantes y docentes.',
            'contratar más docentes para cubrir las horas.', 'construir más colegios en las zonas rurales.'],
         'Lo explica entre rayas: clases magistrales, copiar del tablero.', 'Lee lo que está entre rayas.'),
        ('L', '¿Qué condiciones exige el autor para que funcione la jornada única?', [
            'Infraestructura, alimentación de calidad y una propuesta pedagógica.', 'Más exámenes y más tareas para la casa.',
            'Menos docentes, más horas de clase magistral y más tareas para la casa.', 'Más horas de clase y menos tiempo de descanso.'],
         'El tercer párrafo las enumera.', 'Lee el tercer párrafo.'),
        ('I', '¿Cuál es la tesis del autor?', [
            'La jornada única solo mejora la educación si se implementa con condiciones adecuadas.',
            'La jornada única debe eliminarse porque cansa a los estudiantes.', 'Más horas en el colegio siempre mejoran la calidad de la educación, sin importar cómo se usen.', 'Los estudiantes no quieren estudiar más horas en el colegio.'],
         'Lo resume en el primer y en el último párrafo.', 'Compara el inicio y el final.'),
        ('I', '¿Qué función tiene el último párrafo?', [
            'Aclarar la postura y anticipar que no se opone a la medida.', 'Presentar datos nuevos sobre colegios con jornada única.',
            'Cambiar de tema y hablar de la alimentación escolar.', 'Contar una anécdota personal del autor como estudiante.'],
         'Dice «No se trata de rechazar la medida».', 'Lee la primera oración del último párrafo.'),
        ('C', '¿Qué haría más sólido el argumento?', [
            'Datos sobre resultados de colegios con jornada única con y sin las condiciones propuestas.',
            'Más adjetivos que expresen la preocupación del autor.', 'Una anécdota personal del autor sobre lo que vivió como estudiante en un colegio con jornada única.', 'La opinión de un deportista famoso sobre la educación.'],
         'Evidencia comparativa permitiría comprobar la tesis.', '¿Qué demostraría que las condiciones importan?'),
        ('C', 'La frase final «más tiempo en el colegio, pero no más tiempo aprendiendo» se basa en', [
            'la distinción entre cantidad de tiempo y calidad del aprendizaje.', 'una estadística oficial sobre el rendimiento de los estudiantes.',
            'una cita de un experto en educación de otro país.', 'la opinión mayoritaria de los estudiantes encuestados.'],
         'Contrasta estar en el colegio con aprender.', 'Analiza la oposición en la frase.'),
    ]),
    (2, 'Ensayo: ¿es justo heredar?', """
La herencia plantea una tensión moral. Por un lado, parece natural que los padres quieran dejar lo que han construido a sus hijos: el deseo de cuidar a quienes amamos no termina con la muerte. Por otro lado, la herencia hace que algunas personas empiecen la vida con grandes ventajas que no se ganaron, mientras otras empiezan sin nada.

Quienes defienden la herencia argumentan que prohibirla desincentivaría el trabajo y el ahorro: ¿para qué esforzarse si no se puede dejar nada? Quienes la cuestionan responden que una sociedad que se dice basada en el mérito no puede aceptar que el lugar de nacimiento determine tanto las oportunidades.

Muchos países han buscado un punto intermedio: permitir la herencia, pero gravar las más grandes con impuestos y usar esos recursos en educación y salud públicas. Así, se respeta el deseo de los padres sin renunciar del todo a la igualdad de oportunidades.
""", [
        ('L', 'En el último párrafo, «gravar» significa', [
            'imponer un impuesto.', 'grabar en piedra.', 'aumentar el valor de la herencia.', 'prohibir.'],
         'Se refiere a aplicar impuestos a las herencias grandes.', 'Lee el resto de la oración.'),
        ('L', 'La pregunta «¿para qué esforzarse si no se puede dejar nada?» expresa', [
            'el argumento de quienes defienden la herencia.', 'la opinión de quienes cuestionan la herencia.',
            'la conclusión del autor.', 'una duda del lector.'],
         'Está en la parte que presenta a «quienes defienden».', '¿De quién es el argumento?'),
        ('I', '¿Cuál es la estructura del texto?', [
            'Plantea un dilema, expone dos posturas y presenta una salida intermedia.', 'Narra la historia de una familia que discute durante años por la herencia de los padres.',
            'Define los términos jurídicos que se usan en las herencias.', 'Enumera las leyes sobre herencias que tienen varios países.'],
         'Primer párrafo: tensión; segundo: posturas; tercero: punto intermedio.', 'Mira qué hace cada párrafo.'),
        ('I', '¿Qué valor entra en tensión con el deseo de heredar?', [
            'La igualdad de oportunidades.', 'El ahorro de las familias.', 'El trabajo de los hijos.', 'El amor entre padres e hijos.'],
         'La herencia da ventajas no ganadas a algunos.', 'Lee el final del primer párrafo.'),
        ('C', 'El argumento de que «el lugar de nacimiento determina las oportunidades» supone que', [
            'una sociedad justa debería premiar el mérito y no el origen.', 'el mérito no existe y todo depende de la suerte.',
            'todos nacen con las mismas oportunidades, sin importar su familia.', 'la herencia aumenta la igualdad entre las personas.'],
         'Se apoya en el ideal de una sociedad basada en el mérito.', 'Lee el argumento de quienes la cuestionan.'),
        ('C', '¿Qué objeción podría hacerse a la solución intermedia?', [
            'Que no está claro desde qué monto una herencia es «grande» ni si los impuestos se usarían bien.',
            'Que respeta demasiado el deseo de los padres de dejarles todo lo que construyeron a sus hijos.', 'Que menciona la educación y la salud públicas como destino.', 'Que es muy corta y no explica por qué se propone.'],
         'La propuesta deja abiertas preguntas prácticas importantes.', 'Piensa en cómo se aplicaría.'),
    ]),
    (2, 'Carta abierta: el río no es un basurero', """
A los habitantes del municipio:

Cada semana, los voluntarios que limpiamos las orillas del río sacamos entre 300 y 500 kilos de basura: botellas, bolsas, llantas y hasta colchones. El problema no es de unos pocos: es de todos los que miramos para otro lado.

Algunos dicen que la culpa es de la alcaldía, que no recoge la basura con frecuencia. Es cierto que el servicio es insuficiente, y lo hemos denunciado. Pero ningún camión recolector obliga a nadie a tirar un colchón al agua.

Les pedimos tres cosas: no arrojar residuos, denunciar a quien lo haga y unirse a las jornadas de limpieza del primer sábado de cada mes. El río nos da agua, pesca y paisaje. Lo mínimo es no convertirlo en lo que no es.

Colectivo Ribera Limpia
""", [
        ('L', '¿Cuánta basura sacan los voluntarios cada semana?', ['Entre 300 y 500 kilos.', 'Entre 30 y 50 kilos.',
                                                                    'Más de una tonelada.', 'Menos de 100 kilos.'],
         'El primer párrafo lo dice.', 'Lee el primer párrafo.'),
        ('L', 'En la frase «miramos para otro lado», el autor se refiere a', [
            'la indiferencia ante el problema.', 'la dirección del río.', 'la vista del paisaje.', 'una costumbre de los pescadores.'],
         'Es una expresión figurada que significa ignorar algo.', '¿Qué hace quien mira para otro lado?'),
        ('I', '¿Cuál es el propósito de la carta?', [
            'Movilizar a la comunidad para cuidar el río.', 'Felicitar a la alcaldía por su servicio de recolección.', 'Ofrecer servicios de limpieza pagados a los vecinos.', 'Narrar un paseo de los voluntarios por las orillas.'],
         'Termina con tres peticiones concretas.', 'Lee el último párrafo.'),
        ('I', '¿Cómo responde la carta a quienes culpan a la alcaldía?', [
            'Reconoce que el servicio es insuficiente, pero señala la responsabilidad individual.', 'Niega que haya problemas con el servicio de recolección de basura.',
            'Culpa solo a la alcaldía por toda la basura que llega al río y libera de responsabilidad a los vecinos.', 'No responde y pasa directamente a hacer sus peticiones.'],
         'Concede una parte («Es cierto que...») y luego argumenta («Pero...»).', 'Lee el segundo párrafo.'),
        ('C', '¿Qué estrategia argumentativa usa la carta en el segundo párrafo?', [
            'Concesión y refutación.', 'Cita de autoridad.', 'Pregunta retórica.', 'Analogía con otro país.'],
         'Acepta parte de la objeción y luego la contradice.', 'Busca «Es cierto que» y «Pero».'),
        ('C', '¿Qué dato fortalece la credibilidad del colectivo?', [
            'Que hacen limpiezas cada semana y cuantifican la basura recogida.', 'Que el colectivo tiene un nombre fácil de recordar.',
            'Que el río da agua, pesca y paisaje a todos los habitantes del municipio.', 'Que la carta está dirigida a todos los habitantes.'],
         'Mostrar su experiencia directa y datos concretos les da autoridad.', '¿Por qué creerles?'),
    ]),
    (2, 'Filosofía: ¿la libertad tiene límites?', """
Se suele decir que «mi libertad termina donde empieza la del otro». La frase parece sencilla, pero esconde una dificultad: ¿quién decide dónde está esa frontera?

Un pensador del siglo XIX propuso un criterio: la única razón legítima para limitar la libertad de alguien es evitar que cause daño a otros. Según esta idea, cada persona puede hacer con su vida lo que quiera, siempre que no perjudique a los demás.

El criterio ha sido muy influyente, pero no resuelve todos los casos. ¿Cuenta como daño una ofensa? ¿Y el daño que alguien se hace a sí mismo cuando afecta a su familia? ¿Es dañino un ruido a medianoche, o solo una molestia?

Tal vez la pregunta no tenga una respuesta definitiva. Lo que sí parece claro es que la libertad no es solo un derecho individual, sino también una práctica que se negocia en comunidad.
""", [
        ('L', 'En el segundo párrafo, la palabra «legítima» significa', [
            'justificada o válida.', 'escrita en una ley o en un código.', 'muy antigua.', 'secreta.'],
         'Se refiere a una razón aceptable para limitar la libertad.', 'Piensa en una razón «válida».'),
        ('L', 'Las preguntas del tercer párrafo sirven para', [
            'mostrar casos difíciles que el criterio del daño no resuelve fácilmente.', 'confirmar sin ninguna duda que el criterio del daño resuelve todos los casos posibles.',
            'pedir al lector que envíe su opinión sobre cada caso.', 'cambiar de tema y pasar a hablar de las leyes del país.'],
         'Cada pregunta plantea un caso límite.', 'Lee la oración anterior a las preguntas.'),
        ('I', '¿Cuál es el problema central que plantea el texto?', [
            'Cómo determinar dónde están los límites de la libertad.', 'Quién fue el pensador del siglo XIX que propuso el criterio.',
            'Por qué hay tanto ruido a medianoche en las ciudades.', 'Cómo se redactan las leyes sobre la libertad en un país.'],
         'El primer párrafo pregunta quién decide dónde está la frontera.', 'Lee el primer párrafo.'),
        ('I', '¿Qué postura asume el autor en la conclusión?', [
            'Que la libertad se define también en la convivencia, aunque no haya respuesta definitiva.',
            'Que la libertad no tiene límites y cada uno decide por sí mismo.', 'Que el criterio del daño es perfecto y permite resolver con claridad todos los casos que se presenten.', 'Que la libertad no existe porque siempre depende de otros.'],
         'Reconoce la dificultad y propone una idea más amplia.', 'Lee el último párrafo.'),
        ('C', '¿Por qué el ejemplo del ruido a medianoche es útil para la discusión?', [
            'Porque muestra que no siempre es claro si algo es un daño o solo una molestia.', 'Porque es un delito grave que la ley castiga con cárcel.',
            'Porque demuestra que la libertad individual no existe.', 'Porque es un ejemplo histórico que usó el pensador del siglo XIX para defender su criterio.'],
         'Ilustra la dificultad de trazar la frontera entre daño y molestia.', '¿Es un daño o una molestia?'),
        ('C', '¿Qué objeción podría plantearse a la frase popular del inicio?', [
            'Que no explica cómo resolver los casos en que las libertades chocan.', 'Que es demasiado larga y difícil de recordar.',
            'Que fue dicha por un filósofo famoso y no por la gente común que vive en comunidad.', 'Que no habla de libertad, sino de propiedad privada.'],
         'El texto mismo señala que la frase esconde la dificultad de definir la frontera.', 'Lee la segunda oración del texto.'),
    ]),
]
