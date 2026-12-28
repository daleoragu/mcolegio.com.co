"""Lectura de 6.° y 7.° (e7): 15 textos propios, 6 preguntas cada uno (L, L, I, I, C, C).
Tipo de texto: 0 = literario, 1 = informativo, 2 = argumentativo. La primera opción es la correcta."""

TEXTOS = [
    # ---------------------------------------------------------------- Textos literarios
    (0, 'La última función', """
El cine del pueblo iba a cerrar. Don Aurelio, el proyeccionista, llevaba cuarenta años encendiendo la misma máquina cada viernes, y esa noche sería la última.

Rocío llegó temprano con su hermano menor. Quería ver la película, pero sobre todo quería ver a don Aurelio. Él le había enseñado, cuando ella tenía siete años, que la luz viaja por la sala como un río y que «las historias no se ven con los ojos, sino con la memoria».

Cuando terminó la película, nadie se levantó. Las luces seguían apagadas. Desde la cabina se oyó un carraspeo, y luego la voz del anciano: «Gracias por venir todos estos años». Alguien empezó a aplaudir. Después, todos. Rocío no aplaudió: estaba ocupada guardando ese momento en la memoria, como él le había enseñado.
""", [
        ('L', '¿Cuántos años llevaba don Aurelio como proyeccionista?', ['Cuarenta.', 'Diecisiete.', 'Veinte.', 'Diez.'],
         'El texto dice: «llevaba cuarenta años encendiendo la misma máquina».', 'Lee el primer párrafo.'),
        ('L', '¿Con quién llegó Rocío al cine?', ['Con su hermano menor.', 'Con su mamá y su papá.', 'Sola, como todos los viernes.', 'Con don Aurelio.'],
         'Dice: «Rocío llegó temprano con su hermano menor».', 'Lee el inicio del segundo párrafo.'),
        ('I', '¿Por qué nadie se levantó al terminar la película?', ['Porque sabían que era la despedida y no querían que terminara.',
                                                                     'Porque estaban dormidos después de una película tan larga.', 'Porque las puertas del cine estaban cerradas con llave.',
                                                                     'Porque iba a empezar otra película.'],
         'Era la última función: el público se queda quieto porque es un momento de despedida.', '¿Qué tenía de especial esa noche?'),
        ('I', '¿Qué significa «las historias no se ven con los ojos, sino con la memoria»?', ['Que lo valioso de una historia es lo que recordamos de ella.',
                                                                                               'Que las películas se disfrutan más con los ojos cerrados y escuchando.',
                                                                                               'Que hay que olvidar las películas para ver otras.',
                                                                                               'Que el cine es aburrido sin recuerdos.'],
         'La frase dice que una historia vive en lo que guardamos de ella, no solo en lo que vimos.', 'Relaciónala con lo que hace Rocío al final.'),
        ('C', '¿Por qué el final, en el que Rocío no aplaude, es significativo?', ['Porque muestra que aplicó la enseñanza de don Aurelio.',
                                                                                    'Porque Rocío no estaba agradecida con don Aurelio.', 'Porque estaba enojada con el cine por cerrar sus puertas.',
                                                                                    'Porque no le gustó la película.'],
         'Rocío guarda el momento en la memoria: hace justo lo que él le enseñó.', 'Compara el final con la frase de don Aurelio.'),
        ('C', '¿Qué tema trata principalmente el cuento?', ['La despedida y el valor de los recuerdos.', 'Cómo funciona un proyector de cine antiguo.',
                                                            'Por qué cierran los negocios de los pueblos.', 'La rivalidad entre dos hermanos.'],
         'Todo gira en torno a una despedida y a guardar el momento.', 'Piensa en el ambiente de la última función.'),
    ]),
    (0, 'Poema: la quebrada', """
Baja la quebrada
cantando entre piedras,
lleva en su bolsillo
semillas y hierbas.

No sabe de prisa,
no sabe de reloj,
pero llega al río
sin pedir perdón.

Si la ensucias, calla;
si la secas, muere;
y con ella el monte
que tanto la quiere.
""", [
        ('L', '¿Qué lleva la quebrada «en su bolsillo»?', ['Semillas y hierbas.', 'Piedras y arena.', 'Peces y ranas.', 'Hojas secas y ramas.'],
         'Los versos 3 y 4 lo dicen.', 'Lee la primera estrofa.'),
        ('L', '¿A dónde llega la quebrada?', ['Al río.', 'Al mar.', 'Al monte.', 'A la ciudad.'],
         'El verso dice: «pero llega al río».', 'Lee la segunda estrofa.'),
        ('I', '¿Qué figura literaria hay en «Baja la quebrada cantando»?', ['Personificación.', 'Comparación con «como».',
                                                                           'Pregunta retórica.', 'Enumeración de números.'],
         'Cantar es una acción humana atribuida a la quebrada: es una personificación.', '¿Las quebradas cantan de verdad?'),
        ('I', '¿Qué quiere decir «No sabe de prisa, no sabe de reloj»?', ['Que la quebrada avanza a su propio ritmo, sin afán.',
                                                                         'Que la quebrada es tan lenta que nunca llega al río.', 'Que no tiene agua suficiente.',
                                                                         'Que se perdió en el monte.'],
         'La quebrada no tiene horarios, pero igual llega: avanza a su ritmo.', 'Lee los versos siguientes.'),
        ('C', '¿Qué mensaje transmite la última estrofa?', ['Que dañar la quebrada también daña la vida que depende de ella.',
                                                            'Que las quebradas hablan y cantan como las personas.', 'Que el monte odia a la quebrada porque se lleva sus semillas.',
                                                            'Que hay que secar las quebradas.'],
         'Si la quebrada muere, muere «con ella el monte».', 'Lee la última estrofa.'),
        ('C', '¿Por qué el poeta usa rima y versos cortos?', ['Para darle musicalidad, como el sonido del agua.',
                                                              'Para que el poema parezca una noticia.', 'Para explicar datos científicos sobre el agua.',
                                                              'Porque no tenía más palabras.'],
         'El ritmo del poema recuerda el movimiento y el canto de la quebrada.', 'Lee el poema en voz alta.'),
    ]),
    (0, 'El mensaje equivocado', """
Martín escribió en el chat del curso: «Mañana no hay clase de Sociales, la profe está enferma». Lo había escuchado en el pasillo, a medias.

En diez minutos, el mensaje tenía treinta reacciones. Alguien agregó que tampoco había Matemáticas. Otro dijo que el colegio estaría cerrado.

Al día siguiente, la mitad del curso llegó sin la tarea de Sociales. La profesora Inés estaba allí, con una bufanda y voz ronca. «Estuve enferma», dijo, «pero ya volví».

Martín sintió que la cara le ardía. Después de clase, se acercó a la profesora y le explicó lo que había pasado. Esa tarde, escribió en el chat: «Ayer publiqué algo sin confirmar. Fue mi culpa. Perdón».
""", [
        ('L', '¿Dónde escuchó Martín la información?', ['En el pasillo.', 'En la rectoría.', 'En la televisión.', 'En su casa.'],
         'Dice: «Lo había escuchado en el pasillo, a medias».', 'Lee el primer párrafo.'),
        ('L', '¿Cuántas reacciones tenía el mensaje en diez minutos?', ['Treinta.', 'Diez.', 'Cincuenta.', 'Tres.'],
         'El texto dice: «el mensaje tenía treinta reacciones».', 'Busca un número en el segundo párrafo.'),
        ('I', '¿Qué muestra el segundo párrafo?', ['Cómo un rumor crece cuando se comparte sin verificar.',
                                                   'Que el colegio cerró de verdad ese día.', 'Que Martín tenía razón desde el principio sobre la profesora.',
                                                   'Que la profesora escribió en el chat.'],
         'Cada persona agrega algo falso y el rumor se agranda.', '¿Qué agregaron los demás?'),
        ('I', '¿Por qué a Martín «le ardía la cara»?', ['Porque sintió vergüenza.', 'Porque tenía fiebre.',
                                                         'Porque hacía mucho sol en el salón.', 'Porque estaba feliz.'],
         'Es una expresión que indica vergüenza.', '¿Cómo te sentirías si causaras ese problema?'),
        ('C', '¿Qué opinas de la forma en que Martín corrigió su error?', ['Fue responsable: reconoció el error ante la profesora y el curso.',
                                                                          'Fue innecesaria, porque nadie se había dado cuenta de quién escribió.',
                                                                          'Fue exagerada, porque no era su culpa.',
                                                                          'Fue injusta con sus compañeros.'],
         'Reconocer públicamente un error es una forma madura de repararlo.', 'Lee el último párrafo.'),
        ('C', '¿Qué enseñanza sobre el uso de redes deja el relato?', ['Hay que confirmar la información antes de compartirla.',
                                                                       'Hay que salirse de los chats del curso.', 'Los profesores no deben enfermarse en época de tareas.',
                                                                       'Las tareas no son importantes.'],
         'Todo el problema empezó por publicar algo sin confirmar.', 'Lee el mensaje final de Martín.'),
    ]),
    (0, 'El viejo y el árbol de mango', """
En el patio de la casa de Ovidio había un árbol de mango tan viejo como él. Los vecinos le decían que lo cortara: las raíces levantaban el piso y en temporada los mangos caían sobre los techos.

Ovidio escuchaba y no respondía. En las tardes, se sentaba bajo la sombra con un radio pequeño. Los niños del barrio venían a recoger mangos y él les contaba historias de cuando el barrio era todo potrero.

Un año, Ovidio murió. Los vecinos se reunieron para decidir qué hacer con el árbol. Después de mucho hablar, nadie se atrevió a cortarlo. Ahora, en las tardes, los niños de entonces, ya adultos, se sientan bajo la sombra y les cuentan historias a sus hijos.
""", [
        ('L', '¿Qué problemas causaba el árbol, según los vecinos?', ['Las raíces levantaban el piso y los mangos caían en los techos.',
                                                                      'Daba demasiada sombra y no dejaba secar la ropa en el patio.', 'Atraía zancudos en temporada de lluvias.', 'No daba frutos.'],
         'El primer párrafo da esas dos razones.', 'Lee el primer párrafo.'),
        ('L', '¿Qué hacía Ovidio en las tardes?', ['Se sentaba bajo la sombra con un radio.', 'Cortaba las ramas que caían sobre los techos.',
                                                   'Vendía mangos en la esquina.', 'Dormía en la casa.'],
         'El segundo párrafo lo dice.', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué Ovidio no respondía a los vecinos?', ['Porque el árbol era muy valioso para él y no pensaba cortarlo.',
                                                              'Porque era sordo y no alcanzaba a escuchar lo que le decían los vecinos.', 'Porque estaba de acuerdo con ellos.', 'Porque no conocía a sus vecinos.'],
         'Seguía cuidando el árbol y compartiéndolo: su silencio era una forma de decir que no.', '¿Qué hizo Ovidio con el árbol?'),
        ('I', '¿Por qué nadie se atrevió a cortar el árbol después de la muerte de Ovidio?', ['Porque el árbol guardaba recuerdos de todos.',
                                                                                              'Porque estaba prohibido por ley cortar árboles en los patios.',
                                                                                              'Porque no tenían herramientas.',
                                                                                              'Porque ya no daba mangos.'],
         'Los niños crecieron bajo su sombra escuchando historias: el árbol se volvió parte de su memoria.', 'Lee el final.'),
        ('C', '¿Qué representa el árbol en el relato?', ['La memoria y la tradición que pasan de generación en generación.',
                                                         'Un problema para el barrio que nadie se atreve a resolver por respeto al viejo.', 'La riqueza de Ovidio.',
                                                         'El paso de la lluvia y de las estaciones.'],
         'Al final, los adultos repiten lo que hacía Ovidio: el árbol une generaciones.', 'Compara la primera y la última escena.'),
        ('C', '¿Qué cambia en la actitud de los vecinos a lo largo del relato?', ['Pasan de querer cortar el árbol a protegerlo.',
                                                                                  'Pasan de cuidar el árbol a querer cortarlo.', 'No cambia nada en toda la historia.',
                                                                                  'Se van del barrio.'],
         'Al principio piden cortarlo; al final nadie se atreve.', 'Busca qué querían al inicio y qué deciden al final.'),
    ]),
    (0, 'Fábula: el loro que repetía', """
En una finca del Tolima vivía un loro que repetía todo lo que oía. Un día escuchó al gallo decir que el perro se había comido los huevos. El loro lo gritó por toda la finca.

La gallina dejó de hablarle al perro. El gato se burló de él. Las vacas lo miraban de reojo. El perro, triste, se fue a dormir lejos del patio.

Días después, la dueña de la finca encontró los huevos rotos junto a un hueco: había sido una zarigüeya. El loro quiso arreglar las cosas, pero ya nadie le creía nada de lo que repetía.

*Moraleja: quien repite sin saber, daña sin querer.*
""", [
        ('L', '¿Quién dijo primero que el perro se había comido los huevos?', ['El gallo.', 'El loro.', 'La gallina.', 'La dueña.'],
         'El loro lo escuchó al gallo.', 'Lee el primer párrafo.'),
        ('L', '¿Quién se comió realmente los huevos?', ['Una zarigüeya.', 'El perro de la finca.', 'El gato.', 'El loro.'],
         'El tercer párrafo dice: «había sido una zarigüeya».', 'Lee el tercer párrafo.'),
        ('I', '¿Por qué el perro se fue a dormir lejos?', ['Porque todos lo rechazaban por algo que no hizo.',
                                                           'Porque tenía calor y buscaba sombra.', 'Porque buscaba a la zarigüeya que se comió los huevos.',
                                                           'Porque la dueña lo regañó.'],
         'La gallina, el gato y las vacas lo trataron mal: se sintió rechazado.', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué al final nadie le cree al loro?', ['Porque perdió su credibilidad al difundir algo falso.',
                                                          'Porque se quedó sin voz de tanto gritar el rumor por toda la finca.', 'Porque se fue de la finca por unos días.',
                                                          'Porque hablaba otro idioma.'],
         'Después de su error, los demás dudan de todo lo que repite.', '¿Qué pasó después de que repitió el rumor?'),
        ('C', '¿Qué significa la moraleja?', ['Que difundir algo sin verificar puede hacer daño aunque no sea la intención.',
                                              'Que los loros son malos y no se debe confiar en ellos, aunque digan la verdad.', 'Que hay que hablar mucho para que nos crean.',
                                              'Que los perros siempre comen huevos.'],
         'El loro no quería dañar al perro, pero repetir sin saber le hizo daño.', 'Relaciona la moraleja con lo que hizo el loro.'),
        ('C', '¿Por qué esta fábula sigue siendo útil hoy?', ['Porque los rumores se difunden muy rápido en las redes sociales.',
                                                              'Porque en las fincas colombianas todavía hay loros que repiten lo que oyen.', 'Porque las zarigüeyas comen huevos.',
                                                              'Porque las vacas miran de reojo.'],
         'Repetir sin verificar es un problema actual en los chats y redes.', 'Piensa en situaciones parecidas que conoces.'),
    ]),
    # ---------------------------------------------------------------- Textos informativos
    (1, 'Las abejas sin aguijón', """
No todas las abejas pican. En Colombia hay más de cien especies de abejas sin aguijón, conocidas como meliponas o angelitas. Viven en troncos huecos, paredes de barro o colmenas que construyen las comunidades.

Su miel es más líquida y ácida que la de la abeja europea. Se ha usado durante siglos como remedio casero, aunque su valor medicinal todavía se estudia.

Estas abejas son excelentes polinizadoras de plantas nativas. Sin embargo, la deforestación y el uso de pesticidas han reducido sus poblaciones. La meliponicultura, que es la cría responsable de estas abejas, ayuda a conservarlas y genera ingresos para familias campesinas.
""", [
        ('L', '¿Cómo se conocen las abejas sin aguijón?', ['Como meliponas o angelitas.', 'Como abejas europeas.', 'Como avispas de monte o abejorros.', 'Como abejorros.'],
         'El texto dice: «conocidas como meliponas o angelitas».', 'Lee el primer párrafo.'),
        ('L', '¿Cómo es su miel?', ['Más líquida y ácida.', 'Más espesa y dulce.', 'Igual a la europea.', 'De color negro.'],
         'Dice: «más líquida y ácida que la de la abeja europea».', 'Lee el segundo párrafo.'),
        ('I', '¿Qué es la meliponicultura?', ['La cría responsable de abejas sin aguijón.', 'Un pesticida natural.',
                                              'Una enfermedad de las abejas sin aguijón.', 'Un tipo de miel.'],
         'El texto la define en el último párrafo.', 'Busca la palabra en el último párrafo.'),
        ('I', '¿Por qué la frase «todavía se estudia» es importante?', ['Porque indica que no está comprobado que la miel cure.',
                                                                        'Porque dice que la miel de angelita es mala para la salud.', 'Porque la miel es nueva.',
                                                                        'Porque nadie la conoce.'],
         'El autor aclara que el uso tradicional no equivale a una prueba científica.', 'Lee la oración completa.'),
        ('C', '¿Qué propone el texto como solución al problema de estas abejas?', ['La cría responsable, que las conserva y da ingresos.',
                                                                                    'Prohibir la venta de miel de abejas nativas en todo el país.', 'Usar más pesticidas para proteger las colmenas.',
                                                                                    'Llevar abejas europeas.'],
         'El último párrafo presenta la meliponicultura como solución.', 'Lee la última oración.'),
        ('C', '¿Cuál es la intención principal del texto?', ['Dar a conocer estas abejas y la importancia de conservarlas.',
                                                            'Vender miel de angelita a las familias campesinas de la región.', 'Asustar con las picaduras de las abejas.',
                                                            'Contar una leyenda.'],
         'Informa cómo son, qué aportan y por qué están en riesgo.', 'Mira de qué trata cada párrafo.'),
    ]),
    (1, 'Cómo funciona una vacuna', """
Cuando un virus o una bacteria entra al cuerpo, el sistema inmunitario lo reconoce como un invasor y fabrica anticuerpos para combatirlo. Ese proceso toma tiempo, y mientras tanto la persona puede enfermarse.

Una vacuna le muestra al sistema inmunitario una versión inofensiva del microbio, o solo una parte de él. Así, el cuerpo aprende a reconocerlo y queda con memoria. Si un día llega el microbio de verdad, el cuerpo responde rápido y la enfermedad no se desarrolla o es más leve.

Cuando la mayoría de una comunidad está vacunada, el microbio circula menos. Esto protege también a quienes no pueden vacunarse, como los recién nacidos o algunas personas enfermas.
""", [
        ('L', '¿Qué fabrica el cuerpo para combatir un microbio?', ['Anticuerpos.', 'Vitaminas.', 'Bacterias buenas.', 'Virus.'],
         'El primer párrafo dice que fabrica anticuerpos.', 'Lee la primera oración.'),
        ('L', '¿Quiénes no pueden vacunarse, según el texto?', ['Recién nacidos y algunas personas enfermas.', 'Los deportistas de alto rendimiento y los niños.',
                                                               'Los adultos mayores sanos.', 'Los estudiantes de colegio.'],
         'El último párrafo los nombra.', 'Lee el último párrafo.'),
        ('I', '¿Por qué con una vacuna la enfermedad es más leve?', ['Porque el cuerpo ya sabe reconocer el microbio y responde rápido.',
                                                                     'Porque la vacuna mata todos los microbios que hay en el cuerpo.',
                                                                     'Porque la vacuna es un remedio.', 'Porque el cuerpo se duerme.'],
         'La memoria del sistema inmunitario permite una respuesta rápida.', 'Lee el segundo párrafo.'),
        ('I', '¿Qué quiere decir «queda con memoria»?', ['Que el cuerpo recuerda cómo defenderse de ese microbio.',
                                                          'Que la persona estudia mejor después de vacunarse.', 'Que no olvida las fechas de las vacunas.',
                                                          'Que el microbio se queda viviendo en el cuerpo.'],
         'Es una forma de decir que el sistema inmunitario aprende.', '¿Qué aprende el cuerpo?'),
        ('C', '¿Qué argumento da el texto para vacunarse aunque uno esté sano?', ['Que protege también a quienes no pueden vacunarse.',
                                                                                  'Que la vacuna es obligatoria por ley.', 'Que es gratis en todos los centros de salud del país.',
                                                                                  'Que da energía.'],
         'El último párrafo explica el beneficio para la comunidad.', 'Lee el último párrafo.'),
        ('C', '¿Cómo está organizada la explicación?', ['Primero el problema, luego cómo actúa la vacuna y al final su efecto en la comunidad.',
                                                        'Como una historia con personajes que se enferman y se curan.', 'Como una lista de compras.',
                                                        'Como un diálogo entre dos médicos que discuten sobre las vacunas y sus efectos secundarios.'],
         'Cada párrafo da un paso de la explicación.', '¿De qué trata cada párrafo?'),
    ]),
    (1, 'Infografía: el agua en el planeta', """
Aunque la Tierra parece un planeta de agua, casi toda es salada.

- **97 %** del agua está en los océanos y es salada.
- **3 %** es agua dulce. De esa pequeña parte, la mayoría está congelada en glaciares y polos o bajo la tierra.
- Menos del **1 %** del agua dulce está en ríos y lagos, al alcance de las personas.

Colombia es uno de los países con más agua dulce del mundo, gracias a sus páramos, sus lluvias y sus grandes ríos.
""", [
        ('L', '¿Qué porcentaje del agua del planeta es salada?', ['97 %.', '3 %.', '1 %.', '50 %.'],
         'El primer punto dice 97 %.', 'Lee el primer punto.'),
        ('L', '¿Dónde está la mayor parte del agua dulce?', ['Congelada o bajo la tierra.', 'En los ríos y quebradas.', 'En los lagos, lagunas y ciénagas.', 'En el mar.'],
         'El segundo punto lo explica.', 'Lee el segundo punto.'),
        ('I', '¿Qué conclusión se puede sacar de los datos?', ['El agua dulce disponible es muy poca y hay que cuidarla.',
                                                              'Hay agua dulce de sobra para todo el planeta durante siglos.', 'El agua del mar se puede tomar sin tratarla.',
                                                              'Los glaciares son ríos.'],
         'Menos del 1 % del agua dulce está al alcance: es un recurso escaso.', 'Mira los porcentajes.'),
        ('I', '¿Por qué la primera oración empieza con «Aunque»?', ['Para contrastar lo que parece con lo que en realidad pasa.',
                                                                    'Para dar un ejemplo.', 'Para terminar el texto con una conclusión.',
                                                                    'Para hacer una pregunta al lector sobre el agua que consume en casa.'],
         '«Aunque» introduce una oposición: parece que hay mucha agua, pero casi toda es salada.', '¿Qué dos ideas se oponen?'),
        ('C', '¿Para qué usa el texto porcentajes?', ['Para mostrar la proporción de forma clara y precisa.', 'Para hacer cálculos difíciles.',
                                                      'Para confundir al lector con muchos números difíciles de comparar.', 'Para vender agua.'],
         'Los porcentajes permiten comparar fácilmente las cantidades.', '¿Qué compara el texto?'),
        ('C', '¿Qué idea del final podría hacer sentir orgullo y responsabilidad a un colombiano?', ['Que Colombia es uno de los países con más agua dulce.',
                                                                                                     'Que el mar es salado.', 'Que los polos del planeta están congelados casi todo el año.',
                                                                                                     'Que en Colombia hay lagos y lagunas.'],
         'Tener tanta agua es una riqueza que implica cuidarla.', 'Lee la última oración.'),
    ]),
    (1, 'Los cuentos populares', """
Los cuentos populares son relatos que se transmiten de boca en boca durante generaciones. Por eso no tienen un autor conocido y existen muchas versiones de una misma historia.

En Colombia son famosos los cuentos de Tío Conejo, un personaje astuto que, aunque es pequeño, logra engañar a animales más grandes y fuertes, como Tío Tigre. Estos relatos se cuentan en muchas regiones y cada narrador les agrega algo propio.

Los cuentos populares cumplen varias funciones: entretienen, enseñan valores y conservan la manera de hablar y de ver el mundo de una comunidad.
""", [
        ('L', '¿Por qué los cuentos populares no tienen autor conocido?', ['Porque se transmiten de boca en boca durante generaciones.',
                                                                          'Porque los autores se esconden para no ser criticados.', 'Porque son nuevos.',
                                                                          'Porque están prohibidos.'],
         'El primer párrafo lo explica con «Por eso».', 'Lee el primer párrafo.'),
        ('L', '¿Qué animal engaña Tío Conejo, según el texto?', ['Tío Tigre.', 'Tío Zorro.', 'Tía Tortuga.', 'Tío Lobo.'],
         'El segundo párrafo nombra a Tío Tigre.', 'Lee el segundo párrafo.'),
        ('I', '¿Qué cualidad representa Tío Conejo?', ['La inteligencia frente a la fuerza.', 'La fuerza física del más grande.',
                                                       'La pereza de los animales.', 'La tristeza.'],
         'Es pequeño pero astuto: vence con ingenio a los más fuertes.', '¿Cómo gana Tío Conejo?'),
        ('I', '¿Por qué existen muchas versiones de una misma historia?', ['Porque cada narrador le agrega algo propio.',
                                                                          'Porque nadie la recuerda.', 'Porque está escrita en libros diferentes.',
                                                                          'Porque es un invento reciente.'],
         'Al pasar de boca en boca, cada persona la cambia un poco.', 'Relaciona el primer y el segundo párrafo.'),
        ('C', '¿Qué función de los cuentos populares es más importante para una comunidad, según el texto?', ['Conservar su forma de hablar y ver el mundo.',
                                                                                                               'Vender libros de cuentos.', 'Asustar a los niños.',
                                                                                                               'Reemplazar las clases de la escuela por relatos.'],
         'El texto destaca que conservan la identidad de la comunidad.', 'Lee el último párrafo.'),
        ('C', '¿Qué tipo de texto es este?', ['Expositivo: explica qué son los cuentos populares.', 'Narrativo: es un cuento de Tío Conejo y Tío Tigre.',
                                              'Una noticia.', 'Un poema.'],
         'No cuenta una historia: explica un tema.', '¿Hay una aventura o una explicación?'),
    ]),
    (1, 'Biografía breve: una científica colombiana imaginada', """
*Este texto presenta un personaje inventado para practicar la lectura de biografías.*

Elena Murillo nació en Istmina, Chocó, en 1975. Desde niña acompañaba a su abuela a recoger plantas medicinales en la selva y anotaba en un cuaderno para qué servía cada una.

Estudió biología en la universidad y luego hizo un doctorado sobre las plantas del Pacífico. Trabajó con comunidades para registrar sus conocimientos, siempre con su permiso y reconociendo que esos saberes les pertenecen.

Hoy dirige un jardín botánico en Quibdó, donde enseña a niños y jóvenes. Suele decir: «La ciencia también se aprende escuchando a los mayores».
""", [
        ('L', '¿Dónde nació Elena Murillo?', ['En Istmina, Chocó.', 'En Quibdó, Chocó.', 'En Bogotá.', 'En Tumaco, Nariño.'],
         'Dice: «nació en Istmina, Chocó».', 'Lee el inicio del segundo párrafo.'),
        ('L', '¿Qué dirige hoy?', ['Un jardín botánico en Quibdó.', 'Una universidad en Medellín.', 'Un hospital en el Chocó.', 'Una finca.'],
         'El último párrafo lo dice.', 'Lee el último párrafo.'),
        ('I', '¿Cómo influyó su infancia en su profesión?', ['Le despertó el interés por las plantas.', 'No tuvo ninguna relación con lo que estudió.',
                                                             'La alejó de la ciencia.', 'La hizo médica.'],
         'Desde niña recogía plantas y anotaba sus usos; luego estudió biología de plantas.', 'Compara su niñez con lo que estudió.'),
        ('I', '¿Por qué pedía permiso a las comunidades?', ['Porque reconocía que esos saberes les pertenecen.',
                                                            'Porque era obligatorio para poder viajar a la selva.', 'Porque no sabía nada.',
                                                            'Porque quería venderlos.'],
         'El texto dice que reconocía que esos conocimientos son de las comunidades.', 'Lee el tercer párrafo.'),
        ('C', '¿Por qué el texto aclara al inicio que el personaje es inventado?', ['Para no presentar como real algo que no lo es.',
                                                                                    'Porque la biografía es aburrida.',
                                                                                    'Porque el Chocó no aparece en los mapas actuales.', 'Para que no se lea.'],
         'Aclarar que es ficción es honesto con el lector.', 'Lee la nota en cursiva.'),
        ('C', '¿Qué idea defiende la frase final de Elena?', ['Que el conocimiento tradicional también aporta a la ciencia.',
                                                              'Que los mayores no saben de ciencia moderna y hay que corregirlos.', 'Que la ciencia solo está en los libros.',
                                                              'Que no hay que estudiar.'],
         'Valora aprender escuchando a los mayores.', 'Lee la cita del final.'),
    ]),
    # ---------------------------------------------------------------- Textos argumentativos
    (2, '¿Celulares en el salón?', """
Algunos colegios prohíben los celulares en clase. Creo que, en lugar de prohibirlos del todo, deberíamos aprender a usarlos bien.

En primer lugar, el celular puede ser una herramienta de estudio: sirve para consultar un diccionario, ver un video explicativo o tomar foto del tablero. En segundo lugar, prohibirlo no enseña a usarlo con responsabilidad; solo aplaza el problema.

Es cierto que puede distraer, sobre todo con las redes sociales. Por eso propongo acuerdos claros: celulares en silencio y guardados, y que el profesor indique cuándo se usan para una actividad.

Aprender a controlar el celular también es aprender para la vida.
""", [
        ('L', '¿Qué propone el autor en lugar de prohibir los celulares?', ['Aprender a usarlos bien con acuerdos claros.',
                                                                           'Prohibirlos en todo el colegio.', 'Usarlos sin límites durante todas las clases.',
                                                                           'Cambiarlos por tabletas.'],
         'La tesis está en el primer párrafo y la propuesta en el tercero.', 'Lee el primer y el tercer párrafo.'),
        ('L', '¿Qué usos del celular para estudiar menciona?', ['Diccionario, video explicativo y foto del tablero.',
                                                                'Juegos y música para descansar.', 'Llamadas, chats y mensajes con los compañeros.', 'Compras en línea.'],
         'El segundo párrafo los nombra.', 'Lee el segundo párrafo.'),
        ('I', '¿Para qué el autor escribe «Es cierto que puede distraer»?', ['Para reconocer una objeción y responderla.',
                                                                            'Para cambiar de opinión.', 'Para apoyar la prohibición de los celulares.',
                                                                            'Para terminar el texto.'],
         'Admite un argumento contrario y luego propone cómo manejarlo.', '¿Qué hace justo después de esa frase?'),
        ('I', '¿Cuál es la tesis del texto?', ['Hay que aprender a usar el celular en clase en vez de prohibirlo.',
                                               'Los celulares son malos y deben quedarse en la casa durante la semana.', 'Las redes sociales son útiles.',
                                               'Los profesores deben usar el celular en todas las clases.'],
         'La tesis es la idea que el autor defiende en todo el texto.', 'Busca «Creo que».'),
        ('C', '¿Cuál de estos datos fortalecería el argumento del autor?', ['Un estudio que muestre mejoras al usar el celular con reglas claras.',
                                                                           'Que los celulares son caros.', 'Que hay muchas marcas de celulares en el mercado.',
                                                                           'Que a los jóvenes les gustan mucho las redes sociales y los videos cortos.'],
         'Una evidencia de resultados positivos apoya la propuesta.', '¿Qué haría más convincente la propuesta?'),
        ('C', '¿Qué debilidad tiene el argumento?', ['No explica qué hacer si los acuerdos no se cumplen.',
                                                     'No tiene tesis.', 'No da ninguna razón que apoye la propuesta del autor.', 'Está a favor de prohibir.'],
         'La propuesta depende de que todos cumplan, y el texto no dice qué pasa si no.', 'Piensa en qué pasaría si alguien no respeta el acuerdo.'),
    ]),
    (2, 'Opinión: más tiempo para leer por gusto', """
En muchos colegios se lee solo para responder preguntas y sacar una nota. Así, la lectura se vuelve una obligación y muchos estudiantes terminan diciendo que «no les gusta leer».

Propongo que cada semana haya una hora de lectura libre: cada estudiante escoge qué leer —cómics, novelas, revistas o libros de ciencia— sin talleres ni calificación.

Quienes leen por gusto leen más, y quienes leen más amplían su vocabulario y comprenden mejor. Además, elegir sus propias lecturas les da a los estudiantes la oportunidad de descubrir qué les apasiona.

Algunos dirán que es una hora «perdida». Yo creo que es una inversión: lo que se gana en ganas de leer se nota en todas las materias.
""", [
        ('L', '¿Qué propone el autor?', ['Una hora semanal de lectura libre.', 'Más exámenes de comprensión lectora.', 'Quitar los libros de texto.', 'Leer solo novelas.'],
         'El segundo párrafo presenta la propuesta.', 'Lee el segundo párrafo.'),
        ('L', '¿Qué materiales se podrían leer en esa hora?', ['Cómics, novelas, revistas o libros de ciencia.', 'Solo los textos escolares de cada materia.',
                                                               'Solo poemas.', 'Solo periódicos.'],
         'Están entre guiones en el segundo párrafo.', 'Lee entre los guiones.'),
        ('I', '¿Qué problema identifica el autor en el primer párrafo?', ['Leer solo por nota hace que la lectura parezca una obligación.',
                                                                          'Que no hay suficientes libros en la biblioteca del colegio.', 'Que los profesores no leen.',
                                                                          'Que la biblioteca está cerrada.'],
         'Señala que leer solo para una nota quita el gusto.', 'Lee el primer párrafo.'),
        ('I', '¿Qué quiere decir que la hora es «una inversión»?', ['Que da beneficios después, aunque hoy parezca tiempo perdido.',
                                                                    'Que cuesta dinero al colegio.', 'Que se pierde.', 'Que es obligatoria para todos los estudiantes y docentes del colegio.'],
         'Una inversión es algo que se da hoy para ganar después.', 'Compara con la objeción «hora perdida».'),
        ('C', '¿Qué tipo de argumento usa en el tercer párrafo?', ['De causa y consecuencia.', 'De autoridad (cita a un experto).',
                                                                   'De ejemplo personal.', 'Ninguno.'],
         'Encadena causas y efectos: leer por gusto → leer más → mejor comprensión.', '¿Cómo se conectan las ideas?'),
        ('C', '¿Cómo podría responder alguien que no está de acuerdo?', ['Que sin guía algunos estudiantes no aprovecharían la hora.',
                                                                         'Que los cómics son de colores.', 'Que leer es bueno.',
                                                                         'Que el vocabulario es importante para entender las demás materias.'],
         'Esa objeción cuestiona directamente la propuesta.', 'Busca una opción que vaya en contra de la propuesta.'),
    ]),
    (2, 'Carta al alcalde', """
Señor alcalde:

Los estudiantes del colegio de la vereda San José caminamos cada día por una carretera sin andén para llegar a clase. Pasan motos y camiones a gran velocidad, y el año pasado dos compañeros resultaron heridos.

Le solicitamos construir un sendero peatonal de 800 metros entre la vereda y el colegio. Sabemos que el presupuesto es limitado, pero la seguridad de los niños debe ser una prioridad. Además, el sendero también serviría a los adultos que van al centro de salud.

Ofrecemos nuestra ayuda: la comunidad puede aportar mano de obra los fines de semana.

Atentamente,
Consejo estudiantil
""", [
        ('L', '¿Cuántos metros debe tener el sendero?', ['800.', '80.', '8.000.', '1.000.'],
         'La carta pide un sendero de 800 metros.', 'Lee el segundo párrafo.'),
        ('L', '¿Qué ofrece la comunidad?', ['Mano de obra los fines de semana.', 'Dinero que recogieron entre las familias.', 'Materiales de construcción.', 'Un terreno para el sendero.'],
         'El tercer párrafo lo dice.', 'Lee el tercer párrafo.'),
        ('I', '¿Para qué mencionan a los dos compañeros heridos?', ['Para mostrar que el peligro es real.', 'Para pedir una indemnización a la alcaldía.',
                                                                    'Para culpar al alcalde.', 'Para contar un chiste.'],
         'Un hecho concreto prueba el riesgo y refuerza la petición.', '¿Qué demuestra ese hecho?'),
        ('I', '¿Por qué dicen «Sabemos que el presupuesto es limitado»?', ['Para anticipar una posible objeción del alcalde.',
                                                                         'Para pedir menos.', 'Para rendirse antes de que el alcalde responda.', 'Para criticar al gobierno.'],
         'Reconocen la dificultad antes de que el alcalde la use para negarse.', '¿Qué respondería el alcalde?'),
        ('C', '¿Qué hace más convincente la carta?', ['Combina un hecho real, una petición clara y una oferta de ayuda.',
                                                      'Que es muy larga y repite la petición varias veces para que no se olvide.', 'Que usa insultos.', 'Que no dice qué quieren.'],
         'Datos, propuesta concreta y compromiso de la comunidad la hacen sólida.', 'Revisa lo que dice cada párrafo.'),
        ('C', '¿Qué argumento amplía el beneficio más allá de los estudiantes?', ['Que el sendero también serviría a los adultos que van al centro de salud.',
                                                                                  'Que pasan motos y camiones a gran velocidad.', 'Que la carretera no tiene andén.',
                                                                                  'Que el presupuesto del municipio es limitado este año y no alcanza para todo.'],
         'Mostrar que beneficia a más personas hace la obra más justificable.', 'Busca la palabra «Además».'),
    ]),
    (2, 'Debate: ¿uniformes sí o no?', """
**A favor del uniforme (Camila):** El uniforme evita que los estudiantes compitan por la ropa de marca. Todos nos vemos iguales y eso reduce las burlas. Además, en las mañanas se ahorra tiempo porque no hay que decidir qué ponerse.

**En contra del uniforme (Andrés):** La ropa es una forma de expresar quiénes somos. Obligar a todos a vestirse igual no elimina las diferencias económicas; solo las esconde. Y los uniformes son costosos para muchas familias, que además deben comprar ropa para el resto de la semana.

**Moderadora:** Ambos tienen razones. Quizás la pregunta no es solo «uniforme sí o no», sino cómo lograr que nadie se sienta excluido.
""", [
        ('L', '¿Qué ventaja práctica del uniforme menciona Camila?', ['Que en las mañanas se ahorra tiempo.', 'Que es más barato que la ropa común.',
                                                                    'Que es de colores.', 'Que es cómodo.'],
         'Camila dice que se ahorra tiempo al no decidir qué ponerse.', 'Lee la intervención de Camila.'),
        ('L', '¿Qué dice Andrés sobre el costo de los uniformes?', ['Que son costosos para muchas familias.', 'Que el colegio los regala.',
                                                                   'Que son más baratos que la ropa de diario.', 'No dice nada del costo.'],
         'Lo menciona al final de su intervención.', 'Lee la intervención de Andrés.'),
        ('I', '¿En qué punto se contradicen Camila y Andrés?', ['En si el uniforme reduce las diferencias entre estudiantes.',
                                                                'En el color del uniforme.', 'En la hora de entrada al colegio.',
                                                                'En que la ropa es importante para todos los jóvenes del colegio.'],
         'Camila dice que reduce las burlas; Andrés, que solo esconde las diferencias.', 'Compara lo que dicen sobre las diferencias.'),
        ('I', '¿Qué hace la moderadora?', ['Reformula el problema para buscar una solución común.', 'Le da la razón a Camila.',
                                           'Le da la razón a Andrés.', 'Termina el debate sin decir nada y deja la decisión al rector.'],
         'Propone pensar en cómo evitar que alguien se sienta excluido.', 'Lee la última intervención.'),
        ('C', '¿Cuál argumento de Andrés responde directamente al de Camila?', ['Que el uniforme no elimina las diferencias económicas, solo las esconde.',
                                                                                'Que la ropa es una forma de expresar quiénes somos ante los demás.', 'Que hay que comprar más ropa.',
                                                                                'Que el debate es largo.'],
         'Camila dice que el uniforme iguala; Andrés le responde que la igualdad es solo aparente.', 'Busca una respuesta a la idea de «vernos iguales».'),
        ('C', '¿Por qué el formato de debate es útil para este tema?', ['Porque muestra varios puntos de vista para que el lector decida.',
                                                                        'Porque da la respuesta correcta al final, después de que hablan todos.', 'Porque es un cuento.',
                                                                        'Porque solo opina una persona.'],
         'Presentar posiciones distintas ayuda a pensar críticamente.', '¿Cuántas posiciones hay?'),
    ]),
    (2, 'Reseña: un videojuego de construir ciudades', """
*Reseña de un videojuego imaginado, escrita para practicar la lectura crítica.*

«Ciudad Viva» es un videojuego en el que el jugador diseña una ciudad: traza calles, construye barrios, parques y hospitales, y decide cómo usar el agua y la energía.

Lo mejor del juego es que cada decisión tiene consecuencias. Si construyes muchas fábricas sin árboles, el aire se contamina y los habitantes se enferman. Si no hay transporte público, los trancones vuelven a la gente infeliz.

Su punto débil es que tarda en arrancar: las primeras horas son lentas y algunos jugadores pueden aburrirse. Aun así, lo recomiendo para mayores de diez años, porque enseña que gobernar una ciudad exige pensar en todos.
""", [
        ('L', '¿Qué hace el jugador en «Ciudad Viva»?', ['Diseña una ciudad.', 'Maneja un carro de carreras.', 'Pelea con monstruos.', 'Cultiva una finca.'],
         'El segundo párrafo lo explica.', 'Lee el segundo párrafo.'),
        ('L', '¿Para qué edad lo recomienda el autor?', ['Mayores de diez años.', 'Menores de cinco años.', 'Solo adultos.', 'Todas las edades.'],
         'Lo dice en el último párrafo.', 'Lee el último párrafo.'),
        ('I', '¿Qué valora más el autor del juego?', ['Que las decisiones tengan consecuencias.', 'Los gráficos llamativos y los colores vivos.', 'La música de fondo.', 'Que sea rápido.'],
         'Dice «Lo mejor del juego es que cada decisión tiene consecuencias».', 'Busca «Lo mejor».'),
        ('I', '¿Qué quiere decir «tarda en arrancar»?', ['Que el comienzo es lento.', 'Que el juego no prende.',
                                                          'Que se demora en descargarse.', 'Que hay carros lentos.'],
         'Las primeras horas son lentas.', 'Lee la oración siguiente.'),
        ('C', '¿Por qué la reseña es equilibrada?', ['Porque señala tanto virtudes como defectos.', 'Porque solo habla bien del juego y de sus creadores.',
                                                     'Porque solo critica.', 'Porque no da opinión.'],
         'Menciona lo mejor y el punto débil antes de recomendar.', 'Busca lo positivo y lo negativo.'),
        ('C', '¿Qué argumento usa el autor para recomendar el juego?', ['Que enseña que gobernar exige pensar en todos.',
                                                                        'Que es barato y fácil de conseguir en cualquier tienda.', 'Que es corto.', 'Que es famoso.'],
         'Justifica la recomendación con lo que el juego enseña.', 'Lee después de «porque».'),
    ]),
]
