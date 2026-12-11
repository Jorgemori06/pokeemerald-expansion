# 11/12/2026 — Miguel (con Claude): el Pokémon que te sigue

Rama `miguel/seguidor`, desde `master`. Es la primera de las mejoras gráficas que se investigaron el 1/12/2026.

## Qué se decidió

Miguel, al preguntarle de una vez antes de empezar:
- **Mejoras gráficas que hacer:** el Pokémon que te sigue, fondos de combate por bioma y baldosas de Rojo Fuego en zonas nuevas. El recuadro con el nombre de quien habla, no.
- **El seguidor:** "siempre, sin opción".
- **Para cuándo:** lo antes posible, en una PR aparte del Ultravuelo (#133).
- **Los cuatro biomas que faltan** (Isla Dojo, Central de la tormenta, Selva de ARBORADA y Santuario astral): después de lo gráfico.

## Qué se hizo

- `OW_FOLLOWERS_ENABLED` a `TRUE` (`include/config/overworld.h`). El resto de opciones del seguidor se quedan como venían: sale de su Ball, se balancea al andar y solo se mete en la Ball si un personaje choca con él.
- **Las 186 frases, en español** (`traduccion/seguidor.tsv`, escritas por nosotros a partir del sentido del inglés). Herramienta nueva, `tools/dualocke/seguidor.py`:
  - Pone cada frase con `ES(_("inglés"), _("español"))`, como el menú del equipo, para que los tests sigan con el inglés.
  - Parte el texto en líneas de 208 píxeles con la fuente del juego (usa la tabla de `dialogos.py`) y cuenta el mote como 12 letras. Ninguna frase pasa de dos líneas.
  - Comprueba que estén los mismos códigos (`{STR_VAR_1}`) que en inglés y que no falte ni sobre ninguna. Con `--comprobar` no escribe nada.
- La frase que estaba en `data/scripts/follower.inc` ("seems lost in thought"), traducida a mano.

## Lo que se miró del locke

- Te sigue `GetFirstLiveMon`: el primero del equipo que no es huevo y tiene vida. Los muertos van a la caja bloqueada, así que no puede seguirte uno muerto.
- No añade nada a la partida guardada: el seguidor es un personaje del mapa (de los 16 que caben en pantalla).
- Las escenas no se tocan: con `OW_FOLLOWERS_SCRIPT_MOVEMENT`, si un personaje choca con él, se mete en su Ball.

## Cómo se comprobó

- `seguidor.py --comprobar`: 186 frases, 0 fallos.
- **Sin compilar** (aquí no hay compilador). Jorge tiene que compilar y probarlo: está en `PRUEBAS.md`, "Interfaz".
