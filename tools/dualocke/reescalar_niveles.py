#!/usr/bin/env python3
"""
Dualocke: reescala los niveles de entrenadores y salvajes de Hoenn según la curva de caps.

Uso (desde la raíz del repo):
    python3 tools/dualocke/reescalar_niveles.py            # aplica los cambios
    python3 tools/dualocke/reescalar_niveles.py --resumen  # solo enseña el resumen por tramo

Los niveles originales se leen siempre del commit BASE (la expansion sin tocar), así que
el script se puede volver a lanzar tras cambiar la tabla y da siempre el mismo resultado.
Solo reescribe niveles: no toca especies, movimientos ni nada más, y deja intactos los
entrenadores y zonas que no estén asignados a un tramo (revanchas, postgame, Kanto…).

Reglas (decididas por Miguel, ver DUALOCKE.md, sección 5):
- Cada mapa pertenece a un tramo: el que hay entre una medalla y la siguiente.
- Entrenadores normales: del cap anterior - 3 al cap del tramo - 3, según lo fuerte
  que eran en el original dentro de su tramo.
- Líderes de gimnasio: el equipo entero al cap del tramo.
- Alto Mando, Plubio y Blasco en Calle Victoria: niveles fijos (JEFES_FIJOS).
- Jefes a mitad de tramo (rival, Magno, Aquiles, Blasco en Malvalona): el equipo entero
  3 niveles por encima de los entrenadores de ese punto, sin pasar del cap.
- Salvajes: 3 niveles por debajo de los entrenadores de su zona, con un margen de +-2.
- Casa Trampa: cada prueba va al tramo de la medalla que la abre.
- Revanchas (Match Call): cada escalón sube respecto al primer combate en la misma
  proporción que en el original, repartido dentro de los límites de su escalón
  (_2: 47-59, _3: 59-70, _4: 70-81, _5: 81-97). Las de los líderes y Blasco, a 100.
- Postgame (S.S. Marea, Cueva de Máximo, cuevas del postgame): entrenadores a 100 y
  salvajes a 97.
"""

import fnmatch
import json
import os
import re
import subprocess
import sys

BASE = "30988a58b"  # rh-hideout/pokeemerald-expansion en el momento del fork

TRAINERS = "src/data/trainers.party"
WILD = "src/data/wild_encounters.json"

# Cap que se sube al ganar la medalla de cada tramo (src/caps.c)
CAPS = {1: 16, 2: 23, 3: 32, 4: 43, 5: 50, 6: 62, 7: 73, 8: 84, 9: 100, 10: 100}  # 10 = postgame
# Límites de nivel de cada escalón de revancha (_2 a _5): los rangos de los tramos 6 a 9
LIMITES_REVANCHAS = {2: (47, 59), 3: (59, 70), 4: (70, 81), 5: (81, 97)}
INICIO_TRAMO_1 = 3   # nivel de los primeros entrenadores del juego
MARGEN_NORMALES = 3  # los entrenadores normales llegan hasta cap - 3
MARGEN_SALVAJES = 3  # salvajes = entrenadores de la zona - 3
SUBIDA_JEFES_MEDIO = 3  # jefes a mitad de tramo: +3 sobre los entrenadores de ese punto

