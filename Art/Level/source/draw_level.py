"""Draws the pictures of a level and packs its sheet: python3 draw_level.py [Bazaar ...]. Takes a few seconds, needs numpy and pillow."""
import importlib, os, sys
from draw_blocks import blocks, MIDDLE
from pixel_kit import PIXEL
from props import pack

PLACES = ['Bazaar']
MID_BASE = 16                                                              # how many pixels the middle row stands above the bottom of the near row

def pictures(place):
    m = importlib.import_module('draw_' + place.lower()); mid = m.mid()
    out = {'Far': (m.far(), MIDDLE), 'Mid': (mid, (.5, 1 + MID_BASE / mid.h)), 'Near': (m.near(), (.5, 1))}; out.update(blocks(m.STYLE)); return {n: (a.big(), at) for n, (a, at) in out.items()}

if __name__ == '__main__':
    for place in sys.argv[1:] or PLACES: pack(place, pictures(place), os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
