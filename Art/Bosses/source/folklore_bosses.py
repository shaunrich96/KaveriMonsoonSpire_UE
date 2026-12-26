"""Bosses from Indian myth for levels 11 to 50, rebuilt from the Yaksha's and the Guard's own drawings.

Run: python3 folklore_bosses.py [Nakra Makara Vetala ...]
"""
import sys
import numpy as np
import build_bosses as bb
import beast_parts as bp
import build_enemies as be
import folklore as fl
import scales
import quads
from build_bosses import RELEASE as R
from build_enemies import TAU, about, ease, keys, shatter
from scales import Paint, ramp, spline, tube, cobra, scale_shade, is_gold

class Posed(bb.Boss):
    """A boss whose moves are tables: for each part of the pose, its values at some frames."""
    floor = 800; fall = 620; MOVES = {}
    def rest(self, t): return {}
    def play(self, move, i, n):
        t = TAU * i / n; k = self.rest(t); k.update({name: keys(i, *points) for name, points in self.MOVES[move].items()}); return self.pose(t=t, **k)
    def idle(self, i, n): t = TAU * i / n; return self.pose(t=t, **self.rest(t))
    def strike(self, i, n): return self.play('strike', i, n)
    def slam(self, i, n): return self.play('slam', i, n)
    def cast(self, i, n): return self.play('cast', i, n)
    def rage(self, i, n): t = TAU * i / n; return self.flash(self.pose(t=t, **{**self.rest(t), **{k: v(t) if callable(v) else v for k, v in self.MOVES['rage'].items()}, 'x': 7 * (-1) ** i}), .1 + .08 * np.sin(t))
    def defeat(self, i, n):
        t = .96 * (i + 1) / n; d = ease(t * 2.4); out = []
        for p, c, a in self.pose(t=t * 5, **{k: v * d for k, v in self.MOVES['defeat'].items()}):
            q, tt = shatter(p, max(0, t - .2) / .8, 5, 64, fall=self.fall, spread=.28, wind=(0, -40), floor=self.floor - 6, spin=90); grey = c.mean(1, keepdims=True) * .8 + 20
            out.append((q, c * (1 - tt[:, None]) + grey * tt[:, None], a * (p[:, 1].astype(int) * 13 % 17 / 17 > max(0, t - .72) * 3.6)))
        return out
GOLD = bp.GOLD
scales.FINE = .55
def beat(before, hit, start=None): start = np.zeros_like(np.array(hit, float)) if start is None else start; return ((0, start), (6, before), (R, hit), (11, np.array(hit) * .9 + np.array(start) * .1), (13, start))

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

class YakshaFolk(bb.Yaksha):
    """The Yaksha's body in other colours."""
    SKIN = CLOTH = HAIR = None
    def __init__(self):
        super().__init__()
        for n, L in self.l.items():
            c, p = L.c, L.p; l = c.mean(1) / 172; gold = is_gold(c); new = ramp(l * 1.35, self.CLOTH) if n in ('skirt', 'panel') else ramp(l * 1.05, self.SKIN)
            if n == 'head':
                hair = ((p[:, 0] > 404) | (p[:, 1] < 140) | (p[:, 0] < 312) & (p[:, 1] < 238)) & ~gold; new[hair] = ramp(l[hair] * 1.5 + .06, self.HAIR); keep = (np.abs(p - (344, 228)) < (32, 22)).all(1) & (c.mean(1) > 120)
                for e in self.EYES: keep |= ((p - e) ** 2).sum(1) < 100
                new[keep] = c[keep]
            L.c = np.where(gold[:, None], np.clip(c * (1.1, 1.02, .85), 0, 255), new)
    def parts(self, *a, **k): return dict(zip(self.ORDER, bb.Yaksha.pose(self, *a, **k)))
    def frame(self, lean, nod, rise, push):
        hips = np.array(self.HIPS, float); turn, head = about(lean, hips, hips + (push, rise)), about(nod, self.NECK); return turn, lambda p: turn(head(p))

