#include "global.h"
#include "event_data.h"
#include "item.h"
#include "dualocke_ultravuelo.h"
#include "constants/flags.h"
#include "constants/heal_locations.h"
#include "constants/items.h"
#include "constants/region_map_sections.h"

// Dualocke: el Ultravuelo (Miguel, 11/12/2026), como en Rubí Omega y Zafiro Alfa. Con la Flauta Eón y los
// desbloqueos de cada lugar (data/scripts/dualocke_ultravuelo.inc), salen en el mapa de VUELO lugares nuevos en
// el mar. Los enganches están en src/region_map.c: GetMapsecType (se puede volar si está abierto),
// FilterFlyDestination (dónde te deja) y CreateFlyDestIcons (su icono). La tabla la escribe
// tools/dualocke/crear_ultravuelo.py.

#include "data/dualocke_ultravuelo.h"

static const struct DualockeLugarUltravuelo *Buscar(u32 mapsec)
{
    u32 i;

    for (i = 0; i < ARRAY_COUNT(sLugaresUltravuelo); i++)
    {
        if (sLugaresUltravuelo[i].mapsec == mapsec)
            return &sLugaresUltravuelo[i];
    }
    return NULL;
}

bool32 Dualocke_EsLugarUltravuelo(u32 mapsec)
{
    return Buscar(mapsec) != NULL;
}

bool32 Dualocke_LugarUltravueloAbierto(u32 mapsec)
{
    const struct DualockeLugarUltravuelo *lugar = Buscar(mapsec);

    if (lugar == NULL)
        return FALSE;
    // Abierto con su flag, o con su objeto clave en la mochila (los objetos clave no se pueden tirar)
    return FlagGet(lugar->flag) || (lugar->item != ITEM_NONE && CheckBagHasItem(lugar->item, lugar->count));
}

u32 Dualocke_LugarUltravueloCuracion(u32 mapsec)
{
    const struct DualockeLugarUltravuelo *lugar = Buscar(mapsec);

    return lugar != NULL ? lugar->healLocation : HEAL_LOCATION_NONE;
}

u32 Dualocke_NumLugaresUltravuelo(void)
{
    return ARRAY_COUNT(sLugaresUltravuelo);
}

u32 Dualocke_MapsecLugarUltravuelo(u32 i)
{
    return sLugaresUltravuelo[i].mapsec;
}
