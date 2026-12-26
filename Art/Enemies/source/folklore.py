"""Characters of Indian folklore for levels 11 to 50, rebuilt from the four enemies' own drawings.

Run: python3 folklore.py [Kuttichathan Raktabija Churel Naga]
"""
import os
import sys
import numpy as np
from scipy import ndimage as nd
import scales as sc
from scales import ramp, tube, cobra, Paint, is_gold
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

class Kuttichathan(be.Imp):
    """The little fire-throwing spirit of Kerala's stories: night-blue skin, lines of white ash, a red cloth."""
    name = 'Kuttichathan'
    SKIN = [(9, 9, 22), (24, 28, 58), (46, 56, 104), (82, 102, 156), (148, 172, 210)]; CLOTH = [(26, 4, 12), (84, 10, 20), (152, 24, 30), (196, 40, 36), (232, 92, 60)]; ASH = [(120, 128, 160), (214, 214, 220), (255, 252, 240)]
    def __init__(self):
        super().__init__()
        for n, L in self.l.items():
            c, p = L.c, L.p; l = c.mean(1) / 150; ratio = c[:, 0] / np.maximum(c[:, 1], 1); hot = (c[:, 0] > 205) & (c[:, 1] > 118) & (ratio > 1.2); near = lambda x, y, r: np.hypot(p[:, 0] - x, p[:, 1] - y) < r
            new = ramp(l * .95, self.SKIN); new[hot] = ramp(np.clip((c[hot, 1] - 118) / 110, 0, 1), self.ASH)
            if n == 'body':
                cloth = (p[:, 1] > 985 + (p[:, 0] < 400) * 40) & (ratio < 1.62) & ~hot; new[cloth] = ramp(l[cloth] * 1.1, self.CLOTH); belt = cloth & (p[:, 1] < 1062) & (l > .3); new[belt] = ramp(l[belt] * 1.15, GOLD)
                keep = near(207, 838, 24) & (c[:, 0] > 150) | near(196, 905, 46) & (c.min(1) > 88) & (c[:, 0] < 252) & (ratio < 1.4); new[keep] = c[keep]
            else:
                ring = (ratio < 1.62) & (near(187, 1040, 36) if n == 'far_arm' else near(275, 1165, 44) if n == 'near_arm' else near(508, 1322, 40)); new[ring] = ramp(l[ring] * 1.2, GOLD)
            L.c = new
        rim(self.l.values(), 5)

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
    name = 'Naga'; units = 205; cell = (380, 380); pivot = (200, 350)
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

ALL = {c.name: c for c in (Kuttichathan, Raktabija, Raktabindu, Churel, Naga)}

if __name__ == '__main__': sys.argv[1:] = sys.argv[1:] or list(ALL); be.ALL = {**be.ALL, **ALL}; be.main()
