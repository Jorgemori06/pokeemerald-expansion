#!/usr/bin/env python3
"""
Dualocke: el Ultravuelo (Miguel, 11/12/2026), como en Rubí Omega y Zafiro Alfa.

Uso (desde la raíz del repo; se puede volver a lanzar):
    python3 tools/dualocke/crear_ultravuelo.py

- **La Flauta Eón** (ITEM_EON_FLUTE) la da PLUBIO en ARRECÍPOLIS, con CASCADA (data/scripts/dualocke_ultravuelo.inc).
  Abre los cuatro lugares espejismo: isla, bosque, cueva y montaña.
- **Los lugares** son destinos del mapa de VUELO, en una casilla de mar del mapa de la región (LUGARES). Cada uno
  se abre con su flag (FLAG_DUALOCKE_UV_*): los espejismo, con la flauta; los especiales, haciendo algo (un combate,
  encontrar un objeto…; Miguel: que no dependa de los Pokémon que lleves). Siempre están ahí: no cambian por días.
  En el juego: src/dualocke_ultravuelo.c (la tabla, src/data/dualocke_ultravuelo.h, la escribe este script) y los
  enganches de src/region_map.c.
- **Sin legendarios:** en cada lugar hay un Pokémon dominante, fuerte, con aura (settotemboost, como en Alola), que
  se puede capturar y deja premio. Con semilla sale otro fuerte, sin repetir (estaticos.py, islas()).
- **Diseño:** el de cada lugar en Rubí Omega y Zafiro Alfa, con las baldosas de Esmeralda. Por ahora:
  - ISLA ESPEJISMO: la isla espejismo de verdad de Esmeralda (la variante de la RUTA 130, la del Wynaut): meseta
    con árboles y hierba alta, acantilados con escalera, prado, playa y bajío. Solo la isla, con mar alrededor.
- **Flags:** los de SaveBlock3 (DUALOCKE_FLAGS_START, include/constants/flags.h), porque los otros se acabaron.
- **Zonas de captura:** cada lugar es una (MAPSEC propio, al final de region_map_sections.json).
Los lugares que aún no tienen mapa (LUGARES[...]["hecho"] = False) solo tienen su MAPSEC, su cartel y su flag.
"""

import json
import os
import re
import struct
import sys
from collections import deque

sys.path.insert(0, "tools/dualocke")
import colocar_objetos as co  # noqa: E402

LAYOUTS = co.cargar_layouts()
CR, LF = chr(13), chr(10)

# clave, carpeta, nombre (máx. 16), casilla del mapa de la región (x, y), dónde está, hecho
LUGARES = [
    ("ISLA", "IslaEspejismo", "ISLA ESPEJISMO", (1, 14), "al oeste de AZULIZA", True),
    ("BOSQUE", "BosqueEspejismo", "BOSQUE ESPEJISMO", (19, 2), "al norte de CALAGUA", True),
    ("CUEVA", "CuevaEspejismo", "CUEVA ESPEJISMO", (17, 11), "al sur de PACIFIDLOG", True),
    ("MONTE", "MonteEspejismo", "MONTE ESPEJISMO", (26, 5), "al este de ALGARIA", True),
    ("TORMENTA", "CieloTormentoso", "CIELO TORMENTOSO", (12, 1), "sobre ARBORADA", False),
    ("SENDA", "BosqueSinSenda", "BOSQUE SIN SENDA", (2, 7), "al este del BOSQUE PETALIA", False),
    ("FABULOSA", "CuevaFabulosa", "CUEVA FABULOSA", (10, 9), "al norte de la RUTA 134", False),
    ("TORCIDA", "GuaridaTorcida", "GUARIDA TORCIDA", (5, 1), "al norte del MONTE CENIZO", False),
    ("ANONIMA", "CavernaAnonima", "CAVERNA ANÓNIMA", (19, 7), "junto a ARRECÍPOLIS", False),
    ("LLANURA", "LlanuraIgnota", "LLANURA IGNOTA", (19, 11), "al sur de la RUTA 131", False),
    ("CRECIENTE", "IslaCreciente", "ISLA CRECIENTE", (26, 12), "al sureste de la RUTA 129", False),
]
ESPEJISMO = ("ISLA", "BOSQUE", "CUEVA", "MONTE")   # los que abre la flauta
FLAG_ABIERTO = {clave: 0x1000 + k for k, (clave, *_) in enumerate(LUGARES)}
FLAG_DOMINANTE = {clave: 0x1010 + k for k, (clave, *_) in enumerate(LUGARES)}


