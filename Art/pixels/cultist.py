"""The cultist, by materials like Kaveri: dark, purple silk, gold, skin and the rest"""
import numpy as np
import scipy.ndimage as ni

from common import LINE, cut, hsv, lum, ramp
from kaveri import fine, paint

MATERIALS = [       # what belongs to it (the first that fits), its tones, where they begin, how much it counts for
    (lambda h, s, v: v < .24, (ramp('1c1030 2c1a3a'), (20,)), .85),
    (lambda h, s, v: (h > 245) & (h < 310) & (s > .3), fine(ramp('2c1458 44208c 5e2eb4 7c44d4 9c64ec c490fc'), (30, 48, 64, 82, 104), 8), 1),
    (lambda h, s, v: ((h > 24) & (h < 64) & (s > .7) & (v > .5)) | ((h > 38) & (h < 70) & (s > .22) & (v > .8)), fine(ramp('7a4420 b0681c dc9028 ffc040 ffe27c fff6c4'), (98, 124, 155, 185, 212), 8), 1.2),
    (lambda h, s, v: (h > 14) & (h < 42) & (s > .35) & (v > .42), fine(ramp('5a2c34 844638 a8683e c88c58 e4b07c'), (64, 84, 108, 138), 7), 1),
    (lambda h, s, v: h > -1, (ramp('1c1030 3a2030 5a3a40 84606a c8c0d8'), (26, 52, 90, 150)), .9)]


def make(sheet, frames, size=243):
    out = {}
    for name in frames:
        f = cut(sheet, frames[name])
        a, c = f[..., 3] > 127, f[..., :3].astype(float)
        left, classes = a.copy(), []
        for fits, _, _ in MATERIALS:
            classes.append(left & fits(*hsv(c)))
            left &= ~classes[-1]
        o, on = paint(classes, [m[2] for m in MATERIALS], lum(c), a, size, size, 0, 0, [m[1] for m in MATERIALS], cover=.45)
        if not ('Defeat' in name and int(name[-2:]) > 1):
            o[on & ~ni.binary_erosion(on), :3] = LINE
        out[name] = o
    return out
