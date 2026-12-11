#!/usr/bin/env python3
"""
Dualocke: los cuatro biomas que faltaban, hechos con baldosas de Rojo Fuego (Miguel, 11/12/2026).

Uso (desde la raíz del repo; se puede volver a lanzar):
    python3 tools/dualocke/tilesets_rojo_fuego.py      # una vez: compila esos tilesets en Esmeralda
    python3 tools/dualocke/crear_biomas_rojo_fuego.py

| Bioma (PLAN.md) | Mapa | Tipo | Entrada | Tramo | Guardián |
| --- | --- | --- | --- | --- | --- |
| A | ISLA DOJO (y el dojo de dentro) | Lucha y Roca | barca desde el muelle de AZULIZA | 2 | Hariyama |
| E | CENTRAL TORMENTA | Eléctrico y Acero | cueva en un islote nuevo de la bahía de la RUTA 118 (SURF) | 6 | Rotom |
| G | SELVA ARBORADA | Planta y Bicho | por el borde de abajo de CIUDAD ARBORADA (flechas) | 6 | Rillaboom |
| H | SANTUARIO ASTRAL | Psíquico y Hada | cueva en el islote libre de la RUTA 125; tapada hasta la 6.ª medalla | 7 | Hatterene |

Los mapas son de Rojo Fuego por dentro (`"layout_version": "frlg_dualocke"`, ver tools/mapjson/mapjson.cpp):
640 metatiles en el primario, atributos de 4 bytes y borde de cualquier tamaño. Solo se pasa a ellos por warps
(no hay conexiones: no se pueden pegar mapas con tilesets de juegos distintos).

Los planos se enseñaron a Miguel antes de hacerlos (registro/2026-12-11-miguel-baldosas-rojo-fuego.md).
Flags: en SaveBlock3 (dualockeFlags, el bloque 0x1100-0x111F; el Ultravuelo usa 0x1000-0x10FF).
"""

import json
import os
import re
import struct
import sys
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import autotile as at  # noqa: E402
import colocar_objetos as co  # noqa: E402
import reescalar_niveles as rn  # noqa: E402

LF = "\n"
LAYOUTS = co.cargar_layouts()
ATRIBUTOS = co.atributos_tilesets()
COMPORTAMIENTOS = {v: k for k, v in co.comportamientos().items()}
VERSION = "frlg_dualocke"

# carpeta: (MAP_, nombre del cartel o None si comparte el de otro, MAPSEC)
MAPAS = {
    "IslaDojo": ("MAP_ISLA_DOJO", "ISLA DOJO", "MAPSEC_ISLA_DOJO"),
    "IslaDojo_Dojo": ("MAP_ISLA_DOJO_DOJO", None, "MAPSEC_ISLA_DOJO"),
    "CentralTormenta": ("MAP_CENTRAL_TORMENTA", "CENTRAL TORMENTA", "MAPSEC_CENTRAL_TORMENTA"),
    "SelvaArborada": ("MAP_SELVA_ARBORADA", "SELVA ARBORADA", "MAPSEC_SELVA_ARBORADA"),
    "SantuarioAstral": ("MAP_SANTUARIO_ASTRAL", "SANTUARIO ASTRAL", "MAPSEC_SANTUARIO_ASTRAL"),
}
# Casilla del mapa de la región (encima de la de al lado, como la CANTERA)
SECCION_JUNTO_A = {"MAPSEC_ISLA_DOJO": ("MAPSEC_DEWFORD_TOWN", 0, 1),
                   "MAPSEC_CENTRAL_TORMENTA": ("MAPSEC_ROUTE_118", 0, 1),
                   "MAPSEC_SELVA_ARBORADA": ("MAPSEC_FORTREE_CITY", 0, 1),
                   "MAPSEC_SANTUARIO_ASTRAL": ("MAPSEC_ROUTE_125", 2, 0)}

# Guardianes: carpeta -> (x, y, especie, premio, flag). El nivel, el tope del tramo (reescalar_niveles.py, "tope").
GUARDIANES = {
    "IslaDojo_Dojo": (8, 10, "SPECIES_HARIYAMA", "ITEM_BLACK_BELT", "FLAG_DUALOCKE_GUARDIAN_ISLA_DOJO", 0x1100),
    "CentralTormenta": (15, 17, "SPECIES_ROTOM", "ITEM_MAGNET", "FLAG_DUALOCKE_GUARDIAN_CENTRAL", 0x1101),
    "SelvaArborada": (12, 25, "SPECIES_RILLABOOM", "ITEM_MIRACLE_SEED", "FLAG_DUALOCKE_GUARDIAN_SELVA", 0x1102),
    "SantuarioAstral": (12, 5, "SPECIES_HATTERENE", "ITEM_TWISTED_SPOON", "FLAG_DUALOCKE_GUARDIAN_SANTUARIO", 0x1103),
}
# Objetos: (flag, "bola" u "oculta", objeto, x, y). Flags de SaveBlock3 (los ocultos caben: id de 13 bits).
OBJETOS = {
    "IslaDojo": [(0x1108, "bola", "ITEM_FOCUS_BAND", 8, 8), (0x1109, "oculta", "ITEM_PROTEIN", 11, 12)],
    "CentralTormenta": [(0x110A, "bola", "ITEM_ELECTIRIZER", 3, 7), (0x110B, "oculta", "ITEM_CELL_BATTERY", 28, 19)],
    "SelvaArborada": [(0x110C, "bola", "ITEM_BIG_ROOT", 30, 4), (0x110D, "oculta", "ITEM_BALM_MUSHROOM", 4, 20)],
    "SantuarioAstral": [(0x110E, "bola", "ITEM_SHINY_STONE", 2, 20), (0x110F, "oculta", "ITEM_ODD_INCENSE", 22, 14)],
}
FLAG_OBJ = "FLAG_DUALOCKE_RF_OBJ_{:04X}"

# Entradas
AZULIZA_BARQUERO, AZULIZA_BARCA, AZULIZA_VUELTA = (17, 10), (17, 9), (16, 10)
ISLA_LLEGADA, ISLA_BARCA, ISLA_BARQUERO = (17, 3), (17, 2), (16, 3)
ISLA_CUEVA = (22, 11)
R118_ISLOTE, R118_AREA, R118_PUERTA = (21, 11), (15, 6, 30, 17), (23, 14)
R125_LIMPIAR, R125_ISLOTE, R125_AREA, R125_PUERTA = (42, 24, 51, 32), (45, 26), (40, 22, 53, 34), (47, 29)
ARBORADA_FLECHAS = [9, 10, 11, 12]          # casillas de la fila de abajo de ARBORADA (y = 19)
ARBORADA_FILA = 19
ARBORADA_PIEZA = 0x24B                      # el suelo que hay ahí; se copia con comportamiento de flecha
SELVA_PUERTA = [15, 16, 17]                 # la boca del bosque (fila 1)


