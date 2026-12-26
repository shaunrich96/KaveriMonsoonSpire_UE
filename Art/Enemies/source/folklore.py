"""Characters of Indian folklore for levels 11 to 50, rebuilt from the four enemies' own drawings.

Run: python3 folklore.py [Kuttichathan Raktabija Churel Naga]
"""
import os
import sys
import numpy as np
from scipy import ndimage as nd
import scales as sc
from scales import ramp, tube, cobra, Paint, is_gold
import beast_parts as bp
import quads
import build_enemies as be
from build_enemies import Layer, TAU, about, ease, keys, shatter, limb, reach, bend_of

GOLD = [(66, 32, 14), (146, 84, 24), (214, 146, 40), (248, 200, 84), (255, 238, 170)]
BLOOD = [(26, 4, 12), (84, 10, 20), (152, 24, 30), (212, 58, 44), (250, 132, 92)]
STEEL = [(24, 22, 34), (70, 76, 98), (134, 146, 168), (204, 216, 228), (250, 255, 255)]

def gilded(c, new):
    """New colours for everything that isn't gold."""
    g = is_gold(c); return np.where(g[:, None], np.clip(c * (1.12, 1.04, .86), 0, 255), new)
def lum(c): return c.mean(1) / 205

def rim(layers, width):
    """Darkens the edge of the whole figure, where the drawing's own glow or paper would show through the new colours."""
    size = max(int(L.p.max()) for L in layers) + 3; m = np.zeros((size, size), bool)
    for L in layers: q = L.p.astype(int)[L.a > .5]; m[q[:, 1], q[:, 0]] = True
    d = nd.distance_transform_edt(m)
    for L in layers: q = L.p.astype(int); k = np.clip(d[q[:, 1], q[:, 0]] / width, 0, 1)[:, None]; L.c = L.c * k + sc.INK * (1 - k)

class Raktabija(be.Guard):
    """The demon from whose every drop of blood another rises."""
    name = 'Raktabija'
    SKIN = [(26, 4, 14), (92, 12, 24), (164, 30, 32), (222, 74, 52), (255, 158, 112)]; CLOTH = [(8, 10, 22), (22, 28, 56), (44, 56, 98), (84, 104, 150), (160, 180, 206)]
    def __init__(self):
        super().__init__(); size = be.ENLARGE, be.SPRITE_SCALE; import build_bosses as bb; be.ENLARGE, be.SPRITE_SCALE = size      # the bosses' tools set their own sizes
        for n, L in self.l.items():
            if n == 'inner': continue
            p, c = L.p, L.c; new = ramp(lum(c) * 1.02, self.SKIN)
            if n == 'body': cloth = (p[:, 1] > 815); new[cloth] = ramp(lum(c)[cloth] * .95, self.CLOTH)
            if n == 'mace': hand = (p[:, 1] < 812) & ((p[:, 0] < 760) | (p[:, 0] > 830) | (p[:, 1] > 575)); new = np.where(hand[:, None], new, ramp(lum(c) * .95, STEEL))
            if n == 'plate': new = ramp(lum(c) * .95, self.CLOTH)
            L.c = gilded(c, new)
        b = self.l['body']; b.a = np.where((b.p[:, 1] < 398) & (b.p[:, 0] < 1105), 0, b.a)
        h = bb.Yaksha().l['head']; self.head = Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); s = 2.1; self.head.p = (h.p - (366, 262)) * s + (1012, 425); self.head.a = h.a * s * s; self.head.c = h.c
        c = h.c; dark = (c.max(1) - c.min(1) < 46) & (c.mean(1) < 215) & ~is_gold(c); self.head.c = np.where(dark[:, None] & (c.mean(1) < 150)[:, None], ramp(c.mean(1) / 150, self.SKIN), c)
    def pose(self, **k):
        out = super().pose(**k); lean, push, drop, nod = (k.get(n, 0.) for n in ('lean', 'push', 'drop', 'nod')); hips = np.array([1070, 780.]); turn, head = about(lean, hips, hips + (push, drop)), about(nod, (1000, 400))
        out.append((turn(head(self.head.p)), self.head.c, self.head.a)); return out

class Churel(be.Spirit):
    """A restless woman's ghost: black hair, a red cloth, feet turned backwards."""
    name = 'Churel'
    SKIN = [(20, 14, 32), (62, 54, 84), (124, 116, 146), (188, 184, 200), (240, 238, 240)]; HAIR = [(6, 5, 12), (18, 15, 28), (40, 34, 54), (92, 82, 112)]; SMOKE = [(18, 4, 14), (62, 10, 24), (122, 22, 34), (178, 52, 48)]
    def __init__(self):
        super().__init__()
        for n, L in self.l.items():
            p, c = L.p, L.c; l = c.mean(1) / 178; sandy = c[:, 0] > c[:, 2] + 6; gold = is_gold(c) & (np.abs(p[:, 0] - 1545) < 85) & (p[:, 1] < 605) & (p[:, 1] > 385) & (c[:, 0] - c[:, 2] > 90)
            hair = sandy & (p[:, 1] < 560); smoke = sandy & (p[:, 1] >= 560); new = ramp(l * 1.02, self.SKIN); new[hair] = ramp(l[hair] * .95, self.HAIR); new[smoke] = ramp(l[smoke], self.SMOKE); new[gold] = ramp(l[gold], GOLD)
            if n == 'body': m = be.inside((1530, 2013), [(1466, 505), (1498, 468), (1545, 520), (1600, 482), (1652, 452), (1676, 520), (1655, 596), (1560, 612), (1482, 590)])[p[:, 1].astype(int), p[:, 0].astype(int)] & ~gold; new[m] = ramp(l[m] * .95 - .04 + .06 * np.sin((p[m, 0] + p[m, 1] * .6) / 7), self.SMOKE); dot = np.hypot(p[:, 0] - 1478, p[:, 1] - 292) < 9; new[dot] = (200, 30, 40)
            e = (((p - (1505, 325)) / (30, 17)) ** 2).sum(1) < 1; new[e] = ramp(l[e], [(120, 10, 10), (240, 60, 20), (255, 220, 120)]); L.c = new; L.a = np.where(hair, np.clip(L.a * 1.5, 0, 1), L.a)

