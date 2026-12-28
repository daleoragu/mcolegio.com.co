"""Lectura de 3.° (e3): 15 textos propios, 6 preguntas cada uno (L, L, I, I, C, C).
Tipo de texto: 0 = narrativo, 1 = informativo, 2 = de la vida diaria. La primera opción es la correcta."""

TEXTOS = [
    # ---------------------------------------------------------------- Textos narrativos
    (0, 'El tambor de Yesid', """
En un pueblo cerca de Tumaco, Yesid quería tocar el tambor en la fiesta del colegio. Su tío le prestó uno viejo, con el cuero un poco roto.

Yesid practicaba todas las tardes después de hacer las tareas. Al principio, el tambor sonaba «plof, plof». Su tío le enseñó a templar el cuero y a golpear con la palma abierta.

El día de la fiesta, Yesid tocó junto a otros niños. El sonido llenó el patio y todos bailaron. Al terminar, su tío le dijo: «Ahora el tambor es tuyo».
""", [
        ('L', '¿Quién le prestó el tambor a Yesid?', ['Su tío.', 'Su profesora.', 'Un vecino.', 'Su abuelo.'],
         'El texto dice: «Su tío le prestó uno viejo».', 'Lee el primer párrafo.'),
        ('L', '¿Cuándo practicaba Yesid?', ['Todas las tardes, después de las tareas.', 'Los domingos en la mañana.',
                                             'Solo el día de la fiesta.', 'En las noches, antes de irse a dormir.'],
         'El texto dice que practicaba «todas las tardes después de hacer las tareas».', 'Busca la palabra «practicaba».'),
        ('I', '¿Por qué al principio el tambor sonaba «plof, plof»?', ['Porque Yesid todavía no sabía tocarlo bien.',
                                                                       'Porque estaba lloviendo mucho ese día en el pueblo.', 'Porque era un tambor nuevo.',
                                                                       'Porque el tío lo tocaba.'],
         'Después de aprender a templar el cuero y a golpear con la palma, sonó mejor: antes le faltaba aprender.',
         '¿Qué le enseñó el tío?'),
        ('I', '¿Por qué el tío le regala el tambor al final?', ['Porque vio que Yesid se esforzó y aprendió.',
                                                                'Porque el tambor estaba dañado y ya no sonaba.', 'Porque ya no le gustaba la música.',
                                                                'Porque Yesid se lo pidió llorando.'],
         'Yesid practicó mucho y tocó bien en la fiesta: el regalo reconoce su esfuerzo.', 'Piensa en lo que hizo Yesid antes de la fiesta.'),
        ('C', '¿Qué valor muestra Yesid en el cuento?', ['La constancia.', 'La pereza.', 'El egoísmo.', 'La impaciencia.'],
         'Practicó todas las tardes hasta lograrlo: eso es constancia.', '¿Se rindió Yesid cuando el tambor sonaba mal?'),
        ('C', '¿Qué parte del cuento muestra que la música une a las personas?', ['«El sonido llenó el patio y todos bailaron».',
                                                                                  '«Su tío le prestó un tambor viejo y roto».',
                                                                                  '«Practicaba todas las tardes».',
                                                                                  '«El tambor sonaba plof, plof».'],
         'En esa oración todos comparten la música y bailan juntos.', 'Busca un momento en que muchas personas hacen algo juntas.'),
    ]),
    (0, 'La ardilla que guardaba todo', """
Una ardilla del bosque guardaba semillas en muchos huecos: en los troncos, bajo las piedras y entre las raíces. Tenía tantos escondites que ya no recordaba dónde estaban.

Llegó el tiempo de lluvias y la ardilla tuvo hambre. Buscó y buscó, pero solo encontró tres semillas.

Un búho le aconsejó: «Guarda en pocos lugares y haz una marca en cada uno». La ardilla siguió el consejo. Meses después, de las semillas olvidadas nacieron arbolitos nuevos en el bosque.
""", [
        ('L', '¿Dónde guardaba la ardilla las semillas?', ['En troncos, bajo piedras y entre raíces.', 'En una caja de madera escondida en la casa.',
                                                            'En la casa del búho.', 'En el río.'],
         'El primer párrafo nombra esos escondites.', 'Lee el primer párrafo.'),
        ('L', '¿Cuántas semillas encontró la ardilla cuando tuvo hambre?', ['Tres.', 'Ninguna.', 'Diez.', 'Muchas.'],
         'El texto dice: «solo encontró tres semillas».', 'Lee el segundo párrafo.'),
        ('I', '¿Cuál era el problema de la ardilla?', ['Tenía demasiados escondites y los olvidaba.', 'No tenía semillas suficientes para el invierno.',
                                                       'El búho le robaba.', 'No le gustaban las semillas.'],
         'Guardaba en tantos lugares que no recordaba dónde estaban.', 'Busca por qué no encontraba sus semillas.'),
        ('I', '¿De dónde salieron los arbolitos nuevos?', ['De las semillas que la ardilla olvidó.', 'Del búho.',
                                                           'De las tres semillas que se comió el búho.', 'De la lluvia que cayó sola.'],
         'El texto dice que «de las semillas olvidadas nacieron arbolitos».', 'Lee la última oración.'),
        ('C', '¿Qué enseñanza deja el cuento?', ['Que conviene organizarse para no perder lo que tenemos.',
                                                 'Que no hay que guardar comida porque siempre habrá más.', 'Que los búhos son egoístas.',
                                                 'Que las lluvias son malas.'],
         'Con el consejo de organizarse, la ardilla dejó de perder sus semillas.', 'Piensa en el consejo del búho.'),
        ('C', '¿Por qué el final es sorprendente?', ['Porque el olvido de la ardilla terminó ayudando al bosque.',
                                                     'Porque la ardilla se va del bosque a buscar otro hogar.', 'Porque el búho se come las semillas.',
                                                     'Porque deja de llover.'],
         'Algo que parecía un error (olvidar semillas) hizo nacer árboles.', '¿Qué pasó con las semillas olvidadas?'),
    ]),
    (0, 'El paraguas amarillo', """
Valentina olvidó su paraguas amarillo en el bus. Al día siguiente, llovía fuerte en Manizales y ella tuvo que correr hasta el colegio.

En la puerta, un señor que vendía frutas le dijo: «¿Este paraguas es tuyo? Lo encontré en el bus y vi tu nombre escrito en el mango».

Valentina le dio las gracias. Esa tarde le contó a su mamá, y las dos decidieron marcar también las loncheras y los cuadernos.
""", [
        ('L', '¿Dónde olvidó Valentina el paraguas?', ['En el bus.', 'En el colegio.', 'En la tienda.', 'En la casa de una amiga.'],
         'El texto dice: «olvidó su paraguas amarillo en el bus».', 'Lee la primera oración.'),
        ('L', '¿Qué vendía el señor?', ['Frutas.', 'Paraguas.', 'Periódicos.', 'Helados.'],
         'El texto dice: «un señor que vendía frutas».', 'Busca la palabra «vendía».'),
        ('I', '¿Cómo supo el señor que el paraguas era de Valentina?', ['Porque tenía su nombre escrito.', 'Porque era amarillo como el de ella.',
                                                                        'Porque la vio en el bus.', 'Porque ella se lo dijo.'],
         'El señor vio el nombre de Valentina en el mango.', 'Lee lo que dice el señor.'),
        ('I', '¿Por qué decidieron marcar las loncheras y los cuadernos?', ['Para poder recuperarlos si se pierden.',
                                                                            'Para que se vean bonitos y de colores.', 'Porque la profesora lo pidió.',
                                                                            'Para venderlos.'],
         'Marcar el paraguas permitió recuperarlo; por eso marcan otras cosas.', '¿Qué ayudó a recuperar el paraguas?'),
        ('C', '¿Qué opinas del señor de las frutas?', ['Fue honesto al devolver lo que no era suyo.',
                                                       'Fue descuidado con las cosas de los demás.', 'Quería venderle el paraguas.', 'Fue grosero.'],
         'Encontró algo ajeno y lo devolvió a su dueña: actuó con honestidad.', '¿Qué hizo con el paraguas?'),
        ('C', '¿Qué aprendieron Valentina y su mamá?', ['Que marcar las cosas ayuda a no perderlas.',
                                                        'Que no hay que usar paraguas cuando llueve.', 'Que el bus es peligroso.',
                                                        'Que la lluvia es divertida.'],
         'Por eso decidieron marcar más cosas.', 'Lee el último párrafo.'),
    ]),
    (0, 'La carrera de canoas', """
Cada año, en un pueblo del río Atrato, se hace una carrera de canoas. Este año, Emilia y su hermano Tomás quisieron participar.

Al comienzo, cada uno remaba a su manera y la canoa daba vueltas. Los otros equipos los pasaban. Entonces Emilia dijo: «Contemos juntos: uno, dos; uno, dos».

Remando al mismo tiempo, la canoa avanzó derecho. No ganaron el primer puesto, pero llegaron terceros y se abrazaron en la orilla.
""", [
        ('L', '¿Dónde se hace la carrera?', ['En un pueblo del río Atrato.', 'En el mar.', 'En una piscina.', 'En un lago grande de Bogotá.'],
         'El texto dice: «en un pueblo del río Atrato».', 'Lee la primera oración.'),
        ('L', '¿En qué puesto llegaron Emilia y Tomás?', ['Tercero.', 'Primero.', 'Segundo.', 'Último.'],
         'El texto dice: «llegaron terceros».', 'Lee el final.'),
        ('I', '¿Por qué la canoa daba vueltas al principio?', ['Porque cada uno remaba a su manera.', 'Porque había un remolino en el río.',
                                                               'Porque la canoa estaba rota.', 'Porque Tomás no remaba.'],
         'Al no remar al mismo tiempo, la canoa no iba derecho.', 'Lee el segundo párrafo.'),
        ('I', '¿Para qué contaba Emilia «uno, dos»?', ['Para remar al mismo ritmo.', 'Para saber cuántos equipos había.',
                                                       'Para cantar una canción.', 'Para contar los peces.'],
         'Contar juntos les ayudó a remar al mismo tiempo.', '¿Qué cambió cuando contaron?'),
        ('C', '¿Por qué se abrazaron aunque no ganaron?', ['Porque estaban orgullosos de su trabajo en equipo.',
                                                           'Porque estaban tristes y cansados después de la carrera.', 'Porque tenían frío.', 'Porque se cayeron al agua.'],
         'Lograron coordinarse y mejorar: eso los hizo sentir orgullosos.', '¿Qué lograron juntos?'),
        ('C', '¿Cuál es la idea principal del cuento?', ['Trabajar en equipo da mejores resultados.',
                                                         'Ganar la carrera es lo único importante.', 'Las canoas son difíciles.',
                                                         'Los hermanos siempre pelean.'],
         'Cuando se pusieron de acuerdo, avanzaron derecho.', 'Piensa en lo que cambió en la carrera.'),
    ]),
    (0, 'El dragón que tenía miedo a la oscuridad', """
Había una vez un dragón llamado Fermín que echaba fuego por la boca, pero le tenía miedo a la oscuridad. Cada noche dejaba una vela encendida en su cueva.

Una noche, el viento apagó la vela. Fermín tembló. Entonces vio que en el techo de la cueva brillaban puntitos de luz: eran luciérnagas.

Desde esa noche, Fermín apaga la vela para ver a sus amigas brillar. Y ya no tiene miedo.
""", [
        ('L', '¿Cómo se llama el dragón?', ['Fermín.', 'Fuego.', 'Felipe.', 'Faustino.'],
         'El texto dice: «un dragón llamado Fermín».', 'Lee la primera oración.'),
        ('L', '¿Qué apagó la vela?', ['El viento.', 'Fermín.', 'Las luciérnagas.', 'La lluvia.'],
         'El texto dice: «el viento apagó la vela».', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué es gracioso que Fermín le tema a la oscuridad?', ['Porque él mismo puede hacer fuego y luz.',
                                                                          'Porque es muy pequeño y casi nadie lo ve.', 'Porque vive en una casa.',
                                                                          'Porque no tiene amigos.'],
         'Un dragón que echa fuego podría alumbrarse solo, y aun así tiene miedo.', '¿Qué puede hacer Fermín con su boca?'),
        ('I', '¿Por qué Fermín ya no tiene miedo?', ['Porque descubrió algo bonito en la oscuridad.', 'Porque compró más velas para alumbrar su cueva.',
                                                     'Porque se fue de la cueva.', 'Porque dejó de dormir.'],
         'Las luciérnagas solo se ven en la oscuridad; ahora la oscuridad le gusta.', '¿Qué vio en el techo?'),
        ('C', '¿Qué mensaje deja el cuento?', ['A veces lo que nos asusta también tiene cosas buenas.',
                                               'Hay que dormir con la luz prendida para no tener miedo.', 'Los dragones son malos.',
                                               'Las luciérnagas dan miedo.'],
         'Fermín encontró algo hermoso justo en lo que temía.', 'Compara cómo se sentía al principio y al final.'),
        ('C', '¿Cómo sabemos que es un cuento fantástico?', ['Porque tiene un dragón.', 'Porque hay una cueva oscura.',
                                                             'Porque hay viento.', 'Porque es de noche.'],
         'Los dragones no existen: son personajes de fantasía.', '¿Qué personaje no existe en la vida real?'),
    ]),
    # ---------------------------------------------------------------- Textos informativos
    (1, 'El cóndor de los Andes', """
El cóndor andino es una de las aves voladoras más grandes del mundo. Con las alas abiertas puede medir más de tres metros.

Vive en las montañas altas de la cordillera de los Andes. Casi no aletea: aprovecha las corrientes de aire caliente para planear durante horas.

El cóndor se alimenta de animales muertos, por eso ayuda a mantener limpio el ambiente. Es un ave en peligro y aparece en el escudo de Colombia.
""", [
        ('L', '¿Cuánto pueden medir sus alas abiertas?', ['Más de tres metros.', 'Un metro.', 'Medio metro.', 'Más de diez metros.'],
         'El texto dice: «puede medir más de tres metros».', 'Busca un número en el primer párrafo.'),
        ('L', '¿Dónde vive el cóndor?', ['En las montañas altas de los Andes.', 'En la selva húmeda del Amazonas.', 'En el desierto.', 'En las playas.'],
         'Dice que vive «en las montañas altas de la cordillera de los Andes».', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué el cóndor ayuda a limpiar el ambiente?', ['Porque come animales muertos.', 'Porque vuela muy alto sobre las montañas.',
                                                                  'Porque es grande.', 'Porque vive en el escudo.'],
         'Al comer animales muertos, evita que se queden en el campo.', 'Lee de qué se alimenta.'),
        ('I', '¿Qué quiere decir «planear»?', ['Volar casi sin mover las alas.', 'Hacer un plan.', 'Caminar despacio por las rocas.', 'Comer mucho.'],
         'El texto dice que casi no aletea y aprovecha el aire para planear.', 'Lee la oración anterior a «planear».'),
        ('C', '¿Por qué crees que el cóndor está en el escudo de Colombia?', ['Porque es un símbolo de la naturaleza del país.',
                                                                              'Porque come mucho y por eso es el ave más grande.', 'Porque es un ave pequeña.',
                                                                              'Porque vive en el mar.'],
         'Es un ave grande y propia de los Andes colombianos: representa al país.', 'Piensa en lo especial del cóndor.'),
        ('C', '¿Qué dato del texto muestra que hay que protegerlo?', ['Que es un ave en peligro.', 'Que planea durante horas.',
                                                                      'Que vive en los Andes.', 'Que sus alas son grandes.'],
         'Estar en peligro significa que podría desaparecer.', 'Lee la última oración.'),
    ]),
    (1, 'Los volcanes', """
Un volcán es una montaña con una abertura llamada cráter. Por el cráter puede salir lava, ceniza y gases que vienen del interior de la Tierra.

La lava es roca derretida muy caliente. Cuando se enfría, se vuelve piedra dura.

En Colombia hay volcanes como el Nevado del Ruiz y el Galeras. Los científicos los vigilan todo el tiempo para avisar a la gente si hay peligro.
""", [
        ('L', '¿Cómo se llama la abertura del volcán?', ['Cráter.', 'Lava.', 'Ceniza.', 'Cumbre.'],
         'El texto dice: «una abertura llamada cráter».', 'Lee la primera oración.'),
        ('L', '¿Qué es la lava?', ['Roca derretida muy caliente.', 'Agua de lluvia muy fría y sucia.', 'Humo negro.', 'Arena de la playa.'],
         'El texto la define como «roca derretida muy caliente».', 'Lee el segundo párrafo.'),
        ('I', '¿Qué pasa con la lava fría?', ['Se convierte en piedra.', 'Se vuelve agua caliente.', 'Desaparece.', 'Sube al cielo.'],
         'Dice que al enfriarse «se vuelve piedra dura».', '¿Qué dice el texto cuando la lava se enfría?'),
        ('I', '¿Para qué vigilan los científicos los volcanes?', ['Para proteger a las personas.', 'Para sacar lava del volcán.',
                                                                  'Para hacer fiestas.', 'Para subir al cráter.'],
         'Los vigilan para avisar si hay peligro.', 'Lee la última oración.'),
        ('C', '¿Por qué es útil que el texto nombre volcanes de Colombia?', ['Porque muestra que el tema tiene que ver con nuestro país.',
                                                                             'Porque son los únicos volcanes que hay en todo el mundo.',
                                                                             'Porque son de mentiras.', 'Porque no tienen cráter.'],
         'Los ejemplos cercanos hacen que el lector entienda que el tema le toca.', '¿Qué ejemplos da el texto?'),
        ('C', '¿Qué clase de texto es?', ['Informativo.', 'Un cuento.', 'Una receta.', 'Una invitación.'],
         'Explica qué es un volcán con datos reales.', '¿Tiene personajes o datos?'),
    ]),
    (1, 'La papa', """
La papa es un tubérculo: crece debajo de la tierra, en las raíces de la planta. Se cultiva en tierras frías como Nariño, Boyacá y Cundinamarca.

En Colombia hay muchas clases de papa: la pastusa, la sabanera y la criolla, que es pequeña y amarilla.

Con la papa se preparan sopas como el ajiaco. Es un alimento que da energía porque tiene almidón.
""", [
        ('L', '¿Dónde crece la papa?', ['Debajo de la tierra.', 'En las ramas de un árbol.', 'En el agua.', 'Dentro de una flor.'],
         'El texto dice que «crece debajo de la tierra».', 'Lee la primera oración.'),
        ('L', '¿Cómo es la papa criolla?', ['Pequeña y amarilla.', 'Grande y morada.', 'Larga y muy verde.', 'Dulce y roja.'],
         'El texto dice que la criolla «es pequeña y amarilla».', 'Busca la palabra «criolla».'),
        ('I', '¿Por qué la papa no se cultiva en la playa?', ['Porque necesita tierras frías.', 'Porque no hay agua en otras partes.',
                                                              'Porque la arena es amarilla.', 'Porque es muy pequeña.'],
         'El texto dice que se cultiva en tierras frías; la playa es caliente.', '¿En qué clima se cultiva?'),
        ('I', '¿Qué es un tubérculo, según el texto?', ['Una parte de la planta que crece bajo tierra.', 'Una fruta dulce que cuelga de las ramas altas.',
                                                        'Una semilla que vuela.', 'Una hoja grande.'],
         'El texto lo explica después de los dos puntos.', 'Lee después de los dos puntos.'),
        ('C', '¿Para qué sirve la información del último párrafo?', ['Para mostrar por qué la papa es un buen alimento.',
                                                                     'Para contar un cuento sobre una familia campesina.', 'Para vender papa.',
                                                                     'Para dar una receta completa.'],
         'Dice que da energía y en qué platos se usa.', 'Lee el último párrafo.'),
        ('C', '¿Qué título también le serviría al texto?', ['Un alimento de tierra fría.', 'El mar de Colombia.',
                                                            'Las frutas tropicales de la costa.', 'Los animales de la finca.'],
         'El texto trata de la papa, que crece en tierras frías.', '¿De qué trata todo el texto?'),
    ]),
    (1, 'Los murciélagos', """
Los murciélagos son los únicos mamíferos que vuelan. Duermen de día colgados boca abajo y salen de noche a buscar comida.

Muchos murciélagos comen insectos, como los zancudos. Otros comen frutas y, al viajar, dejan caer semillas que se convierten en nuevos árboles.

Para moverse en la oscuridad, hacen sonidos que rebotan en los objetos. Así saben dónde están las cosas, aunque no las vean.
""", [
        ('L', '¿Cuándo duermen los murciélagos?', ['De día.', 'De noche.', 'Nunca.', 'Solo en la tarde.'],
         'El texto dice: «Duermen de día».', 'Lee el primer párrafo.'),
        ('L', '¿Qué insecto comen algunos murciélagos?', ['Zancudos.', 'Mariposas grandes.', 'Hormigas.', 'Abejas.'],
         'El texto nombra a los zancudos.', 'Lee el segundo párrafo.'),
        ('I', '¿Cómo ayudan los murciélagos que comen frutas?', ['Siembran árboles con las semillas.', 'Hacen miel en los árboles.',
                                                                 'Limpian el agua de los ríos y quebradas.', 'Asustan a los zancudos.'],
         'Las semillas que dejan caer se convierten en árboles.', '¿Qué pasa con las semillas?'),
        ('I', '¿Cómo saben dónde están las cosas en la oscuridad?', ['Por el sonido que rebota.', 'Con linternas.',
                                                                     'Porque ven muy bien.', 'Por el olor de las flores.'],
         'El último párrafo explica que usan sonidos que rebotan.', 'Lee el último párrafo.'),
        ('C', '¿Qué idea del texto podría cambiar el miedo a los murciélagos?', ['Que ayudan a sembrar árboles y comen zancudos.',
                                                                                 'Que duermen boca abajo y colgados de los árboles.',
                                                                                 'Que salen de noche.', 'Que vuelan.'],
         'Mostrar que son útiles ayuda a valorarlos.', '¿Qué cosas buenas hacen?'),
        ('C', '¿Para qué se escribió este texto?', ['Para dar a conocer cómo viven los murciélagos.',
                                                    'Para asustar a los lectores con historias de miedo.', 'Para vender murciélagos.',
                                                    'Para invitar a una fiesta de noche.'],
         'Presenta información sobre su vida y sus costumbres.', '¿Qué tipo de datos da?'),
    ]),
    (1, 'El reciclaje', """
Reciclar es usar otra vez los materiales para fabricar cosas nuevas. Con botellas de plástico se hacen fibras para ropa, y con papel viejo se hace cartón.

Para reciclar, primero hay que separar los residuos. En Colombia se usan canecas de colores: la blanca es para lo que se puede aprovechar, como plástico, vidrio, papel y metal; la negra, para lo que no se aprovecha; y la verde, para restos de comida.

Si separamos bien, llega menos basura a los rellenos sanitarios.
""", [
        ('L', '¿Qué se hace con el papel viejo?', ['Cartón.', 'Ropa.', 'Vidrio.', 'Comida.'],
         'El texto dice: «con papel viejo se hace cartón».', 'Lee el primer párrafo.'),
        ('L', '¿En qué caneca van los restos de comida?', ['En la verde.', 'En la blanca.', 'En la negra.', 'En la azul.'],
         'El texto dice: «la verde, para restos de comida».', 'Busca «restos de comida».'),
        ('I', '¿En qué caneca va una botella de vidrio limpia?', ['En la blanca.', 'En la verde.', 'En la negra.', 'En ninguna.'],
         'El vidrio está en la lista de lo que se puede aprovechar: caneca blanca.', '¿Qué materiales van en la blanca?'),
        ('I', '¿Qué hay que hacer antes de reciclar?', ['Separar los residuos.', 'Quemar la basura.',
                                                        'Lavar el carro.', 'Comprar canecas nuevas.'],
         'El texto dice: «primero hay que separar los residuos».', 'Busca la palabra «primero».'),
        ('C', '¿Cuál es la razón que da el texto para separar bien?', ['Que llega menos basura a los rellenos.',
                                                                      'Que las canecas de colores son bonitas.', 'Que es obligatorio.',
                                                                      'Que la ropa es barata.'],
         'La última oración da esa razón.', 'Lee la última oración.'),
        ('C', '¿Quién debería leer este texto?', ['Cualquier persona que bota basura en su casa.', 'Solo los científicos que estudian la basura.',
                                                  'Solo los pilotos.', 'Nadie, porque no es útil.'],
         'Todos producimos residuos, así que a todos nos sirve.', '¿Quién produce basura?'),
    ]),
    # ---------------------------------------------------------------- Textos de la vida diaria
    (2, 'Instructivo: barco de papel', """
**Materiales:** una hoja de papel.

**Pasos**
1. Dobla la hoja por la mitad, de arriba abajo.
2. Dobla las dos esquinas de arriba hacia el centro, para formar un triángulo.
3. Dobla hacia arriba las tiras de abajo, una por cada lado.
4. Abre la figura por el centro y aplánala hasta formar un cuadrado.
5. Dobla las puntas de abajo hacia arriba y vuelve a abrir.
6. Hala con cuidado las puntas de los lados: ¡listo tu barco!
""", [
        ('L', '¿Qué material se necesita?', ['Una hoja de papel.', 'Una tijera.', 'Pegante.', 'Una caja de colores.'],
         'Los materiales dicen: «una hoja de papel».', 'Lee la parte de materiales.'),
        ('L', '¿Qué figura se forma en el paso 2?', ['Un triángulo.', 'Un círculo.', 'Una estrella.', 'Un rectángulo.'],
         'El paso 2 dice: «para formar un triángulo».', 'Lee el paso 2.'),
        ('I', '¿Qué pasa si te saltas el paso 1?', ['El barco no queda bien armado.', 'El barco queda más grande.',
                                                    'No importa, el barco sale igual.', 'Se forma un avión.'],
         'Cada paso depende del anterior: sin el primero, los demás no funcionan.', '¿Por qué los pasos tienen orden?'),
        ('I', '¿Qué palabra indica cómo hay que hacer el paso 6?', ['«Con cuidado».', '«Listo».', '«Puntas».', '«Despacio y rápido».'],
         '«Con cuidado» indica que hay que halar suave para no romper el papel.', 'Lee el paso 6.'),
        ('C', '¿Para qué sirve este texto?', ['Para enseñar a hacer algo paso a paso.', 'Para contar una aventura en barco por el río.',
                                              'Para vender barcos.', 'Para explicar cómo flotan los barcos.'],
         'Un instructivo explica cómo hacer algo siguiendo pasos.', 'Mira el título y la forma del texto.'),
        ('C', '¿Qué haría más fácil el instructivo?', ['Agregar dibujos de cada paso.', 'Quitar los números.',
                                                       'Escribirlo en una sola línea.', 'Quitar los materiales.'],
         'Los dibujos muestran cómo debe verse cada doblez.', 'Piensa en qué te ayudaría a doblar bien.'),
    ]),
    (2, 'Carta a la abuela', """
Popayán, 2 de mayo

Querida abuela Carmen:

¿Cómo estás? Aquí todos estamos bien. Te cuento que en el colegio aprendí a hacer ensaladas de frutas y ayer preparé una para todos. A mi hermanito le gustó tanto que pidió dos platos.

También estoy aprendiendo a montar en bicicleta. Ya no me caigo tanto.

Te extraño mucho. ¿Vienes a visitarnos en vacaciones? Te tengo una sorpresa.

Un abrazo grande,
Simón
""", [
        ('L', '¿Desde qué ciudad escribe Simón?', ['Popayán.', 'Medellín.', 'Cali.', 'Pasto.'],
         'El encabezado dice «Popayán, 2 de mayo».', 'Mira la primera línea.'),
        ('L', '¿Qué aprendió Simón en el colegio?', ['A hacer ensaladas de frutas.', 'A nadar en el río del pueblo.', 'A tocar la guitarra.', 'A pintar.'],
         'Dice: «aprendí a hacer ensaladas de frutas».', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué el hermanito pidió dos platos?', ['Porque le gustó mucho la ensalada.', 'Porque tenía mucha hambre ese día.',
                                                         'Porque la abuela se lo pidió.', 'Porque se cayó el primero.'],
         'Simón dice que «le gustó tanto que pidió dos».', 'Lee la oración del hermanito.'),
        ('I', '¿Qué quiere decir «Ya no me caigo tanto»?', ['Que está mejorando en la bicicleta.', 'Que ya no monta bicicleta porque se cayó.',
                                                            'Que se cae más.', 'Que vendió la bicicleta.'],
         'Caerse menos muestra que ha mejorado.', 'Piensa en alguien que está aprendiendo.'),
        ('C', '¿Cuál es el propósito principal de la carta?', ['Contar novedades e invitar a la abuela.', 'Pedir dinero para una bicicleta nueva.',
                                                               'Dar una receta.', 'Quejarse del colegio.'],
         'Simón cuenta lo que ha aprendido y le pregunta si viene en vacaciones.', 'Lee el último párrafo.'),
        ('C', '¿Qué parte muestra el cariño de Simón por la abuela?', ['«Te extraño mucho».', '«Popayán, 2 de mayo».',
                                                                      '«Ya no me caigo tanto».', '«pidió dos platos».'],
         'Decir que la extraña muestra cariño.', 'Busca una frase sobre sentimientos.'),
    ]),
    (2, 'Horario de la ruta escolar', """
**Ruta 3 · Barrio El Prado**

| Parada | Hora de la mañana |
|---|---|
| Parque principal | 6:10 |
| Tienda de la esquina | 6:20 |
| Iglesia | 6:30 |
| Colegio | 6:45 |

Por favor, espere en la parada **5 minutos antes**. La ruta no puede esperar a nadie.
""", [
        ('L', '¿A qué hora pasa la ruta por la iglesia?', ['6:30.', '6:10.', '6:20.', '6:45.'],
         'La tabla dice: Iglesia, 6:30.', 'Busca la fila de la iglesia.'),
        ('L', '¿Cuál es la primera parada?', ['El parque principal.', 'La iglesia del pueblo.', 'El colegio.', 'La tienda.'],
         'La primera fila de la tabla es el parque principal.', 'Mira la primera fila.'),
        ('I', '¿A qué hora debe estar en la tienda un niño que se sube allí?', ['A las 6:15.', 'A las 6:20.', 'A las 6:25.', 'A las 6:30.'],
         'La ruta pasa a las 6:20 y hay que esperar 5 minutos antes: 6:15.', 'Resta 5 minutos a la hora de la tienda.'),
        ('I', '¿Cuánto se demora la ruta desde la iglesia hasta el colegio?', ['15 minutos.', '5 minutos.', '30 minutos.', '45 minutos.'],
         'De 6:30 a 6:45 pasan 15 minutos.', 'Compara las dos horas.'),
        ('C', '¿Por qué la ruta no puede esperar a nadie?', ['Porque si espera, llegaría tarde a las otras paradas.',
                                                             'Porque el conductor no quiere esperar a nadie en las paradas.', 'Porque está prohibido hablar.',
                                                             'Porque el bus es pequeño.'],
         'Si se demora en una parada, se atrasa en todas las demás.', 'Piensa en todas las paradas.'),
        ('C', '¿Por qué es útil presentar el horario en una tabla?', ['Porque se encuentra rápido cada hora.',
                                                                      'Porque es más largo y tiene más palabras.', 'Porque es un cuento.',
                                                                      'Porque no tiene números.'],
         'La tabla ordena paradas y horas para consultarlas fácil.', '¿Cómo buscaste la hora de la iglesia?'),
    ]),
    (2, 'Noticia del colegio', """
**Estudiantes de tercero sembraron 30 árboles**

El viernes pasado, los estudiantes de tercero de la sede rural La Palma sembraron 30 árboles de guayacán junto a la quebrada.

La actividad fue idea de la profesora Marta, quien explicó que los árboles protegen el agua y dan sombra. Los padres de familia ayudaron a cavar los huecos.

Cada estudiante adoptó un árbol y lo visitará una vez al mes para regarlo.
""", [
        ('L', '¿Cuántos árboles sembraron?', ['30.', '3.', '13.', '300.'],
         'El título y el primer párrafo dicen 30.', 'Lee el título.'),
        ('L', '¿Qué árboles sembraron?', ['Guayacanes.', 'Naranjos.', 'Pinos.', 'Palmas de cera.'],
         'El texto dice: «árboles de guayacán».', 'Lee el primer párrafo.'),
        ('I', '¿Por qué sembraron los árboles junto a la quebrada?', ['Para proteger el agua.', 'Porque no había otro lugar.',
                                                                      'Para tapar la quebrada.', 'Para hacer un parque de juegos.'],
         'La profesora explicó que los árboles protegen el agua.', 'Lee lo que explicó la profesora.'),
        ('I', '¿Qué quiere decir que cada estudiante «adoptó» un árbol?', ['Que se encargará de cuidarlo.', 'Que se lo llevó a la casa.',
                                                                            'Que lo compró.', 'Que le puso un nombre y lo olvidó.'],
         'Lo visitará cada mes para regarlo: lo cuidará.', 'Lee la última oración.'),
        ('C', '¿Por qué este texto es una noticia?', ['Porque cuenta un hecho real que pasó hace poco.', 'Porque tiene un dragón y otros personajes mágicos.',
                                                     'Porque da instrucciones.', 'Porque es una carta.'],
         'Informa qué pasó, quiénes, cuándo y dónde.', '¿El hecho pasó de verdad?'),
        ('C', '¿Qué parte de la actividad muestra que no es de un solo día?', ['Que visitarán el árbol cada mes.',
                                                                               'Que fue un viernes en la mañana.', 'Que los padres cavaron.',
                                                                               'Que fueron 30 árboles.'],
         'Las visitas mensuales muestran que el cuidado continúa.', 'Lee la última oración.'),
    ]),
    (2, 'Afiche: feria de la ciencia', """
**FERIA DE LA CIENCIA 2027**

¿Tienes una pregunta sobre la naturaleza? ¡Investígala y preséntala!

- Inscripciones: hasta el 15 de agosto, con tu director de grupo.
- Feria: 2 de septiembre, en el coliseo del colegio.
- Grupos de 2 a 4 estudiantes.

Premios para los tres mejores proyectos.
""", [
        ('L', '¿Dónde será la feria?', ['En el coliseo del colegio.', 'En el parque del barrio.', 'En la biblioteca.', 'En la alcaldía.'],
         'Dice: «en el coliseo del colegio».', 'Busca la palabra «Feria».'),
        ('L', '¿Con quién hay que inscribirse?', ['Con el director de grupo.', 'Con el rector del colegio.', 'Con los papás.', 'Con el portero.'],
         'Dice: «con tu director de grupo».', 'Lee la línea de inscripciones.'),
        ('I', '¿Puede presentarse un estudiante solo?', ['No, los grupos son de 2 a 4.', 'Sí, siempre que quiera hacerlo.', 'Solo si es de tercero.',
                                                         'Sí, si gana un premio.'],
         'El afiche pide grupos de 2 a 4 estudiantes.', 'Lee la última línea de la lista.'),
        ('I', '¿Qué pasa si te inscribes el 20 de agosto?', ['Llegas tarde a la inscripción.', 'Ganas un premio especial por llegar.',
                                                             'Te inscribes a tiempo.', 'La feria se cambia.'],
         'Las inscripciones son hasta el 15 de agosto.', 'Compara la fecha con la de inscripciones.'),
        ('C', '¿Para qué empieza el afiche con una pregunta?', ['Para llamar la atención del lector.', 'Para hacer un examen sorpresa al lector.',
                                                                'Porque no sabe la respuesta.', 'Para despedirse.'],
         'Una pregunta al principio invita al lector a participar.', 'Lee la primera frase.'),
        ('C', '¿Qué información le falta al afiche?', ['La hora de la feria.', 'El lugar.', 'La fecha.', 'El tamaño de los grupos.'],
         'Tiene fecha, lugar y grupos, pero no dice a qué hora empieza.', 'Revisa qué datos sí están.'),
    ]),
]