# ---------------------------------------------------------------- utilidades
def leer(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return f.read()


def escribir(ruta, texto):
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        f.write(texto)


def salto_de(texto):
    return "\r\n" if "\r\n" in texto else LF


def layout_de(carpeta):
    return LAYOUTS[json.loads(leer(f"data/maps/{carpeta}/map.json"))["layout"]]


def celdas_de(carpeta):
    l = layout_de(carpeta)
    return l, list(struct.unpack(f"<{l['width'] * l['height']}H", open(l["blockdata_filepath"], "rb").read()))


def guardar_celdas(l, celdas):
    with open(l["blockdata_filepath"], "wb") as f:
        f.write(struct.pack(f"<{l['width'] * l['height']}H", *celdas))


def comportamiento(prim, sec, metatile):
    d = 640 if "Frlg" in prim else 512
    tabla, i = (ATRIBUTOS[prim], metatile) if metatile < d else (ATRIBUTOS[sec], metatile - d)
    return COMPORTAMIENTOS.get(tabla[i], "?") if i < len(tabla) else "?"


def es_agua(mb):
    return ("WATER" in mb and "SHALLOW" not in mb and "PUDDLE" not in mb) or "CURRENT" in mb


class Mapa:
    """Un mapa de Rojo Fuego en construcción (celdas de 16 bits: metatile, colisión y altura)."""

    def __init__(self, w, h, prim, sec, relleno=0):
        self.w, self.h, self.prim, self.sec = w, h, prim, sec
        self.c = [relleno] * (w * h)

    @staticmethod
    def de(carpeta):
        l = layout_de(carpeta)
        m = Mapa(l["width"], l["height"], l["primary_tileset"], l["secondary_tileset"])
        m.c = list(struct.unpack(f"<{m.w * m.h}H", open(l["blockdata_filepath"], "rb").read()))
        return m

    def get(self, x, y):
        return self.c[y * self.w + x]

    def set(self, x, y, v):
        self.c[y * self.w + x] = v

    def pegar(self, src, sx, sy, sw, sh, dx, dy):
        for y in range(sh):
            for x in range(sw):
                if 0 <= dx + x < self.w and 0 <= dy + y < self.h:
                    self.set(dx + x, dy + y, src.get(sx + x, sy + y))

    def rect(self, x0, y0, x1, y1, v):
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                self.set(x, y, v)

    def mb(self, x, y):
        return comportamiento(self.prim, self.sec, self.get(x, y) & 0x3FF)

    def alturas(self):
        """Lo sólido, colisión 1 y altura 0; el agua, altura 1; el suelo, altura 3 (como en los mapas del juego)."""
        for i, v in enumerate(self.c):
            mt = v & 0x3FF
            if (v >> 10) & 3:
                self.c[i] = mt | 0x0400
            elif es_agua(comportamiento(self.prim, self.sec, mt)):
                self.c[i] = mt | 0x1000
            else:
                self.c[i] = mt | 0x3000


SOLIDO = 0xC00   # en los planos: se convierte en colisión 1 con alturas()


# ---------------------------------------------------------------- ISLA DOJO (por fuera)
# Piezas de las Islas Sete (gTileset_General_Frlg + gTileset_SeviiIslands123)
AGUA, ARENA = 0x12B, 0x115
HIERBA = [[0x08, 0x09], [0x10, 0x11]]
ALTA = 0x0D
ROCA9 = [[0x98, 0x99, 0x9A], [0xA0, 0x71, 0xA2], [0xA8, 0x79, 0xAA]]
BOCA_CUEVA_FRLG = 0x0A9     # la del Camino Ascuas (MB_NON_ANIMATED_DOOR)

ISLA_PLANO = """
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
~~~~~~~~~~~~~.........~~~~~~~~~~
~~~~~~~~~~~..............~~~~~~~
~~~~~~~~~...................~~~~
~~~~~~~.....................~~~~
~~~~~~......................~~~~
~~~~~.......................~~~~
~~~~~.......................~~~~
~~~~...ggggggggg............~~~~
~~~~...gg,,,,,gg............~~~~
~~~~...g,,,,,,,g............~~~~
~~~~...g,,,,,,,g............~~~~
~~~~...gg,,,,,gg............~~~~
~~~~~..ggggggggg...........~~~~~
~~~~~......................~~~~~
~~~~~~....................~~~~~~
~~~~~~~..................~~~~~~~
~~~~~~~~~..............~~~~~~~~~
~~~~~~~~~~~~.........~~~~~~~~~~~
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~
"""


def costa(n, s, w, e, nw, ne, sw, se):
    """Arena que toca el agua por (arriba, abajo, izquierda, derecha y las diagonales)."""
    for cond, pieza in ((n and w, 0x10C), (n and e, 0x10E), (s and w, 0x11C), (s and e, 0x11E), (n, 0x10D),
                        (s, 0x11D), (w, 0x114), (e, 0x116), (nw, 0x125), (ne, 0x126), (sw, 0x12D), (se, 0x12E)):
        if cond:
            return pieza
    return ARENA


def borde_hierba(n, s, w, e, nw, ne, sw, se):
    """La pieza de la arena que toca la hierba (el borde de la hierba se pinta en la arena)."""
    for cond, pieza in ((s, 0x1E6), (n, 0x1D6), (e, 0x1DF), (w, 0x1DD), (se, 0x1EB), (sw, 0x1EA), (ne, 0x1E9),
                        (nw, 0x1E8)):
        if cond:
            return pieza
    return None


def roca(M, x0, y0, x1, y1):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            fy = 0 if y == y0 else 2 if y == y1 else 1
            fx = 0 if x == x0 else 2 if x == x1 else 1
            M.set(x, y, ROCA9[fy][fx] | SOLIDO)


def escollo(M, x, y):
    for (dx, dy), pieza in zip(((0, 0), (1, 0), (0, 1), (1, 1)), (0x110, 0x111, 0x118, 0x119)):
        M.set(x + dx, y + dy, pieza | SOLIDO)


def crear_isla():
    filas = ISLA_PLANO.strip(LF).split(LF)
    H, W = len(filas), len(filas[0])
    assert all(len(f) == W for f in filas)
    M = Mapa(W, H, "gTileset_General_Frlg", "gTileset_SeviiIslands123", AGUA)
    ch = lambda x, y: filas[y][x] if 0 <= x < W and 0 <= y < H else "~"  # noqa: E731
    for y in range(H):
        for x in range(W):
            c = ch(x, y)
            if c == "~":
                continue
            if c in "g,":
                M.set(x, y, ALTA if c == "," else HIERBA[y % 2][x % 2])
                continue
            agua = lambda dx, dy: ch(x + dx, y + dy) == "~"  # noqa: E731
            t = costa(agua(0, -1), agua(0, 1), agua(-1, 0), agua(1, 0), agua(-1, -1), agua(1, -1), agua(-1, 1), agua(1, 1))
            if t == ARENA:
                p = lambda dx, dy: ch(x + dx, y + dy) in "g,"  # noqa: E731
                t = borde_hierba(p(0, -1), p(0, 1), p(-1, 0), p(1, 0), p(-1, -1), p(1, -1), p(-1, 1), p(1, 1)) or t
            M.set(x, y, t)
    roca(M, 18, 5, 26, 11)                                   # el risco del dojo
    M.set(*ISLA_CUEVA, BOCA_CUEVA_FRLG)                      # su boca
    for x, y in [(16, 15), (20, 15), (24, 14), (10, 17), (12, 5)]:
        roca(M, x, y, x + 1, y + 1)                          # peñas
    for x, y in [(3, 3), (27, 2), (1, 12), (29, 17), (8, 21), (22, 21), (3, 18)]:
        escollo(M, x, y)
    M.alturas()
    return M


# ---------------------------------------------------------------- el dojo (piezas del Dojo de Azafrán)
def crear_dojo():
    S = Mapa.de("SaffronCity_Dojo_Frlg")
    p = S.get
    W, H = 17, 19
    M = Mapa(W, H, S.prim, S.sec, p(5, 4))                   # suelo de madera
    negro = p(0, 0)
    for y in range(H):
        M.set(0, y, negro)
        M.set(W - 1, y, negro)
    for x in range(W):
        M.set(x, 0, negro)
        M.set(x, H - 1, negro)
    pared = {"L": (1, 1), "V": (2, 1), "P": (5, 1), "F": (6, 1)}   # liso, ventana, pergamino, el del centro
    for i, c in enumerate("LVLPLVLPFPLVLPLVL"[:W - 2]):
        sx, sy = pared[c]
        M.set(1 + i, 1, p(sx, sy))
        M.set(1 + i, 2, p(sx, sy + 1))
    M.set(9, 3, p(6, 3))
    for y in range(3, H - 1):
        M.set(1, y, p(1, 4))                                 # sombra de la pared de la izquierda
    for cx in (4, 12):                                       # columnas
        for y in range(1, 5):
            M.set(cx, y, p(4, 2))
        M.set(cx, 5, p(4, 5))
        M.set(cx, 6, p(4, 6))
        for y in range(3, 7):
            M.set(cx + 1, y, p(5, 4))
    for y in range(8, 14):                                   # tatami
        for x in range(4, 13):
            fy = 0 if y == 8 else 2 if y == 13 else 1
            fx = 0 if x == 4 else 2 if x == 12 else 1
            M.set(x, y, p(4 + fx, 7 + fy if fy < 2 else 11))
    for sx, sy in [(2, 8), (2, 12), (14, 8), (14, 12), (5, 15), (11, 15)]:   # estatuas
        M.set(sx, sy, p(3, 12))
        M.set(sx, sy + 1, p(3, 13))
        M.set(sx + 1, sy + 1, p(4, 13))
        if sy + 2 < H - 1:
            M.set(sx, sy + 2, p(3, 14))
    for i in range(3):                                       # la salida (flecha en el centro)
        M.set(7 + i, H - 2, p(5 + i, 14))
        M.set(7 + i, H - 1, p(5 + i, 15))
    return M


DOJO_SALIDA = [(7, 17), (8, 17), (9, 17)]
DOJO_LLEGADA = (8, 17)
DOJO_CINTURON = (14, 16)


# ---------------------------------------------------------------- CENTRAL TORMENTA (piezas de la Central de Kanto)
def crear_central():
    S = Mapa.de("PowerPlant_Frlg")
    W, H = 31, 24
    M = Mapa(W, H, S.prim, S.sec, S.get(5, 5))               # suelo
    M.pegar(S, 0, 0, 20, 5, 0, 0)                            # máquinas de arriba
    M.pegar(S, 10, 0, 10, 5, 20, 0)
    for y in range(0, 4):
        M.set(30, y, S.get(48, y))
    for y in range(4, H):
        M.set(0, y, S.get(0, 4))
        M.set(30, y, S.get(48, 10))
    for x in range(1, 30):
        M.set(x, H - 1, S.get(1, 39))
    M.set(0, H - 1, S.get(0, 39))
    M.set(30, H - 1, S.get(48, 39))
    M.pegar(S, 2, 39, 7, 1, 12, H - 1)                       # puerta
    M.pegar(S, 3, 37, 5, 2, 13, H - 3)                       # felpudo con la flecha de salida en (15, 22)
    for x0 in (1, 21):
        M.pegar(S, 1, 13, 9, 4, x0, 9)                       # paredes de dentro
    M.rect(11, 13, 19, 18, S.get(4, 11))                     # rejilla del generador
    M.pegar(S, 7, 9, 3, 4, 14, 13)                           # el generador
    piedra = S.get(8, 4)
    for x, y in [(2, 5), (3, 5), (4, 5), (2, 6), (3, 6), (25, 5), (26, 5), (27, 5), (28, 5), (27, 6), (28, 6), (1, 15),
                 (2, 15), (1, 16), (2, 16), (1, 17), (27, 14), (28, 14), (29, 14), (28, 15), (29, 15), (29, 16), (6, 19),
                 (7, 19), (23, 19), (24, 19), (24, 20)]:
        M.set(x, y, piedra)
    return M


CENTRAL_SALIDA = (15, 22)
CENTRAL_CIENTIFICA = (9, 20)


# ---------------------------------------------------------------- SELVA ARBORADA (piezas del Bosque Verde)
# Bloques de 3x2 casillas: T árbol, . claro
SELVA_BLOQUES = """
TTTTT.TTTTTT
TTTTT.TTTTTT
TT.........T
TT.TTT..TT.T
T..TTT..TT.T
T..........T
T..TT.TTT..T
T..TT.TTT.TT
TT.........T
TTT.TT.TT..T
T.....TT...T
T.TT.......T
T.TT.TTT...T
TT......TTTT
TTTTTTTTTTTT
"""
SELVA_ALTA = [(6, 4, 14, 5), (3, 8, 5, 13), (27, 10, 32, 14), (9, 16, 14, 17), (21, 16, 26, 17), (3, 20, 8, 21),
              (24, 20, 32, 23), (12, 22, 20, 23)]
SELVA_FLORES = [(4, 24), (5, 25), (9, 24), (10, 25), (14, 24), (15, 25), (19, 24), (20, 25), (17, 10), (18, 11), (23, 10)]
SELVA_LLEGADA = (16, 2)
SELVA_BICHOS = (25, 10)


def crear_selva():
    B = SELVA_BLOQUES.strip(LF).split(LF)
    BH, BW = len(B), len(B[0])
    W, H = BW * 3, BH * 2
    M = Mapa(W, H, "gTileset_General_Frlg", "gTileset_ViridianForest", 0x08)
    arbol = lambda bx, by: not (0 <= by < BH and 0 <= bx < BW) or B[by][bx] == "T"  # noqa: E731
    corta = (0x08, 0x09, 0x10, 0x11)
    for by in range(BH):
        for bx in range(BW):
            x, y = bx * 3, by * 2
            if not arbol(bx, by):
                for dy in range(2):
                    for dx in range(3):
                        M.set(x + dx, y + dy, [0x08, 0x08, 0x09, 0x10, 0x08, 0x11][(x + dx + 2 * (y + dy)) % 6])
                continue
            fila1, fila2 = [0x290, 0x291, 0x292], [0x298, 0x299, 0x29A]
            if by + 1 < BH and not arbol(bx, by + 1):        # con claro debajo se ve el tronco
                fila1, fila2 = [0x2A0, 0x2A1, 0x2A2], [0x2A3, 0x2A4, 0x2A5]
            if by > 0 and not arbol(bx, by - 1):             # con claro encima, la copa de arriba
                fila1 = [0x288, 0x289, 0x28A]
            for dx in range(3):
                M.set(x + dx, y, fila1[dx] | SOLIDO)
                M.set(x + dx, y + 1, fila2[dx] | SOLIDO)
    for by in range(1, BH):                                  # la copa que asoma sobre el claro
        for bx in range(BW):
            if arbol(bx, by) and not arbol(bx, by - 1):
                M.set(bx * 3 + 1, by * 2 - 1, 0x284)
    for x0, y0, x1, y1 in SELVA_ALTA:
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                if (M.get(x, y) & 0x3FF) in corta:
                    M.set(x, y, 0x0D)
    for x, y in SELVA_FLORES:
        if (M.get(x, y) & 0x3FF) in corta:
            M.set(x, y, 0x04)
    # La boca del bosque, arriba: se sale a ARBORADA por las tres casillas del medio (MB_NON_ANIMATED_DOOR)
    for i, (a, b) in enumerate(zip([0x188, 0x189, 0x189, 0x189, 0x18A], [0x190, 0x191, 0x191, 0x191, 0x192])):
        M.set(14 + i, 0, a | SOLIDO)
        M.set(14 + i, 1, b | (0 if b == 0x191 else SOLIDO))
    M.alturas()
    return M


# ---------------------------------------------------------------- SANTUARIO ASTRAL (piezas de las Ruinas Sete)
SANTUARIO_ESTELAS = [(3, 5), (6, 8), (4, 11), (18, 5), (15, 8), (19, 11), (11, 12)]
SANTUARIO_SALIDA = (12, 22)
SANTUARIO_VIDENTE = (14, 21)
# Inscripciones: en la cara de tres estelas, se leen desde abajo
SANTUARIO_INSCRIPCIONES = [(3, 6, "Estela1"), (19, 6, "Estela2"), (11, 13, "Estela3")]


def crear_santuario():
    W, H = 25, 24
    M = Mapa(W, H, "gTileset_BuildingFrlg", "gTileset_TanobyRuins", 0x288)
    C = SOLIDO
    M.set(0, 0, 0x2C0 | C)
    M.set(1, 0, 0x294 | C)
    M.set(W - 2, 0, 0x29C | C)
    M.set(W - 1, 0, 0x28F | C)
    M.set(1, 1, 0x296 | C)
    M.set(W - 2, 1, 0x297 | C)
    M.set(1, 2, 0x29E)
    M.set(W - 2, 2, 0x29F)
    for x in range(2, W - 2):
        k = (x - 2) % 3
        M.set(x, 0, [0x284, 0x286, 0x284][k] | C)
        M.set(x, 1, [0x287, 0x28C, 0x287][k] | C)
        M.set(x, 2, [0x2DC, 0x28E, 0x2DD][k])
    for y in range(1, H - 1):
        M.set(0, y, 0x2AC | C)
        M.set(W - 1, y, 0x2AF | C)
    for y in range(3, H - 1):
        M.set(1, y, 0x290)
    M.set(0, H - 1, 0x2B4 | C)
    M.set(1, H - 1, 0x298 | C)
    M.set(W - 1, H - 1, 0x2B7 | C)
    for x in range(2, W - 1):
        M.set(x, H - 1, 0x2B5 | C)
    sx, sy = SANTUARIO_SALIDA
    M.set(sx, sy + 1, 0x2B6 | C)
    M.set(sx, sy, 0x2C1)                                     # la flecha de salida

    def barra(x0, x1, y):
        """Una piedra larga suelta: arriba, la cara y su sombra en el suelo."""
        M.set(x0, y, 0x2A5 | C)
        M.set(x1, y, 0x2A6 | C)
        M.set(x0, y + 1, 0x2AD | C)
        M.set(x1, y + 1, 0x2AE | C)
        for x in range(x0 + 1, x1):
            M.set(x, y, 0x2A1 | C)
            M.set(x, y + 1, (0x2D6 if (x - x0) % 3 == 0 else 0x2B9) | C)
        for x in range(x0 + 1, x1 + 2):
            if (M.get(x, y + 2) & 0x3FF) == 0x288:
                M.set(x, y + 2, 0x2BC)

    barra(9, 15, 3)                                          # el altar
    for x, y in SANTUARIO_ESTELAS:                           # siete estelas en forma de constelación
        barra(x, x + 1, y)
    for y in (15, 18):                                       # bancos junto a la entrada, con pasillo
        barra(3, 9, y)
        barra(15, 21, y)
    M.alturas()
    return M


# ---------------------------------------------------------------- layouts
BORDES = {   # el borde (lo que se ve fuera del mapa), de un mapa de Rojo Fuego parecido
    "IslaDojo": "LAYOUT_ONE_ISLAND_KINDLE_ROAD", "IslaDojo_Dojo": "LAYOUT_SAFFRON_CITY_DOJO",
    "CentralTormenta": "LAYOUT_POWER_PLANT", "SelvaArborada": "LAYOUT_VIRIDIAN_FOREST",
    "SantuarioAstral": "LAYOUT_SEVEN_ISLAND_TANOBY_RUINS_MONEAN_CHAMBER",
}


def guardar_layout(carpeta, M):
    base = LAYOUTS[BORDES[carpeta]]
    os.makedirs(f"data/layouts/{carpeta}", exist_ok=True)
    with open(f"data/layouts/{carpeta}/map.bin", "wb") as f:
        f.write(struct.pack(f"<{M.w * M.h}H", *M.c))
    with open(base["border_filepath"], "rb") as f, open(f"data/layouts/{carpeta}/border.bin", "wb") as g:
        g.write(f.read())
    ident = "LAYOUT_" + MAPAS[carpeta][0][4:]
    entrada = {"id": ident, "name": f"{carpeta}_Layout", "width": M.w, "height": M.h,
               "border_width": base["border_width"], "border_height": base["border_height"],
               "primary_tileset": M.prim, "secondary_tileset": M.sec,
               "border_filepath": f"data/layouts/{carpeta}/border.bin",
               "blockdata_filepath": f"data/layouts/{carpeta}/map.bin", "layout_version": VERSION}
    texto = leer("data/layouts/layouts.json")
    if f'"{ident}"' in texto:
        i = texto.index(f'"{ident}"')
        j = texto.index("}", i)
        trozo = re.sub(r'"width": \d+', f'"width": {M.w}', texto[i:j])
        trozo = re.sub(r'"height": \d+', f'"height": {M.h}', trozo)
        texto = texto[:i] + trozo + texto[j:]
    else:
        texto = co.insertar_en_lista(texto, "layouts", entrada)
    json.loads(texto)
    escribir("data/layouts/layouts.json", texto)
    LAYOUTS[ident] = entrada
    return ident


# ---------------------------------------------------------------- entradas en los mapas de Hoenn
def warp_a(carpeta_ruta, x, y, destino, id_destino):
    """Añade (o deja) un warp en (x, y) del mapa de la ruta; devuelve su número."""
    ruta = f"data/maps/{carpeta_ruta}/map.json"
    texto = leer(ruta)
    m = json.loads(texto)
    for i, w in enumerate(m["warp_events"]):
        if (w["x"], w["y"]) == (x, y):
            assert w["dest_map"] == destino, (carpeta_ruta, x, y, w["dest_map"])
            if w["dest_warp_id"] != str(id_destino):
                w["dest_warp_id"] = str(id_destino)
                escribir(ruta, json.dumps(m, indent=2, ensure_ascii=False) + LF)
            return i
    texto = co.insertar_en_lista(texto, "warp_events", {"x": x, "y": y, "elevation": 0, "dest_map": destino,
                                                        "dest_warp_id": str(id_destino)})
    json.loads(texto)
    escribir(ruta, texto)
    return len(m["warp_events"])


def monticulo_con_cueva():
    """El montículo de los islotes de la RUTA 125 (el de la base secreta de (24, 32)), con una boca de cueva
    de verdad (0x0A7, la de la CUEVA CARDUMEN) en lugar del hueco de base secreta (0x1A0)."""
    l, c = celdas_de("Route125")
    w = l["width"]
    filas = [[c[y * w + x] for x in range(22, 26)] for y in range(29, 33)]
    assert filas[3][2] & 0x3FF in (0x1A0, 0x0A7), hex(filas[3][2])
    filas[3][0] = None                      # (22, 32) es arena en el original
    filas[3][2] = 0x0A7 | (3 << 12)         # la boca, a la altura de la arena
    return filas


ROCA_TAPA = 0x089 | 0x0400                  # la pieza de roca del mismo montículo, para tapar la boca


def islote(carpeta, x0, y0, roca_filas, area, limpiar=None, bajio=0):
    """Pinta un islote de arena con el montículo en (x0, y0) dentro de `area` (con el autotile de Esmeralda)."""
    l, c = celdas_de(carpeta)
    w = l["width"]
    if limpiar:
        lx0, ly0, lx1, ly1 = limpiar
        for y in range(ly0, ly1 + 1):
            for x in range(lx0, lx1 + 1):
                c[y * w + x] = 0x170 | (1 << 12)
    rh, rw = len(roca_filas), len(roca_filas[0])
    ax0, ay0, ax1, ay1 = x0 - 1, y0 - 1, x0 + rw, y0 + rh
    X0, Y0, X1, Y1 = area
    rej = []
    for y in range(Y0, Y1 + 1):
        fila = []
        for x in range(X0, X1 + 1):
            if x0 <= x < x0 + rw and y0 <= y < y0 + rh and roca_filas[y - y0][x - x0] is not None:
                fila.append("pared")
            elif ax0 <= x <= ax1 and ay0 <= y <= ay1:
                fila.append("arena")
            elif ax0 - bajio <= x <= ax1 + bajio and ay0 - bajio <= y <= ay1 + bajio:
                fila.append("bajio")
            else:
                fila.append("mar" if c[y * w + x] & 0x3FF == 0x170 else None)
        rej.append(fila)
    pintadas = at.Aprendiz().pintar(rej)
    for j, fila in enumerate(pintadas):
        for i, v in enumerate(fila):
            if v is not None and rej[j][i] in ("mar", "arena", "bajio"):
                c[(Y0 + j) * w + X0 + i] = v
    for j in range(rh):
        for i in range(rw):
            if roca_filas[j][i] is not None:
                c[(y0 + j) * w + x0 + i] = roca_filas[j][i]
    guardar_celdas(l, c)


def sin_eventos(carpeta, caja):
    x0, y0, x1, y1 = caja
    m = json.loads(leer(f"data/maps/{carpeta}/map.json"))
    for k in ("object_events", "bg_events", "coord_events", "warp_events"):
        for o in m.get(k) or []:
            if isinstance(o.get("x"), int) and x0 <= o["x"] <= x1 and y0 <= o["y"] <= y1:
                raise AssertionError(f"{carpeta}: en el sitio del islote hay un evento ({k}, {o['x']}, {o['y']})")


def entrada_118():
    """CENTRAL TORMENTA: islote nuevo en la bahía de la RUTA 118, con la boca de cueva. Devuelve el warp."""
    mapa = "data/maps/Route118/map.json"
    if "MAP_CENTRAL_TORMENTA" not in leer(mapa):
        x0, y0 = R118_ISLOTE
        sin_eventos("Route118", (x0 - 1, y0 - 1, x0 + 4, y0 + 4))
        islote("Route118", x0, y0, monticulo_con_cueva(), R118_AREA)
    l, c = celdas_de("Route118")
    x, y = R118_PUERTA
    assert c[y * l["width"] + x] & 0x3FF == 0x0A7 and not (c[(y + 1) * l["width"] + x] >> 10) & 3
    return warp_a("Route118", x, y, "MAP_CENTRAL_TORMENTA", 0)


def entrada_125():
    """SANTUARIO ASTRAL: el islote libre de la RUTA 125, rehecho con el montículo y su cueva."""
    mapa = "data/maps/Route125/map.json"
    if "MAP_SANTUARIO_ASTRAL" not in leer(mapa):
        sin_eventos("Route125", R125_LIMPIAR)
        islote("Route125", *R125_ISLOTE, monticulo_con_cueva(), R125_AREA, limpiar=R125_LIMPIAR, bajio=1)
    l, c = celdas_de("Route125")
    x, y = R125_PUERTA
    assert c[y * l["width"] + x] & 0x3FF == 0x0A7 and not (c[(y + 1) * l["width"] + x] >> 10) & 3
    # Hasta la 6.ª medalla (tramo 7) la boca está tapada con roca
    ruta = "data/maps/Route125/scripts.inc"
    texto = leer(ruta)
    s = salto_de(texto)
    if "Route125_EventScript_TaparSantuario" not in texto:
        a = "Route125_OnLoad:" + s
        assert texto.count(a) == 1
        texto = texto.replace(a, a + "\tcall_if_unset FLAG_BADGE06_GET, Route125_EventScript_TaparSantuario" + s)
        texto = texto.rstrip("\r\n") + s + s + s.join([
            "@ Dualocke: la cueva del SANTUARIO ASTRAL (crear_biomas_rojo_fuego.py) se abre con la 6.ª medalla.",
            "Route125_EventScript_TaparSantuario::",
            f"\tsetmetatile {x}, {y}, 0x{ROCA_TAPA & 0x3FF:03X}, TRUE",
            "\treturn", ""])
        escribir(ruta, texto)
    return warp_a("Route125", x, y, "MAP_SANTUARIO_ASTRAL", 0)


def entrada_arborada():
    """SELVA ARBORADA: una pieza nueva en los gráficos de ARBORADA (el suelo de abajo, con comportamiento de
    flecha hacia el sur) en la fila de abajo de la ciudad, y sus warps. Devuelve los números de los warps."""
    meta = "data/tilesets/secondary/fortree/metatiles.bin"
    attr = "data/tilesets/secondary/fortree/metatile_attributes.bin"
    m = open(meta, "rb").read()
    a = open(attr, "rb").read()
    i = ARBORADA_PIEZA - 512
    pieza = m[i * 16:(i + 1) * 16]
    flecha = (struct.unpack_from("<H", a, i * 2)[0] & 0xFF00) | co.comportamientos()["MB_SOUTH_ARROW_WARP"]
    n = len(a) // 2
    if m[(n - 1) * 16:] == pieza and struct.unpack_from("<H", a, (n - 1) * 2)[0] == flecha:
        nueva = 512 + n - 1                                  # ya estaba
    else:
        assert n == 280, f"gTileset_Fortree tiene {n} metatiles (se esperaban 280)"
        with open(meta, "ab") as f:
            f.write(pieza)
        with open(attr, "ab") as f:
            f.write(struct.pack("<H", flecha))
        nueva = 512 + n
        global ATRIBUTOS
        ATRIBUTOS = co.atributos_tilesets()
    l, c = celdas_de("FortreeCity")
    w = l["width"]
    for x in ARBORADA_FLECHAS:
        v = c[ARBORADA_FILA * w + x]
        assert v & 0x3FF in (ARBORADA_PIEZA, nueva) and not (v >> 10) & 3, (x, hex(v))
        c[ARBORADA_FILA * w + x] = nueva | (v & 0xFC00)
    guardar_celdas(l, c)
    # x 9 y 10 a la casilla de la izquierda de la boca; 11 y 12, a las otras dos
    destino = {9: 0, 10: 0, 11: 1, 12: 2}
    return {x: warp_a("FortreeCity", x, ARBORADA_FILA, "MAP_SELVA_ARBORADA", destino[x]) for x in ARBORADA_FLECHAS}


def entrada_azuliza():
    """El barquero y su barca en el muelle de AZULIZA (la barca, en el agua)."""
    ruta = "data/maps/DewfordTown/map.json"
    texto = leer(ruta)
    if "IslaDojo_EventScript_BarqueroIda" in texto:
        return
    m = json.loads(texto)
    for o in m["object_events"]:
        assert (o["x"], o["y"]) not in (AZULIZA_BARQUERO, AZULIZA_BARCA, AZULIZA_VUELTA), ("ahí ya hay alguien", o)
    l, c = celdas_de("DewfordTown")
    w = l["width"]
    altura = lambda x, y: c[y * w + x] >> 12  # noqa: E731
    for x, y in (AZULIZA_BARQUERO, AZULIZA_VUELTA):
        assert not (c[y * w + x] >> 10) & 3, ("el barquero o la vuelta no están en el suelo", x, y)
    texto = co.insertar_en_lista(texto, "object_events", {
        "graphics_id": "OBJ_EVENT_GFX_MR_BRINEYS_BOAT", "x": AZULIZA_BARCA[0], "y": AZULIZA_BARCA[1],
        "elevation": altura(*AZULIZA_BARCA), "movement_type": "MOVEMENT_TYPE_FACE_DOWN", "movement_range_x": 0,
        "movement_range_y": 0, "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": "0",
        "script": "0x0", "flag": "0"})
    texto = co.insertar_en_lista(texto, "object_events", {
        "graphics_id": "OBJ_EVENT_GFX_SAILOR", "x": AZULIZA_BARQUERO[0], "y": AZULIZA_BARQUERO[1],
        "elevation": altura(*AZULIZA_BARQUERO), "movement_type": "MOVEMENT_TYPE_FACE_DOWN", "movement_range_x": 0,
        "movement_range_y": 0, "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": "0",
        "script": "IslaDojo_EventScript_BarqueroIda", "flag": "0"})
    json.loads(texto)
    escribir(ruta, texto)


# ---------------------------------------------------------------- map.json y scripts
def persona(gfx, x, y, M, script, mov="MOVEMENT_TYPE_FACE_DOWN", flag="0", local_id=None):
    o = {"graphics_id": gfx, "x": x, "y": y, "elevation": M.get(x, y) >> 12, "movement_type": mov,
         "movement_range_x": 0, "movement_range_y": 0, "trainer_type": "TRAINER_TYPE_NONE",
         "trainer_sight_or_berry_tree_id": "0", "script": script, "flag": flag}
    if local_id:
        o = {"local_id": local_id, **o}
    return o


def objetos_de(carpeta, M):
    bolas, ocultos = [], []
    for flag, clase, objeto, x, y in OBJETOS.get(carpeta, []):
        if clase == "bola":
            bolas.append({"graphics_id": "OBJ_EVENT_GFX_ITEM_BALL", "x": x, "y": y, "elevation": M.get(x, y) >> 12,
                          "movement_type": "MOVEMENT_TYPE_LOOK_AROUND", "movement_range_x": 0, "movement_range_y": 0,
                          "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": objeto,
                          "script": "Common_EventScript_FindItem", "flag": FLAG_OBJ.format(flag)})
        else:
            ocultos.append({"type": "hidden_item", "x": x, "y": y, "elevation": M.get(x, y) >> 12, "item": objeto,
                            "flag": FLAG_OBJ.format(flag)})
    return bolas, ocultos


def guardian_de(carpeta, M):
    x, y, _, _, flag, _ = GUARDIANES[carpeta]
    return persona("OBJ_EVENT_GFX_VAR_0", x, y, M, f"{carpeta}_EventScript_Pokemon", flag=flag,
                   local_id=f"LOCALID_{MAPAS[carpeta][0][4:]}_GUARDIAN")


def escribir_mapa(carpeta, layout, M, musica, tiempo, tipo, objetos, warps, bg=()):
    bolas, ocultos = objetos_de(carpeta, M)
    datos = {"id": MAPAS[carpeta][0], "name": carpeta, "layout": layout, "music": musica,
             "region_map_section": MAPAS[carpeta][2], "requires_flash": False, "weather": tiempo, "map_type": tipo,
             "allow_cycling": tipo != "MAP_TYPE_INDOOR", "allow_escaping": tipo == "MAP_TYPE_UNDERGROUND",
             "allow_running": True, "show_map_name": MAPAS[carpeta][1] is not None or tipo != "MAP_TYPE_INDOOR",
             "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": None, "region": "REGION_HOENN",
             "object_events": list(objetos) + bolas,
             "warp_events": [{"x": x, "y": y, "elevation": 0, "dest_map": d, "dest_warp_id": str(i)}
                             for x, y, d, i in warps],
             "coord_events": [], "bg_events": list(bg) + ocultos}
    os.makedirs(f"data/maps/{carpeta}", exist_ok=True)
    escribir(f"data/maps/{carpeta}/map.json", json.dumps(datos, indent=2, ensure_ascii=False) + LF)


def con_nivel_actual(ruta, texto):
    """Conserva el nivel del guardián que haya puesto reescalar_niveles.py (regla "tope")."""
    if os.path.exists(ruta):
        anterior = re.search(r"setwildbattle (SPECIES_\w+), (\d+)", leer(ruta))
        if anterior:
            texto = re.sub(r"setwildbattle (SPECIES_\w+), \d+", rf"setwildbattle \1, {anterior.group(2)}", texto)
    return texto


TRAMO = {"IslaDojo_Dojo": 2, "CentralTormenta": 6, "SelvaArborada": 6, "SantuarioAstral": 7}


def script_guardian(carpeta):
    _, _, especie, premio, flag, _ = GUARDIANES[carpeta]
    nivel = rn.rango_tramo(TRAMO[carpeta])[1]
    return f"""
@ El guardián: un Pokémon fuerte que se puede capturar, como en las islas del ferry
@ (data/scripts/dualocke_islas.inc). Con semilla sale otro de su tipo (estaticos.py, islas()).
{carpeta}_OnTransition:
	setvar VAR_0x8004, {especie}
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

{carpeta}_EventScript_Pokemon::
	lock
	setvar VAR_TEMP_8, {especie}
	setvar VAR_TEMP_9, {premio}
	call Dualocke_EventScript_AvisoIsla
	setwildbattle {especie}, {nivel}
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, {carpeta}_EventScript_PokemonSigue
	setflag {flag}
	call Dualocke_EventScript_PremioIsla
	release
	end

{carpeta}_EventScript_PokemonSigue::
	release
	end
"""


def cabecera(carpeta, guardian=True):
    if not guardian:
        return f"{carpeta}_MapScripts::\n\t.byte 0\n"
    return f"{carpeta}_MapScripts::\n\tmap_script MAP_SCRIPT_ON_TRANSITION, {carpeta}_OnTransition\n\t.byte 0\n"


def cadena(etiqueta, lineas):
    """Un texto: lista de párrafos, cada uno lista de líneas (máx. ~32 letras)."""
    partes = []
    for p, parrafo in enumerate(lineas):
        for i, linea in enumerate(parrafo):
            ultima = i == len(parrafo) - 1
            fin = ("$" if p == len(lineas) - 1 else "\\p") if ultima else "\\n"
            partes.append(f'\t.string "{linea}{fin}"')
    return f"\n{etiqueta}:\n" + "\n".join(partes) + "\n"


TEXTOS = {
    "IslaDojo_Text_BarqueroIda": [["En la isla de enfrente hay un", "dojo antiguo."],
                                  ["Dicen que allí entrena un POKéMON", "que tumba a quien se le acerque."],
                                  ["¿Te llevo a la ISLA DOJO?"]],
    "IslaDojo_Text_BarqueroNo": [["Aquí estaré cuando quieras."]],
    "IslaDojo_Text_BarqueroVamos": [["¡Agárrate fuerte!"]],
    "IslaDojo_Text_BarqueroVuelta": [["¿Volvemos a PUEBLO AZULIZA?"]],
    "IslaDojo_Dojo_Text_Cinturon": [["Este dojo lo levantó gente de", "otra región, hace muchos años."],
                                    ["Se fueron, pero su POKéMON se", "quedó a cuidar el tatami."],
                                    ["Solo acepta combates de verdad.", "Ni se te ocurra huir."]],
    "CentralTormenta_Text_Cientifica": [["Esta central daba luz a toda la", "región antes de NUEVA MALVALONA."],
                                        ["La cerraron, pero las máquinas", "siguen zumbando solas…"],
                                        ["Algo vive dentro del generador.", "Algo que se mete en los aparatos."]],
    "SelvaArborada_Text_Bichos": [["Bajo ARBORADA crece una selva", "en la que no entra el sol."],
                                  ["Al fondo, junto a las flores,", "se oye un tambor."],
                                  ["Sigue el ritmo y lo encontrarás."]],
    "SantuarioAstral_Text_Vidente": [["Este santuario se hizo para", "mirar las estrellas."],
                                     ["Las siete estelas son una", "constelación. Lee lo que dicen."],
                                     ["Quien guarda el altar no habla,", "pero lo oye todo."]],
    "SantuarioAstral_Text_Estela1": [["“Cuando la luna se esconde,", "las estrellas cuentan el camino.”"]],
    "SantuarioAstral_Text_Estela2": [["“Siete luces en el cielo,", "siete piedras en el suelo.”"]],
    "SantuarioAstral_Text_Estela3": [["“Al que llega con calma,", "el silencio le responde.”"]],
}


def scripts_isla():
    return cabecera("IslaDojo", False) + f"""
@ Dualocke: ISLA DOJO (tools/dualocke/crear_biomas_rojo_fuego.py). Se llega en barca desde AZULIZA.
IslaDojo_EventScript_BarqueroIda::
	lock
	faceplayer
	msgbox IslaDojo_Text_BarqueroIda, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, IslaDojo_EventScript_BarqueroNo
	msgbox IslaDojo_Text_BarqueroVamos, MSGBOX_DEFAULT
	closemessage
	warp MAP_ISLA_DOJO, {ISLA_LLEGADA[0]}, {ISLA_LLEGADA[1]}
	waitstate
	release
	end

IslaDojo_EventScript_BarqueroNo::
	msgbox IslaDojo_Text_BarqueroNo, MSGBOX_DEFAULT
	release
	end

IslaDojo_EventScript_BarqueroVuelta::
	lock
	faceplayer
	msgbox IslaDojo_Text_BarqueroVuelta, MSGBOX_YESNO
	goto_if_eq VAR_RESULT, NO, IslaDojo_EventScript_BarqueroNo
	msgbox IslaDojo_Text_BarqueroVamos, MSGBOX_DEFAULT
	closemessage
	warp MAP_DEWFORD_TOWN, {AZULIZA_VUELTA[0]}, {AZULIZA_VUELTA[1]}
	waitstate
	release
	end
""" + "".join(cadena(k, v) for k, v in TEXTOS.items() if k.startswith("IslaDojo_Text"))


def scripts_con_personaje(carpeta, personaje, inscripciones=()):
    texto = cabecera(carpeta) + f"\n@ Dualocke: {MAPAS.get(carpeta)[1] or 'el dojo de la ISLA DOJO'} " \
                                f"(tools/dualocke/crear_biomas_rojo_fuego.py).\n"
    texto += script_guardian(carpeta)
    texto += f"""
{carpeta}_EventScript_{personaje}::
	msgbox {carpeta}_Text_{personaje}, MSGBOX_NPC
	end
"""
    for _, _, nombre in inscripciones:
        texto += f"""
{carpeta}_EventScript_{nombre}::
	msgbox {carpeta}_Text_{nombre}, MSGBOX_SIGN
	end
"""
    texto += "".join(cadena(k, v) for k, v in TEXTOS.items() if k.startswith(f"{carpeta}_Text"))
    return texto


def guardar_scripts(carpeta, texto):
    ruta = f"data/maps/{carpeta}/scripts.inc"
    escribir(ruta, con_nivel_actual(ruta, texto))


# ---------------------------------------------------------------- registro (zonas, carteles, flags, grupos)
def registrar():
    ruta = "src/data/region_map/region_map_sections.json"
    texto = leer(ruta)
    secciones = {s["id"]: s for s in json.loads(texto)["map_sections"]}
    nuevas = [(sec, nombre) for _, nombre, sec in MAPAS.values() if nombre]
    for sec, nombre in nuevas:
        assert len(nombre) <= 16, nombre
        if f'"{sec}"' not in texto:
            junto, dx, dy = SECCION_JUNTO_A[sec]
            s = secciones[junto]
            texto = co.insertar_en_lista(texto, "map_sections", {"id": sec, "name": nombre, "x": s["x"] + dx,
                                                                 "y": s["y"] + dy, "width": 1, "height": 1})
    json.loads(texto)
    escribir(ruta, texto)

    ruta = "src/dualocke.c"
    texto = leer(ruta)
    texto = re.sub(r"#define HOENN_EXTRA_MAPSEC_LAST  MAPSEC_\w+", f"#define HOENN_EXTRA_MAPSEC_LAST  {nuevas[-1][0]}",
                   texto)
    escribir(ruta, texto)

    ruta = "src/map_name_popup.c"
    texto = leer(ruta)
    s = salto_de(texto)
    for tema in ("MAPPOPUP_THEME_WOOD", "MAPPOPUP_THEME_BW_DEFAULT"):
        anterior = f"    [MAPSEC_ISLA_CRECIENTE - KANTO_MAPSEC_COUNT] = {tema}, // Dualocke: Ultravuelo{s}"
        for sec, _ in nuevas:
            linea = f"    [{sec} - KANTO_MAPSEC_COUNT] = {tema}, // Dualocke: baldosas de Rojo Fuego{s}"
            if linea not in texto:
                assert texto.count(anterior) == 1, (tema, anterior)
                texto = texto.replace(anterior, anterior + linea)
            anterior = linea
    escribir(ruta, texto)

    ruta = "include/constants/flags.h"
    texto = leer(ruta)
    s = salto_de(texto)
    if "FLAG_DUALOCKE_GUARDIAN_ISLA_DOJO" not in texto:
        lineas = ["// Dualocke: biomas con baldosas de Rojo Fuego (tools/dualocke/crear_biomas_rojo_fuego.py). Guardián",
                  "// vencido o capturado y objetos (FLAG_DUALOCKE_RF_OBJ_<número>). Bloque 0x1100-0x111F."]
        for carpeta, (_, _, _, _, flag, valor) in GUARDIANES.items():
            lineas.append(f"#define {flag:<40} 0x{valor:04X} // {carpeta}: guardián")
        for carpeta, objs in OBJETOS.items():
            for valor, *_ in objs:
                lineas.append(f"#define {FLAG_OBJ.format(valor):<40} 0x{valor:04X} // {carpeta}: objeto")
        a = s + "// Special Flags (Stored in EWRAM (sSpecialFlags), not in the SaveBlock)"
        assert texto.count(a) == 1
        texto = texto.replace(a, s + s.join(lineas) + s + a)
        escribir(ruta, texto)

    grupos = leer("data/maps/map_groups.json")
    s = salto_de(grupos)
    for carpeta in MAPAS:
        if f'"{carpeta}"' in grupos:
            continue
        d = json.loads(grupos)
        grupo = next(g for g in d["group_order"] if "IslaCreciente" in d[g])
        ultimo = d[grupo][-1]
        a = f'"{ultimo}"{s}'
        i = grupos.index(a, grupos.index(f'"{grupo}": ['))
        grupos = grupos[:i] + f'"{ultimo}",{s}    "{carpeta}"{s}' + grupos[i + len(a):]
    json.loads(grupos)
    escribir("data/maps/map_groups.json", grupos)

    ruta = "data/event_scripts.s"
    texto = leer(ruta)
    s = salto_de(texto)
    anterior = '\t.include "data/maps/IslaCreciente/scripts.inc" @ Dualocke: Ultravuelo'
    for carpeta in MAPAS:
        linea = f'\t.include "data/maps/{carpeta}/scripts.inc" @ Dualocke: baldosas de Rojo Fuego'
        if linea not in texto:
            assert texto.count(anterior + s) == 1, anterior
            texto = texto.replace(anterior + s, anterior + s + linea + s)
        anterior = linea
    escribir(ruta, texto)


# ---------------------------------------------------------------- comprobaciones dentro de los mapas
def recorrer(M, inicio):
    def pisable(x, y):
        if not (0 <= x < M.w and 0 <= y < M.h):
            return False
        v = M.get(x, y)
        return not (v >> 10) & 3 and not es_agua(M.mb(x, y))
    vistos, cola = {inicio}, deque([inicio])
    while cola:
        x, y = cola.popleft()
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (x + dx, y + dy)
            if n not in vistos and pisable(*n):
                vistos.add(n)
                cola.append(n)
    sueltas = [(x, y) for y in range(M.h) for x in range(M.w) if pisable(x, y) and (x, y) not in vistos]
    return vistos, sueltas


def comprobar(nombre, M, inicio, hablar=(), pisar=(), leer_desde_abajo=()):
    vistos, sueltas = recorrer(M, inicio)
    junto = lambda x, y: any((x + dx, y + dy) in vistos for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)))  # noqa: E731
    fallos = [("hablar", p) for p in hablar if not junto(*p)] + [("pisar", p) for p in pisar if p not in vistos]
    fallos += [("leer", p) for p in leer_desde_abajo if (p[0], p[1] + 1) not in vistos]
    assert not fallos, (nombre, fallos)
    assert not sueltas, (nombre, "casillas pisables a las que no se llega", sueltas[:10])
    print(f"Dualocke: {nombre}: se llega a las {len(vistos)} casillas pisables y a todo lo que hay")