class Naga(be.Guard):
    """A spearman of the snake people, man to the waist and serpent below, under a cobra's hood."""
    name = 'Naga'; units = 205; cell = (410, 380); pivot = (230, 350)
    SKIN = [(8, 22, 30), (16, 62, 66), (32, 116, 104), (84, 174, 138), (184, 230, 180)]; BACK = [(10, 14, 30), (20, 52, 62), (30, 104, 96), (76, 164, 124), (186, 226, 150)]
    def __init__(self):
        super().__init__(); m = self.l['mace']
        for n, L in self.l.items():
            if n in ('inner', 'mace'): continue
            p, c = L.p, L.c; new = ramp(lum(c) * 1.05, self.SKIN)
            if n == 'body': cloth = p[:, 1] > 815; new[cloth] = ramp(lum(c)[cloth], BLOOD); hair = (p[:, 0] > 1020) & (p[:, 1] < 420) & (p[:, 1] > 240); new[hair] = ramp(lum(c)[hair] * .7, Churel.HAIR)
            L.c = gilded(c, new)
        b = self.l['body']; panel = be.inside((1530, 1400), [(880, 800), (985, 800), (985, 1130), (960, 1240), (930, 1240), (890, 1190)])[b.p[:, 1].astype(int).clip(0, 1529), b.p[:, 0].astype(int).clip(0, 1399)]
        b.a = np.where((b.p[:, 1] > 850 + (b.p[:, 0] - 1000) * .02) & ~panel & ~((b.p[:, 1] < 890)), 0, b.a)
        sh = (m.p[:, 1] > 850) & (m.p[:, 1] < 1000) & (np.abs(m.p[:, 0] - 795) < 60); hand = (m.p[:, 1] < 850) ; P, C, A = [m.p[hand]], [m.c[hand]], [m.a[hand]]
        for k in range(-5, 4): P.append(m.p[sh] + (0, 150 * k)); C.append(m.c[sh]); A.append(m.a[sh])
        shaft = [np.concatenate(q) for q in (P[1:], C[1:], A[1:])]; q = Paint(690, -190, 210, 330)
        q.fill(q.mask([(795, -170), (826, -90), (836, -20), (812, 40), (778, 40), (754, -20), (764, -90)]), STEEL, depth=34, line=6, base=.5, round_=2); q.fill(q.mask([(792, -150), (798, -150), (800, 30), (790, 30)], False), STEEL, line=0, base=.95)
        q.fill(q.mask([(766, 34), (824, 34), (832, 58), (820, 80), (770, 80), (758, 58)]), GOLD, depth=20, line=6, base=.5); blade = q.layer()
        self.spear = Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); self.spear.p, self.spear.c, self.spear.a = [np.concatenate([a, b_]) for a, b_ in zip(shaft, (blade.p, blade.c, blade.a))]
        fist = Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); self.fist = fist; k = hand & (np.abs(m.p[:, 0] - 795) < 130); fist.p, fist.c, fist.a = m.p[k], gilded(m.c[k], ramp(lum(m.c[k]) * 1.05, self.SKIN)), m.a[k]
        self.hood = cobra(560, self.BACK, hood=1.15)
    def tail(self, t, push, drop, wave=1., go=0.):
        w = lambda k, a: a * wave * np.sin(t - k); x, y = 1050 + push, 870 + drop
        body = [(x - 4, y - 60, 122), (x + 12, y + 90, 126), (x + 50 + w(0, 12), y + 230, 122), (x + 20 + w(.5, 16), y + 360, 112), (x - 110 + w(.8, 16), 1322, 100), (x - 280 + w(1, 14), 1330, 88), (x - 400 + w(1.3, 12), 1280, 80), (x - 440 + w(1.5, 12), 1190, 76), (x - 390 + w(1.8, 12), 1105, 74), (x - 260 + w(2.1, 12), 1070, 72), (x - 80 + w(2.4, 12), 1110, 70), (x + 120 + w(3, 14), 1240, 64), (x + 300 + w(3.6, 16), 1345, 54), (x + 460 + w(4.2, 20), 1330, 38), (x + 560 + w(4.7, 26), 1240 + w(5, 14), 20), (x + 560 + w(5.2, 34), 1150 + w(5.4, 16), 6)]
        front, back = tube(body, self.BACK, 40, side=1, bands=64, step=2.2, cuts=(7,)); return [back, front]
    def pose(self, lean=0., nod=0., drop=0., push=0., mace=(0, 0, 0), feet=None, t=0., sway=0., tilt=None):
        hips = np.array([1070, 780.]); turn, head = about(lean, hips, hips + (push, drop)), about(nod, (985, 370)); L = self.l
        def base(p):
            h = ease((372 - p[:, 1] + (p[:, 0] < 1000) * 10) / 50)[:, None]; w = ease((850 - p[:, 1]) / 140)[:, None]; q = p * (1 - h) + head(p) * h; return turn(q) * w + (p + (push, drop)) * (1 - w)
        hold = about(mace[2], self.GRIP, turn(np.array([self.GRIP], float))[0] + mace[:2]); wrist = np.array(self.ARM[2], float); hood = about(nod * .5 + 2 * np.sin(t - .6), (0, 0), turn(np.array([[1150, 480.]]))[0]); out = [(hood(self.hood.p), self.hood.c * .92, self.hood.a)] + self.tail(t, push, drop)
        p = L['far_arm'].p; w = ease((p[:, 1] - 500 + (880 - p[:, 0]) * .6) / 130)[:, None]; out.append((base(p) * (1 - w) + hold(p) * w, L['far_arm'].c * .92, L['far_arm'].a))
        p = L['body'].p; q = base(p); cloth = np.clip((p[:, 1] - 860) / 400, 0, 1); q[:, 0] += cloth * (sway + 12 * np.sin(t + p[:, 1] / 110)); out.append((q, L['body'].c, L['body'].a))
        mv, _ = reach(self.ARM, base(np.array([self.ARM[0]], float))[0], hold(wrist[None])[0], bend_of(self.ARM)); out.append((hold(self.spear.p), self.spear.c, self.spear.a)); out.append((hold(self.fist.p), self.fist.c, self.fist.a))
        out.append((limb(L['near_arm'].p, self.ARM, mv, base, 40), L['near_arm'].c, L['near_arm'].a)); out.append((base(L['plate'].p), L['plate'].c, L['plate'].a)); return out

    def attack(self, i, n):         # levels the spear and throws his weight behind it
        k = lambda *p: keys(i, *p)
        return self.pose(lean=k((0, 0), (5, 9), (7, -12), (9, -11), (13, 0)), nod=k((0, 0), (5, -5), (7, 6), (13, 0)), drop=k((0, 0), (5, -8), (7, 14), (13, 0)), push=k((0, 0), (5, 34), (7, -60), (9, -54), (13, 0)),
                         mace=k((0, (0, 0, 0)), (3, (40, -70, -40)), (5, (110, -110, -78)), (7, (-90, -100, -87)), (9, (-84, -96, -87)), (13, (0, 0, 0))), t=TAU * i / n, sway=k((0, 0), (5, -16), (7, 30), (13, 0)))