class Kabandha(YakshaFolk):
    """A giant with no head: a blow drove it down into his belly. His arms reach for miles."""
    name = 'Kabandha'; units = 400; hover = 0; tall = 640; foot = (420, 716); cell = (1000, 900); pivot = (500, 780); colours = 64
    SKIN = [(26, 14, 16), (84, 46, 40), (144, 88, 66), (198, 142, 100), (244, 206, 156)]; CLOTH = [(10, 18, 34), (20, 48, 80), (38, 90, 122), (96, 160, 170), (190, 226, 208)]; HAIR = [(20, 8, 10), (64, 24, 20), (120, 52, 34), (180, 98, 60)]
    ORDER = ('leg_r', 'leg_l', 'torso', 'arm_rl', 'arm_ll', 'skirt', 'panel', 'head'); LONG = 1.62
    def __init__(self):
        every = bb.Yaksha.ORDER; mine = self.ORDER; self.ORDER = every; super().__init__(); self.ORDER = mine; self.ARMS = {}
        for n, at in (('arm_rl', (506, 290)), ('arm_ll', (282, 300))):
            j = np.array(bb.Yaksha.ARMS[n], float); L = self.l[n]; self.ARMS[n] = tuple(map(tuple, (j - j[0]) * self.LONG + at)); L.p = (L.p - j[0]) * self.LONG + at; L.a = L.a * self.LONG ** 2 * 1.1
        h = self.l['head']; p = h.p; face = (((p - (350, 212)) / (56, 58)) ** 2).sum(1) < 1; face &= (p[:, 1] > 160) & (p[:, 0] > 316); s = 1.72; soft = ease((1 - np.sqrt((((p[face] - (350, 212)) / (56, 58)) ** 2).sum(1))) / .3); h.p, h.c, h.a = (p[face] - (350, 212)) * s + (396, 398), h.c[face], h.a[face] * s * s * soft; h = self.l['head'] = bp.fine(h); h.a = h.a * 1 / 1.2 * 1.1
        P = Paint(250, 170, 300, 170); m = P.mask([(286, 320), (300, 262), (340, 226), (396, 214), (450, 224), (482, 252), (492, 312), (400, 330)]); P.fill(m, self.SKIN, depth=30, line=3, base=.3, round_=5, tex=.05 * np.sin(P.xx * .11) * np.sin(P.yy * .13)); self.hump = bp.fine(P.layer())
        P = Paint(300, 170, 200, 110)
        for k in range(9): bp.plume(P, (350 + k * 11, 236 - 6 * np.sin(k / 8 * np.pi)), (322 + k * 19, 196 - 14 * np.sin(k * 1.7)), 15, self.HAIR, .5, 2)
        self.tuft = bp.fine(P.layer()); P = Paint(250, 170, 320, 200); r = np.random.default_rng(4)
        for k in range(46):                     # what is left of his hair hangs over the stump
            a = (k * .618 % 1) * 2 - 1; x = 394 + a * 74; y = 226 + 26 * a * a - 5; bp.plume(P, (x, y), (x + a * 34 + r.uniform(-9, 9), y + r.uniform(44, 66) - 12 * abs(a)), 11, self.HAIR, .34 + .2 * r.random(), 2)
        self.locks = bp.fine(P.layer())
    def pose(self, t=0., lean=0., nod=0., rise=0., push=0., arms=None, legs=((0, 0), (0, 0)), sway=0., glow=0.):
        arms = arms or {}; legs = ((legs[0][0] * .3 - 44, legs[0][1] * .3 + 34), (legs[1][0] * .3, legs[1][1] * .3)); rise = min(rise, 10) * .35; eyes = self.EYES; self.EYES = tuple(map(tuple, (np.array(eyes, float) - (350, 212)) * 1.72 + (396, 398)))
        try: o = self.parts(t, lean, 0, rise, push, arms, legs, sway, glow)
        finally: self.EYES = eyes
        turn, _ = self.frame(lean, 0, rise, push); q, c, a = o['head']; o['head'] = (turn((self.l['head'].p - (396, 398)) * (1, 1 + .02 * np.sin(t) - nod * .004) + (396, 398)), c, a); T, H, K = self.tuft, self.hump, self.locks
        return [o['arm_rl'], (turn(T.p), T.c, T.a), o['leg_r'], o['leg_l'], (turn(H.p), H.c, H.a), o['torso'], (turn(K.p), K.c, K.a), o['skirt'], o['panel'], o['head'], o['arm_ll']]

