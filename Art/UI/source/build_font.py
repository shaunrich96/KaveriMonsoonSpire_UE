"""Makes ../../../Content/Slate/Fonts/KaveriPixel.ttf, the letters of the on-screen display.

Drawn for this game, so it needs no licence. Capitals only: small letters look the same.
One pixel is 100 units and a line is 10 pixels. Needs fonttools. Run: python3 build_font.py
"""
import os
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, '..', '..', '..', 'Content', 'Slate', 'Fonts', 'KaveriPixel.ttf')
PIXEL, LINE, DESCENT = 100, 10, 2

# Seven rows from the top of a capital down to the line, then up to two below it. Strokes are two pixels wide
LETTERS = {
    'A': '.####. ##..## ##..## ###### ##..## ##..## ##..##',
    'B': '#####. ##..## ##..## #####. ##..## ##..## #####.',
    'C': '.####. ##..## ##.... ##.... ##.... ##..## .####.',
    'D': '#####. ##..## ##..## ##..## ##..## ##..## #####.',
    'E': '###### ##.... ##.... #####. ##.... ##.... ######',
    'F': '###### ##.... ##.... #####. ##.... ##.... ##....',
    'G': '.####. ##..## ##.... ##.### ##..## ##..## .####.',
    'H': '##..## ##..## ##..## ###### ##..## ##..## ##..##',
    'I': '#### .##. .##. .##. .##. .##. ####',
    'J': '...### ....## ....## ....## ##..## ##..## .####.',
    'K': '##..## ##..## ##.##. ####.. ##.##. ##..## ##..##',
    'L': '##.... ##.... ##.... ##.... ##.... ##.... ######',
    'M': '##...## ###.### ####### ##.#.## ##...## ##...## ##...##',
    'N': '##..## ###.## ###### ##.### ##..## ##..## ##..##',
    'O': '.####. ##..## ##..## ##..## ##..## ##..## .####.',
    'P': '#####. ##..## ##..## #####. ##.... ##.... ##....',
    'Q': '.####. ##..## ##..## ##..## ##..## ##.##. .##.##',
    'R': '#####. ##..## ##..## #####. ##.##. ##..## ##..##',
    'S': '.####. ##..## ##.... .####. ....## ##..## .####.',
    'T': '###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##..',
    'U': '##..## ##..## ##..## ##..## ##..## ##..## .####.',
    'V': '##..## ##..## ##..## ##..## ##..## .####. ..##..',
    'W': '##...## ##...## ##...## ##.#.## ####### ###.### ##...##',
    'X': '##..## ##..## .####. ..##.. .####. ##..## ##..##',
    'Y': '##..## ##..## ##..## .####. ..##.. ..##.. ..##..',
    'Z': '###### ....## ...##. ..##.. .##... ##.... ######',
    '0': '.####. ##..## ##.### ###### ###.## ##..## .####.',
    '1': '..##.. .###.. ..##.. ..##.. ..##.. ..##.. ######',
    '2': '.####. ##..## ....## ...##. ..##.. .##... ######',
    '3': '.####. ##..## ....## ..###. ....## ##..## .####.',
    '4': '...##. ..###. .####. ##.##. ###### ...##. ...##.',
    '5': '###### ##.... #####. ....## ....## ##..## .####.',
    '6': '.####. ##.... ##.... #####. ##..## ##..## .####.',
    '7': '###### ....## ...##. ...##. ..##.. ..##.. ..##..',
    '8': '.####. ##..## ##..## .####. ##..## ##..## .####.',
    '9': '.####. ##..## ##..## .##### ....## ....## .####.',
    '.': '.. .. .. .. .. ## ##',
    ',': '... ... ... ... ... .## .## ##.',
    ':': '.. ## ## .. ## ## ..',
    ';': '... .## .## ... ... .## .## ##.',
    '!': '## ## ## ## ## .. ##',
    '?': '.####. ##..## ....## ...##. ..##.. ...... ..##..',
    '+': '...... ..##.. ..##.. ###### ..##.. ..##.. ......',
    '-': '..... ..... ..... ##### ..... ..... .....',
    '_': '...... ...... ...... ...... ...... ...... ######',
    '=': '..... ..... ##### ..... ##### ..... .....',
    '/': '....## ....## ...##. ..##.. .##... ##.... ##....',
    '\\': '##.... ##.... .##... ..##.. ...##. ....## ....##',
    '|': '## ## ## ## ## ## ##',
    '%': '##..## ##..## ...##. ..##.. .##... ##..## ##..##',
    "'": '## ## #. .. .. .. ..',
    '"': '##.## ##.## #..#. ..... ..... ..... .....',
    '(': '.## ##. ##. ##. ##. ##. .##',
    ')': '##. .## .## .## .## .## ##.',
    '[': '### ##. ##. ##. ##. ##. ###',
    ']': '### .## .## .## .## .## ###',
    '<': '...## ..##. .##.. ##... .##.. ..##. ...##',
    '>': '##... .##.. ..##. ...## ..##. .##.. ##...',
    '*': '..... #.#.# .###. ##### .###. #.#.# .....',
    '#': '.#..#. ###### .#..#. .#..#. ###### .#..#. ......',
    '&': '.###.. ##.##. .###.. .##.## ##.##. ##.##. .##.##',
    '\u2013': '...... ...... ...... ###### ...... ...... ......',
    '\u2019': '.## .## ##. ... ... ... ...',
}