class Raktabindu(Raktabija):
    """A drop of his blood, grown into a smaller Raktabija."""
    name = 'Raktabindu'; units = 104; cell = (180, 185); pivot = (112, 178)

class ImpFolk(be.Imp):
    """The Imp's body in other colours. HORNLESS cuts his horns off, for those with hair instead."""
    SKIN = LINES = CLOTH = None; HORNLESS = False; FLAME = None
    def __init__(self):
        super().__init__()
        for n, L in self.l.items():
            c, p = L.c, L.p; l = c.mean(1) / 150; ratio = c[:, 0] / np.maximum(c[:, 1], 1); hot = (c[:, 0] > 205) & (c[:, 1] > 118) & (ratio > 1.2); near = lambda x, y, r: np.hypot(p[:, 0] - x, p[:, 1] - y) < r
            new = ramp(l * .95, self.SKIN); new[hot] = ramp(np.clip((c[hot, 1] - 118) / 110, 0, 1), self.LINES)
            if n == 'body':
                cloth = (p[:, 1] > 985 + (p[:, 0] < 400) * 40) & (ratio < 1.62) & ~hot; new[cloth] = ramp(l[cloth] * 1.1, self.CLOTH); belt = cloth & (p[:, 1] < 1062) & (l > .3); new[belt] = ramp(l[belt] * 1.15, GOLD)
                keep = near(207, 838, 24) & (c[:, 0] > 150) | near(196, 905, 46) & (c.min(1) > 88) & (c[:, 0] < 252) & (ratio < 1.4); new[keep] = c[keep]
                if self.HORNLESS: L.a = np.where((p[:, 1] < 752 + (p[:, 0] < 300) * 0) | ((p[:, 1] < 830) & (p[:, 0] > 262) & (p[:, 1] < 830 - (p[:, 0] - 262) * .3)), 0, L.a)
            else:
                ring = (ratio < 1.62) & (near(187, 1040, 36) if n == 'far_arm' else near(275, 1165, 44) if n == 'near_arm' else near(508, 1322, 40)); new[ring] = ramp(l[ring] * 1.2, GOLD)
            L.c = new
        rim(self.l.values(), 5)
        if self.FLAME: self.fire.c = ramp(self.fire.c.mean(1) / 215, self.FLAME)
    def head_at(self, k):
        """How his head moves, for what is joined to it."""
        hips = np.array([470, 1060.]); turn, head = about(k.get('lean', 0.), hips, hips + (k.get('push', 0.), k.get('drop', 0.))), about(k.get('nod', 0.), (320, 850)); return lambda p: turn(head(p))

class Kuttichathan(ImpFolk):
    """The little fire-throwing spirit of Kerala's stories: night-blue skin, lines of white ash, a red cloth."""
    name = 'Kuttichathan'
    SKIN = [(9, 9, 22), (24, 28, 58), (46, 56, 104), (82, 102, 156), (148, 172, 210)]; CLOTH = [(26, 4, 12), (84, 10, 20), (152, 24, 30), (196, 40, 36), (232, 92, 60)]; LINES = [(120, 128, 160), (214, 214, 220), (255, 252, 240)]

