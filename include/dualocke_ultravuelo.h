#ifndef GUARD_DUALOCKE_ULTRAVUELO_H
#define GUARD_DUALOCKE_ULTRAVUELO_H

// Dualocke: el Ultravuelo (src/dualocke_ultravuelo.c). Lugares a los que se vuela desde el mapa de VUELO.
struct DualockeLugarUltravuelo
{
    u16 mapsec;
    u16 flag;          // abierto (en el mapa de VUELO)
    u16 healLocation;  // dónde te deja VUELO
    u16 item;          // también se abre con este objeto clave en la mochila…
    u16 count;         // …si hay al menos estos (las Gemas del Lago: 3)
};

bool32 Dualocke_EsLugarUltravuelo(u32 mapsec);
bool32 Dualocke_LugarUltravueloAbierto(u32 mapsec);
u32 Dualocke_LugarUltravueloCuracion(u32 mapsec);
u32 Dualocke_NumLugaresUltravuelo(void);
u32 Dualocke_MapsecLugarUltravuelo(u32 i);

#endif // GUARD_DUALOCKE_ULTRAVUELO_H
