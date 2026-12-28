"""Draws the enemies and bosses in all their moves and packs the game's sheets. Without names: all of them, in about ten minutes on four cores.

python3 build.py [imp guard yaksha ...]
"""

import sys

import frames
import sheets

if __name__ == '__main__':
    names = sys.argv[1:] or list(sheets.NAME)
    unknown = [n for n in names if n not in sheets.NAME]
    if unknown:
        sys.exit(f'not known: {unknown}. These are: {" ".join(sheets.NAME)}')
    frames.main(names)
    sheets.main(names)