def flowing(L, t, size=1., way=1.):
    """Hair that waves more towards its ends."""
    d = np.clip(L.p[:, 0] / 380, 0, 1); q = L.p.copy(); q[:, 1] += (30 * np.sin(q[:, 0] / 75 - t) + 11 * np.sin(q[:, 0] / 38 - 2 * t)) * d * size; return q

class JalaPishacha(ImpFolk):
    """A ghoul of the river bottom, with wet weed for hair and a ball of water in its hand."""
    name = 'JalaPishacha'; units = 118; cell = (210, 180); pivot = (115, 168); HORNLESS = True
    SKIN = [(26, 14, 46), (74, 58, 110), (136, 122, 166), (194, 184, 212), (244, 238, 250)]; LINES = [(60, 150, 190), (130, 220, 236), (236, 255, 255)]; CLOTH = [(36, 10, 22), (84, 22, 40), (142, 46, 50), (196, 96, 66), (236, 170, 110)]
    WEED = [(6, 18, 18), (14, 44, 34), (34, 82, 48), (92, 140, 74)]; WATER = [(18, 60, 120), (40, 130, 190), (110, 210, 230), (236, 255, 255)]
    def __init__(self):
        super().__init__(); self.hair = bp.mane(self.WEED, be.Spirit()); self.ball = Paint(-70, -70, 140, 140); P = self.ball; r = np.hypot(P.xx, P.yy); P.fill(r < 46, self.WATER, depth=40, line=5, base=.34, round_=4, tex=.4 * ease((r - 24) / 20) + .08 * np.sin(P.yy / 6 + np.sin(P.xx / 12) * 2)); P.fill((P.xx + 16) ** 2 + (P.yy + 20) ** 2 < 90, [(255, 255, 255), (255, 255, 255)], line=0); self.ball = bp.fine(P.layer())
    def pose(self, t=0., fire=1., **k):
        out = super().pose(t=t, fire=0, **k); on = self.head_at(k); lay = lambda turn, size, at: on(about(turn, (0, 0))(flowing(self.hair, t, .6) * size) + at)
        far = k.get('far', (0, 0)); hips = np.array([470, 1060.]); m1 = about(k.get('lean', 0) + far[0], self.FAR_ARM[0], on(np.array([self.FAR_ARM[0]], float))[0]); m2 = about(k.get('lean', 0) + sum(far), self.FAR_ARM[1], m1(np.array([self.FAR_ARM[1]], float))[0]); hand = m2(np.array([[100, 950.]]))[0]
        if fire > .2: out.insert(1, (self.ball.p * fire * (1 + .05 * np.sin(2 * t), 1 - .05 * np.sin(2 * t)) + hand, self.ball.c, self.ball.a * fire ** 2))
        return [(lay(74, .92, (292, 800)), self.hair.c * .75, self.hair.a)] + out + [(lay(50, .8, (285, 765)), self.hair.c, self.hair.a), (lay(66, .5, (300, 760)), self.hair.c * 1.15, self.hair.a)]

class Bhuta(ImpFolk):
    """A grinning ghost of ash, one of the crowd that drums through the night of a festival."""
    name = 'Bhuta'; units = 150; cell = (260, 250); pivot = (150, 238); HORNLESS = True
    SKIN = [(30, 22, 30), (84, 74, 78), (150, 140, 134), (206, 198, 184), (250, 246, 232)]; LINES = [(120, 20, 24), (190, 40, 30), (232, 90, 50)]; CLOTH = [(26, 4, 12), (100, 14, 20), (176, 40, 28), (232, 104, 36), (255, 186, 80)]
    HAIR = [(30, 8, 10), (110, 24, 16), (200, 70, 24), (255, 170, 60)]; BEAT = 1
    def __init__(self): super().__init__(); self.hair = bp.mane(self.HAIR, be.Spirit()); self.drum = bp.drum()
    def pose(self, t=0., fire=0., near=(0, 0), far=(0, 0), beat=0., **k):
        out = super().pose(t=t, fire=0, near=(near[0] + 34, near[1] + 30), far=(far[0] - 4, far[1] + 10), **k); on = self.head_at(k); lay = lambda turn, size, at: on(about(turn, (0, 0))(flowing(self.hair, t, .7) * size) + at)
        hips = (k.get('push', 0.), k.get('drop', 0.)); d = (self.drum.p * (1.05, 1 - .05 * beat) + (150, 1165) + hips, self.drum.c, self.drum.a)
        strap = tube([(330, 880, 9), (250, 960, 9), (160, 1050, 9)], [(60, 8, 14), (150, 30, 30), (220, 80, 50), (250, 150, 90)], 14, side=0, ink=.7); strap = (strap[0] + hips, strap[1], strap[2])
        return [(lay(-58, .85, (300, 800)), self.hair.c * .8, self.hair.a)] + out[:2] + [d] + out[2:-1] + [(lay(-30, .7, (290, 790)), self.hair.c, self.hair.a), (lay(-78, .6, (250, 780)), self.hair.c * 1.1, self.hair.a), strap, out[-1]]
    def attack(self, i, n):
        k = lambda *p: keys(i, *p); return self.pose(lean=k((0, 0), (5, 8), (7, -7), (9, -5), (13, 0)), nod=k((0, 0), (5, 12), (7, -9), (13, 0)), drop=k((0, 0), (5, -8), (7, 14), (13, 0)), near=(k((0, 0), (5, 60), (7, -8), (9, 0), (13, 0)), k((0, 0), (5, 50), (7, -6), (13, 0))), far=(k((0, 0), (5, 34), (7, -6), (13, 0)), k((0, 0), (5, 30), (7, -4), (13, 0))), beat=k((0, 0), (6, 0), (7, 1), (10, 0)), t=i * .9)
    def idle(self, i, n):
        t = TAU * i / n; b = np.sin(2 * t); return self.pose(lean=1.5 * np.sin(t), nod=4 * np.sin(t), drop=5 * np.sin(2 * t), near=(8 + 9 * b, 8 * b), far=(5 - 7 * b, -6 * b), t=t)

