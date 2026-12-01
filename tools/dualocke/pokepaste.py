#!/usr/bin/env python3
"""
Dualocke: el equipo de tu partida en formato de Showdown (un "Pokepaste"), para los combates entre
vosotros (Miguel, 01/12/2026).

Uso (desde la raíz del repo, con Python 3; no hace falta compilar):
    python3 tools/dualocke/pokepaste.py "Mi partida.sav" --rom "Mi partida.gba"
    python3 tools/dualocke/pokepaste.py "Mi partida.sav" --rom "Mi partida.gba" --salida equipo.txt

Lee el equipo de la última partida guardada (no lo que hay en el juego sin guardar: guarda antes) y
saca, de cada Pokémon: especie, mote, sexo, variocolor, objeto, habilidad, nivel, naturaleza (con las
mentas), EVs, IVs y movimientos. Los nombres van en inglés, que es lo que entiende Showdown.

- La ROM hace falta para la habilidad: con el randomizer, cada especie tiene las suyas según la semilla
  (la tabla sDualockeHabilidades va dentro de la ROM). Tiene que ser la ROM de esa partida. Sin --rom,
  pone la habilidad del juego original y avisa.
- El código del repo tiene que ser el de la versión de tu ROM (o uno en el que no hayan cambiado los
  números de especies, movimientos, objetos ni habilidades), porque de ahí saca los nombres.
- En Showdown: formato "[Gen 9] Custom Game" (DUALOCKE.md, sección 4: las habilidades y movimientos de la
  semilla no son legales en los otros), Teambuilder → New Team → Import from text, y pegar.
- No toca la partida ni la ROM: solo las lee.
"""

import argparse
import array
import glob
import os
import re
import struct
import sys

# --- Partida guardada (include/save.h, include/global.h, include/pokemon.h) ---
SECTOR_SIZE = 0x1000
SECTOR_DATA_SIZE = 3968
SECTORS_PER_SLOT = 14
SECTOR_SIGNATURE = 0x08012025
SAVEBLOCK1_SECTORS = range(1, 5)   # SECTOR_ID_SAVEBLOCK1_START..END
PARTY_SIZE = 6
MON_SIZE = 100                      # struct Pokemon
BOX_MON_SIZE = 80                   # struct BoxPokemon
SHINY_ODDS = 8
# Orden de las 4 partes cifradas según la personalidad (sSubstructOffsets, src/pokemon.c)
SUBSTRUCT_OFFSETS = [
    [0, 0, 0, 0, 0, 0, 1, 1, 2, 3, 2, 3, 1, 1, 2, 3, 2, 3, 1, 1, 2, 3, 2, 3],
    [1, 1, 2, 3, 2, 3, 0, 0, 0, 0, 0, 0, 2, 3, 1, 1, 3, 2, 2, 3, 1, 1, 3, 2],
    [2, 3, 1, 1, 3, 2, 2, 3, 1, 1, 3, 2, 0, 0, 0, 0, 0, 0, 3, 2, 3, 2, 1, 1],
    [3, 2, 3, 2, 1, 1, 3, 2, 3, 2, 1, 1, 3, 2, 3, 2, 1, 1, 0, 0, 0, 0, 0, 0],
]
NATURALEZAS = ["Hardy", "Lonely", "Brave", "Adamant", "Naughty", "Bold", "Docile", "Relaxed", "Impish",
               "Lax", "Timid", "Hasty", "Serious", "Jolly", "Naive", "Modest", "Mild", "Quiet", "Bashful",
               "Rash", "Calm", "Gentle", "Sassy", "Careful", "Quirky"]
STATS = ["HP", "Atk", "Def", "Spe", "SpA", "SpD"]   # orden de EVs e IVs en la partida
ORDEN_SHOWDOWN = ["HP", "Atk", "Def", "SpA", "SpD", "Spe"]
# Formas: lo que va detrás del nombre en Showdown ("Tauros-Paldea-Combat")
SUFIJOS_FORMA = {"ALOLA": "Alola", "GALAR": "Galar", "HISUI": "Hisui", "PALDEA": "Paldea"}


def leer(ruta):
    with open(ruta, encoding="utf-8") as f:
        return f.read()


def sin_config(texto):
    """Quita las opciones de generación (B_..., P_..., GEN_X) para leer los datos sin preprocesador:
    se coge siempre lo de la generación más nueva."""
    texto = re.sub(r"\bGEN_LATEST\b", "9", texto)
    texto = re.sub(r"\bGEN_(\d)\b", r"\1", texto)
    return re.sub(r"\b[BP]_\w+\b", "9", texto)


