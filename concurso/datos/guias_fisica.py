"""Guías de la unidad «Saberes de física» (docente de física).

Redacción propia. Los documentos del MEN tienen derechos de autor: aquí solo van citas breves y textuales, verificadas
contra el PDF oficial (la página es la del PDF), y el enlace al documento completo. Los ejemplos y ejercicios son de
elaboración propia.
"""

R = ['fisica']
EST = 'https://www.mineducacion.gov.co/1621/articles-340021_recurso_1.pdf'
LIN = 'https://www.mineducacion.gov.co/1621/articles-89869_archivo_pdf5.pdf'
DBA = 'https://www.colombiaaprende.edu.co/sites/default/files/files_public/2022-06/DBA_C.Naturales-min.pdf'
FUENTES = (f'Documentos oficiales: [Estándares Básicos de Competencias en Ciencias Naturales (MEN, 2006), págs. 136 a 141]({EST}) · '
           f'[DBA de Ciencias Naturales, 8.° a 11.° (MEN, 2016)]({DBA}) · '
           f'[Lineamientos Curriculares de Ciencias Naturales y Educación Ambiental (MEN, 1998)]({LIN})')

GUIAS = [
    {
        'clave': 'fis01', 'seccion': 'disc_fisica', 'rutas': R, 'tema': 'La física en el currículo y sus referentes',
        'titulo': 'La física en el currículo y sus referentes',
        'resumen': 'Dónde aparece la física en la ley, en los Estándares y en los DBA, y por qué se separa de la química solo en la media.',
        'contenido': f"""
## La física en la Ley General de Educación
La Ley 115 de 1994 no tiene un área llamada «física»: la física hace parte del área obligatoria **Ciencias naturales y educación ambiental** (art. 23). Para la secundaria, el literal d del artículo 22 pide el avance en el conocimiento científico de los fenómenos físicos, químicos y biológicos, «mediante la comprensión de las leyes, el planteamiento de problemas y la observación experimental». En la media académica son obligatorias las mismas áreas de la básica en un nivel más avanzado (art. 31), y el colegio puede ofrecer intensificación en ciencias naturales.

## Integrada hasta 9.°, propia en 10.° y 11.°
Los Estándares trabajan «de manera integral, desde el primer grupo de grados, física, química y biología» (Estándares, pág. 118). Solo en 10.° y 11.° el entorno físico se divide en **procesos químicos** y **procesos físicos**, porque «el saber disciplinar es una meta y no un punto de partida» (pág. 115).

Los grandes estándares de física de 10.° y 11.° (pág. 141):
- «Explico las fuerzas entre objetos como interacciones debidas a la carga eléctrica y a la masa.»
- «Utilizo modelos biológicos, físicos y químicos para explicar la transformación y conservación de la energía.»

## Los DBA de física, grado a grado
| Grado | Aprendizaje (resumen del DBA) |
|---|---|
| 8.° | Máquinas térmicas (motores, refrigeración) con la primera y la segunda ley de la termodinámica |
| 9.° | Describir el movimiento con gráficos y predecirlo con expresiones matemáticas, en un marco de referencia inercial |
| 10.° | Leyes de Newton (equilibrio y cambios de velocidad) y conservación de la energía mecánica |
| 11.° | Ondas (sonido y luz), fuerzas eléctricas y magnéticas, y circuitos en serie, en paralelo y mixtos |

## Las tres columnas también en física
Los procesos físicos son la columna del medio. La primera («me aproximo al conocimiento como científico(a) natural») pide, por ejemplo, proponer modelos para predecir resultados e interpretar «los resultados teniendo en cuenta el orden de magnitud del error experimental» (pág. 138). La tercera pide, entre otras cosas, informarse sobre avances tecnológicos para asumir posturas fundamentadas.

## Idea clave para la prueba
La física escolar no es una lista de fórmulas: se espera **modelar** fenómenos (fuerzas, energía, ondas, circuitos), predecir con matemáticas y contrastar con experimentos, conectando con la vida diaria y la tecnología.

{FUENTES} · [Ley 115 de 1994 en Normas](/concurso/normas/ley-115-1994/)
""",
    },
    {
        'clave': 'fis02', 'seccion': 'disc_fisica', 'rutas': R, 'tema': 'Cinemática: describir el movimiento',
        'titulo': 'Cinemática: describir el movimiento',
        'resumen': 'Posición, velocidad y aceleración; movimiento uniforme y acelerado, caída libre, tiro parabólico y gráficas.',
        'contenido': f"""
## Lo que pide el DBA de 9.°
El estudiante «Comprende que el movimiento de un cuerpo, en un marco de referencia inercial dado, se puede describir con gráficos y predecir por medio de expresiones matemáticas.» (DBA, pág. 30).

## Conceptos base
- **Marco de referencia**: desde dónde se describe el movimiento. Un pasajero está quieto respecto al bus, pero se mueve respecto a la calle.
- **Distancia** (escalar: cuánto se recorrió) y **desplazamiento** (vector: cambio de posición). Dar una vuelta completa a la cancha: distancia 400 m, desplazamiento 0.
- **Rapidez** (escalar) y **velocidad** (vector, con dirección).
- **Aceleración**: cambio de la velocidad en el tiempo, a = Δv / Δt. Frenar también es acelerar (aceleración contraria al movimiento).

## Ecuaciones que hay que dominar
| Movimiento | Ecuaciones |
|---|---|
| Rectilíneo uniforme (MRU) | x = x₀ + v · t (velocidad constante, aceleración cero) |
| Uniformemente acelerado (MUA) | v = v₀ + a · t · x = x₀ + v₀ · t + ½ · a · t² · v² = v₀² + 2 · a · Δx |
| Caída libre | Igual que el MUA con a = g ≈ 9,8 m/s² (en ejercicios se usa a veces 10 m/s²), sin resistencia del aire |
| Tiro parabólico | En x: MRU (vₓ constante). En y: caída libre. El tiempo es el mismo para los dos ejes |
| Circular uniforme | v = 2πr / T · aceleración centrípeta aᶜ = v² / r, dirigida al centro |

## Leer gráficas
- **Posición contra tiempo**: la pendiente es la velocidad. Una recta inclinada es MRU; una curva (parábola) es MUA; una recta horizontal es reposo.
- **Velocidad contra tiempo**: la pendiente es la aceleración y el **área bajo la curva es el desplazamiento**.
- **Aceleración contra tiempo**: en MUA es una recta horizontal.

## Ejemplo resuelto (elaboración propia)
Una moto parte del reposo y acelera a 2 m/s² durante 5 s. Velocidad final: v = 0 + 2 · 5 = 10 m/s. Distancia: x = ½ · 2 · 5² = 25 m. En la gráfica v–t, el área del triángulo (½ · 5 · 10) también da 25 m.

## Idea clave para la prueba
Las ideas previas más comunes: «si la velocidad es cero, la aceleración también» (falso: en el punto más alto de un lanzamiento vertical la velocidad es cero y la aceleración sigue siendo g) y «los objetos pesados caen más rápido». Los Lineamientos recuerdan que Galileo quería mostrar «que Aristóteles estaba equivocado al afirmar que los cuerpos pesados caen más rápidamente que los livianos» (Lineamientos, pág. 52).

{FUENTES}
""",
    },
    {
        'clave': 'fis03', 'seccion': 'disc_fisica', 'rutas': R, 'tema': 'Dinámica: fuerzas y leyes de Newton',
        'titulo': 'Dinámica: fuerzas y leyes de Newton',
        'resumen': 'Las tres leyes de Newton, peso, normal, fricción y tensión, diagramas de cuerpo libre y gravitación.',
        'contenido': f"""
## Lo que pide el DBA de 10.°
Comprender que el reposo o el movimiento rectilíneo uniforme se presentan cuando las fuerzas se anulan, y que con una fuerza resultante no nula cambia la velocidad. Una de sus evidencias: «Predice el equilibrio (de reposo o movimiento uniforme en línea recta) de un cuerpo a partir del análisis de las fuerzas que actúan sobre él (primera ley de Newton).» (DBA, pág. 34).

## Las tres leyes
| Ley | Qué dice | Ejemplo |
|---|---|---|
| Primera (inercia) | Si la fuerza neta es cero, el cuerpo sigue en reposo o en MRU | En un frenazo, el pasajero «se va hacia adelante»: su cuerpo sigue moviéndose |
| Segunda | F neta = m · a | Con la misma fuerza, un carro vacío acelera más que uno cargado |
| Tercera (acción y reacción) | Si A empuja a B, B empuja a A con igual fuerza y sentido contrario | El remo empuja el agua hacia atrás y el agua empuja el bote hacia adelante |

Cuidado con la tercera ley: acción y reacción actúan **sobre cuerpos distintos**, por eso no se anulan. El peso de un libro sobre la mesa y la normal de la mesa sobre el libro **no** son par acción-reacción (las dos actúan sobre el libro).

## Las fuerzas más comunes
- **Peso**: P = m · g, hacia el centro de la Tierra.
- **Normal**: perpendicular a la superficie de contacto.
- **Fricción**: se opone al deslizamiento; f = μ · N. La estática (antes de moverse) suele ser mayor que la cinética.
- **Tensión**: la que transmite una cuerda.
- **Elástica** (ley de Hooke): F = k · x.

## Diagrama de cuerpo libre
1. Aislar el cuerpo. 2. Dibujar todas las fuerzas que actúan **sobre él**. 3. Escoger ejes. 4. Aplicar ΣF = m · a en cada eje.

Ejemplo (elaboración propia): una caja de 10 kg se empuja con 50 N sobre un piso con fricción de 20 N. Fuerza neta = 30 N; a = 30 / 10 = 3 m/s².

## Gravitación universal
F = G · m₁ · m₂ / d². Si la distancia se duplica, la fuerza se reduce a la cuarta parte. Los Estándares de 11.° piden explicar las fuerzas entre objetos como interacciones debidas a la carga y a la masa (pág. 141).

## Idea clave para la prueba
La idea previa más fuerte es «para que algo se mueva hay que empujarlo siempre» (física de Aristóteles). Según Newton, la fuerza no mantiene el movimiento: lo **cambia**. Un balón rodando se detiene por la fricción, no porque «se le acabe la fuerza».

{FUENTES}
""",
    },
    {
        'clave': 'fis04', 'seccion': 'disc_fisica', 'rutas': R, 'tema': 'Trabajo, energía y su conservación',
        'titulo': 'Trabajo, energía, potencia y cantidad de movimiento',
        'resumen': 'Energía cinética y potencial, conservación de la energía mecánica, potencia, impulso y choques.',
        'contenido': f"""
## Lo que pide el DBA de 10.°
El estudiante «Comprende la conservación de la energía mecánica como un principio que permite cuantificar y explicar diferentes fenómenos mecánicos» (DBA, pág. 34): choques, péndulo, caída libre, sistema masa-resorte.

## Fórmulas y unidades
| Magnitud | Fórmula | Unidad |
|---|---|---|
| Trabajo | W = F · d · cos θ | julio (J) |
| Energía cinética | Ec = ½ · m · v² | J |
| Energía potencial gravitacional | Ep = m · g · h | J |
| Energía potencial elástica | Ee = ½ · k · x² | J |
| Potencia | P = W / t | vatio (W) |
| Cantidad de movimiento | p = m · v | kg·m/s |
| Impulso | I = F · Δt = Δp | N·s |

- Si la fuerza es perpendicular al desplazamiento (cos 90° = 0), no hace trabajo: la normal sobre un carro que avanza en una vía plana no trabaja.
- **Teorema trabajo-energía**: el trabajo neto es igual al cambio de energía cinética.

## Conservación de la energía mecánica
Sin fricción, Ec + Ep se mantiene constante. Ejemplo (elaboración propia, g = 10 m/s²): una pelota cae desde 5 m. Arriba: Ep = m · 10 · 5. Abajo, toda se volvió cinética: ½ · v² = 50 → v = 10 m/s (no depende de la masa).

Con fricción, parte de la energía mecánica se transforma en energía térmica: la energía total se conserva, la mecánica no. El DBA pide identificar esas transformaciones en sistemas no conservativos.

## Cantidad de movimiento y choques
- Si no hay fuerzas externas, la cantidad de movimiento total del sistema se conserva (también en choques). Los Estándares piden establecer «relaciones entre la conservación del momento lineal y el impulso en sistemas de objetos» (pág. 141).
- **Choque elástico**: se conservan la cantidad de movimiento y la energía cinética. **Inelástico**: se conserva la cantidad de movimiento, pero parte de la energía cinética se transforma (calor, deformación, sonido).
- El airbag o una colchoneta aumentan el tiempo del choque: con el mismo cambio de cantidad de movimiento, la fuerza promedio es menor.

## Idea clave para la prueba
Diferencie **energía** (capacidad de producir cambios), **trabajo** (energía transferida por una fuerza) y **potencia** (rapidez con la que se transfiere). Y recuerde: la energía no se «gasta» ni se pierde: se transforma, a menudo en formas menos aprovechables.

{FUENTES}
""",
    },
    {
        'clave': 'fis05', 'seccion': 'disc_fisica', 'rutas': R, 'tema': 'Fluidos y termodinámica',
        'titulo': 'Fluidos y termodinámica',
        'resumen': 'Presión, principios de Pascal y Arquímedes, Bernoulli; temperatura, calor y las leyes de la termodinámica.',
        'contenido': f"""
## Fluidos en reposo
- **Presión**: P = F / A (pascales, Pa). La misma fuerza sobre un área menor produce más presión: por eso un cuchillo afilado corta mejor.
- **Presión hidrostática**: P = ρ · g · h. Aumenta con la profundidad, no con la forma del recipiente.
- **Principio de Pascal**: la presión aplicada a un líquido encerrado se transmite igual a todos sus puntos. Es la base de la prensa y del gato hidráulico: F₁ / A₁ = F₂ / A₂.
- **Principio de Arquímedes**: todo cuerpo sumergido recibe un empuje hacia arriba igual al peso del fluido que desaloja. Flota si su densidad promedio es menor que la del fluido. Un barco de acero flota porque su forma desaloja mucha agua.

## Fluidos en movimiento
- **Continuidad**: A₁ · v₁ = A₂ · v₂. Si la manguera se estrecha, el agua sale más rápido.
- **Bernoulli**: donde el fluido va más rápido, la presión es menor. Ayuda a explicar la sustentación del ala de un avión o por qué un techo liviano puede levantarse con un vendaval.

Los Estándares de 10.° y 11.° piden explicar «el comportamiento de fluidos en movimiento y en reposo» (pág. 141).

## Temperatura y calor
- **Temperatura**: medida de la energía cinética promedio de las partículas. Escalas: °C, K (K = °C + 273,15), °F.
- **Calor**: energía que se transfiere por diferencia de temperatura; va del cuerpo caliente al frío hasta el equilibrio térmico. Q = m · c · ΔT (c: calor específico; el del agua es alto, por eso modera el clima de las costas).
- Formas de transferencia: **conducción** (por contacto, en sólidos), **convección** (por movimiento del fluido, como el viento) y **radiación** (ondas electromagnéticas, aun en el vacío).
- Durante un cambio de estado, la temperatura de una sustancia pura se mantiene constante aunque reciba calor (calor latente).

## Leyes de la termodinámica
El DBA de 8.°: el estudiante «Comprende el funcionamiento de máquinas térmicas (motores de combustión, refrigeración) por medio de las leyes de la termodinámica (primera y segunda ley).» (DBA, pág. 27).
| Ley | Idea |
|---|---|
| Cero | Si A está en equilibrio térmico con B y B con C, A y C están en equilibrio (base del termómetro) |
| Primera | ΔU = Q − W: la energía se conserva; el calor que entra se reparte en energía interna y trabajo |
| Segunda | El calor pasa espontáneamente de lo caliente a lo frío; ninguna máquina térmica convierte todo el calor en trabajo (eficiencia menor al 100 %) |

Un refrigerador no «produce frío»: usa trabajo (energía eléctrica) para sacar calor de adentro y botarlo afuera.

## Idea clave para la prueba
Calor y temperatura no son lo mismo: una piscina tibia tiene menos temperatura que una taza de tinto, pero mucha más energía térmica. Y un abrigo no «da» calor: aísla.

{FUENTES}
""",
    },
    {
        'clave': 'fis06', 'seccion': 'disc_fisica', 'rutas': R, 'tema': 'Ondas, sonido y luz',
        'titulo': 'Ondas, sonido y luz',
        'resumen': 'Tipos de ondas, sus magnitudes, fenómenos ondulatorios, cualidades del sonido y modelos de la luz.',
        'contenido': f"""
## Lo que pide el DBA de 11.°
El estudiante «Comprende la naturaleza de la propagación del sonido y de la luz como fenómenos ondulatorios (ondas mecánicas y electromagnéticas, respectivamente).» (DBA, pág. 37).

## Tipos de ondas
| Criterio | Tipos | Ejemplos |
|---|---|---|
| Medio | Mecánicas (necesitan un medio) · Electromagnéticas (viajan también en el vacío) | Sonido, olas, sismos · Luz, radio, rayos X |
| Dirección de la vibración | Transversales (perpendicular a la propagación) · Longitudinales (en la misma dirección) | Cuerda de guitarra, luz · Sonido en el aire |

Una onda transporta **energía**, no materia: el corcho sube y baja, pero no viaja con la ola.

## Magnitudes
- **Amplitud**: altura máxima de la vibración (relacionada con la energía; en el sonido, con la intensidad).
- **Longitud de onda (λ)**: distancia entre dos crestas.
- **Frecuencia (f)**: oscilaciones por segundo (Hz). **Periodo**: T = 1 / f.
- **Velocidad**: v = λ · f. La velocidad depende del medio; la frecuencia la fija la fuente.

Los Estándares de 8.° a 9.° piden establecer «relaciones entre frecuencia, amplitud, velocidad de propagación y longitud de onda en diversos tipos de ondas mecánicas» (pág. 139).

## Fenómenos ondulatorios
- **Reflexión**: la onda rebota (eco, espejo). Ángulo de incidencia = ángulo de reflexión.
- **Refracción**: la onda cambia de dirección al cambiar de medio porque cambia su velocidad (la cuchara «quebrada» en el vaso).
- **Difracción**: la onda rodea obstáculos o se abre al pasar por una rendija (se oye detrás de una pared).
- **Interferencia**: dos ondas se suman (constructiva) o se cancelan (destructiva).
- **Polarización**: solo la tienen las ondas transversales (la luz, no el sonido en el aire).

## Sonido
- Necesita un medio; viaja más rápido en sólidos que en líquidos, y en líquidos más que en gases (en el aire, cerca de 340 m/s).
- Cualidades: **tono** (agudo o grave, depende de la frecuencia), **intensidad** (fuerte o débil, depende de la amplitud), **timbre** (depende de la forma de la onda: distingue una guitarra de un piano con la misma nota).
- Los humanos oímos aproximadamente entre 20 Hz y 20 000 Hz.
- Ondas estacionarias: base de los instrumentos de cuerda y de viento.

## Luz
- Viaja a unos 300 000 km/s en el vacío. El color se relaciona con la frecuencia: del rojo (menor) al violeta (mayor).
- Modelos de la luz: corpuscular (Newton), ondulatorio (Huygens, Young), electromagnético (Maxwell) y cuántico (fotones, Einstein). Los Estándares piden reconocer y diferenciar «modelos para explicar la naturaleza y el comportamiento de la luz» (pág. 139).

## Idea clave para la prueba
En una pregunta de ondas, identifique qué cambia y qué no: al pasar de un medio a otro cambian la velocidad y la longitud de onda, pero la **frecuencia** se mantiene.

{FUENTES}
""",
    },
    {
        'clave': 'fis07', 'seccion': 'disc_fisica', 'rutas': R, 'tema': 'Electricidad y magnetismo',
        'titulo': 'Electricidad y magnetismo',
        'resumen': 'Carga y ley de Coulomb, corriente, voltaje y resistencia, circuitos en serie y en paralelo, potencia eléctrica e inducción.',
        'contenido': f"""
## Lo que piden los DBA de 11.°
- Comprender que las cargas en reposo generan fuerzas eléctricas y en movimiento, fuerzas magnéticas. Una evidencia: «Reconoce que las fuerzas eléctricas y magnéticas pueden ser de atracción y repulsión, mientras que las gravitacionales solo generan efectos de atracción.» (DBA, pág. 37).
- Comprender «las relaciones entre corriente y voltaje en circuitos resistivos sencillos en serie, en paralelo y mixtos» (DBA, pág. 38).

## Electrostática
- Cargas iguales se repelen y opuestas se atraen. Un cuerpo se carga por **frotamiento**, **contacto** o **inducción**, ganando o perdiendo electrones (la carga se conserva).
- **Ley de Coulomb**: F = k · q₁ · q₂ / d². Si la distancia se duplica, la fuerza baja a la cuarta parte.
- **Conductores** (metales) dejan mover las cargas; **aislantes** (plástico, vidrio, madera seca) no.

## Circuitos
| Magnitud | Qué es | Unidad |
|---|---|---|
| Voltaje (V) | Diferencia de potencial que «empuja» las cargas | voltio (V) |
| Corriente (I) | Carga que pasa por segundo | amperio (A) |
| Resistencia (R) | Oposición al paso de la corriente | ohmio (Ω) |
| Potencia (P) | Energía por segundo: P = V · I = I² · R | vatio (W) |

**Ley de Ohm**: V = I · R.

| | En serie | En paralelo |
|---|---|---|
| Corriente | La misma en todos | Se reparte entre las ramas |
| Voltaje | Se reparte | El mismo en todas las ramas |
| Resistencia equivalente | R = R₁ + R₂ + … (aumenta) | 1/R = 1/R₁ + 1/R₂ + … (disminuye) |
| Si se funde un bombillo | Se apagan todos | Los demás siguen encendidos |

Ejemplo (elaboración propia): dos resistencias de 6 Ω en paralelo equivalen a 3 Ω; con 12 V, la corriente total es 4 A.

La energía que cobra la empresa de energía se mide en kilovatios hora: un aparato de 1000 W encendido 2 horas consume 2 kWh.

## Magnetismo
- Los imanes tienen polo norte y sur; polos iguales se repelen. Partir un imán produce dos imanes, no polos sueltos.
- **Oersted**: una corriente eléctrica crea un campo magnético (base del electroimán y del motor eléctrico).
- **Faraday (inducción)**: un campo magnético que cambia induce una corriente (base del generador y del transformador).

## Idea clave para la prueba
La corriente no «se gasta» en el bombillo: la misma corriente que entra, sale. Lo que se transforma es la **energía** (en luz y calor). Y en las casas los aparatos se conectan en paralelo para que todos reciban el mismo voltaje y funcionen de forma independiente.

{FUENTES}
""",
    },
    {
        'clave': 'fis08', 'seccion': 'disc_fisica', 'rutas': R, 'tema': 'Didáctica y evaluación de la física',
        'titulo': 'Didáctica y evaluación de la física',
        'resumen': 'Ideas previas en física, modelación, laboratorio y simulaciones, error experimental y evaluación formativa.',
        'contenido': f"""
## Ideas previas que hay que conocer
| Idea previa | Lo que dice la física |
|---|---|
| Sin fuerza, el movimiento se acaba | La fuerza cambia el movimiento; lo frena la fricción |
| Los cuerpos pesados caen más rápido | Sin aire, todos caen con la misma aceleración |
| En el punto más alto de un lanzamiento no hay aceleración | La aceleración sigue siendo g |
| La corriente se gasta en el bombillo | La corriente se conserva; se transforma la energía |
| El frío entra por la ventana | El calor sale; el «frío» no es una sustancia |
| Los astronautas flotan porque no hay gravedad | Están en caída libre alrededor de la Tierra |

Partir de estas ideas, ponerlas a prueba con una predicción y discutir el resultado es más efectivo que repetir la explicación.

## Modelar con matemáticas
Los Estándares de 10.° y 11.° piden: «Modelo matemáticamente el movimiento de objetos cotidianos a partir de las fuerzas que actúan sobre ellos.» (pág. 141). La secuencia recomendable: fenómeno cotidiano → pregunta → hipótesis → datos (tablas, gráficas) → modelo (ecuación) → predicción → contraste. La ecuación llega como resumen de una regularidad que los estudiantes ya vieron, no como punto de partida.

## Laboratorio, simulaciones y error
- Las prácticas con materiales sencillos (carritos, péndulos, resortes, botellas, linternas) sirven si parten de una pregunta. Un laboratorio no necesita equipos costosos.
- Las simulaciones ayudan con lo que no se ve (campos, ondas, partículas), pero no reemplazan la experiencia directa.
- Todo resultado experimental tiene incertidumbre. Se espera que el estudiante interprete «los resultados teniendo en cuenta el orden de magnitud del error experimental» (pág. 138): si la gravedad medida da 9,5 m/s², la pregunta no es «qué salió mal» sino «qué fuentes de error explican la diferencia».

## Evaluar en física
- Valorar el razonamiento, no solo el número final: diagramas de cuerpo libre, unidades, estimaciones y explicación del fenómeno.
- Usar preguntas de predicción y explicación («¿qué pasa con la corriente si quito este bombillo? ¿por qué?»), muy cercanas a las del examen Saber 11.
- Rúbricas para informes de laboratorio: pregunta, hipótesis, control de variables, análisis de datos y error, conclusión.
- Todo se ajusta al SIEE y a la escala nacional del Decreto 1290 de 2009.

## Idea clave para la prueba
Ante un caso de clase de física, prefiera la opción que **pone a prueba las ideas de los estudiantes con una predicción y un experimento**, usa las matemáticas para modelar y discute el error, por encima de la que se limita a aplicar fórmulas memorizadas.

{FUENTES} · [Decreto 1290 de 2009 en Normas](/concurso/normas/decreto-1290-2009/)
""",
    },
]