# Mapas de cada tramo, en orden de historia (patrones sobre el id MAP_...)
TRAMOS = {
    1: ["ROUTE101", "ROUTE102", "ROUTE103", "ROUTE104", "PETALBURG_WOODS",
        "RUSTBORO_CITY", "RUSTBORO_CITY_GYM"],
    2: ["ROUTE116", "RUSTURF_TUNNEL", "DEWFORD_TOWN", "GRANITE_CAVE_*", "ROUTE106",
        "DEWFORD_TOWN_GYM",
        "MARISMA_AZULIZA",  # al oeste de AZULIZA (crear_marisma_azuliza.py; Miguel, 17/11/2026)
        # al norte del BOSQUE PETALIA, con CORTE (crear_bosque_frondoso.py; Miguel, 17/11/2026)
        "BOSQUE_FRONDOSO", "MANSION_OLVIDADA", "MANSION_OLVIDADA_DESVAN",
        # Biomas con baldosas de Rojo Fuego (crear_biomas_rojo_fuego.py; Miguel, 11/12/2026): ISLA DOJO, en barca desde AZULIZA
        "ISLA_DOJO", "ISLA_DOJO_DOJO"],
    3: ["ROUTE109", "ROUTE109_SEASHORE_HOUSE", "SLATEPORT_CITY",
        "SLATEPORT_CITY_OCEANIC_MUSEUM_*", "ROUTE110", "MAUVILLE_CITY", "ROUTE117",
        "MAUVILLE_CITY_GYM", "ROUTE110_TRICK_HOUSE_PUZZLE1",
        # CIÉNAGA TÓXICA, al sur de la RUTA 117 (crear_cienaga_toxica.py; Miguel, 17/11/2026)
        "CIENAGA_TOXICA",
        # CANTERA, por una cueva de la RUTA 116 junto al TÚNEL FERVERGAL (crear_cantera.py; Miguel, 21/11/2026)
        "CANTERA"],
    4: ["ROUTE111", "ROUTE112", "FIERY_PATH", "ROUTE113", "ROUTE114", "METEOR_FALLS_1F_1R",
        "ROUTE115", "MT_CHIMNEY", "JAGGED_PASS", "LAVARIDGE_TOWN_GYM_*", "ROUTE110_TRICK_HOUSE_PUZZLE2",
        # CUMBRE METEORO, por una cueva de la RUTA 115 (crear_cumbre_meteoro.py; Miguel, 17/11/2026)
        "CUMBRE_METEORO_LADERA", "CUMBRE_METEORO"],
    5: ["PETALBURG_CITY_GYM", "ROUTE110_TRICK_HOUSE_PUZZLE3",
        "GRUTA_IGNEA", "GRUTA_IGNEA_CAMARA",  # se llega con FUERZA, desde el SENDERO ÍGNEO (Miguel, 16/11/2026)
        # DESIERTO PROFUNDO y RUINAS ARENOSAS, desde el desierto de la RUTA 111 (crear_desierto_profundo.py)
        "DESIERTO_PROFUNDO", "RUINAS_ARENOSAS", "RUINAS_ARENOSAS_2F", "RUINAS_ARENOSAS_3F",
        "RUINAS_ARENOSAS_CAMARA"],
    6: ["PETALBURG_CITY", "ROUTE105", "ROUTE107", "ROUTE108", "ABANDONED_SHIP_*",
        "NEW_MAUVILLE_*", "MIRAGE_TOWER_*", "ROUTE118", "ROUTE123", "ROUTE119",
        "ROUTE119_WEATHER_INSTITUTE_*",
        # PRADO DE HADAS, al oeste del INSTITUTO METEOROLÓGICO (crear_prado_hadas.py; Miguel, 21/11/2026)
        "PRADO_HADAS", "ROUTE120", "FORTREE_CITY_GYM", "ROUTE110_TRICK_HOUSE_PUZZLE4",
        # BOSQUE SINIESTRO, al sur de la RUTA 123 (crear_bosque_siniestro.py; Miguel, 17/11/2026)
        "BOSQUE_SINIESTRO",
        # Biomas con baldosas de Rojo Fuego (crear_biomas_rojo_fuego.py; Miguel, 11/12/2026): CENTRAL TORMENTA (RUTA 118) y SELVA ARBORADA
        "CENTRAL_TORMENTA", "SELVA_ARBORADA"],
    7: ["ROUTE121", "SAFARI_ZONE_*", "LILYCOVE_CITY", "MT_PYRE_*", "ROUTE122",
        "MAGMA_HIDEOUT_*", "AQUA_HIDEOUT_*", "ROUTE124", "ROUTE125", "SHOAL_CAVE_*",
        "ROUTE126", "ROUTE127", "MOSSDEEP_CITY", "MOSSDEEP_CITY_GYM", "ROUTE110_TRICK_HOUSE_PUZZLE5",
        # Islas del ferry: una por medalla (Miguel, 16/11/2026; data/scripts/dualocke_islas.inc)
        "SOUTHERN_ISLAND_EXTERIOR", "SOUTHERN_ISLAND_INTERIOR",
        # ISLA NEVADA, al norte de la RUTA 124 (crear_isla_nevada.py)
        "ISLA_NEVADA", "ISLA_NEVADA_CUEVA",
        # PLAYA VOLCÁNICA, al oeste de la RUTA 122 (crear_playa_volcanica.py; Miguel, 17/11/2026)
        "PLAYA_VOLCANICA",
        # Biomas con baldosas de Rojo Fuego (crear_biomas_rojo_fuego.py; Miguel, 11/12/2026): SANTUARIO ASTRAL (RUTA 125), con la 6.ª medalla
        "SANTUARIO_ASTRAL"],
    8: ["MOSSDEEP_CITY_SPACE_CENTER_*", "UNDERWATER_*", "ROUTE128", "SEAFLOOR_CAVERN_*",
        "SOOTOPOLIS_CITY", "CAVE_OF_ORIGIN_*", "SKY_PILLAR_*", "ROUTE129", "ROUTE130",
        "ROUTE131", "PACIFIDLOG_TOWN", "ROUTE132", "ROUTE133", "ROUTE134",
        "SOOTOPOLIS_CITY_GYM_*", "ROUTE110_TRICK_HOUSE_PUZZLE6",
        "FARAWAY_ISLAND_ENTRANCE", "FARAWAY_ISLAND_INTERIOR",
        # Islas de las rutas del sur (crear_islas_sur.py; Miguel, 17/11/2026)
        "ISLA_DE_RUINAS", "ISLA_DE_RUINAS_TORRE", "ISLA_VOLCANICA", "ISLA_VOLCANICA_CRATER", "ISLA_ARENOSA",
        # ISLA DEL DRAGÓN, al sur de la RUTA 130 (crear_isla_dragon.py; Miguel, 21/11/2026)
        "ISLA_DRAGON", "ISLA_DRAGON_VALLE",
        # Ultravuelo: lugares a los que se vuela con la Flauta Eón (crear_ultravuelo.py; Miguel, 11/12/2026)
        "ISLA_ESPEJISMO", "BOSQUE_ESPEJISMO", "CUEVA_ESPEJISMO", "MONTE_ESPEJISMO",
        "CIELO_TORMENTOSO", "BOSQUE_SIN_SENDA", "CUEVA_FABULOSA", "GUARIDA_TORCIDA", "CAVERNA_ANONIMA", "LLANURA_IGNOTA", "ISLA_CRECIENTE"],
    9: ["EVER_GRANDE_CITY", "VICTORY_ROAD_*", "METEOR_FALLS_1F_2R", "METEOR_FALLS_B1F_*",
        "EVER_GRANDE_CITY_*S_ROOM", "ROUTE110_TRICK_HOUSE_PUZZLE7", "ROUTE110_TRICK_HOUSE_PUZZLE8",
        # (los nombres exactos: NAVEL_ROCK_* también cogería los mapas de Rojo Fuego, _FRLG)
        "BIRTH_ISLAND_HARBOR", "BIRTH_ISLAND_EXTERIOR", "NAVEL_ROCK_HARBOR", "NAVEL_ROCK_EXTERIOR",
        "NAVEL_ROCK_ENTRANCE", "NAVEL_ROCK_B1F", "NAVEL_ROCK_FORK", "NAVEL_ROCK_UP?", "NAVEL_ROCK_TOP",
        "NAVEL_ROCK_DOWN??", "NAVEL_ROCK_BOTTOM"],
    # Postgame: entrenadores a 100 y salvajes a 97
    10: ["SS_TIDAL_*", "METEOR_FALLS_STEVENS_CAVE", "DESERT_UNDERPASS", "ARTISAN_CAVE_*", "ALTERING_CAVE",
         "TERRA_CAVE_*", "MARINE_CAVE_*", "UNDERWATER_MARINE_CAVE"],
}

