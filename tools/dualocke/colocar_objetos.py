#!/usr/bin/env python3
"""
Dualocke: reparte por el mapa de Hoenn las megapiedras, los objetos competitivos modernos y los
Ticket-Recuerdo (uno por ruta como mínimo, para el que recuerda movimientos de los Centros Pokémon).

Uso (desde la raíz del repo):
    python3 tools/dualocke/colocar_objetos.py            # coloca los que falten
    python3 tools/dualocke/colocar_objetos.py --resumen  # solo enseña dónde irían
    python3 tools/dualocke/colocar_objetos.py --mover    # mueve las Balls que tapan el paso (sin_salida.py)
    python3 tools/dualocke/colocar_objetos.py --repartir # reparte los objetos de los mapas amontonados
                                                         # (con --resumen, solo enseña cómo quedaría)

Cada megapiedra va en un mapa de la tabla, como bola de objeto ("bola") o como objeto oculto
("oculta"). La casilla se busca automáticamente cerca de algo que seguro se puede alcanzar
(un objeto o un entrenador que ya están en ese mapa): solo casillas transitables, a la misma
altura, sin otros objetos, puertas ni eventos, y en las que una Ball no tape el paso a una puerta, una
salida, una persona o un cartel (sin_salida.bolas_que_tapan; esto también lo mira el CI). Cada objeto usa su propio flag
(FLAG_ITEM_MEGA_..., FLAG_ITEM_COMP_... o FLAG_ITEM_TICKET_..., en include/constants/flags.h)
para no volver a aparecer.

Si una megapiedra ya está colocada (su flag aparece en el map.json), no se toca, así que se
puede volver a lanzar sin duplicar nada. Para moverla, se borra a mano de ese map.json.
"""

import json
import os
import re
import struct
import sys
from collections import deque

# (megapiedra, carpeta del mapa, "bola" u "oculta", pista opcional para elegir el ancla)
MEGAPIEDRAS = [
    ("BEEDRILLITE", "PetalburgWoods", "bola", None),
    ("SCOLIPITE", "PetalburgWoods", "bola", None),
    ("VENUSAURITE", "PetalburgWoods", "oculta", None),
    ("AGGRONITE", "GraniteCave_B2F", "bola", None),
    ("SABLENITE", "GraniteCave_B1F", "bola", None),
    ("STEELIXITE", "GraniteCave_1F", "bola", None),
    ("MAWILITE", "GraniteCave_B2F", "oculta", None),
    ("EXCADRITE", "RusturfTunnel", "bola", None),
    ("FLOETTITE", "Route104", "bola", None),
    ("ALAKAZITE", "Route116", "oculta", None),
    ("MEGANIUMITE", "Route117", "bola", None),
    ("LOPUNNITE", "Route117", "oculta", None),
    ("AUDINITE", "Route117", "oculta", None),
    ("MEOWSTICITE", "Route110_TrickHouseEnd", "bola", None),
    ("CHARIZARDITE_X", "FieryPath", "bola", None),
    ("HOUNDOOMINITE", "FieryPath", "bola", None),
    ("EMBOARITE", "FieryPath", "oculta", None),
    ("CAMERUPTITE", "JaggedPass", "bola", None),
    ("CHARIZARDITE_Y", "MtChimney", "bola", None),
    ("PYROARITE", "MtChimney", "oculta", None),
    ("GARCHOMPITE", "Route111", "bola", "DESERT|SANDSTORM|STARDUST"),
    ("TYRANITARITE", "Route111", "bola", "DESERT|SANDSTORM|STARDUST"),
    ("SCOVILLAINITE", "Route111", "oculta", "DESERT|SANDSTORM|STARDUST"),
    ("AERODACTYLITE", "MirageTower_4F", "bola", None),
    ("CLEFABLITE", "MeteorFalls_1F_1R", "bola", None),
    ("GLIMMORANITE", "MeteorFalls_1F_1R", "oculta", None),
    ("SKARMORITE", "Route113", "bola", None),
    ("SCRAFTINITE", "Route114", "oculta", None),
    ("MANECTITE", "NewMauville_Inside", "bola", None),
    ("AMPHAROSITE", "NewMauville_Inside", "bola", None),
    ("RAICHUNITE_X", "NewMauville_Inside", "bola", None),
    ("RAICHUNITE_Y", "NewMauville_Inside", "oculta", None),
    ("EELEKTROSSITE", "NewMauville_Inside", "bola", None),
    ("GOLISOPITE", "AbandonedShip_Rooms_B1F", "bola", None),
    ("GRENINJITE", "AbandonedShip_HiddenFloorCorridors", "oculta", None),
    ("HAWLUCHANITE", "Route118", "bola", None),
    ("HERACRONITE", "Route119", "bola", None),
    ("SCIZORITE", "Route119", "bola", None),
    ("VICTREEBELITE", "Route119", "bola", None),
    ("CHESNAUGHTITE", "Route119", "oculta", None),
    ("SCEPTILITE", "Route119", "bola", None),
    ("ABSOLITE", "Route120", "bola", None),
    ("ABSOLITE_Z", "Route120", "oculta", None),
    ("LUCARIONITE", "Route120", "bola", None),
    ("PIDGEOTITE", "Route123", "bola", None),
    ("STARAPTITE", "Route123", "bola", None),
    ("KANGASKHANITE", "SafariZone_Southwest", "bola", None),
    ("PINSIRITE", "SafariZone_Northwest", "bola", None),
    ("BANETTITE", "MtPyre_3F", "bola", None),
    ("CHANDELURITE", "MtPyre_4F", "bola", None),
    ("GOLURKITE", "MtPyre_5F", "bola", None),
    ("DELPHOXITE", "MtPyre_2F", "bola", None),
    ("CHIMECHITE", "MtPyre_Summit", "bola", None),
    ("GENGARITE", "MtPyre_6F", "oculta", None),
    ("BLAZIKENITE", "MagmaHideout_3F_3R", "bola", None),
    ("SWAMPERTITE", "AquaHideout_B1F", "bola", None),
    ("MALAMARITE", "LilycoveCity", "oculta", None),
    ("GLALITITE", "ShoalCave_LowTideIceRoom", "bola", None),
    ("ABOMASITE", "ShoalCave_LowTideIceRoom", "bola", None),
    ("FROSLASSITE", "ShoalCave_LowTideLowerRoom", "bola", None),
    ("CRABOMINITE", "ShoalCave_LowTideInnerRoom", "bola", None),
    ("BAXCALIBRITE", "ShoalCave_LowTideStairsRoom", "bola", None),
    ("SHARPEDONITE", "Underwater_Route124", "oculta", None),
    ("TATSUGIRINITE", "Underwater_Route126", "oculta", None),
    ("DRAGALGITE", "Route124", "bola", None),
    ("SLOWBRONITE", "Route126", "bola", None),
    ("FERALIGITE", "Route125", "bola", None),
    ("BLASTOISINITE", "Route127", "bola", None),
    ("GYARADOSITE", "Route127", "oculta", None),
    ("METAGROSSITE", "MossdeepCity", "oculta", None),
    ("STARMINITE", "Route130", "bola", None),
    ("ALTARIANITE", "SkyPillar_3F", "bola", None),
    ("DRAGONINITE", "SkyPillar_5F", "bola", None),
    ("DRAMPANITE", "SkyPillar_1F", "bola", None),
    ("GALLADITE", "VictoryRoad_1F", "bola", None),
    ("GARDEVOIRITE", "VictoryRoad_1F", "bola", None),
    ("GARCHOMPITE_Z", "VictoryRoad_B1F", "bola", None),
    ("LUCARIONITE_Z", "VictoryRoad_B2F", "bola", None),
    ("FALINKSITE", "VictoryRoad_B1F", "oculta", None),
    ("MEDICHAMITE", "VictoryRoad_B2F", "bola", None),
    ("SALAMENCITE", "MeteorFalls_B1F_2R", "bola", None),
]

