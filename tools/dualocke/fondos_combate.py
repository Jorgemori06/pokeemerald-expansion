#!/usr/bin/env python3
"""Dualocke: fondos de combate con los colores de cada bioma (Miguel, 11/12/2026).

No se dibuja nada nuevo: cada bioma usa los mismos fondos del juego (hierba alta, suelo,
cueva, agua…) con otra paleta. Para cada fondo:
  - se separan los colores del "suelo" (las elipses donde están los Pokémon) de los del
    "cielo" (el resto), mirando qué colores salen en cada zona del dibujo;
  - cada color pasa a la rampa del bioma según lo claro que es (dos tonos para el cielo,
    tres para el suelo), así se mantienen las sombras y los brillos.

Genera:
  graphics/battle_environment/dualocke/<bioma>/<fondo>.pal   (48 colores, como las originales)
  src/data/dualocke_fondos_combate.h                         (paletas y qué mapa usa cada bioma)
Lo usa src/dualocke_fondos_combate.c. Solo cambian los colores: Naturaleza, Camuflaje y Daño
Secreto siguen igual. Los combates de líderes, campeón, Frontera… tienen su fondo y no cambian.

Uso (desde la raíz del repo):
    python3 tools/dualocke/fondos_combate.py               # genera
    python3 tools/dualocke/fondos_combate.py --comprobar   # avisa si no está al día
    python3 tools/dualocke/fondos_combate.py --ver DIR     # además guarda una imagen por bioma
"""
import glob
import json
import os
import struct
import sys

from PIL import Image

G = 'graphics/battle_environment'
SALIDA_H = 'src/data/dualocke_fondos_combate.h'

# (entorno de combate, carpeta del dibujo, carpeta de la paleta original)
FONDOS = [
    ('BATTLE_ENVIRONMENT_GRASS', 'tall_grass', 'tall_grass'),
    ('BATTLE_ENVIRONMENT_LONG_GRASS', 'long_grass', 'long_grass'),
    ('BATTLE_ENVIRONMENT_SAND', 'sand', 'sand'),
    ('BATTLE_ENVIRONMENT_WATER', 'water', 'water'),
    ('BATTLE_ENVIRONMENT_POND', 'pond_water', 'pond_water'),
    ('BATTLE_ENVIRONMENT_MOUNTAIN', 'rock', 'rock'),
    ('BATTLE_ENVIRONMENT_CAVE', 'cave', 'cave'),
    ('BATTLE_ENVIRONMENT_BUILDING', 'building', 'building'),
    ('BATTLE_ENVIRONMENT_PLAIN', 'building', 'plain'),
]

# Cielo en dos tonos y suelo en tres, de oscuro a claro.
TEMAS = {
    'nieve':     ([(200, 216, 240), (248, 248, 248)], [(56, 80, 128), (136, 164, 208), (240, 244, 255)]),
    'hielo':     ([(152, 196, 232), (232, 248, 255)], [(16, 64, 136), (72, 152, 224), (216, 240, 255)]),
    'volcan':    ([(120, 48, 40), (232, 152, 104)], [(56, 24, 16), (176, 56, 24), (248, 184, 64)]),
    'ceniza':    ([(152, 148, 144), (224, 220, 212)], [(64, 64, 64), (128, 124, 120), (200, 196, 188)]),
    'veneno':    ([(144, 96, 168), (224, 192, 232)], [(56, 24, 80), (136, 56, 168), (216, 160, 232)]),
    'siniestro': ([(40, 32, 64), (104, 88, 128)], [(16, 12, 24), (64, 48, 96), (144, 120, 168)]),
    'hadas':     ([(240, 192, 224), (255, 240, 248)], [(144, 48, 112), (224, 104, 176), (255, 216, 236)]),
    'acero':     ([(160, 172, 188), (224, 232, 240)], [(56, 64, 80), (128, 144, 168), (216, 224, 232)]),
    'dragon':    ([(120, 104, 200), (208, 200, 248)], [(40, 32, 104), (104, 72, 200), (216, 168, 248)]),
    'meteoro':   ([(24, 24, 64), (96, 72, 152)], [(16, 16, 40), (72, 56, 136), (200, 176, 240)]),
    'frondoso':  ([(96, 160, 96), (184, 224, 168)], [(16, 56, 24), (48, 128, 56), (152, 216, 120)]),
    'marisma':   ([(144, 152, 104), (208, 212, 168)], [(48, 56, 24), (112, 120, 56), (184, 192, 112)]),
}