# Mapas cuyos entrenadores normales se alcanzan en un tramo posterior al de sus salvajes. Esos
# entrenadores se reescalan con el rango del tramo indicado, y no cuentan para el nivel de los
# salvajes ni de los estáticos de su mapa (que se quedan en el tramo del mapa).
# - Ruta 103: la hierba está junto a PUEBLO ESCASO (tramo 1), pero sus 8 entrenadores están en la
#   parte este, a la que solo se llega desde la Ruta 110 (tramo 3). Antes arrastraban a los
#   salvajes de la 103 a nivel 9-11 al principio del juego (encontrado jugando, 01/11/2026).
TRAMO_ENTRENADORES_DE_MAPA = {"MAP_ROUTE103": 3}

# Entrenadores sueltos que se alcanzan antes que el resto de su mapa (los encuentra
# tools/dualocke/alcance.py). Van al rango de ese tramo, según su nivel original. Se aplica al
# final: no cuentan para las bandas, los salvajes, los estáticos ni las revanchas, que se quedan
# como estaban (para no cambiar nada más de las partidas en curso).
# - RUTA 118, orilla oeste: se pisa nada más salir de MALVALONA (tramo 3), y el resto de la ruta
#   necesita SURF (tramo 6). Jorge se metió en un doble contra ROSA y DEANDRE a nivel 47 con el
#   cap a 32 (17/11/2026).
# - RUTA 111, parte sur: entre MALVALONA y las rocas de GOLPE ROCA (tramo 3); el resto, tramo 4.
TRAMO_DE_ENTRENADOR = {
    "TRAINER_ROSE_1": 3, "TRAINER_DEANDRE": 3, "TRAINER_WADE": 3, "TRAINER_DALTON_1": 3,
    "TRAINER_TYRON": 3, "TRAINER_CELINA": 3, "TRAINER_BIANCA": 3, "TRAINER_HAYDEN": 3,
}