# Objetos de las islas del ferry (Miguel, 16/11/2026; data/scripts/dualocke_islas.inc). Son objetos
# normales del suelo: con semilla, el randomizer los cambia como los demás.
OBJETOS_ISLAS = [
    ("PP_UP", "SouthernIsland_Exterior", "oculta", None),
    ("STAR_PIECE", "SouthernIsland_Exterior", "oculta", None),
    ("MAX_ELIXIR", "SouthernIsland_Interior", "oculta", None),
    ("BIG_NUGGET", "FarawayIsland_Entrance", "bola", None),
    ("PP_MAX", "FarawayIsland_Entrance", "oculta", None),
    ("ELIXIR", "FarawayIsland_Interior", "bola", None),
    ("COMET_SHARD", "BirthIsland_Exterior", "bola", None),
    ("PEARL_STRING", "NavelRock_Exterior", "oculta", None),
    ("PROTEIN", "NavelRock_Fork", "bola", None),
    ("CARBOS", "NavelRock_Fork", "oculta", None),
    ("BALM_MUSHROOM", "NavelRock_B1F", "oculta", None),
]

# Objetos de la GRUTA ÍGNEA (crear_gruta_ignea.py; Miguel, 16/11/2026), de fuego. Con semilla, al
# azar como los demás objetos del suelo.
# La pista es la vista del entrenador que se usa de referencia ("02" ÍGOR, "03" ROQUE, "04" el
# soldado), para que no salgan todos juntos.
OBJETOS_GRUTA = [
    ("FIRE_STONE", "GrutaIgnea", "bola", "03$"),
    ("MAGMARIZER", "GrutaIgnea", "bola", "04$"),
    ("CHARCOAL", "GrutaIgnea", "oculta", "02$"),
    ("LAVA_COOKIE", "GrutaIgnea", "oculta", "04$"),
]

# Objetos de la ISLA NEVADA y la CUEVA HELADA (crear_isla_nevada.py), de hielo. Con semilla, al azar.
# Después de colocarlos se movieron a mano en el map.json: los de la cueva, a los sitios de objetos de la
# sala de hielo de la CUEVA CARDUMEN (no tapan el pasillo); la Bola de Nieve, al banco de arena.
OBJETOS_NEVADA = [
    ("NEVER_MELT_ICE", "IslaNevada_Cueva", "bola", None),
    ("ICE_STONE", "IslaNevada_Cueva", "bola", None),
    ("SNOWBALL", "IslaNevada", "oculta", None),
]

# Objetos del DESIERTO PROFUNDO y las RUINAS ARENOSAS (crear_desierto_profundo.py). Con semilla, al azar.
# La Arena Fina y el Hueso Raro se movieron después a mano: el script los ponía delante de los entrenadores.
OBJETOS_DESIERTO = [
    ("SOFT_SAND", "DesiertoProfundo", "bola", None),
    ("STAR_PIECE", "DesiertoProfundo", "oculta", None),
    ("RARE_BONE", "RuinasArenosas", "bola", None),
    ("ODD_KEYSTONE", "RuinasArenosas", "oculta", None),
]

# MARISMA AZULIZA (crear_marisma_azuliza.py): un objeto y un Ticket-Recuerdo, como en cada ruta.
# Se movieron después a mano a la hierba alta (4,15 y 24,4): el script los ponía junto a TOMÁS.
OBJETOS_MARISMA = [("MIRACLE_SEED", "MarismaAzuliza", "bola", None)]
TICKETS_MARISMA = [("MARISMA_AZULIZA", "MarismaAzuliza", "bola", None)]

# BOSQUE FRONDOSO y MANSIÓN OLVIDADA (crear_bosque_frondoso.py): de bicho y planta en el bosque, de
# fantasma en la mansión, y un Ticket-Recuerdo en el bosque. Con semilla, al azar.
# Se movieron después a mano en los map.json: el script los ponía junto a SEBAS y ELVIRA (en su línea de
# visión) y, en el DESVÁN, en la casilla a la que se baja al entrar por la puerta.
OBJETOS_BOSQUE = [
    ("SILVER_POWDER", "BosqueFrondoso", "bola", None),
    ("BIG_ROOT", "BosqueFrondoso", "oculta", None),
    ("REAPER_CLOTH", "MansionOlvidada", "bola", None),
    ("CLEANSE_TAG", "MansionOlvidada", "bola", None),
    ("DUSK_STONE", "MansionOlvidada_Desvan", "bola", None),
]
TICKETS_BOSQUE = [("BOSQUE_FRONDOSO", "BosqueFrondoso", "bola", None)]

# Islas de las rutas del sur (crear_islas_sur.py). Con semilla, al azar.
# Al rehacer la ISLA VOLCÁNICA y la ISLA ARENOSA (17/11/2026), crear_islas_sur.py mueve los suyos al sitio que
# les toca en el dibujo nuevo (SITIO_OBJETOS).
OBJETOS_ISLAS_SUR = [
    ("WISE_GLASSES", "IslaDeRuinas_Torre", "bola", None),
    ("PP_UP", "IslaDeRuinas", "oculta", None),
    ("FLAME_ORB", "IslaVolcanica_Crater", "bola", None),
    ("FIRE_STONE", "IslaVolcanica_Crater", "oculta", None),
    ("BIG_PEARL", "IslaVolcanica", "oculta", None),
    ("SAFETY_GOGGLES", "IslaArenosa", "bola", None),
    ("PEARL_STRING", "IslaArenosa", "oculta", None),
]
TICKETS_ISLAS_SUR = [("ISLA_DE_RUINAS", "IslaDeRuinas", "bola", None),
                     ("ISLA_VOLCANICA", "IslaVolcanica_Crater", "bola", None),
                     ("ISLA_ARENOSA", "IslaArenosa", "bola", None)]

# BOSQUE SINIESTRO (crear_bosque_siniestro.py). Con semilla, al azar. crear_bosque_siniestro.py los pone en
# su sitio (SITIO_OBJETOS). Flags sueltos fuera de los bloques de arriba (ya no quedan bloques seguidos).
OBJETOS_SINIESTRO = [
    ("BLACK_GLASSES", "BosqueSiniestro", "bola", None),
    ("MOON_STONE", "BosqueSiniestro", "bola", None),
]
OBJETOS_SINIESTRO_OCULTOS = [("SPELL_TAG", "BosqueSiniestro", "oculta", None)]
TICKETS_SINIESTRO = [("BOSQUE_SINIESTRO", "BosqueSiniestro", "bola", None)]

# CIÉNAGA TÓXICA (crear_cienaga_toxica.py). Con semilla, al azar. crear_cienaga_toxica.py los pone en su sitio.
OBJETOS_CIENAGA = [
    ("POISON_BARB", "CienagaToxica", "bola", None),
    ("ABSORB_BULB", "CienagaToxica", "bola", None),
]
OBJETOS_CIENAGA_OCULTOS = [("TOXIC_PLATE", "CienagaToxica", "oculta", None)]
TICKETS_CIENAGA = [("CIENAGA_TOXICA", "CienagaToxica", "bola", None)]

# CANTERA (crear_cantera.py). Con semilla, al azar. crear_cantera.py los pone en su sitio (SITIO_OBJETOS).
# Flags sueltos: un grupo por flag.
OBJETOS_CANTERA = [("HARD_STONE", "Cantera", "bola", None)]
OBJETOS_CANTERA_2 = [("METAL_COAT", "Cantera", "bola", None)]
OBJETOS_CANTERA_OCULTOS = [("IRON_BALL", "Cantera", "oculta", None)]
TICKETS_CANTERA = [("CANTERA", "Cantera", "bola", None)]

# PRADO DE HADAS (crear_prado_hadas.py). Con semilla, al azar. crear_prado_hadas.py los pone en su sitio.
OBJETOS_PRADO = [("SHINY_STONE", "PradoHadas", "bola", None), ("SACHET", "PradoHadas", "bola", None)]
OBJETOS_PRADO_OCULTOS = [("FAIRY_FEATHER", "PradoHadas", "oculta", None)]
TICKETS_PRADO = [("PRADO_HADAS", "PradoHadas", "bola", None)]