def valor(expr):
    """Valor de una expresión sencilla: 90, 9 >= 6 ? 60 : 40..."""
    expr = expr.strip()
    m = re.fullmatch(r"(.+?)\?(.+?):(.+)", expr)
    if m:
        return valor(m.group(2)) if valor(m.group(1)) else valor(m.group(3))
    if re.fullmatch(r"[\d\s<>=!&|()+\-*/.]+", expr):
        try:  # solo números y operadores (lo comprueba la línea de arriba), como mov._valor del randomizer
            return eval(expr.replace("&&", " and ").replace("||", " or "))  # noqa: S307
        except (SyntaxError, ValueError, ZeroDivisionError):
            return 0
    return 0


def enumeracion(ruta, nombre):
    """{CONSTANTE: número} del enum `nombre` de un .h (NOMBRE = número, = OTRA, = OTRA + n, o el siguiente)."""
    texto = leer(ruta)
    cuerpo = re.search(r"enum\s+(?:__attribute__\(\(packed\)\)\s+)?%s\s*\{(.*?)\n\};" % nombre, texto, re.S).group(1)
    cuerpo = re.sub(r"//[^\n]*|/\*.*?\*/", "", cuerpo, flags=re.S)
    valores, siguiente = {}, 0
    for linea in cuerpo.split(","):
        linea = linea.strip()
        if not linea or linea.startswith("#"):
            continue
        linea = re.sub(r"^#\w+[^\n]*\n", "", linea).strip()
        m = re.fullmatch(r"(\w+)\s*(?:=\s*(.+))?", linea, re.S)
        if not m:
            continue
        constante, expr = m.group(1), m.group(2)
        if expr is not None:
            expr = expr.strip()
            n = re.fullmatch(r"(\w+)\s*([+-])\s*(\d+)", expr)
            if re.fullmatch(r"\d+|0x[0-9a-fA-F]+", expr):
                v = int(expr, 0)
            elif expr in valores:
                v = valores[expr]
            elif n and n.group(1) in valores:
                v = valores[n.group(1)] + (int(n.group(3)) if n.group(2) == "+" else -int(n.group(3)))
            else:
                continue
        else:
            v = siguiente
        valores[constante] = v
        siguiente = v + 1
    return valores


def inverso(valores):
    """{número: CONSTANTE}, con el primer nombre que tiene cada número (los alias van después)."""
    resultado = {}
    for constante, v in valores.items():
        resultado.setdefault(v, constante)
    return resultado


def nombres_ingles(ruta, clave, patron):
    """{CONSTANTE: nombre en inglés} de una tabla de datos ([CONSTANTE] = { ... .clave = ES("en", "es") ...})."""
    resultado = {}
    texto = leer(ruta)
    for m in re.finditer(r"\[(%s\w+)\]\s*=\s*\{(.*?)\n    \}," % patron, texto, re.S):
        n = re.search(r"\.%s\s*=\s*[^\n]*?\"([^\"]*)\"" % clave, m.group(2))
        if n:
            resultado[m.group(1)] = n.group(1)
    return resultado