# Pesca que se alcanza a pie antes que sus entrenadores (que se combaten con SURF): esos mapas
# pescan al nivel de la pesca de otro mapa del tramo en el que llegas andando, con la CAÑA VIEJA
# (AZULIZA, tramo 2) o en cuanto llegas (encontrado jugando, 11/11/2026: un Audino de nivel 44
# pescando junto a AZULIZA, en la RUTA 107).
# - CIUDAD PETALIA: el estanque de la ciudad (tramo 2, como AZULIZA).
# - RUTA 107: la orilla este de la isla de AZULIZA es de la RUTA 107 (tramo 2, como AZULIZA).
# - RUTA 118: la orilla oeste, al salir de MALVALONA (tramo 3, como la RUTA 110).
PESCA_COMO = {
    "MAP_PETALBURG_CITY": "MAP_DEWFORD_TOWN",
    "MAP_ROUTE107": "MAP_DEWFORD_TOWN",
    "MAP_ROUTE118": "MAP_ROUTE110",
}

LIDERES = {"TRAINER_ROXANNE_1", "TRAINER_BRAWLY_1", "TRAINER_WATTSON_1", "TRAINER_FLANNERY_1",
           "TRAINER_NORMAN_1", "TRAINER_WINONA_1", "TRAINER_TATE_AND_LIZA_1", "TRAINER_JUAN_1"}

# Liga: el as del Alto Mando entre 92 y 97 y Plubio a 100 (todo el equipo al mismo nivel)
JEFES_FIJOS = {"TRAINER_SIDNEY": 92, "TRAINER_PHOEBE": 94, "TRAINER_GLACIA": 95,
               "TRAINER_DRAKE": 97, "TRAINER_WALLACE": 100, "TRAINER_WALLY_VR_1": 90}

JEFES_MEDIO_TRAMO = ["TRAINER_MAY_*", "TRAINER_BRENDAN_*", "TRAINER_MAXIE_*", "TRAINER_ARCHIE",
                     "TRAINER_WALLY_MAUVILLE"]


def git_show(path):
    return subprocess.run(["git", "show", f"{BASE}:{path}"], capture_output=True, check=True,
                          encoding="utf-8").stdout


def tramo_de_mapa(map_id):
    nombre = map_id[len("MAP_"):]
    for tramo, patrones in TRAMOS.items():
        if any(fnmatch.fnmatchcase(nombre, p) for p in patrones):
            return tramo
    return None


def rango_tramo(tramo):
    if tramo == 10:  # postgame: todo a 100
        return CAPS[10], CAPS[10]
    inicio = INICIO_TRAMO_1 if tramo == 1 else CAPS[tramo - 1] - MARGEN_NORMALES
    return inicio, CAPS[tramo] - MARGEN_NORMALES


def percentil(valores, p):
    valores = sorted(valores)
    return valores[min(len(valores) - 1, int(p * (len(valores) - 1) + 0.5))]


def es_jefe_medio(nombre):
    return any(fnmatch.fnmatchcase(nombre, p) for p in JEFES_MEDIO_TRAMO) and not nombre.endswith("PLACEHOLDER")


def leer_entrenadores(texto):
    """Devuelve {TRAINER_X: [niveles]} en el orden de su equipo."""
    partes = re.split(r"^=== (TRAINER_\w+) ===[ \t]*$", texto, flags=re.M)
    return {partes[i]: [int(n) for n in re.findall(r"^Level:\s*(\d+)", partes[i + 1], re.M)]
            for i in range(1, len(partes), 2)}


def mapas_de_entrenadores():
    """Devuelve {TRAINER_X: MAP_...} según los scripts de cada mapa."""
    resultado = {}
    for carpeta in sorted(os.listdir("data/maps")):
        script = os.path.join("data/maps", carpeta, "scripts.inc")
        if not os.path.exists(script):
            continue
        with open(os.path.join("data/maps", carpeta, "map.json"), encoding="utf-8") as f:
            map_id = json.load(f)["id"]
        with open(script, encoding="utf-8") as f:
            # trainerbattle_* y multi_2_vs_2 (Magno y Tatiano en el Centro Espacial)
            for linea in re.findall(r"^\s*(?:trainerbattle|multi_)\w*\s+.*$", f.read(), re.M):
                for t in re.findall(r"\bTRAINER_\w+", linea):
                    resultado.setdefault(t, map_id)
    return resultado


def de_otro_tramo(t, mapas):
    """Entrenador normal de un mapa de TRAMO_ENTRENADORES_DE_MAPA (no cuenta para su mapa)."""
    return mapas.get(t) in TRAMO_ENTRENADORES_DE_MAPA and t not in LIDERES and t not in JEFES_FIJOS \
        and not es_jefe_medio(t)


def interpolar(v, vmin, vmax, nmin, nmax):
    if vmax <= vmin:
        return nmax
    v = min(max(v, vmin), vmax)
    return round(nmin + (v - vmin) * (nmax - nmin) / (vmax - vmin))


