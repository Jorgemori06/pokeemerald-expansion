# 11/12/2026 — Miguel: el Ultravuelo (fase 1: lo de dentro, la Flauta Eón y la ISLA ESPEJISMO)

## Qué se pidió

Miguel: buscar las zonas, eventos y capturas del Ultravuelo de Rubí Omega y Zafiro Alfa (volar en Latios/Latias mega a zonas nuevas) e intentar meterlas en el juego, accesibles con VUELO.

**Lo que contestó antes de empezar:**
- **La flauta:** después de lo de ARRECÍPOLIS ("está nivelado porque van a ser bastantes capturas y zonas nuevas").
- **Los lugares espejismo:** no uno distinto cada día. "Quiero que directamente estén ahí".
- **El diseño:** "mira cómo están hechas las zonas en Rubí Omega y Zafiro Alfa, y que las repliques con las baldosas que tenemos disponibles y que queden bien. El diseño es bastante importante".
- **Sin legendarios:** "Pokémon dominantes que no hayamos usado".
- **Los lugares especiales** (caverna, llanura, cueva fabulosa, guarida…): "que haya que hacer cosas… que no dependa de los Pokémon, porque si vamos a llevar equipos random, no todo el mundo va a tener acceso". Por ejemplo, un combate o encontrar un objeto.
- **El diseño de los desbloqueos y de los dominantes:** se lo propuse y dijo "Sí, empieza". Está en `DUALOCKE.md`, "ULTRAVUELO".

## Cómo es en Rubí Omega y Zafiro Alfa (de Serebii, Gamer Guides y PokémonDB)

- **La Flauta Eón:** la da Máximo tras lo de Groudon o Kyogre. Vuelas libre sobre Hoenn y aterrizas donde quieras.
- **Lugares espejismo:** cada día aparece uno distinto, de cinco clases: isla, bosque, cueva, monte e Isla Creciente. Son mapas pequeños, de una o dos pantallas, con sus Pokémon y objetos escondidos.
  - **Isla:** playa, palmera y hierba.
  - **Bosque:** árboles cerrados y hierba alta.
  - **Cueva:** roca con escalera de llegada.
  - **Monte:** meseta agrietada con peñas.
- **Lugares de legendarios con condición:**
  - Caverna Innominada: 3 Pokémon con la amistad al máximo.
  - Llanura Ignota: 3 con los EVs al máximo.
  - Cueva Fabulosa: uno a nivel 100.
  - Guarida Retorcida: Reshiram y Zekrom.
  - Bosque sin Senda: Lugia o Ho-Oh.
  - Nubes de tormenta: Castform.
  - Isla Creciente.
- **Lo que no se puede en GBA:** volar libre en 3D, las bandadas que te atacan al volar y el StreetPass.

## Qué se ha hecho (rama `miguel/ultravuelo`, sobre `master`)

- **Flags nuevos:**
  - los de SaveBlock1 se acabaron, así que hay 512 más en SaveBlock3 (`dualockeFlags`, desde 0x1000);
  - `GetFlagPointer` los manda ahí;
  - en una partida de antes salen a 0, y la partida crece 64 bytes (`test/save.c`).
- **Zonas de captura:** `VAR_DUALOCKE_ZONES_8` (0x40A8, estaba libre). Ahora caben 144 y hay 132.
- **Objetos clave nuevos** (900-907):
  - la Flauta Eón y los seis de los desbloqueos;
  - con iconos que ya había, en el bolsillo de objetos clave;
  - no se sortean.
- **Mapa de VUELO:**
  - **`crear_ultravuelo.py`** apunta los 11 lugares: sección al final de `region_map_sections.json`, casilla de mar vacía en `region_map_layout.h` y carteles;
  - **`src/dualocke_ultravuelo.c`** tiene la tabla de los que ya tienen mapa, que escribe el script;
  - **en `src/region_map.c`**, un lugar abierto se elige como una ciudad, te deja en su punto de llegada y tiene su icono. Uno cerrado no sale.