# Qué mapas usan cada bioma (por la carpeta de data/maps).
MAPAS = {
    'nieve': ['IslaNevada'],
    'hielo': ['IslaNevada_Cueva', 'ShoalCave_LowTideIceRoom'],
    'volcan': ['GrutaIgnea', 'GrutaIgnea_Camara', 'IslaVolcanica', 'IslaVolcanica_Crater', 'FieryPath',
               'MtChimney', 'MagmaHideout_1F', 'MagmaHideout_2F_1R', 'MagmaHideout_2F_2R',
               'MagmaHideout_2F_3R', 'MagmaHideout_3F_1R', 'MagmaHideout_3F_2R', 'MagmaHideout_3F_3R',
               'MagmaHideout_4F'],
    'ceniza': ['PlayaVolcanica', 'Route113'],
    'veneno': ['CienagaToxica'],
    'siniestro': ['BosqueSiniestro', 'MansionOlvidada', 'MansionOlvidada_Desvan'],
    'hadas': ['PradoHadas'],
    'acero': ['Cantera'],
    'dragon': ['IslaDragon', 'IslaDragon_Valle'],
    'meteoro': ['CumbreMeteoro', 'CumbreMeteoro_Ladera'],
    'frondoso': ['BosqueFrondoso'],
    'marisma': ['MarismaAzuliza'],
}


def leer_pal(ruta):
    l = open(ruta, encoding='utf-8').read().split('\n')
    return [tuple(int(x) for x in l[3 + i].split()) for i in range(int(l[2]))]


def texto_pal(pal):
    return 'JASC-PAL\r\n0100\r\n%d\r\n' % len(pal) + ''.join('%d %d %d\r\n' % c for c in pal)


def leer_dibujo(carpeta):
    im = Image.open(f'{G}/{carpeta}/tiles.png')
    datos = open(f'{G}/{carpeta}/map.bin', 'rb').read()
    return im, struct.unpack(f'<{len(datos) // 2}H', datos)


