/* Plan de entrenamiento del entrenador de ajedrez de mcolegio.
   Cuatro etapas, seis sesiones cada una (unos 30 a 45 minutos por sesión; dos o tres sesiones por semana).
   Cada actividad es una de:
     {ap: 'id'}       abre una apertura o defensa del repertorio
     {ej: 'Tema'}     abre los ejercicios de ese tema
     {pr: 'Título'}   muestra un principio en el tablero
     {t: 'texto'}     tarea para hacer en el tablero libre, contra alguien o en casa */
(function (raiz) {
    'use strict';
    const etapas = [
        {id: 'iniciacion', nombre: 'Etapa 1 · Iniciación', color: '#2b8a3e',
         meta: 'Mover bien todas las piezas, conocer el jaque y el mate, y no dejar piezas sin defensa.',
         sesiones: [
             {id: 'p1', titulo: 'El tablero y las piezas', objetivo: 'Reconocer filas, columnas y diagonales, y cómo se mueve cada pieza.',
              actividades: [
                  {t: 'En el tablero libre, mueva cada pieza por todo el tablero. Diga en voz alta las casillas por donde pasa (e4, d5…).'},
                  {t: 'Valor de las piezas: peón 1, caballo 3, alfil 3, torre 5, dama 9. El rey no se cambia por nada.'},
                  {pr: 'Tome el centro'}]},
             {id: 'p2', titulo: 'Jaque, mate y ahogado', objetivo: 'Diferenciar el jaque, el jaque mate y el rey ahogado (tablas).',
              actividades: [
                  {ej: 'Mate en 1'},
                  {t: 'Tres maneras de salir del jaque: mover el rey, tapar el jaque o capturar la pieza que da jaque. Busque las tres en una partida.'}]},
             {id: 'p3', titulo: 'Jugadas especiales', objetivo: 'Enroque, captura al paso y coronación.',
              actividades: [
                  {pr: 'Enróquese pronto'},
                  {t: 'En el tablero libre: enroque corto y largo con blancas y con negras. ¿Cuándo no se puede enrocar? (rey en jaque, rey o torre ya movidos, casillas atacadas).'},
                  {t: 'Corone un peón llevándolo hasta la última fila. Casi siempre conviene pedir dama.'}]},
             {id: 'p4', titulo: 'No deje piezas sin defensa', objetivo: 'Antes de cada jugada, revisar qué piezas quedan atacadas.',
              actividades: [
                  {ej: 'Pieza sin defensa'},
                  {pr: 'Piense en el plan del rival'},
                  {t: 'Juegue una partida lenta. Antes de cada jugada pregúntese: ¿qué ataca la jugada del rival? ¿qué piezas mías quedaron solas?'}]},
             {id: 'p5', titulo: 'Los primeros mates', objetivo: 'Dar mate con dama y rey, y con torre y rey.',
              actividades: [
                  {pr: 'Mate con dama y rey'},
                  {pr: 'Mate con torre y rey'},
                  {t: 'En el tablero libre deje solo los dos reyes y una dama blanca. Dé mate en menos de 10 jugadas. Repita con una torre en lugar de la dama.'}]},
             {id: 'p6', titulo: 'Una apertura para empezar', objetivo: 'Abrir la partida con un plan sencillo y defenderse del mate del pastor.',
              actividades: [
                  {ap: 'contra_pastor'},
                  {ap: 'italiana'},
                  {pr: 'Desarrolle caballos y alfiles'}]},
         ]},
        {id: 'basico', nombre: 'Etapa 2 · Básico', color: '#1971c2',
         meta: 'Ganar material con táctica sencilla, jugar las aperturas con ideas y saber los finales de peones más importantes.',
         sesiones: [
             {id: 'p7', titulo: 'La horquilla', objetivo: 'Atacar dos piezas a la vez con un caballo, un peón o la dama.',
              actividades: [
                  {ej: 'Horquilla'},
                  {ej: 'Ataque doble'},
                  {t: 'Busque en sus partidas una jugada en la que una pieza suya atacó dos piezas del rival. ¿La aprovechó?'}]},
             {id: 'p8', titulo: 'La clavada y la ensartada', objetivo: 'Usar las líneas: una pieza no se puede mover porque deja al rey o a otra pieza valiosa.',
              actividades: [
                  {ej: 'Clavada'},
                  {ej: 'Ensartada'},
                  {ej: 'Rayos X'}]},
             {id: 'p9', titulo: 'El ataque descubierto', objetivo: 'Mover una pieza para que otra, que estaba detrás, ataque.',
              actividades: [
                  {ej: 'Ataque descubierto'},
                  {t: 'En el tablero libre arme una posición con su alfil detrás de su caballo, apuntando a la dama rival. Mueva el caballo con jaque.'}]},
             {id: 'p10', titulo: 'Finales de peón: la oposición', objetivo: 'Saber cuándo un rey y un peón le ganan al rey solo.',
              actividades: [
                  {pr: 'La oposición'},
                  {pr: 'La regla del cuadrado'},
                  {t: 'En el tablero libre deje rey y peón contra rey. Juegue las dos posiciones (con el rey delante del peón y detrás) y vea cuál gana.'}]},
             {id: 'p11', titulo: 'Repertorio con blancas', objetivo: 'Aprender una apertura de blancas jugada por jugada y su plan.',
              actividades: [
                  {ap: 'italiana'},
                  {ap: 'londres'},
                  {t: 'Practique la línea hasta llegar al nivel 2. El entrenador se la vuelve a mostrar en los próximos días.'}]},
             {id: 'p12', titulo: 'Repertorio con negras', objetivo: 'Tener una respuesta segura contra 1.e4 y otra contra 1.d4.',
              actividades: [
                  {ap: 'escandinava'},
                  {ap: 'eslava'},
                  {pr: 'No saque la dama muy pronto'}]},
         ]},
        {id: 'intermedio', nombre: 'Etapa 3 · Intermedio', color: '#e8590c',
         meta: 'Calcular combinaciones de dos jugadas, hacer planes en el medio juego y conocer aperturas más ricas.',
         sesiones: [
             {id: 'p13', titulo: 'Mates en dos jugadas', objetivo: 'Calcular la jugada del rival antes de jugar: jaques, capturas y amenazas.',
              actividades: [
                  {ej: 'Mate en 2'},
                  {t: 'Método para calcular: 1) mire todos los jaques, 2) todas las capturas, 3) todas las amenazas. En ese orden.'}]},
             {id: 'p14', titulo: 'Casillas fuertes y columnas abiertas', objetivo: 'Llevar las piezas a donde más trabajan.',
              actividades: [
                  {pr: 'Un caballo en casilla fuerte'},
                  {pr: 'Torres en la columna abierta'},
                  {pr: 'Conecte las torres'}]},
             {id: 'p15', titulo: 'La apertura española', objetivo: 'Entender una apertura de juego largo y sus planes.',
              actividades: [
                  {ap: 'espanola'},
                  {ap: 'escocesa'}]},
             {id: 'p16', titulo: 'Defensas con contraataque', objetivo: 'Responder a 1.e4 buscando ganar, no solo igualar.',
              actividades: [
                  {ap: 'siciliana'},
                  {ap: 'francesa'},
                  {ap: 'caro_kann'}]},
             {id: 'p17', titulo: 'Finales de torre', objetivo: 'Las torres van detrás de los peones pasados; el rey se activa.',
              actividades: [
                  {pr: 'Torres detrás de los peones pasados'},
                  {pr: 'El rey se activa en el final'},
                  {t: 'En el tablero libre: torre y peón de cada lado. Juéguelo contra alguien y anote quién activó primero el rey.'}]},
             {id: 'p18', titulo: 'Repaso de táctica', objetivo: 'Resolver todos los ejercicios sin pistas.',
              actividades: [
                  {ej: 'Horquilla'}, {ej: 'Clavada'}, {ej: 'Mate en 2'},
                  {t: 'Rete a alguien a resolver los ejercicios más rápido. Gana quien use menos pistas.'}]},
         ]},
        {id: 'avanzado', nombre: 'Etapa 4 · Avanzado', color: '#862e9c',
         meta: 'Jugar partidas completas con plan, analizar los propios errores y preparar torneos escolares.',
         sesiones: [
             {id: 'p19', titulo: 'Gambitos y juego posicional', objetivo: 'Ceder un peón por tiempo y entender la lucha por el centro.',
              actividades: [
                  {ap: 'gambito_dama'},
                  {ap: 'india_rey'}]},
             {id: 'p20', titulo: 'Analizar mis partidas', objetivo: 'Encontrar el momento en que la partida cambió.',
              actividades: [
                  {t: 'Anote una partida completa (planilla de anotación). Después, en el tablero libre, repítala y marque: la jugada que perdió material, la que no vio el rival y la mejor jugada suya.'},
                  {t: 'Escriba en una frase qué aprendió de esa partida.'}]},
             {id: 'p21', titulo: 'Planes según los peones', objetivo: 'La estructura de peones dice dónde atacar.',
              actividades: [
                  {t: 'Regla: se ataca en el lado del tablero hacia donde apuntan los peones. Revise el plan de la francesa y de la india de rey.'},
                  {ap: 'francesa'},
                  {ap: 'india_rey'}]},
             {id: 'p22', titulo: 'El reloj y la partida de torneo', objetivo: 'Repartir el tiempo y jugar con calma.',
              actividades: [
                  {t: 'Juegue tres partidas con reloj (10 minutos cada uno). Anote cuánto tiempo le quedó en cada una.'},
                  {t: 'Rutina de torneo: escriba la jugada, revise las amenazas del rival, mire jaques y capturas, y solo entonces mueva.'}]},
             {id: 'p23', titulo: 'Repaso del repertorio', objetivo: 'Llevar todas sus aperturas al nivel 4 o 5.',
              actividades: [
                  {t: 'Abra «Aperturas y defensas» y practique las que tengan la marca «Para repasar hoy».'},
                  {ap: 'italiana'}, {ap: 'siciliana'}, {ap: 'eslava'}]},
             {id: 'p24', titulo: 'Mini torneo de la clase', objetivo: 'Aplicar todo en partidas reales y enseñar a otro.',
              actividades: [
                  {t: 'Organice con la clase un torneo de 4 rondas (sistema suizo: en cada ronda juegan entre sí quienes llevan los mismos puntos).'},
                  {t: 'Enséñele a un compañero de la etapa 1 una de las jugadas especiales o un mate básico.'}]},
         ]},
    ];

    const lecturas = [
        {titulo: 'Aprender a jugar paso a paso (gratis, de código abierto)', url: 'https://lichess.org/learn'},
        {titulo: 'Práctica de finales y táctica (gratis)', url: 'https://lichess.org/practice'},
        {titulo: 'Clásicos de dominio público: «Fundamentos del ajedrez» de Capablanca y el «Manual de ajedrez» de Lasker (búsquelos en bibliotecas digitales)', url: 'https://www.gutenberg.org/ebooks/search/?query=chess'},
    ];

    raiz.PLAN_AJEDREZ = {etapas, lecturas};
})(typeof window !== 'undefined' ? window : globalThis);