class Mayasura(YakshaFolk):
    """The builder of palaces that are not there, with a face for every side and a wheel that turns behind him."""
    name = 'Mayasura'; units = 400; hover = 30; tall = 740; foot = (400, 786); cell = (1000, 1000); pivot = (500, 760); colours = 68
    SKIN = [(30, 12, 44), (86, 36, 92), (146, 74, 138), (204, 130, 172), (248, 208, 214)]; CLOTH = [(8, 28, 40), (12, 76, 92), (28, 138, 146), (120, 212, 196), (226, 252, 224)]; HAIR = [(12, 10, 30), (36, 34, 84), (74, 82, 150), (150, 170, 216)]
    def __init__(self):
        super().__init__(); P = Paint(-250, -250, 500, 500); X, Y = P.xx, P.yy; r, a = np.hypot(X, Y), np.arctan2(Y, X); k = a / TAU * 24; tooth = np.abs((k % 1) - .5) * 2; V = [(20, 8, 40), (60, 24, 96), (116, 58, 160), (190, 130, 220)]
        P.fill((r < 226 + 12 * (tooth > .5)) & (r > 178), GOLD, depth=16, line=4, base=.44, round_=2, tex=.12 * np.sin(k * TAU * 2) * (r > 196) * (r < 212)); P.fill((r < 182) & (r > 60), V, depth=60, line=0, base=.4, tex=.1 * np.sin(r / 5))
        for i in range(12): b = TAU * i / 12; P.fill(P.mask([(np.cos(b + d) * q, np.sin(b + d) * q) for d, q in ((0, 74), (.17, 124), (.1, 158), (0, 172), (-.1, 158), (-.17, 124))]), [(10, 60, 70), (24, 150, 150), (150, 236, 210)] if i % 2 else GOLD, depth=16, line=3, base=.5, round_=2)
        P.fill((r < 66) & (r > 44), GOLD, depth=11, line=3, base=.5, round_=2); self.wheel = bp.fine(P.layer())
    def pose(self, t=0., lean=0., nod=0., rise=0., push=0., arms=None, legs=((0, 0), (0, 0)), sway=0., glow=0.):
        o = self.parts(t, lean, nod, rise, push, arms, legs, sway, glow); turn, head = self.frame(lean, nod, rise, push); W = self.wheel; size = 1.1 + .12 * min(glow, 1.2); hot = .25 * min(glow, 1.2); h = self.l['head']; out = [(turn(about(t * 57.3 / 12, (0, 0))(W.p) * size + (392, 205)), W.c + (255 - W.c) * hot * .4, W.a * size ** 2)]
        for way, dx, k in ((-1, 84, .74), (1, -80, .74)): out.append((turn(head((h.p - (366, 262)) * (.86 * way, .86) + (366 + dx, 262))), o['head'][1] * k, h.a * .8))
        return out[:1] + [o[n] for n in ('arm_lu', 'arm_ru', 'arm_lm', 'arm_rm', 'leg_r', 'leg_l')] + out[1:] + [o[n] for n in ('torso', 'arm_rl', 'arm_ll', 'skirt', 'panel', 'head')]

