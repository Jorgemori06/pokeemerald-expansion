# 11/12/2026 — Miguel (con Claude): fondos de combate por bioma

Rama `miguel/fondos-combate`, desde `master`. Es la segunda mejora gráfica que eligió Miguel (la primera, el Pokémon que te sigue, va en la #134).

## Qué se decidió

- Se le enseñó una propuesta con 12 biomas en los cuatro fondos más comunes (hierba alta, suelo, cueva y agua), con los mapas de cada uno. Respuesta de Miguel: "Sí, ponlos todos".
- Además de las zonas nuevas entran algunas del juego que encajan: SENDERO ÍGNEO, MONTE CENIZO y GUARIDA MAGMA (volcán), RUTA 113 (ceniza) y la sala de hielo de la CUEVA CARDUMEN (hielo).

## Qué se hizo

- `tools/dualocke/fondos_combate.py` genera 108 paletas (12 biomas × 9 fondos) y `src/data/dualocke_fondos_combate.h`.
- `src/dualocke_fondos_combate.c` elige la paleta según el mapa; `src/battle_bg.c` la usa al cargar el fondo (en `LoadBattleEnvironmentGfx` y en `LoadChosenBattleElement`).
- No se tocan los efectos del terreno ni los fondos de líderes, campeón, Frontera y legendarios.

## Cómo se llegó a los colores

- Primer intento: girar el tono de toda la paleta. Salían colores raros (agua rosa en el volcán, por ejemplo).
- Segundo: pasar todos los colores a una rampa por su luminosidad. Quedaba todo muy lavado y las elipses casi no se veían.
- El que vale: separar el "cielo" del "suelo" (los colores de las elipses) y usar una rampa para cada uno.
  - Hubo que mirar también la elipse del jugador, que usa otra fila de la paleta.
  - Los colores que comparte con el cielo se dejan como cielo; si no, salía un recuadro.

## Cómo se comprobó

- `fondos_combate.py --comprobar`: 0 fallos. `--ver` pinta los 9 fondos de cada bioma como en el juego.
- `graficos.py --comprobar` y `comprobar_zonas.py`: sin cambios, 0 fallos.
- **Sin compilar** (aquí no hay compilador). Jorge tiene que compilar y probar lo de `PRUEBAS.md`, "Fondos de combate por bioma".