class Datos:
    """Lo que hace falta del código del juego: números, nombres en inglés y datos de las especies."""

    def __init__(self):
        self.especies = inverso(enumeracion("include/constants/species.h", "Species"))
        self.movimientos = inverso(enumeracion("include/constants/moves.h", "Move"))
        self.objetos = inverso(enumeracion("include/constants/items.h", "Item"))
        valores_hab = enumeracion("include/constants/abilities.h", "Ability")
        self.habilidades = inverso(valores_hab)
        self.num_habilidades = valores_hab.get("ABILITIES_COUNT", max(valores_hab.values()) + 1)
        self.num_especies = enumeracion("include/constants/species.h", "Species")["NUM_SPECIES"]
        self.nombre_mov = nombres_ingles("src/data/moves_info.h", "name", "MOVE_")
        self.nombre_obj = nombres_ingles("src/data/items.h", "name", "ITEM_")
        self.nombre_hab = nombres_ingles("src/data/abilities.h", "name", "ABILITY_")
        self.info = {}   # SPECIES_X: (nombre, huecos de habilidad, ratio de sexo)
        valores_hab_txt = {k: v for k, v in valores_hab.items()}
        for ruta in sorted(glob.glob("src/data/pokemon/species_info/gen_*_families.h")):
            texto = sin_config(leer(ruta))
            for m in re.finditer(r"\[(SPECIES_\w+)\]\s*=\s*\{(.*?)\n    \},", texto, re.S):
                c = m.group(2)
                nombre = re.search(r"\.speciesName\s*=\s*[^\n]*?\"([^\"]*)\"", c)
                hab = re.search(r"\.abilities\s*=\s*\{([^}]*)\}", c)
                sexo = re.search(r"\.genderRatio\s*=\s*([^,\n]+)", c)
                huecos = [h.strip() for h in hab.group(1).split(",")] if hab else []
                huecos = [h if h in valores_hab_txt else "ABILITY_NONE" for h in huecos][:3]
                huecos += ["ABILITY_NONE"] * (3 - len(huecos))
                self.info[m.group(1)] = (nombre.group(1) if nombre else None, huecos,
                                         self._ratio(sexo.group(1) if sexo else "MON_GENDERLESS"))
        self.letras = {}
        for linea in leer("charmap.txt").splitlines():
            m = re.match(r"^'(.)'\s*=\s*([0-9A-F]{2})\s*$", linea)
            if m:
                self.letras.setdefault(int(m.group(2), 16), m.group(1))

    @staticmethod
    def _ratio(expr):
        expr = expr.strip()
        fijos = {"MON_MALE": 0x00, "MON_FEMALE": 0xFE, "MON_GENDERLESS": 0xFF}
        if expr in fijos:
            return fijos[expr]
        m = re.fullmatch(r"PERCENT_FEMALE\(([\d.]+)\)", expr)
        return min(254, int(float(m.group(1)) * 255 / 100)) if m else 0xFF

    def nombre_especie(self, constante):
        """El nombre de Showdown: el de la especie y, en las formas regionales, su sufijo."""
        nombre = self.info.get(constante, (None,))[0] or constante[8:].replace("_", " ").title()
        base = re.sub(r"[^A-Z0-9]+", "_", nombre.upper()).strip("_")
        resto = constante[8:]
        if resto.startswith(base + "_"):
            partes = resto[len(base) + 1:].split("_")
            if partes[0] in SUFIJOS_FORMA:
                nombre += "-" + "-".join(SUFIJOS_FORMA.get(p, p.title()) for p in partes)
        return nombre

    def texto(self, datos):
        """Un nombre del juego (mote) a texto, con charmap.txt."""
        salida = ""
        for b in datos:
            if b == 0xFF:
                break
            salida += self.letras.get(b, "?")
        return salida


def ultima_partida(sav):
    """Los datos de la SaveBlock1 de la copia más nueva de la partida (hay dos, una de cada vez)."""
    mejor = None
    for copia in range(2):
        sectores, contador = {}, None
        for s in range(SECTORS_PER_SLOT):
            base = (copia * SECTORS_PER_SLOT + s) * SECTOR_SIZE
            ident, _, firma, cuenta = struct.unpack_from("<HHII", sav, base + SECTOR_SIZE - 12)
            if firma == SECTOR_SIGNATURE:
                sectores[ident] = sav[base:base + SECTOR_DATA_SIZE]
                contador = cuenta
        if all(i in sectores for i in SAVEBLOCK1_SECTORS) and (mejor is None or contador > mejor[0]):
            mejor = (contador, b"".join(sectores[i] for i in SAVEBLOCK1_SECTORS))
    if mejor is None:
        sys.exit("Dualocke: no se encuentra ninguna partida guardada en ese archivo.")
    return mejor[1]