class Brahmarakshasa(YakshaFolk):
    """A scholar's ghost who misused what he knew. He is bound to his banyan, and it to him."""
    name = 'Brahmarakshasa'; units = 440; hover = 0; tall = 830; foot = (410, 880); cell = (1200, 1200); pivot = (600, 1040); colours = 72
    SKIN = [(14, 22, 18), (44, 66, 44), (86, 116, 66), (142, 166, 98), (214, 226, 162)]; CLOTH = [(48, 18, 6), (120, 56, 12), (196, 110, 24), (240, 170, 60), (255, 226, 140)]; HAIR = [(40, 30, 28), (110, 92, 78), (184, 168, 144), (244, 236, 214)]
    BARK = [(22, 12, 14), (60, 38, 32), (108, 74, 54), (160, 120, 84), (216, 180, 132)]; LEAF = [(8, 30, 26), (18, 70, 44), (46, 122, 58), (120, 180, 82), (214, 232, 140)]
    def __init__(self):
        super().__init__(); r = np.random.default_rng(12); P = Paint(-120, -230, 1060, 470); spots = []
        for _ in range(1000): a = r.uniform(np.pi, TAU) if r.uniform() < .8 else r.uniform(0, np.pi); q = np.sqrt(r.uniform()); x = 410 + np.cos(a) * q * 440; y = 70 + np.sin(a) * q * (250 if np.sin(a) < 0 else 70) + 16 * np.sin(x / 60); spots.append((y, x))
        for y, x in sorted(spots):
            a = r.uniform(20, 160); d = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]) * r.uniform(30, 46); x0, y0 = int(max(x - 70, P.x0)), int(max(y - 20, P.y0)); x1, y1 = int(min(x + 70, P.x0 + P.w)), int(min(y + 74, P.y0 + P.h))
            if x1 - x0 < 60 or y1 - y0 < 50: continue
            S = Paint(x0, y0, x1 - x0, y1 - y0); bp.plume(S, (x, y), (x + d[0], y + d[1]), 24, self.LEAF, .2 + .24 * np.clip((160 - y) / 300, 0, 1) + r.uniform(-.06, .08), 2); sl = (slice(y0 - P.y0, y1 - P.y0), slice(x0 - P.x0, x1 - P.x0)); m = S.a > 0; P.c[sl][m] = S.c[m]; P.a[sl][m] = 1
        self.canopy = bp.fine(P.layer())
    def wood(self, pts, shade=0., phase=0.):
        """A trunk or root: a round body with grain instead of scales."""
        p, c, a = tube(pts, self.BARK, 300, side=0, step=1.1, ink=.5, shade=shade); return p, c * (1 + .16 * np.sin(p[:, 0] / 5.5 + np.sin(p[:, 1] / 26) * 2 + phase) + .1 * np.sin(p[:, 0] / 2.3 + p[:, 1] / 31))[:, None].clip(.6, 1.35), a
    def pose(self, t=0., lean=0., nod=0., rise=0., push=0., arms=None, legs=None, sway=0., glow=0.):
        rise *= .3; push *= .5; o = self.parts(t, lean, nod, rise, push, arms, ((0, 0), (0, 0)), sway * .4, glow); w = lambda k, a: a * np.sin(t - k); out = []; C = self.canopy; lift = np.clip((240 - C.p[:, 1]) / 400, 0, 1); q = C.p.copy(); q[:, 0] += 7 * np.sin(t + q[:, 1] / 60) + push * .3; q[:, 1] += 3 * np.sin(t * 2 + q[:, 0] / 80)
        out.append(self.wood([(470, 100, 96), (500, 320, 92), (510, 560, 104), (520, 760, 150), (520, 868, 190)], .16))
        for k, (x, e) in enumerate(((60, 640), (150, 868), (226, 560), (640, 868), (716, 610), (790, 868), (850, 540))): out.append(self.wood([(x, 90, 13), (x + w(k, 8), 90 + (e - 90) * .5, 11), (x + w(k + .6, 14) * (e < 860), e, 5 if e < 860 else 18)], .12, k))
        out.append((q, C.c, C.a)); x, y = 402 + push, 470 + rise
        for a, b, r0 in ((-300, 878, 40), (-170, 884, 46), (330, 880, 44), (190, 888, 50)): out.append(self.wood([(x + a * .1, y + 150, 58), (x + a * .35, y + 270 + w(a, 3), r0 * 1.1), (402 + a * .72, b - 42, r0 * .72), (402 + a * 1.25, b, 3)], .04, a))
        out.append(self.wood([(x, y - 10, 78), (x + 4, y + 100, 88), (404 + push * .5, y + 230, 112), (404, 850, 150), (404, 882, 168)])); return out + [o[n] for n in ('arm_lu', 'arm_ru', 'arm_lm', 'arm_rm', 'torso', 'arm_rl', 'arm_ll', 'skirt', 'panel', 'head')]
    def defeat(self, i, n):
        t = .96 * (i + 1) / n; d = ease(t * 2.4); out = []
        for p, c, a in self.pose(t * 5, lean=-5 * d, nod=-20 * d, rise=40 * d, arms={'arm_lu': (-70 * d, -30 * d), 'arm_ru': (70 * d, 30 * d), 'arm_lm': (-40 * d, -20 * d), 'arm_rm': (46 * d, 20 * d)}): q, tt = shatter(p, max(0, t - .2) / .8, 5, 60, fall=720, spread=.25, wind=(0, -30), floor=884, spin=100); out.append((q, c * (1 - .4 * tt[:, None]), a * (p[:, 1].astype(int) * 13 % 17 / 17 > max(0, t - .72) * 3.6)))
        return out