# ISLA DEL DRAGÓN (crear_isla_dragon.py). Con semilla, al azar. crear_isla_dragon.py los pone en su sitio.
OBJETOS_DRAGON = [("DRAGON_SCALE", "IslaDragon_Valle", "bola", None)]
OBJETOS_DRAGON_OCULTOS = [("DRAGON_FANG", "IslaDragon_Valle", "oculta", None)]
TICKETS_DRAGON = [("ISLA_DRAGON", "IslaDragon_Valle", "bola", None)]

# PLAYA VOLCÁNICA (crear_playa_volcanica.py). Con semilla, al azar.
# Al rehacer la playa (17/11/2026) se movieron a mano tres: el Ticket-Recuerdo (19,17, junto al risco),
# la Perla oculta (22,4, en la arena de arriba) y la Piedra Agua (23,34, en la arena): habían quedado en el
# risco, en el mar y en el bajío.
OBJETOS_PLAYA = [
    ("WATER_STONE", "PlayaVolcanica", "bola", None),
    ("DAMP_ROCK", "PlayaVolcanica", "bola", None),
    ("PEARL", "PlayaVolcanica", "oculta", None),
]
TICKETS_PLAYA = [("PLAYA_VOLCANICA", "PlayaVolcanica", "bola", None)]

# CUMBRE METEORO (crear_cumbre_meteoro.py). Con semilla, al azar. Flags normales (0x1DE-0x1E1): en la
# zona del sistema ya no quedan libres que no sean diarios.
OBJETOS_CUMBRE = [
    ("HARD_STONE", "CumbreMeteoro_Ladera", "bola", None),
    ("DRAGON_SCALE", "CumbreMeteoro", "bola", None),
]
# Los objetos ocultos necesitan un flag a partir de FLAG_HIDDEN_ITEMS_START (0x1F4): si no, no compila
# ("Hidden Item flag ... is too small"). La Roca Helada iba en 0x1E0.
OBJETOS_CUMBRE_OCULTOS = [("ICY_ROCK", "CumbreMeteoro", "oculta", None)]
TICKETS_CUMBRE = [("CUMBRE_METEORO", "CumbreMeteoro_Ladera", "bola", None)]

# Megapiedras de las formas Gigamax (megas_gigamax.py; Miguel, 16/11/2026). Cada una en un sitio que
# pega con su Pokémon. Van en otro bloque de flags porque en el de arriba ya no caben.
MEGAPIEDRAS_GIGAMAX = [
    ("ORBEETLITE", "Route102", "bola", None),
    ("BUTTERFRITE", "Route104", "oculta", None),
    ("DREDNAWITE", "Route106", "bola", None),
    ("EEVINITE", "Route116", "bola", None),
    ("KINGLERITE", "Route109", "bola", None),
    ("MEOWTHITE", "SlateportCity", "oculta", None),
    ("PIKACHUNITE", "Route110", "bola", None),
    ("TOXTRICITITE", "NewMauville_Entrance", "bola", None),
    ("MACHAMPITE", "Route112", "bola", None),
    ("CENTISKORCHITE", "Route112", "oculta", None),
    ("COALOSSALITE", "JaggedPass", "oculta", None),
    ("CINDERACITE", "Route113", "oculta", None),
    ("APPLETUNITE", "Route114", "bola", None),
    ("COPPERAJAHITE", "Route115", "bola", None),
    ("SANDACONDITE", "Route111", "oculta", "DESERT|SANDSTORM|STARDUST"),
    ("GARBODORITE", "AbandonedShip_Corridors_B1F", "bola", None),
    ("CORVIKNIGHTITE", "FortreeCity", "oculta", None),
    ("SNORLAXITE", "Route121", "bola", None),
    ("GRIMMSNARLITE", "Route121", "oculta", None),
    ("INTELEONITE", "Route122", "bola", None),
    ("HATTERENITE", "MtPyre_1F", "bola", None),
    ("FLAPPLITE", "Route123", "oculta", None),
    ("ALCREMITE", "LilycoveCity", "bola", None),
    ("RILLABOOMITE", "SafariZone_Northeast", "bola", None),
    ("LAPRASITE", "Route128", "bola", None),
    ("DURALUDONITE", "VictoryRoad_1F", "oculta", None),
]

# Objetos competitivos de generaciones nuevas (misma estructura). Los más fuertes (Pañuelo
# Elegido, Chaleco Asalto, Gafas Elegidas, Vidasfera) van a partir del tramo 6.
COMPETITIVOS = [
    ("EVIOLITE", "Route116", "bola", None),
    ("FOCUS_SASH", "DewfordTown", "oculta", None),
    ("PUNCHING_GLOVE", "DewfordTown", "bola", None),
    ("MUSCLE_BAND", "Route106", "bola", None),
    ("BLUNDER_POLICY", "Route109", "oculta", None),
    ("RED_CARD", "SlateportCity", "oculta", None),
    ("WISE_GLASSES", "SlateportCity_OceanicMuseum_2F", "bola", None),
    ("WEAKNESS_POLICY", "Route110", "bola", None),
    ("EJECT_BUTTON", "Route110", "bola", None),
    ("TOXIC_ORB", "Route117", "bola", None),
    ("JOLLY_MINT", "Route117", "bola", None),
    ("TIMID_MINT", "Route117", "oculta", None),
    ("EJECT_PACK", "Route117", "oculta", None),
    ("THROAT_SPRAY", "VerdanturfTown", "oculta", None),
    ("LOADED_DICE", "MauvilleCity_GameCorner", "oculta", None),
    ("FLAME_ORB", "FieryPath", "bola", None),
    ("HEAT_ROCK", "MtChimney", "bola", None),
    ("SMOOTH_ROCK", "Route111", "bola", "DESERT|SANDSTORM|STARDUST"),
    ("SAFETY_GOGGLES", "Route111", "bola", "DESERT|SANDSTORM|STARDUST"),
    ("ROCKY_HELMET", "Route111", "bola", None),
    ("LIGHT_CLAY", "Route112", "bola", None),
    ("PROTECTIVE_PADS", "Route112", "oculta", None),
    ("WIDE_LENS", "Route113", "oculta", None),
    ("HEAVY_DUTY_BOOTS", "Route114", "bola", None),
    ("EXPERT_BELT", "Route115", "bola", None),
    ("BLACK_SLUDGE", "AbandonedShip_Corridors_B1F", "oculta", None),
    ("ELECTRIC_SEED", "NewMauville_Inside", "bola", None),
    ("BOOSTER_ENERGY", "NewMauville_Inside", "bola", None),
    ("AIR_BALLOON", "Route119_WeatherInstitute_2F", "bola", None),
    ("UTILITY_UMBRELLA", "Route119_WeatherInstitute_1F", "oculta", None),
    ("CHOICE_SCARF", "Route118", "bola", None),
    ("BIG_ROOT", "Route119", "bola", None),
    ("IMPISH_MINT", "Route119", "bola", None),
    ("CAREFUL_MINT", "Route119", "oculta", None),
    ("DAMP_ROCK", "Route120", "bola", None),
    ("ASSAULT_VEST", "Route120", "bola", None),
    ("GRASSY_SEED", "Route123", "bola", None),
    ("MIRROR_HERB", "Route123", "bola", None),
    ("BOLD_MINT", "Route123", "bola", None),
    ("CALM_MINT", "Route123", "oculta", None),
    ("CHOICE_SPECS", "Route121", "bola", None),
    ("ADAMANT_MINT", "SafariZone_South", "bola", None),
    ("MODEST_MINT", "SafariZone_Southeast", "oculta", None),
    ("LIFE_ORB", "MtPyre_Exterior", "bola", None),
    ("MISTY_SEED", "MtPyre_Summit", "oculta", None),
    ("ROOM_SERVICE", "LilycoveCity", "oculta", None),
    ("COVERT_CLOAK", "AquaHideout_B2F", "bola", None),
    ("ICY_ROCK", "ShoalCave_LowTideIceRoom", "bola", None),
    ("PSYCHIC_SEED", "MossdeepCity", "oculta", None),
    ("ZOOM_LENS", "MossdeepCity_SpaceCenter_1F", "bola", None),
    ("ABILITY_CAPSULE", "SootopolisCity", "oculta", None),
    ("CLEAR_AMULET", "MeteorFalls_B1F_1R", "bola", None),
    ("TERRAIN_EXTENDER", "SkyPillar_4F", "bola", None),
    ("ABILITY_SHIELD", "VictoryRoad_B1F", "bola", None),
    ("ABILITY_PATCH", "VictoryRoad_B2F", "oculta", None),
]