def glyph(rows):
    pen = TTGlyphPen(None)
    for r, row in enumerate(rows):
        top = (len(rows[:7])-r)*PIXEL
        c = 0
        while c < len(row):
            if row[c] == '#':
                end = c
                while end < len(row) and row[end] == '#':
                    end += 1
                x0, x1 = c*PIXEL, end*PIXEL
                for i, p in enumerate(((x0, top), (x1, top), (x1, top-PIXEL), (x0, top-PIXEL))):
                    pen.lineTo(p) if i else pen.moveTo(p)
                pen.closePath()
                c = end
            c += 1
    return pen.glyph()


def main():
    glyphs, widths, characters = {}, {}, {}

    def add(name, rows, width):
        glyphs[name], widths[name] = glyph(rows), (width*PIXEL, 0)

    add('.notdef', ['######']+['##..##']*5+['######'], 7)
    add('space', ['']*7, 4)
    characters[32] = characters[0xA0] = 'space'
    for ch, text in LETTERS.items():
        rows = text.split()
        name = 'u%04X' % ord(ch)
        add(name, rows, len(rows[0])+1)
        characters[ord(ch)] = name
        characters[ord(ch.lower())] = name

    b = FontBuilder(LINE*PIXEL, isTTF=True)
    b.setupGlyphOrder(list(glyphs))
    b.setupCharacterMap(characters)
    b.setupGlyf(glyphs)
    b.setupHorizontalMetrics({n: (w, b.font['glyf'][n].xMin if glyphs[n].numberOfContours else 0) for n, (w, _) in widths.items()})
    b.setupHorizontalHeader(ascent=(LINE-DESCENT)*PIXEL, descent=-DESCENT*PIXEL)
    b.setupNameTable({'familyName': 'Kaveri Pixel', 'styleName': 'Regular'})
    b.setupOS2(sTypoAscender=(LINE-DESCENT)*PIXEL, sTypoDescender=-DESCENT*PIXEL, sTypoLineGap=0, usWinAscent=(LINE-DESCENT)*PIXEL, usWinDescent=DESCENT*PIXEL, sCapHeight=7*PIXEL)
    b.setupPost()
    # No dates, so the same letters always give the same file
    b.font['head'].created = b.font['head'].modified = 0
    b.font.recalcTimestamp = False
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    b.save(OUT)


main()