def mapa(carpeta):
    return "MAP_" + re.sub(r"(?<!^)(?=[A-Z])", "_", carpeta).upper()


def mapsec(carpeta):
    return "MAPSEC_" + mapa(carpeta)[4:]


def heal(carpeta):
    return "HEAL_LOCATION_" + mapa(carpeta)[4:]


def leer(ruta):
    with open(ruta, encoding="utf-8", newline="") as f:
        return f.read()


def escribir(ruta, texto):
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        f.write(texto)


def salto_de(texto):
    return CR + LF if CR + LF in texto else LF


# --- ISLA ESPEJISMO ---
ISLA_BASE = ("data/layouts/Route130_MirageIsland/map.bin", 80, "LAYOUT_ROUTE130_MIRAGE_ISLAND")
ISLA_CAJA = (23, 0, 38, 34)          # x, y, ancho y alto del recorte
ISLA_CENTRO = (18, 12)               # una casilla de la isla (para quedarse solo con lo unido a ella)
MAR = 0x1170
ISLA_ROCAS_FUERA = 3                 # los remolinos y rocas sueltas pegados al bajío, a esta distancia del borde
ISLA = {
    "llegada": (19, 27),             # en la playa de abajo (el punto de VUELO)
    "dominante": (15, 3, "SPECIES_GYARADOS", 70, "ITEM_MYSTIC_WATER"),   # arriba, en la meseta
    "objetos": [                     # (flag, tipo, objeto, x, y)
        (0x1020, "bola", "ITEM_BIG_PEARL", 4, 18),
        (0x1021, "oculta", "ITEM_RAZOR_FANG", 11, 14),
        (0x1022, "oculta", "ITEM_FABLED_SCALE", 29, 9),   # en la tierra de la baya: abre la CUEVA FABULOSA
    ],
    "musica": "MUS_ROUTE120",
    "tiempo": "WEATHER_SUNNY",
}