class Nishachara(ImpFolk):
    """One of those who walk the night, on a bat's wings."""
    name = 'Nishachara'; units = 104; cell = (340, 300); pivot = (130, 215)
    SKIN = [(18, 8, 26), (54, 26, 66), (104, 54, 106), (160, 96, 140), (228, 172, 190)]; LINES = [(150, 90, 40), (240, 170, 60), (255, 240, 170)]; CLOTH = [(20, 12, 10), (70, 44, 24), (130, 88, 40), (190, 142, 70), (236, 202, 130)]; FLAME = [(60, 16, 90), (150, 50, 190), (230, 130, 240), (255, 236, 255)]
    MEMBRANE = [(20, 6, 26), (66, 16, 44), (130, 34, 58), (196, 76, 72), (246, 150, 110)]
    frames = {'Idle': 10, 'Attack': 14, 'Hit': 5, 'Defeat': 9}
    def __init__(self): super().__init__(); self.wing = bp.wing(self.MEMBRANE, self.SKIN, 520)
    def pose(self, t=0., flap=None, near=(0, 0), **k):
        f = np.sin(t) if flap is None else flap; k['drop'] = k.get('drop', 0) - 16 * np.cos(t); fall = -80 + k['drop']; k.setdefault('feet', ((120, fall - 110), (70, fall - 60))); out = super().pose(t=t, near=(near[0] - 20, near[1] - 16), **{**k, 'drop': k['drop'] - 60}); on = self.head_at({**k, 'nod': 0, 'drop': k['drop'] - 60}); root = on(np.array([[430, 900.]]))[0]
        def beat(turn, lag, at): s = f + lag; m = about(turn + 34 * s, (0, 0)); return m(self.wing.p * (1 - .12 * abs(s), .84 + .16 * s)) + root + at
        return [(beat(-52, -.1, (-60, 10)), self.wing.c * .62, self.wing.a)] + out[:-1] + [(beat(-14, 0, (0, 0)), self.wing.c, self.wing.a), out[-1]]
    def idle(self, i, n): t = TAU * i / n; return self.pose(t=t, lean=8 + 2 * np.sin(t), nod=-6 + 3 * np.sin(t))

class Nagini(be.Spirit):
    """A woman of the snake people, black and gold below the waist."""
    name = 'Nagini'; units = 190; tall = 1180; foot = (1600, 1412); cell = (280, 262); pivot = (120, 250); soft = False; frames = {'Idle': 12, 'Attack': 14, 'Hit': 5, 'Defeat': 10}
    SKIN = [(36, 16, 18), (98, 50, 32), (164, 98, 52), (218, 152, 88), (252, 210, 146)]; HAIR = [(8, 6, 14), (22, 16, 28), (46, 34, 50), (104, 84, 104)]; SILK = [(8, 40, 34), (14, 92, 70), (40, 150, 104), (130, 212, 150)]; BACK = [(12, 8, 18), (46, 18, 30), (110, 32, 34), (184, 70, 40), (244, 160, 80)]
    def __init__(self):
        super().__init__(); even = nd.median_filter(be.sheet[:, :2013].mean(2), 13) / 178
        for n, L in self.l.items():
            p, c = L.p, L.c; l = even[p[:, 1].astype(int), p[:, 0].astype(int)] if n != 'body' else c.mean(1) / 178; sandy = c[:, 0] > c[:, 2] + 6; gold = is_gold(c) & (np.abs(p[:, 0] - 1545) < 85) & (p[:, 1] < 605) & (p[:, 1] > 385) & (c[:, 0] - c[:, 2] > 90)
            hair = sandy & (p[:, 1] < 560) & ~gold; new = ramp(l * 1.05, self.SKIN); new[hair] = ramp(l[hair] * .9 - .04, self.HAIR); new[gold] = ramp(l[gold] * 1.1, GOLD)
            if n == 'body':
                e = (((p - (1505, 325)) / (30, 17)) ** 2).sum(1) < 1; new[e] = ramp(l[e], [(60, 90, 10), (190, 220, 40), (255, 255, 190)])
                m = be.inside((1530, 2013), [(1466, 505), (1498, 468), (1545, 520), (1600, 482), (1652, 452), (1676, 520), (1655, 596), (1560, 612), (1482, 590)])[p[:, 1].astype(int), p[:, 0].astype(int)] & ~gold; new[m] = ramp(l[m] * .95 + .07 * np.sin((p[m, 0] + p[m, 1] * .6) / 7), self.SILK); dot = np.hypot(p[:, 0] - 1478, p[:, 1] - 292) < 9; new[dot] = (200, 30, 40)
                L.a = np.where((p[:, 1] > 775) | ((p[:, 1] > 560) & sandy & ((p[:, 0] > 1690) | (p[:, 0] < 1490))), 0, L.a); L.a = np.where(hair, np.clip(L.a * 1.5, 0, 1), L.a)
            else: L.a = np.where(sandy & (L.a < .75), 0, np.clip(L.a * 1.3, 0, 1))
            L.c = new
        self.hood = cobra(430, self.BACK, hood=1.2, eye=(180, 240, 60)); P = Paint(1440, 690, 330, 150); P.fill(P.mask([(1474, 712), (1560, 736), (1690, 700), (1712, 742), (1690, 776), (1566, 800), (1478, 768)]), GOLD, depth=26, line=7, base=.46, tex=.12 * np.sin(P.xx / 7))
        for x, y in ((1500, 744), (1540, 758), (1584, 764), (1628, 756), (1668, 740)): P.fill((P.xx - x) ** 2 + (P.yy - y) ** 2 < 130, [(60, 8, 24), (190, 30, 60), (255, 150, 150)], depth=9, line=4, base=.6, round_=2)
        self.belt = P.layer()
    def pose(self, t=0., lean=0., nod=0., rise=0., push=0., wild=1., **k):
        up = super().pose(t=t, lean=lean, nod=nod, rise=rise, push=push, wild=wild * .8, **k); hips = np.array([1590, 760.]); turn = about(lean, hips, hips + (push, rise)); w = lambda q, a: a * wild * np.sin(t - q); x, y = 1586 + push, 755 + rise
        pts = [(x, y - 20, 84), (x + 8, y + 90, 92), (x + 44 + w(0, 10), y + 210, 92), (x + 20 + w(.5, 14), y + 340 - rise * .5, 86), (x - 90 + w(.8, 14), 1186, 80), (1360 + w(1, 12), 1200, 74), (1268 + w(1.2, 10), 1262, 70), (1300 + w(1.5, 10), 1330, 68), (1420 + w(1.8, 10), 1346, 66), (1600 + w(2.2, 12), 1340, 62), (1780 + w(2.8, 14), 1330, 52), (1920 + w(3.4, 20), 1270, 36), (1980 + w(4, 28), 1170, 20), (1950 + w(4.5, 36), 1090, 6)]
        upper, lower = tube(pts, self.BACK, 32, side=1, bands=30, step=2., cuts=(6,)); hood = turn(about(nod * .5 + 2 * np.sin(t - .6), (0, 0))(self.hood.p) + (1640, 600)); b = self.belt.p
        return [(hood, self.hood.c * .85, self.hood.a), upper, lower] + up[:2] + [(turn(b), self.belt.c, self.belt.a)] + up[2:]