# Entrenadores que no salían en ningún mapa y ahora están en las zonas nuevas (Miguel, 16/11/2026):
# las islas del ferry y la GRUTA ÍGNEA.
# - Aunque alguno acabe en _2 o _3 no son revanchas: se reescalan como los normales de su mapa.
# - No cuentan para la banda de su tramo: así no se mueve el nivel de ningún otro entrenador ni de
#   los salvajes de las semillas en curso.
ENTRENADORES_ISLAS = {"TRAINER_TERRY", "TRAINER_CINDY_2", "TRAINER_MIKE_1", "TRAINER_AMY_AND_LIV_3",
                      "TRAINER_GINA_AND_MIA_2", "TRAINER_LUCAS_2", "TRAINER_GRUNT_UNUSED",
                      "TRAINER_DUDLEY", "TRAINER_KAYLEE",
                      # BOSQUE FRONDOSO y MANSIÓN OLVIDADA: el equipo lo escribe zonas_nuevas.py
                      "TRAINER_BRENDAN_PLACEHOLDER", "TRAINER_MAY_PLACEHOLDER", "TRAINER_LEAF",
                      "TRAINER_RED"}  # DARÍO, de la ISLA ARENOSA


def calcular_entrenadores(base, mapas):
    tramo_de = {t: tramo_de_mapa(m) for t, m in mapas.items()}
    tramo_de = {t: s for t, s in tramo_de.items() if s and t in base and base[t]
                and (t in ENTRENADORES_ISLAS or not re.search(r"_[2-5]$", t))}

    # Banda original de cada tramo: nivel del Pokémon más fuerte de cada entrenador normal
    bandas = {}
    for s in TRAMOS:
        # La Casa Trampa (opcional) no cuenta para la banda, para no mover la historia principal
        maximos = [max(base[t]) for t, ts in tramo_de.items() if ts == s and "TRICK_HOUSE" not in mapas[t]
                   and t not in LIDERES and t not in JEFES_FIJOS and not es_jefe_medio(t)
                   and t not in ENTRENADORES_ISLAS]
        if maximos:
            bandas[s] = (percentil(maximos, 0.10), percentil(maximos, 0.95))

    # Las bandas se calculan con el tramo del mapa (para no mover a nadie más); después, los de
    # TRAMO_ENTRENADORES_DE_MAPA pasan a su tramo
    for t in tramo_de:
        if de_otro_tramo(t, mapas):
            tramo_de[t] = TRAMO_ENTRENADORES_DE_MAPA[mapas[t]]

    nuevos = {}
    for t, s in tramo_de.items():
        lv = base[t]
        nmin, nmax = rango_tramo(s)
        vmin, vmax = bandas.get(s, (min(lv), max(lv)))
        if t in JEFES_FIJOS:
            nuevos[t] = [JEFES_FIJOS[t]] * len(lv)
        elif t in LIDERES:
            nuevos[t] = [CAPS[s]] * len(lv)
        elif es_jefe_medio(t):
            nivel = min(CAPS[s], interpolar(max(lv), vmin, vmax, nmin, nmax) + SUBIDA_JEFES_MEDIO)
            nuevos[t] = [nivel] * len(lv)
        else:
            nuevos[t] = [max(2, interpolar(v, vmin, vmax, nmin, nmax)) for v in lv]

    # Revanchas: cada escalón sube respecto al primer combate en la misma proporción que en
    # el original, y luego se reparte dentro de los límites de su escalón (las revanchas
    # empiezan con 5 medallas, así que nunca superan mucho el cap que se puede tener).
    # Las de los líderes (y de Blasco) son de postgame: todo a 100.
    proporcional = {}
    for revanchas in leer_revanchas():
        primero = revanchas[0]
        if primero not in nuevos or primero not in base:
            continue
        postgame = primero in LIDERES or primero in JEFES_FIJOS
        factor = max(nuevos[primero]) / max(base[primero])
        for escalon, t in enumerate(revanchas[1:], start=2):
            if t in base and base[t] and t not in nuevos:
                if postgame:
                    nuevos[t] = [CAPS[10]] * len(base[t])
                else:
                    proporcional[t] = (escalon, [v * factor for v in base[t]])
    for escalon, (lo, hi) in LIMITES_REVANCHAS.items():
        del_escalon = {t: lv for t, (e, lv) in proporcional.items() if e == escalon}
        if not del_escalon:
            continue
        vmin = min(min(lv) for lv in del_escalon.values())
        vmax = max(max(lv) for lv in del_escalon.values())
        for t, lv in del_escalon.items():
            nuevos[t] = [interpolar(v, vmin, vmax, lo, hi) for v in lv]
    return nuevos, tramo_de, bandas


def leer_revanchas():
    """Devuelve las filas de gRematchTable: [primer combate, revancha 2, 3...]."""
    with open("src/battle_setup.c", encoding="utf-8") as f:
        texto = f.read()
    return [re.findall(r"TRAINER_\w+", fila) for fila in re.findall(r"=\s*REMATCH\(([^)]*)\)", texto)]


