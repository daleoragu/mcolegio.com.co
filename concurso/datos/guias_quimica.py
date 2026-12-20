"""Guías de la unidad «Saberes de química» (docente de química).

Redacción propia. Los documentos del MEN tienen derechos de autor: aquí solo van citas breves y textuales, verificadas
contra el PDF oficial (la página es la del PDF), y el enlace al documento completo. Los ejemplos y ejercicios son de
elaboración propia.
"""

R = ['quimica']
EST = 'https://www.mineducacion.gov.co/1621/articles-340021_recurso_1.pdf'
LIN = 'https://www.mineducacion.gov.co/1621/articles-89869_archivo_pdf5.pdf'
DBA = 'https://www.colombiaaprende.edu.co/sites/default/files/files_public/2022-06/DBA_C.Naturales-min.pdf'
FUENTES = (f'Documentos oficiales: [Estándares Básicos de Competencias en Ciencias Naturales (MEN, 2006), págs. 136 a 141]({EST}) · '
           f'[DBA de Ciencias Naturales, 8.° a 11.° (MEN, 2016)]({DBA}) · '
           f'[Lineamientos Curriculares de Ciencias Naturales y Educación Ambiental (MEN, 1998)]({LIN})')

GUIAS = [
    {
        'clave': 'qui01', 'seccion': 'disc_quimica', 'rutas': R, 'tema': 'La química en el currículo y sus referentes',
        'titulo': 'La química en el currículo y sus referentes',
        'resumen': 'Dónde aparece la química en la ley, en los Estándares y en los DBA, y cómo crece de 6.° a 11.°.',
        'contenido': f"""
## La química en la Ley General de Educación
Como la física, la química hace parte del área obligatoria **Ciencias naturales y educación ambiental** (Ley 115, art. 23). El literal d del artículo 22 pide, en secundaria, el avance en el conocimiento científico de los fenómenos físicos, químicos y biológicos. En la media académica se profundiza en las mismas áreas (art. 31).

## Integrada hasta 9.°, propia en 10.° y 11.°
Hasta 9.° la química está dentro del entorno físico. En 10.° y 11.° aparecen los **procesos químicos** como columna propia, con este estándar: «Relaciono la estructura de las moléculas orgánicas e inorgánicas con sus propiedades físicas y químicas y su capacidad de cambio químico.» (Estándares, pág. 140).

## Cómo crece la química en los Estándares
| Grupo de grados | Algunas acciones de química |
|---|---|
| 4.° a 5.° | Mezclar líquidos, sólidos y gases; métodos de separación de mezclas |
| 6.° a 7.° | Sustancias puras y mezclas, modelos de la estructura de la materia, tabla periódica para predecir procesos químicos |
| 8.° a 9.° | Cambios químicos y mezclas, soluciones, modelos ácido-base, gases ideales y reales |
| 10.° a 11.° | Teorías atómicas, enlaces, tabla periódica, cálculos en cambios químicos, velocidad y equilibrio, química orgánica |

## Los DBA de química
| Grado | Aprendizaje (resumen del DBA) |
|---|---|
| 8.° | En una reacción se recombinan los átomos de los reactivos; enlaces iónicos y covalentes; comportamiento de los gases ideales |
| 9.° | Acidez y basicidad, su importancia biológica, cotidiana e industrial; formación de soluciones |
| 10.° | Mecanismos de reacción (óxido-reducción, descomposición, neutralización, precipitación) y compuestos inorgánicos |
| 11.° | Mecanismos de reacción en compuestos orgánicos; grupos funcionales; reacciones exotérmicas y endotérmicas |

## Idea clave para la prueba
La química escolar se mueve entre tres niveles: lo que se observa (macroscópico: cambia el color, sale un gas), lo que lo explica (submicroscópico: átomos, moléculas, enlaces) y cómo se representa (símbolos, fórmulas y ecuaciones). Muchas dificultades de los estudiantes vienen de saltar entre esos niveles sin hacerlo explícito.

{FUENTES} · [Ley 115 de 1994 en Normas](/concurso/normas/ley-115-1994/)
""",
    },
    {
        'clave': 'qui02', 'seccion': 'disc_quimica', 'rutas': R, 'tema': 'Materia: propiedades, estados y mezclas',
        'titulo': 'La materia: propiedades, estados, mezclas y cambios',
        'resumen': 'Propiedades generales y específicas, modelo cinético-molecular, sustancias y mezclas, separación y cambios físicos y químicos.',
        'contenido': f"""
## Propiedades de la materia
- **Generales** (no identifican la sustancia): masa, volumen, peso.
- **Específicas o intensivas** (sí la identifican): densidad, punto de fusión, punto de ebullición, solubilidad, color, conductividad.
- **Extensivas** dependen de la cantidad (masa, volumen); **intensivas** no (densidad, temperatura de ebullición).

## Modelo cinético-molecular
La materia está hecha de partículas en movimiento constante, con espacios entre ellas y fuerzas de atracción.
| Estado | Partículas | Forma y volumen |
|---|---|---|
| Sólido | Muy juntas, vibran en su lugar | Forma y volumen propios |
| Líquido | Juntas, se deslizan unas sobre otras | Volumen propio, toma la forma del recipiente |
| Gaseoso | Muy separadas, se mueven libremente | Ocupa todo el recipiente; se comprime |

Al calentar aumenta la energía cinética de las partículas, no su tamaño: el agua se dilata porque sus partículas se separan, no porque «crezcan».

## Sustancias y mezclas
| Tipo | Ejemplo | Cómo se separa |
|---|---|---|
| Elemento | Oro, oxígeno | No se descompone por métodos químicos ordinarios |
| Compuesto | Agua, sal | Solo por métodos químicos (electrólisis del agua) |
| Mezcla homogénea | Agua con azúcar, aire, bronce | Evaporación, destilación, cromatografía |
| Mezcla heterogénea | Agua con aceite, arena con piedras | Filtración, decantación, tamizado, imantación |

## Cambios físicos y químicos
El DBA de 8.° pide que el estudiante «Justifica si un cambio en un material es físico o químico a partir de características observables» (DBA, pág. 27): cambio de color, desprendimiento de gas, formación de un precipitado, emisión de luz o calor. Ojo: esas señales sugieren un cambio químico, pero no lo prueban por sí solas (calentar agua también produce burbujas).

## Ejemplo resuelto (elaboración propia)
Un trozo de metal tiene 54 g y desplaza 20 mL de agua en una probeta. Densidad = 54 / 20 = 2,7 g/mL, que coincide con la del aluminio. La densidad, como propiedad específica, sirve para identificar materiales.

## Idea clave para la prueba
Disolver no es fundir: el azúcar en el agua se disuelve (sus partículas se separan entre las del agua); el hielo al calentarse se funde. Y en un cambio de estado la sustancia es la misma: el vapor de agua sigue siendo agua.

{FUENTES}
""",
    },
    {
        'clave': 'qui03', 'seccion': 'disc_quimica', 'rutas': R, 'tema': 'Estructura atómica y tabla periódica',
        'titulo': 'Estructura atómica y tabla periódica',
        'resumen': 'Modelos atómicos, partículas subatómicas, número atómico y másico, isótopos, configuración electrónica y propiedades periódicas.',
        'contenido': f"""
## Modelos atómicos: una historia de modelos que cambian
Los Estándares de 10.° y 11.° piden: «Explico la estructura de los átomos a partir de diferentes teorías.» (pág. 140).
| Modelo | Idea central | Qué evidencia lo llevó a cambiar |
|---|---|---|
| Dalton (1808) | Átomos indivisibles; cada elemento con su tipo de átomo | Descubrimiento del electrón |
| Thomson (1897) | Electrones incrustados en una masa positiva | Experimento de la lámina de oro de Rutherford |
| Rutherford (1911) | Núcleo pequeño, denso y positivo; electrones alrededor; casi todo es espacio vacío | No explicaba la estabilidad del átomo ni los espectros |
| Bohr (1913) | Electrones en niveles de energía definidos; al saltar de nivel emiten o absorben luz | Solo funcionaba bien para el hidrógeno |
| Mecánico-cuántico | Orbitales: zonas de probabilidad de encontrar al electrón | Es el modelo actual |

## Partículas y números
- **Protón** (+, en el núcleo), **neutrón** (sin carga, en el núcleo), **electrón** (−, alrededor; masa mucho menor).
- **Número atómico (Z)**: protones. Identifica al elemento. En un átomo neutro, electrones = Z.
- **Número másico (A)**: protones + neutrones. Neutrones = A − Z.
- **Isótopos**: mismo Z, distinto número de neutrones (carbono-12 y carbono-14).
- **Iones**: átomos que ganaron electrones (aniones, −) o los perdieron (cationes, +).

Ejemplo: el sodio-23 (Z = 11) tiene 11 protones, 12 neutrones y 11 electrones; el ion Na⁺ tiene 10 electrones.

## Configuración electrónica
Se llenan los subniveles en orden de energía: 1s 2s 2p 3s 3p 4s 3d 4p… Ejemplo: el cloro (Z = 17) es 1s² 2s² 2p⁶ 3s² 3p⁵: tiene 7 electrones de valencia, por eso tiende a ganar uno.

## La tabla periódica
- Ordenada por número atómico. **Grupos** (columnas): mismo número de electrones de valencia y propiedades químicas parecidas. **Periodos** (filas): mismo número de niveles.
- Metales (izquierda y centro), no metales (derecha), metaloides en la frontera; gases nobles en el grupo 18, muy poco reactivos.
- Tendencias: el **radio atómico** aumenta hacia abajo y hacia la izquierda; la **electronegatividad** y la **energía de ionización** aumentan hacia arriba y hacia la derecha (el flúor es el más electronegativo).

Los Estándares de 6.° a 7.° ya piden: «Explico y utilizo la tabla periódica como herramienta para predecir procesos químicos.» (pág. 137).

## Idea clave para la prueba
La tabla periódica no es para memorizar: es una herramienta para **predecir**. Si sabe el grupo de un elemento, puede anticipar sus electrones de valencia, su carga más probable como ion y con quién formará enlaces.

{FUENTES}
""",
    },
    {
        'clave': 'qui04', 'seccion': 'disc_quimica', 'rutas': R, 'tema': 'Enlace químico y nomenclatura inorgánica',
        'titulo': 'Enlace químico, fuerzas intermoleculares y nomenclatura inorgánica',
        'resumen': 'Enlace iónico, covalente y metálico, electronegatividad, fuerzas intermoleculares y funciones inorgánicas.',
        'contenido': f"""
## Tipos de enlace
| Enlace | Entre | Qué pasa con los electrones | Propiedades típicas | Ejemplo |
|---|---|---|---|---|
| Iónico | Metal + no metal (gran diferencia de electronegatividad) | Se transfieren | Sólidos cristalinos, puntos de fusión altos, conducen disueltos o fundidos | NaCl |
| Covalente apolar | No metales iguales o muy parecidos | Se comparten por igual | Puntos de fusión bajos, no conducen | O₂, CH₄ |
| Covalente polar | No metales con distinta electronegatividad | Se comparten de forma desigual | Moléculas con polos | H₂O, HCl |
| Metálico | Metales | «Mar» de electrones compartidos | Conducen, brillo, maleables | Cobre |

Como orientación, una diferencia de electronegatividad mayor que 1,7 suele indicar enlace iónico; entre 0,4 y 1,7, covalente polar; menor que 0,4, covalente apolar. Son límites aproximados, no reglas absolutas.

El DBA de 8.° pide predecir propiedades (estado, solubilidad, puntos de ebullición y fusión) a partir del tipo de enlace.

## Fuerzas intermoleculares
Actúan **entre** moléculas (las intramoleculares son los enlaces). De mayor a menor intensidad: puentes de hidrógeno (agua, alcoholes), dipolo-dipolo, fuerzas de dispersión (de London). Explican por qué el agua hierve a 100 °C, mucho más que otras moléculas de tamaño parecido, y la regla «lo semejante disuelve a lo semejante»: el agua (polar) disuelve sal y azúcar, pero no aceite (apolar).

## Funciones químicas inorgánicas
| Función | Cómo se forma | Ejemplo |
|---|---|---|
| Óxido básico | Metal + oxígeno | CaO (óxido de calcio) |
| Óxido ácido | No metal + oxígeno | CO₂ (dióxido de carbono) |
| Hidróxido (base) | Óxido básico + agua | NaOH (hidróxido de sodio) |
| Ácido oxácido | Óxido ácido + agua | H₂SO₄ (ácido sulfúrico) |
| Ácido hidrácido | Hidrógeno + no metal (en agua) | HCl (ácido clorhídrico) |
| Sal | Ácido + base → sal + agua (neutralización) | NaCl, CaCO₃ |

El DBA de 10.° pide representar estas reacciones con fórmulas y ecuaciones y nombrar los compuestos con la nomenclatura de la IUPAC (sistemática, Stock y tradicional).

## Idea clave para la prueba
Para predecir propiedades, siga la cadena: **posición en la tabla → electronegatividad → tipo de enlace → fuerzas entre partículas → propiedades** (estado, solubilidad, conductividad, punto de ebullición).

{FUENTES}
""",
    },
    {
        'clave': 'qui05', 'seccion': 'disc_quimica', 'rutas': R, 'tema': 'Reacciones químicas y estequiometría',
        'titulo': 'Reacciones químicas y estequiometría',
        'resumen': 'Tipos de reacción, balanceo, el mol, masa molar, cálculos estequiométricos, reactivo límite y rendimiento.',
        'contenido': f"""
## Qué es una reacción química
Los átomos de los reactivos se reorganizan y forman sustancias nuevas; no aparecen ni desaparecen átomos. Por eso se conserva la masa. El DBA de 10.° pide que el estudiante balancee ecuaciones «teniendo en cuenta la ley de conservación de la masa y la conservación de la carga» (DBA, pág. 35).

## Tipos de reacción
| Tipo | Esquema | Ejemplo |
|---|---|---|
| Síntesis | A + B → AB | 2H₂ + O₂ → 2H₂O |
| Descomposición | AB → A + B | CaCO₃ → CaO + CO₂ |
| Desplazamiento simple | A + BC → AC + B | Zn + 2HCl → ZnCl₂ + H₂ |
| Doble desplazamiento | AB + CD → AD + CB | AgNO₃ + NaCl → AgCl↓ + NaNO₃ (precipitación) |
| Neutralización | Ácido + base → sal + agua | HCl + NaOH → NaCl + H₂O |
| Combustión | Combustible + O₂ → CO₂ + H₂O | CH₄ + 2O₂ → CO₂ + 2H₂O |
| Óxido-reducción | Hay transferencia de electrones: uno se oxida (pierde e⁻) y otro se reduce (gana e⁻) | La corrosión del hierro |

Según la energía: **exotérmicas** (liberan calor, como la combustión) y **endotérmicas** (absorben calor, como la descomposición del carbonato de calcio).

## Balancear
Se ajustan los **coeficientes**, nunca los subíndices (cambiar un subíndice cambia la sustancia). Ejemplo: N₂ + 3H₂ → 2NH₃ (2 N y 6 H a cada lado).

## El mol y la masa molar
- 1 mol = 6,022 × 10²³ partículas (número de Avogadro).
- **Masa molar**: masa de un mol, en g/mol. Agua: 2(1) + 16 = 18 g/mol. CO₂: 12 + 2(16) = 44 g/mol.
- moles = masa / masa molar.

## Cálculos estequiométricos (elaboración propia)
¿Cuánta agua se forma con 4 g de H₂? Ecuación: 2H₂ + O₂ → 2H₂O. 4 g de H₂ = 2 mol. La relación es 2 mol H₂ : 2 mol H₂O → 2 mol de agua = 36 g.

- **Reactivo límite**: el que se acaba primero y determina cuánto producto se forma; el otro queda en exceso.
- **Rendimiento porcentual** = (producto real / producto teórico) × 100.

Los Estándares de 10.° y 11.° piden: «Realizo cálculos cuantitativos en cambios químicos.» (pág. 140).

## Idea clave para la prueba
En estequiometría todo pasa por los **moles**: gramos → moles → relación de coeficientes → moles → gramos. Y los coeficientes de una ecuación balanceada expresan proporciones de moles (o de moléculas), no de gramos.

{FUENTES}
""",
    },
    {
        'clave': 'qui06', 'seccion': 'disc_quimica', 'rutas': R, 'tema': 'Soluciones, gases, equilibrio y pH',
        'titulo': 'Soluciones, gases, velocidad de reacción, equilibrio y pH',
        'resumen': 'Concentración, leyes de los gases, factores que cambian la velocidad, principio de Le Châtelier y ácidos y bases.',
        'contenido': f"""
## Soluciones
Una solución tiene **soluto** (lo que se disuelve) y **solvente** (lo que disuelve; el agua es el solvente universal). Los Estándares de 8.° a 9.° piden establecer «relaciones cuantitativas entre los componentes de una solución» (pág. 139).
| Unidad | Fórmula | Ejemplo (elaboración propia) |
|---|---|---|
| % m/m | (masa de soluto / masa de solución) × 100 | 10 g de sal en 90 g de agua → 10 % |
| % m/v | (g de soluto / mL de solución) × 100 | 5 g en 100 mL → 5 % |
| Molaridad (M) | moles de soluto / litros de solución | 0,5 mol en 0,25 L → 2 M |

Al diluir, los moles de soluto no cambian: C₁ · V₁ = C₂ · V₂. La solubilidad de la mayoría de los sólidos aumenta con la temperatura; la de los gases disminuye (por eso una gaseosa caliente pierde el gas más rápido).

## Gases
El DBA de 8.° dice que el estudiante «Comprende que el comportamiento de un gas ideal está determinado por las relaciones entre Temperatura (T), Presión (P), Volumen (V) y Cantidad de sustancia (n).» (DBA, pág. 28).
| Ley | Se mantiene constante | Relación |
|---|---|---|
| Boyle | T y n | P · V = constante (más presión, menos volumen) |
| Charles | P y n | V / T = constante (T en kelvin) |
| Gay-Lussac | V y n | P / T = constante |
| Gas ideal | — | P · V = n · R · T |

Siempre se trabaja con la temperatura en **kelvin**.

## Velocidad de reacción y equilibrio
- La velocidad aumenta con la temperatura, la concentración, la superficie de contacto (un sólido en polvo reacciona más rápido) y los **catalizadores** (que no se consumen). Los Estándares piden: «Identifico condiciones para controlar la velocidad de cambios químicos.» (pág. 140).
- En una reacción reversible, el **equilibrio** se alcanza cuando las velocidades directa e inversa son iguales (las concentraciones se mantienen, pero la reacción no se detiene).
- **Principio de Le Châtelier**: si se altera un sistema en equilibrio (concentración, presión, temperatura), este se desplaza para contrarrestar el cambio.

## Ácidos, bases y pH
El DBA de 9.° dice que el estudiante «Comprende que la acidez y la basicidad son propiedades químicas de algunas sustancias» (DBA, pág. 30) y las relaciona con su uso cotidiano.
- **Arrhenius**: el ácido libera H⁺ en agua; la base, OH⁻. **Brønsted-Lowry**: el ácido dona H⁺ y la base lo acepta.
- **pH** = −log [H⁺]. pH < 7 ácido, 7 neutro, > 7 básico. Cada unidad de pH es un factor de 10: un pH 3 es diez veces más ácido que un pH 4.
- Indicadores: papel tornasol, fenolftaleína, el repollo morado.

## Idea clave para la prueba
En gases, revise siempre las unidades (kelvin) y qué variable se mantiene constante. En equilibrio, recuerde que el sistema «se defiende» del cambio. Y en pH, que la escala es logarítmica.

{FUENTES}
""",
    },
    {
        'clave': 'qui07', 'seccion': 'disc_quimica', 'rutas': R, 'tema': 'Química orgánica y biomoléculas',
        'titulo': 'Química orgánica y biomoléculas',
        'resumen': 'El carbono, hidrocarburos, grupos funcionales, isomería, polímeros y moléculas de la vida.',
        'contenido': f"""
## Por qué el carbono
El carbono tiene 4 electrones de valencia: forma 4 enlaces covalentes, cadenas largas, ramificadas o cíclicas, y enlaces simples, dobles y triples. Por eso existen millones de compuestos orgánicos.

## Hidrocarburos
| Tipo | Enlace | Terminación | Ejemplo |
|---|---|---|---|
| Alcanos | Solo simples | -ano | Metano CH₄, propano C₃H₈ (gas de cilindro) |
| Alquenos | Al menos un doble | -eno | Eteno (etileno) C₂H₄ |
| Alquinos | Al menos un triple | -ino | Etino (acetileno) C₂H₂ |
| Aromáticos | Anillo bencénico | — | Benceno C₆H₆ |

## Grupos funcionales
Los Estándares de 10.° y 11.° piden: «Relaciono grupos funcionales con las propiedades físicas y químicas de las sustancias.» (pág. 140).
| Grupo | Fórmula | Ejemplo cotidiano |
|---|---|---|
| Alcohol | –OH | Etanol (bebidas, antiséptico) |
| Aldehído | –CHO | Formaldehído (formol) |
| Cetona | –CO– | Acetona (quitaesmalte) |
| Ácido carboxílico | –COOH | Ácido acético (vinagre) |
| Éster | –COO– | Aromas de frutas |
| Amina | –NH₂ | Presentes en proteínas y medicamentos |

**Isómeros**: compuestos con la misma fórmula molecular y distinta estructura (el etanol y el dimetil éter son C₂H₆O, con propiedades muy distintas).

## Biomoléculas
- **Carbohidratos**: energía (glucosa, almidón, celulosa).
- **Lípidos**: reserva de energía y membranas; no se disuelven en agua.
- **Proteínas**: cadenas de aminoácidos; enzimas, estructura, defensa.
- **Ácidos nucleicos**: ADN y ARN, información genética.

El DBA de 11.° propone clasificar compuestos orgánicos con pruebas químicas (como Benedict o Fehling para azúcares reductores) y explicar el comportamiento exotérmico o endotérmico de las reacciones.

## Polímeros y ambiente
Los plásticos son polímeros: muchas unidades (monómeros) repetidas. El polietileno se forma a partir del etileno. Su resistencia es útil y, a la vez, un problema ambiental: muchos tardan siglos en degradarse. Es un buen puente con la educación ambiental y el PRAE.

## Idea clave para la prueba
En orgánica, el **grupo funcional** decide las propiedades y las reacciones, más que el tamaño de la cadena. Y la química orgánica conecta con la salud, la alimentación, los combustibles y el ambiente: aprovéchelo en el aula.

{FUENTES}
""",
    },
    {
        'clave': 'qui08', 'seccion': 'disc_quimica', 'rutas': R, 'tema': 'Didáctica, laboratorio seguro y química ambiental',
        'titulo': 'Didáctica de la química, laboratorio seguro y química ambiental',
        'resumen': 'Los tres niveles de representación, ideas previas, seguridad en el laboratorio, química verde y evaluación.',
        'contenido': f"""
## Tres niveles que hay que conectar
| Nivel | Qué es | Ejemplo con la oxidación del hierro |
|---|---|---|
| Macroscópico | Lo que se ve y se mide | La puntilla se pone roja y se debilita |
| Submicroscópico | Partículas que lo explican | Átomos de hierro pierden electrones y se unen al oxígeno |
| Simbólico | Cómo se representa | 4Fe + 3O₂ → 2Fe₂O₃ |

Los estudiantes se pierden cuando el docente salta del nivel simbólico al macroscópico sin explicar el submicroscópico.

## Ideas previas frecuentes en química
- «Al quemarse, la materia desaparece» (se transforma en gases que no vemos).
- «Las partículas se dilatan o se derriten» (cambia su movimiento y separación, no su tamaño).
- «Disolver es lo mismo que fundir».
- «Lo químico es dañino y lo natural es bueno» (todo está hecho de sustancias químicas).

## Laboratorio seguro
- Bata, gafas de seguridad y guantes según la práctica; cabello recogido; nada de comida.
- Leer las etiquetas y los pictogramas de peligro del Sistema Globalmente Armonizado (SGA) antes de usar un reactivo.
- Agregar siempre el **ácido al agua**, nunca al revés, para evitar salpicaduras por el calor que se libera.
- Calentar los tubos apuntando lejos de las personas; oler por «abanicado».
- Residuos: no todo va al desagüe; separar y disponer según el tipo de residuo.
- Muchas prácticas se pueden hacer con materiales caseros (vinagre, bicarbonato, repollo morado, sal, azúcar) con menos riesgo y costo.

## Química y ambiente
Los Estándares de 10.° y 11.° piden: «Explico cambios químicos en la cocina, la industria y el ambiente.» (pág. 141). Temas que conectan con el PRAE: lluvia ácida, efecto invernadero, contaminación del agua por mercurio en la minería, tratamiento del agua potable, residuos plásticos. La **química verde** busca procesos que reduzcan o eliminen sustancias peligrosas.

## Evaluar en química
- Pedir explicaciones en los tres niveles, no solo la ecuación balanceada.
- Informes de laboratorio con pregunta, hipótesis, observaciones, análisis y conclusiones, y valoración de la seguridad.
- Problemas en contexto (etiquetas de productos, recetas, agua del municipio) en lugar de ejercicios sueltos.
- Todo se ajusta al SIEE y a la escala nacional del Decreto 1290 de 2009.

## Idea clave para la prueba
Prefiera las opciones que conectan lo observable con su explicación en partículas y su representación simbólica, que cuidan la seguridad y que relacionan la química con problemas reales del entorno.

{FUENTES} · [Decreto 1290 de 2009 en Normas](/concurso/normas/decreto-1290-2009/)
""",
    },
]
