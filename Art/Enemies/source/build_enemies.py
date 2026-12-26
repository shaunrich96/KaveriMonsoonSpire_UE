"""Animates the enemies and packs their sprite sheets.

Each enemy starts as one large drawing. It is cut into a few layers (an arm, a leg, the body), the layers are bent at
soft joints, and every frame is then reduced to Kaveri's pixel size, limited to one palette and given a dark outline.
All enemies face left. Needs numpy, scipy and Pillow. Run: python3 build_enemies.py [Imp Guard Spirit Cultist]
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
SPRITE_SCALE = .6                       # as Kaveri's: one sprite pixel is 0.6 Unreal units
ENLARGE = 1.5                           # and as hers, sprites are drawn small and enlarged
INK = (24, 16, 26)
FPS = {'Idle': 10, 'Move': 20, 'Attack': 20, 'Hit': 16, 'Defeat': 20}
LOOPS = ('Idle', 'Move')
RELEASE = 7                             # the attack frame on which the shot leaves: 0.35 s in, as in EnemyAI.h
TAU = 2 * np.pi

# ---------------------------------------------------------------- small helpers

def ease(x): x = np.clip(x, 0, 1); return x * x * (3 - 2 * x)
def keys(i, *points):
    """The value at frame i, eased between (frame, value) points. Values may be tuples."""
    f = [p[0] for p in points]; v = np.array([p[1] for p in points], float)
    if i <= f[0]: return v[0]
    for a, b, p, q in zip(f, f[1:], v, v[1:]):
        if i <= b: return p + (q - p) * ease((i - a) / (b - a))
    return v[-1]
def rot(deg): a = np.radians(deg); return np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
def about(deg, pivot, to=None):
    """Turns by deg around pivot (clockwise on screen), and moves pivot to `to`."""
    m, p = rot(deg), np.array(pivot, float); q = p if to is None else np.array(to, float)
    return lambda x: (x - p) @ m.T + q
def angle(v): return np.degrees(np.arctan2(v[1], v[0]))
def inside(shape, poly):
    im = Image.new('L', (shape[1], shape[0]), 0); ImageDraw.Draw(im).polygon([tuple(p) for p in poly], fill=1)
    return np.asarray(im) > 0

class Layer:
    """Pixels of the drawing that move together, as points with colours."""
    def __init__(self, rgb, alpha):
        ys, xs = np.where(alpha > .02)
        self.p = np.stack([xs, ys], 1).astype(np.float64); self.c = rgb[ys, xs].astype(np.float64); self.a = alpha[ys, xs].astype(np.float64)

def cutout(rgb, bg, soft):
    """How much of each pixel is figure and not paper, and its colour without the paper."""
    d = np.abs(rgb - bg).max(2); lb, _ = nd.label(d < 14); size = np.bincount(lb.ravel()); keep = size > 150; keep[0] = False
    out = keep[lb]; near = nd.distance_transform_edt(~out) < (14 if soft else 4)
    a = np.where(out, 0, np.where(near, np.clip((d - 10) / (70 if soft else 45), 0, 1), 1))
    if soft: low = np.arange(len(a))[:, None] >= 820; a = np.where(low & ~near, np.clip((d - 8) / 60, 0, 1), a)
    else:
        l2, _ = nd.label(a > .3); s2 = np.bincount(l2.ravel()); s2[0] = 0
        a = a * nd.binary_dilation(s2[l2] > 300, iterations=3)
    return np.clip((rgb - bg * (1 - a[..., None])) / np.maximum(a[..., None], .15), 0, 255), a

def split(rgb, a, parts):
    """Cuts parts out in order. parts: name -> (outline, hidden), where `hidden` is where the part goes on behind
    whatever covers it; that is painted with its nearest colour. Returns the layers and what is left as (rgb, alpha)."""
    left = a.copy(); layers = {}
    for name, (poly, hidden) in parts.items():
        m = inside(a.shape, poly) & (left > 0); al = np.where(m, a, 0); left = np.where(m, 0, left); col = rgb
        if hidden is not None: col, al = patch(rgb, al, hidden)
        layers[name] = Layer(col, al)
    lb, _ = nd.label(left > 0); size = np.bincount(lb.ravel()); size[0] = 0     # crumbs left along the cuts
    return layers, np.where(size[lb] > 2500, left, 0)
def patch(rgb, a, poly, shade=1.):
    h = inside(a.shape, poly) & (a < .9)
    clean = nd.binary_erosion(a > .9, iterations=5) & (nd.uniform_filter(rgb.mean(2), 5) > 62)           # not from an outline
    ix = nd.distance_transform_edt(~clean, return_distances=False, return_indices=True)
    blur = nd.gaussian_filter(rgb[ix[0], ix[1]], (5, 5, 0)) * shade
    return np.where(h[..., None], blur, rgb), np.where(h, 1, a)

def limb(p, joints, moves, base, r):
    """Moves points along a limb. joints: rest positions from the root; moves: one function for each bone; base: how the
    body moves at the root. Near each joint the two sides blend over 2 r pixels, so nothing looks hinged."""
    j = [np.array(q, float) for q in joints]; q = base(p)
    for i, mv in enumerate(moves):
        d1 = j[i + 1] - j[i]; d1 /= np.linalg.norm(d1); d = d1
        if i: d0 = j[i] - j[i - 1]; d = d0 / np.linalg.norm(d0) + d1; d /= np.linalg.norm(d)
        w = ease(((p - j[i]) @ d + r) / (2 * r))[:, None]; q = q * (1 - w) + mv(p) * w
    return q

def reach(joints, root, goal, bend):
    """Two bones from root to goal. Returns their two moves and where the middle joint goes. bend: +1 or -1."""
    a, b, c = [np.array(q, float) for q in joints]; root, goal = np.array(root, float), np.array(goal, float)
    l1, l2 = np.linalg.norm(b - a), np.linalg.norm(c - b); v = goal - root; d = np.linalg.norm(v)
    far = min(max(d, abs(l1 - l2) + 2), (l1 + l2) * .998); goal = root + v / max(d, 1e-6) * far
    t = np.degrees(np.arccos(np.clip((l1 ** 2 + far ** 2 - l2 ** 2) / (2 * l1 * far), -1, 1)))
    mid = root + rot(angle(v) + bend * t) @ np.array([l1, 0.])
    return [about(angle(mid - root) - angle(b - a), a, root), about(angle(goal - mid) - angle(c - b), b, mid)], goal
def bend_of(joints):
    a, b, c = [np.array(q, float) for q in joints]; u, v = c - a, b - a; return 1 if u[0] * v[1] - u[1] * v[0] > 0 else -1

def step(phase, stride, lift):
    """A foot's offset in a walk to the left: half the time it goes back with the ground, half it swings forward."""
    phase %= 1
    if phase < .5: return np.array([stride * (4 * phase - 1), 0.])
    t = (phase - .5) * 2; return np.array([stride * (1 - 2 * ease(t)), -lift * np.sin(np.pi * t)])