class GuardFolk(be.Guard):
    """The Guard's body in other colours, with another head or without his mace."""
    SKIN = CLOTH = None; HEAD = None
    def __init__(self):
        super().__init__()
        for n, L in self.l.items():
            if n == 'inner': continue
            p, c = L.p, L.c; new = ramp(lum(c) * 1.02, self.SKIN)
            if n == 'body': cloth = p[:, 1] > 815; new[cloth] = ramp(lum(c)[cloth] * .95, self.CLOTH)
            if n == 'mace': hand = (p[:, 1] < 812) & ((p[:, 0] < 760) | (p[:, 0] > 830) | (p[:, 1] > 575)); new = np.where(hand[:, None], new, ramp(lum(c) * .95, STEEL))
            L.c = gilded(c, new)
        b = self.l['body']; b.a = np.where(b.p[:, 1] < 430 + np.abs(b.p[:, 0] - 1010) * .1, 0, b.a)
    def pose(self, **k):
        out = super().pose(**k); lean, push, drop, nod = (k.get(n, 0.) for n in ('lean', 'push', 'drop', 'nod')); hips = np.array([1070, 780.]); turn, head = about(lean, hips, hips + (push, drop)), about(nod, (1040, 420)); L = self.head
        return out + [(turn(head(L.p)), L.c, L.a)]

class Mahisha(GuardFolk):
    """The buffalo demon. He puts his horns down and runs."""
    name = 'Mahisha'; units = 176; tall = 1300; cell = (330, 340)
    SKIN = [(12, 8, 16), (38, 30, 42), (76, 64, 74), (128, 110, 108), (200, 180, 160)]; CLOTH = [(48, 18, 6), (120, 56, 12), (196, 110, 24), (240, 170, 60), (255, 226, 140)]
    def __init__(self): super().__init__(); self.head = bp.placed(bp.buffalo(self.SKIN), 1.02, (1000, 392))
    def move(self, i, n):
        f = i / n; t = TAU * f; o1, o2 = be.step(f + .5, 230, 110), be.step(f, 230, 110)
        return self.pose(lean=-24 + 2 * np.sin(2 * t), nod=-14 + 4 * np.sin(2 * t + 1), drop=36 + 14 * np.cos(2 * t), push=-40, mace=(60 + 10 * np.sin(t), -120 + 16 * np.sin(2 * t), 62 + 6 * np.sin(t)), feet=(o1 + (50, 0), o2 + (-50, 0)), t=t, sway=60 + 20 * np.sin(t))

