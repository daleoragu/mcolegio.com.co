"""Lectura de 1.° y 2.° (e12): 15 textos propios, 6 preguntas cada uno (L, L, I, I, C, C).
Tipo de texto: 0 = narrativo, 1 = informativo, 2 = de la vida diaria. La primera opción es la correcta."""

TEXTOS = [
    # ---------------------------------------------------------------- Textos narrativos
    (0, 'La tortuga Lola', """
Lola era una tortuga que vivía cerca de un río en el Meta. Un día quiso subir a una piedra grande para ver el atardecer.

Se resbaló una vez. Se resbaló dos veces. Un sapo le dijo: «Mejor ve por el lado de las raíces».

Lola subió despacio por las raíces y llegó arriba. Desde allí vio el cielo naranja y sonrió.
""", [
        ('L', '¿Dónde vivía Lola?', ['Cerca de un río.', 'En una montaña nevada.', 'Dentro de una casa.', 'En el mar.'],
         'El texto dice que Lola «vivía cerca de un río en el Meta».', 'Lee la primera oración del cuento.'),
        ('L', '¿Quién ayudó a Lola?', ['Un sapo.', 'Un pájaro.', 'Otra tortuga.', 'Un pez.'],
         'El sapo le dijo que subiera por el lado de las raíces.', 'Busca quién le habla a Lola en el cuento.'),
        ('I', '¿Cómo se sintió Lola al final?', ['Contenta.', 'Asustada.', 'Aburrida.', 'Enojada.'],
         'Lola sonrió al ver el cielo naranja: eso muestra que estaba contenta.', '¿Qué hizo Lola cuando llegó arriba?'),
        ('I', '¿Por qué Lola se resbalaba al principio?', ['Porque subía por el lado difícil de la piedra.',
                                                          'Porque estaba dormida.', 'Porque llovía mucho.', 'Porque el sapo la empujó desde arriba de la piedra.'],
         'Cuando cambió de camino y subió por las raíces, pudo llegar: el primer lado era el difícil.',
         '¿Qué cambió Lola para poder subir?'),
        ('C', '¿Qué nos enseña el cuento?', ['Que es bueno escuchar un consejo y volver a intentarlo.',
                                             'Que las tortugas no deben salir de su casa cuando está oscuro.', 'Que las piedras son peligrosas.',
                                             'Que el atardecer es feo.'],
         'Lola no se rindió y siguió el consejo del sapo: así logró subir.', 'Piensa en lo que hizo Lola después de resbalarse.'),
        ('C', '¿Este cuento es real o inventado?', ['Inventado, porque los animales hablan.', 'Real, porque pasó en el Meta.',
                                                    'Real, porque las tortugas suben piedras.', 'Inventado, porque no hay ríos.'],
         'En el cuento un sapo habla: eso pasa en los cuentos inventados.', '¿Los sapos de verdad hablan?'),
    ]),
    (0, 'El cometa de Samuel', """
Samuel hizo un cometa con papel azul, palitos y una cuerda larga. Su abuela le ayudó a pegar la cola.

En agosto fueron al parque. Había mucho viento. El cometa subió alto, más alto que los árboles.

De pronto, la cuerda se enredó en una rama. Samuel no lloró: tiró con cuidado y el cometa volvió a volar.
""", [
        ('L', '¿De qué color era el cometa?', ['Azul.', 'Rojo.', 'Verde.', 'Amarillo.'],
         'El texto dice que Samuel usó «papel azul».', 'Lee la primera oración.'),
        ('L', '¿Quién ayudó a Samuel a pegar la cola?', ['Su abuela.', 'Su papá.', 'Su maestra.', 'Su hermano.'],
         'El texto dice: «Su abuela le ayudó a pegar la cola».', 'Busca la palabra «ayudó».'),
        ('I', '¿Por qué el cometa pudo subir alto?', ['Porque había mucho viento.', 'Porque era de noche.',
                                                      'Porque la cuerda era corta.', 'Porque estaba lloviendo.'],
         'El texto dice que había mucho viento y por eso el cometa subió.', '¿Qué había en el parque ese día?'),
        ('I', '¿Cómo era Samuel cuando la cuerda se enredó?', ['Tranquilo y paciente.', 'Muy bravo.', 'Muy triste.', 'Distraído y con prisa.'],
         'No lloró y tiró con cuidado: eso muestra calma y paciencia.', '¿Qué hizo Samuel cuando se enredó la cuerda?'),
        ('C', '¿Qué hizo bien Samuel?', ['Resolver el problema con cuidado.', 'Llorar en el parque.',
                                         'Dejar el cometa enredado en el árbol.', 'Hacer el cometa solo sin ayuda.'],
         'Samuel tiró con cuidado y el cometa volvió a volar: resolvió el problema.', 'Lee la última parte del cuento.'),
        ('C', '¿Para qué se escribió este texto?', ['Para contar una historia.', 'Para dar una receta.',
                                                    'Para vender cometas en el parque.', 'Para avisar una reunión.'],
         'El texto tiene personajes y cosas que pasan: es un cuento que cuenta una historia.', '¿Tiene personajes y sucesos?'),
    ]),
    (0, 'La semilla de Ana', """
Ana encontró una semilla en el patio de su casa en Boyacá. La sembró en una lata con tierra.

Cada mañana le echaba un poco de agua. Pasaron muchos días y no salía nada. Ana pensó que la semilla estaba dormida.

Una mañana vio una hojita verde. «¡Despertaste!», gritó Ana, y corrió a contarle a su mamá.
""", [
        ('L', '¿Dónde sembró Ana la semilla?', ['En una lata con tierra.', 'En el río.', 'En una caja vacía de cartón.', 'En la calle.'],
         'El texto dice: «La sembró en una lata con tierra».', 'Lee la segunda oración.'),
        ('L', '¿Qué hacía Ana cada mañana?', ['Le echaba agua a la semilla.', 'Iba al río.', 'Pintaba la lata de muchos colores.', 'Barría el patio.'],
         'El texto dice: «Cada mañana le echaba un poco de agua».', 'Busca las palabras «cada mañana».'),
        ('I', '¿Qué quiere decir que la semilla «despertó»?', ['Que empezó a crecer.', 'Que abrió los ojos.',
                                                              'Que se cayó de la lata.', 'Que se volvió roja.'],
         'Las semillas no duermen: Ana dice «despertaste» porque por fin salió una hojita.', '¿Qué vio Ana esa mañana?'),
        ('I', '¿Cómo se sintió Ana al ver la hojita?', ['Feliz.', 'Triste.', 'Con miedo.', 'Con sueño.'],
         'Gritó y corrió a contarle a su mamá: estaba feliz.', '¿Qué hizo Ana después de ver la hojita?'),
        ('C', '¿Qué aprendemos con este cuento?', ['Que las plantas necesitan tiempo y cuidado.',
                                                   'Que las semillas no sirven.', 'Que hay que sembrar en la calle.',
                                                   'Que no hay que echar agua a las plantas pequeñas.'],
         'Ana cuidó la semilla muchos días y al final creció.', 'Piensa en todo lo que hizo Ana antes de ver la hojita.'),
        ('C', '¿Qué otro título le queda bien al cuento?', ['La hojita que salió.', 'El río de Boyacá.',
                                                            'La mamá de Ana en el patio.', 'La lata vacía.'],
         'El cuento trata de la semilla que, con cuidado, saca una hojita.', '¿De qué trata casi todo el cuento?'),
    ]),
    (0, 'El perro que no quería bañarse', """
Toby es el perro de la familia Rentería, en Quibdó. A Toby le gusta correr en el barro, pero no le gusta bañarse.

Cuando ve el balde con agua, se esconde debajo de la cama. Un día, Jacobo puso música y le dio un hueso mientras lo bañaba.

Desde entonces, cuando suena esa canción, Toby mueve la cola y va solito al balde.
""", [
        ('L', '¿Qué le gusta hacer a Toby?', ['Correr en el barro.', 'Dormir en el balde.', 'Nadar en el mar.', 'Comer flores.'],
         'El texto dice: «A Toby le gusta correr en el barro».', 'Lee el primer párrafo.'),
        ('L', '¿Dónde se escondía Toby?', ['Debajo de la cama.', 'En el patio.', 'En el carro.', 'Detrás de la puerta.'],
         'El texto dice que «se esconde debajo de la cama».', 'Busca la palabra «esconde».'),
        ('I', '¿Por qué ahora Toby va solito al balde?', ['Porque une la canción con algo que le gusta.',
                                                          'Porque está muy sucio y huele mal después de jugar.', 'Porque le dan miedo.', 'Porque Jacobo lo regaña.'],
         'Jacobo le daba un hueso con música; ahora la canción le recuerda algo bueno.', '¿Qué le dio Jacobo mientras lo bañaba?'),
        ('I', '¿Cómo se siente Toby cuando suena la canción?', ['Contento.', 'Asustado.', 'Enfermo.', 'Bravo.'],
         'Mueve la cola: así muestran los perros que están contentos.', '¿Qué hace Toby con la cola?'),
        ('C', '¿Qué fue lo más inteligente que hizo Jacobo?', ['Hacer que el baño fuera agradable para Toby.',
                                                              'Esconder el balde.', 'Dejar a Toby sucio.', 'Regañar a Toby para que se quedara quieto.'],
         'Con música y un hueso, el baño se volvió algo agradable.', '¿Qué cambió Jacobo a la hora del baño?'),
        ('C', '¿Quién podría usar la idea de Jacobo?', ['Alguien a quien su mascota no le gusta bañarse.',
                                                        'Alguien que quiere aprender a nadar en una piscina.', 'Alguien que vende balones.',
                                                        'Alguien que quiere dormir temprano.'],
         'La idea sirve para que una mascota acepte el baño.', '¿Qué problema resolvió Jacobo?'),
    ]),
    (0, 'La luna y el gallo', """
Hace mucho tiempo, en un pueblo del Huila, la luna se quedaba en el cielo toda la noche y no quería irse.

El gallo le dijo: «Si no te vas, el sol no puede salir y las flores no se abren». La luna pensó en las flores y se fue a descansar.

Por eso, dicen los abuelos, el gallo canta cada mañana: para recordarle a la luna que es hora de irse.
""", [
        ('L', '¿Quién habló con la luna?', ['El gallo.', 'El sol.', 'Una flor.', 'Un abuelo.'],
         'El texto dice: «El gallo le dijo...».', 'Busca quién le dice algo a la luna.'),
        ('L', '¿Por qué canta el gallo cada mañana, según los abuelos?', ['Para recordarle a la luna que se vaya.',
                                                                          'Porque tiene hambre.', 'Para despertar a las flores del jardín del pueblo.',
                                                                          'Porque está triste.'],
         'El último párrafo lo dice: canta para recordarle a la luna que es hora de irse.', 'Lee el último párrafo.'),
        ('I', '¿Por qué la luna decidió irse?', ['Porque pensó en las flores.', 'Porque tenía sueño.',
                                                  'Porque el gallo vecino la asustó.', 'Porque llovió.'],
         'La luna «pensó en las flores y se fue»: quería que se abrieran.', 'Lee lo que pasó después de que habló el gallo.'),
        ('I', '¿Qué clase de historia es esta?', ['Una historia que explica por qué pasa algo.', 'Una receta.',
                                                  'Una noticia de hoy sobre el clima del pueblo.', 'Una carta.'],
         'Explica por qué el gallo canta en la mañana: es una leyenda.', 'Mira la palabra «Por eso» del final.'),
        ('C', '¿Quiénes cuentan esta historia?', ['Los abuelos del pueblo.', 'El gallo.', 'Los científicos de la ciudad.', 'Las flores.'],
         'El texto dice «dicen los abuelos»: es una historia que pasa de boca en boca.', 'Busca «dicen».'),
        ('C', '¿La explicación del canto del gallo es científica?', ['No, es una historia de la tradición.',
                                                                     'Sí, la estudiaron en un laboratorio.',
                                                                     'Sí, porque la luna habla.', 'No, porque los gallos no existen.'],
         'Es una historia que cuentan los abuelos; en ella la luna y el gallo hablan.', '¿La luna de verdad habla?'),
    ]),
    # ---------------------------------------------------------------- Textos informativos
    (1, 'Las abejas', """
Las abejas son insectos que viven en grupo, en una colmena. Tienen seis patas y dos pares de alas.

Las abejas visitan las flores para tomar el néctar. Con el néctar hacen la miel.

Cuando pasan de flor en flor, llevan polen en el cuerpo. Así ayudan a que nazcan frutos como la mora y el café.
""", [
        ('L', '¿Dónde viven las abejas?', ['En una colmena.', 'En el agua.', 'En una cueva.', 'Debajo de la tierra.'],
         'El texto dice que viven «en una colmena».', 'Lee la primera oración.'),
        ('L', '¿Cuántas patas tienen las abejas?', ['Seis.', 'Cuatro.', 'Ocho.', 'Dos.'],
         'El texto dice: «Tienen seis patas».', 'Busca la palabra «patas».'),
        ('I', '¿Qué pasaría si no hubiera abejas?', ['Habría menos frutos.', 'Habría más miel.',
                                                     'Las flores serían más grandes.', 'Llovería más.'],
         'Las abejas llevan el polen que ayuda a que nazcan frutos: sin ellas habría menos.', 'Lee el último párrafo.'),
        ('I', '¿De dónde sale la miel?', ['Del néctar de las flores.', 'De las hojas.', 'De la lluvia.', 'De la tierra mojada del jardín.'],
         'El texto dice: «Con el néctar hacen la miel».', '¿Qué toman las abejas de las flores?'),
        ('C', '¿Para qué se escribió este texto?', ['Para enseñar cómo son las abejas.', 'Para contar un cuento.',
                                                    'Para vender miel en el mercado del pueblo.', 'Para invitar a una fiesta.'],
         'Da datos de las abejas: dónde viven, cómo son y qué hacen.', '¿Hay personajes o hay datos?'),
        ('C', '¿Por qué es importante cuidar a las abejas?', ['Porque ayudan a que haya frutos.', 'Porque pican.',
                                                              'Porque son grandes.', 'Porque viven solas en los árboles.'],
         'Según el texto, ayudan a que nazcan frutos como la mora y el café.', 'Piensa en lo que hacen las abejas con el polen.'),
    ]),
    (1, 'El río Magdalena', """
El río Magdalena es el río más importante de Colombia. Nace en el Huila, en el Macizo Colombiano, y llega al mar Caribe.

Por el río viajan barcos que llevan personas y cosas. En sus aguas viven peces como el bagre.

Muchos pueblos están a la orilla del río. Allí las familias pescan y siembran.
""", [
        ('L', '¿Dónde nace el río Magdalena?', ['En el Huila.', 'En el mar Caribe.', 'En Bogotá.', 'En el Amazonas.'],
         'El texto dice que «nace en el Huila, en el Macizo Colombiano».', 'Busca la palabra «nace».'),
        ('L', '¿Qué pez vive en el río?', ['El bagre.', 'El tiburón.', 'La ballena.', 'El delfín rosado.'],
         'El texto nombra al bagre.', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué el río es importante para los pueblos de la orilla?', ['Porque allí pescan y siembran.',
                                                                               'Porque allí duermen.', 'Porque no tiene agua.',
                                                                               'Porque está lejos de todos los pueblos.'],
         'El texto dice que las familias de la orilla pescan y siembran.', 'Lee el último párrafo.'),
        ('I', '¿Hacia dónde corre el río?', ['Hacia el mar Caribe.', 'Hacia las montañas del Huila.', 'Hacia el cielo.', 'Hacia Boyacá.'],
         'Nace en el Huila y llega al mar Caribe: corre hacia el mar.', '¿A dónde llega el río?'),
        ('C', '¿En qué libro podría estar este texto?', ['En un libro sobre Colombia.', 'En un libro de cuentos de hadas.',
                                                         'En un recetario.', 'En un libro de chistes.'],
         'Da datos reales de un río de Colombia.', '¿El texto cuenta algo real o inventado?'),
        ('C', '¿Qué es lo más importante que dice el texto?', ['Que el Magdalena es el río más importante de Colombia.',
                                                               'Que los barcos son grandes.', 'Que el bagre es rico.',
                                                               'Que en el Huila hace mucho frío todo el año, de día y de noche.'],
         'La primera oración presenta la idea central; lo demás la explica.', 'Lee la primera oración.'),
    ]),
    (1, 'Los dientes', """
Los niños tienen 20 dientes de leche. Más o menos a los seis años, se empiezan a caer y salen los dientes permanentes.

Los dientes sirven para morder y masticar los alimentos.

Para cuidarlos, hay que cepillarlos tres veces al día y comer menos dulces.
""", [
        ('L', '¿Cuántos dientes de leche tienen los niños?', ['20.', '10.', '32.', '6.'],
         'El texto dice: «Los niños tienen 20 dientes de leche».', 'Lee la primera oración.'),
        ('L', '¿Cuántas veces al día hay que cepillarse?', ['Tres.', 'Una.', 'Dos.', 'Cinco.'],
         'El texto dice: «tres veces al día».', 'Lee el último párrafo.'),
        ('I', '¿Qué dientes tendrá un niño de diez años?', ['Algunos permanentes.', 'Solo de leche.', 'Ninguno.', 'Solo muelas de leche.'],
         'Los dientes de leche se empiezan a caer a los seis años y salen los permanentes.', '¿Qué pasa a los seis años?'),
        ('I', '¿Por qué hay que comer menos dulces?', ['Para cuidar los dientes.', 'Para crecer más alto y más fuerte.',
                                                       'Para correr rápido.', 'Para dormir más.'],
         'El texto lo pone como una forma de cuidar los dientes.', '¿En qué parte del texto se habla de los dulces?'),
        ('C', '¿Qué consejo del texto es más útil?', ['Cepillarse tres veces al día.', 'Morder lápices.',
                                                      'Dormir con dulces en la boca.', 'No ir al colegio.'],
         'Es el consejo que el texto da para cuidar los dientes.', 'Busca qué dice el texto que hay que hacer.'),
        ('C', '¿A quién le sirve más este texto?', ['A los niños que están aprendiendo a cuidarse.', 'A los pilotos que vuelan aviones por todo el país.',
                                                    'A los pescadores.', 'A los peces.'],
         'Habla de los dientes de los niños y de cómo cuidarlos.', '¿De quiénes habla el texto?'),
    ]),
    (1, 'El colibrí', """
El colibrí es un ave muy pequeña. Mueve las alas tan rápido que parece que zumba.

Puede volar hacia adelante, hacia atrás y quedarse quieto en el aire.

Se alimenta del néctar de las flores. En Colombia hay más de 160 clases de colibríes.
""", [
        ('L', '¿Cómo es el colibrí?', ['Muy pequeño.', 'Muy grande.', 'Sin alas.', 'Muy lento.'],
         'El texto dice: «El colibrí es un ave muy pequeña».', 'Lee la primera oración.'),
        ('L', '¿De qué se alimenta el colibrí?', ['Del néctar de las flores.', 'De peces.', 'De semillas de maíz molido.', 'De hojas secas.'],
         'El texto dice: «Se alimenta del néctar de las flores».', 'Busca la palabra «alimenta».'),
        ('I', '¿Por qué parece que el colibrí zumba?', ['Porque mueve las alas muy rápido.', 'Porque canta fuerte.',
                                                        'Porque es pequeño.', 'Porque vuela de noche entre las flores.'],
         'El texto relaciona el zumbido con el movimiento rápido de las alas.', 'Lee la segunda oración.'),
        ('I', '¿Qué puede hacer el colibrí que otras aves no hacen?', ['Volar hacia atrás.', 'Comer.', 'Tener plumas de colores.', 'Poner huevos.'],
         'El texto destaca que puede volar hacia atrás y quedarse quieto en el aire.', 'Lee el segundo párrafo.'),
        ('C', '¿El texto da datos o cuenta una historia?', ['Da datos sobre el colibrí.', 'Cuenta una historia de un colibrí.',
                                                           'Da una receta.', 'Hace una invitación.'],
         'No hay personajes ni aventuras: hay información.', '¿Hay personajes que hacen cosas?'),
        ('C', '¿Qué dato muestra que Colombia es especial para los colibríes?', ['Que hay más de 160 clases.',
                                                                                  'Que comen néctar.', 'Que son pequeños.',
                                                                                  'Que vuelan muy rápido y muy alto.'],
         'Tener más de 160 clases es un dato que hace especial al país.', 'Lee la última oración.'),
    ]),
    (1, '¿Qué es la lluvia?', """
El sol calienta el agua de los ríos y del mar. Esa agua sube al cielo como vapor.

Arriba hace frío y el vapor forma nubes. Cuando las nubes tienen mucha agua, cae la lluvia.

La lluvia llena los ríos y riega las plantas. Luego el sol vuelve a calentar el agua.
""", [
        ('L', '¿Qué calienta el agua de los ríos?', ['El sol.', 'La luna.', 'El viento.', 'Las nubes.'],
         'El texto dice: «El sol calienta el agua».', 'Lee la primera oración.'),
        ('L', '¿Qué forma el vapor cuando sube?', ['Nubes.', 'Piedras.', 'Ríos.', 'Árboles.'],
         'El texto dice que el vapor forma nubes.', 'Lee el segundo párrafo.'),
        ('I', '¿Cuándo cae la lluvia?', ['Cuando las nubes tienen mucha agua.', 'Cuando hace sol.', 'Cuando es de noche.',
                                         'Cuando el río se seca por el calor del sol.'],
         'El texto dice que cae «cuando las nubes tienen mucha agua».', 'Busca la palabra «cuando».'),
        ('I', '¿Por qué el texto dice que el sol «vuelve» a calentar el agua?', ['Porque todo empieza otra vez.',
                                                                                  'Porque el sol se fue de viaje.',
                                                                                  'Porque se acabó el agua.', 'Porque es de noche.'],
         'El agua sube, forma nubes, cae y vuelve a subir: es un ciclo que se repite.', 'Compara el final con el principio.'),
        ('C', '¿Para qué sirve este texto?', ['Para explicar cómo se forma la lluvia.', 'Para contar un chiste.',
                                              'Para vender paraguas a los niños del colegio.', 'Para invitar a nadar.'],
         'Explica paso a paso cómo se forma la lluvia.', 'Mira el título.'),
        ('C', '¿Qué oración muestra que la lluvia es útil?', ['«La lluvia llena los ríos y riega las plantas».',
                                                             '«Arriba hace frío».', '«Esa agua sube al cielo».',
                                                             '«El sol calienta el agua del mar y de los ríos».'],
         'Esa oración dice para qué sirve la lluvia.', 'Busca para qué sirve la lluvia.'),
    ]),
    # ---------------------------------------------------------------- Textos de la vida diaria
    (2, 'Invitación', """
**¡Estás invitado!**

Cumpleaños de **Mariana**: cumple 7 años.

Día: sábado 14 de marzo
Hora: 3 de la tarde
Lugar: salón comunal del barrio La Esperanza

Trae tu disfraz favorito. ¡Habrá juegos y torta!
""", [
        ('L', '¿Cuántos años cumple Mariana?', ['7.', '14.', '3.', '10.'],
         'La invitación dice: «cumple 7 años».', 'Busca el número junto a «cumple».'),
        ('L', '¿A qué hora es la fiesta?', ['A las 3 de la tarde.', 'A las 7 de la noche.', 'A las 14 horas.', 'A mediodía.'],
         'Dice: «Hora: 3 de la tarde».', 'Busca la palabra «Hora».'),
        ('I', '¿Cómo será la fiesta?', ['De disfraces.', 'En la playa.', 'En el colegio.', 'Sin juegos.'],
         'Pide traer el disfraz favorito.', 'Lee lo que hay que llevar.'),
        ('I', '¿Qué día de la semana es la fiesta?', ['Sábado.', 'Domingo.', 'Lunes.', 'Viernes.'],
         'Dice: «sábado 14 de marzo».', 'Busca la palabra «Día».'),
        ('C', '¿Para qué sirve este texto?', ['Para invitar a una fiesta.', 'Para contar un cuento.',
                                              'Para explicar cómo se forma la lluvia.', 'Para dar una receta.'],
         'Tiene el día, la hora y el lugar de una fiesta: es una invitación.', 'Mira la primera línea.'),
        ('C', '¿Qué dato falta en la invitación?', ['Un teléfono para confirmar.', 'La hora.', 'El lugar donde será la fiesta.', 'El día.'],
         'La invitación tiene día, hora y lugar, pero no dice cómo avisar si vas.', 'Revisa qué datos sí están.'),
    ]),
    (2, 'Receta: jugo de mango', """
**Ingredientes**
- 2 mangos maduros
- 2 vasos de agua
- 1 cucharada de azúcar

**Pasos**
1. Con ayuda de un adulto, pela los mangos y saca la pulpa.
2. Pon la pulpa, el agua y el azúcar en la licuadora.
3. Licúa y sirve frío.
""", [
        ('L', '¿Cuántos mangos se necesitan?', ['2.', '1.', '3.', '4.'],
         'En los ingredientes dice «2 mangos maduros».', 'Lee la lista de ingredientes.'),
        ('L', '¿Qué se hace primero?', ['Pelar los mangos.', 'Licuar.', 'Servir el jugo.', 'Poner el azúcar al final.'],
         'El paso 1 es pelar los mangos y sacar la pulpa.', 'Lee el paso 1.'),
        ('I', '¿Por qué hay que pedir ayuda a un adulto?', ['Porque se usa cuchillo y licuadora.', 'Porque el mango es pesado y se puede caer.',
                                                            'Porque el agua es fría.', 'Porque es de noche.'],
         'Pelar con cuchillo y usar la licuadora puede ser peligroso para un niño.', '¿Qué cosas se usan en la receta?'),
        ('I', '¿Qué pasaría si no se pone azúcar?', ['El jugo sería menos dulce.', 'El jugo sería azul.',
                                                     'No habría jugo.', 'El jugo saldría caliente y espeso.'],
         'El azúcar endulza; sin ella el jugo queda menos dulce.', '¿Para qué sirve el azúcar?'),
        ('C', '¿Por qué los pasos tienen números?', ['Para seguirlos en orden.', 'Para que se vea bonito.',
                                                     'Para contar cuántos mangos se usan.', 'Para saber la hora.'],
         'Los números muestran el orden en que se hace la receta.', '¿Importa el orden de los pasos?'),
        ('C', '¿Qué clase de texto es?', ['Una receta.', 'Un cuento.', 'Una carta.', 'Un poema.'],
         'Tiene ingredientes y pasos: es una receta.', 'Mira cómo está organizado.'),
    ]),
    (2, 'Aviso de la biblioteca', """
**BIBLIOTECA DEL COLEGIO**

Horario: lunes a viernes, de 7 de la mañana a 12 del día.

Puedes llevar un libro a casa por 8 días.

Recuerda:
- Habla en voz baja.
- Cuida los libros: no los rayes.
- Devuélvelos a tiempo para que otros también lean.
""", [
        ('L', '¿Por cuántos días puedes llevar un libro?', ['8.', '5.', '12.', '7.'],
         'El aviso dice: «por 8 días».', 'Busca el número de días.'),
        ('L', '¿Hasta qué hora abre la biblioteca?', ['Hasta las 12 del día.', 'Hasta las 7.', 'Hasta las 8.', 'Hasta la noche, todos los días.'],
         'Dice: «de 7 de la mañana a 12 del día».', 'Lee el horario.'),
        ('I', '¿La biblioteca abre el domingo?', ['No.', 'Sí, todo el día.', 'Sí, en la mañana.', 'Solo en la noche.'],
         'El horario es de lunes a viernes: el domingo no abre.', '¿Qué días aparecen en el horario?'),
        ('I', '¿Por qué hay que hablar en voz baja?', ['Para no molestar a los que leen.', 'Porque está prohibido hablar.',
                                                       'Porque los libros duermen en las repisas.', 'Para no gastar la voz.'],
         'En una biblioteca otras personas leen y necesitan silencio.', '¿Qué hacen las personas en una biblioteca?'),
        ('C', '¿Por qué es justo devolver los libros a tiempo?', ['Porque otros también quieren leerlos.',
                                                                 'Porque los libros se dañan.', 'Porque así la biblioteca cierra más temprano.',
                                                                 'Porque el libro es feo.'],
         'El aviso lo dice: «para que otros también lean».', 'Lee la última recomendación.'),
        ('C', '¿Dónde pondrías este aviso?', ['En la puerta de la biblioteca.', 'En la cocina.', 'En el bus.', 'En la cancha de fútbol del barrio.'],
         'Da el horario y las normas de la biblioteca: va donde la gente entra a ella.', '¿De qué lugar habla el aviso?'),
    ]),
    (2, 'Nota para mamá', """
Mamá:

Fui a la casa de la tía Rosa a hacer la tarea de ciencias con mi prima Luisa.

Llevé el cuaderno y el lápiz. Vuelvo antes de las 6. La tía me trae en la moto.

Te quiero,
Daniel
""", [
        ('L', '¿Quién escribió la nota?', ['Daniel.', 'La mamá.', 'La tía Rosa.', 'Luisa.'],
         'La nota está firmada por Daniel.', 'Mira el final de la nota.'),
        ('L', '¿Qué tarea van a hacer?', ['De ciencias.', 'De matemáticas.', 'De inglés.', 'De música.'],
         'Dice: «la tarea de ciencias».', 'Busca la palabra «tarea».'),
        ('I', '¿Por qué Daniel dejó la nota?', ['Para que su mamá no se preocupe.', 'Para pedir dinero.',
                                                'Para invitar a su mamá a una fiesta.', 'Para contar un cuento.'],
         'Avisa dónde está y a qué hora vuelve, para que su mamá sepa.', '¿Qué le cuenta a su mamá?'),
        ('I', '¿Quién es Luisa?', ['La prima de Daniel.', 'La mamá de Daniel.', 'La profesora.', 'La tía que tiene moto.'],
         'Dice «mi prima Luisa».', 'Lee la primera oración.'),
        ('C', '¿Qué dato de la nota es más importante para la mamá?', ['A qué hora vuelve y dónde está.',
                                                                       'Que llevó el lápiz.', 'Que la tía tiene una moto roja nueva.',
                                                                       'Que la tarea es de ciencias.'],
         'Saber dónde está y cuándo vuelve tranquiliza a la mamá.', 'Piensa qué querría saber una mamá.'),
        ('C', '¿Daniel hizo bien en dejar la nota?', ['Sí, porque avisó a dónde iba.', 'No, porque gastó papel.',
                                                      'No, porque debía quedarse.', 'Sí, porque así no hace la tarea.'],
         'Avisar a dónde vamos es una forma responsable de cuidarnos.', '¿Qué pasaría si no la dejara?'),
    ]),
    (2, 'Cartel: cuidemos el agua', """
**¡CUIDEMOS EL AGUA!**

- Cierra la llave mientras te cepillas.
- Báñate en menos de 5 minutos.
- Usa el agua de lavar para el sanitario.

**Cada gota cuenta.**
""", [
        ('L', '¿Qué hay que hacer mientras te cepillas?', ['Cerrar la llave.', 'Abrir la ducha más fuerte.', 'Cantar.', 'Lavar la ropa.'],
         'El cartel dice: «Cierra la llave mientras te cepillas».', 'Lee el primer consejo.'),
        ('L', '¿En cuántos minutos hay que bañarse?', ['En menos de 5.', 'En 10.', 'En 20.', 'En más de una hora.'],
         'Dice: «en menos de 5 minutos».', 'Busca el número.'),
        ('I', '¿Qué quiere decir «Cada gota cuenta»?', ['Que hasta un poco de agua es importante.', 'Que hay que contar las gotas todos los días.',
                                                        'Que el agua es un número.', 'Que llueve poco.'],
         'La frase invita a no desperdiciar ni un poco de agua.', '¿De qué trata todo el cartel?'),
        ('I', '¿Para qué se usa el agua de lavar?', ['Para el sanitario.', 'Para tomar en las tardes.', 'Para cocinar.', 'Para el perro.'],
         'Dice: «Usa el agua de lavar para el sanitario».', 'Lee el tercer consejo.'),
        ('C', '¿Para qué se hizo el cartel?', ['Para que la gente ahorre agua.', 'Para vender agua.',
                                               'Para contar un cuento sobre una gota de agua.', 'Para invitar a un paseo.'],
         'Todos los consejos son para no gastar agua.', 'Lee el título.'),
        ('C', '¿Qué otro consejo podría ir en el cartel?', ['Arreglar las llaves que gotean.', 'Dejar la manguera abierta.',
                                                            'Bañarse dos veces seguidas en el día.', 'Lavar el carro todos los días.'],
         'Arreglar una llave que gotea también ahorra agua.', '¿Cuál de las opciones ahorra agua?'),
    ]),
]
