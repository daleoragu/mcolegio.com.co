"""Lectura de 4.° y 5.° (e5): 15 textos propios, 6 preguntas cada uno (L, L, I, I, C, C).
Tipo de texto: 0 = narrativo, 1 = informativo, 2 = de la vida diaria. La primera opción es la correcta."""

TEXTOS = [
    # ---------------------------------------------------------------- Textos narrativos
    (0, 'La bicicleta de segunda', """
Cuando Julián cumplió diez años, su papá llegó con una bicicleta de segunda. Tenía la pintura pelada y una llanta torcida. Julián forzó una sonrisa, pero por dentro pensó en las bicicletas brillantes de la vitrina.

Esa tarde, su papá sacó las herramientas. «La arreglamos juntos», le propuso. Durante dos semanas cambiaron la llanta, lijaron el marco y lo pintaron de verde. Julián aprendió a ajustar los frenos y a tensionar la cadena.

El día que salió a rodar por las calles de Bucaramanga, un vecino le preguntó dónde la había comprado. Julián respondió con orgullo: «No la compré. La hicimos».
""", [
        ('L', '¿Cómo estaba la bicicleta cuando llegó?', ['Con la pintura pelada y una llanta torcida.', 'Nueva, brillante y con un moño rojo encima.',
                                                          'Sin manubrio y sin sillín.', 'Pintada de verde.'],
         'El primer párrafo describe la pintura pelada y la llanta torcida.', 'Lee el primer párrafo.'),
        ('L', '¿Cuánto tiempo tardaron en arreglarla?', ['Dos semanas.', 'Una tarde.', 'Casi un año.', 'Dos días.'],
         'El texto dice: «Durante dos semanas».', 'Busca una cantidad de tiempo.'),
        ('I', '¿Qué sintió Julián al recibir la bicicleta?', ['Desilusión, aunque intentó disimularla.', 'Una alegría enorme que no pudo esconder.',
                                                              'Miedo de montarla.', 'Rabia contra su papá.'],
         '«Forzó una sonrisa» y pensó en las bicicletas de la vitrina: estaba desilusionado pero no quiso mostrarlo.',
         '¿Qué significa «forzar una sonrisa»?'),
        ('I', '¿Por qué Julián dice con orgullo «La hicimos»?', ['Porque la arregló con su propio trabajo y el de su papá.',
                                                                 'Porque la fabricó en una empresa donde trabaja su papá.', 'Porque no quería decir el precio.',
                                                                 'Porque se la regaló el vecino.'],
         'Después de repararla juntos, la siente como obra suya.', 'Piensa en las dos semanas de trabajo.'),
        ('C', '¿Cuál es el mensaje principal del cuento?', ['El valor de algo puede estar en el esfuerzo que ponemos en ello.',
                                                            'Las cosas nuevas siempre son mejores que las que se arreglan.', 'No hay que aceptar regalos usados.',
                                                            'Los vecinos son curiosos.'],
         'Julián pasa de la desilusión al orgullo gracias al trabajo compartido.', 'Compara el inicio con el final.'),
        ('C', '¿Qué hizo bien el papá de Julián?', ['Convertir el arreglo en algo que hicieron juntos.',
                                                    'Comprar la bicicleta más cara de la tienda del pueblo.', 'Dejar que Julián la arreglara solo.',
                                                    'Esconder la bicicleta.'],
         'Propuso arreglarla juntos y le enseñó; así cambió la forma en que Julián veía el regalo.', 'Lee lo que propuso el papá.'),
    ]),
    (0, 'El secreto del manglar', """
Doña Eulalia vivía en una casa de madera sobre el agua, en el Pacífico nariñense. Su nieta Keren llegó de la ciudad y se quejaba de todo: del barro, de los zancudos y del olor del manglar.

Una mañana, la abuela la llevó en potrillo entre las raíces. «Mira bien», le dijo. Keren vio cangrejos rojos, peces pequeños escondidos y una garza quieta como una estatua. «Aquí nacen los peces que luego comemos. El manglar es la cuna del mar», explicó la abuela.

Al final de las vacaciones, Keren no quería irse. Antes de subir a la lancha, sembró una plantica de mangle junto a la casa.
""", [
        ('L', '¿De qué se quejaba Keren al llegar?', ['Del barro, los zancudos y el olor del manglar.', 'De la comida que preparaba la abuela cada día.',
                                                      'Del frío de las noches.', 'De la música.'],
         'El primer párrafo lo enumera.', 'Lee el primer párrafo.'),
        ('L', '¿En qué recorrieron el manglar?', ['En potrillo.', 'En bus.', 'A caballo.', 'En bicicleta.'],
         'El texto dice: «la llevó en potrillo».', 'Busca cómo se movieron.'),
        ('I', '¿Qué es un potrillo en este cuento?', ['Una canoa pequeña.', 'Un caballo joven.', 'Una casa de madera.', 'Un pez.'],
         'Van «entre las raíces» del manglar, sobre el agua: el potrillo es una embarcación.', '¿Por dónde se mueven?'),
        ('I', '¿Por qué la abuela llama al manglar «la cuna del mar»?', ['Porque allí nacen y crecen muchos peces.',
                                                                         'Porque es una cama donde descansan las aves.', 'Porque es muy viejo.',
                                                                         'Porque allí duerme la abuela.'],
         'Ella misma lo explica: allí nacen los peces que luego se comen.', 'Lee lo que explica la abuela.'),
        ('C', '¿Qué cambio vive Keren en el cuento?', ['Pasa de rechazar el manglar a valorarlo.', 'Pasa de valorar el mar a odiarlo para siempre.',
                                                       'Se vuelve pescadora.', 'Se enoja con su abuela.'],
         'Al principio se queja; al final siembra un mangle y no quiere irse.', 'Compara el inicio y el final.'),
        ('C', '¿Por qué es significativo que Keren siembre un mangle?', ['Porque muestra que quiere cuidar lo que aprendió a valorar.',
                                                                         'Porque quería vender las plantas en el mercado del pueblo.', 'Porque la abuela la obligó.',
                                                                         'Porque no tenía nada que hacer.'],
         'Sembrar es una forma de cuidar el manglar que antes despreciaba.', '¿Qué significa sembrar algo?'),
    ]),
    (0, 'El concurso de cuentos', """
La profesora anunció un concurso de cuentos. Manuela escribió uno sobre un gato que viajaba en tren; Felipe, su mejor amigo, no se inscribió porque decía que escribía feo.

Manuela leyó en voz alta el borrador de Felipe que había encontrado en su cuaderno: era la historia de un abuelo que hablaba con los árboles. «Es precioso», le dijo. Felipe se puso rojo, pero aceptó corregir la ortografía y lo entregó a tiempo.

El día de la premiación, el cuento de Felipe ganó el segundo lugar. Manuela no ganó nada, pero aplaudió más fuerte que nadie.
""", [
        ('L', '¿De qué trataba el cuento de Manuela?', ['De un gato que viajaba en tren.', 'De un abuelo y los árboles del parque.',
                                                       'De un perro perdido.', 'De una profesora.'],
         'El primer párrafo lo dice.', 'Lee el primer párrafo.'),
        ('L', '¿Qué lugar ganó Felipe?', ['El segundo.', 'El primero.', 'El tercero.', 'Ninguno.'],
         'El texto dice: «ganó el segundo lugar».', 'Lee el último párrafo.'),
        ('I', '¿Por qué Felipe se puso rojo?', ['Porque le dio pena que leyeran su cuento.', 'Porque tenía fiebre desde la mañana.',
                                                'Porque estaba enojado con Manuela por lo del recreo.', 'Porque hacía calor.'],
         'No creía que escribiera bien; escuchar un elogio le dio vergüenza.', '¿Qué pensaba Felipe de su escritura?'),
        ('I', '¿Cómo se sintió Manuela con el triunfo de Felipe?', ['Feliz por su amigo.', 'Envidiosa de su amigo.', 'Triste y enojada.', 'Indiferente.'],
         'Aplaudió más fuerte que nadie: se alegró sinceramente.', 'Lee la última oración.'),
        ('C', '¿Qué cualidad muestra Manuela?', ['Generosidad.', 'Envidia.', 'Pereza.', 'Orgullo excesivo.'],
         'Animó a su amigo a participar aunque compitiera con ella, y celebró su triunfo.', 'Piensa en todo lo que hizo por Felipe.'),
        ('C', '¿Estuvo bien que Manuela leyera el borrador de Felipe sin pedirle permiso?', ['No del todo: debió preguntarle antes, aunque su intención fue buena.',
                                                                                              'Sí, porque los cuadernos del salón son de todos y cualquiera los puede leer.',
                                                                                              'No, porque el cuento era feo.',
                                                                                              'Sí, porque ella era la profesora.'],
         'Su intención fue animarlo, pero leer algo ajeno sin permiso no respeta la privacidad.',
         'Piensa en cómo te sentirías si leen tu cuaderno sin preguntarte.'),
    ]),
    (0, 'Leyenda del arcoíris de los cerros', """
Cuentan los mayores de un resguardo de la Sierra Nevada que, hace mucho, los colores vivían separados en distintos cerros y peleaban por quién era el más bello.

El amarillo decía que era el sol; el azul, que era el cielo; el verde, que era la vida. Las peleas eran tan fuertes que llegó una tormenta y todo quedó gris.

Cuando paró la lluvia, los colores entendieron que solos no podían alegrar el mundo. Se tomaron de la mano y formaron un puente en el cielo. Por eso, dicen, el arcoíris aparece después de la lluvia: para recordar que juntos somos más bellos.
""", [
        ('L', '¿Por qué peleaban los colores?', ['Por quién era el más bello.', 'Por la comida que daban los cerros.', 'Por un cerro.', 'Por la lluvia.'],
         'El primer párrafo lo dice.', 'Lee el primer párrafo.'),
        ('L', '¿Qué pasó por las peleas?', ['Llegó una tormenta y todo quedó gris.', 'Salió el sol y los colores se apagaron.',
                                            'Los cerros se cayeron.', 'Nació un río.'],
         'El segundo párrafo lo cuenta.', 'Lee el segundo párrafo.'),
        ('I', '¿Qué representa el arcoíris en la leyenda?', ['La unión de los colores.', 'Una pelea entre los colores.', 'Un camino a los cerros.',
                                                             'La tormenta.'],
         'Los colores se tomaron de la mano y formaron el puente en el cielo.', 'Lee el último párrafo.'),
        ('I', '¿Qué tipo de texto es?', ['Una leyenda que explica el origen de algo.', 'Una noticia sobre el clima de la Sierra.', 'Un instructivo.', 'Una carta.'],
         'Explica por qué aparece el arcoíris y la cuentan los mayores.', 'Mira la frase «Por eso, dicen».'),
        ('C', '¿Qué enseñanza sirve también para un salón de clase?', ['Que trabajar juntos da mejores resultados que competir peleando.',
                                                                       'Que el amarillo es el mejor color porque brilla más que todos los demás.', 'Que hay que evitar la lluvia.',
                                                                       'Que cada uno debe estar solo.'],
         'La leyenda muestra que la unión es más valiosa que la pelea.', 'Piensa en el final de la leyenda.'),
        ('C', '¿Por qué esta explicación del arcoíris no es científica?', ['Porque los colores hablan y pelean como personas.',
                                                                           'Porque el arcoíris no existe en la vida real y es un invento.', 'Porque pasa en la Sierra.',
                                                                           'Porque llueve.'],
         'La ciencia explica el arcoíris con la luz y las gotas de agua; la leyenda usa personajes.',
         '¿Los colores pueden hablar?'),
    ]),
    (0, 'El reloj de la plaza', """
En la plaza de un pueblo de Santander había un reloj que siempre andaba diez minutos adelantado. Al principio la gente se quejaba, pero con los años todos se acostumbraron.

El panadero abría diez minutos «antes», los niños llegaban a tiempo a la escuela y nadie perdía el bus. Un día llegó un técnico de la capital y arregló el reloj.

Esa semana, medio pueblo llegó tarde a todas partes. En la reunión del concejo decidieron, entre risas, volver a adelantar el reloj.
""", [
        ('L', '¿Cuántos minutos se adelantaba el reloj?', ['Diez.', 'Cinco.', 'Quince.', 'Veinte.'],
         'El texto dice: «diez minutos adelantado».', 'Lee la primera oración.'),
        ('L', '¿Quién arregló el reloj?', ['Un técnico de la capital.', 'El panadero del pueblo.', 'Los niños.', 'El concejo.'],
         'El texto dice: «llegó un técnico de la capital y arregló el reloj».', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué la gente llegó tarde cuando arreglaron el reloj?', ['Porque ya contaba con esos diez minutos de más.',
                                                                            'Porque el reloj se dañó justo ese día por la lluvia.', 'Porque llovió.', 'Porque el bus no pasó.'],
         'Se habían acostumbrado a que el reloj iba adelantado; al corregirlo, perdieron ese margen.',
         '¿A qué se había acostumbrado la gente?'),
        ('I', '¿Por qué el concejo decidió «entre risas»?', ['Porque la situación era graciosa.', 'Porque estaban bravos con el técnico.',
                                                             'Porque el técnico se cayó.', 'Porque era una fiesta.'],
         'Es curioso que un reloj dañado funcionara mejor para el pueblo.', '¿Es normal querer un reloj adelantado?'),
        ('C', '¿Qué hace humorístico al cuento?', ['Que un error termina siendo útil para todos.', 'Que el reloj de la plaza es muy grande y muy viejo.',
                                                   'Que el panadero hace pan.', 'Que el pueblo está en Santander.'],
         'Lo gracioso es que el pueblo prefiere el reloj «dañado».', '¿Qué decisión toman al final?'),
        ('C', '¿Qué critica el cuento con humor?', ['Que a veces dependemos de trucos en vez de ser puntuales.',
                                                    'Que los técnicos de la capital trabajan mal y cobran mucho.', 'Que los relojes son inútiles.',
                                                    'Que los niños no estudian.'],
         'El pueblo era puntual solo gracias al reloj adelantado.', 'Piensa por qué llegaban a tiempo antes.'),
    ]),
    # ---------------------------------------------------------------- Textos informativos
    (1, 'Los páramos', """
Los páramos son ecosistemas de alta montaña que están por encima de los 3.000 metros sobre el nivel del mar. Allí hace frío, hay neblina y llueve con frecuencia.

La planta más conocida del páramo es el frailejón. Sus hojas peludas atrapan el agua de la neblina, y el suelo, como una esponja, la guarda y la suelta poco a poco. Así nacen muchos ríos que llevan agua a las ciudades.

Colombia tiene cerca de la mitad de los páramos del mundo. Sin embargo, están amenazados por la agricultura, la ganadería y la minería.
""", [
        ('L', '¿A qué altura están los páramos?', ['Por encima de los 3.000 metros.', 'A nivel del mar, cerca de la playa.', 'A 500 metros.', 'Bajo tierra.'],
         'El texto dice: «por encima de los 3.000 metros».', 'Busca un número en el primer párrafo.'),
        ('L', '¿Qué hacen las hojas del frailejón?', ['Atrapan el agua de la neblina.', 'Dan frutos dulces para los osos.',
                                                      'Espantan a los animales.', 'Calientan el suelo.'],
         'El texto dice que sus hojas peludas atrapan el agua de la neblina.', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué el texto compara el suelo con una esponja?', ['Porque guarda agua y la suelta poco a poco.',
                                                                      'Porque es blando para caminar y no lastima los pies.', 'Porque es amarillo.',
                                                                      'Porque sirve para lavar.'],
         'Una esponja absorbe agua y la va soltando, igual que el suelo del páramo.', '¿Qué hace una esponja con el agua?'),
        ('I', '¿Qué pasaría con las ciudades si se dañan los páramos?', ['Podrían tener menos agua.', 'Tendrían mucha más agua.',
                                                                         'Serían más frías.', 'No pasaría nada.'],
         'De los páramos nacen ríos que llevan agua a las ciudades.', 'Relaciona el páramo con los ríos.'),
        ('C', '¿Cuál es la intención del último párrafo?', ['Advertir que los páramos están en peligro.', 'Vender frailejones a los turistas que suben.',
                                                            'Contar una aventura.', 'Explicar qué es la minería.'],
         'Señala que son valiosos y están amenazados.', 'Lee el último párrafo.'),
        ('C', '¿Qué dato muestra que Colombia tiene una responsabilidad especial con los páramos?', ['Que tiene cerca de la mitad de los páramos del mundo.',
                                                                                                     'Que hace frío y hay neblina casi todo el año.', 'Que hay muchas lagunas.',
                                                                                                     'Que el frailejón tiene hojas peludas y suaves que atrapan agua.'],
         'Si el país tiene tantos páramos, su cuidado depende mucho de nosotros.', 'Busca un dato sobre Colombia.'),
    ]),
    (1, 'El sistema solar', """
El sistema solar está formado por el Sol y todo lo que gira a su alrededor: ocho planetas, sus lunas, asteroides y cometas.

Los cuatro planetas más cercanos al Sol (Mercurio, Venus, la Tierra y Marte) son rocosos. Los cuatro más lejanos (Júpiter, Saturno, Urano y Neptuno) son gigantes formados sobre todo por gases o hielos.

La Tierra es el tercer planeta. Está a la distancia justa del Sol para tener agua líquida, y por eso hay vida. Júpiter es el planeta más grande: dentro de él cabrían más de mil Tierras.
""", [
        ('L', '¿Cuántos planetas tiene el sistema solar?', ['Ocho.', 'Nueve.', 'Siete.', 'Cuatro.'],
         'El texto dice: «ocho planetas».', 'Lee la primera oración.'),
        ('L', '¿Cuál es el planeta más grande?', ['Júpiter.', 'Saturno.', 'La Tierra.', 'Neptuno.'],
         'El texto dice: «Júpiter es el planeta más grande».', 'Lee el último párrafo.'),
        ('I', '¿Cómo es Marte, según el texto?', ['Rocoso.', 'Gaseoso.', 'De hielo.', 'El más grande.'],
         'Marte está entre los cuatro planetas cercanos, que son rocosos.', '¿En qué grupo está Marte?'),
        ('I', '¿Por qué hay vida en la Tierra?', ['Porque su distancia al Sol permite el agua líquida.', 'Porque es el planeta más grande de todo el sistema solar.',
                                                  'Porque tiene muchas lunas.', 'Porque es gaseosa.'],
         'El texto relaciona la distancia justa con el agua líquida y la vida.', 'Lee la oración que tiene «por eso».'),
        ('C', '¿Para qué sirve el dato de «más de mil Tierras»?', ['Para imaginar lo grande que es Júpiter.',
                                                                   'Para contar cuántos planetas hay.', 'Para decir que hay mil Tierras en el espacio.',
                                                                   'Para explicar la vida.'],
         'Comparar con algo conocido ayuda a imaginar el tamaño.', '¿Con qué compara a Júpiter?'),
        ('C', '¿Cómo está organizado el texto?', ['De lo general (qué es el sistema solar) a lo particular (algunos planetas).',
                                                  'Como un diálogo entre dos niños que aprenden sobre los planetas del sistema solar.', 'Como una lista de pasos.', 'Como una carta.'],
         'Primero define el sistema solar, luego agrupa los planetas y después da detalles.', 'Mira de qué habla cada párrafo.'),
    ]),
    (1, 'El café colombiano', """
El café se cultiva en las laderas de las montañas, entre los 1.200 y los 1.800 metros de altura. Las plantas dan unas frutas rojas llamadas cerezas; dentro de cada cereza hay dos granos.

La cosecha se hace a mano: los recolectores escogen solo las cerezas maduras. Después, los granos se lavan, se secan al sol y se tuestan.

Muchas familias campesinas viven del café. En 2011, el Paisaje Cultural Cafetero de Caldas, Quindío, Risaralda y el Valle del Cauca fue reconocido por la Unesco como patrimonio de la humanidad.
""", [
        ('L', '¿Cómo se llaman las frutas del café?', ['Cerezas.', 'Moras.', 'Granos verdes.', 'Bayas negras.'],
         'El texto dice: «unas frutas rojas llamadas cerezas».', 'Lee el primer párrafo.'),
        ('L', '¿Cuántos granos hay dentro de cada cereza?', ['Dos.', 'Uno.', 'Tres.', 'Diez.'],
         'El texto dice: «dentro de cada cereza hay dos granos».', 'Busca «granos».'),
        ('I', '¿Por qué la cosecha se hace a mano?', ['Para escoger solo las cerezas maduras.', 'Porque no hay máquinas para el café en Colombia.',
                                                      'Porque las cerezas son grandes.', 'Para que sea más rápido.'],
         'Los recolectores eligen solo las maduras: eso exige hacerlo a mano.', 'Lee el segundo párrafo.'),
        ('I', '¿Cuál es el orden del proceso después de cosechar?', ['Lavar, secar y tostar.', 'Tostar, lavar y secar.',
                                                                     'Secar, tostar y lavar.', 'Sembrar, lavar y vender.'],
         'El texto dice: «se lavan, se secan al sol y se tuestan».', 'Busca la palabra «Después».'),
        ('C', '¿Qué muestra el reconocimiento de la Unesco?', ['Que el paisaje y la cultura del café son valiosos para el mundo.',
                                                               'Que el café colombiano es la bebida más barata que se vende en el mundo.', 'Que solo se cultiva en Caldas.',
                                                               'Que la Unesco compra café.'],
         'Ser patrimonio de la humanidad significa que tiene valor para todos.', 'Lee el último párrafo.'),
        ('C', '¿Qué propósito tiene el texto?', ['Informar sobre cómo se produce el café en Colombia.', 'Convencer al lector de tomar café todos los días.',
                                                 'Contar la vida de un recolector.', 'Dar una receta de café.'],
         'Explica el cultivo, la cosecha y el proceso.', 'Piensa en el tipo de información que da.'),
    ]),
    (1, 'El dengue', """
El dengue es una enfermedad que transmite el mosquito *Aedes aegypti*. Este mosquito pica sobre todo de día y vive cerca de las casas.

La hembra pone sus huevos en agua quieta y limpia: en llantas, floreros, tanques destapados o tapas de botellas.

Los síntomas más comunes son fiebre alta, dolor de cabeza, dolor detrás de los ojos y dolor en los músculos. Ante estos síntomas hay que ir al médico y no automedicarse.

La mejor forma de prevenir el dengue es eliminar los criaderos: tapar los tanques, cambiar el agua de los floreros y no dejar recipientes al aire libre.
""", [
        ('L', '¿Qué mosquito transmite el dengue?', ['El *Aedes aegypti*.', 'El zancudo común de noche.', 'La mosca.', 'La abeja.'],
         'El primer párrafo nombra al *Aedes aegypti*.', 'Lee la primera oración.'),
        ('L', '¿Dónde pone los huevos el mosquito?', ['En agua quieta y limpia.', 'En la tierra seca del patio.', 'En los árboles.', 'En el río corriente.'],
         'Dice: «en agua quieta y limpia».', 'Lee el segundo párrafo.'),
        ('I', '¿Por qué hay que cambiar el agua de los floreros?', ['Para que el mosquito no ponga huevos allí.',
                                                                    'Para que las flores huelan mejor y duren más.', 'Para ahorrar agua.',
                                                                    'Porque se ensucian.'],
         'El agua quieta de los floreros es un criadero.', 'Relaciona los criaderos con los floreros.'),
        ('I', '¿Qué es un «criadero» en este texto?', ['Un lugar donde nacen los mosquitos.', 'Un hospital para enfermos de dengue.',
                                                        'Un remedio.', 'Un tipo de fiebre.'],
         'Son los recipientes con agua donde el mosquito pone huevos.', 'Lee el último párrafo.'),
        ('C', '¿Por qué el texto recomienda no automedicarse?', ['Porque solo un médico puede indicar el tratamiento correcto.',
                                                                 'Porque los remedios para el dengue son muy caros en la farmacia.', 'Porque el dengue no se cura.',
                                                                 'Porque el mosquito se esconde.'],
         'Algunos medicamentos pueden empeorar el dengue: se necesita un médico.', 'Lee el tercer párrafo.'),
        ('C', '¿A quién le sirve más este texto?', ['A las familias que quieren prevenir el dengue en casa.',
                                                    'A los pilotos de avión que fumigan los campos del país.', 'A los que venden llantas.', 'A los mosquitos.'],
         'Da consejos prácticos para el hogar.', 'Piensa en dónde están los criaderos.'),
    ]),
    (1, 'Los juegos tradicionales', """
Antes de los videojuegos, los niños de Colombia jugaban en la calle a juegos que aún se conservan.

El trompo se lanza con una cuerda enrollada para que gire en el piso o en la mano. La coca es un palo con una bola agujereada unida por un cordel: hay que encajar la bola en el palo. Con las canicas se hacen huecos en la tierra y se trata de meterlas con un golpe del dedo.

Estos juegos desarrollan la paciencia, la puntería y la coordinación. Además, se juegan en grupo y ayudan a hacer amigos.
""", [
        ('L', '¿Con qué se lanza el trompo?', ['Con una cuerda enrollada.', 'Con el pie, dándole un golpe.', 'Con un palo.', 'Con una bola.'],
         'El texto dice: «se lanza con una cuerda enrollada».', 'Busca «trompo».'),
        ('L', '¿Qué hay que hacer con la coca?', ['Encajar la bola en el palo.', 'Hacerla girar en el piso.',
                                                  'Meterla en un hueco de la tierra.', 'Lanzarla lejos.'],
         'El texto explica que hay que encajar la bola en el palo.', 'Busca «coca».'),
        ('I', '¿Qué juego exige más puntería, según la descripción?', ['Las canicas.', 'Ninguno de ellos.', 'El trompo.', 'Saltar lazo.'],
         'Hay que meter las canicas en huecos con un golpe del dedo: eso es puntería.', 'Lee cómo se juega a las canicas.'),
        ('I', '¿Qué quiere decir que «aún se conservan»?', ['Que todavía se juegan.', 'Que ya nadie los juega.',
                                                           'Que se guardan en un museo.', 'Que son nuevos.'],
         'Conservar significa mantener: todavía existen.', 'Piensa en el significado de «conservar».'),
        ('C', '¿Qué ventaja de estos juegos destaca el texto frente a jugar solo?', ['Que se juegan en grupo y ayudan a hacer amigos.',
                                                                                     'Que son caros y solo algunos niños los pueden comprar.', 'Que no necesitan aprender nada.',
                                                                                     'Que se juegan de noche.'],
         'El último párrafo lo señala.', 'Lee la última oración.'),
        ('C', '¿Cuál es la intención del autor?', ['Valorar los juegos tradicionales.', 'Prohibir los videojuegos en la casa.',
                                                   'Vender trompos.', 'Contar un cuento.'],
         'Describe los juegos y sus beneficios para que se aprecien.', '¿El texto los presenta de forma positiva o negativa?'),
    ]),
    # ---------------------------------------------------------------- Textos de la vida diaria
    (2, 'Reglamento de la cancha', """
**Normas para el uso de la cancha múltiple**

1. Horario: de 6:00 a. m. a 9:00 p. m.
2. Cada grupo puede usarla máximo una hora si hay otros esperando.
3. Está prohibido entrar con bicicletas o motos.
4. No se permite consumir bebidas alcohólicas.
5. Los niños menores de 8 años deben estar acompañados por un adulto.
6. Cuide las mallas y las luces: son de todos.

*Junta de Acción Comunal, barrio Villa del Río*
""", [
        ('L', '¿Hasta qué hora se puede usar la cancha?', ['Hasta las 9:00 p. m.', 'Hasta las 6:00 p. m.', 'Hasta medianoche.', 'Todo el día.'],
         'La norma 1 dice de 6:00 a. m. a 9:00 p. m.', 'Lee la norma 1.'),
        ('L', '¿Quién escribió el reglamento?', ['La Junta de Acción Comunal.', 'El alcalde del municipio.', 'Los niños.', 'La Policía.'],
         'Está firmado por la Junta de Acción Comunal.', 'Mira el final.'),
        ('I', '¿Puede un niño de 6 años jugar solo en la cancha?', ['No, debe ir con un adulto.', 'Sí, siempre que quiera.',
                                                                    'Sí, si lleva su bicicleta.', 'Solo de noche.'],
         'Los menores de 8 años deben estar acompañados.', 'Lee la norma 5.'),
        ('I', '¿Por qué existe la norma 2?', ['Para que todos puedan usar la cancha.', 'Para cobrar por cada hora de uso.',
                                              'Porque las luces de la cancha se dañan.', 'Para que nadie juegue.'],
         'Limitar el tiempo cuando hay otros esperando reparte el uso.', '¿Qué pasa si un grupo se queda todo el día?'),
        ('C', '¿Qué quiere decir «son de todos» en la norma 6?', ['Que si se dañan, perdemos todos.', 'Que cualquiera se las puede llevar.',
                                                                 'Que nadie las cuida.', 'Que son gratis.'],
         'Los bienes comunes se cuidan entre todos porque todos los usan.', 'Piensa en lo que es un bien común.'),
        ('C', '¿Qué norma protege a los más pequeños?', ['La 5.', 'La 1.', 'La 3.', 'La 6.'],
         'La norma 5 exige compañía de un adulto para los menores de 8 años.', 'Busca la norma que habla de los niños.'),
    ]),
    (2, 'Correo para el profesor', """
**Para:** profesor Hernán Díaz
**Asunto:** Excusa por inasistencia

Buenos días, profesor:

Le escribo para informarle que mi hija, Sara Moreno, de quinto B, no pudo asistir a clase el martes 12 porque tuvo una cita médica. Adjunto la constancia del centro de salud.

Le agradezco si nos indica qué temas vieron para que ella se ponga al día.

Atentamente,
Gloria Moreno
""", [
        ('L', '¿Por qué faltó Sara a clase?', ['Por una cita médica.', 'Porque llovió.', 'Por un viaje.', 'Porque se quedó dormida.'],
         'El correo dice que tuvo una cita médica.', 'Lee el segundo párrafo.'),
        ('L', '¿En qué curso está Sara?', ['Quinto B.', 'Cuarto A.', 'Quinto A.', 'Tercero B.'],
         'Dice: «de quinto B».', 'Busca el curso.'),
        ('I', '¿Quién es Gloria Moreno?', ['La mamá de Sara.', 'La profesora de Sara.', 'La doctora.', 'La rectora.'],
         'Dice «mi hija, Sara»: quien escribe es la mamá.', 'Lee la frase «mi hija».'),
        ('I', '¿Para qué adjunta la constancia?', ['Para demostrar que la cita fue real.', 'Para pedir dinero al colegio.',
                                                   'Para invitar al profesor a la casa.', 'Para que Sara no estudie.'],
         'La constancia es una prueba de lo que dice.', '¿Qué es una constancia?'),
        ('C', '¿Por qué el lenguaje del correo es formal?', ['Porque se dirige a un profesor por un asunto del colegio.',
                                                             'Porque es para un amigo de la familia que vive lejos.', 'Porque es un cuento.',
                                                             'Porque está enojada.'],
         'Saludo respetuoso, «Atentamente» y lenguaje cuidado: es una comunicación formal.', 'Mira el saludo y la despedida.'),
        ('C', '¿Qué muestra la última petición de la mamá?', ['Interés en que Sara no se atrase.', 'Que quiere cambiar a Sara de colegio.',
                                                              'Que no confía en el profesor.', 'Que Sara no hará tareas.'],
         'Pide los temas para que su hija se ponga al día.', 'Lee el penúltimo párrafo.'),
    ]),
    (2, 'Etiqueta de un jugo', """
**Jugo de naranja · 1 litro**

**Ingredientes:** agua, concentrado de naranja (20 %), azúcar, ácido cítrico, conservante.

**Información nutricional por porción (250 mL)**
- Calorías: 110
- Azúcares: 24 g
- Vitamina C: 30 % del valor diario

Agítese antes de servir. Una vez abierto, consérvese refrigerado y consúmase en 5 días.
""", [
        ('L', '¿Cuánto mide una porción?', ['250 mL.', '1 litro.', '100 mL.', '500 mL.'],
         'Dice: «por porción (250 mL)».', 'Busca la palabra «porción».'),
        ('L', '¿Qué porcentaje del jugo es concentrado de naranja?', ['20 %.', '30 %.', '100 %.', '50 %.'],
         'Los ingredientes dicen: «concentrado de naranja (20 %)».', 'Lee los ingredientes.'),
        ('I', '¿Cuántas porciones trae la caja?', ['Cuatro.', 'Una.', 'Dos.', 'Catorce.'],
         'Un litro son 1.000 mL; 1.000 ÷ 250 = 4 porciones.', 'Divide 1.000 mL entre el tamaño de la porción.'),
        ('I', '¿Por qué el agua aparece de primera en los ingredientes?', ['Porque es lo que más tiene el jugo.',
                                                                           'Porque es lo más sano de todo el jugo.', 'Por orden alfabético.',
                                                                           'Porque es lo más caro.'],
         'En las etiquetas, los ingredientes se ordenan de mayor a menor cantidad.', '¿Cuánto concentrado tiene el jugo?'),
        ('C', '¿Es correcto llamarlo «jugo natural de naranja»?', ['No del todo: tiene azúcar, conservante y solo 20 % de naranja.',
                                                                   'Sí, porque es de color naranja y dice «natural» en la etiqueta.', 'Sí, porque tiene vitamina C.',
                                                                   'No, porque no tiene agua.'],
         'Los ingredientes muestran que es una bebida con concentrado y aditivos.', 'Revisa la lista de ingredientes.'),
        ('C', '¿Para qué le sirve la etiqueta a una familia?', ['Para decidir con información qué tomar y cómo guardarlo.',
                                                               'Para saber el precio y compararlo con el de otras marcas del mercado.', 'Para decorar la nevera.',
                                                               'Para conocer al fabricante.'],
         'Informa ingredientes, nutrientes y conservación.', '¿Qué información da?'),
    ]),
    (2, 'Clasificados', """
**SE VENDE** bicicleta rin 20, en buen estado, color rojo. Incluye casco. Informes al 300 000 0001, preguntar por Andrés.

**SE BUSCA** perro criollo, color café con mancha blanca en el pecho, responde al nombre de Canela. Se perdió el domingo cerca del parque Los Almendros. Se gratificará. Teléfono 300 000 0002.

**CLASES** de guitarra para niños y adultos, a domicilio. Primera clase gratis. Profesora Lina, 300 000 0003.
""", [
        ('L', '¿Cómo se llama el perro perdido?', ['Canela.', 'Café.', 'Andrés.', 'Lina.'],
         'Dice: «responde al nombre de Canela».', 'Lee el segundo aviso.'),
        ('L', '¿Qué incluye la venta de la bicicleta?', ['Un casco.', 'Un candado.', 'Una canasta.', 'Unos guantes.'],
         'Dice: «Incluye casco».', 'Lee el primer aviso.'),
        ('I', '¿Qué quiere decir «Se gratificará»?', ['Que darán una recompensa a quien encuentre el perro.',
                                                       'Que regalan perros a las familias que los quieran cuidar.', 'Que el perro es gratis.', 'Que dan clases gratis.'],
         'Gratificar es dar algo como agradecimiento.', 'Piensa qué ofrece alguien que perdió su mascota.'),
        ('I', '¿Qué dato ayuda más a reconocer a Canela?', ['La mancha blanca en el pecho.', 'Que es un perro pequeño.',
                                                            'Que se perdió un domingo en la tarde.', 'El teléfono del dueño.'],
         'Es una señal particular que la distingue de otros perros cafés.', '¿Qué la hace distinta?'),
        ('C', '¿Por qué la profesora ofrece la primera clase gratis?', ['Para atraer estudiantes.', 'Porque no sabe tocar.',
                                                                         'Porque no cobra nunca.', 'Porque es una obligación.'],
         'Es una forma de que la gente pruebe y se anime a seguir.', 'Piensa en por qué alguien regala algo al inicio.'),
        ('C', '¿Qué tienen en común los tres avisos?', ['Son breves y dan un teléfono de contacto.', 'Todos venden algo a los vecinos del barrio.',
                                                        'Todos buscan mascotas.', 'Todos son cuentos.'],
         'Los clasificados son cortos y dicen cómo comunicarse.', 'Revisa el final de cada aviso.'),
    ]),
    (2, 'Tabla de puntos del torneo', """
**Torneo intercursos de microfútbol · Tabla después de 4 fechas**

| Curso | Partidos ganados | Empatados | Perdidos | Puntos |
|---|---|---|---|---|
| 5.° A | 3 | 1 | 0 | 10 |
| 5.° B | 2 | 1 | 1 | 7 |
| 4.° A | 1 | 2 | 1 | 5 |
| 4.° B | 0 | 0 | 4 | 0 |

*Partido ganado: 3 puntos. Empate: 1 punto. Perdido: 0 puntos.*
""", [
        ('L', '¿Cuántos partidos ganó 5.° B?', ['2.', '3.', '1.', '7.'],
         'En la fila de 5.° B, la columna de ganados dice 2.', 'Busca la fila de 5.° B.'),
        ('L', '¿Cuántos puntos da un empate?', ['1.', '3.', '0.', '2.'],
         'La nota de abajo dice: «Empate: 1 punto».', 'Lee la nota debajo de la tabla.'),
        ('I', '¿Qué curso va de primero?', ['5.° A.', '5.° B.', '4.° A.', '4.° B.'],
         'Tiene más puntos (10).', 'Compara la columna de puntos.'),
        ('I', '¿Cómo obtuvo 4.° A sus 5 puntos?', ['Con 1 victoria y 2 empates.', 'Con 5 empates seguidos.', 'Con 5 victorias.', 'Con 2 victorias y 1 derrota.'],
         '1 × 3 + 2 × 1 = 5.', 'Multiplica las victorias por 3 y súmale los empates.'),
        ('C', '¿Qué ventaja tiene mostrar los resultados en una tabla?', ['Permite comparar los cursos de un vistazo.',
                                                                         'Hace el texto más largo y más difícil de leer.', 'Esconde los puntos.',
                                                                         'Cuenta la historia de cada partido.'],
         'Filas y columnas ordenan la información para compararla.', '¿Cómo encontraste quién iba primero?'),
        ('C', '¿Es correcto decir que 4.° B jugó mal todo el torneo?', ['No se puede saber: la tabla muestra resultados, no cómo jugaron.',
                                                                        'Sí, porque tiene 0 puntos y es el último de la tabla de posiciones.', 'Sí, porque perdió casi todos sus partidos.',
                                                                        'No, porque ganó un partido.'],
         'Perder no siempre significa jugar mal; la tabla solo muestra los resultados.', '¿La tabla dice cómo jugaron?'),
    ]),
]
