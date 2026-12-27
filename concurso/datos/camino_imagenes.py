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
}


def asignar_imagenes(modelo):
    """Pone el nombre de la ilustración en las preguntas que la usan (solo si aún no tienen una). Devuelve cuántas cambió."""
    n = 0
    for nombre, (claves, alt, _prompt) in IMAGENES.items():
        n += modelo.objects.filter(clave__in=claves, imagen='').update(imagen=nombre, imagen_alt=alt)
    return n
