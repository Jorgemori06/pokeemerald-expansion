# 01/12/2026 — Miguel: el equipo de la partida para Showdown (Pokepaste)

## Qué se pidió

Miguel: un Pokepaste de su equipo para un Custom Game en Showdown contra Jorge, sacado de su partida guardada. Y "estaría bien añadir en la guía, o en algún lado, una manera de crear un Pokepaste de tu equipo actual en el juego".

## Qué se ha hecho (rama `miguel/pokepaste`)

**`tools/dualocke/pokepaste.py`** (nuevo): lee la partida guardada (`.sav`) y la ROM de esa partida (`.gba`) y escribe el equipo en el formato de Showdown. No hace falta compilar.

- **La partida:**
  - de las dos copias, la más nueva (`include/save.h`: firma y contador de cada sector);
  - la SaveBlock1 (sectores 1-4) y en ella el equipo: `playerPartyCount` y `playerParty`, en 0x234 y 0x238;
  - si no está ahí, lo busca.
- **Cada Pokémon**, como `src/pokemon.c`:
  - descifra las 4 partes (personalidad XOR ID), las ordena según la personalidad y comprueba la suma;
  - saca:
    - especie y mote (los 12 caracteres, con `charmap.txt`);
    - objeto, nivel, sexo y variocolor (con `shinyModifier`);
    - naturaleza, con las mentas (`hiddenNatureModifier`);
    - EVs, IVs, hueco de habilidad y movimientos.
- **La habilidad:**
  - con el randomizer, cada especie tiene las suyas según la semilla, en la tabla `sDualockeHabilidades[NUM_SPECIES][3]` de la ROM;
  - sin `.elf` no se sabe dónde está, así que el script la busca: el randomizer deja vacíos los mismos huecos que el original, y tiene que coincidir en al menos el 95 % de las especies;
  - luego hace lo mismo que `GetAbilityBySpecies`.
- **Nombres en inglés**, que es lo que entiende Showdown:
  - los números salen de los `enum` de `include/constants/` y los nombres, de `moves_info.h`, `items.h`, `abilities.h` y los `species_info`;
  - las formas regionales llevan su sufijo ("Tauros-Paldea-Combat").
- **No toca la partida ni la ROM.** Saca el equipo por pantalla o, con `--salida`, a un archivo.

**Docs:**
- `GUIA.html`: tarjeta "Tu equipo para Showdown" en las reglas;
- `DUALOCKE.md`: cómo se usa, en la sección 4 (combates en Showdown), y el mapa del código.

## Cómo se comprobó

- **Con la partida y la ROM de Miguel (versión 9.1, semilla `1649870500`; la ROM coincide con el md5 apuntado por Jorge):**
  - sale el equipo de 6, a nivel 85, con motes, objetos, habilidades, naturalezas, EVs, IVs y movimientos;
  - el equipo está en 0x234 (6 Pokémon), con las sumas bien;
  - la tabla encontrada en la ROM es la del randomizer: 1.361 especies tienen habilidades distintas de las originales y solo 2 coinciden (al azar), con el patrón de huecos vacíos de todas;
  - sale lo mismo con el código de la 9.1 (`a198bc1aa2`) que con `master`.
- **Sin comprobar:**
  - que las habilidades coincidan con las de la pantalla de datos (lo puede mirar Miguel);
  - importarlo en Showdown.
- La partida y la ROM no se suben al repo.

## Pendiente

- Que Miguel mire en el juego la habilidad de uno o dos de su equipo y la compare con el texto.
- **Megas:** al megaevolucionar en Showdown, la habilidad es la de Showdown, no la de la semilla.