def leg(layer, joints, sole, off, base, r, tilt=0.):
    """A leg whose foot is put at its rest place plus off. sole: a point under the ankle; the foot stays level."""
    ankle = np.array(joints[2], float); mv, goal = reach(joints, base(np.array([joints[0]], float))[0], ankle + off, bend_of(joints))
    return limb(layer.p, list(joints) + [sole], mv + [about(tilt, ankle, goal)], base, r)

def shatter(p, t, seed, cell, fall=0., wind=(0, 0), spread=0., floor=None, spin=0.):
    """Breaks points into lumps that fly apart. t from 0 to 1."""
    rng = np.random.default_rng(seed); g = np.floor(p / cell + .35 * np.sin(p[:, ::-1] / cell * 2.1)).astype(int)
    g -= g.min(0); k = g[:, 0] * 997 + g[:, 1]; _, k = np.unique(k, return_inverse=True); n = k.max() + 1
    centre = np.stack([np.bincount(k, p[:, i]) / np.bincount(k) for i in (0, 1)], 1); mid = p.mean(0)
    late = rng.uniform(0, .3, n); tt = np.clip((t - late) / .7, 0, 1)
    v = (centre - mid) * spread + rng.normal(0, 1, (n, 2)) * (abs(fall) + np.hypot(*wind)) * .16
    move = v * tt[:, None] + np.array(wind) * tt[:, None] + np.stack([0 * tt, fall * tt ** 2], 1)
    if floor is not None: move[:, 1] = np.minimum(move[:, 1], np.maximum(floor - centre[:, 1] - rng.uniform(0, cell * .5, n), 0))
    a = np.radians(rng.uniform(-spin, spin, n) * tt)[k]; d = p - centre[k]
    return centre[k] + move[k] + np.stack([d[:, 0] * np.cos(a) - d[:, 1] * np.sin(a), d[:, 0] * np.sin(a) + d[:, 1] * np.cos(a)], 1), tt[k]

# ---------------------------------------------------------------- drawing a frame

