# 11/12/2026 — Miguel: baldosas de Rojo Fuego y los cuatro biomas que faltaban

## Qué se pidió

Miguel eligió tres mejoras gráficas: el Pokémon que te sigue (#134), fondos de combate por bioma (#135) y baldosas de Rojo Fuego. Esta sesión es la tercera.

**Lo que contestó antes de empezar:**
- **Dónde usar las baldosas:** "Las dos cosas". Primero, los cuatro biomas que faltaban (`PLAN.md`, propuestas A, E, G y H). Después, rehacer con ellas zonas que ya hay.
- **Guardianes:** Hariyama (ISLA DOJO), Rotom (CENTRAL), Rillaboom (SELVA) y Hatterene (SANTUARIO).

**Lo que vio antes de hacerlo** (regla "enséñamelas antes de cambiar nada"):
- **Primera hoja, con los cinco mapas.** Respuesta: "El Santuario Astral podría tener algo más, se siente vacío; en general están bien los diseños, pero asegúrate al 100 % de que son accesibles y que el camino a ellos no rompe nada y tiene buen diseño".
- **Segunda hoja, con las cuatro entradas (antes y después) y el santuario rehecho.** Al santuario se le añadieron siete estelas, inscripciones, bancos, objetos y una vidente. Respuesta: "Sí, mételo".

## Qué se ha hecho (rama `miguel/baldosas-rojo-fuego`, encima de `miguel/ultravuelo`)

- **Compilar las baldosas de Rojo Fuego en Esmeralda:**
  - el motor ya pinta mapas de Rojo Fuego (`isFrlg` en cada layout);
  - `tools/dualocke/tilesets_rojo_fuego.py` saca del `#else` de `IS_FRLG` los siete tilesets que se usan;
  - `mapjson` acepta `"layout_version": "frlg_dualocke"`, que va en las dos versiones.
- **Las herramientas entienden esos mapas:**
  - 640 metatiles en el primario y atributos de 4 bytes;
  - las que lo necesitaban: `colocar_objetos.py`, `comprobar_zonas.py`, `alcance.py`, `guia.py` y `ver_mapa.py`.
- **`tools/dualocke/crear_biomas_rojo_fuego.py`** hace los cinco mapas, las cuatro entradas, los flags, las zonas, los carteles y los scripts. Se puede volver a lanzar: la segunda vez no cambia nada.

| Bioma | Entrada | Tramo | Guardián |
| --- | --- | --- | --- |
| ISLA DOJO (y el dojo) | barca desde el muelle de AZULIZA | 2 | Hariyama |
| CENTRAL TORMENTA | islote nuevo con cueva en la bahía de la RUTA 118 (SURF) | 6 | Rotom |
| SELVA ARBORADA | bajo los árboles de abajo a la izquierda de ARBORADA (pieza de flecha nueva) | 6 | Rillaboom |
| SANTUARIO ASTRAL | islote del este de la RUTA 125, con cueva tapada hasta la 6.ª medalla | 7 | Hatterene |

- **Flags:** el bloque 0x1100-0x111F de SaveBlock3, que crea el Ultravuelo (#133). Por eso esta rama va encima de esa.
- **En las herramientas:**
  - salvajes en `zonas_nuevas.py`;
  - tramos y guardianes en `reescalar_niveles.py`;
  - con semilla, `estaticos.py` y `aleatorio/zonas.py`;
  - `guia.py`;
  - en `alcance.py`, el viaje en barca (`VIAJES`) y la cueva tapada (`PUERTAS_TAPADAS`, nuevo).

## Lo que se descubrió

- **El borde sur de la RUTA 118 no se alcanza en ningún tramo** (filas 18-19 cerradas). Por eso la CENTRAL va en un islote de la bahía, y no "al sur de la 118" como decía `PLAN.md`.
- **El primer islote de la RUTA 118** quedaba pegado a la playa del oeste y se habría alcanzado en el tramo 3. Se movió y se hizo con el montículo de la RUTA 125 y la boca de la CUEVA CARDUMEN.
- **La RUTA 125 se alcanza en el tramo 6,** pero el mapa es del 7. Por eso la cueva del santuario se tapa con roca hasta la 6.ª medalla.

## Comprobaciones (sin compilar: no hay compilador aquí)

- **Dentro de cada mapa:** desde la llegada se pisan todas las casillas pisables. Se llega a los guardianes, a las personas, a los objetos y a las inscripciones.

  | Mapa | Casillas |
  | --- | --- |
  | ISLA DOJO | 274 |
  | dojo | 211 |
  | CENTRAL | 471 |
  | SELVA | 471 |
  | SANTUARIO | 385 |

- **`alcance.py`:**
  - ISLA DOJO y su guardián, en el tramo 2; CENTRAL y SELVA, en el 6; el SANTUARIO, en el 7 (antes, la cueva está tapada).
  - El informe de entrenadores es **igual** al de antes de los cambios: 0 por encima de su tramo, de 697.
- **`comprobar_zonas.py`:** 0 fallos; zonas de captura, 136 de 144.
- **Cadena:** `reescalar_niveles.py` y `zonas_nuevas.py` solo añaden las cuatro tablas de salvajes. `trainers.party` no cambia.
- **Mover los tilesets:** `graphics.h`, `metatiles.h` y `headers.h` tienen las mismas líneas que antes, más un comentario.

## Lo que queda

- **Jorge:** compilar y probar (`PRUEBAS.md`, "Biomas con baldosas de Rojo Fuego"). Es la primera vez que se compilan baldosas de Rojo Fuego en Esmeralda.
- **Fusionar en orden:** primero el Ultravuelo (#133), después esta.
- **Cuando se fusione la #135 (fondos de combate):** añadir estos mapas a `MAPAS` de `fondos_combate.py`.
- **"Las dos cosas", la segunda:** rehacer zonas que ya hay con baldosas de Rojo Fuego. Miguel dirá cuáles.