def aplicar_entrenadores(texto, nuevos):
    partes = re.split(r"(^=== (?:TRAINER_\w+) ===[ \t]*$)", texto, flags=re.M)
    for i in range(1, len(partes), 2):
        nombre = re.match(r"=== (TRAINER_\w+) ===", partes[i]).group(1)
        if nombre not in nuevos:
            continue
        niveles = iter(nuevos[nombre])
        partes[i + 1] = re.sub(r"^(Level:\s*)\d+", lambda m: f"{m.group(1)}{next(niveles)}",
                               partes[i + 1], flags=re.M)
    return "".join(partes)


def calcular_salvajes(datos, nuevos, tramo_de, mapas, bandas):
    # Nivel de los entrenadores normales de cada mapa (media de su Pokémon más fuerte)
    nivel_mapa = {}
    for t, s in tramo_de.items():
        if t in LIDERES or t in JEFES_FIJOS or es_jefe_medio(t) or de_otro_tramo(t, mapas):
            continue
        nivel_mapa.setdefault(mapas[t], []).append(max(nuevos[t]))
    nivel_mapa = {m: round(sum(v) / len(v)) for m, v in nivel_mapa.items()}

    def reescalar(mons, objetivo):
        vmedia = sum(m["min_level"] + m["max_level"] for m in mons) / (2 * len(mons))
        desvio = max(max(abs(m["min_level"] - vmedia), abs(m["max_level"] - vmedia)) for m in mons)
        escala = min(1.0, 2 / desvio) if desvio else 0
        for m in mons:
            m["min_level"] = max(2, round(objetivo + (m["min_level"] - vmedia) * escala))
            m["max_level"] = max(m["min_level"], round(objetivo + (m["max_level"] - vmedia) * escala))

    resumen = {}
    objetivos = {}      # (mapa, tipo) -> nivel objetivo
    pendientes = []     # pesca de PESCA_COMO: se calcula al final, con la del mapa de referencia
    for grupo in datos["wild_encounter_groups"]:
        if grupo.get("label") != "gWildMonHeaders":
            continue
        for zona in grupo["encounters"]:
            s = tramo_de_mapa(zona["map"])
            if not s:
                continue
            nmin, nmax = rango_tramo(s)
            for tipo in ("land_mons", "water_mons", "rock_smash_mons", "fishing_mons", "hidden_mons"):
                if tipo not in zona:
                    continue
                if tipo == "fishing_mons" and zona["map"] in PESCA_COMO:
                    pendientes.append(zona)
                    continue
                mons = zona[tipo]["mons"]
                vmedia = sum(m["min_level"] + m["max_level"] for m in mons) / (2 * len(mons))
                if zona["map"] in nivel_mapa:
                    entrenadores = nivel_mapa[zona["map"]]
                elif s in bandas:
                    entrenadores = interpolar(vmedia, *bandas[s], nmin, nmax)
                else:
                    entrenadores = (nmin + nmax) // 2
                objetivo = max(2, entrenadores - MARGEN_SALVAJES)
                reescalar(mons, objetivo)
                objetivos[(zona["map"], tipo)] = objetivo
                resumen.setdefault(s, []).append(objetivo)
    for zona in pendientes:
        objetivo = objetivos[(PESCA_COMO[zona["map"]], "fishing_mons")]
        reescalar(zona["fishing_mons"]["mons"], objetivo)
        resumen.setdefault(tramo_de_mapa(zona["map"]), []).append(objetivo)
    return resumen


def main():
    solo_resumen = "--resumen" in sys.argv
    base = leer_entrenadores(git_show(TRAINERS))
    mapas = mapas_de_entrenadores()
    nuevos, tramo_de, bandas = calcular_entrenadores(base, mapas)

    with open(TRAINERS, encoding="utf-8", newline="") as f:
        texto = f.read()
    salvajes = json.loads(git_show(WILD))
    resumen_salvajes = calcular_salvajes(salvajes, nuevos, tramo_de, mapas, bandas)

    # Entrenadores sueltos que se alcanzan antes que su mapa: solo cambia su nivel
    for t, s in TRAMO_DE_ENTRENADOR.items():
        nmin, nmax = rango_tramo(s)
        nuevos[t] = [max(2, interpolar(v, *bandas[s], nmin, nmax)) for v in base[t]]
        tramo_de[t] = s

    # Los equipos que han cambiado de tamaño (jefes) los reescribe equipos_jefes.py
    actuales = leer_entrenadores(texto)
    nuevos = {t: n for t, n in nuevos.items() if t in actuales and len(actuales[t]) == len(n)}

    print("Tramo  Cap  Normales   Jefes (equipo)                 Salvajes")
    for s in TRAMOS:
        normales = [lv for t, ts in tramo_de.items() if ts == s and t in nuevos
                    and t not in LIDERES and t not in JEFES_FIJOS and not es_jefe_medio(t)
                    for lv in nuevos[t]]
        jefes = sorted({(t, nuevos[t][0]) for t, ts in tramo_de.items() if ts == s and t in nuevos
                        and (t in LIDERES or t in JEFES_FIJOS or es_jefe_medio(t))}, key=lambda x: x[1])
        jefes_txt = ", ".join(sorted({f"{t[8:].split('_')[0].title()} {n}" for t, n in jefes}))
        sv = resumen_salvajes.get(s, [])
        print(f"{s:>5}  {CAPS[s]:>3}  {min(normales, default=0):>3}-{max(normales, default=0):<3}   "
              f"{jefes_txt[:60]:<60}  {min(sv, default=0)}-{max(sv, default=0)}")

    if solo_resumen:
        return
    with open(TRAINERS, "w", encoding="utf-8", newline="") as f:
        f.write(aplicar_entrenadores(texto, nuevos))
    with open(WILD, "w", encoding="utf-8", newline="") as f:
        f.write(json.dumps(salvajes, indent=2, ensure_ascii=False) + "\n")
    print(f"\nReescalados {len(nuevos)} entrenadores y las zonas salvajes de Hoenn.")
    aplicar_estaticos(nuevos, tramo_de, mapas)