# Ticket-Recuerdo (es ITEM_HEART_SCALE con otro nombre). Aquí el primer campo no es el objeto
# sino el nombre del flag, porque todos son el mismo objeto. Uno por ruta en bola, y otro escondido
# en las rutas largas. Los ocultos van aparte porque su flag tiene que ser >= FLAG_HIDDEN_ITEMS_START.
TICKETS = [
    ("RUTA_101", "Route101", "bola", None),
    ("RUTA_102", "Route102", "bola", None),
    ("RUTA_103", "Route103", "bola", None),
    ("RUTA_104", "Route104", "bola", None),
    ("RUTA_105", "Route105", "bola", None),
    ("RUTA_106", "Route106", "bola", None),
    ("RUTA_107", "Route107", "bola", None),
    ("RUTA_108", "Route108", "bola", None),
    ("RUTA_109", "Route109", "bola", None),
    ("RUTA_110", "Route110", "bola", None),
    ("RUTA_111", "Route111", "bola", None),
    ("RUTA_112", "Route112", "bola", None),
    ("RUTA_113", "Route113", "bola", None),
    ("RUTA_114", "Route114", "bola", None),
    ("RUTA_115", "Route115", "bola", None),
    ("RUTA_116", "Route116", "bola", None),
    ("RUTA_117", "Route117", "bola", None),
    ("RUTA_118", "Route118", "bola", None),
    ("RUTA_119", "Route119", "bola", None),
    ("RUTA_120", "Route120", "bola", None),
    ("RUTA_121", "Route121", "bola", None),
    ("RUTA_122", "Route122", "bola", None),
    ("RUTA_123", "Route123", "bola", None),
    ("RUTA_124", "Route124", "bola", None),
    ("RUTA_125", "Route125", "bola", None),
    ("RUTA_126", "Route126", "bola", None),
    ("RUTA_127", "Route127", "bola", None),
    ("RUTA_128", "Route128", "bola", None),
    ("RUTA_129", "Route129", "bola", None),
    ("RUTA_130", "Route130", "bola", None),
    ("RUTA_131", "Route131", "bola", None),
    ("RUTA_132", "Route132", "bola", None),
    ("RUTA_133", "Route133", "bola", None),
    ("RUTA_134", "Route134", "bola", None),
]
TICKETS_OCULTOS = [
    ("RUTA_104_2", "Route104", "oculta", None),
    ("RUTA_110_2", "Route110", "oculta", None),
    ("RUTA_111_2", "Route111", "oculta", None),
    ("RUTA_113_2", "Route113", "oculta", None),
    ("RUTA_114_2", "Route114", "oculta", None),
    ("RUTA_117_2", "Route117", "oculta", None),
    ("RUTA_118_2", "Route118", "oculta", None),
    ("RUTA_119_2", "Route119", "oculta", None),
    ("RUTA_120_2", "Route120", "oculta", None),
    ("RUTA_121_2", "Route121", "oculta", None),
    ("RUTA_123_2", "Route123", "oculta", None),
]

# Cada grupo: (lista, prefijo del flag, primer flag, último flag del bloque libre, comentario,
# objeto fijo o None si el objeto es el primer campo de la lista)
GRUPOS = [
    (MEGAPIEDRAS, "FLAG_ITEM_MEGA_", 0x264, 0x2BB, "megapiedra en el mapa", None),
    (COMPETITIVOS, "FLAG_ITEM_COMP_", 0x493, 0x4C9, "objeto competitivo en el mapa", None),
    (MEGAPIEDRAS_GIGAMAX, "FLAG_ITEM_MEGA_", 0x4CA, 0x4E3, "megapiedra de forma Gigamax en el mapa", None),
    (TICKETS, "FLAG_ITEM_TICKET_", 0x021, 0x04F, "Ticket-Recuerdo en el mapa", "HEART_SCALE"),
    (TICKETS_OCULTOS, "FLAG_ITEM_TICKET_", 0x4E5, 0x4EF, "Ticket-Recuerdo oculto en el mapa", "HEART_SCALE"),
    (OBJETOS_ISLAS, "FLAG_ITEM_ISLA_", 0x8E5, 0x8EF, "objeto de las islas del ferry", None),
    (OBJETOS_CUMBRE, "FLAG_ITEM_CUMBRE_", 0x1DE, 0x1E0, "objeto de la CUMBRE METEORO", None),
    (OBJETOS_CUMBRE_OCULTOS, "FLAG_ITEM_CUMBRE_", 0x470, 0x470, "objeto de la CUMBRE METEORO", None),
    (TICKETS_CUMBRE, "FLAG_ITEM_TICKET_", 0x1E1, 0x1E1, "Ticket-Recuerdo en la CUMBRE METEORO", "HEART_SCALE"),
    (OBJETOS_PLAYA, "FLAG_ITEM_PLAYA_", 0x918, 0x91A, "objeto de la PLAYA VOLCÁNICA", None),
    (TICKETS_PLAYA, "FLAG_ITEM_TICKET_", 0x91C, 0x91C, "Ticket-Recuerdo en la PLAYA VOLCÁNICA", "HEART_SCALE"),
    (OBJETOS_ISLAS_SUR, "FLAG_ITEM_SUR_", 0x90C, 0x912, "objeto de las islas de las rutas del sur", None),
    (TICKETS_ISLAS_SUR, "FLAG_ITEM_TICKET_", 0x914, 0x916, "Ticket-Recuerdo en las islas del sur", "HEART_SCALE"),
    (OBJETOS_BOSQUE, "FLAG_ITEM_BOSQUE_", 0x900, 0x904, "objeto del BOSQUE FRONDOSO y la MANSIÓN OLVIDADA", None),
    (TICKETS_BOSQUE, "FLAG_ITEM_TICKET_", 0x908, 0x908, "Ticket-Recuerdo en el BOSQUE FRONDOSO", "HEART_SCALE"),
    (OBJETOS_MARISMA, "FLAG_ITEM_MARISMA_", 0x88F, 0x88F, "objeto de la MARISMA AZULIZA", None),
    (TICKETS_MARISMA, "FLAG_ITEM_TICKET_", 0x8E3, 0x8E3, "Ticket-Recuerdo en la MARISMA AZULIZA", "HEART_SCALE"),
    (OBJETOS_DESIERTO, "FLAG_ITEM_DESIERTO_", 0x8F0, 0x8F3, "objeto del DESIERTO PROFUNDO y las RUINAS ARENOSAS", None),
    (OBJETOS_GRUTA, "FLAG_ITEM_GRUTA_", 0x8F6, 0x8F9, "objeto de la GRUTA ÍGNEA", None),
    (OBJETOS_NEVADA, "FLAG_ITEM_NEVADA_", 0x8FA, 0x8FC, "objeto de la ISLA NEVADA", None),
    (OBJETOS_SINIESTRO, "FLAG_ITEM_SINIESTRO_", 0x4F9, 0x4FA, "objeto del BOSQUE SINIESTRO", None),
    # Los ocultos necesitan un flag >= FLAG_HIDDEN_ITEMS_START (0x1F4)
    (OBJETOS_SINIESTRO_OCULTOS, "FLAG_ITEM_SINIESTRO_", 0x468, 0x468, "objeto del BOSQUE SINIESTRO", None),
    (TICKETS_SINIESTRO, "FLAG_ITEM_TICKET_", 0x1AB, 0x1AB, "Ticket-Recuerdo en el BOSQUE SINIESTRO",
     "HEART_SCALE"),
    (OBJETOS_CIENAGA, "FLAG_ITEM_CIENAGA_", 0x054, 0x055, "objeto de la CIÉNAGA TÓXICA", None),
    (OBJETOS_CIENAGA_OCULTOS, "FLAG_ITEM_CIENAGA_", 0x479, 0x479, "objeto de la CIÉNAGA TÓXICA", None),
    (TICKETS_CIENAGA, "FLAG_ITEM_TICKET_", 0x1AA, 0x1AA, "Ticket-Recuerdo en la CIÉNAGA TÓXICA", "HEART_SCALE"),
    (OBJETOS_CANTERA, "FLAG_ITEM_CANTERA_", 0x068, 0x068, "objeto de la CANTERA", None),
    (OBJETOS_CANTERA_2, "FLAG_ITEM_CANTERA_", 0x0E9, 0x0E9, "objeto de la CANTERA", None),
    (OBJETOS_CANTERA_OCULTOS, "FLAG_ITEM_CANTERA_", 0x2D9, 0x2D9, "objeto de la CANTERA", None),
    (TICKETS_CANTERA, "FLAG_ITEM_TICKET_", 0x1DA, 0x1DA, "Ticket-Recuerdo en la CANTERA", "HEART_SCALE"),
    (OBJETOS_PRADO, "FLAG_ITEM_PRADO_", 0x8F4, 0x8F5, "objeto del PRADO DE HADAS", None),
    (OBJETOS_PRADO_OCULTOS, "FLAG_ITEM_PRADO_", 0x8FD, 0x8FD, "objeto del PRADO DE HADAS", None),
    (TICKETS_PRADO, "FLAG_ITEM_TICKET_", 0x8FE, 0x8FE, "Ticket-Recuerdo en el PRADO DE HADAS", "HEART_SCALE"),
    (OBJETOS_DRAGON, "FLAG_ITEM_DRAGON_", 0x905, 0x905, "objeto de la ISLA DEL DRAGÓN", None),
    (OBJETOS_DRAGON_OCULTOS, "FLAG_ITEM_DRAGON_", 0x906, 0x906, "objeto de la ISLA DEL DRAGÓN", None),
    (TICKETS_DRAGON, "FLAG_ITEM_TICKET_", 0x907, 0x907, "Ticket-Recuerdo en la ISLA DEL DRAGÓN", "HEART_SCALE"),
]
COMPORTAMIENTOS_OK = {"MB_NORMAL", "MB_TALL_GRASS", "MB_LONG_GRASS", "MB_SHORT_GRASS", "MB_DEEP_SAND",
                      "MB_SAND", "MB_CAVE", "MB_ASHGRASS", "MB_FOOTPRINTS",
                      "MB_INDOOR_ENCOUNTER",  # el suelo de madera del barco (MANSIÓN OLVIDADA)
                      "MB_SHALLOW_WATER"}  # la arena de los islotes de la RUTA 127 (ISLA ARENOSA)