# ---------------------------------------------------------------- todo
def main():
    registrar()

    # ISLA DOJO y su dojo
    isla, dojo = crear_isla(), crear_dojo()
    l_isla, l_dojo = guardar_layout("IslaDojo", isla), guardar_layout("IslaDojo_Dojo", dojo)
    assert isla.mb(*ISLA_CUEVA) == "MB_NON_ANIMATED_DOOR" and dojo.mb(*DOJO_LLEGADA) == "MB_SOUTH_ARROW_WARP"
    assert es_agua(isla.mb(*ISLA_BARCA))
    escribir_mapa("IslaDojo", l_isla, isla, "MUS_ROUTE104", "WEATHER_SUNNY", "MAP_TYPE_ROUTE", [
        persona("OBJ_EVENT_GFX_MR_BRINEYS_BOAT", *ISLA_BARCA, isla, "0x0"),
        persona("OBJ_EVENT_GFX_SAILOR", *ISLA_BARQUERO, isla, "IslaDojo_EventScript_BarqueroVuelta",
                "MOVEMENT_TYPE_FACE_RIGHT")],
        [(*ISLA_CUEVA, "MAP_ISLA_DOJO_DOJO", 1)])
    escribir_mapa("IslaDojo_Dojo", l_dojo, dojo, "MUS_GYM", "WEATHER_NONE", "MAP_TYPE_INDOOR", [
        guardian_de("IslaDojo_Dojo", dojo),
        persona("OBJ_EVENT_GFX_BLACK_BELT", *DOJO_CINTURON, dojo, "IslaDojo_Dojo_EventScript_Cinturon",
                "MOVEMENT_TYPE_FACE_LEFT")],
        [(x, y, "MAP_ISLA_DOJO", 0) for x, y in DOJO_SALIDA])
    guardar_scripts("IslaDojo", scripts_isla())
    guardar_scripts("IslaDojo_Dojo", scripts_con_personaje("IslaDojo_Dojo", "Cinturon"))
    comprobar("ISLA DOJO", isla, ISLA_LLEGADA, hablar=[ISLA_BARQUERO], pisar=[ISLA_CUEVA] + [
        o[3:5] for o in OBJETOS["IslaDojo"]])
    comprobar("dojo", dojo, DOJO_LLEGADA, hablar=[GUARDIANES["IslaDojo_Dojo"][:2], DOJO_CINTURON], pisar=DOJO_SALIDA)

    # CENTRAL TORMENTA
    warp118 = entrada_118()
    central = crear_central()
    l_central = guardar_layout("CentralTormenta", central)
    assert central.mb(*CENTRAL_SALIDA) == "MB_SOUTH_ARROW_WARP"
    escribir_mapa("CentralTormenta", l_central, central, "MUS_ABANDONED_SHIP", "WEATHER_NONE", "MAP_TYPE_UNDERGROUND", [
        guardian_de("CentralTormenta", central),
        persona("OBJ_EVENT_GFX_SCIENTIST_1", *CENTRAL_CIENTIFICA, central, "CentralTormenta_EventScript_Cientifica",
                "MOVEMENT_TYPE_FACE_UP")],
        [(*CENTRAL_SALIDA, "MAP_ROUTE118", warp118)])
    guardar_scripts("CentralTormenta", scripts_con_personaje("CentralTormenta", "Cientifica"))
    comprobar("CENTRAL TORMENTA", central, CENTRAL_SALIDA,
              hablar=[GUARDIANES["CentralTormenta"][:2], CENTRAL_CIENTIFICA],
              pisar=[o[3:5] for o in OBJETOS["CentralTormenta"]])

    # SELVA ARBORADA
    warps_arborada = entrada_arborada()
    selva = crear_selva()
    l_selva = guardar_layout("SelvaArborada", selva)
    assert all(selva.mb(x, 1) == "MB_NON_ANIMATED_DOOR" for x in SELVA_PUERTA)
    escribir_mapa("SelvaArborada", l_selva, selva, "MUS_PETALBURG_WOODS", "WEATHER_SHADE", "MAP_TYPE_ROUTE", [
        guardian_de("SelvaArborada", selva),
        persona("OBJ_EVENT_GFX_BUG_CATCHER", *SELVA_BICHOS, selva, "SelvaArborada_EventScript_Bichos",
                "MOVEMENT_TYPE_WANDER_AROUND")],
        [(x, 1, "MAP_FORTREE_CITY", warps_arborada[x - 5]) for x in SELVA_PUERTA])
    guardar_scripts("SelvaArborada", scripts_con_personaje("SelvaArborada", "Bichos"))
    comprobar("SELVA ARBORADA", selva, SELVA_LLEGADA, hablar=[GUARDIANES["SelvaArborada"][:2], SELVA_BICHOS],
              pisar=[(x, 1) for x in SELVA_PUERTA] + [o[3:5] for o in OBJETOS["SelvaArborada"]])

    # SANTUARIO ASTRAL
    warp125 = entrada_125()
    santuario = crear_santuario()
    l_santuario = guardar_layout("SantuarioAstral", santuario)
    assert santuario.mb(*SANTUARIO_SALIDA) == "MB_SOUTH_ARROW_WARP"
    escribir_mapa("SantuarioAstral", l_santuario, santuario, "MUS_SEALED_CHAMBER", "WEATHER_NONE",
                  "MAP_TYPE_UNDERGROUND", [
                      guardian_de("SantuarioAstral", santuario),
                      persona("OBJ_EVENT_GFX_HEX_MANIAC", *SANTUARIO_VIDENTE, santuario,
                              "SantuarioAstral_EventScript_Vidente", "MOVEMENT_TYPE_FACE_UP")],
                  [(*SANTUARIO_SALIDA, "MAP_ROUTE125", warp125)],
                  [{"type": "sign", "x": x, "y": y, "elevation": 0, "player_facing_dir": "BG_EVENT_PLAYER_FACING_NORTH",
                    "script": f"SantuarioAstral_EventScript_{n}"} for x, y, n in SANTUARIO_INSCRIPCIONES])
    guardar_scripts("SantuarioAstral", scripts_con_personaje("SantuarioAstral", "Vidente", SANTUARIO_INSCRIPCIONES))
    comprobar("SANTUARIO ASTRAL", santuario, SANTUARIO_SALIDA,
              hablar=[GUARDIANES["SantuarioAstral"][:2], SANTUARIO_VIDENTE],
              pisar=[o[3:5] for o in OBJETOS["SantuarioAstral"]],
              leer_desde_abajo=[(x, y) for x, y, _ in SANTUARIO_INSCRIPCIONES])

    entrada_azuliza()
    print("Dualocke: biomas de Rojo Fuego creados: ISLA DOJO, CENTRAL TORMENTA, SELVA ARBORADA y SANTUARIO ASTRAL")


if __name__ == "__main__":
    main()