# Estáticos (combates con setwildbattle en los scripts):
# - Normales (Kecleon, Voltorb, Electrode): como jefes de zona, entrenadores de su mapa + 3,
#   sin pasar del cap del tramo.
# - Legendarios: al cap del tramo en que se puede llegar a ellos.
# Los regalos (givemon) se quedan con su nivel original, para entrenarlos.
# (archivo con el setwildbattle, mapa cuyo nivel se usa, regla)
ESTATICOS = [
    ("data/scripts/kecleon.inc", "MAP_ROUTE120", "zona"),        # Kecleon invisibles de las rutas 119 y 120
    ("data/maps/Route120/scripts.inc", "MAP_ROUTE120", "zona"),  # Kecleon del puente de Máximo
    ("data/maps/NewMauville_Inside/scripts.inc", "MAP_NEW_MAUVILLE_INSIDE", "zona"),
    ("data/maps/AquaHideout_B1F/scripts.inc", "MAP_AQUA_HIDEOUT_B1F", "zona"),
    ("data/maps/DesertRuins/scripts.inc", None, 8),   # Regis: hace falta Buceo (tramo 8)
    ("data/maps/IslandCave/scripts.inc", None, 8),
    ("data/maps/AncientTomb/scripts.inc", None, 8),
    ("data/maps/SkyPillar_Top/scripts.inc", None, 10),  # Rayquaza, Groudon y Kyogre: postgame
    ("data/maps/MarineCave_End/scripts.inc", None, 10),
    ("data/maps/TerraCave_End/scripts.inc", None, 10),
    ("data/maps/BattleFrontier_OutsideEast/scripts.inc", None, 10),  # Sudowoodo
    # Pokémon fuertes de las islas del ferry: al nivel del entrenador normal más fuerte de su tramo
    # (cap − 3): 70, 81 y 97
    ("data/maps/SouthernIsland_Interior/scripts.inc", "MAP_SOUTHERN_ISLAND_INTERIOR", "tope"),
    ("data/maps/FarawayIsland_Interior/scripts.inc", "MAP_FARAWAY_ISLAND_INTERIOR", "tope"),
    ("data/maps/BirthIsland_Exterior/scripts.inc", "MAP_BIRTH_ISLAND_EXTERIOR", "tope"),
    ("data/maps/NavelRock_Top/scripts.inc", "MAP_NAVEL_ROCK_TOP", "tope"),
    ("data/maps/NavelRock_Bottom/scripts.inc", "MAP_NAVEL_ROCK_BOTTOM", "tope"),
    # El guardián de las RUINAS ARENOSAS, igual (crear_desierto_profundo.py)
    ("data/maps/RuinasArenosas_Camara/scripts.inc", "MAP_RUINAS_ARENOSAS_CAMARA", "tope"),
    ("data/maps/GrutaIgnea_Camara/scripts.inc", "MAP_GRUTA_IGNEA_CAMARA", "tope"),
    ("data/maps/IslaNevada_Cueva/scripts.inc", "MAP_ISLA_NEVADA_CUEVA", "tope"),
    ("data/maps/MansionOlvidada_Desvan/scripts.inc", "MAP_MANSION_OLVIDADA_DESVAN", "tope"),
    ("data/maps/IslaDeRuinas_Torre/scripts.inc", "MAP_ISLA_DE_RUINAS_TORRE", "tope"),
    ("data/maps/IslaVolcanica_Crater/scripts.inc", "MAP_ISLA_VOLCANICA_CRATER", "tope"),
    ("data/maps/IslaArenosa/scripts.inc", "MAP_ISLA_ARENOSA", "tope"),
    ("data/maps/PlayaVolcanica/scripts.inc", "MAP_PLAYA_VOLCANICA", "tope"),
    ("data/maps/CumbreMeteoro/scripts.inc", "MAP_CUMBRE_METEORO", "tope"),
    ("data/maps/BosqueSiniestro/scripts.inc", "MAP_BOSQUE_SINIESTRO", "tope"),
    ("data/maps/CienagaToxica/scripts.inc", "MAP_CIENAGA_TOXICA", "tope"),
    ("data/maps/Cantera/scripts.inc", "MAP_CANTERA", "tope"),
    ("data/maps/PradoHadas/scripts.inc", "MAP_PRADO_HADAS", "tope"),
    ("data/maps/IslaDragon_Valle/scripts.inc", "MAP_ISLA_DRAGON_VALLE", "tope"),
    ("data/maps/IslaEspejismo/scripts.inc", "MAP_ISLA_ESPEJISMO", "tope"),
    ("data/maps/BosqueEspejismo/scripts.inc", "MAP_BOSQUE_ESPEJISMO", "tope"),
    ("data/maps/CuevaEspejismo/scripts.inc", "MAP_CUEVA_ESPEJISMO", "tope"),
    ("data/maps/MonteEspejismo/scripts.inc", "MAP_MONTE_ESPEJISMO", "tope"),
    ("data/maps/CieloTormentoso/scripts.inc", "MAP_CIELO_TORMENTOSO", "tope"),
    ("data/maps/BosqueSinSenda/scripts.inc", "MAP_BOSQUE_SIN_SENDA", "tope"),
    ("data/maps/CuevaFabulosa/scripts.inc", "MAP_CUEVA_FABULOSA", "tope"),
    ("data/maps/GuaridaTorcida/scripts.inc", "MAP_GUARIDA_TORCIDA", "tope"),
    ("data/maps/CavernaAnonima/scripts.inc", "MAP_CAVERNA_ANONIMA", "tope"),
    ("data/maps/LlanuraIgnota/scripts.inc", "MAP_LLANURA_IGNOTA", "tope"),
    ("data/maps/IslaCreciente/scripts.inc", "MAP_ISLA_CRECIENTE", "tope"),
    # Biomas con baldosas de Rojo Fuego (crear_biomas_rojo_fuego.py; Miguel, 11/12/2026)
    ("data/maps/IslaDojo_Dojo/scripts.inc", "MAP_ISLA_DOJO_DOJO", "tope"),
    ("data/maps/CentralTormenta/scripts.inc", "MAP_CENTRAL_TORMENTA", "tope"),
    ("data/maps/SelvaArborada/scripts.inc", "MAP_SELVA_ARBORADA", "tope"),
    ("data/maps/SantuarioAstral/scripts.inc", "MAP_SANTUARIO_ASTRAL", "tope"),
    # Dondozo y Tatsugiri de la MARISMA AZULIZA: la cala solo se alcanza con SURF (tramo 6)
    ("data/maps/MarismaAzuliza/scripts.inc", None, ("tope", 6)),
]