class Maricha(GuardFolk):
    """The shapeshifter who drew a prince into the forest as a golden deer."""
    name = 'Maricha'; units = 196; cell = (330, 380); pivot = (205, 366); SKIN = [(52, 22, 12), (120, 64, 22), (190, 122, 44), (236, 178, 84), (255, 236, 170)]; CLOTH = [(8, 34, 30), (12, 80, 62), (34, 136, 96), (110, 196, 134), (214, 244, 190)]
    frames = {'Idle': 12, 'Attack': 14, 'Hit': 5, 'Defeat': 11}
    def __init__(self):
        super().__init__(); self.head = bp.placed(bp.deer(self.SKIN), 1.06, (1010, 380)); m = self.l['mace']; rng = np.random.default_rng(4); raw = {n: L.c for n, L in be.Guard().l.items()}
        for n in ('body', 'plate', 'near_arm', 'near_leg', 'far_leg'):
            L = self.l[n]; p = L.p; spot = np.zeros(len(p), bool); g = np.stack(np.meshgrid(np.arange(850, 1260, 58), np.arange(440, 1400, 58)), -1).reshape(-1, 2) + rng.uniform(-14, 14, (8 * 17, 2))
            for q in g: spot |= ((p - q) ** 2).sum(1) < 130
            spot &= ((p[:, 1] < 790) | (n != 'body')) & (np.abs(L.c - ramp(lum(raw[n]) * 1.02, self.SKIN)).sum(1) < 1); L.c = np.where(spot[:, None], L.c * .35 + np.array([255, 246, 214]) * .65 * np.clip(lum(L.c) * 1.5, .3, 1)[:, None], L.c)
        k = (m.p[:, 1] < 812) & (np.abs(m.p[:, 0] - 795) < 130) & (m.p[:, 1] > 575); m.p, m.c, m.a = m.p[k], m.c[k], m.a[k]; P = Paint(690, 240, 210, 640)
        P.fill(P.mask([(795, 262), (826, 340), (838, 430), (828, 540), (764, 540), (752, 430), (766, 340)]), STEEL, depth=34, line=6, base=.5, round_=2); P.fill(P.mask([(792, 290), (798, 290), (800, 530), (790, 530)], False), STEEL, line=0, base=.95); P.fill(P.mask([(730, 540), (860, 540), (868, 566), (850, 584), (740, 584), (722, 566)]), GOLD, depth=20, line=6, base=.5); P.fill(P.mask([(766, 800), (824, 800), (830, 846), (796, 866), (762, 846)]), GOLD, depth=20, line=6, base=.5)
        q = P.layer(); m.p, m.c, m.a = np.concatenate([q.p, m.p]), np.concatenate([q.c, m.c]), np.concatenate([q.a, m.a])

class Yali(quads.Yali, be.Enemy):
    """The lion of the temple pillars, come down to hunt."""
    name = 'Yali'; units = 172; tall = 800; foot = (520, 800); cell = (330, 285); pivot = (165, 251); lift = 1.12; colours = 56; frames = {'Idle': 12, 'Move': 10, 'Attack': 14, 'Hit': 5, 'Defeat': 10}
    def __init__(self): super().__init__(); self.beast()
    def idle(self, i, n): t = TAU * i / n; return self.quad(t, y=6 * np.sin(t), nod=3 * np.sin(t - .8), tail=14 * np.sin(t))
    def move(self, i, n):           # a bound: he gathers himself and stretches
        t = TAU * i / n; s, c = np.sin(t), np.cos(t); p = lambda a, reach: (reach * np.sin(t + a), -70 * max(0, np.cos(t + a)), 24 * np.cos(t + a)); return self.quad(t, y=-34 + 26 * c, pitch=7 * s, nod=-6 * s, tail=60 * s, feet=(p(.4, -150), p(3.4, -150), p(0, -150), p(3., -150)))
    def attack(self, i, n):
        k = lambda *p: keys(i, *p); z = (0, 0, 0); return self.quad(i * .5, x=k((0, 0), (5, 50), (7, -70), (10, -60), (13, 0)), y=k((0, 0), (5, 70), (7, -30), (13, 0)), pitch=k((0, 0), (5, -9), (7, 13), (10, 9), (13, 0)), nod=k((0, 0), (5, 12), (7, -14), (13, 0)), tail=k((0, 0), (5, 70), (7, -60), (13, 0)),
                         feet=(k((0, z), (5, (-20, 0, 0)), (7, (-150, -170, 30)), (10, (-100, -60, 10)), (13, z)), z, k((0, z), (5, (-30, 0, 0)), (7, (-170, -230, 40)), (10, (-120, -60, 10)), (13, z)), z))
    def hit(self, i, n): k = [.9, 1, .75, .4, .12][i]; return self.flash(self.quad(i, x=30 * k, pitch=8 * k, nod=16 * k, tail=-40 * k), [.6, .3, .08, 0, 0][i])
    def defeat(self, i, n):
        t = .94 * (i + 1) / n; out = []
        for p, c, a in self.quad(t * 4, y=60 * ease(t * 2), nod=-20 * ease(t * 3), pitch=-6 * t): q, tt = shatter(p, t ** .8, 5, 74, fall=760, spread=.25, wind=(20, 0), floor=795, spin=70); out.append((q, c * (1 - .3 * tt[:, None]), a * (p[:, 1].astype(int) * 13 % 17 / 17 > max(0, t - .75) * 3.4)))
        return out