def leer_pokemon(datos, crudo):
    """Un struct Pokemon (100 bytes) de la partida, ya descifrado. None si no es un Pokémon válido."""
    personalidad, ot = struct.unpack_from("<II", crudo, 0)
    suma, = struct.unpack_from("<H", crudo, 28)
    seguro = list(struct.unpack_from("<12I", crudo, 32))
    clave = personalidad ^ ot
    seguro = [v ^ clave for v in seguro]
    comprobacion = sum((v & 0xFFFF) + (v >> 16) for v in seguro) & 0xFFFF
    if comprobacion != suma or not (crudo[19] & 0x02):   # hasSpecies
        return None
    trozos = b"".join(struct.pack("<I", v) for v in seguro)
    parte = [trozos[SUBSTRUCT_OFFSETS[t][personalidad % 24] * 12:][:12] for t in range(4)]
    p0, p1, p2, p3 = parte
    w0, = struct.unpack_from("<I", p0, 0)
    especie, objeto = w0 & 0x7FF, (w0 >> 16) & 0x3FF
    w4, = struct.unpack_from("<I", p0, 4)
    mote = crudo[8:18] + bytes([(w4 >> 21) & 0xFF]) + bytes([(struct.unpack_from("<H", p0, 10)[0] >> 6) & 0xFF])
    m = struct.unpack_from("<4H", p1, 0)
    movimientos = [v & 0x7FF for v in m]
    evs = list(p2[0:6])
    w, = struct.unpack_from("<I", p3, 4)
    ivs = [(w >> (5 * k)) & 0x1F for k in range(6)]
    es_huevo = (w >> 30) & 1
    w8, = struct.unpack_from("<I", p3, 8)
    hueco_hab = (w8 >> 29) & 0x3
    nivel = crudo[84]
    if es_huevo or not especie or not 1 <= nivel <= 100:
        return None
    variocolor = ((ot >> 16) ^ (ot & 0xFFFF) ^ (personalidad >> 16) ^ (personalidad & 0xFFFF)) < SHINY_ODDS
    variocolor ^= bool(struct.unpack_from("<H", crudo, 30)[0] & 0x4000)   # shinyModifier
    naturaleza = (personalidad % 25) ^ (crudo[18] >> 3)                    # hiddenNatureModifier (mentas)
    return {"personalidad": personalidad, "especie": especie, "objeto": objeto, "mote": mote,
            "movimientos": movimientos, "evs": evs, "ivs": ivs, "hueco_hab": hueco_hab, "nivel": nivel,
            "variocolor": variocolor, "naturaleza": naturaleza}


def equipo(datos, bloque1):
    """El equipo: el número de Pokémon (u8) y, 4 bytes después, los 6 Pokémon. Se busca en la SaveBlock1
    (playerPartyCount y playerParty, en 0x234 y 0x238 en Esmeralda)."""
    candidatos = [0x234] + list(range(0, len(bloque1) - 4 - MON_SIZE * PARTY_SIZE, 4))
    for o in candidatos:
        cuantos = bloque1[o]
        if not 1 <= cuantos <= PARTY_SIZE:
            continue
        mons = [leer_pokemon(datos, bloque1[o + 4 + k * MON_SIZE:o + 4 + (k + 1) * MON_SIZE]) for k in range(cuantos)]
        if all(mons):
            return mons
    sys.exit("Dualocke: no se encuentra el equipo en la partida.")