def aplicar_estaticos(nuevos, tramo_de, mapas):
    # Nivel de cada mapa: el Pokémon más fuerte de sus entrenadores normales, de media
    por_mapa = {}
    for t, s in tramo_de.items():
        if t in nuevos and t not in LIDERES and t not in JEFES_FIJOS and not es_jefe_medio(t) \
                and not de_otro_tramo(t, mapas):
            por_mapa.setdefault(mapas[t], []).append(max(nuevos[t]))
    for ruta, mapa, regla in ESTATICOS:
        if regla == "zona":
            tramo = tramo_de_mapa(mapa)
            if mapa in por_mapa:
                zona = round(sum(por_mapa[mapa]) / len(por_mapa[mapa]))
            else:
                zona = sum(rango_tramo(tramo)) // 2
            nivel = min(CAPS[tramo], zona + SUBIDA_JEFES_MEDIO)
        elif regla == "tope":
            nivel = CAPS[tramo_de_mapa(mapa)] - MARGEN_NORMALES
        elif isinstance(regla, tuple) and regla[0] == "tope":   # ("tope", tramo): el tope de otro tramo
            nivel = CAPS[regla[1]] - MARGEN_NORMALES
        else:
            nivel = CAPS[regla]
        with open(ruta, encoding="utf-8", newline="") as f:
            texto = f.read()
        texto = re.sub(r"(^\s*setwildbattle\s+SPECIES_\w+,\s*)\d+", lambda m: f"{m.group(1)}{nivel}", texto, flags=re.M)
        with open(ruta, "w", encoding="utf-8", newline="") as f:
            f.write(texto)
        print(f"Estáticos de {ruta}: nivel {nivel}")


if __name__ == "__main__":
    main()