class Vetala(Posed, fl.ImpFolk):
    """The spirit that hangs from the burning-ground tree inside a dead man's skin, and asks riddles."""
    name = 'Vetala'; units = 330; hover = 20; tall = 715; foot = (400, 1412); cell = (900, 900); pivot = (400, 720); HORNLESS = True; colours = 64; lift = 1.12; floor = 1412; fall = 700
    SKIN = [(16, 22, 34), (50, 72, 84), (98, 128, 126), (158, 184, 164), (230, 240, 210)]; LINES = [(70, 30, 60), (120, 50, 80), (170, 90, 100)]; CLOTH = [(26, 4, 12), (84, 10, 20), (152, 24, 30), (196, 40, 36), (232, 92, 60)]; HAIR = [(50, 50, 66), (120, 120, 134), (196, 196, 196), (252, 250, 236)]
    MEMBRANE = [(16, 14, 34), (44, 34, 74), (84, 66, 118), (138, 116, 158), (214, 196, 206)]; FLAME = [(10, 70, 50), (30, 160, 90), (120, 240, 140), (240, 255, 220)]
    MOVES = dict(strike=dict(x=beat(60, -120), lean=beat(16, -18), nod=beat(-8, 10), flap=beat(1.1, -.8), near=beat((-60, -50), (70, 10)), far=beat((-50, -20), (44, -20)), feet=beat(((60, -40), (40, -20)), ((-50, -60), (90, -60)), ((30, -70), (0, -30)))),
                   slam=dict(y=beat(-120, 30, -10), lean=beat(-4, 10), nod=beat(-14, 14), flap=beat(1.3, -1.2), near=beat((120, 30), (10, 0)), far=beat((70, 10), (0, 0)), fire=beat(1.5, .6, 1.)),
                   cast=dict(y=beat(14, -40, -10), lean=beat(8, -6), nod=beat(12, -12), flap=beat(-.6, 1.2), near=beat((20, 40), (86, 20)), far=beat((-20, -10), (60, -10)), fire=beat(1.6, .3, 1.)),
                   rage=dict(y=-50, nod=-16, flap=lambda t: .7 + .4 * np.sin(2 * t), near=(80, 20), far=(50, 10), fire=1.6), defeat=dict(y=60, lean=16, nod=22, flap=-1.1, near=np.array((-30, -26))))
    def __init__(self):
        fl.ImpFolk.__init__(self); self.wing = bp.wing(self.MEMBRANE, self.SKIN, 620); self.hair = bp.mane(self.HAIR, be.Spirit())
        for L in [*self.l.values(), self.fire]: q = bp.fine(L); L.p, L.c, L.a = q.p, q.c, q.a
    def rest(self, t): return dict(y=-10 + 14 * np.sin(t), lean=2 * np.sin(t), nod=3 * np.sin(t - .8), flap=.25 * np.sin(t), near=(6 * np.sin(t - .5), 6 * np.sin(t - 1)), feet=((30, -70 + 10 * np.sin(t)), (0, -30 + 14 * np.sin(t))))
    def pose(self, t=0., x=0., y=0., lean=0., nod=0., flap=0., near=(0, 0), far=(0, 0), fire=1., feet=((30, -70), (0, -30))):
        feet = np.array(feet, float) + (x, y); k = dict(lean=lean, nod=nod, push=x, drop=y - 40); out = be.Imp.pose(self, t=t, near=near, far=far, feet=feet, fire=fire, **k); on = self.head_at(k); root = self.head_at({**k, 'nod': 0})(np.array([[430, 905.]]))[0]
        def wing(turn, lag, at): s = flap + lag; m = about(lean + turn + 30 * s, (0, 0)); return m(self.wing.p * (1 - .1 * abs(s), .86 + .14 * s)) + root + at
        lay = lambda turn, size, at: on(about(turn, (0, 0))(fl.flowing(self.hair, t, .7) * size) + at)
        return [(wing(-48, -.12, (-50, 10)), self.wing.c * .62, self.wing.a), (lay(24, 1.05, (300, 790)), self.hair.c * .75, self.hair.a)] + out[:-1] + [(wing(-10, 0, (0, 0)), self.wing.c, self.wing.a), (lay(4, .95, (285, 775)), self.hair.c, self.hair.a), (lay(38, .62, (280, 765)), self.hair.c * 1.06, self.hair.a), out[-1]]

