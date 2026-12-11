#!/usr/bin/env python3
"""
Dualocke: compila en Esmeralda los tilesets de Rojo Fuego que usan los biomas nuevos
(crear_biomas_rojo_fuego.py).

Uso (desde la raíz del repo; se puede volver a lanzar):
    python3 tools/dualocke/tilesets_rojo_fuego.py

En src/data/tilesets/{graphics,metatiles,headers}.h los tilesets de Rojo Fuego están en el `#else` de
`#if !IS_FRLG`, así que en Esmeralda no se compilan. Este script **mueve** los que hacen falta (TILESETS) a un
bloque al final de cada archivo, fuera del `#if`: se compilan en las dos versiones y en Rojo Fuego siguen
igual (cada uno sigue definido una sola vez). Los nombres no chocan con los de Esmeralda.

El motor ya sabe pintar mapas de Rojo Fuego en Esmeralda (`isFrlg` de cada layout, src/fieldmap.c). Los mapas
se marcan con `"layout_version": "frlg_dualocke"` en layouts.json (tools/mapjson/mapjson.cpp).
"""

import re
import sys

# nombre del tileset (gTileset_X) -> nombre de sus gráficos (gTilesetTiles_X, gMetatiles_X…)
TILESETS = {
    "General_Frlg": "General_Frlg",      # primario: exteriores
    "BuildingFrlg": "Building_Frlg",     # primario: interiores
    "SeviiIslands123": "SeviiIslands123",  # ISLA DOJO por fuera (arena, rocas, hierba del Camino Ascuas)
    "PewterGym": "PewterGym",            # el dojo (piezas del Dojo de Azafrán)
    "PowerPlant": "PowerPlant",          # CENTRAL DE LA TORMENTA
    "ViridianForest": "ViridianForest",  # SELVA DE ARBORADA
    "TanobyRuins": "TanobyRuins",        # SANTUARIO ASTRAL
}
MARCA = "// Dualocke: tilesets de Rojo Fuego que también van en Esmeralda (tools/dualocke/tilesets_rojo_fuego.py)"


def bloques(texto, patron):
    """Trozos `const ... = ...;` (de una línea o con llaves) cuyo nombre cumple el patrón, con su salto final."""
    salida = []
    for m in re.finditer(r"^const [^\n=]*\b(" + patron + r")\b[^\n=]*=", texto, re.M):
        i = m.start()
        resto = texto[m.end():]
        if resto.lstrip().startswith("{") or resto.startswith("\n{") or resto.startswith("\r\n{"):
            j = texto.index("};", m.end()) + 2
        else:
            j = texto.index(";", m.end()) + 1
        while j < len(texto) and texto[j] in "\r\n":
            j += 1
        salida.append((i, j))
    return salida


def mover(ruta, nombres):
    with open(ruta, encoding="utf-8", newline="") as f:
        texto = f.read()
    s = "\r\n" if "\r\n" in texto else "\n"
    fin_if = texto.index("#endif // IS_FRLG")
    if MARCA in texto:
        print(f"Dualocke: {ruta}: ya estaban")
        return
    trozos = []
    for nombre in nombres:
        encontrados = [(i, j) for i, j in bloques(texto, re.escape(nombre)) if i < fin_if]
        assert encontrados, (ruta, nombre)
        trozos += encontrados
    trozos.sort()
    movido = "".join(texto[i:j] for i, j in trozos)
    for i, j in reversed(trozos):
        texto = texto[:i] + texto[j:]
    fin = texto.index("#endif // IS_FRLG")
    fin = texto.index(s, fin) + len(s)
    texto = texto[:fin] + s + MARCA + s + movido.rstrip("\r\n") + s + texto[fin:]
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        f.write(texto)
    print(f"Dualocke: {ruta}: {len(trozos)} definiciones movidas")


def main():
    graficos = [f"gTilesetTiles_{g}" for g in TILESETS.values()] + [f"gTilesetPalettes_{g}" for g in TILESETS.values()]
    mover("src/data/tilesets/graphics.h", graficos)
    mover("src/data/tilesets/metatiles.h", [f"gMetatiles_{g}" for g in TILESETS.values()] +
          [f"gMetatileAttributes_{g}" for g in TILESETS.values()])
    mover("src/data/tilesets/headers.h", [f"gTileset_{t}" for t in TILESETS])


if __name__ == "__main__":
    sys.exit(main())