- **La Flauta Eón:**
  - PLUBIO la da en ARRECÍPOLIS justo después de CASCADA (o al hablarle, si ya tenías CASCADA);
  - abre los cuatro lugares espejismo;
  - scripts en `data/scripts/dualocke_ultravuelo.inc`.
- **Los dominantes:** el aviso del guardián (con el Pokémon de la semilla), `settotemboost` (+1 en todo salvo precisión y evasión) y el premio de las islas del ferry.
- **ISLA ESPEJISMO:**
  - es la isla espejismo de verdad de Esmeralda (la variante de la RUTA 130), recortada y con mar alrededor;
  - llegada en la playa y dominante en la meseta;
  - salvajes de las islas espejismo de Rubí Omega y Zafiro Alfa;
  - Perla Grande, Colmillo Agudo (oculto) y Escama Fabulosa (oculta, en la tierra de la baya).
- **Apuntada en las herramientas:**
  - `reescalar_niveles.py`: tramo 8 y "tope";
  - `zonas_nuevas.py`;
  - `estaticos.py`;
  - `aleatorio/zonas.py`: sus salvajes y objetos se sortean aparte, para no cambiar las partidas empezadas;
  - `guia.py`.

**Sitios descartados para la isla:**
- **No hay palmeras** en las baldosas de Esmeralda (miradas la Isla Sur, el Frente Batalla y Azuliza).
- **Una isla dibujada con el autotile** no sale bien: el risco solo va con la hierba arriba o a la izquierda.
- La isla espejismo de Esmeralda tiene ya todo lo de la de Rubí Omega y Zafiro Alfa menos la palmera.

## Fase 2: BOSQUE, CUEVA y MONTE ESPEJISMO

Miguel: "Me vas pasando foto… y sigues trabajando". Fotos enviadas: `fotos_zonas/29` (bosque), `30` (cueva) y `31` (monte).

- **BOSQUE:** con el autotile, como el PRADO DE HADAS. El primer plano tenía la Garra Afilada en la charca y quedaba como un laberinto sin claros. El segundo tiene cuatro claros, senderos de hierba y la charca en el centro.
- **CUEVA:** la planta B2F de la CUEVA GRANITO. La parte de arriba solo se une con la de abajo por escaleras a otra planta, así que se queda solo la de abajo. Para la salita de la Raíz Retorcida, se buscó con un programa la casilla que, tapada con una roca, la deja aislada: (15, 4). Comprobado: sin romper la roca no se llega a la raíz; rompiéndola, sí.
- **MONTE:** la parte de arriba del PASO ABRUPTO. El montículo de la GUARIDA MAGMA se quitó, siguiendo el saliente de la izquierda. La primera vez se copió una escalera por error; se cambió por el pie del risco. Comprobado con los saltos de los salientes: desde la llegada se llega al dominante y a los tres objetos.
- **Fallo arreglado:** al hacer `crear_mapa` para todos los lugares, la variable del tipo de mapa se pisaba con la del tipo de objeto, y los cuatro mapas salían con `map_type: "oculta"`. Se vio en el diff de la ISLA ESPEJISMO y se arregló.
- **Registrados** en `reescalar_niveles.py` (tramo 8 y tope), `zonas_nuevas.py` (salvajes de ORAS), `estaticos.py`, `aleatorio/zonas.py` y `guia.py`. Los dominantes salen a nivel 81.

## Fase 3: los siete lugares especiales

Miguel: "Sí, sigue". Fotos enviadas: `fotos_zonas/32` a `38`.