class Nakra(Posed):
    """The crocodile that held an elephant king by the leg for a thousand years."""
    name = 'Nakra'; units = 235; hover = 0; tall = 520; foot = (520, 600); cell = (1000, 560); pivot = (500, 440); colours = 64; floor = 600
    HIDE = [(12, 20, 20), (36, 56, 44), (74, 96, 60), (124, 140, 84), (198, 204, 142)]; UNDER = [(60, 44, 30), (128, 104, 66), (196, 174, 116), (240, 226, 172)]
    MOVES = dict(strike=dict(x=beat(70, -130), jaw=beat(30, 0, 3), head=beat(10, -4), y=beat(12, -8), tail=beat(-60, 50)), slam=dict(pitch=beat(16, -3), y=beat(-34, 8), jaw=beat(18, 6, 3), head=beat(12, -8), tail=beat(40, -120)), cast=dict(head=beat(-6, 20), jaw=beat(0, 34, 3), pitch=beat(-2, 5), tail=beat(-30, 40)),
                   rage=dict(head=lambda t: 18 + 4 * np.sin(2 * t), jaw=30, pitch=5, tail=lambda t: 60 * np.sin(t)), defeat=dict(y=40, head=-10, jaw=16, tail=60))
    def __init__(self):
        super().__init__(); self.upper, self.lower = bp.jaws(self.HIDE, self.UNDER); self.paw = bp.paw(self.HIDE, size=.95); P = Paint(-40, -60, 80, 76); P.fill(P.mask([(-30, 12), (-14, -26), (8, -50), (18, -20), (30, 12)]), self.HIDE, depth=20, line=5, base=.55, round_=2); self.scute = bp.fine(P.layer())
    def rest(self, t): return dict(jaw=3 + 2 * np.sin(t), head=2 * np.sin(t - .6), y=4 * np.sin(t), tail=16 * np.sin(t), walk=1.)
    def pose(self, t=0., x=0., y=0., pitch=0., head=0., jaw=3., tail=0., walk=0.):
        c = np.array([640, 470.]); m = about(pitch, c, c + (x, y)); at = lambda a, b: m(np.array([[a, b]], float))[0]; H = self.HIDE; w = lambda k, a: a * np.sin(t - k); out = []; st = lambda ph: be.step(t / TAU + ph, 34, 26) * walk
        def leg(hx, hy, rest, ph, r, shade, way): return quads.limbs(at(hx, hy), np.array([rest, 560.]) + st(ph), r, H, 22, way, self.paw, shade, reach=(96, 86), band=False)
        out += leg(380, 450, 330, .5, (58, 40, 30), .16, 1) + leg(720, 450, 760, 0, (66, 42, 30), .16, 1)
        pts = [(*at(250, 392), 40), (*at(300, 396), 88), (*at(410, 410), 112), (*at(560, 416), 124), (*at(730, 430), 108), (*at(890, 462 + tail * .15), 78), (*at(1040 + w(.5, 10), 488 + tail * .5), 52), (*at(1180 + w(1, 16), 470 + tail * .9 + w(1, 16)), 30), (*at(1290 + w(1.5, 24), 400 + tail * 1.3 + w(1.6, 26)), 7)]
        ridge = spline(pts); s = self.scute; back = []
        for k in range(24, len(ridge) - 8, 17): a, b = ridge[k - 3], ridge[k + 3]; d = b[:2] - a[:2]; ang = np.degrees(np.arctan2(d[1], d[0])); r = ridge[k, 2]; n = np.array([d[1], -d[0]]) / np.hypot(*d); size = .5 + r / 170; back.append((about(ang, (0, 0))(s.p * size) + ridge[k, :2] + n * r * .95, s.c, s.a * size ** 2))
        out += back + [tube(pts, H, 30, side=1, belly=self.UNDER, step=2., bands=44)] + leg(420, 460, 400, 0, (68, 46, 34), 0, 1) + leg(770, 460, 830, .5, (78, 48, 34), 0, 1)
        hinge = at(262, 408); up, lo = about(pitch * .6 + head, (0, 0)), about(pitch * .6 + head - jaw, (0, 0)); L, U = self.lower, self.upper; return out + [(lo(L.p) * .92 + hinge, L.c, L.a * .85), (up(U.p) * .92 + hinge, U.c, U.a * .85)]