def comportamientos():
    with open("include/constants/metatile_behaviors.h", encoding="utf-8") as f:
        texto = f.read()
    cuerpo = texto[texto.index("{", texto.index("enum")) + 1:texto.index("}")]
    nombres = [n.strip().split("=")[0].strip() for n in cuerpo.split(",")]
    nombres = [re.sub(r"//.*", "", n).strip() for n in nombres]
    return {n: i for i, n in enumerate(n for n in nombres if n)}


def atributos_tilesets():
    """Devuelve {gTileset_X: lista de comportamientos por metatile}."""
    with open("src/data/tilesets/metatiles.h", encoding="utf-8") as f:
        rutas = dict(re.findall(r"(gMetatileAttributes_\w+)\[\]\s*=\s*INCBIN_U16\(\"([^\"]+)\"\)", f.read()))
    with open("src/data/tilesets/headers.h", encoding="utf-8") as f:
        cabeceras = f.read()
    resultado = {}
    for nombre, cuerpo in re.findall(r"const struct Tileset (gTileset_\w+)\s*=\s*\{(.*?)\};", cabeceras, re.S):
        attr = re.search(r"\.metatileAttributes\s*=\s*(gMetatileAttributes_\w+)", cuerpo)
        if attr and attr.group(1) in rutas and os.path.exists(rutas[attr.group(1)]):
            datos = open(rutas[attr.group(1)], "rb").read()
            if "_frlg/" in rutas[attr.group(1)]:
                # Rojo Fuego: 4 bytes por metatile y el comportamiento en los 9 bits de abajo (el mismo enum)
                resultado[nombre] = [v & 0x1FF for v in struct.unpack(f"<{len(datos) // 4}I", datos)]
            else:
                resultado[nombre] = [v & 0xFF for v in struct.unpack(f"<{len(datos) // 2}H", datos)]
    return resultado


def division(layout):
    """Metatiles del primario: 512 en Esmeralda y 640 en los mapas con baldosas de Rojo Fuego
    (los biomas de crear_biomas_rojo_fuego.py)."""
    return 640 if "Frlg" in layout["primary_tileset"] else 512


def cargar_layouts():
    with open("data/layouts/layouts.json", encoding="utf-8") as f:
        return {l["id"]: l for l in json.load(f)["layouts"] if "id" in l}


def buscar_casilla(mapa, layout, tilesets, mb, tipo, pista, ocupadas, vale=lambda x, y: True):
    ancho, alto = layout["width"], layout["height"]
    datos = open(layout["blockdata_filepath"], "rb").read()
    celdas = struct.unpack(f"<{ancho * alto}H", datos)
    prim = tilesets.get(layout["primary_tileset"], [])
    sec = tilesets.get(layout["secondary_tileset"], [])

    def info(x, y):
        v = celdas[y * ancho + x]
        mt = v & 0x3FF
        d = division(layout)
        comp = (prim[mt] if mt < d and mt < len(prim) else
                sec[mt - d] if mt >= d and mt - d < len(sec) else -1)
        return (v >> 10) & 3, v >> 12, comp

    ok = {mb[n] for n in COMPORTAMIENTOS_OK if n in mb}
    anclas = [(o["x"], o["y"], o.get("flag", "") + o.get("trainer_sight_or_berry_tree_id", ""))
              for o in mapa.get("object_events", [])
              if o.get("graphics_id") == "OBJ_EVENT_GFX_ITEM_BALL" or o.get("trainer_type", "TRAINER_TYPE_NONE") != "TRAINER_TYPE_NONE"]
    anclas += [(b["x"], b["y"], b.get("flag", "")) for b in mapa.get("bg_events", []) if b.get("type") == "hidden_item"]
    # Si no hay objetos ni entrenadores, las puertas, escaleras y PNJ también se alcanzan
    anclas += [(w["x"], w["y"], "") for w in mapa.get("warp_events", [])]
    anclas += [(o["x"], o["y"], "") for o in mapa.get("object_events", [])]
    if pista:
        preferidas = [a for a in anclas if re.search(pista, a[2])]
        anclas = preferidas + [a for a in anclas if a not in preferidas]
    distancia = (1, 4) if tipo == "bola" else (3, 8)
    # Primero solo suelo firme (hierba, arena, cueva…); si no hay, también casillas como la del
    # ancla (agua, puentes), para que en las rutas de mar no salgan flotando si hay una playa
    for solo_suelo in (True, False):
        sitio = _buscar_desde_anclas(anclas, info, ancho, alto, ok, distancia, ocupadas, solo_suelo, vale)
        if sitio:
            return sitio
    return None