class Enemy:
    soft = False; lift = 1.2; colours = 44
    def __init__(self): self.px = self.tall / (self.units / SPRITE_SCALE / ENLARGE)     # drawing pixels for one sprite pixel
    def draw(self, layers):
        """layers: (points, colours, alpha), back to front. Averages the drawing into small pixels."""
        w, h = self.cell; rgb = np.zeros((h, w, 3)); al = np.zeros((h, w))
        for p, c, a in layers:
            x = (p[:, 0] - self.foot[0]) / self.px + self.pivot[0]; y = (p[:, 1] - self.foot[1]) / self.px + self.pivot[1]
            xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); ok = (xi >= 0) & (xi < w) & (yi >= 0) & (yi < h) & (a > 0)
            self.lost = max(self.lost, int((~ok & (a > .3)).sum()))
            k = yi[ok] * w + xi[ok]; a, c = a[ok], c[ok]
            s = np.bincount(k, a, w * h).reshape(h, w); q = np.stack([np.bincount(k, a * c[:, i], w * h) for i in range(3)], 1).reshape(h, w, 3)
            cover = np.clip(s / self.px ** 2 * 1.12, 0, 1)[..., None]
            rgb = q / np.maximum(s, 1e-6)[..., None] * cover + rgb * (1 - cover); al = cover[..., 0] + al * (1 - cover[..., 0])
        return rgb, al
    def finish(self, frames):
        """Colour, crispness, one palette for every frame, and the outline."""
        done = []
        for rgb, al in frames:
            col = np.clip(rgb / np.maximum(al, .02)[..., None], 0, 255); g = col.mean(2, keepdims=True)
            col = 255 * (np.clip(g + (col - g) * 1.35, 0, 255) / 255) ** (1 / self.lift)
            if not self.soft: ix = nd.distance_transform_edt(al < .9, return_distances=False, return_indices=True); col = col[ix[0], ix[1]]
            done.append(np.clip(col + (col - nd.gaussian_filter(col, (1.2, 1.2, 0))) * .7, 0, 255))
        al = np.stack([a for _, a in frames]); al = np.round(al * 4) / 4 if self.soft else (al > .5).astype(float)
        seen = np.concatenate([c[a > 0] for c, a in zip(done, al)])[None].astype(np.uint8)
        pal = Image.fromarray(seen[:, ::max(1, seen.shape[1] // 400000)]).quantize(self.colours, dither=0); out = []
        for c, a in zip(done, al):
            q = np.asarray(Image.fromarray(c.astype(np.uint8)).quantize(palette=pal, dither=0).convert('RGB'))
            o = np.dstack([q, (a * 255).astype(np.uint8)]); o[a == 0] = 0
            if not self.soft: m = a > 0; o[nd.binary_dilation(m) & ~m] = INK + (255,)
            im = Image.fromarray(o); out.append(im.resize((round(im.width * ENLARGE), round(im.height * ENLARGE)), Image.NEAREST))
        return out
    def build(self):
        self.lost = 0; order = [(a, i) for a in self.frames for i in range(self.frames[a])]
        ims = self.finish([self.draw(getattr(self, a.lower())(i, self.frames[a])) for a, i in order])
        if self.lost: print(self.name, 'warning: up to %d drawing pixels fall outside the cell' % self.lost)
        return order, ims
    def flash(self, layers, k): return [(p, c + (255 - c) * k, a) for p, c, a in layers]

sheet = np.asarray(Image.open(os.path.join(HERE, 'concept_sheet.png')).convert('RGB')).astype(np.float32)
PAPER = np.median(sheet[:40].reshape(-1, 3), 0)

# ---------------------------------------------------------------- the four enemies

class Imp(Enemy):
    name = 'Imp'; units = 105; tall = 715; foot = (400, 1412); cell = (190, 160); pivot = (105, 150); lift = 1.2
    frames = {'Idle': 12, 'Move': 10, 'Attack': 14, 'Hit': 5, 'Defeat': 9}
    FAR_ARM = ((292, 925), (280, 1040), (165, 1030)); NEAR_ARM = ((345, 875), (345, 1045), (275, 1160))
    FAR_LEG = ((372, 1100), (315, 1205), (390, 1330)); NEAR_LEG = ((465, 1105), (425, 1205), (510, 1330))
    def __init__(self):
        super().__init__(); rgb, a = cutout(sheet[:, :580], PAPER, False)
        y, x = np.mgrid[:1530, :580]; hot = (rgb[..., 0] > 175) & (rgb[..., 1] > 60)
        fire = inside(a.shape, [(30, 830), (140, 840), (142, 920), (150, 1000), (60, 1000)]) & (hot | (y < 955)) & (a > 0)
        self.fire = Layer(rgb, np.where(fire, a, 0)); a = np.where(fire, 0, a)
        self.l, left = split(rgb, a, {
            'near_arm': ([(300, 850), (335, 838), (372, 845), (385, 880), (366, 940), (358, 1010), (356, 1065), (318, 1140), (298, 1200), (312, 1270), (292, 1325), (205, 1335), (185, 1260), (212, 1150), (262, 1085), (296, 1020), (290, 900)], None),
            'far_arm': ([(20, 940), (140, 960), (170, 985), (238, 1000), (243, 950), (256, 905), (290, 915), (305, 960), (312, 1010), (296, 1075), (20, 1075)], [(256, 900), (330, 890), (335, 1000), (300, 1060), (250, 1040)]),
            'near_leg': ([(402, 1160), (440, 1106), (480, 1110), (496, 1140), (478, 1200), (515, 1285), (545, 1310), (575, 1400), (565, 1435), (378, 1435), (398, 1388), (478, 1345), (440, 1270), (398, 1215)], [(410, 1190), (430, 1090), (500, 1090), (500, 1150), (470, 1210)]),
            'far_leg': ([(335, 1098), (356, 1108), (375, 1160), (384, 1185), (362, 1205), (386, 1240), (392, 1290), (420, 1330), (440, 1400), (255, 1405), (250, 1370), (338, 1330), (285, 1230), (285, 1180)], [(330, 1110), (400, 1070), (430, 1120), (385, 1200), (350, 1180)])})
        rgb, left = patch(rgb, left, [(305, 850), (390, 850), (395, 1010), (372, 1010), (330, 985), (306, 930)], .8)
        self.l['body'] = Layer(rgb, left)
    def pose(self, lean=0., nod=0., drop=0., far=(0, 0), near=(0, 0), feet=((0, 0), (0, 0)), fire=1., t=0., push=0., hand=0.):
        hips = np.array([470, 1060.]); turn, head = about(lean, hips, hips + (push, drop)), about(nod, (320, 850))
        def base(p):
            h = ease((345 - p[:, 0] + (900 - p[:, 1]) * .35) / 70)[:, None] * (p[:, 1] < 960)[:, None]
            w = ease((1110 - p[:, 1]) / 120)[:, None]; q = p * (1 - h) + head(p) * h
            return turn(q) * w + (p + (push, drop)) * (1 - w)
        def arm(name, joints, turns, r):
            j = [np.array(q, float) for q in joints]; root = base(j[0][None])[0]; m1 = about(lean + turns[0], j[0], root)
            elbow = m1(j[1][None])[0]; m2 = about(lean + turns[0] + turns[1], j[1], elbow)
            return limb(self.l[name].p, j, [m1, m2], base, r), m2
        L = self.l; out = []; fp, grip = arm('far_arm', self.FAR_ARM, far, 26)
        out.append((fp, L['far_arm'].c * .92, L['far_arm'].a))
        if fire > .03:
            p = self.fire.p; up = np.clip((990 - p[:, 1]) / 140, 0, 1.2); q = np.stack([100 + (p[:, 0] - 100) * fire + 16 * up * np.sin(p[:, 1] / 26 + t), 985 + (p[:, 1] - 985) * fire * (1 + .12 * np.sin(t * 2 + 1))], 1)
            out.append((grip(np.array([[100, 985.]]))[0] + (q - (100, 985)), self.fire.c, self.fire.a * max(1, fire) ** 2.4))
        out.append((leg(L['far_leg'], self.FAR_LEG, (330, 1390), np.array(feet[0], float), base, 24), L['far_leg'].c * .88, L['far_leg'].a))
        q = base(L['body'].p); rag = np.clip((L['body'].p[:, 1] - 1110) / 200, 0, 1); q[:, 0] += rag * 9 * np.sin(t + L['body'].p[:, 1] / 60)
        out.append((q, L['body'].c, L['body'].a))
        out.append((leg(L['near_leg'], self.NEAR_LEG, (470, 1410), np.array(feet[1], float), base, 24), L['near_leg'].c, L['near_leg'].a))
        np_, _ = arm('near_arm', self.NEAR_ARM, near, 26); out.append((np_, L['near_arm'].c, L['near_arm'].a))
        return out
    def idle(self, i, n):
        t = TAU * i / n; return self.pose(lean=1.2 * np.sin(t), nod=2.5 * np.sin(t - .7), drop=5 * np.sin(t), far=(2 * np.sin(t - .5), 3 * np.sin(t - 1)), near=(3 * np.sin(t - .6), 4 * np.sin(t - 1.2)), t=t)
    def move(self, i, n):
        f = i / n; t = TAU * f
        return self.pose(lean=-5 + 1.5 * np.sin(2 * t), nod=3 * np.sin(2 * t + 1), drop=9 * np.cos(2 * t) + 6, far=(5 * np.sin(t), 4 * np.sin(2 * t)), near=(-20 * np.sin(t + .3), -10 - 9 * np.sin(t - .4)),
                         feet=(step(f + .5, 100, 62) + (55, 0), step(f, 100, 62) + (-45, 0)), t=t)
    def attack(self, i, n):
        k = lambda *p: keys(i, *p)
        return self.pose(lean=k((0, 0), (5, 9), (7, -10), (9, -9), (13, 0)), nod=k((0, 0), (5, 7), (7, -8), (13, 0)), drop=k((0, 0), (5, 14), (7, 0), (13, 0)), push=k((0, 0), (5, 16), (7, -30), (9, -28), (13, 0)),
                         far=(k((0, 0), (5, -30), (7, 40), (9, 35), (13, 0)), k((0, 0), (5, -4), (7, -28), (9, -20), (13, 0))), near=(k((0, 0), (5, 12), (7, -26), (13, 0)), k((0, 0), (5, 20), (7, -14), (13, 0))),
                         fire=k((0, 1), (5, 1.5), (6, 1.6), (7, .15), (9, .15), (13, 1)), t=i * 1.9)
    def hit(self, i, n):
        k = [.9, 1, .75, .4, .12][i]; return self.flash(self.pose(lean=15 * k, nod=16 * k, push=26 * k, drop=8 * k, far=(-22 * k, 18 * k), near=(-30 * k, -26 * k), fire=1 - .5 * k, t=i * 2.), [.75, .35, .1, 0, 0][i])
    def defeat(self, i, n):
        t = .94 * (i + 1) / n; out = []
        for p, c, a in self.pose(lean=16 * ease(t * 3), nod=18 * ease(t * 3), push=26, drop=20 * t, near=(-30, -26), fire=max(0, 1 - 4 * t)):
            q, tt = shatter(p, t ** .8, 3, 58, fall=620, spread=.45, wind=(40, -60), floor=1405, spin=130)
            glow = np.array([255, 150, 40.]) * (1 - t); out.append((q, c * (1 - .45 * tt[:, None]) + glow * .5 * ((tt > 0) & (tt < .5))[:, None], a * (tt < .98) * (p[:, 0] * 7 % 11 / 11 > max(0, t - .7) * 3)))
        return out

class Guard(Enemy):
    name = 'Guard'; units = 198; tall = 1375; foot = (1010, 1422); cell = (330, 340); pivot = (205, 328); lift = 1.35
    frames = {'Idle': 12, 'Move': 14, 'Attack': 14, 'Hit': 5, 'Defeat': 11}
    ARM = ((1095, 470), (1095, 625), (850, 725)); FAR_LEG = ((965, 850), (965, 1110), (990, 1320)); NEAR_LEG = ((1080, 850), (1050, 1100), (1130, 1330)); GRIP = (790, 690)
    def __init__(self):
        super().__init__(); rgb, a = cutout(sheet[:, :1290], PAPER, False); a[:, :620] = 0
        self.l, left = split(rgb, a, {
            'plate': ([(985, 482), (992, 420), (1050, 335), (1130, 338), (1218, 420), (1218, 530), (1196, 528), (1150, 504), (1010, 480)], None),
            'mace': ([(660, 1150), (760, 1120), (750, 800), (715, 740), (718, 570), (775, 555), (815, 572), (832, 600), (832, 640), (820, 678), (880, 690), (885, 760), (825, 800), (830, 1130), (900, 1170), (930, 1285), (915, 1350), (895, 1400), (850, 1440), (640, 1440), (640, 1170)], None),
            'near_arm': ([(870, 690), (885, 650), (945, 598), (985, 580), (978, 500), (1010, 478), (1150, 505), (1160, 540), (1138, 622), (1110, 650), (1060, 690), (1000, 720), (960, 748), (890, 775), (870, 750)], [(1000, 440), (1150, 440), (1150, 520), (1000, 500)]),
            'far_arm': ([(812, 560), (825, 500), (890, 480), (885, 560), (892, 640), (870, 690), (825, 690)], [(830, 480), (900, 420), (930, 480), (900, 620), (850, 600)]),
            'near_leg': ([(985, 1000), (1012, 1003), (1080, 1062), (1118, 1092), (1170, 1138), (1190, 1210), (1196, 1420), (950, 1435), (950, 1372), (1062, 1335), (1076, 1250), (1038, 1130), (1000, 1060)], [(990, 1040), (1000, 860), (1160, 860), (1175, 1140), (1060, 1120)]),
            'far_leg': ([(925, 1235), (985, 1180), (990, 1138), (1010, 1130), (1040, 1140), (1062, 1250), (1058, 1332), (1010, 1345), (965, 1392), (900, 1396), (905, 1335), (940, 1290)], [(930, 1240), (900, 860), (1040, 860), (1045, 1160), (990, 1200)])})
        left[inside(a.shape, [(820, 735), (893, 735), (893, 835), (820, 835)])] = 0      # a loose end of the belt
        toes = patch(rgb, np.where(inside(a.shape, [(940, 1330), (965, 1330), (965, 1392), (940, 1392)]), a, 0), [(875, 1368), (900, 1345), (950, 1335), (950, 1392), (880, 1392)]); m = toes[1] > 0
        f = self.l['far_leg']; ys, xs = np.where(m); f.p = np.concatenate([f.p, np.stack([xs, ys], 1)]); f.c = np.concatenate([f.c, toes[0][ys, xs]]); f.a = np.concatenate([f.a, toes[1][ys, xs]])
        rgb, left = patch(rgb, left, [(900, 560), (985, 470), (1160, 470), (1190, 560), (1180, 690), (1000, 735), (905, 760)], .82)
        self.l['body'] = Layer(rgb, left); dark = inside(a.shape, [(985, 990), (1010, 990), (1180, 1140), (1245, 1250), (1185, 1238), (1150, 1180), (985, 1150)])
        self.l['inner'] = Layer(np.full_like(rgb, 1) * np.array([26, 14, 20.]), dark * 1.)
    def pose(self, lean=0., nod=0., drop=0., push=0., mace=(0, 0, 0), feet=((0, 0), (0, 0)), t=0., sway=0., tilt=(0, 0)):
        hips = np.array([1070, 780.]); turn, head = about(lean, hips, hips + (push, drop)), about(nod, (985, 370))
        def base(p):
            h = ease((372 - p[:, 1] + (p[:, 0] < 1000) * 10) / 50)[:, None]; w = ease((850 - p[:, 1]) / 140)[:, None]; q = p * (1 - h) + head(p) * h
            return turn(q) * w + (p + (push, drop)) * (1 - w)
        L = self.l; hold = about(mace[2], self.GRIP, turn(np.array([self.GRIP], float))[0] + mace[:2]); wrist = np.array(self.ARM[2], float)
        out = []; q = L['inner'].p + (push, drop); out.append((q, L['inner'].c, L['inner'].a))
        for n, j, sole, f, k, tl in (('far_leg', self.FAR_LEG, (960, 1390), feet[0], .85, tilt[0]), ('near_leg', self.NEAR_LEG, (1100, 1410), feet[1], 1, tilt[1])):
            out.append((leg(L[n], j, sole, np.array(f, float), base, 36, tl), L[n].c * k, L[n].a))
        p = L['far_arm'].p; w = ease((p[:, 1] - 500 + (880 - p[:, 0]) * .6) / 130)[:, None]; out.append((base(p) * (1 - w) + hold(p) * w, L['far_arm'].c * .92, L['far_arm'].a))
        p = L['body'].p; q = base(p); cloth = np.clip((p[:, 1] - 860) / 400, 0, 1); q[:, 0] += cloth * (sway + 12 * np.sin(t + p[:, 1] / 110)); out.append((q, L['body'].c, L['body'].a))
        mv, goal = reach(self.ARM, base(np.array([self.ARM[0]], float))[0], hold(wrist[None])[0], bend_of(self.ARM))
        out.append((hold(L['mace'].p), L['mace'].c, L['mace'].a)); out.append((limb(L['near_arm'].p, self.ARM, mv, base, 40), L['near_arm'].c, L['near_arm'].a)); out.append((base(L['plate'].p), L['plate'].c, L['plate'].a))
        return out
    def idle(self, i, n):
        t = TAU * i / n; return self.pose(lean=.5 * np.sin(t), nod=1.6 * np.sin(t - .8), drop=5 * np.sin(t), mace=(0, -5 * np.sin(t), 0), t=t)
    def move(self, i, n):
        f = i / n; t = TAU * f; o1, o2 = step(f + .5, 150, 70), step(f, 150, 70)
        return self.pose(lean=-3 + np.sin(2 * t), nod=2 * np.sin(2 * t + 1), drop=12 * np.cos(2 * t) + 10, mace=(-14 + 5 * np.sin(t), -62 + 12 * np.sin(2 * t + .6), 24 + 5 * np.sin(t + .5)), feet=(o1 + (50, 0), o2 + (-50, 0)), t=t, sway=22 * np.sin(t))
    def attack(self, i, n):
        k = lambda *p: keys(i, *p)
        return self.pose(lean=k((0, 0), (5, 8), (7, -9), (9, -8), (13, 0)), nod=k((0, 0), (5, -6), (7, 6), (13, 0)), drop=k((0, 0), (5, -6), (7, 26), (9, 24), (13, 0)), push=k((0, 0), (5, 24), (7, -40), (9, -36), (13, 0)),
                         mace=k((0, (0, 0, 0)), (3, (20, -170, 75)), (5, (70, -330, 158)), (6, (-40, -200, 95)), (7, (-60, 42, 34)), (9, (-58, 40, 34)), (13, (0, 0, 0))), feet=((0, 0), k((0, (0, 0)), (5, (0, 0)), (7, (0, 0)), (13, (0, 0)))), t=i * .5, sway=k((0, 0), (5, -16), (7, 34), (13, 0)))
    def hit(self, i, n):
        k = [.9, 1, .75, .4, .12][i]; return self.flash(self.pose(lean=6 * k, nod=10 * k, push=20 * k, mace=(8 * k, -20 * k, -5 * k), sway=-20 * k), [.6, .3, .08, 0, 0][i])
    def defeat(self, i, n):
        t = .94 * (i + 1) / n; out = []
        for p, c, a in self.pose(lean=5 * ease(t * 3), nod=12 * ease(t * 3), push=16, drop=26 * ease(t * 2)):
            q, tt = shatter(p, t ** .8, 5, 118, fall=1500, spread=.22, wind=(20, 0), floor=1412, spin=70); out.append((q, c * (1 - .3 * tt[:, None]), a * (p[:, 1] * 13 % 17 / 17 > max(0, t - .75) * 3.4)))
        return out

class Spirit(Enemy):
    name = 'Spirit'; units = 200; tall = 1225; foot = (1620, 1408); cell = (300, 290); pivot = (135, 262); lift = 1.25; soft = True
    frames = {'Idle': 16, 'Attack': 14, 'Hit': 5, 'Defeat': 10}
    FAR = ((1500, 600), (1470, 700), (1420, 850)); NEAR = ((1690, 455), (1745, 600), (1700, 800))
    def __init__(self):
        super().__init__(); rgb, a = cutout(sheet[:, :2013], PAPER, True); a[:, :1330] = 0
        y, x = np.mgrid[:1530, :2013]; skin = (rgb[..., 0] < rgb[..., 2] + 12)
        self.l, left = split(rgb, a, {
            'near': ([(1655, 440), (1700, 425), (1728, 455), (1782, 590), (1782, 690), (1752, 720), (1745, 850), (1672, 872), (1660, 830), (1655, 795), (1700, 765), (1722, 690), (1728, 620), (1700, 555), (1682, 520)], None),
            'far': ([(1488, 612), (1500, 625), (1498, 660), (1470, 740), (1450, 800), (1445, 880), (1385, 880), (1380, 790), (1440, 680), (1465, 640)], None)})
        self.l['body'] = Layer(rgb, left)
        b = self.l['body']; self.eye = np.exp(-(((b.p - (1510, 325)) / (42, 26)) ** 2).sum(1)); self.gem = np.exp(-(((b.p - (1520, 540)) / (34, 40)) ** 2).sum(1))
    def pose(self, t=0., lean=0., nod=0., rise=0., near=(0, 0), far=(0, 0), glow=0., wild=1., push=0.):
        hips = np.array([1590, 760.]); turn, head = about(lean, hips, hips + (push, rise)), about(nod, (1570, 400))
        def base(p):
            hair = ease((p[:, 0] - 1600) / 380) * ease((640 - p[:, 1]) / 100); h = np.maximum(ease((430 - p[:, 1]) / 70), hair)[:, None]; w = ease((880 - p[:, 1]) / 160)[:, None]
            q = turn(p * (1 - h) + head(p) * h) * w + (p + (push, rise)) * (1 - w)
            q[:, 1] += 34 * wild * hair * np.sin(p[:, 0] / 75 - t) + 12 * wild * hair * np.sin(p[:, 0] / 38 - 2 * t + p[:, 1] / 50)
            s = np.clip((p[:, 1] - 800) / 560, 0, 1.1); q[:, 0] += 46 * wild * s * np.sin(p[:, 1] / 105 - t) + push * s * .6; return q
        def arm(name, joints, turns):
            j = [np.array(q, float) for q in joints]; m1 = about(lean + turns[0], j[0], base(j[0][None])[0]); m2 = about(lean + sum(turns), j[1], m1(j[1][None])[0])
            return limb(self.l[name].p, j, [m1, m2], base, 34)
        L = self.l; b = L['body']; k = (self.eye + self.gem)[:, None] * glow
        return [(arm('far', self.FAR, far), L['far'].c * .9, L['far'].a), (base(b.p), b.c + (np.array([215, 255, 255.]) - b.c) * np.clip(k, 0, 1), b.a), (arm('near', self.NEAR, near), L['near'].c, L['near'].a)]
    def idle(self, i, n):
        t = TAU * i / n; return self.pose(t=t, lean=1.5 * np.sin(t), nod=2 * np.sin(t - .8), rise=9 * np.sin(t), near=(3 * np.sin(t - .6), 4 * np.sin(t - 1.2)), far=(4 * np.sin(t - .4), 5 * np.sin(t - 1)), glow=.25 + .2 * np.sin(t))
    def attack(self, i, n):
        k = lambda *p: keys(i, *p); t = TAU * i / n
        return self.pose(t=t, lean=k((0, 0), (5, -7), (7, 7), (10, 6), (13, 0)), nod=k((0, 0), (5, -8), (7, 12), (13, 0)), rise=k((0, 0), (5, 26), (7, -34), (10, -28), (13, 0)), near=(k((0, 0), (5, 14), (7, -66), (10, -60), (13, 0)), k((0, 0), (5, 22), (7, -32), (10, -28), (13, 0))),
                         far=(k((0, 0), (5, -16), (7, 58), (10, 52), (13, 0)), k((0, 0), (5, -20), (7, 26), (10, 22), (13, 0))), glow=k((0, .2), (5, .9), (7, 1.5), (10, .9), (13, .2)), wild=k((0, 1), (7, 1.7), (13, 1)))
    def hit(self, i, n):
        k = [.9, 1, .75, .4, .12][i]; return self.flash(self.pose(t=i * .8, lean=11 * k, nod=14 * k, push=30 * k, near=(-24 * k, -20 * k), far=(30 * k, 20 * k), wild=1.6), [.7, .35, .1, 0, 0][i])
    def defeat(self, i, n):
        t = .94 * (i + 1) / n; out = []; dust = np.array([188, 152, 112.])
        for p, c, a in self.pose(t=t * 5, lean=10 * t, nod=14 * t, wild=1 + t):
            q, tt = shatter(p, t ** .85, 8, 34, fall=0, wind=(150, -170), spread=.35, spin=160); m = np.clip(tt * 2.2, 0, 1)[:, None]; out.append((q, c * (1 - m) + dust * m * (.7 + c.mean(1, keepdims=True) / 420), a * (1 - tt) ** .8))
        return out

class Cultist(Enemy):
    name = 'Cultist'; units = 195; tall = 1395; foot = (250, 1412); cell = (270, 270); pivot = (135, 258); lift = 1.12; colours = 48
    frames = {'Idle': 12, 'Attack': 14, 'Hit': 5, 'Defeat': 10}
    ARM = ((410, 432), (452, 588), (508, 556)); HAND = (528, 556)
    def __init__(self):
        super().__init__(); load = lambda n: np.asarray(Image.open(os.path.join(HERE, 'cultist_%s.png' % n)).convert('RGBA')).astype(np.float32)
        b, s = load('body'), load('staff'); self.body = Layer(b[..., :3], b[..., 3] / 255); rgb, a = s[..., :3], s[..., 3] / 255
        y, x = np.mgrid[:a.shape[0], :a.shape[1]]; violet = (rgb[..., 2] > rgb[..., 1] + 40) & (y < 316) & (y > 200)
        self.flame = Layer(rgb, np.where(violet, a, 0)); a = np.where(violet, 0, a)
        parts = {'cloth': ([(355, 365), (420, 365), (466, 402), (468, 462), (420, 476), (362, 452)], None), 'arm': ([(355, 440), (478, 430), (492, 505), (482, 640), (380, 640), (360, 470)], None)}
        self.l, left = split(rgb, a, parts); self.l['staff'] = Layer(rgb, left)
        p = self.body.p; self.eye = ((np.abs(p - (240, 288)) / (46, 20)) ** 2).sum(1) < 1; self.eye &= self.body.c[:, 0] > 120
        r = np.random.default_rng(1).uniform(0, 1, (9000, 2)); self.spark = np.stack([np.cos(r[:, 0] * TAU), np.sin(r[:, 0] * TAU)], 1) * np.sqrt(r[:, 1:])
    def pose(self, t=0., lean=0., nod=0., drop=0., push=0., staff=(0, 0, 0), flame=1., glow=0., sway=0.):
        hips = np.array([280, 690.]); turn, head = about(lean, hips, hips + (push, drop)), about(nod, (270, 385))
        def base(p):
            h = ease((400 - p[:, 1]) / 50)[:, None]; w = ease((760 - p[:, 1]) / 120)[:, None]; low = ease((1290 - p[:, 1]) / 480)[:, None]
            q = turn(p * (1 - h) + head(p) * h) * w + (p + np.array([push, drop]) * low) * (1 - w)
            cloth = ease((p[:, 1] - 730) / 420) * (p[:, 1] < 1272); q[:, 0] += cloth * (sway + 11 * np.sin(p[:, 1] / 120 - t + p[:, 0] / 170)); return q
        b = self.body; c = b.c.copy(); c[self.eye] += (np.array([255, 190, 60.]) - c[self.eye]) * min(1, glow)
        hold = about(staff[2], self.HAND, np.array(self.HAND, float) + staff[:2]); wrist = np.array([self.ARM[2]], float)
        mv, _ = reach(self.ARM, base(np.array([self.ARM[0]], float))[0], hold(wrist)[0], bend_of(self.ARM)); L = self.l; out = [(base(b.p), c, b.a)]
        p = self.flame.p; f0 = np.where(p[:, 0] < 545, 469, 621)[:, None]; up = np.clip((312 - p[:, 1]) / 90, 0, 1)
        q = np.stack([f0[:, 0] + (p[:, 0] - f0[:, 0]) * (.4 + .6 * flame) + 12 * up * np.sin(t * 2 + up * 3 + f0[:, 0]), 314 + (p[:, 1] - 314) * flame * (1 + .16 * np.sin(t * 3 + f0[:, 0]))], 1)
        out += [(limb(L['arm'].p, self.ARM, mv, base, 30), L['arm'].c, L['arm'].a), (hold(q), self.flame.c, self.flame.a), (hold(L['staff'].p), L['staff'].c, L['staff'].a)]
        if glow > .5:                       # a violet ring round the eclipse on the staff
            d = self.spark; rr = np.linalg.norm(d, axis=1); ring = rr > .62; size = 95 + 60 * glow
            out.append((np.repeat(hold(np.array([[551, 196.]])) + d[ring] * size, 12, 0) + np.random.default_rng(2).normal(0, 4, (ring.sum() * 12, 2)), np.repeat(np.where(rr[ring, None] < .82, [[236, 170, 255.]], [[150, 60, 226.]]), 12, 0), np.full(ring.sum() * 12, 1.)))
            out.append((hold(L['staff'].p), L['staff'].c, L['staff'].a * (L['staff'].p[:, 1] < 372)))
        out.append((base(L['cloth'].p), L['cloth'].c, L['cloth'].a)); return out
    def idle(self, i, n):
        t = TAU * i / n; return self.pose(t=t, lean=.6 * np.sin(t), nod=1.5 * np.sin(t - .8), drop=4 * np.sin(t), staff=(0, 0, .5 * np.sin(t)), glow=.2)
    def attack(self, i, n):
        k = lambda *p: keys(i, *p)
        return self.pose(t=TAU * i / n, lean=k((0, 0), (5, 5), (7, -6), (10, -5), (13, 0)), nod=k((0, 0), (5, 7), (7, -6), (13, 0)), push=k((0, 0), (5, 10), (7, -18), (10, -15), (13, 0)), staff=k((0, (0, 0, 0)), (5, (14, -96, 7)), (7, (-34, -40, -9)), (10, (-30, -36, -8)), (13, (0, 0, 0))),
                         flame=k((0, 1), (5, 1.7), (7, 2.1), (10, 1.3), (13, 1)), glow=k((0, .2), (4, .6), (7, 1), (9, .55), (10, .4), (13, .2)), sway=k((0, 0), (5, 12), (7, -26), (13, 0)))
    def hit(self, i, n):
        k = [.9, 1, .75, .4, .12][i]; return self.flash(self.pose(t=i, lean=8 * k, nod=13 * k, push=22 * k, staff=(20 * k, -10 * k, 6 * k), flame=1 - .5 * k, sway=-22 * k), [.65, .3, .08, 0, 0][i])
    def defeat(self, i, n):
        t = .94 * (i + 1) / n; out = []; smoke = np.array([92, 40, 150.])
        for p, c, a in self.pose(t=t * 4, lean=8 * ease(t * 2), nod=20 * ease(t * 2), drop=60 * ease(t * 1.5), staff=(20 * t, 0, 10 * ease(t * 2)), flame=max(.01, 1 - 2 * t)):
            q, tt = shatter(p, t ** .85, 4, 42, fall=0, wind=(30, -210), spread=.3, spin=120); m = np.clip(tt * 2, 0, 1)[:, None]
            r = np.random.default_rng(6).uniform(0, 1, len(p) // 400 + 2)[(p[:, 1] // 14 * 53 + p[:, 0] // 14).astype(int) % (len(p) // 400 + 2)]; out.append((q, c * (1 - m) + smoke * m * (.7 + c.mean(1, keepdims=True) / 260), a * (r > tt ** 1.6 - .02)))
        return out

ALL = {e.name: e for e in (Imp, Guard, Spirit, Cultist)}

def pack(enemy, order, ims, cols=10):
    """The sheet, the Paper2D description Unreal imports, and preview GIFs."""
    name = enemy.name; w, h = ims[0].size; rows = -(-len(ims) // cols); big = Image.new('RGBA', (w * cols, h * rows)); frames = {}
    piv = {'x': enemy.pivot[0] * ENLARGE / w, 'y': enemy.pivot[1] * ENLARGE / h}
    for k, ((a, i), im) in enumerate(zip(order, ims)):
        x, y = k % cols * w, k // cols * h; big.paste(im, (x, y)); size = {'w': w, 'h': h}
        frames['%s_%s_%02d' % (name, a, i)] = {'frame': {'x': x, 'y': y, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': piv}
    big.save(os.path.join(OUT, name + '_Sheet.png'), optimize=True)
    json.dump({'frames': frames, 'meta': {'app': 'build_enemies.py', 'image': name + '_Sheet.png', 'format': 'RGBA8888', 'size': {'w': big.width, 'h': big.height}, 'scale': '1', 'target': 'paper2d'}}, open(os.path.join(OUT, name + '_Sheet.paper2dsprites'), 'w'), indent=1)
    return {'cell': [w, h], 'pivot_px': [enemy.pivot[0] * ENLARGE, enemy.pivot[1] * ENLARGE], 'animations': {a: {'frames': n, 'fps': FPS[a], 'loop': a in LOOPS} for a, n in enemy.frames.items()}}

def main():
    path = os.path.join(OUT, 'Enemy_Animations.json'); info = json.load(open(path)) if os.path.exists(path) else {}
    for name in sys.argv[1:] or ALL:
        e = ALL[name](); order, ims = e.build(); info[name] = pack(e, order, ims); print(name, len(ims), 'frames of', ims[0].size)
        # read again: the enemies can be built side by side
        now = json.load(open(path)) if os.path.exists(path) else {}; now[name] = info[name]
        json.dump({k: now[k] for k in [*ALL, 'Shot', *now] if k in now}, open(path, 'w'), indent=1)

if __name__ == '__main__': main()
