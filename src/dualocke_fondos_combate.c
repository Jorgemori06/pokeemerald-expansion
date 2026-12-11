#include "global.h"
#include "dualocke_fondos_combate.h"
#include "constants/battle.h"
#include "constants/maps.h"

// Dualocke: fondos de combate con los colores de cada bioma (Miguel, 11/12/2026).
// Los fondos son los del juego; solo cambia la paleta, según el mapa en el que empieza el combate
// y el fondo que ha elegido el juego (hierba alta, suelo, cueva, agua…). Las paletas y la lista de
// mapas las genera tools/dualocke/fondos_combate.py en src/data/dualocke_fondos_combate.h.
// Lo usa src/battle_bg.c al cargar el fondo.

#include "data/dualocke_fondos_combate.h"

const u16 *Dualocke_PaletaFondoCombate(u32 environment)
{
    u32 i;
    u32 map = (gSaveBlock1Ptr->location.mapGroup << 8) | gSaveBlock1Ptr->location.mapNum;

    if (TESTING || environment >= BATTLE_ENVIRONMENT_COUNT)
        return NULL;

    for (i = 0; i < ARRAY_COUNT(sMapasFondo); i++)
    {
        if (sMapasFondo[i].map == map)
            return sPaletasFondo[sMapasFondo[i].fondo][environment];
    }
    return NULL;
}