def _buscar_desde_anclas(anclas, info, ancho, alto, ok, distancia, ocupadas, solo_suelo, vale):
    for ax, ay, _ in anclas:
        if not (0 <= ax < ancho and 0 <= ay < alto):
            continue
        _, elev, comp_ancla = info(ax, ay)
        if elev in (0, 15):
            # Puertas y escaleras tienen altura "de transición": se usa la del suelo de al lado
            vecinas = [info(ax + dx, ay + dy)[1] for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
                       if 0 <= ax + dx < ancho and 0 <= ay + dy < alto and info(ax + dx, ay + dy)[0] == 0
                       and info(ax + dx, ay + dy)[1] not in (0, 15)]
            # Si todo el mapa es de transición (la GRUTA ÍGNEA, como la GUARIDA MAGMA), se queda en 0
            elev = vecinas[0] if vecinas else elev
        vistos = {(ax, ay)}
        cola = deque([(ax, ay, 0)])
        while cola:
            x, y, d = cola.popleft()
            if distancia[0] <= d <= distancia[1] and (x, y) not in ocupadas:
                col, e, comp = info(x, y)
                if col == 0 and e == elev and (comp in ok or (not solo_suelo and comp == comp_ancla)) and vale(x, y):
                    return x, y, elev
            if d >= distancia[1]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < ancho and 0 <= ny < alto and (nx, ny) not in vistos:
                    col, e, _ = info(nx, ny)
                    if col == 0 and e == elev:
                        vistos.add((nx, ny))
                        cola.append((nx, ny, d + 1))
    return None


def insertar_en_lista(crudo, clave, objeto):
    """Añade un elemento al final de la lista `clave` del map.json sin tocar el resto del formato."""
    salto = "\r\n" if "\r\n" in crudo else "\n"
    inicio = crudo.index(f'"{clave}": [') + len(f'"{clave}": [')
    nivel, i = 1, inicio
    while nivel:
        nivel += {"[": 1, "]": -1}.get(crudo[i], 0)
        i += 1
    fin = i - 1  # posición del ] que cierra la lista
    elemento = salto.join("    " + l for l in json.dumps(objeto, indent=2, ensure_ascii=False).splitlines())
    if crudo[inicio:fin].strip():
        return crudo[:inicio] + crudo[inicio:fin].rstrip() + "," + salto + elemento + salto + "  " + crudo[fin:]
    return crudo[:inicio] + salto + elemento + salto + "  " + crudo[fin:]


def asegurar_flags(lista, prefijo, primero, ultimo, comentario, fijo=None):
    ruta = "include/constants/flags.h"
    with open(ruta, encoding="utf-8", newline="") as f:
        texto = f.read()
    for i, (objeto, _, _, _) in enumerate(lista):
        valor = primero + i
        assert valor <= ultimo, f"no quedan flags libres en el bloque 0x{primero:03X}-0x{ultimo:03X}"
        nombre = f"{prefijo}{objeto}"
        if nombre in texto:
            continue
        # Los de antes del sistema van como "0x123"; los del sistema, como "(SYSTEM_FLAGS + 0x85)"
        antigua = re.search(rf"^#define FLAG_UNUSED_0x{valor:03X}\s+(0x{valor:X}\b|\(SYSTEM_FLAGS \+ 0x[0-9A-F]+\)).*$",
                            texto, re.M)
        assert antigua, f"el flag 0x{valor:03X} ya no está libre"
        texto = texto.replace(antigua.group(0),
                              f"#define {nombre:<34} 0x{valor:03X} // Dualocke: {comentario}")
    with open(ruta, "w", encoding="utf-8", newline="") as f:
        f.write(texto)


def mover_las_que_tapan():
    """Mueve a la casilla buena más cercana (a 1-4 pasos) cada Ball nuestra que tape el paso. Solo cambia su x e y
    en el map.json, sin quitarla de la lista: así no cambia el número de los demás objetos del mapa, que usan los
    scripts."""
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import alcance  # noqa: E402
    import sin_salida  # noqa: E402
    mb, tilesets, layouts = comportamientos(), atributos_tilesets(), cargar_layouts()
    mundo, llegadas = alcance.Mundo(), sin_salida.llegadas_por_script()
    for mid, m in sorted(mundo.mapas.items()):
        if m["carpeta"].endswith("_Frlg"):
            continue
        for (bx, by), tapa in sin_salida.bolas_que_tapan(mundo, mid, llegadas.get(mid, set())):
            ruta = os.path.join(m["carpeta"], "map.json")
            with open(ruta, encoding="utf-8", newline="") as f:
                crudo = f.read()
            mapa = json.loads(crudo)
            bola = next(o for o in mapa["object_events"] if (o["x"], o["y"]) == (bx, by) and "ITEM_BALL" in o["graphics_id"])
            ocupadas = {(o["x"], o["y"]) for o in mapa.get("object_events", []) + mapa.get("bg_events", [])
                        + mapa.get("warp_events", []) + mapa.get("coord_events", [])}
            mundo.mapas[mid] = dict(mapa, carpeta=m["carpeta"])
            # Se prueba con la Ball ya quitada de donde estaba
            mundo.mapas[mid]["object_events"] = [o for o in mapa["object_events"] if o is not bola]
            layout = layouts[mapa["layout"]]
            ancho, alto = layout["width"], layout["height"]
            celdas = struct.unpack(f"<{ancho * alto}H", open(layout["blockdata_filepath"], "rb").read())
            prim, sec = tilesets.get(layout["primary_tileset"], []), tilesets.get(layout["secondary_tileset"], [])

            def info(x, y):
                v = celdas[y * ancho + x]
                mt = v & 0x3FF
                d = division(layout)
                comp = (prim[mt] if mt < d and mt < len(prim) else
                        sec[mt - d] if mt >= d and mt - d < len(sec) else -1)
                return (v >> 10) & 3, v >> 12, comp

            def vale(x, y):
                return not sin_salida.bolas_que_tapan(mundo, mid, llegadas.get(mid, set()), [(x, y)])
            ok = {mb[n] for n in COMPORTAMIENTOS_OK if n in mb}
            sitio = None
            for solo_suelo in (True, False):
                sitio = sitio or _buscar_desde_anclas([(bx, by, "")], info, ancho, alto, ok, (1, 4), ocupadas, solo_suelo, vale)
            if not sitio:
                print(f"{mid}: la Ball de ({bx}, {by}) tapa {', '.join(tapa[:2])} y no hay sitio cerca: hay que moverla a mano")
                continue
            x, y, _ = sitio
            # Cambia "x" e "y" solo dentro del bloque de esta Ball (se busca por su flag, que es único)
            i = crudo.index(f'"flag": "{bola["flag"]}"')
            ini = crudo.rindex("{", 0, i)
            bloque = crudo[ini:i]
            bloque = re.sub(r'"x": \d+', f'"x": {x}', bloque, count=1)
            bloque = re.sub(r'"y": \d+', f'"y": {y}', bloque, count=1)
            crudo = crudo[:ini] + bloque + crudo[i:]
            json.loads(crudo)
            with open(ruta, "w", encoding="utf-8", newline="") as f:
                f.write(crudo)
            mundo.mapas[mid] = dict(json.loads(crudo), carpeta=m["carpeta"])
            print(f"{mid}: Ball {bola['flag']} de ({bx}, {by}) a ({x}, {y})")


# Repartir (Jorge y Miguel, 22/11/2026): con buscar_casilla() todos los objetos de un mapa acababan en la misma ancla
# (la primera que tenía sitio): hasta 11 en un cuadrado de 7x7 en la RUTA 119. --repartir los vuelve a colocar,
# solo en los mapas amontonados, lo más lejos posible de los demás objetos del mapa. Cada objeto solo va a casillas a
# las que se llega en el mismo tramo que a la suya (alcance.py): no se adelanta ni se retrasa ninguno. Y siguen en su
# contexto (Jorge, 22/11/2026): con la pista de su tabla (las del desierto de la RUTA 111, junto a lo del desierto) y en el
# mismo tipo de suelo que antes (arena, hierba alta, cueva…).
TERRENOS = {"MB_SAND": "arena", "MB_DEEP_SAND": "arena", "MB_FOOTPRINTS": "arena", "MB_TALL_GRASS": "hierba",
            "MB_LONG_GRASS": "hierba", "MB_ASHGRASS": "ceniza", "MB_CAVE": "cueva", "MB_SHALLOW_WATER": "agua"}
NUESTROS = re.compile(r"^FLAG_ITEM_(MEGA|COMP|TICKET)_")
AMONTONADO = 5  # objetos en un cuadrado de 7x7 a partir de los que se reparte el mapa