class Makara(Posed):
    """The river's own beast: an elephant's trunk, a crocodile's jaws, a lion's feet and the tail of a fish."""
    name = 'Makara'; units = 400; hover = 0; tall = 900; foot = (560, 860); cell = (900, 900); pivot = (440, 760); colours = 72; floor = 860
    HIDE = [(8, 20, 44), (14, 60, 92), (28, 112, 134), (92, 178, 170), (206, 238, 206)]; FIN = [(60, 14, 30), (150, 34, 48), (226, 92, 60), (252, 178, 96), (255, 238, 180)]
    MOVES = dict(strike=dict(x=beat(60, -100), pitch=beat(10, -16), jaw=beat(26, 2, 5), trunk=beat(60, -50), tail=beat(-20, 20)), slam=dict(y=beat(-60, 14), pitch=beat(14, -9), jaw=beat(20, 8, 5), trunk=beat(90, -40), tail=beat(-30, 30)), cast=dict(pitch=beat(-6, 10), jaw=beat(2, 30, 5), trunk=beat(-30, 100), tail=beat(16, -20)),
                   rage=dict(pitch=9, jaw=28, trunk=lambda t: 90 + 20 * np.sin(2 * t), tail=lambda t: 14 * np.sin(t)), defeat=dict(y=50, pitch=-12, jaw=14, trunk=-50, tail=30))
    def __init__(self):
        super().__init__(); self.upper, self.lower = bp.jaws(self.HIDE, eyes=(255, 214, 70)); self.paw = bp.paw(self.HIDE, size=1.05); P = Paint(-70, -330, 420, 560)
        for a, n in zip(range(-92, 70, 17), (190, 240, 280, 300, 300, 280, 250, 210, 170, 130)): v = np.radians(a); bp.plume(P, (np.cos(v) * 20, np.sin(v) * 20), (np.cos(v) * n, np.sin(v) * n), 62, self.FIN, .5, 5)
        self.frill = bp.fine(P.layer()); P = Paint(-250, -340, 500, 380)
        for a, n in ((-168, 180), (-12, 180), (-150, 240), (-30, 240), (-130, 280), (-50, 280), (-110, 300), (-70, 300), (-90, 270)): v = np.radians(a); bp.plume(P, (0, 0), (np.cos(v) * n, np.sin(v) * n), 78, self.FIN, .48, 5)
        self.fan = bp.fine(P.layer())
    def rest(self, t): return dict(y=5 * np.sin(t), pitch=1.5 * np.sin(t - .4), jaw=5 + 3 * np.sin(t - .8), trunk=16 * np.sin(t - 1), tail=8 * np.sin(t - .6))
    def pose(self, t=0., x=0., y=0., pitch=0., jaw=5., trunk=0., tail=0.):
        c = np.array([600, 700.]); m = about(pitch, c, c + (x, y)); at = lambda a, b: m(np.array([[a, b]], float))[0]; H = self.HIDE; w = lambda k, a: a * np.sin(t - k); out = []
        end = np.array([1010 + w(1, 14) + tail, 400 + w(1.4, 10)]); f = self.fan; out.append((about(8 + tail * .8 + w(1.8, 7), (0, 0))(f.p) + end, f.c, f.a)); leg = lambda hx, hy, rest, r, shade: quads.limbs(at(hx, hy), (rest + x * .5, 820), r, H, 20, 1, self.paw, shade, reach=(160, 150))
        out += leg(500, 560, 420, (74, 48, 36), .15); fr = self.frill; neck = at(430, 290); out.append((about(pitch + 3 * np.sin(t - .5), (0, 0))(fr.p) + neck, fr.c, fr.a))
        pts = [(*at(400, 240), 30), (*at(410, 290), 86), (*at(450, 400), 112), (*at(510, 540), 136), (600 + x * .5, 690, 142), (740 + x * .2, 770, 116), (890, 766, 86), (990 + w(.6, 8), 680, 60), (1024 + w(1, 12) + tail * .6, 550, 38), (*end, 22)]; out.append(tube(pts, H, 34, side=1, belly=[(110, 60, 20), (200, 130, 40), (246, 200, 90), (255, 240, 180)], bands=40, step=2.))
        out += leg(560, 590, 520, (86, 52, 38), 0); h = at(402, 268); up, lo = about(pitch + 4, (0, 0)), about(pitch + 4 - jaw, (0, 0)); L, U = self.lower, self.upper; s = .66; out.append((lo(L.p) * s + h, L.c, L.a * s * s)); g = lambda a, b: (up(np.array([[a, b]], float))[0] * s + h); k = trunk
        out.append((up(U.p) * s + h, U.c, U.a * s * s)); base = g(-400, -50); tr = [(*g(-250, -40), 4), (*g(-268, -40), 18), (*g(-320, -44), 30), (*base, 34), (*(base + (-66, 10 - k * .2)), 31), (*(base + (-116, 66 - k * .9)), 27), (*(base + (-128 - k * .3, 138 - k * 1.8)), 22), (*(base + (-170 - k * .3, 176 - k * 2.6)), 17), (*(base + (-214, 150 - k * 3.1)), 10)]
        out.append(tube([(*g(-250, 10), 15), (*g(-330, 60), 13), (*g(-420, 40), 4)], bp.BONE, 30, side=0, step=1.5, ink=.8)); out.append(tube(tr, H, 20, side=1, belly=self.FIN[1:], step=1.6)); out.append(tube([(*g(40, -160), 8), (*g(110, -60), 13), (*g(100, 80), 12), (*g(30, 130), 7)], GOLD, 16, side=0, step=1.5, ink=.8)); return out

