"""Ilustraciones de «Mi camino al saber»: qué imagen lleva cada pregunta y el prompt para generarla.

Cómo se usa: genere la imagen con el prompt (más el ESTILO), guárdela como <nombre>.webp (o .png / .jpg) en
concurso/static/concurso/camino/img/ y súbala con el resto de archivos. La pregunta la muestra sola en cuanto existe.
Las tablas, gráficas y figuras geométricas no van como imagen: las dibuja la plataforma, para que los números sean exactos.
"""

ESTILO = ('Ilustración plana de libro escolar, colores cálidos y suaves, contornos limpios, fondo sencillo, '
          'formato horizontal 3:2 (1200 × 800 px). Personajes colombianos diversos (afrodescendientes, indígenas, '
          'mestizos), de aspecto amable. SIN texto, letras, números, logos ni marcas en la imagen. '
          'No imitar personajes de películas, series ni marcas.')

# nombre: (preguntas que la usan, texto alternativo, prompt)
IMAGENES = {
    'e12-toto': (['e12-lec-01', 'e12-lec-02'], 'Una niña se despierta en su cama y un perro pequeño café le ladra contento.',
                 'Una niña de unos 7 años se despierta en su cama por la mañana; a su lado, un perro pequeño de color café '
                 'ladra contento. Luz de amanecer por la ventana.'),
    'e12-lluvia': (['e12-lec-03'], 'Un niño con botas de caucho y sombrilla sale de su casa bajo la lluvia.',
                   'Un niño de unos 7 años con botas de caucho amarillas abre una sombrilla en la puerta de su casa '
                   'mientras llueve fuerte; charcos en la calle de un barrio colombiano.'),
    'e12-cometas': (['e12-lec-05'], 'Niños y familias elevan cometas de colores en un parque.',
                    'Niños y familias elevando cometas de colores en un parque amplio, cielo azul con nubes, ambiente de fiesta.'),
    'e12-manzanas': (['e12-mat-01'], 'Un abuelo le entrega manzanas a su nieta.',
                     'Un abuelo sonriente le entrega manzanas rojas a su nieta en la cocina de una casa campesina. '
                     'Que no se vea una cantidad exacta de manzanas.'),
    'e12-pajaros': (['e12-mat-03'], 'Pájaros que salen volando de un árbol.',
                    'Un árbol frondoso en un potrero; varios pájaros de colores salen volando de sus ramas hacia el cielo.'),
    'e3-ardilla': (['e3-lec-01', 'e3-lec-02'], 'Una ardilla guarda semillas mientras un grillo toca el violín.',
                   'Fábula: una ardilla guarda semillas en el hueco de un árbol mientras un grillo, sentado en una hoja, '
                   'toca un pequeño violín. Paisaje de verano con sol.'),
    'e3-ensalada': (['e3-lec-03', 'e3-lec-04'], 'Banano, mango y fresas picados en un plato.',
                    'Sobre una mesa de cocina: un banano, un mango y fresas lavadas, una tabla de picar y un plato con '
                    'ensalada de frutas. Vista desde arriba.'),
    'e3-mesas': (['e3-mat-01'], 'Niños sentados alrededor de mesas en un salón de clase.',
                 'Salón de clase de primaria con varias mesas redondas; alrededor de cada mesa hay niños trabajando juntos.'),
    'e5-colibri': (['e5-lec-01', 'e5-lec-02', 'e5-lec-03'], 'Un colibrí suspendido en el aire toma néctar de una flor.',
                   'Un colibrí de plumas verdes y brillantes suspendido en el aire, con las alas en movimiento, tomando '
                   'néctar de una flor roja tropical. Fondo de vegetación desenfocada.'),
    'e5-cadena': (['e5-cie-02'], 'Pasto, un conejo y un zorro en un bosque.',
                  'Escena de bosque andino: pasto en primer plano, un conejo comiendo y, al fondo, un zorro que lo observa. '
                  'Estilo de lámina de ciencias.'),
    'e5-plantas': (['e5-cie-04'], 'Dos plantas iguales: una junto a la ventana y otra dentro de una caja.',
                   'Un niño observa dos materas iguales con plantas pequeñas: una junto a una ventana soleada y otra '
                   'dentro de una caja de cartón abierta por arriba. Ambiente de experimento escolar.'),
    'e5-balon': (['e5-ciu-01'], 'Dos niños en el patio sostienen el mismo balón.',
                 'Patio de recreo de un colegio: dos niños sostienen el mismo balón de fútbol y conversan; otros niños '
                 'juegan al fondo. Expresión de desacuerdo, sin violencia.'),
    'e5-nuevo': (['e5-ciu-02'], 'Un estudiante nuevo llega al salón y una compañera lo saluda.',
                 'Un estudiante nuevo, algo tímido, entra a un salón de clase; una compañera se acerca a saludarlo con una sonrisa.'),
    'e7-celular': (['e7-lec-01', 'e7-lec-02', 'e7-lec-03'], 'Estudiantes usan un celular para investigar en clase.',
                   'Tres estudiantes de bachillerato investigan en un celular durante una clase, con la profesora al lado. '
                   'Ambiente de trabajo ordenado.'),
    'e7-paramo': (['e7-mat-01'], 'Un páramo con frailejones al amanecer, con niebla.',
                  'Páramo colombiano al amanecer: frailejones, niebla baja y escarcha sobre el pasto; luego el sol empieza a salir.'),
    'e7-azucar': (['e7-cie-05'], 'Tres vasos de agua con azúcar y una estudiante que mide el tiempo.',
                  'Una estudiante con bata mira tres vasos de vidrio con agua y una cuchara con azúcar; a un lado, un cronómetro. '
                  'Mesa de laboratorio escolar.'),
    'e7-ciberacoso': (['e7-ciu-05'], 'Un estudiante triste mira su celular y dos compañeros se acercan a apoyarlo.',
                      'Un adolescente triste mira la pantalla de su celular (sin que se vea su contenido); dos compañeros '
                      'se acercan a apoyarlo. Pasillo de colegio.'),
    'e9-bosque': (['e9-lec-01'], 'Una parte de selva talada junto a una parte de selva viva.',
                  'Vista aérea de la selva amazónica: a un lado, árboles frondosos; al otro, troncos talados y humo. Contraste claro.'),
    'e9-tarde': (['e9-lec-03'], 'Una profesora mira el reloj mientras un estudiante llega tarde.',
                 'En la puerta de un salón, una profesora mira su reloj de pulsera mientras un estudiante con morral '
                 'baja la mirada, apenado.'),
    'e9-escalera': (['e9-mat-03'], 'Una escalera apoyada en la pared de una casa.',
                    'Una escalera de madera apoyada contra la pared de una casa de un piso; en el piso, cinta métrica. Vista lateral.'),
    'e9-sombra': (['e9-mat-05'], 'Un poste y una persona proyectan sombras en la tarde.',
                  'Calle de un pueblo en la tarde: un poste de luz y una persona de pie proyectan sombras alargadas en el piso. '
                  'Vista lateral, sol bajo.'),
    'e9-rio': (['e9-cie-04'], 'Un tubo vierte agua sucia en un río.',
               'Un tubo de una fábrica vierte agua oscura en un río; en el agua flotan peces sin vida. Tono serio, no grotesco.'),
    'e9-represa': (['e9-ciu-03'], 'Una reunión comunitaria sobre una represa.',
                   'Reunión en un salón comunal de un municipio: campesinos, representantes de una empresa y jóvenes '
                   'ambientalistas conversan alrededor de un mapa con un río.'),
    'e11-balon': (['e11-mat-02'], 'Un joven lanza un balón hacia arriba en una cancha.',
                  'Un joven lanza un balón verticalmente hacia arriba en una cancha abierta; se insinúa la trayectoria '
                  'con una línea curva punteada.'),
    'e11-paramo': (['e11-soc-04'], 'Un páramo con frailejones y una laguna.',
                   'Páramo colombiano con frailejones y una laguna de agua clara entre montañas; al fondo, la ciudad en el valle.'),
    'e11-frijol': (['e11-cie-04'], 'Dos grupos de plantas de fríjol en un experimento.',
                   'Dos filas de materas con plantas de fríjol en un vivero escolar; una fila tiene etiquetas de colores '
                   'distintos a la otra (sin texto). Estudiantes midiendo con regla.'),
    'e11-bus': (['e11-ing-03'], 'Un joven toma el bus por la mañana.',
                'Un joven con uniforme escolar sube a un bus por la mañana en una parada de una ciudad; luz de amanecer.'),
    # --- Segunda tanda -------------------------------------------------------------------------------------------------
    'e12-lectora': (['e12-lec-04'], 'Una niña lee un libro sentada en un tapete.',
                    'Una niña de unos 7 años lee concentrada un libro ilustrado, sentada en un tapete de colores en la biblioteca del salón.'),
    'e3-abrazo': (['e3-lec-05'], 'Dos amigas se abrazan felices al reencontrarse.',
                  'Dos niñas de unos 8 años se abrazan felices al reencontrarse en la entrada del colegio; otras personas sonríen alrededor.'),
    'e3-laminas': (['e3-mat-02'], 'Un niño le regala láminas a su hermana.',
                   'Un niño le entrega un puñado de láminas coleccionables a su hermana menor en la sala de su casa; un álbum abierto sobre la mesa. '
                   'Las láminas con dibujos de animales, sin letras.'),
    'e3-frutas-encuesta': (['e3-mat-03'], 'Niños levantan la mano para escoger su fruta preferida.',
                           'Salón de primaria: la profesora sostiene un mango, un banano y una fresa grandes de cartón y varios niños levantan la mano para votar.'),
    'e3-dulces': (['e3-mat-04'], 'Tres niños comparten dulces en partes iguales.',
                  'Tres niños sentados en el piso reparten dulces en tres montoncitos iguales sobre una manta. Que no se vea una cantidad exacta.'),
    'e3-cine': (['e3-mat-05'], 'Una familia entra a ver una película en la tarde.',
                'Una familia con dos niños entra a una sala de cine con crispetas; luz de tarde en la entrada. Sin relojes ni números visibles.'),
    'e5-pizza': (['e5-mat-01'], 'Una pizza partida en porciones sobre la mesa.',
                 'Vista desde arriba de una pizza partida en porciones iguales sobre una mesa, con una niña que toma una porción. '
                 'Que no se pueda contar un número exacto de porciones.'),
    'e5-terreno': (['e5-mat-02'], 'Una familia instala una cerca alrededor de un terreno rectangular.',
                   'Una familia campesina instala una cerca de madera y alambre alrededor de un terreno rectangular con hortalizas; montañas al fondo.'),
    'e5-cuadernos': (['e5-mat-03'], 'Cuadernos de colores en una papelería.',
                     'Mostrador de una papelería de barrio con cuadernos de colores apilados y una niña con su mamá escogiendo útiles. Sin precios ni letras.'),
    'e5-fotosintesis': (['e5-cie-01'], 'Una planta al sol que toma agua y aire.',
                        'Lámina de ciencias: una planta en una matera recibe la luz del sol; flechas suaves indican la luz, el agua que sube por la raíz '
                        'y el aire que entra a las hojas. Sin letras.'),
    'e5-hielo': (['e5-cie-03'], 'Un cubo de hielo derritiéndose al sol.',
                 'Un cubo de hielo sobre un plato al sol en una ventana, a medio derretir, con un charquito de agua alrededor.'),
    'e5-votacion': (['e5-ciu-03'], 'Estudiantes votan en una urna en el salón.',
                    'Estudiantes de primaria hacen fila para depositar su voto en una urna de cartón decorada en el salón; un niño dobla su papeleta.'),
    'e5-normas': (['e5-ciu-05'], 'El curso construye entre todos las normas del salón.',
                  'Niños y su profesora alrededor de un pliego de papel en el piso, dibujando íconos de acuerdos (manos levantadas, corazón, basurero). Sin letras.'),
    'e7-tienda': (['e7-mat-03'], 'Una joven escoge un pantalón en una tienda con ofertas.',
                  'Una joven mira un pantalón en un almacén de ropa; un cartel de oferta con el símbolo de porcentaje (sin números). Ambiente colorido.'),
    'e7-filtro': (['e7-cie-02'], 'Agua con arena que pasa por un filtro.',
                  'Experimento escolar: un vaso con agua turbia y arena se vierte sobre un embudo con papel filtro; abajo cae agua clara en otro vaso.'),
    'e7-caja': (['e7-cie-03'], 'Un estudiante empuja una caja sobre el piso.',
                'Un estudiante empuja con fuerza una caja de cartón grande sobre el piso de un pasillo; líneas de movimiento detrás de la caja.'),
    'e7-hongos': (['e7-cie-04'], 'Hongos sobre un tronco caído en el bosque.',
                  'Primer plano de un tronco caído en el bosque húmedo con hongos y musgo creciendo sobre él; hojas secas alrededor.'),
    'e7-cancha': (['e7-ciu-03'], 'Dos grupos de estudiantes conversan junto a la cancha.',
                  'Dos grupos de estudiantes de bachillerato conversan con calma junto a una cancha de microfútbol, con un profesor que media.'),
    'e7-familia-indigena': (['e7-ciu-04'], 'Una estudiante indígena conversa con su familia.',
                            'Una estudiante indígena con uniforme escolar conversa con su abuela y su madre, que visten prendas tradicionales, '
                            'frente a su casa en una zona rural. Representación respetuosa, sin estereotipos.'),
    'e9-taxi': (['e9-mat-02'], 'Un taxi en una calle de la ciudad.',
                'Un taxi amarillo recorre una avenida de una ciudad colombiana; una pasajera se sube. Sin letras ni números en el vehículo.'),
    'e9-carretera': (['e9-cie-03'], 'Un bus intermunicipal en una carretera de montaña.',
                     'Un bus intermunicipal avanza por una carretera de montaña entre cafetales; vista amplia del paisaje.'),
    'e9-laboratorio': (['e9-cie-05'], 'Limones partidos y tiras de papel indicador en el laboratorio.',
                       'Mesa de laboratorio escolar con limones partidos, un vaso con jugo y tiras de papel indicador de colores. Sin letras.'),
    'e9-votaciones': (['e9-ciu-02'], 'Ciudadanos hacen fila para votar.',
                      'Personas adultas de distintas edades hacen fila en un puesto de votación de un colegio; un joven deposita su voto en la urna.'),
    'e11-redes': (['e11-lec-03'], 'Jóvenes mirando sus celulares en un parque.',
                  'Grupo de jóvenes sentados en las escaleras de un parque, cada uno mirando su celular; algunos conversan entre ellos.'),
    'e11-nevera': (['e11-lec-04'], 'Una nevera abierta en la cocina y una mamá que la mira.',
                   'Cocina de una casa en la mañana: la puerta de la nevera quedó abierta y una mujer la mira con expresión irónica, con una taza en la mano.'),
    'e11-planes': (['e11-mat-04'], 'Una joven compara planes de celular.',
                   'Una joven en un almacén de tecnología compara dos tarjetas con planes de telefonía mientras sostiene su celular. Sin letras ni números.'),
    'e11-tanque': (['e11-mat-05'], 'Un tanque cilíndrico de agua junto a una casa.',
                   'Un tanque cilíndrico para agua sobre una base de concreto junto a una casa rural; un niño mide su altura con una cinta métrica.'),
    'e11-caida': (['e11-cie-01'], 'Un objeto cae desde un balcón.',
                  'Una pelota cae desde el balcón de un segundo piso; se insinúa la trayectoria vertical con imágenes sucesivas tenues de la pelota.'),
    'e11-sal': (['e11-cie-05'], 'Sal disolviéndose en un vaso de agua.',
                'Una cuchara vierte sal en un vaso de agua transparente; al lado, un plato con agua evaporándose y cristales de sal. Mesa de laboratorio.'),
    'e11-cafe': (['e11-ing-05'], 'Una persona ofrece café a otra.',
                 'En una sala, una persona ofrece una taza de café humeante a una visitante que sonríe y extiende la mano para recibirla.'),
    'e11-democracia': (['e11-soc-01'], 'Ciudadanos diversos en una plaza pública.',
                       'Plaza principal de un municipio colombiano con iglesia y alcaldía al fondo; ciudadanos diversos (adultos mayores, jóvenes, familias, '
                       'persona en silla de ruedas) conversan y participan en una feria de servicios.'),
    'e11-banco': (['e11-soc-03'], 'Una pareja conversa con una asesora sobre un crédito.',
                  'Una pareja joven conversa con una asesora en una oficina de banco sobre un crédito; sobre el escritorio, papeles y una calculadora, '
                  'expresiones pensativas. Sin letras, números ni marcas legibles.'),
    'e11-peticion': (['e11-soc-05'], 'Una persona entrega una carta en una ventanilla de atención.',
                     'Una mujer entrega una carta en la ventanilla de atención al ciudadano de una entidad pública; el funcionario la recibe.'),
}


def asignar_imagenes(modelo):
    """Pone el nombre de la ilustración en las preguntas que la usan (solo si aún no tienen una). Devuelve cuántas cambió."""
    from .camino_imagenes_b import IMAGENES as IMAGENES_B
    n = 0
    for nombre, (claves, alt, _prompt) in {**IMAGENES, **IMAGENES_B}.items():
        n += modelo.objects.filter(clave__in=claves, imagen='').update(imagen=nombre, imagen_alt=alt)
    return n