def objetos_del_mapa(mapa):
    """[(x, y, flag, "bola"/"oculta")] de las Balls y los objetos ocultos de un mapa."""
    lista = [(o["x"], o["y"], str(o.get("flag", "")), "bola") for o in mapa.get("object_events", [])
             if o.get("graphics_id") == "OBJ_EVENT_GFX_ITEM_BALL"]
    return lista + [(b["x"], b["y"], b.get("flag", ""), "oculta") for b in mapa.get("bg_events", [])
                    if b.get("type") == "hidden_item"]


def montón(objetos):
    """Cuántos objetos hay, como mucho, en un cuadrado de 7x7 alrededor de uno de ellos."""
    return max((sum(1 for q in objetos if abs(q[0] - p[0]) <= 3 and abs(q[1] - p[1]) <= 3) for p in objetos), default=0)


def _casillas_desde_anclas(anclas, info, ancho, alto, ok, distancia, ocupadas, solo_suelo):
    """Todas las casillas buenas a distancia[0]-distancia[1] pasos de alguna ancla (como _buscar_desde_anclas,
    pero sin quedarse con la primera)."""
    sitios = {}
    for ax, ay, _ in anclas:
        if not (0 <= ax < ancho and 0 <= ay < alto):
            continue
        _, elev, comp_ancla = info(ax, ay)
        if elev in (0, 15):
            vecinas = [info(ax + dx, ay + dy)[1] for dx, dy in ((0, 1), (0, -1), (1, 0), (-1, 0))
                       if 0 <= ax + dx < ancho and 0 <= ay + dy < alto and info(ax + dx, ay + dy)[0] == 0
                       and info(ax + dx, ay + dy)[1] not in (0, 15)]
            elev = vecinas[0] if vecinas else elev
        vistos = {(ax, ay)}
        cola = deque([(ax, ay, 0)])
        while cola:
            x, y, d = cola.popleft()
            if distancia[0] <= d <= distancia[1] and (x, y) not in ocupadas and (x, y) not in sitios:
                col, e, comp = info(x, y)
                if col == 0 and e == elev and (comp in ok or (not solo_suelo and comp == comp_ancla)):
                    sitios[(x, y)] = elev
            if d >= distancia[1]:
                continue
            for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
                nx, ny = x + dx, y + dy
                if 0 <= nx < ancho and 0 <= ny < alto and (nx, ny) not in vistos:
                    col, e, _ = info(nx, ny)
                    if col == 0 and e == elev:
                        vistos.add((nx, ny))
                        cola.append((nx, ny, d + 1))
    return sitios


def repartir(solo_resumen=False):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import alcance  # noqa: E402
    import sin_salida  # noqa: E402
    mb, tilesets, layouts = comportamientos(), atributos_tilesets(), cargar_layouts()
    ok = {mb[n] for n in COMPORTAMIENTOS_OK if n in mb}
    terreno_de = {mb[n]: t for n, t in TERRENOS.items() if n in mb}
    pistas = {prefijo + objeto: pista for lista, prefijo, *_ in GRUPOS for objeto, _, _, pista in lista}
    mundo, llegadas = alcance.Mundo(), sin_salida.llegadas_por_script()
    tramo_de = {}
    for t in range(9, 0, -1):
        for casilla in alcance.alcanzables(mundo, t):
            tramo_de[casilla] = t
    movidos = 0
    for mid, m in sorted(mundo.mapas.items()):
        carpeta = m["carpeta"]
        if carpeta.endswith("_Frlg"):
            continue
        ruta = os.path.join(carpeta, "map.json")
        with open(ruta, encoding="utf-8", newline="") as f:
            crudo = f.read()
        mapa = json.loads(crudo)
        objetos = objetos_del_mapa(mapa)
        antes = montón(objetos)
        nuestros = [o for o in objetos if NUESTROS.match(o[2])]
        if antes < AMONTONADO or not nuestros:
            continue
        flags = {o[2] for o in nuestros}
        # El mapa sin nuestros objetos: de ahí salen las anclas, las casillas ocupadas y lo que tapa una Ball
        trabajo = dict(mapa, object_events=[o for o in mapa.get("object_events", []) if str(o.get("flag", "")) not in flags],
                       bg_events=[b for b in mapa.get("bg_events", []) if b.get("flag", "") not in flags])
        fijos = [(o[0], o[1]) for o in objetos if o[2] not in flags]
        ocupadas = {(e["x"], e["y"]) for k in ("object_events", "bg_events", "warp_events", "coord_events")
                    for e in trabajo.get(k, [])}
        anclas = [(o["x"], o["y"], str(o.get("flag", "")) + str(o.get("trainer_sight_or_berry_tree_id", "")))
                  for o in trabajo.get("object_events", [])
                  if o.get("graphics_id") == "OBJ_EVENT_GFX_ITEM_BALL" or o.get("trainer_type", "TRAINER_TYPE_NONE") != "TRAINER_TYPE_NONE"]
        anclas += [(b["x"], b["y"], b.get("flag", "") + b.get("item", "")) for b in trabajo.get("bg_events", [])
                   if b.get("type") == "hidden_item"]
        anclas += [(w["x"], w["y"], "") for w in trabajo.get("warp_events", [])]
        anclas += [(o["x"], o["y"], "") for o in trabajo.get("object_events", [])]
        layout = layouts[mapa["layout"]]
        ancho, alto = layout["width"], layout["height"]
        celdas = struct.unpack(f"<{ancho * alto}H", open(layout["blockdata_filepath"], "rb").read())
        prim, sec = tilesets.get(layout["primary_tileset"], []), tilesets.get(layout["secondary_tileset"], [])

        def info(x, y):
            v = celdas[y * ancho + x]
            mt = v & 0x3FF
            d = division(layout)
            comp = (prim[mt] if mt < d and mt < len(prim) else
                    sec[mt - d] if mt >= d and mt - d < len(sec) else -1)
            return (v >> 10) & 3, v >> 12, comp

        puestos = []
        nuevos = {}
        # Primero las Balls (tienen menos sitios: no pueden tapar el paso), en el orden del map.json
        for x0, y0, flag, tipo in sorted(nuestros, key=lambda o: o[3] != "bola"):
            distancia = (1, 4) if tipo == "bola" else (3, 8)
            tramo = tramo_de.get((mid, x0, y0))
            terreno = terreno_de.get(info(x0, y0)[2], "suelo")
            pista = pistas.get(flag)
            suyas = [a for a in anclas if pista and re.search(pista, a[2])] or anclas
            sitios = {}
            for solo_suelo in (True, False):
                sitios = _casillas_desde_anclas(suyas, info, ancho, alto, ok, distancia, ocupadas, solo_suelo)
                sitios = {c: e for c, e in sitios.items() if tramo_de.get((mid,) + c) == tramo}
                mismo = {c: e for c, e in sitios.items() if terreno_de.get(info(*c)[2], "suelo") == terreno}
                sitios = mismo or sitios
                if sitios:
                    break
            otros = fijos + puestos

            def lejania(c):
                return min(((c[0] - a) ** 2 + (c[1] - b) ** 2 for a, b in otros), default=10 ** 6)
            elegido = None
            mundo.mapas[mid] = dict(trabajo, carpeta=carpeta)
            for c in sorted(sitios, key=lambda c: (-lejania(c), c[1], c[0])):
                if tipo != "bola" or not sin_salida.bolas_que_tapan(mundo, mid, llegadas.get(mid, set()), [c]):
                    elegido = c
                    break
            if not elegido:
                print(f"{carpeta}: {flag} no tiene otro sitio, se queda en ({x0}, {y0})")
                elegido, elev = (x0, y0), None
            else:
                elev = sitios[elegido]
            puestos.append(elegido)
            ocupadas.add(elegido)
            nuevos[flag] = (elegido, elev)
            # Para lo que tapa la siguiente Ball, esta ya cuenta
            lista = "object_events" if tipo == "bola" else "bg_events"
            original = next(e for e in mapa[lista] if str(e.get("flag", "")) == flag)
            trabajo[lista] = trabajo[lista] + [dict(original, x=elegido[0], y=elegido[1])]
        despues = montón(fijos + puestos)
        print(f"{carpeta}: {len(nuestros)} objetos, montón de {antes} -> {despues}")
        for flag, ((x, y), elev) in nuevos.items():
            print(f"    {flag}: -> ({x}, {y}), tramo {tramo_de.get((mid, x, y))}, {terreno_de.get(info(x, y)[2], 'suelo')}")
            # Solo se cambian x, y y altura dentro del bloque de este objeto (se busca por su flag, que es único)
            i = crudo.index(f'"flag": "{flag}"')
            ini, fin = crudo.rindex("{", 0, i), crudo.index("}", i)
            bloque = crudo[ini:fin]
            bloque = re.sub(r'"x": \d+', f'"x": {x}', bloque, count=1)
            bloque = re.sub(r'"y": \d+', f'"y": {y}', bloque, count=1)
            if elev is not None:
                bloque = re.sub(r'"elevation": \d+', f'"elevation": {elev}', bloque, count=1)
            crudo = crudo[:ini] + bloque + crudo[fin:]
            movidos += 1
        json.loads(crudo)
        mundo.mapas[mid] = dict(json.loads(crudo), carpeta=carpeta)
        if not solo_resumen:
            with open(ruta, "w", encoding="utf-8", newline="") as f:
                f.write(crudo)
    print(f"Repartidos {movidos} objetos" + (" (solo resumen, no se ha escrito nada)" if solo_resumen else ""))