class MahaYali(Posed, quads.Yali):
    """The greatest of the pillar beasts, a lion with an elephant's trunk, cast in bronze."""
    name = 'MahaYali'; units = 330; hover = 0; tall = 800; foot = (520, 800); cell = (900, 700); pivot = (450, 600); colours = 72; TRUNK = True
    HIDE = [(10, 26, 30), (26, 70, 66), (62, 122, 98), (134, 176, 120), (224, 230, 168)]; MANE = [(60, 24, 8), (140, 72, 18), (218, 142, 40), (250, 206, 100), (255, 244, 196)]; CLOTH = [(40, 6, 18), (112, 16, 34), (184, 36, 44), (236, 104, 72)]
    Z = ((0, 0),) * 4
    MOVES = dict(strike=dict(x=beat(70, -110), pitch=beat(-7, 9), nod=beat(12, -14), tail=beat(60, -50), jaw=beat(-20, 70), feet=beat(Z, ((-60, -40), (0, 0), (-150, -200), (0, 0)), Z)), slam=dict(y=beat(60, -10), pitch=beat(10, -4), nod=beat(-10, 12), tail=beat(80, -60), jaw=beat(80, -20), feet=beat(((-60, -230), (0, 0), (-90, -260), (0, 0)), ((-20, 0), (0, 0), (-30, 0), (0, 0)), Z)),
                   cast=dict(y=beat(20, -10), pitch=beat(-4, 6), nod=beat(10, -16), jaw=beat(-20, 90), tail=beat(-30, 60)), rage=dict(nod=-14, jaw=lambda t: 80 + 14 * np.sin(2 * t), pitch=5, tail=lambda t: 50 * np.sin(t)), defeat=dict(y=70, nod=-20, pitch=-6, tail=60, jaw=-20))
    def __init__(self): super().__init__(); self.beast()
    def rest(self, t): f = t / TAU; return dict(y=6 * np.sin(t), nod=3 * np.sin(t - .8), tail=16 * np.sin(t), jaw=10 * np.sin(t - 1), feet=[tuple(be.step(f + a, 26, 24)) for a in (.5, 0, 0, .5)])
    def pose(self, feet=((0, 0),) * 4, **k): return self.quad(feet=[tuple(q) for q in np.array(feet, float)], **k)

ALL = {b.name: b for b in (Nakra, Makara, Vetala, Brahmarakshasa, Kabandha, MahaYali, Mayasura, Vritra)}

if __name__ == '__main__': bb.ALL = {**bb.ALL, **ALL}; bb.main(sys.argv[1:] or ALL)