BREAST = [(110, 60, 20), (200, 130, 40), (246, 200, 90), (255, 240, 180)]
class Gandabherunda(be.Enemy):
    """The bird with two heads, strong enough to carry off elephants."""
    name = 'Gandabherunda'; units = 150; tall = 760; foot = (440, 780); cell = (360, 320); pivot = (150, 230); lift = 1.12; colours = 56; frames = {'Idle': 10, 'Attack': 14, 'Hit': 5, 'Defeat': 10}
    BODY = [(48, 8, 22), (122, 22, 34), (196, 52, 40), (240, 118, 62), (255, 206, 130)]; QUILL = [(10, 20, 48), (20, 60, 104), (36, 116, 150), (110, 192, 196), (222, 246, 224)]; TRIM = [(16, 48, 32), (28, 108, 62), (90, 168, 76), (196, 220, 116)]
    def __init__(self):
        super().__init__(); self.wing = bp.feathered(self.QUILL, (self.TRIM, self.BODY), 470); self.head = bp.eagle(self.BODY, GOLD); P = Paint(-90, -30, 330, 470)
        for i, a in enumerate((96, 84, 72, 60, 48, 78, 66)): v = np.array([np.cos(np.radians(a)), np.sin(np.radians(a))]) * (400 - 30 * abs(i - 2) if i < 5 else 250); bp.plume(P, (0, 0), tuple(v), 52, self.QUILL if i < 5 else self.TRIM, .46)
        self.tail = bp.fine(P.layer()); self.claw = bp.paw(GOLD, [(14, 10, 18), (70, 60, 70), (150, 140, 140)], .62)
    def pose(self, t=0., flap=None, lean=0., x=0., y=0., necks=(0, 0), claws=0., spread=1.):
        f = np.sin(t) if flap is None else flap; y = y - 18 * np.cos(t) * (flap is None); m = about(lean, (400, 420), (400 + x, 420 + y)); at = lambda a, b: m(np.array([[a, b]], float))[0]; w = self.wing; out = []
        def beat(turn, at_, k): a = about(lean + turn + 40 * f, (0, 0)); return a(w.p * (spread, .82 + .18 * f)) + at_, w.c * k, w.a
        tl = self.tail; out.append((about(lean + 6 * np.sin(t - 1), (0, 0))(tl.p) + at(470, 480), tl.c, tl.a)); out.append(beat(-20, at(430, 360), .6))
        for dx, k in ((-10, .7), (40, 1.)): foot = at(370 + dx - 30 * claws, 640 - 40 * claws + abs(dx) * .3); out.append(tube([(*at(420 + dx, 500), 44), (*at(410 + dx, 570), 28), (*foot, 15)], self.BODY if k == 1 else [tuple(np.array(c) * .7) for c in self.BODY], 20, side=0, step=1.7)); q = self.claw; out.append((about(lean - 24 - 40 * claws, (0, 0))(q.p) + foot, q.c * k, q.a))
        def neck(root, way, bend, k):
            r = at(*root); e = at(root[0] + way * 112 - bend * .3 * way, root[1] - 210 + bend); mid = at(root[0] + way * 34, root[1] - 120 + bend * .4); C = self.BODY if k == 1 else [tuple(np.array(c) * k) for c in self.BODY]; h = self.head; turn = about(lean - way * bend * .12, (0, 0))
            return [tube([(*r, 58), (*mid, 50), (*e, 42)], C, 17, side=-way, belly=BREAST, step=1.7), (turn(h.p * (-way, 1)) * .92 + e + (way * 6, -20), h.c * k, h.a * .85)]
        out += neck((470, 360), 1, 10 + necks[0] + 10 * np.sin(t - 1), .86) + neck((400, 350), -1, necks[1] + 10 * np.sin(t), 1); out.append(tube([(*at(540, 560), 14), (*at(516, 526), 58), (*at(465, 450), 106), (*at(415, 372), 104), (*at(400, 318), 74), (*at(398, 286), 16)], self.BODY, 18, side=1, belly=BREAST, step=1.7))
        out.append(tube([(*at(322, 372), 8), (*at(388, 402), 13), (*at(470, 336), 8)], GOLD, 14, side=0, step=1.5, ink=.8)); out.append(beat(26, at(480, 410), 1.)); return out
    def idle(self, i, n): t = TAU * i / n; return self.pose(t, lean=3 * np.sin(t))
    def attack(self, i, n):         # folds its wings back and drops, claws first
        k = lambda *p: keys(i, *p); return self.pose(i * .6, flap=k((0, 0), (5, -1.1), (7, 1.1), (10, .9), (13, 0)), lean=k((0, 0), (5, 14), (7, -30), (10, -26), (13, 0)), y=k((0, 0), (5, -30), (7, 20), (13, 0)), necks=(k((0, 0), (5, -30), (7, 40), (13, 0)), k((0, 0), (5, -20), (7, 50), (13, 0))), claws=k((0, 0), (5, .3), (7, 1.4), (10, 1.2), (13, 0)))
    def hit(self, i, n): k = [.9, 1, .75, .4, .12][i]; return self.flash(self.pose(i, flap=-.6 * k, lean=16 * k, x=30 * k, necks=(-30 * k, -40 * k)), [.6, .3, .08, 0, 0][i])
    def defeat(self, i, n):
        t = .94 * (i + 1) / n; out = []
        for p, c, a in self.pose(t * 5, flap=-ease(t * 2), lean=20 * t, necks=(60 * t, 80 * t)): q, tt = shatter(p, t ** .8, 5, 46, fall=420, spread=.4, wind=(40, -60), spin=170, floor=776); out.append((q, c, a * (p[:, 0].astype(int) * 7 % 11 / 11 > max(0, t - .7) * 3)))
        return out

ALL = {c.name: c for c in (JalaPishacha, Naga, Gandabherunda, Nagini, Mahisha, Churel, Bhuta, Yali, Kuttichathan, Nishachara, Maricha, Raktabija, Raktabindu)}

if __name__ == '__main__': sys.argv[1:] = sys.argv[1:] or list(ALL); be.ALL = {**be.ALL, **ALL}; be.main()