def main():
    if "--repartir" in sys.argv:
        repartir("--resumen" in sys.argv)
        todos = [(objeto, carpeta, tipo, pista, prefijo, fijo or objeto)
                 for lista, prefijo, _, _, _, fijo in GRUPOS for objeto, carpeta, tipo, pista in lista]
        if "--resumen" not in sys.argv:
            ajustar_alturas(todos, cargar_layouts())
        return
    if "--mover" in sys.argv:
        mover_las_que_tapan()
        todos = [(objeto, carpeta, tipo, pista, prefijo, fijo or objeto)
                 for lista, prefijo, _, _, _, fijo in GRUPOS for objeto, carpeta, tipo, pista in lista]
        ajustar_alturas(todos, cargar_layouts())
        return
    solo_resumen = "--resumen" in sys.argv
    mb = comportamientos()
    tilesets = atributos_tilesets()
    layouts = cargar_layouts()
    fallos = []
    colocadas = {}  # en --resumen no se escribe el mapa: así no se repiten casillas
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import alcance  # noqa: E402
    import sin_salida  # noqa: E402
    mundo, llegadas = alcance.Mundo(), sin_salida.llegadas_por_script()
    if not solo_resumen:
        for grupo in GRUPOS:
            asegurar_flags(*grupo)
    todos = [(objeto, carpeta, tipo, pista, prefijo, fijo or objeto)
             for lista, prefijo, _, _, _, fijo in GRUPOS for objeto, carpeta, tipo, pista in lista]
    for piedra, carpeta, tipo, pista, prefijo, item in todos:
        ruta = f"data/maps/{carpeta}/map.json"
        with open(ruta, encoding="utf-8", newline="") as f:
            crudo = f.read()
        mapa = json.loads(crudo)
        flag = f"{prefijo}{piedra}"
        if flag in crudo:
            print(f"{piedra:16s} ya está en {carpeta}")
            continue
        ocupadas = {(o["x"], o["y"]) for o in mapa.get("object_events", [])}
        ocupadas |= {(b["x"], b["y"]) for b in mapa.get("bg_events", [])}
        ocupadas |= {(w["x"], w["y"]) for w in mapa.get("warp_events", [])}
        ocupadas |= {(c["x"], c["y"]) for c in mapa.get("coord_events", [])}
        ocupadas |= {(x, y) for x, y in colocadas.get(carpeta, [])}
        mundo.mapas[mapa["id"]] = dict(mapa, carpeta=os.path.dirname(ruta))  # con lo ya colocado en esta pasada

        def vale(x, y):
            # Una oculta no tapa nada; una Ball no puede tapar el paso
            return tipo != "bola" or not sin_salida.bolas_que_tapan(mundo, mapa["id"], llegadas.get(mapa["id"], set()), [(x, y)])
        sitio = buscar_casilla(mapa, layouts[mapa["layout"]], tilesets, mb, tipo, pista, ocupadas, vale)
        if not sitio:
            fallos.append(f"{piedra} ({carpeta})")
            continue
        x, y, elev = sitio
        colocadas.setdefault(carpeta, []).append((x, y))
        print(f"{piedra:16s} {tipo:6s} {carpeta} ({x}, {y})")
        if solo_resumen:
            continue
        if tipo == "bola":
            nuevo = insertar_en_lista(crudo, "object_events", {
                "graphics_id": "OBJ_EVENT_GFX_ITEM_BALL", "x": x, "y": y, "elevation": elev,
                "movement_type": "MOVEMENT_TYPE_LOOK_AROUND", "movement_range_x": 0, "movement_range_y": 0,
                "trainer_type": "TRAINER_TYPE_NONE", "trainer_sight_or_berry_tree_id": f"ITEM_{item}",
                "script": "Common_EventScript_FindItem", "flag": flag})
        else:
            nuevo = insertar_en_lista(crudo, "bg_events", {
                "type": "hidden_item", "x": x, "y": y, "elevation": elev, "item": f"ITEM_{item}", "flag": flag})
        json.loads(nuevo)  # comprobación: sigue siendo JSON válido
        with open(ruta, "w", encoding="utf-8", newline="") as f:
            f.write(nuevo)
    if fallos:
        print("\nSin sitio (hay que colocarlas a mano):", ", ".join(fallos))
    if not solo_resumen:
        ajustar_alturas(todos, layouts)


def ajustar_alturas(todos, layouts):
    """Pone a cada objeto colocado por este script la altura del suelo en el que está. Un objeto con otra altura
    que la del jugador no se puede coger: pasó en la LADERA de la CUMBRE METEORO, que se rehízo con el suelo a otra
    altura cuando sus objetos ya estaban puestos (lo vio Miguel jugando, 18/11/2026)."""
    flags_por_mapa = {}
    for piedra, carpeta, _, _, prefijo, _ in todos:
        flags_por_mapa.setdefault(carpeta, set()).add(f"{prefijo}{piedra}")
    for carpeta, flags in sorted(flags_por_mapa.items()):
        ruta = f"data/maps/{carpeta}/map.json"
        with open(ruta, encoding="utf-8", newline="") as f:
            crudo = f.read()
        mapa = json.loads(crudo)
        l = layouts[mapa["layout"]]
        w, h = l["width"], l["height"]
        with open(l["blockdata_filepath"], "rb") as f:
            celdas = struct.unpack(f"<{w * h}H", f.read())

        def altura(x, y):
            alt = celdas[y * w + x] >> 12
            if alt not in (0, 15):
                return alt
            vecinas = [celdas[ny * w + nx] >> 12 for nx, ny in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1))
                       if 0 <= nx < w and 0 <= ny < h and not (celdas[ny * w + nx] >> 10) & 3]
            vecinas = [a for a in vecinas if a not in (0, 15)]
            return max(set(vecinas), key=vecinas.count) if vecinas else None

        cambios = 0
        for o in mapa.get("object_events", []) + mapa.get("bg_events", []):
            if o.get("flag") not in flags:
                continue
            alt = altura(o["x"], o["y"])
            if alt is not None and o.get("elevation") != alt:
                print(f"Altura de {o['flag']} en {carpeta} ({o['x']}, {o['y']}): {o.get('elevation')} -> {alt}")
                # Se cambia en el texto, para no reformatear el map.json
                patron = re.compile(r'(\{[^{}]*"flag": "' + re.escape(o["flag"]) + r'"[^{}]*\})', re.S)
                bloque = patron.search(crudo).group(1)
                crudo = crudo.replace(bloque, re.sub(r'"elevation": \d+', f'"elevation": {alt}', bloque), 1)
                cambios += 1
        if cambios:
            json.loads(crudo)
            with open(ruta, "w", encoding="utf-8", newline="") as f:
                f.write(crudo)


if __name__ == "__main__":
    main()