def tabla_habilidades(datos, rom):
    """sDualockeHabilidades[NUM_SPECIES][3] de la ROM: se reconoce porque el randomizer deja vacíos los
    mismos huecos que la especie tiene vacíos en el original. None si no está (ROM sin randomizer)."""
    valores_especie = {v: c for v, c in datos.especies.items()}
    patron = []   # (huecos vacíos esperados) por especie, o None si no se sabe
    for n in range(datos.num_especies):
        c = valores_especie.get(n)
        info = datos.info.get(c)
        patron.append(tuple(h == "ABILITY_NONE" for h in info[1]) if info and any(h != "ABILITY_NONE" for h in info[1]) else None)
    filas = datos.num_especies
    u16 = array.array("H")
    u16.frombytes(rom[:len(rom) // 2 * 2])
    if sys.byteorder != "little":
        u16.byteswap()
    pruebas = [n for n in range(1, filas) if patron[n] is not None][:40]
    maximo = datos.num_habilidades
    inicio = 0
    cero = b"\x00" * 6
    while True:
        o = rom.find(cero, inicio)
        if o < 0 or o + filas * 6 > len(rom):
            return None
        inicio = o + 2
        if o % 2:
            continue
        i = o // 2
        bien = True
        for n in pruebas:
            fila = u16[i + 3 * n:i + 3 * n + 3]
            if any(v >= maximo for v in fila) or tuple(v == 0 for v in fila) != patron[n]:
                bien = False
                break
        if not bien:
            continue
        # Toda la tabla: casi todas las especies con su patrón
        coinciden = total = 0
        for n in range(1, filas):
            if patron[n] is None:
                continue
            fila = u16[i + 3 * n:i + 3 * n + 3]
            total += 1
            coinciden += tuple(v == 0 for v in fila) == patron[n] and all(v < maximo for v in fila)
        if total and coinciden >= 0.95 * total:
            return [tuple(u16[i + 3 * n:i + 3 * n + 3]) for n in range(filas)]


def habilidad_de(datos, tabla, constante, hueco):
    """La habilidad como en GetAbilityBySpecies (src/pokemon.c), con la tabla del randomizer si la hay."""
    n = next(v for v, c in datos.especies.items() if c == constante)
    if tabla and any(tabla[n]):
        huecos = [datos.habilidades.get(v, "ABILITY_NONE") for v in tabla[n]]
    else:
        huecos = datos.info.get(constante, (None, ["ABILITY_NONE"] * 3))[1]
    h = huecos[hueco] if hueco < 3 else "ABILITY_NONE"
    if h == "ABILITY_NONE" and hueco >= 2:
        h = next((x for x in huecos[2:] if x != "ABILITY_NONE"), "ABILITY_NONE")
    if h == "ABILITY_NONE":
        h = next((x for x in huecos if x != "ABILITY_NONE"), "ABILITY_NONE")
    return h


def pokepaste(datos, mons, tabla):
    bloques = []
    for mon in mons:
        constante = datos.especies.get(mon["especie"], "SPECIES_NONE")
        nombre = datos.nombre_especie(constante)
        mote = datos.texto(mon["mote"]).strip()
        ratio = datos.info.get(constante, (None, None, 0xFF))[2]
        sexo = "" if ratio in (0x00, 0xFE, 0xFF) else (" (F)" if (mon["personalidad"] & 0xFF) < ratio else " (M)")
        cabecera = f"{mote} ({nombre})" if mote and mote.upper() != nombre.upper() else nombre
        cabecera += sexo
        if mon["objeto"]:
            obj = datos.objetos.get(mon["objeto"])
            cabecera += f" @ {datos.nombre_obj.get(obj, obj)}"
        lineas = [cabecera]
        hab = habilidad_de(datos, tabla, constante, mon["hueco_hab"])
        lineas.append(f"Ability: {datos.nombre_hab.get(hab, hab)}")
        lineas.append(f"Level: {mon['nivel']}")
        if mon["variocolor"]:
            lineas.append("Shiny: Yes")
        evs = dict(zip(STATS, mon["evs"]))
        ivs = dict(zip(STATS, mon["ivs"]))
        if any(evs.values()):
            lineas.append("EVs: " + " / ".join(f"{evs[s]} {s}" for s in ORDEN_SHOWDOWN if evs[s]))
        lineas.append(f"{NATURALEZAS[mon['naturaleza'] % 25]} Nature")
        if any(v != 31 for v in ivs.values()):
            lineas.append("IVs: " + " / ".join(f"{ivs[s]} {s}" for s in ORDEN_SHOWDOWN if ivs[s] != 31))
        for m in mon["movimientos"]:
            if m:
                c = datos.movimientos.get(m)
                lineas.append(f"- {datos.nombre_mov.get(c, c)}")
        bloques.append("\n".join(lineas))
    return "\n\n".join(bloques) + "\n"


def main():
    p = argparse.ArgumentParser(description="El equipo de tu partida del Dualocke, para Showdown")
    p.add_argument("sav", help="la partida guardada (.sav)")
    p.add_argument("--rom", help="la ROM de esa partida (.gba), para las habilidades del randomizer")
    p.add_argument("--salida", help="archivo donde escribirlo (si no, sale por pantalla)")
    args = p.parse_args()
    if not os.path.exists("include/constants/species.h"):
        sys.exit("Dualocke: lánzalo desde la raíz del repo.")
    datos = Datos()
    with open(args.sav, "rb") as f:
        sav = f.read()
    mons = equipo(datos, ultima_partida(sav[:0x20000]))
    tabla = None
    if args.rom:
        with open(args.rom, "rb") as f:
            tabla = tabla_habilidades(datos, f.read())
        if tabla is None:
            print("Dualocke: no encuentro la tabla de habilidades en esa ROM; van las del juego original.",
                  file=sys.stderr)
    else:
        print("Dualocke: sin --rom, las habilidades son las del juego original (con el randomizer, revísalas).",
              file=sys.stderr)
    texto = pokepaste(datos, mons, tabla)
    if args.salida:
        with open(args.salida, "w", encoding="utf-8") as f:
            f.write(texto)
        print(f"Dualocke: equipo de {len(mons)} en {args.salida}", file=sys.stderr)
    else:
        sys.stdout.reconfigure(encoding="utf-8")
        print(texto, end="")


if __name__ == "__main__":
    main()
