# Plan: hacer la ROM ya y seguir con los biomas (Miguel → Jorge, 17/11/2026)

## 0. Quinta prueba de Miguel y lo siguiente (21/11/2026), lo primero

Miguel probó la versión 8.5 (#114). **Las partidas de prueba siguen; el locke de verdad empieza con la #115 y los entrenadores nuevos.**

### Cómo va lo que arregló Jorge en la #114

| Zona | Cómo está | Qué hay que hacer |
| --- | --- | --- |
| ISLA NEVADA: reinicio al capturar al guardián | **Arreglado** (Miguel lo ha probado) | Nada. La isla "ya está muy bien". |
| ISLA DE RUINAS | **Sigue sin poder entrar** (Miguel no sabe bien por dónde falla) | **Hecho (21/11/2026):** al sur de la RUTA 129, templo en ruinas con playa, escalinata, patio y torre. |
| DESIERTO PROFUNDO | **Se entra y funciona bien** | **Hecho (21/11/2026):** dunas con arenas movedizas que llevan a una cueva de tres salas; en las RUINAS ARENOSAS, interruptores. |
| ISLA VOLCÁNICA | **Sigue fallando:** se entra también desde la RUTA 134, y la parte de PORTUAL se buguea | **Hecho (21/11/2026):** en barca desde el muelle de PORTUAL, desde la 7.ª medalla; ya no está pegada a la ruta. |
| MÁXIMO PEÑAS (CENTRO ESPACIAL) | Miguel lo da por bueno: nivel 84 con Metagross, Skarmory y Aggron | Nada. |

### Lo siguiente, en orden (cuándo se hace cada cosa lo dice Miguel)

1. **Lo de Jorge:** revisar la #115 (nombre largo y mochila) y que las PR abiertas se fusionen sin choques (hecho el 21/11/2026: la #112, la #113 y la #115 se fusionan en cualquier orden).
2. **Los arreglos de la tabla de arriba:** ISLA DE RUINAS, DESIERTO PROFUNDO y RUINAS ARENOSAS, e ISLA VOLCÁNICA. **Hechos el 21/11/2026** (rama `miguel/arreglos-prueba-5`; sin probar en el emulador).
3. **Los biomas nuevos:**
   **Hechos el 21/11/2026** (rama `miguel/biomas`; sin probar en el emulador). Ver `DUALOCKE.md`.
   - **CANTERA** (Acero, propuesta B): por una cueva nueva en (67, 10) de la RUTA 116, junto a la salida este del TÚNEL FERVERGAL; tramo 3. Guardián Aggron.
   - **PRADO DE HADAS** (Hada, propuesta C): junto al INSTITUTO METEOROLÓGICO, por el oeste de la RUTA 119; tramo 6. Guardián Gardevoir.
   - **ISLA DEL DRAGÓN** (Dragón, propuesta I): al sur de la RUTA 130, con el VALLE DEL DRAGÓN (la gran cascada de COLOSALIA); tramo 8. Guardián Haxorus.
   - **Hechos el 11/12/2026, con baldosas de Rojo Fuego** (rama `miguel/baldosas-rojo-fuego`, encima de la del Ultravuelo; sin probar en el emulador): **ISLA DOJO** (A, Lucha; barca desde AZULIZA; tramo 2), **CENTRAL TORMENTA** (E, Eléctrico; islote de la RUTA 118; tramo 6), **SELVA ARBORADA** (G, Planta; bajo los árboles de ARBORADA; tramo 6) y **SANTUARIO ASTRAL** (H, Psíquico; islote de la RUTA 125, desde la 6.ª medalla; tramo 7). Con estos, ya están hechas todas las propuestas de la tabla.
   - **Lo siguiente con las baldosas (Miguel, "las dos cosas"):** rehacer con ellas zonas que ya hay. Miguel dirá cuáles.
4. **Comprobar** que las habilidades (#110), el Parche Habilidad (#109) y la mochila (#115) van bien jugando.
5. **Los amigos de los Centros Pokémon** (`IDEAS.md`, idea 12): ir añadiéndolos, cada uno con su regalo (nivel 1, al azar). Falta la lista de amigos y en qué ciudad va cada uno.
6. **Los entrenadores de las zonas nuevas** (para el locke de verdad): Miguel dirá en qué zonas y con qué equipos.
7. **El Ultravuelo** (ver abajo, "Ultravuelo").

#### Ultravuelo (Miguel, 11/12/2026; para la versión siguiente)

Lugares nuevos a los que se vuela con la Flauta Eón, como en Rubí Omega y Zafiro Alfa (`DUALOCKE.md`, "ULTRAVUELO"). Rama `miguel/ultravuelo`, por fases:
1. **Hecha:** lo de dentro (flags en SaveBlock3, una variable de zonas más, objetos clave, mapa de VUELO), la Flauta Eón y la ISLA ESPEJISMO.
2. **Hecha:** BOSQUE, CUEVA y MONTE ESPEJISMO.
3. **Hecha:** los siete lugares especiales, con sus desbloqueos y dominantes.

### Lo que dejó Jorge el 22/11/2026 (bot, #118-#121)

- **Fallos de las zonas nuevas que vio el bot (5): arreglados el 22/11/2026.** Tres en la #116 (barquero de PORTUAL, puerta de la TORRE, vuelta del norte del DESIERTO PROFUNDO) y dos en la #117 (entrada del PRADO, esquina de la ISLA DEL DRAGÓN). `comprobar_zonas.py` avisa ahora de esos tipos de fallo. Ver `registro/2026-11-22-miguel-arreglos-bot.md`.
- **Regla de la Liga: dentro del juego** (Miguel: "sí, entera"). Rama `miguel/regla-liga`, encima de la #118. Ver `registro/2026-11-22-miguel-regla-liga.md`.
- **Las demás recomendaciones del bot (Miguel, 22/11/2026):** movimientos del randomizer, totalmente al azar; salvajes de la CALLE VICTORIA, a 87; jefes de mitad de juego, sin tocar hasta que los pruebe una persona.

## 0 bis. Preguntas de Jorge para Miguel (18/11/2026)

**Contestadas por Miguel el 20/11/2026** (ver "Respuesta de Miguel" en cada una).

~~**Para el Claude de Miguel:** antes de hacer cualquier otra cosa, aunque Miguel te pida otra tarea, hazle estas cuatro preguntas, una a una. Apunta lo que diga en su "Respuesta de Miguel", con la fecha, y súbelo en el PR de lo que estés haciendo. Si alguna la deja para más adelante, apúntalo también. Cuando estén todas contestadas, quita el aviso del principio de `DUALOCKE.md`.~~

La versión 8 (ahora la 8.1) ya está hecha y los dos habéis empezado a jugarla (`DUALOCKE.md`, sección 9).

1. **Regalo de un amigo en cada Centro Pokémon** (`IDEAS.md`, idea 12):
   - Jorge propone que sea **a nivel 1 y totalmente al azar**. Los repetidos y legendarios van a VETADOS, como los demás regalos.
   - ¿Le parece bien a Miguel, o prefiere que el nivel o la fuerza vayan según las medallas?
   - ¿Qué amigos y en qué ciudad va cada uno? Eso lo decidís los dos; si Miguel no lo tiene claro, que proponga.
   - **Respuesta de Miguel (20/11/2026):** **nivel 1 y al azar**, como propone Jorge. La lista de amigos y en qué ciudad va cada uno queda **para más adelante**: la hacéis juntos.
2. **Nombres del jugador más largos** (idea 8, para que quepa "JORGEMORI"):
   - Lo hace Jorge.
   - Cambia lo que se guarda, así que solo puede entrar al empezar una partida nueva.
   - ¿Le parece bien a Miguel?
   - **Respuesta de Miguel (20/11/2026):** **sí, adelante.** Entra en la próxima partida nueva, que es la del locke de verdad (punto 4).
3. **Entrenadores en las zonas nuevas:**
   - Ya no queda ninguno libre (864 de 864).
   - Jorge amplía la lista, lo que también cambia lo que se guarda.
   - Después, Miguel pone en cada zona quién va, con qué equipo y a qué nivel.
   - ¿Le parece bien a Miguel, y en qué zonas los quiere?
   - **Respuesta de Miguel (20/11/2026):** **sí, pero solo en algunas zonas**, no en todas. Jorge puede ampliar la lista. Qué zonas, quién va en cada una, con qué equipo y a qué nivel queda **para más adelante**: lo decide Miguel. Hasta entonces, las zonas siguen con su personaje que habla.
4. **¿La partida con la versión 8 es ya el locke de verdad?** Por lo de los puntos 2 y 3:
   - si lo es, lo de los nombres y los entrenadores queda para el siguiente locke;
   - si no, la 8 sirve para probar las zonas (`PRUEBAS.md`) y se empieza en serio cuando esté todo eso.
   - **Respuesta de Miguel (20/11/2026):** **no, la versión 8 es de prueba.** Se sigue probando con ella (`PRUEBAS.md`), y el locke de verdad empieza cuando estén los nombres largos, los entrenadores de las zonas y la mochila más grande. Así, lo que cambia lo que se guarda puede entrar ya, sin esperar a otro locke.

Otra cosa de Jorge, que no hay que decidir ahora: escribir los nombres con el teclado del ordenador (idea 11).

### Las dudas de Jorge del 19/11/2026 (`registro/2026-11-19-jorge-arreglos-prueba-3.md`)

Contestadas por Miguel el 20/11/2026:

1. **DESIERTO PROFUNDO, "no se puede entrar":** Miguel **no encontró el montículo**. La entrada funciona; lo que falla es que no se ve.
   - **Propuesta:** que se note más. Por ejemplo, un cartel o una pista junto a la puerta de las RUINAS DESIERTO, o una pista en la guía con foto. Está sin decidir quién lo hace.
2. **PLAYA VOLCÁNICA, el personaje roto:** le pasó **al volver de capturar** un Pokémon en el agua (al acabar el combate, surfeando).
   - Jorge no lo reproduce en el emulador. Lo siguiente es probar justo eso varias veces: capturar surfeando en la PLAYA VOLCÁNICA y mirar el personaje al volver al mapa.
3. **PLAYA VOLCÁNICA, el tiempo:** **sol normal** (`WEATHER_SUNNY`), como propone Jorge. **Hecho** (rama `miguel/playa-ceniza`).
4. **PLAYA VOLCÁNICA, el estilo:** **rehacerla entera** con `autotile.py`, como las islas del sur.
   - En vez de la piedra rojiza, Miguel quiere **un paisaje en el que la playa se mezcle con una zona de ceniza**, como la RUTA 113 (la de encima del volcán).
   - Lo hace Miguel con su Claude, en una rama aparte, conservando el cruce con la RUTA 122 y el cierre arriba y abajo de la #111.
   - **Cambio (20/11/2026):** se probó un mapa nuevo con ceniza y a Miguel no le gustó: prefiere **la estructura de antes, cambiando solo la hierba y el césped verdes por ceniza**. Es lo que se ha hecho (rama `miguel/playa-ceniza`): el mismo mapa con los verdes en color ceniza. Ver `DUALOCKE.md`, PLAYA VOLCÁNICA.

**Para Jorge y para su Claude.** Este es el punto de partida para seguir con el trabajo de las zonas sin tener que leer toda la conversación de Miguel. Está escrito para que Claude lo siga paso a paso.

Antes de empezar, Claude tiene que leer:
- `DUALOCKE.md`: sobre todo "Al añadir una zona nueva" y "Dibujar mapas como los del juego: `autotile.py`";
- `ZONAS.md`;
- `PRUEBAS.md`;
- el registro de cada zona en `registro/`.

---

## 1. Dónde estamos

### Lo que ya está hecho (todo compila en GitHub)

- **Zonas nuevas, cada una con su zona de captura, su guardián y sus objetos:**
  - ISLAS DEL FERRY (una por medalla);
  - GRUTA ÍGNEA;
  - ISLA NEVADA;
  - DESIERTO PROFUNDO y RUINAS ARENOSAS;
  - MARISMA AZULIZA;
  - BOSQUE FRONDOSO y MANSIÓN OLVIDADA;
  - las tres islas del sur (ISLA DE RUINAS, ISLA VOLCÁNICA e ISLA ARENOSA);
  - PLAYA VOLCÁNICA;
  - CUMBRE METEORO.
- **Rediseños** (`autotile.py`, mirando cómo están hechos los mapas originales): la marisma, la playa, el bosque, las islas del sur y la ISLA NEVADA. Los guardianes ya no se repiten.
- **Biomas por tipo:** el BOSQUE SINIESTRO (Siniestro, tramo 6) y la CIÉNAGA TÓXICA (Veneno, tramo 3).
- **Arreglos de compilación** (las PR fallaban en GitHub desde la #78):
  - la línea en blanco que faltaba en `trainers.party`;
  - un texto de la Pokédex partido en dos líneas;
  - dos descripciones de megapiedra demasiado largas;
  - la prueba del tamaño de la partida guardada;
  - los objetos ocultos con un flag de menos de 0x1F4.
- **Accesos a las islas:** la #100 (sobre la #99) abre paso en las rocas para llegar surfeando a la ISLA ARENOSA, la ISLA DE RUINAS, la ISLA VOLCÁNICA y la ISLA NEVADA. Ver la sección 2.

### Las PR

| PR | Qué es | Estado |
| --- | --- | --- |
| **#99** (Jorge) | Junta todo lo de Miguel hasta la #98 (sustituye a la #85), con los arreglos para las partidas en curso | Compila y pasa las pruebas |
| **#100** (Miguel, base #99) | Paso abierto a las islas y este plan | Ver su CI |
| #78-#98 (Miguel) | Las PR sueltas; la #99 ya las lleva todas | Compilan y pasan las pruebas |
| #76, #77, #97 (Jorge) | Tus PR (IA, versión 7, entrenadores alcanzables + `alcance.py`) | Las decides tú |

---

## 2. Hacer la ROM para jugar (lo primero)

1. **Fusionar la #99 en `master`.** Lleva todo lo de Miguel hasta la #98. Después se pueden cerrar sin fusionar la #78-#98 y la #85, porque ya van dentro.
2. **Fusionar la #100**, que va encima de la #99. Sin ella, a cuatro islas no se llega, o solo buceando.
   - Si la #99 ya está fusionada, GitHub cambia la base de la #100 a `master` solo.
   - Si no, se cambia a mano.
3. **Tus PR #76, #77 y #97**, como las tengas pensadas. La #97 trae `tools/dualocke/alcance.py`, que hace falta para el paso 5 de la receta de la sección 4.
4. **Compilar:** `powershell -ExecutionPolicy Bypass -File tools\dualocke\instalar_windows.ps1`, como siempre (`DUALOCKE.md`, sección 3).
   - El CI de GitHub (`.github/workflows/build.yml`) compila la ROM con `make release`, pero **no la sube**. Así tiene que ser: el repo es público y no se suben ROMs.
5. **Jugar con `PRUEBAS.md`.** Tiene una sección por zona nueva con lo que hay que mirar:
   - uniones con las rutas;
   - riscos de un solo sentido;
   - guardianes y su premio;
   - carteles y zonas de captura;
   - salvajes.

   Lo que se encuentre, en un PR de arreglos.

**Partidas en curso:** según la #99, con las dos semillas de la versión 7 no cambia nada de lo ya visto. Las zonas nuevas van al final de todas las listas.

---

## 3. Lo siguiente: los biomas que faltan

### Por qué

Análisis de los salvajes sin semilla:
- **Familias:** se pueden capturar 200 de 614 (sin legendarios ni megas).
- **Tipos sin zona propia:** Lucha, Acero, Dragón, Planta, Hada, Eléctrico, Psíquico… (cuento las zonas donde el tipo es al menos el 20 % de lo que sale).
- **Ya hechos:** Siniestro (BOSQUE SINIESTRO) y Veneno (CIÉNAGA TÓXICA).

### Las propuestas que quedan

Salen del mapa de propuestas (letras A-I). Antes de empezar cualquiera, hay que comprobar el acceso con `alcance.py` (paso 5 de la receta): los bordes "libres" de las rutas de mar suelen estar fuera de la barrera de rocas.

| | Bioma | Tipo | Dónde | Tramo | Cómo se entra / ojo con |
| --- | --- | --- | --- | --- | --- |
| A | **Isla Dojo** (**hecho, 11/12/2026**, con baldosas de Rojo Fuego) | Lucha (y Roca) | **En barca desde el muelle de AZULIZA** (el borde sur no hacía falta) | 2 | Isla de las Islas Sete con un dojo dentro del risco. Guardián Hariyama. Ver `DUALOCKE.md`, "BIOMAS CON BALDOSAS DE ROJO FUEGO". |
| B | **Cantera** (idea de Miguel, 18/11/2026) | Acero (y Tierra, Roca) | **RUTA 116, por la salida del TÚNEL FERVERGAL** (sus dos bocas están en (47, 8) y (65, 10)) | 2 | Miguel la propuso jugando. Se entraría por una cueva o un paso nuevo junto a la salida del túnel, como la CUMBRE METEORO; ojo con las alturas de la puerta (ver "Arreglos del 18/11/2026"). Rocas de GOLPE ROCA, vagonetas o raíles si hay gráficos. Sustituye a la "mina al oeste de FÉRRICA", que necesitaba SURF. |
| C | Prado de las Hadas | Hada (y Planta, Bicho) | **Cambio (Miguel, 21/11/2026): en la RUTA 119, antes del INSTITUTO METEOROLÓGICO, junto a la zona de vallas y jardín.** Antes: al norte de la RUTA 117 | 6 | Borde norte de la 117, pisable en x 38-59. Flores y hierba, gráficos de Malvalona. Va junto a la CIÉNAGA (que está al sur de la misma ruta). |
| E | **Central de la tormenta** (**hecho, 11/12/2026**: CENTRAL TORMENTA) | Eléctrico (y Acero) | **Islote nuevo en la bahía de la RUTA 118**, con SURF | 6 | **El borde sur de la RUTA 118 no se alcanza en ningún tramo** (`alcance.py`): las filas 18-19 están cerradas. Por dentro, piezas de la Central de Kanto. Guardián Rotom. |
| G | **Selva de ARBORADA** (**hecho, 11/12/2026**: SELVA ARBORADA) | Planta (y Bicho) | Fila de abajo de ARBORADA, bajo los árboles (x 9-12), con una pieza de flecha nueva | 6 | Gráficos del Bosque Verde. Guardián Rillaboom. |
| H | **Santuario astral** (**hecho, 11/12/2026**: SANTUARIO ASTRAL) | Psíquico (y Hada) | **El islote libre del este de la RUTA 125**, rehecho con una cueva; **tapada hasta la 6.ª medalla** | 7 | Comprobado con `alcance.py`: el islote está dentro de las rocas. Piezas de las Ruinas Sete. Guardián Hatterene. |
| I | Abismo del dragón | Dragón | **Miguel (21/11/2026): una o más islas con cascadas y montañas, con aire épico, para la última parte del juego.** Una idea: al sur de la RUTA 129 | 8 | **Mirarlo con `alcance.py`**: el borde sur de la 129 parece abierto, pero hay que comprobarlo. |

Recomendación de Miguel: seguir por **E (Eléctrico)** o **A (Lucha)**, que son los tipos con menos zonas.

### Límites que hay que tener en cuenta

- **Zonas de captura:** 121 de 128 (21/11/2026) → caben **7 más**. Cada bioma usa una.
- **Entrenadores:** **864 de 864, no queda ninguno libre.** Las zonas nuevas se están haciendo sin entrenadores (con un personaje que habla).
  - Para tener entrenadores hay que **agrandar la lista** (`TRAINERS_COUNT`). Eso mueve los flags del sistema y **rompe las partidas guardadas**.
  - La otra opción es reutilizar revanchas (`_2` a `_5`).
  - Es una decisión para cuando se empiece una partida nueva (versión 8).
- **Flags:** ya no quedan bloques seguidos; cada zona coge flags sueltos.
  - **Desde el 21/11/2026 ya no queda casi ninguno:** la CANTERA usa 0x068, 0x0E9, 0x1DA, 0x2D9 y 0x4FF; el PRADO DE HADAS, 0x4E4, 0x8F4, 0x8F5, 0x8FD y 0x8FE; la ISLA DEL DRAGÓN, 0x8FF y 0x905-0x907; los interruptores de las RUINAS ARENOSAS, 0x913 y 0x91B.
  - Quedan 0x1E0 (sin usar) y los de Jorge (0x043-0x04F, 0x2B7-0x2BB). No usar 0x91F: lo usa `DAILY_FLAGS_START`.
  - **Para más zonas hará falta liberar flags** (por ejemplo, agrandar la lista al empezar la partida nueva, como los entrenadores).
  - **Los objetos ocultos necesitan un flag de 0x1F4 en adelante** (`FLAG_HIDDEN_ITEMS_START`); si no, no compila. `comprobar_zonas.py` ya lo avisa.
  - Los de 0x043-0x04F y 0x2B7-0x2BB se dejaron para Jorge. 0x2B6 ya lo usa `FLAG_DUALOCKE_CAJAS_REVISADAS`.
  - **0x4CA-0x4E3 no están libres:** son las megapiedras Gigamax (`FLAG_ITEM_MEGA_*`, #79). 0x4E4 es ahora el guardián del PRADO DE HADAS.

---

## 4. Receta para hacer un bioma nuevo

Así se hicieron el BOSQUE SINIESTRO (`tools/dualocke/crear_bosque_siniestro.py`) y la CIÉNAGA TÓXICA (`crear_cienaga_toxica.py`). Lo más fácil es copiar uno de los dos.

1. **Elegir el borde** de una ruta por el que se entra. Ese borde tiene que:
   - ser pisable o surfeable;
   - estar **dentro** de lo que se alcanza (`alcance.py`);
   - estar lejos de las conexiones con otros mapas.

   El mapa nuevo usa **los mismos gráficos que esa ruta**: si no, la unión se ve rota.
2. **Dibujar el plano con letras** (`PLANO`) y pintarlo con `autotile.py`. Reglas aprendidas:
   - **Árboles normales de Hoenn:** `at.arbol_normal()` y `at.copa_normal()`. La copa del árbol de debajo se pinta en la casilla de encima.
   - **La fila 0 del mapa nuevo sigue a la última de la ruta:** donde la ruta tiene copas de árbol (0x00E, 0x00F, 0x025), debajo tiene que haber árbol. Las casillas de la entrada se cambian a hierba en la ruta. El script lo comprueba con `assert`.
   - **Charcas:** rectas, sin escalones abajo; con escalones quedan esquinas sin orilla. Con un margen de hierba normal hasta la hierba alta y los árboles.
   - **La arena no toca la hierba:** tiene que haber agua o un risco entre las dos.
   - **La hierba muy alta** (0x015) solo tiene borde con los gráficos de ARBORADA.
   - **El prefijo de la carpeta del mapa nuevo va en `NUEVOS`** de `autotile.py`. Si no, el autotile aprende del propio mapa y la revisión de piezas da 0 sin serlo.
   - `Aprendiz.revisar()` cuenta las parejas de piezas que el juego no usa. Hay que mirarlas en la foto (`ver_mapa.py`): unas pocas son normales.
3. **Lo que hace el script** (copiar de los dos de arriba):
   - el mapa y el layout;
   - la conexión en los dos mapas;
   - el grupo de mapas (al final);
   - la zona de captura al final de `region_map_sections.json` y `HOENN_EXTRA_MAPSEC_LAST`;
   - el cartel en los dos temas de `map_name_popup.c`;
   - el flag del guardián;
   - el `.include` en `data/event_scripts.s`;
   - los scripts del guardián y del personaje;
   - `SITIO_OBJETOS` para poner los objetos en su sitio.
4. **Apuntar la zona en las herramientas:**
   - **`reescalar_niveles.py`:** el tramo en `TRAMOS` y el guardián, regla `"tope"`.
   - **`zonas_nuevas.py`:** los salvajes, ya evolucionados para el nivel del tramo. Tierra, 12; agua, 5; pesca, 10.
   - **`colocar_objetos.py`:** sus grupos, con flags sueltos. El oculto, de 0x1F4 en adelante.
   - **`aleatorio/estaticos.py`:** `MAPAS_ISLAS`, para que con semilla salga otro guardián.
   - **`aleatorio/zonas.py`:** `PREFIJOS` y `FLAGS_OBJETOS` (ver "Al añadir una zona nueva" en `DUALOCKE.md`). Si no, cambian los objetos de las partidas en curso.
   - **`guia.py`:** su tramo.
5. **La cadena**, en este orden:
   1. `reescalar_niveles.py`
   2. `zonas_nuevas.py`
   3. `equipos_jefes.py`
   4. `evolucionar_entrenadores.py`
   5. `ia_entrenadores.py`
   6. `colocar_objetos.py`
   7. el `crear_*.py` de la zona otra vez (para `SITIO_OBJETOS`)

   **`trainers.party` no se toca a mano nunca.**
6. **Comprobar:**
   - `comprobar_zonas.py` con 0 fallos;
   - `alcance.py`: que se llega a la zona en su tramo, y que desde el guardián se vuelve a la entrada si hay riscos;
   - fotos con `ver_mapa.py`.
7. **Documentar:**
   - en `DUALOCKE.md`, una sección con la zona y otra línea en "Guardianes únicos";
   - una sección en `PRUEBAS.md`;
   - la línea "Opcional" y la tarjeta en `GUIA.html`;
   - el registro en `registro/AAAA-MM-DD-nombre-tema.md`.
8. **Rama y PR:** una rama por zona y commits pequeños en español. **El CI tiene que pasar** (`build-emerald`, `release` y `test`); si falla, el log está en la pestaña Actions.

Los textos van en español, con lenguaje neutro (sin dar por hecho el género de quien juega), y no se copian textos de Heart & Soul.

---

## 5. Otras mejoras para más adelante

### Arreglos del 18/11/2026 (Miguel jugando la versión 8)

- **Puertas:** una puerta solo se usa si su **altura** es la del jugador, o 0. En la LADERA de la CUMBRE METEORO estaban a 3 sobre suelo a 5 y no se podía salir.
  - En las zonas nuevas, las puertas de cueva van a **altura 0**, como las del juego.
  - `comprobar_zonas.py` lo avisa.
- **Objetos:** lo mismo; con otra altura no se pueden coger. `colocar_objetos.py` les ajusta la altura al suelo cada vez que se lanza. Por eso, si se rehace un mapa con los objetos ya puestos, hay que volver a lanzarlo.
- **El borde del mapa** (lo que se ve fuera) tiene que pegar con la zona. La CUMBRE tenía el de la RUTA 115, que es mar.
- **Que una zona no sobresalga por encima ni por debajo del mapa al que se pega,** si por ahí hay otro mapa. La MARISMA AZULIZA se pisaba con la RUTA 106.
- **La hierba muy alta** solo tiene su borde con los gráficos de ARBORADA. Con otros queda cortada.


- **Probar en el emulador todo `PRUEBAS.md`.** Es lo que más falta: nada de lo de las zonas se ha jugado todavía.
- **Pulir las uniones que quedan raras**, cuando se vean jugando:
  - 16 parejas de piezas en las curvas del camino de barro de la CIÉNAGA;
  - la unión de la playa de la ISLA DE RUINAS;
  - el pie de las peñas pequeñas.
- **Entrenadores en las zonas nuevas:** decidido el 20/11/2026 (sección 0, punto 3): se agranda la lista y van solo en algunas zonas, que elige Miguel.
- **Más familias capturables sin semilla:** cada bioma nuevo suma 10-15 especies. Con los 7 que quedan se pasaría de 200 a unas 280 familias.
- **`alcance.py` y las islas, ahora que se llega a ellas.** Con la #100, la herramienta marca "por encima" a DARÍO (ISLA ARENOSA) y a DUDLEY, KAYLEE y NIEVES (ISLA NEVADA): dice que se alcanzan en el tramo 6.
  - Es lo mismo que pasa con los entrenadores de la RUTA 124, que no se marcan porque `MAP_ROUTE12[4-9]` y `MAP_ROUTE13[0-4]` están en `POR_HISTORIA` (la historia no deja ir antes).
  - Las islas cuelgan de esas rutas, pero no están en la lista. Hay que añadirlas a `POR_HISTORIA`: `MAP_ISLA_NEVADA*`, `MAP_ISLA_ARENOSA`, `MAP_ISLA_DE_RUINAS*` y `MAP_ISLA_VOLCANICA*`.
  - Los de la RUTA 111 y la RUTA 118 que también salen ya los trata la #97.
