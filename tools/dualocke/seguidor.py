#!/usr/bin/env python3
"""Dualocke: frases del POKéMON que te sigue, en español.

Las frases están en traduccion/seguidor.tsv, una por línea:
    nombre<TAB>texto
El nombre es el de la cadena en src/data/text/follower_messages.h o src/follower_helper.c
(sHappyMsg00, sCondMsg12…). El texto va sin saltos: la herramienta lo parte en líneas que
caben en el recuadro (208 píxeles con la fuente del juego), con \\n para la segunda línea y
\\l para las siguientes. {STR_VAR_1} es el mote, que puede tener 12 letras: se cuenta ancho.

Cada cadena queda como ES(_("inglés"), _("español")): en los tests se queda el inglés.
Se puede volver a lanzar: si una cadena ya tiene español, lo cambia por el del .tsv.

Uso (desde la raíz del repo):
    python3 tools/dualocke/seguidor.py            # aplica
    python3 tools/dualocke/seguidor.py --comprobar
"""
import re
import sys

sys.path.insert(0, 'tools/dualocke')
import dialogos  # noqa: E402

ARCHIVOS = ['src/data/text/follower_messages.h', 'src/follower_helper.c']
ANCHO_MAX = 208
ANCHO_MOTE = 60          # 12 letras de un mote largo
INCLUDE = '#include "dualocke_es.h"\n'


def ancho(palabra):
    total = 0
    for trozo in re.split(r'(\{[^}]*\})', palabra):
        if trozo.startswith('{'):
            total += ANCHO_MOTE
        else:
            total += sum(dialogos.ANCHOS.get(c, 6) for c in trozo)
    return total


def partir(texto):
    lineas, actual = [], ''
    for palabra in texto.split(' '):
        prueba = palabra if not actual else actual + ' ' + palabra
        if ancho(prueba) <= ANCHO_MAX:
            actual = prueba
        else:
            lineas.append(actual)
            actual = palabra
    lineas.append(actual)
    sep = ['\\n'] + ['\\l'] * (len(lineas) - 2)
    return lineas[0] + ''.join(s + l for s, l in zip(sep, lineas[1:])), len(lineas)


def main():
    dialogos.ANCHOS = dialogos.anchos()
    trad = {}
    for n, linea in enumerate(open('traduccion/seguidor.tsv', encoding='utf-8'), 1):
        if linea.strip():
            nombre, texto = linea.rstrip('\n').split('\t')
            trad[nombre] = texto
    comprobar = '--comprobar' in sys.argv
    fallos, vistos, largas = [], set(), 0
    patron = re.compile(r'(static const u8 (\w+)\[\] = )(?:_\("((?:[^"\\]|\\.)*)"\)|'
                        r'ES\(_\("((?:[^"\\]|\\.)*)"\), _\("(?:[^"\\]|\\.)*"\)\));')
    for ruta in ARCHIVOS:
        datos = open(ruta, encoding='utf-8', newline='').read()

        def cambiar(m):
            nonlocal largas
            nombre, ingles = m.group(2), m.group(3) if m.group(3) is not None else m.group(4)
            vistos.add(nombre)
            if nombre not in trad:
                fallos.append(f'{ruta}: falta {nombre}')
                return m.group(0)
            es, n = partir(trad[nombre])
            largas += n > 2
            if set(re.findall(r'\{\w+\}', ingles)) != set(re.findall(r'\{\w+\}', es)):
                fallos.append(f'{nombre}: no lleva los mismos códigos que el inglés')
            return f'{m.group(1)}ES(_("{ingles}"), _("{es}"));'

        nuevo = patron.sub(cambiar, datos)
        if INCLUDE not in nuevo:
            nuevo = nuevo.replace('#include "global.h"\n', '#include "global.h"\n' + INCLUDE, 1) \
                if '#include "global.h"\n' in nuevo else INCLUDE + nuevo
        if comprobar:
            if nuevo != datos:
                fallos.append(f'{ruta}: no está al día (lanza la herramienta)')
        else:
            open(ruta, 'w', encoding='utf-8', newline='').write(nuevo)
    for nombre in trad:
        if nombre not in vistos:
            fallos.append(f'traduccion/seguidor.tsv: {nombre} no existe en el código')
    print(f'{len(vistos)} frases, {largas} de más de dos líneas, {len(fallos)} fallos')
    for f in fallos:
        print('  ' + f)
    sys.exit(1 if fallos else 0)


if __name__ == '__main__':
    main()
