"""Bosses from Indian myth for levels 11 to 50, rebuilt from the Yaksha's and the Guard's own drawings.

Run: python3 folklore_bosses.py [Vritra]
"""
import sys
import numpy as np
import build_bosses as bb
import build_enemies as be
from build_enemies import TAU, about, ease, shatter
from scales import ramp, tube, cobra, scale_shade, is_gold

class Vritra(bb.Yaksha):
    """The serpent demon who swallowed the rivers. Their water still shines through his skin."""
    name = 'Vritra'; units = 470; hover = 0; tall = 960; foot = (420, 880); cell = (1100, 1000); pivot = (560, 850); lift = 1.12; colours = 72
    SKIN = [(14, 12, 20), (44, 42, 54), (84, 84, 94), (132, 136, 136), (204, 208, 190)]; BACK = [(14, 12, 18), (46, 40, 30), (92, 84, 42), (152, 140, 66), (226, 212, 128)]
    WATER = [(16, 60, 110), (30, 130, 190), (90, 214, 236), (224, 255, 255)]; CLOTH = [(18, 6, 24), (62, 14, 52), (118, 28, 72), (178, 62, 84), (232, 130, 110)]
    NECKS = ((-78, 200, .9, 1), (74, 200, .9, -1), (-50, 235, .95, 1), (47, 235, .95, -1), (-24, 270, 1., 1), (24, 270, 1., -1), (0, 305, 1.05, 1))
    def __init__(self):
        super().__init__()
        for n, L in self.l.items():
            c, p = L.c, L.p; l = c.mean(1) / 172; gold = is_gold(c)
            if n in ('skirt', 'panel'): new = ramp(l * 1.35, self.CLOTH)
            else:
                sh, rid = scale_shade(p[:, 1] * .9 + p[:, 0] * .3, p[:, 0] * .9 - p[:, 1] * .3, 11); far = {'arm_lu': (290, 252), 'arm_ru': (478, 246), 'arm_lm': (285, 300), 'arm_rm': (512, 280), 'arm_rl': (500, 300), 'arm_ll': (290, 322)}.get(n)
                scaly = np.zeros(len(p)) if n == 'head' else np.clip(1.5 - np.hypot(*(p - far).T) / 80, 0, 1) if far else np.clip(np.abs(p[:, 0] - 395) / 70 - .35, 0, 1); new = ramp(l * 1.05 + scaly * (.17 * sh + .1 * (rid - .5)), self.SKIN)
                if n == 'head':
                    keep = (np.abs(p - (344, 228)) < (32, 22)).all(1) & (c.mean(1) > 120)
                    for e in self.EYES: keep |= ((p - e) ** 2).sum(1) < 100
                    new[keep] = c[keep]
            L.c = np.where(gold[:, None], np.clip(c * (1.1, 1.02, .85), 0, 255), new)
        self.hoods = [(turn, flip, cobra(size, self.BACK, hood=w, eye=(255, 96, 30))) for turn, size, w, flip in self.NECKS]
    def coils(self, t, push, rise, wave=1., squeeze=0.):
        w = lambda k, a: a * wave * np.sin(t - k); x, y = 400 + push, 478 + rise; f = push * .35
        pts = [(x, y, 74), (x + 2, y + 70, 80), (x + 40 + w(.2, 6), y + 142 - squeeze * .5, 78), (530 + f + w(.4, 8), 668, 70), (662 + f + w(.7, 10), 682, 63), (728 + f + w(1, 8), 752, 60), (650 + f + w(1.2, 8), 816, 61), (470 + f + w(1.5, 8), 818, 62), (270 + f + w(1.8, 8), 814, 62), (132 + f + w(2.1, 8), 770, 58),
               (116 + f + w(2.3, 8), 690, 56), (210 + f + w(2.6, 8), 648, 54), (380 + f, 656, 52), (560 + f + w(3, 8), 636, 50), (720 + f + w(3.4, 10), 620, 44), (840 + f + w(3.8, 14), 570 + w(4, 8), 35), (880 + f + w(4.2, 20), 480 + w(4.4, 12), 24), (850 + f + w(4.6, 28), 400 + w(4.8, 14), 12), (800 + f + w(5, 36), 360 + w(5.2, 16), 4)]
        waist, front, back = tube(pts, self.BACK, 17, side=1, bands=30, step=.9, ink=.62, cuts=(5, 9.8)); return back, waist, front
    def pose(self, t=0., lean=0., nod=0., rise=0., push=0., arms=None, legs=None, sway=0., glow=0., fan=1.):
        out = dict(zip(self.ORDER, super().pose(t, lean, nod, rise, push, arms, ((0, 0), (0, 0)), sway, glow))); hips = np.array(self.HIPS, float); turn, head = about(lean, hips, hips + (push, rise)), about(nod * .5, self.NECK)
        root = turn(head(np.array([[392, 300.]])))[0]; hoods = []
        for k, (a, flip, L) in enumerate(self.hoods): hoods.append((about(lean + a * fan + 3 * np.sin(t - k), (0, 0), root)(L.p * (flip, 1)), L.c * (.78 if k < 2 else .9), L.a * 1.1))
        back, waist, front = self.coils(t, push, rise, squeeze=max(0, rise))
        return hoods + [back] + [out[n] for n in ('arm_lu', 'arm_ru', 'arm_lm', 'arm_rm')] + [waist, front] + [out[n] for n in ('torso', 'arm_rl', 'arm_ll', 'skirt', 'panel', 'head')]
    def defeat(self, i, n):         # he bursts, and the water he held runs out
        t = .96 * (i + 1) / n; out = []; droop = ease(t * 2.4)
        for p, c, a in self.pose(t * 5, lean=-5 * droop, nod=-20 * droop, rise=30 * droop, arms={'arm_lu': (-70 * droop, -30 * droop), 'arm_ru': (70 * droop, 30 * droop), 'arm_lm': (-40 * droop, -20 * droop), 'arm_rm': (46 * droop, 20 * droop)}, fan=1 + .3 * droop):
            q, tt = shatter(p, max(0, t - .2) / .8, 5, 46, fall=560, spread=.3, wind=(0, -60), floor=876, spin=90); m = np.clip(tt * 1.6, 0, 1)[:, None]; out.append((q, c * (1 - m) + ramp(.25 + c.mean(1) / 230, self.WATER) * m, a * (p[:, 1] * 13 % 17 / 17 > max(0, t - .72) * 3.6)))
        return out

ALL = {b.name: b for b in (Vritra,)}

if __name__ == '__main__': bb.ALL = {**bb.ALL, **ALL}; bb.main(sys.argv[1:] or ALL)