def crear_isla():
    base_bin, ancho_base, ident_base = ISLA_BASE
    x0, y0, ancho, alto = ISLA_CAJA
    alto_base = LAYOUTS[ident_base]["height"]
    c = struct.unpack(f"<{ancho_base * alto_base}H", open(base_bin, "rb").read())
    celdas = [c[(y0 + y) * ancho_base + x0 + x] for y in range(alto) for x in range(ancho)]
    # Solo la isla (y su bajío): lo que está unido a su centro sin pasar por el mar
    vistos, cola = {ISLA_CENTRO}, deque([ISLA_CENTRO])
    while cola:
        x, y = cola.popleft()
        for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
            if 0 <= nx < ancho and 0 <= ny < alto and (nx, ny) not in vistos and celdas[ny * ancho + nx] != MAR:
                vistos.add((nx, ny))
                cola.append((nx, ny))
    celdas = [v if (i % ancho, i // ancho) in vistos else MAR for i, v in enumerate(celdas)]
    # Los remolinos y rocas sueltas que tocan el bajío, en los bordes: mar
    for y in range(alto):
        for x in list(range(ISLA_ROCAS_FUERA)) + list(range(ancho - ISLA_ROCAS_FUERA, ancho)):
            v = celdas[y * ancho + x]
            if v != MAR and comportamiento(LAYOUTS[ident_base], v & 0x3FF) not in ("MB_SHALLOW_WATER",):
                celdas[y * ancho + x] = MAR
    # Los objetos ocultos pueden estar en una casilla con colisión (se miran desde la de al lado)
    for (x, y) in [ISLA["llegada"], ISLA["dominante"][:2]] + [o[3:5] for o in ISLA["objetos"] if o[1] == "bola"]:
        v = celdas[y * ancho + x]
        assert not (v >> 10) & 3, ("sitio con colisión en la ISLA ESPEJISMO", x, y)
    return guardar_layout("IslaEspejismo", ancho, alto, celdas, LAYOUTS[ident_base])


COMPORTAMIENTOS = {v: k for k, v in co.comportamientos().items()}
ATRIBUTOS = co.atributos_tilesets()


def comportamiento(layout, metatile):
    if metatile < 512:
        return COMPORTAMIENTOS.get(ATRIBUTOS[layout["primary_tileset"]][metatile])
    return COMPORTAMIENTOS.get(ATRIBUTOS[layout["secondary_tileset"]][metatile - 512])


def guardar_layout(carpeta, ancho, alto, celdas, base):
    os.makedirs(f"data/layouts/{carpeta}", exist_ok=True)
    with open(f"data/layouts/{carpeta}/map.bin", "wb") as f:
        f.write(struct.pack(f"<{ancho * alto}H", *celdas))
    with open(base["border_filepath"], "rb") as f, open(f"data/layouts/{carpeta}/border.bin", "wb") as g:
        g.write(f.read())
    ident = "LAYOUT_" + mapa(carpeta)[4:]
    texto = leer("data/layouts/layouts.json")
    if f'"{ident}"' not in texto:
        texto = co.insertar_en_lista(texto, "layouts", {
            "id": ident, "name": f"{carpeta}_Layout", "width": ancho, "height": alto,
            "primary_tileset": base["primary_tileset"], "secondary_tileset": base["secondary_tileset"],
            "border_filepath": f"data/layouts/{carpeta}/border.bin",
            "blockdata_filepath": f"data/layouts/{carpeta}/map.bin"})
        json.loads(texto)
        escribir("data/layouts/layouts.json", texto)
    LAYOUTS[ident] = {"width": ancho, "height": alto, "blockdata_filepath": f"data/layouts/{carpeta}/map.bin",
                      "primary_tileset": base["primary_tileset"], "secondary_tileset": base["secondary_tileset"]}
    return ident


def altura(layout, x, y):
    l = LAYOUTS[layout]
    c = struct.unpack(f"<{l['width'] * l['height']}H", open(l["blockdata_filepath"], "rb").read())
    return c[y * l["width"] + x] >> 12


def scripts_dominante(carpeta, clave, datos):
    _, _, especie, nivel, premio = datos
    return f"""{carpeta}_MapScripts::
	map_script MAP_SCRIPT_ON_TRANSITION, {carpeta}_OnTransition
	.byte 0

@ Dualocke: {dict((l[0], l[2]) for l in LUGARES)[clave]}, un lugar del Ultravuelo (tools/dualocke/crear_ultravuelo.py).
@ El dominante: un Pokémon fuerte con aura (settotemboost), que se puede capturar y deja premio, como los guardianes
@ de las islas del ferry (data/scripts/dualocke_islas.inc). Con semilla sale otro fuerte (estaticos.py, islas()).
{carpeta}_OnTransition:
	setvar VAR_0x8004, {especie}
	special Dualocke_GraficoPokemonIsla
	copyvar VAR_OBJ_GFX_ID_0, VAR_RESULT
	end

{carpeta}_EventScript_Dominante::
	lock
	setvar VAR_TEMP_8, {especie}
	setvar VAR_TEMP_9, {premio}
	call Dualocke_EventScript_AvisoDominante
	setwildbattle {especie}, {nivel}
	call Dualocke_EventScript_AuraDominante
	dowildbattle
	call Dualocke_EventScript_ResultadoIsla
	goto_if_eq VAR_RESULT, FALSE, {carpeta}_EventScript_DominanteSigue
	setflag FLAG_DUALOCKE_DOMINANTE_{clave}
	call Dualocke_EventScript_PremioIsla
	release
	end

{carpeta}_EventScript_DominanteSigue::
	release
	end
"""


def con_nivel_actual(ruta, texto):
    """Conserva el nivel del dominante que haya puesto reescalar_niveles.py (regla "tope")."""
    if os.path.exists(ruta):
        anterior = re.search(r"setwildbattle (SPECIES_\w+), (\d+)", leer(ruta))
        if anterior:
            texto = re.sub(r"setwildbattle (SPECIES_\w+), \d+", rf"setwildbattle \1, {anterior.group(2)}", texto)
    return texto


def crear_mapa_isla(layout):
    crear_mapa("IslaEspejismo", "ISLA", ISLA, layout, "MAP_TYPE_OCEAN_ROUTE")


def crear_mapa(carpeta, clave, d, layout, tipo, extras=()):
    gx, gy = d["dominante"][:2]
    objetos = [{"local_id": f"LOCALID_{mapa(carpeta)[4:]}_DOMINANTE", "graphics_id": "OBJ_EVENT_GFX_VAR_0",
                "x": gx, "y": gy, "elevation": altura(layout, gx, gy), "movement_type": "MOVEMENT_TYPE_FACE_DOWN",
                "movement_range_x": 0, "movement_range_y": 0, "trainer_type": "TRAINER_TYPE_NONE",
                "trainer_sight_or_berry_tree_id": "0", "script": f"{carpeta}_EventScript_Dominante",
                "flag": f"FLAG_DUALOCKE_DOMINANTE_{clave}"}] + list(extras)
    ocultos = []
    for flag, clase, objeto, x, y in d["objetos"]:
        nombre = f"FLAG_DUALOCKE_UV_OBJ_{flag:04X}"
        if clase == "bola":
            objetos.append({"graphics_id": "OBJ_EVENT_GFX_ITEM_BALL", "x": x, "y": y, "elevation": altura(layout, x, y),
                            "movement_type": "MOVEMENT_TYPE_LOOK_AROUND", "movement_range_x": 0, "movement_range_y": 0,
                            "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": objeto,
                            "script": "Common_EventScript_FindItem", "flag": nombre})
        else:
            ocultos.append({"type": "hidden_item", "x": x, "y": y, "elevation": altura(layout, x, y), "item": objeto,
                            "flag": nombre})
    datos = {"id": mapa(carpeta), "name": carpeta, "layout": layout, "music": d["musica"],
             "region_map_section": mapsec(carpeta), "requires_flash": False, "weather": d["tiempo"],
             "map_type": tipo, "allow_cycling": True, "allow_escaping": tipo == "MAP_TYPE_UNDERGROUND",
             "allow_running": True,
             "show_map_name": True, "battle_scene": "MAP_BATTLE_SCENE_NORMAL", "connections": None,
             "region": "REGION_HOENN", "object_events": objetos, "warp_events": [], "coord_events": [],
             "bg_events": ocultos}
    os.makedirs(f"data/maps/{carpeta}", exist_ok=True)
    escribir(f"data/maps/{carpeta}/map.json", json.dumps(datos, indent=2, ensure_ascii=False) + LF)
    texto = scripts_dominante(carpeta, clave, d["dominante"])
    ruta = f"data/maps/{carpeta}/scripts.inc"
    escribir(ruta, con_nivel_actual(ruta, texto))


# --- BOSQUE ESPEJISMO ---
# Como los bosques espejismo de Rubí Omega y Zafiro Alfa: árboles cerrados, senderos estrechos con hierba alta,
# una charca y un claro pequeño. Distinto del PRADO DE HADAS, que es un claro abierto. Con el pintor del prado
# (autotile.py) y los gráficos de la RUTA 119.
# T árbol   . hierba   , hierba alta   ; hierba muy alta   ~ charca   * flores
BOSQUE_PLANO = """
TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
TTTTTTTTTTTTTTTTTTTT........TTTT
TTTTTT.......TTTTTT.....*.....TT
TTTTT....*....TTTT..*.........TT
TTTT...........,,,,,......*...TT
TTTT..*.....,,,,,,,,,.........TT
TTTTT.......,,,TTTT,,,....TTTTTT
TTTTTT.....,,,TTTTTT,,,,TTTTTTTT
TTTTTTTT,,,,,TTTTTTTT,,,TTTTTTTT
TTTTTTTT,,,TT.........,,,TTTTTTT
TTTTTTT,,,TT...........,,,TTTTTT
TTTTTT;;;,T.....~~~~....,,,TTTTT
TTTTT;;;;;T....~~~~~~....,,,TTTT
TTTTT;;;;;T....~~~~~~.....,,TTTT
TTTTTT;;;;TT....~~~~.......TTTTT
TTTTTTT;;;;TT.............TTTTTT
TTTTTTTT;;;;TTT.....*...TTTTTTTT
TTTTTTTTT;;;;TTTT.....TTTTTTTTTT
TTTTTTTTTT,,,,TTTT...TTTTTTTTTTT
TTTTTTTTTTT,,,,,,,...,,,TTTTTTTT
TTTTTTTTTTTTT,,,,,...,,,,,TTTTTT
TTTTTTTTTTTTTT.........,,,,TTTTT
TTTTTTTTTTTTT......*.....TTTTTTT
TTTTTTTTTTTTT............TTTTTTT
TTTTTTTTTTTTTT..........TTTTTTTT
TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
TTTTTTTTTTTTTTTTTTTTTTTTTTTTTTTT
"""
BOSQUE_TERRENO = {".": "suelo", "*": "suelo", ",": "hierba_alta", ";": "hierba_larga", "~": "estanque"}
BOSQUE = {
    "llegada": (18, 24),             # en el claro de abajo (el punto de VUELO)
    "dominante": (22, 3, "SPECIES_HERACROSS", 70, "ITEM_SILVER_POWDER"),   # en el claro de arriba a la derecha
    "objetos": [
        (0x1023, "bola", "ITEM_BIG_MUSHROOM", 6, 4),
        (0x1024, "oculta", "ITEM_TINY_MUSHROOM", 23, 24),
        (0x1025, "oculta", "ITEM_RAZOR_CLAW", 13, 11),
    ],
    "musica": "MUS_ROUTE119",
    "tiempo": "WEATHER_NONE",
}
FLORES = 0x004


def pintar_plano(plano, terreno, base_ident):
    """Un mapa de árboles, hierba, charcas y flores pintado con autotile.py (como el PRADO DE HADAS)."""
    import autotile as at
    filas = plano.strip().splitlines()
    alto, ancho = len(filas), len(filas[0])
    assert all(len(f) == ancho for f in filas), "las filas del plano no miden lo mismo"
    aprendiz = at.Aprendiz()
    valor = lambda m: aprendiz.valor.get(m, m)  # noqa: E731
    pintadas = aprendiz.pintar([[terreno.get(ch) for ch in f] for f in filas])
    c = [0] * (ancho * alto)
    for y in range(alto):
        for x in range(ancho):
            ch = filas[y][x]
            if ch == "T":
                c[y * ancho + x] = valor(at.arbol_normal(filas, x, y))
                continue
            v = pintadas[y][x]
            copa = at.copa_normal(filas, x, y, v & 0x3FF)
            if copa:
                v = valor(copa)
            elif ch == "*":
                assert all(filas[yy][xx] != "~" for yy in range(y - 1, y + 2) for xx in range(x - 1, x + 2)
                           if 0 <= yy < alto and 0 <= xx < ancho), ("flores junto a la charca", x, y)
                v = (v & ~0x3FF) | FLORES
            c[y * ancho + x] = v
    assert all(c), "casillas sin pintar"
    raras = aprendiz.revisar(c, ancho, alto, LAYOUTS[base_ident]["secondary_tileset"])
    print(f"Dualocke: parejas de piezas que el juego no usa: {len(raras)}")
    return filas, ancho, alto, c


def crear_bosque():
    base = json.loads(leer("data/maps/Route119/map.json"))["layout"]
    filas, ancho, alto, c = pintar_plano(BOSQUE_PLANO, BOSQUE_TERRENO, base)
    d = BOSQUE
    for (x, y) in [d["llegada"], d["dominante"][:2]] + [o[3:5] for o in d["objetos"]]:
        assert filas[y][x] in ".,;*" and not (c[y * ancho + x] >> 10) & 3, ("sitio fuera del suelo", x, y)
    return guardar_layout("BosqueEspejismo", ancho, alto, c, LAYOUTS[base])


# --- CUEVA ESPEJISMO ---
# Como las cuevas espejismo de Rubí Omega y Zafiro Alfa (roca, escalera de llegada y rocas de GOLPE ROCA): la
# planta B2F de la CUEVA GRANITO, entera, con sus rocas rompibles. Las escaleras se quedan de adorno (VUELO te deja
# en la de arriba a la derecha). Es de tipo ruta para poder irse con VUELO (dentro de una cueva no se puede).
# Solo la parte de abajo de la planta (filas 9-24): la de arriba solo se une a ella por escaleras a otra planta.
# La salita de arriba (x 13-18, filas 2-3 del recorte) tiene una sola entrada, en (15, 4): una roca de GOLPE ROCA
# la cierra y dentro está la Raíz Retorcida (abre la GUARIDA TORCIDA).
CUEVA_BASE, CUEVA_FILAS = "GraniteCave_B2F", (9, 25)
CUEVA_ROCA_NUEVA = (15, 4, "FLAG_TEMP_1F")   # la que cierra la salita de la raíz
CUEVA = {
    "llegada": (28, 13),             # junto a la escalera de abajo a la derecha (el punto de VUELO)
    "dominante": (24, 4, "SPECIES_TYRANITAR", 70, "ITEM_HARD_STONE"),   # en la sala grande de arriba a la derecha
    "objetos": [
        (0x1026, "bola", "ITEM_RED_SHARD", 16, 9),
        (0x1027, "oculta", "ITEM_BLUE_SHARD", 9, 4),
        (0x1028, "oculta", "ITEM_DEEP_SEA_TOOTH", 27, 10),
        (0x1029, "oculta", "ITEM_GNARLED_ROOT", 13, 2),   # en la salita que cierra la roca
    ],
    "musica": "MUS_PETALBURG_WOODS",
    "tiempo": "WEATHER_NONE",
}


def crear_cueva():
    m = json.loads(leer(f"data/maps/{CUEVA_BASE}/map.json"))
    base = LAYOUTS[m["layout"]]
    w, h = base["width"], base["height"]
    c = list(struct.unpack(f"<{w * h}H", open(base["blockdata_filepath"], "rb").read()))
    y0, y1 = CUEVA_FILAS
    c, h = c[y0 * w:y1 * w], y1 - y0
    d = CUEVA
    for (x, y) in [d["llegada"], d["dominante"][:2]] + [o[3:5] for o in d["objetos"] if o[1] == "bola"]:
        assert not (c[y * w + x] >> 10) & 3, ("sitio con colisión en la CUEVA ESPEJISMO", x, y)
    return guardar_layout("CuevaEspejismo", w, h, c, base)


def rocas_cueva():
    """Las rocas de GOLPE ROCA de la planta (las del recorte, con sus FLAG_TEMP) y la que cierra la salita."""
    m = json.loads(leer(f"data/maps/{CUEVA_BASE}/map.json"))
    y0, y1 = CUEVA_FILAS
    rocas = []
    for o in m["object_events"]:
        if o.get("graphics_id") == "OBJ_EVENT_GFX_BREAKABLE_ROCK" and y0 <= o["y"] < y1:
            o = dict(o)
            o["y"] -= y0
            rocas.append(o)
    x, y, flag = CUEVA_ROCA_NUEVA
    assert flag not in [r["flag"] for r in rocas]
    rocas.append(dict(rocas[0], x=x, y=y, flag=flag))
    return rocas


# --- MONTE ESPEJISMO ---
# Como los montes espejismo de Rubí Omega y Zafiro Alfa (roca anaranjada, terrazas, salientes y peñascos): la parte
# de arriba del PASO ABRUPTO (filas 0-30), sin sus PNJ. El montículo con la puerta de la GUARIDA
# MAGMA se quita: sigue el saliente de su izquierda. Las escaleras de arriba se quedan de adorno.
MONTE_BASE, MONTE_FILAS = "JaggedPass", (0, 31)
# (x, y) <- casilla de la que se copia (pieza, colisión y altura)
MONTE_RETOQUES = [((x, 16), (13, 16)) for x in range(14, 18)] + [((x, 17), (13, 17)) for x in range(15, 18)] + [((16, 18), (12, 18))]
MONTE = {
    "llegada": (17, 8),              # en la terraza de arriba (el punto de VUELO)
    "dominante": (16, 19, "SPECIES_AERODACTYL", 70, "ITEM_SHARP_BEAK"),   # delante de la vieja puerta
    "objetos": [
        (0x102A, "bola", "ITEM_GREEN_SHARD", 14, 7),
        (0x102B, "oculta", "ITEM_YELLOW_SHARD", 8, 10),
        (0x102C, "oculta", "ITEM_DEEP_SEA_SCALE", 7, 29),
    ],
    "musica": "MUS_ROUTE113",
    "tiempo": "WEATHER_SUNNY",
}


def crear_monte():
    m = json.loads(leer(f"data/maps/{MONTE_BASE}/map.json"))
    base = LAYOUTS[m["layout"]]
    w = base["width"]
    c = list(struct.unpack(f"<{w * base['height']}H", open(base["blockdata_filepath"], "rb").read()))
    y0, y1 = MONTE_FILAS
    c, h = c[y0 * w:y1 * w], y1 - y0
    for (x, y), (fx, fy) in MONTE_RETOQUES:
        c[y * w + x] = c[fy * w + fx]
    d = MONTE
    for (x, y) in [d["llegada"], d["dominante"][:2]] + [o[3:5] for o in d["objetos"] if o[1] == "bola"]:
        assert not (c[y * w + x] >> 10) & 3, ("sitio con colisión en el MONTE ESPEJISMO", x, y)
    return guardar_layout("MonteEspejismo", w, h, c, base)


# --- Registro: MAPSEC, mapa de la región, carteles, flags, grupos de mapas, scripts, puntos de VUELO ---
def registrar():
    hechos = [l for l in LUGARES if l[5]]
    # MAPSEC de los 11, al final (no se mueven los bits de las zonas de captura de las partidas guardadas)
    ruta = "src/data/region_map/region_map_sections.json"
    texto = leer(ruta)
    for clave, carpeta, nombre, (x, y), _, _ in LUGARES:
        assert len(nombre) <= 16, nombre
        if f'"{mapsec(carpeta)}"' not in texto:
            texto = co.insertar_en_lista(texto, "map_sections", {"id": mapsec(carpeta), "name": nombre,
                                                                 "x": x, "y": y, "width": 1, "height": 1})
    json.loads(texto)
    escribir(ruta, texto)
    # Su casilla en el mapa de la región (de mar, que estaba vacía)
    ruta = "src/data/region_map/region_map_layout.h"
    texto = leer(ruta)
    inicio = texto.index("sRegionMap_MapSectionLayout")
    fin = texto.index("};", inicio)
    filas = re.findall(r"\{[^{}]*\}", texto[inicio:fin])
    nuevas = list(filas)
    for clave, carpeta, nombre, (x, y), _, _ in LUGARES:
        ids = [s.strip() for s in nuevas[y][1:-1].split(",")]
        if ids[x] != mapsec(carpeta):
            assert ids[x] == "MAPSEC_NONE", (nombre, "la casilla no está vacía", ids[x])
            ids[x] = mapsec(carpeta)
            nuevas[y] = "{" + ", ".join(ids) + "}"
    trozo = texto[inicio:fin]
    for a, b in zip(filas, nuevas):
        trozo = trozo.replace(a, b, 1)
    escribir(ruta, texto[:inicio] + trozo + texto[fin:])
    # Zonas de captura hasta la última
    ruta = "src/dualocke.c"
    texto = leer(ruta)
    texto = re.sub(r"#define HOENN_EXTRA_MAPSEC_LAST  MAPSEC_\w+", f"#define HOENN_EXTRA_MAPSEC_LAST  {mapsec(LUGARES[-1][1])}", texto)
    escribir(ruta, texto)
    # Carteles (las dos tablas de map_name_popup.c)
    ruta = "src/map_name_popup.c"
    texto = leer(ruta)
    s = salto_de(texto)
    for tema in ("MAPPOPUP_THEME_WOOD", "MAPPOPUP_THEME_BW_DEFAULT"):
        anterior = f"    [MAPSEC_ISLA_DRAGON - KANTO_MAPSEC_COUNT] = {tema}, // Dualocke: zona nueva{s}"
        for clave, carpeta, *_ in LUGARES:
            linea = f"    [{mapsec(carpeta)} - KANTO_MAPSEC_COUNT] = {tema}, // Dualocke: Ultravuelo{s}"
            if linea not in texto:
                assert texto.count(anterior) == 1, (tema, anterior)
                texto = texto.replace(anterior, anterior + linea)
            anterior = linea
    escribir(ruta, texto)
    # Flags (en SaveBlock3)
    ruta = "include/constants/flags.h"
    texto = leer(ruta)
    s = salto_de(texto)
    if "FLAG_DUALOCKE_UV_ISLA " not in texto:
        lineas = ["", "// Dualocke: Ultravuelo (tools/dualocke/crear_ultravuelo.py). Lugar abierto en el mapa de VUELO, su dominante",
                  "// vencido o capturado y sus objetos (FLAG_DUALOCKE_UV_OBJ_<número>)."]
        for clave, carpeta, nombre, *_ in LUGARES:
            lineas.append(f"#define FLAG_DUALOCKE_UV_{clave:<32} 0x{FLAG_ABIERTO[clave]:04X} // {nombre}: abierto")
        for clave, carpeta, nombre, *_ in LUGARES:
            lineas.append(f"#define FLAG_DUALOCKE_DOMINANTE_{clave:<25} 0x{FLAG_DOMINANTE[clave]:04X} // {nombre}: dominante")
        a = f"#define DUALOCKE_FLAGS_END                      (DUALOCKE_FLAGS_START + DUALOCKE_FLAGS_COUNT - 1){s}"
        assert texto.count(a) == 1
        texto = texto.replace(a, a + s.join(lineas) + s)
    for clave, carpeta, *_ in hechos:
        d = globals()[clave]
        for flag, *_r in d["objetos"]:
            nombre = f"FLAG_DUALOCKE_UV_OBJ_{flag:04X}"
            if f"#define {nombre} " not in texto:
                a = f"#define FLAG_DUALOCKE_DOMINANTE_{LUGARES[-1][0]:<25} 0x{FLAG_DOMINANTE[LUGARES[-1][0]]:04X}"
                i = texto.index(a)
                i = texto.index(s, i) + len(s)
                texto = texto[:i] + f"#define {nombre:<40} 0x{flag:04X} // {carpeta}: objeto{s}" + texto[i:]
    escribir(ruta, texto)
    # Grupo de mapas, scripts y puntos de VUELO de los que ya tienen mapa
    grupos = leer("data/maps/map_groups.json")
    s = salto_de(grupos)
    for clave, carpeta, *_ in hechos:
        if f'"{carpeta}"' in grupos:
            continue
        d = json.loads(grupos)
        grupo = next(g for g in d["group_order"] if "IslaDragon" in d[g])
        ultimo = d[grupo][-1]
        a = f'"{ultimo}"{s}'
        i = grupos.index(a, grupos.index(f'"{grupo}": ['))
        grupos = grupos[:i] + f'"{ultimo}",{s}    "{carpeta}"{s}' + grupos[i + len(a):]
    json.loads(grupos)
    escribir("data/maps/map_groups.json", grupos)
    ruta = "data/event_scripts.s"
    texto = leer(ruta)
    s = salto_de(texto)
    anterior = '\t.include "data/maps/IslaDragon_Valle/scripts.inc" @ Dualocke: zona nueva'
    for clave, carpeta, *_ in hechos:
        linea = f'\t.include "data/maps/{carpeta}/scripts.inc" @ Dualocke: Ultravuelo'
        if linea not in texto:
            assert texto.count(anterior + s) == 1
            texto = texto.replace(anterior + s, anterior + s + linea + s)
        anterior = linea
    if "dualocke_ultravuelo.inc" not in texto:
        a = '\t.include "data/scripts/dualocke_liga.inc"' + s
        assert texto.count(a) == 1
        texto = texto.replace(a, a + '\t.include "data/scripts/dualocke_ultravuelo.inc"' + s)
    escribir(ruta, texto)
    ruta = "src/data/heal_locations.json"
    texto = leer(ruta)
    for clave, carpeta, *_ in hechos:
        x, y = globals()[clave]["llegada"]
        if f'"{heal(carpeta)}"' not in texto:
            texto = co.insertar_en_lista(texto, "heal_locations", {
                "id": heal(carpeta), "map": mapa(carpeta), "x": x, "y": y, "respawn_map": mapa(carpeta),
                "respawn_npc": "LOCALID_NONE", "respawn_x": x, "respawn_y": y})
    json.loads(texto)
    escribir(ruta, texto)
    # La tabla del juego (src/dualocke_ultravuelo.c)
    lineas = ["// Generado por tools/dualocke/crear_ultravuelo.py: no editar a mano.",
              "// Lugares del Ultravuelo con mapa: su MAPSEC, el flag que lo abre y su punto de VUELO.", "",
              "static const struct DualockeLugarUltravuelo sLugaresUltravuelo[] =", "{"]
    for clave, carpeta, *_ in hechos:
        lineas.append(f"    {{{mapsec(carpeta)}, FLAG_DUALOCKE_UV_{clave}, {heal(carpeta)}}},")
    lineas += ["};", ""]
    with open("src/data/dualocke_ultravuelo.h", "w", encoding="utf-8", newline=LF) as f:
        f.write(LF.join(lineas))


def main():
    registrar()
    crear_mapa_isla(crear_isla())
    crear_mapa("BosqueEspejismo", "BOSQUE", BOSQUE, crear_bosque(), "MAP_TYPE_ROUTE")
    crear_mapa("CuevaEspejismo", "CUEVA", CUEVA, crear_cueva(), "MAP_TYPE_ROUTE", rocas_cueva())
    crear_mapa("MonteEspejismo", "MONTE", MONTE, crear_monte(), "MAP_TYPE_ROUTE")
    print("Dualocke: Ultravuelo. Con mapa:", ", ".join(l[2] for l in LUGARES if l[5]))


if __name__ == "__main__":
    main()