def colores_en(dibujo, x0, y0, x1, y1):
    """Índices de la paleta (0-47) que salen en ese trozo de la pantalla."""
    im, ent = dibujo
    tw, px, s = im.size[0] // 8, im.load(), set()
    for ty in range(y0 // 8, y1 // 8):
        for tx in range(x0 // 8, x1 // 8):
            e = ent[ty * 32 + tx]
            t, p = e & 0x3FF, e >> 12
            for y in range(8):
                for x in range(8):
                    sy = (t // tw) * 8 + y
                    if sy < im.size[1]:
                        s.add((p - 2) * 16 + px[(t % tw) * 8 + x, sy])
    return s


def colores_suelo(dibujo, pal):
    cielo = colores_en(dibujo, 0, 0, 96, 80) | colores_en(dibujo, 0, 64, 40, 92)
    rgb_cielo = {pal[i] for i in cielo if i < len(pal)}
    elipses = colores_en(dibujo, 112, 40, 240, 88) | colores_en(dibujo, 0, 96, 128, 112)
    return {i for i in elipses - cielo if i < len(pal) and pal[i] not in rgb_cielo}


def luz(c):
    return (0.299 * c[0] + 0.587 * c[1] + 0.114 * c[2]) / 255


def en_rampa(t, r):
    if len(r) == 3:
        a, b, t = (r[0], r[1], t / 0.5) if t < 0.5 else (r[1], r[2], (t - 0.5) / 0.5)
    else:
        a, b = r
    return tuple(a[i] + (b[i] - a[i]) * t for i in range(3))


def recolorear(pal, tema, suelo):
    cielo_r, suelo_r = TEMAS[tema]
    out = list(pal)
    for grupo, r in ((set(range(len(pal))) - suelo, cielo_r), (suelo, suelo_r)):
        for i in grupo:
            t = max(0.0, min(1.0, (luz(pal[i]) - 0.2) / 0.75))
            out[i] = tuple(min(248, int(round(x / 8)) * 8) for x in en_rampa(t, r))
    return out


def pintar(dibujo, pal):
    im, ent = dibujo
    tw, px = im.size[0] // 8, im.load()
    out = Image.new('RGB', (240, 112))
    o = out.load()
    for ty in range(14):
        for tx in range(30):
            e = ent[ty * 32 + tx]
            t, hf, vf, p = e & 0x3FF, (e >> 10) & 1, (e >> 11) & 1, e >> 12
            for y in range(8):
                for x in range(8):
                    sx, sy = (t % tw) * 8 + (7 - x if hf else x), (t // tw) * 8 + (7 - y if vf else y)
                    if sy < im.size[1]:
                        idx = (p - 2) * 16 + px[sx, sy]
                        o[tx * 8 + x, ty * 8 + y] = pal[idx] if 0 <= idx < len(pal) else (0, 0, 0)
    return out


def ids_mapas():
    ids = {}
    for f in glob.glob('data/maps/*/map.json'):
        ids[os.path.basename(os.path.dirname(f))] = json.load(open(f, encoding='utf-8'))['id']
    return ids


def main():
    comprobar = '--comprobar' in sys.argv
    ver = sys.argv[sys.argv.index('--ver') + 1] if '--ver' in sys.argv else None
    archivos, fallos = {}, []
    dibujos = {c: leer_dibujo(c) for _, c, _ in FONDOS}
    for tema in TEMAS:
        hoja = Image.new('RGB', (240 * 3, 112 * 3)) if ver else None
        for n, (env, dib, palc) in enumerate(FONDOS):
            orig = leer_pal(f'{G}/{palc}/palette.pal')
            nueva = recolorear(orig, tema, colores_suelo(dibujos[dib], orig))
            archivos[f'{G}/dualocke/{tema}/{palc}.pal'] = texto_pal(nueva)
            if hoja:
                hoja.paste(pintar(dibujos[dib], nueva), ((n % 3) * 240, (n // 3) * 112))
        if hoja:
            os.makedirs(ver, exist_ok=True)
            hoja.save(f'{ver}/{tema}.png')

    ids = ids_mapas()
    h = ['// Generado por tools/dualocke/fondos_combate.py: no se edita a mano.', '']
    for tema in TEMAS:
        for env, dib, palc in FONDOS:
            h.append(f'static const u16 sPaleta_{tema}_{palc}[] = '
                     f'INCGFX_U16("{G}/dualocke/{tema}/{palc}.pal", ".gbapal");')
    h += ['', 'enum', '{']
    h += [f'    FONDO_{t.upper()},' for t in TEMAS] + ['    FONDO_COUNT,', '};', '']
    h += ['static const u16 *const sPaletasFondo[FONDO_COUNT][BATTLE_ENVIRONMENT_COUNT] =', '{']
    for tema in TEMAS:
        h.append(f'    [FONDO_{tema.upper()}] =')
        h.append('    {')
        h += [f'        [{env}] = sPaleta_{tema}_{palc},' for env, dib, palc in FONDOS]
        h.append('    },')
    h += ['};', '', 'static const struct { u16 map; u8 fondo; } sMapasFondo[] =', '{']
    for tema, carpetas in MAPAS.items():
        for c in carpetas:
            if c not in ids:
                fallos.append(f'no existe el mapa {c}')
                continue
            h.append(f'    {{{ids[c]}, FONDO_{tema.upper()}}},')
    h += ['};', '']
    archivos[SALIDA_H] = '\n'.join(h)

    for ruta, texto in archivos.items():
        actual = open(ruta, encoding='utf-8', newline='').read() if os.path.exists(ruta) else None
        if actual == texto:
            continue
        if comprobar:
            fallos.append(f'{ruta}: no está al día (lanza la herramienta)')
        else:
            os.makedirs(os.path.dirname(ruta), exist_ok=True)
            open(ruta, 'w', encoding='utf-8', newline='').write(texto)
    print(f'{len(TEMAS)} biomas, {sum(len(v) for v in MAPAS.values())} mapas, '
          f'{len(archivos) - 1} paletas, {len(fallos)} fallos')
    for f in fallos:
        print('  ' + f)
    sys.exit(1 if fallos else 0)


if __name__ == '__main__':
    main()