- **Desbloqueo por objeto:** cada lugar se abre con su flag o con su objeto clave en la mochila (`LLAVES`). Así no hace falta un script al coger un objeto escondido (la Escama y la Raíz), y las tres Gemas del Lago se cuentan solas (`CheckBagHasItem(..., 3)`).
- **Castform del INSTITUTO:** en `dualocke_ultravuelo.inc`, enganchado al científico. No se captura: se usó `WE_FLAG_NO_CATCHING` de la expansión, con un flag nuevo de SaveBlock3. El combate va en el `.inc` (no en el mapa) para que el randomizer no lo toque.
- **Anciano de PACIFIDLOG:** el observador de la ISLA ESPEJISMO (casa 5), que pega con el tema.
- **Mapas:** cinco recortes de mapas del juego (PILAR CELESTE, CATARATAS METEORO, CUEVA CORAL, CAVERNA ABISAL, ISLA SUR) y dos pintados con el autotile (BOSQUE SIN SENDA y LLANURA IGNOTA).
- **Comprobador de recorridos** con saltos, hielo, SURF y objetos (fuera del repo, `alc.py`). Arreglos que salieron:
  - en el BOSQUE SIN SENDA, el claro de abajo a la derecha solo se tocaba en diagonal: se abrió una casilla;
  - en la GUARIDA TORCIDA, la parte alta del centro no se alcanza (en el juego se llega desde otra sala): los objetos se movieron a donde se llega resbalando;
  - en la CUEVA FABULOSA pasa lo mismo con la parte de arriba: se quedó de paisaje.
- **Retoques vistos en las fotos:** la puerta del PILAR CELESTE y su marco, los agujeros de salida de las CATARATAS METEORO, la entrada al bosque y el cartel de la ISLA SUR, y la Roca Helada, que caía en una escalera.


## Lugares menos parecidos a los del juego

Miguel: "Están muy bien, pero son poco creativos, modifica un poco las zonas para que no parezcan las mismas, enséñamelas antes de cambiar nada". Se probaron cinco propuestas en una copia aparte (fotos enviadas). Miguel se quedó con tres:
- **CIELO TORMENTOSO:** terrazas en zigzag hasta un altar. Miguel vio que no se podía avanzar: las grietas del pilar son suelo que se rompe y agujeros (`MB_CRACKED_FLOOR`, `MB_CRACKED_FLOOR_HOLE`), y aquí no hay piso de abajo. Se quitaron todas (también estaban en la versión de antes, el recorte de la cima). `alc.py` no mira los agujeros: se miró aparte que no quede ninguna pieza 0x236/0x237.
- **GUARIDA TORCIDA:** laberinto de árboles en anillos con nieve (antes repetía la CUEVA HELADA).
- **ISLA CRECIENTE:** isla con forma de luna creciente.
- La CUEVA FABULOSA (con la cascada de la CATARATA METEORO) y la CAVERNA ANÓNIMA (dos lagos en uno) se quedan como antes: Miguel las prefería así.
- Se probó a pintar cuevas con piezas aprendidas, como `autotile.py`, pero las paredes no salían bien y se dejó.

## Cómo se comprobó

- `comprobar_zonas.py` (132 zonas de 144), `sin_salida.py`, `alcance.py` y `variantes.py`: 0.
- Foto de la isla: `fotos_zonas/28`, enviada a Miguel.
- Fase 2: `comprobar_zonas.py` (967 mapas, 0 fallos), `sin_salida.py`, `alcance.py`, `variantes.py`: 0. Fotos 29-31.
- Lugares rehechos: `comprobar_zonas.py`, `sin_salida.py`, `alcance.py`, `variantes.py` y `graficos.py`: 0; recorridos con `alc.py`.
- Fase 3: `comprobar_zonas.py` (974 mapas, 0 fallos), `sin_salida.py`, `alcance.py`, `variantes.py` y `graficos.py`: 0. Fotos 32-38. Recorridos de los once lugares, con `alc.py`.
- **Sin compilar** (aquí no hay compilador): lo hará el CI o Jorge. Hay código C nuevo:
  - `dualocke_ultravuelo.c`;
  - enganches en `region_map.c` y `event_data.c`;
  - objetos nuevos;
  - SaveBlock3.

## Pendiente

- **Jorge:** compilarlo y probarlo en el emulador (`PRUEBAS.md`, "ULTRAVUELO"): la flauta, el mapa de VUELO, los once lugares y los desbloqueos.
- **Sin mirar en el juego:** que la Ball no deje capturar al Castform, que el texto de los nuevos diálogos quepa bien y que la niebla y la tormenta se vean bien.
