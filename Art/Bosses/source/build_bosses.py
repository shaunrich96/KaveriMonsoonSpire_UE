"""Animates the bosses and packs their sprite sheets, with the same tools as the enemies.

All bosses face left. Needs numpy, scipy and Pillow. Run: python3 build_bosses.py [Yaksha Archivist Warden Asura]
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from scipy.spatial import cKDTree
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Enemies', 'source'))
import build_enemies as be
from build_enemies import Layer, TAU, about, ease, keys, limb, shatter

OUT = os.path.dirname(HERE)
be.ENLARGE = 1                          # bosses are large already, so their sprites are not enlarged
be.SPRITE_SCALE = .9                    # one sprite pixel is 0.9 Unreal units, the same size on screen as the enemies' pixels
FPS = 15
RELEASE = 9                             # the frame on which an attack lands: 0.6 s in, as AttackWindupTime in KaveriBoss.h
FRAMES = {'Idle': 12, 'Strike': 14, 'Slam': 14, 'Cast': 14, 'Rage': 8, 'Defeat': 12}
LOOPS = ('Idle', 'Rage')

def layer(a):
    """A picture as a layer with four points for each pixel, so that turned limbs have no pinholes."""
    L = Layer(a[..., :3], a[..., 3] / 255); L.p = np.concatenate([L.p + (x, y) for x in (-.25, .25) for y in (-.25, .25)]); L.c = np.tile(L.c, (4, 1)); L.a = np.tile(L.a, 4) * .36; return L

# ---------------------------------------------------------------- painting

def ramp(l, cols):
    c = np.array(cols, float); t = np.clip(l, 0, 1) * (len(c) - 1); i = np.minimum(t.astype(int), len(c) - 2)
    return c[i] * (1 - (t - i))[..., None] + c[i + 1] * (t - i)[..., None]
GOLD = [(66, 32, 14), (146, 84, 24), (214, 146, 40), (248, 200, 84), (255, 238, 170)]
FIRE = [(60, 10, 8), (150, 28, 12), (226, 82, 18), (255, 168, 40), (255, 240, 160)]
VIOLET = [(30, 10, 54), (84, 28, 150), (150, 70, 230), (206, 150, 255), (248, 232, 255)]

def cracks(p, cell, seed, width):
    """1 on the lines of a net of cracks, like dried mud, and 0 inside its plates."""
    rng = np.random.default_rng(seed); lo, hi = p.min(0) - cell, p.max(0) + cell; g = np.stack(np.meshgrid(np.arange(lo[0], hi[0], cell), np.arange(lo[1], hi[1], cell)), -1).reshape(-1, 2)
    d, k = cKDTree(g + rng.uniform(-.48, .48, g.shape) * cell).query(p, 2); return np.clip(1 - (d[:, 1] - d[:, 0]) / width, 0, 1), rng.uniform(-1, 1, len(g))[k[:, 0]]
def is_gold(c): return (c[:, 0] - c[:, 2] > 52) & (c[:, 1] - c[:, 2] > 20)

class Canvas:
    """Shapes shaded as if they bulged, with an ink line round them, as in draw_cultist.py."""
    def __init__(self, x0, y0, w, h): self.x0, self.y0 = x0, y0; self.im = Image.new('RGBA', (w, h)); self.yy, self.xx = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float32)
    def mask(self, pts, smooth=True):
        if smooth: pts = self.curve(pts)
        m = Image.new('L', self.im.size); ImageDraw.Draw(m).polygon([(x - self.x0, y - self.y0) for x, y in pts], fill=255); return np.asarray(m) > 0
    def curve(self, p, n=10):
        p = np.array(p, float); q = []
        for i in range(len(p)):
            a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
            for t in np.linspace(0, 1, n, endpoint=False): q.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
        return q
    def blob(self, m, cols, folds=0, depth=26, line=7, base=.5):
        if line: self.im.alpha_composite(self.flat(nd.distance_transform_edt(~m) < line, be.INK))
        h = nd.gaussian_filter(np.sqrt(np.clip(nd.distance_transform_edt(m) / depth, 0, 1)), 4); gy, gx = np.gradient(h)
        self.im.alpha_composite(Image.fromarray(np.dstack([ramp(base + 6 * (gx * .55 + gy * .8) + folds, cols), m * 255.]).clip(0, 255).astype(np.uint8), 'RGBA'))
    def flat(self, m, c): return Image.fromarray(np.dstack([np.full(m.shape, v) for v in c] + [m * 255]).astype(np.uint8), 'RGBA')
    def rod(self, pts, cols, **k):
        """Circles (x, y, radius) joined up."""
        m = np.zeros(self.xx.shape, bool)
        for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
            d = np.array([x1 - x0, y1 - y0], float); t = np.clip(((self.xx - x0) * d[0] + (self.yy - y0) * d[1]) / max(d @ d, 1e-6), 0, 1); m |= np.hypot(self.xx - x0 - d[0] * t, self.yy - y0 - d[1] * t) < r0 + (r1 - r0) * t
        self.blob(m, cols, **k)
    def layer(self):
        a = np.asarray(self.im).astype(np.float32); L = Layer(a[..., :3], a[..., 3] / 255); L.p += (self.x0, self.y0); return L

def eclipse(radius, colours, rays=20, seed=2):
    """A black sun with a burning ring and gold rays, centred on 0, 0. Returns points, colours, alpha and how far out each point is."""
    r = int(radius * 1.75); y, x = np.mgrid[-r:r + 1:.5, -r:r + 1:.5].astype(np.float32); d = np.hypot(x, y) / radius; a = np.arctan2(y, x)
    k = a / TAU * rays; tooth = 1 - np.abs((k % 1) - .5) * 2; long = np.where(np.floor(k) % 2 == 0, .55, .3); ray = (d > 1.02) & (d < 1.08 + long * tooth)
    c = np.zeros(d.shape + (3,)); al = np.zeros(d.shape); disc = d < .8; ring = (d >= .8) & (d < 1.02)
    c[disc] = ramp(d[disc] * .3, [(8, 4, 14), (26, 14, 40), (60, 30, 80)]); c[ring] = ramp(.8 - np.abs(d[ring] - .88) * 5 + .12 * np.sin(a[ring] * 9 + seed), colours); c[ray] = ramp(.95 - (d[ray] - 1) * .9 + .2 * (k[ray] % 1 < .5), GOLD); al[disc | ring | ray] = 1
    edge = (nd.distance_transform_edt(~(al > 0)) < 10) & (al == 0); c[edge] = be.INK; al[edge] = 1; m = al > 0
    return np.stack([x[m], y[m]], 1).astype(np.float64), c[m], al[m] * .4, d[m]
def flame(at, size, t, colours, seed=0):
    """A flame standing on a point."""
    y, x = np.mgrid[-1.6:.4:70j, -.6:.6:44j]; w = .46 * np.sqrt(np.clip(1 - np.abs(y + .35) / 1.2, 0, 1)) * np.clip(1.25 + y * .55, 0, 1); q = x + .16 * np.sin(y * 4 + t * 2 + seed) * np.clip(-y, 0, 1.6)
    m = np.abs(x) < w; l = .92 - np.abs(x[m]) / np.maximum(w[m], .01) * .55 + y[m] * .35; n = 4; p = np.stack([q[m], y[m]], 1) * size + at
    return np.repeat(p, n, 0) + np.random.default_rng(1).uniform(-.02, .02, (m.sum() * n, 2)) * size, np.repeat(ramp(l, colours), n, 0), np.full(m.sum() * n, 1.) * max(1, (size / 14) ** 2 * .25)

# ---------------------------------------------------------------- the bosses

class Boss(be.Enemy):
    frames = FRAMES; hover = 0; lift = 1.1; colours = 60
    def build(self):
        """Draws on a cell with room to spare, then cuts every frame to the smallest one that holds them all."""
        order, ims = super().build(); boxes = np.array([im.getbbox() for im in ims if im.getbbox()]); x0, y0 = boxes[:, :2].min(0) - 1; x1, y1 = boxes[:, 2:].max(0) + 1
        self.pivot = (int(self.pivot[0] - x0), int(self.pivot[1] - y0)); return order, [im.crop((x0, y0, x1, y1)) for im in ims]

class Yaksha(Boss):
    """Eight-limbed gatekeeper from Shaun's temple picture. He hovers."""
    name = 'Yaksha'; units = 340; hover = 45; tall = 740; foot = (400, 786); cell = (900, 900); pivot = (450, 650); source = 'yaksha_layers.png'
    ORDER = ('arm_lu', 'arm_ru', 'arm_lm', 'arm_rm', 'leg_r', 'leg_l', 'torso', 'arm_rl', 'arm_ll', 'skirt', 'panel', 'head')
    ARMS = {'arm_lu': ((300, 252), (232, 236), (213, 170)), 'arm_ru': ((478, 246), (566, 212), (577, 158)), 'arm_lm': ((285, 300), (228, 312), (165, 308)),
            'arm_rm': ((512, 280), (578, 284), (622, 266)), 'arm_rl': ((500, 300), (556, 340), (584, 392)), 'arm_ll': ((290, 322), (232, 376), (190, 404))}
    LEGS = {'leg_l': ((330, 505), (264, 556), (336, 652)), 'leg_r': ((468, 515), (508, 620), (554, 704))}
    HIPS = (400, 440); NECK = (372, 262); EYES = ((325, 199), (363, 196))
    def __init__(self):
        super().__init__(); im = Image.open(os.path.join(HERE, self.source)).convert('RGBA'); w = im.width // len(self.ORDER); self.l = {}
        for i, n in enumerate(self.ORDER):
            a = np.asarray(im.crop((w * i, 0, w * i + w, im.height))).astype(np.float32); self.l[n] = layer(a)
    def pose(self, t=0., lean=0., nod=0., rise=0., push=0., arms=None, legs=((0, 0), (0, 0)), sway=0., glow=0.):
        """arms: name -> (shoulder, elbow) turns in degrees; positive is clockwise on screen."""
        hips = np.array(self.HIPS, float); turn, head = about(lean, hips, hips + (push, rise)), about(nod, self.NECK); arms = arms or {}; out = []
        def base(p):
            w = ease((505 - p[:, 1]) / 110)[:, None]; return turn(p) * w + (p + (push, rise)) * (1 - w)
        for n in self.ORDER:
            L = self.l[n]; p, c = L.p, L.c
            if n in self.ARMS or n in self.LEGS:
                j = [np.array(q, float) for q in (self.ARMS.get(n) or self.LEGS[n])]; is_arm = n in self.ARMS
                a, b = arms.get(n, (0, 0)) if is_arm else legs[n == 'leg_r']; k = lean if is_arm else 0
                m1 = about(k + a, j[0], base(j[0][None])[0]); m2 = about(k + a + b, j[1], m1(j[1][None])[0]); q = limb(p, j, [m1, m2], base, 24 if is_arm else 30)
            elif n == 'head': q = turn(head(p))
            else:
                q = base(p); hang = np.clip((p[:, 1] - 480) / 150, 0, 1.1)
                if n == 'panel': q[:, 0] += hang * (sway + 9 * np.sin(p[:, 1] / 42 - t))
                if n == 'skirt': q[:, 0] += hang * (sway * .3 + 3 * np.sin(p[:, 1] / 30 - t))
            if n == 'head' and glow > 0:
                near = sum(np.exp(-((p - e) ** 2).sum(1) / 130) for e in self.EYES)[:, None]; c = c + (np.array([255, 200, 90.]) - c) * np.clip(near * glow, 0, 1)
            out.append((q, c, L.a))
        return out
    def wave(self, t, size=1.):
        return {n: (size * 5 * np.sin(t - i * .9), size * 7 * np.sin(t - i * .9 - .8)) for i, n in enumerate(self.ARMS)}
    def move_arms(self, i, n, table, t):
        """table: arm -> list of (frame, (shoulder, elbow))."""
        w = self.wave(t, .4); return {a: tuple(np.array(w[a]) + (keys(i, *table[a]) if a in table else 0)) for a in self.ARMS}
    def idle(self, i, n):
        t = TAU * i / n; return self.pose(t, lean=1.2 * np.sin(t), nod=2.5 * np.sin(t - .8), rise=9 * np.sin(t), arms=self.wave(t), legs=((3 * np.sin(t - .5), 5 * np.sin(t - 1)), (-3 * np.sin(t - .5), 4 * np.sin(t - 1.2))), glow=.25 + .2 * np.sin(t))
    def strike(self, i, n):         # the club arm and the claws come over to the left
        k = lambda *p: keys(i, *p); z = (0, 0); t = TAU * i / n; R = RELEASE
        return self.pose(t, lean=k((0, 0), (6, 11), (R, -16), (11, -14), (13, 0)), nod=k((0, 0), (6, -8), (R, 10), (13, 0)), push=k((0, 0), (6, 26), (R, -46), (11, -40), (13, 0)), rise=k((0, 0), (6, -14), (R, 14), (13, 0)),
            arms=self.move_arms(i, n, {'arm_ru': [(0, z), (6, (22, 14)), (R, (-92, -30)), (11, (-86, -26)), (13, z)], 'arm_ll': [(0, z), (6, (-46, -30)), (R, (34, 26)), (11, (30, 20)), (13, z)], 'arm_lm': [(0, z), (6, (34, 20)), (R, (-20, -14)), (13, z)],
                                       'arm_lu': [(0, z), (6, (30, 26)), (R, (-52, -26)), (11, (-46, -20)), (13, z)], 'arm_rm': [(0, z), (6, (-18, -20)), (R, (10, 14)), (13, z)], 'arm_rl': [(0, z), (6, (-22, -26)), (R, (24, 22)), (13, z)]}, t),
            legs=((k((0, 0), (6, -12), (R, 16), (13, 0)), k((0, 0), (6, 16), (13, 0))), (k((0, 0), (R, -10), (13, 0)), 0)), sway=k((0, 0), (6, -16), (R, 30), (13, 0)), glow=k((0, .3), (6, 1), (13, .3)))
    def slam(self, i, n):           # rises with every arm up, then drops
        k = lambda *p: keys(i, *p); z = (0, 0); t = TAU * i / n; R = RELEASE; up = lambda a, b, c, d: [(0, z), (6, (a, b)), (7, (a, b)), (R, (c, d)), (11, (c, d)), (13, z)]
        return self.pose(t, rise=k((0, 0), (6, -40), (7, -42), (R, 14), (11, 12), (13, 0)), nod=k((0, 0), (6, -9), (R, 9), (13, 0)),
            arms=self.move_arms(i, n, {'arm_lu': up(8, 6, -70, -20), 'arm_ru': up(-8, -6, 70, 20), 'arm_lm': up(44, 22, -34, -24), 'arm_rm': up(-34, -16, 40, 20), 'arm_ll': up(72, 34, -8, -10), 'arm_rl': up(-84, -44, 6, -10)}, t),
            legs=((k((0, 0), (6, -14), (R, 12), (13, 0)), k((0, 0), (6, 24), (R, -14), (13, 0))), (k((0, 0), (6, 10), (R, -8), (13, 0)), k((0, 0), (6, 16), (R, -6), (13, 0)))), sway=6 * np.sin(t), glow=k((0, .3), (6, 1), (13, .3)))
    def cast(self, i, n):           # the arms fold in and open like a wheel
        k = lambda *p: keys(i, *p); z = (0, 0); t = TAU * i / n; R = RELEASE; fold = lambda a, b, c, d: [(0, z), (6, (a, b)), (R, (c, d)), (11, (c, d)), (13, z)]
        return self.pose(t, lean=k((0, 0), (6, 4), (R, -4), (13, 0)), rise=k((0, 0), (6, 12), (R, -16), (11, -14), (13, 0)), nod=k((0, 0), (6, 10), (R, -8), (13, 0)),
            arms=self.move_arms(i, n, {'arm_lu': fold(24, 40, -10, -12), 'arm_ru': fold(-22, -44, 10, 12), 'arm_lm': fold(-24, 56, 12, -6), 'arm_rm': fold(20, -58, -10, 6), 'arm_ll': fold(-26, 62, 14, 10), 'arm_rl': fold(26, 40, -26, -34)}, t),
            legs=((k((0, 0), (6, 10), (R, -8), (13, 0)), k((0, 0), (6, 10), (R, -14), (13, 0))), (k((0, 0), (6, -8), (R, 6), (13, 0)), 0)), sway=8 * np.sin(t), glow=k((0, .3), (R, 1.2), (13, .3)))
    def rage(self, i, n):           # while a new phase begins and he can't be hurt
        t = TAU * i / n; shake = 5 * (-1) ** i; z = {'arm_lu': (6, 8), 'arm_ru': (-6, -8), 'arm_lm': (32, 14), 'arm_rm': (-24, -12), 'arm_ll': (50, 26), 'arm_rl': (-64, -34)}
        return self.flash(self.pose(t, push=shake, rise=-18 + 5 * np.sin(t), nod=-12 + 3 * np.sin(2 * t), arms={a: (v[0] + 4 * np.sin(t + q), v[1] + 6 * np.sin(t + q)) for q, (a, v) in enumerate(z.items())}, sway=14 * np.sin(t), glow=1.2), .1 + .08 * np.sin(t))
    def defeat(self, i, n):
        t = .96 * (i + 1) / n; out = []; droop = ease(t * 2.4)
        for p, c, a in self.pose(t * 6, lean=-5 * droop, nod=-20 * droop, rise=26 * droop, arms={'arm_lu': (-70 * droop, -30 * droop), 'arm_ru': (70 * droop, 30 * droop), 'arm_lm': (-40 * droop, -20 * droop), 'arm_rm': (46 * droop, 20 * droop), 'arm_ll': (-14 * droop, 0), 'arm_rl': (14 * droop, -8)}, sway=0):
            q, tt = shatter(p, max(0, t - .22) / .78, 5, 52, fall=520, spread=.3, wind=(0, -40), floor=784, spin=90); grey = c.mean(1, keepdims=True) * .8 + 20
            out.append((q, c * (1 - tt[:, None]) + grey * tt[:, None], a * (p[:, 1] * 13 % 17 / 17 > max(0, t - .72) * 3.6)))
        return out

class Warden(Boss, be.Guard):
    """Black stone guardian of the ninth gate, with the eclipse behind his head and violet fire in two more hands."""
    name = 'Warden'; units = 370; tall = 1375; foot = (1010, 1422); cell = (1000, 1100); pivot = (540, 900); lift = 1.2; hover = 0
    STONE = [(10, 7, 20), (36, 28, 58), (72, 62, 104), (122, 112, 156), (190, 182, 214)]; BACK = {'arm_lu': ((930, 520), 1.55, 10), 'arm_ru': ((1130, 520), 1.6, -14)}
    def __init__(self):
        be.Guard.__init__(self)
        for n, L in self.l.items():
            if n != 'inner': L.c = self.stone(L.p, L.c, n)
        yaksha = Yaksha(); self.back = {}
        for n, (at, size, turn) in self.BACK.items():       # the raised arms, from the Yaksha
            L = yaksha.l[n]; joints = np.array(yaksha.ARMS[n], float); q = Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); q.a = L.a * size ** 2; q.c = self.stone(L.p, L.c, n)
            place = about(turn, joints[0], at); fit = lambda p: place(joints[0] + (p - joints[0]) * size); q.p = fit(L.p); self.back[n] = (q, fit(joints))
        self.sun = eclipse(205, VIOLET); self.eye = np.exp(-(((self.l['body'].p - (938, 292)) / (15, 9)) ** 2).sum(1))[:, None]
    def stone(self, p, c, name):
        l = c.mean(1) / 205; gold = is_gold(c) & (c[:, 1] > c[:, 2] * 1.75); big = p.max() > 900; line, _ = cracks(p, 118 if big else 68, 7, 7 if big else 4)
        out = ramp(l * 1.05, self.STONE); glow = (line > .35) & (np.sin(p[:, 0] / 90 + p[:, 1] / 130) > .1) & (l > .16); out[glow] = ramp(.3 + .36 * line[glow], VIOLET)
        return np.where(gold[:, None], np.clip(c * (1.02, 1.0, .95), 0, 255), out)
    def pose(self, lean=0., nod=0., drop=0., push=0., back=((0, 0), (0, 0)), glow=0., sun=1., t=0., fire=1., **k):
        out = be.Guard.pose(self, lean=lean, nod=nod, drop=drop, push=push, t=t, **k); hips = np.array([1070, 780.]); turn = about(lean, hips, hips + (push, drop)); extra = []
        p, c, a, d = self.sun; hot = np.clip((d > .8) & (d < 1.02), 0, 1)[:, None] * .45 * min(glow, 1.4); extra.append((turn(about(t * 57.3 / 10, (0, 0))(p) * sun + (1010, 300)), c + (np.array([236, 200, 255.]) - c) * hot, a * max(1, sun) ** 2))
        for (n, (L, j)), (a1, a2) in zip(self.back.items(), back):
            m1 = about(lean + a1, j[0], turn(j[:1])[0]); m2 = about(lean + a1 + a2, j[1], m1(j[1:2])[0]); extra.append((limb(L.p, j, [m1, m2], turn, 40), L.c * .85, L.a))
            hand = m2(np.array([j[2] + (j[2] - j[1]) * .55]))[0] - (0, 34)
            if fire > .05: extra.append(flame(hand, 78 * fire, t, VIOLET, seed=len(n) + a1 * .01))
        i = 2                                                # his body is the only layer with the eye
        q, c, a = next(x for x in out if len(x[0]) == len(self.l['body'].p)); at = [len(x[0]) for x in out].index(len(q)); out[at] = (q, c + (np.array([226, 176, 255.]) - c) * np.clip(self.eye * (1.1 + glow), 0, 1), a)
        return extra + out
    def idle(self, i, n):
        t = TAU * i / n; return self.pose(lean=.5 * np.sin(t), nod=1.6 * np.sin(t - .8), drop=5 * np.sin(t), mace=(0, -5 * np.sin(t), 0), t=t, back=((4 * np.sin(t - .5), 5 * np.sin(t - 1)), (-4 * np.sin(t - .5), -5 * np.sin(t - 1))), sun=1 + .02 * np.sin(t))
    def strike(self, i, n):         # the mace swings over and down
        k = lambda *p: keys(i, *p); R = RELEASE; o = lambda v: k((0, (0, 0)), (6, v), (R, (-v[0], -v[1])), (13, (0, 0)))
        return self.pose(lean=k((0, 0), (6, 9), (R, -11), (11, -10), (13, 0)), nod=k((0, 0), (6, -6), (R, 6), (13, 0)), drop=k((0, 0), (6, -6), (R, 26), (11, 24), (13, 0)), push=k((0, 0), (6, 26), (R, -46), (11, -42), (13, 0)),
                         mace=k((0, (0, 0, 0)), (3, (20, -170, 75)), (6, (70, -330, 158)), (8, (-50, -190, 90)), (R, (-66, 38, 34)), (11, (-64, 36, 34)), (13, (0, 0, 0))), t=TAU * i / n, sway=k((0, 0), (6, -16), (R, 34), (13, 0)), back=(o((-12, -10)), o((14, 10))), glow=k((0, 0), (6, .5), (13, 0)))
    def slam(self, i, n):           # lifts the mace straight up and pounds the ground
        k = lambda *p: keys(i, *p); R = RELEASE
        return self.pose(lean=k((0, 0), (6, 3), (R, -5), (13, 0)), nod=k((0, 0), (6, -10), (R, 9), (13, 0)), drop=k((0, 0), (6, -10), (7, -12), (R, 34), (11, 32), (13, 0)), push=k((0, 0), (6, 6), (R, -14), (13, 0)),
                         mace=k((0, (0, 0, 0)), (6, (16, -300, 4)), (7, (16, -310, 4)), (R, (-10, 30, 0)), (11, (-10, 28, 0)), (13, (0, 0, 0))), t=TAU * i / n, back=(k((0, (0, 0)), (6, (-10, 10)), (R, (-46, -26)), (13, (0, 0))), k((0, (0, 0)), (6, (10, -10)), (R, (50, 26)), (13, (0, 0)))), glow=k((0, 0), (R, 1), (13, 0)), fire=k((0, 1), (6, 1.4), (R, .7), (13, 1)))
    def cast(self, i, n):           # the black sun swells and the back hands open
        k = lambda *p: keys(i, *p); R = RELEASE
        return self.pose(lean=k((0, 0), (6, 4), (R, -4), (13, 0)), nod=k((0, 0), (6, 8), (R, -8), (13, 0)), drop=k((0, 0), (6, 12), (R, -4), (13, 0)), mace=k((0, (0, 0, 0)), (R, (-14, -26, -4)), (13, (0, 0, 0))), t=TAU * i / n, sun=k((0, 1), (6, .8), (R, 1.28), (11, 1.22), (13, 1)), glow=k((0, 0), (R, 1.6), (13, 0)),
                         back=(k((0, (0, 0)), (6, (22, 30)), (R, (-26, -18)), (11, (-24, -16)), (13, (0, 0))), k((0, (0, 0)), (6, (-22, -30)), (R, (26, 18)), (11, (24, 16)), (13, (0, 0)))), fire=k((0, 1), (6, 1.7), (R, .3), (11, .35), (13, 1)))
    def rage(self, i, n):
        t = TAU * i / n; return self.flash(self.pose(lean=2, nod=-10 + 2 * np.sin(2 * t), push=6 * (-1) ** i, t=t, sun=1.2 + .08 * np.sin(t), glow=1.4, fire=1.6 + .2 * np.sin(t), back=((-8 + 5 * np.sin(t), -10), (8 - 5 * np.sin(t), 10))), .08 + .07 * np.sin(t))
    def defeat(self, i, n):
        t = .96 * (i + 1) / n; out = []
        for p, c, a in self.pose(lean=5 * ease(t * 3), nod=12 * ease(t * 3), push=16, drop=26 * ease(t * 2), fire=max(0, 1 - 3 * t), t=t * 3, back=((-60 * ease(t * 2), 0), (60 * ease(t * 2), 0)), sun=1 - .3 * t):
            q, tt = shatter(p, max(0, t - .16) / .84, 5, 118, fall=1300, spread=.24, wind=(20, 0), floor=1412, spin=70); out.append((q, c * (1 - .3 * tt[:, None]), a * (p[:, 1] * 13 % 17 / 17 > max(0, t - .75) * 3.4)))
        return out

class Asura(Yaksha):
    """The thief of the monsoon: cracked earth with fire inside, risen from a pillar of dust, under a black sun."""
    name = 'Asura'; units = 430; tall = 790; foot = (400, 800); cell = (1000, 1000); pivot = (500, 800); lift = 1.08; colours = 64; hover = 25
    EARTH = [(24, 12, 12), (72, 38, 30), (122, 72, 50), (176, 118, 80), (228, 180, 132)]
    def __init__(self):
        super().__init__()
        for n in list(self.l):
            L = self.l[n]; c, p = L.c, L.p; l = c.mean(1) / 172; gold = is_gold(c)
            if n in ('skirt', 'panel'): L.c = np.where(gold[:, None], c, ramp(l * 1.5, [(12, 8, 12), (44, 22, 26), (92, 36, 26), (170, 74, 30)]))
            else:
                line, plate = cracks(p, 30, 11, 3.4); hot = np.clip(np.sin(p[:, 0] / 47) + np.sin(p[:, 1] / 61 + 1) + .7, 0, 1); body = ramp(l + plate * .07, self.EARTH); m = (line > .25) & (l > .14)
                m &= (n != 'head') | (p[:, 0] > 388) & (p[:, 1] > 150); body[m] = ramp((line * (.35 + .6 * hot))[m], [(40, 16, 14), (150, 34, 12), (240, 106, 24), (255, 220, 110)])
                if n == 'head':
                    hair = (p[:, 1] < 232) & ((p[:, 0] > 404) | (p[:, 1] < 118) & (p[:, 0] > 376) | (p[:, 0] < 312) & (p[:, 1] < 238)) & ~((p[:, 1] > 160) & (p[:, 0] < 420) & (p[:, 0] > 400)); body[hair] = ramp(l[hair] * 1.7 + .12, FIRE)
                    keep = (np.abs(p - (344, 228)) < (32, 22)).all(1) | (((p - self.EYES[0]) ** 2).sum(1) < 90) | (((p - self.EYES[1]) ** 2).sum(1) < 110); body[keep] = c[keep]; gold &= ~hair
                L.c = np.where(gold[:, None], np.clip(c * (1.05, .92, .8), 0, 255), body)
        c = Canvas(180, -110, 420, 330)                     # horns
        for side, pts in ((0, [(322, 150, 15), (288, 128, 15), (258, 92, 13), (246, 48, 10), (262, 4, 6), (284, -24, 2)]), (1, [(398, 146, 17), (440, 126, 17), (476, 90, 15), (492, 44, 11), (482, -4, 7), (462, -34, 2)])):
            c.rod(pts, [(20, 12, 14), (58, 34, 30), (112, 78, 58), (190, 150, 112), (240, 214, 170)], folds=.14 * np.sin((c.yy * 1.3 + c.xx * (.7 if side else -.7)) / 3.4), depth=12, line=3)
        self.horns = c.layer(); self.sun = eclipse(150, FIRE, rays=24)
        spirit = be.sheet[830:1420, 1430:2013]; d = np.abs(spirit - be.PAPER).max(2); a = np.clip((d - 12) / 50, 0, 1); a = np.where(d.max() > 0, a, 0); y, x = np.where(a > .04); self.dust = np.stack([x, y], 1).astype(float); self.dust_l = spirit[y, x].mean(1) / 190; self.dust_a = a[y, x]
    def pose(self, t=0., lean=0., nod=0., rise=0., push=0., arms=None, legs=None, sway=0., glow=0., sun=1., storm=1.):
        out = Yaksha.pose(self, t, lean, nod, rise, push, arms, ((0, 0), (0, 0)), sway, glow); hips = np.array(self.HIPS, float); turn, head = about(lean, hips, hips + (push, rise)), about(nod, self.NECK)
        i = {n: k for k, n in enumerate(self.ORDER)}; p, c, a, d = self.sun; hot = ((d > .8) & (d < 1.02))[:, None] * .5 * min(glow, 1.4)
        back = [(turn(about(t * 57.3 / 12, (0, 0))(p) * sun + (384, 175)), c + (np.array([255, 240, 190.]) - c) * hot, a * max(1, sun) ** 2)]; flames = []
        for k, (x, y, s) in enumerate(((300, 120, 26), (326, 84, 30), (392, 66, 34), (420, 88, 36), (446, 132, 34), (456, 178, 28))): flames.append(flame(turn(head(np.array([[x, y + 12.]])))[0], s * (1 + .15 * np.sin(t * 2 + k)) * (1 + .25 * min(glow, 1.2)), t * 2, FIRE, seed=k * 1.7))
        q = self.dust; dust = []                            # the pillar of dust, a mirrored pair of the spirit's smoke
        for flip, tone, w in ((-1, .82, 1.0), (1, 1., .92)):
            v = q[:, 1] / 590; x = (q[:, 0] - 262) * flip * w; y = 452 + v * 350; wob = np.sin(v * 7 - t + (flip < 0) * 2) * (12 + 34 * v) * storm; taper = ease(.42 + v * 2.6) * 1.12 - .42 * np.clip(v, 0, 1) + .5 * np.clip(v - .75, 0, 1)
            pts = np.stack([400 + push * (1 - v) + (x * .62) * taper + wob * .6, y + rise * (1 - v)], 1); col = ramp(self.dust_l * tone + .05, [(48, 22, 20), (104, 58, 42), (170, 110, 72), (226, 176, 122)]); ember = np.sin(q[:, 0] / 13 + t) * np.sin(q[:, 1] / 17 - t * 2) > .93; col[ember] = (255, 150, 50); dust.append((pts, col, self.dust_a * 1.6))
        arms_back = [out[i[n]] for n in ('arm_lu', 'arm_ru', 'arm_lm', 'arm_rm')]; front = [out[i[n]] for n in ('torso', 'arm_rl', 'arm_ll', 'skirt', 'panel')]
        h = self.horns; return back + arms_back + dust[:1] + dust[1:] + front + flames + [(turn(head(h.p)), h.c, np.tile(h.a, 1) * 1.3), out[i['head']]]
    def idle(self, i, n): t = TAU * i / n; return self.pose(t, lean=1.5 * np.sin(t), nod=2.5 * np.sin(t - .8), rise=8 * np.sin(t), arms=self.wave(t, 1.3), glow=.4 + .2 * np.sin(t), sun=1 + .02 * np.sin(t))
    def cast(self, i, n):
        self_pose = self.pose; k = keys(i, (0, 1), (6, .82), (RELEASE, 1.3), (11, 1.24), (13, 1)); self.pose = lambda *a, **q: self_pose(*a, **{**q, 'sun': k})
        try: return Yaksha.cast(self, i, n)
        finally: del self.pose

class Archivist(Boss, be.Spirit):
    """Keeper of the rain records: silk saree, a mask of palm leaves, an iron stylus, and leaves that turn around her."""
    name = 'Archivist'; units = 340; tall = 1225; foot = (1610, 1408); cell = (1000, 900); pivot = (480, 650); soft = False; lift = 1.12; colours = 64; hover = 35
    SKIN = [(36, 18, 22), (92, 50, 38), (148, 90, 58), (196, 134, 88), (240, 190, 138)]; HAIR = [(12, 9, 14), (32, 24, 32), (64, 50, 58), (124, 104, 104)]
    SILK = [(18, 22, 44), (28, 48, 84), (40, 84, 122), (74, 134, 160), (140, 196, 204)]; CREAM = [(82, 58, 44), (150, 116, 82), (206, 176, 128), (240, 220, 176), (255, 248, 222)]; LEAF = [(70, 44, 26), (134, 92, 50), (190, 146, 86), (226, 192, 130), (248, 228, 176)]
    def __init__(self):
        be.Spirit.__init__(self); even = nd.median_filter(be.sheet[:, :2013].mean(2), 13) / 178     # evens out the dust on the spirit's arms
        for n, L in self.l.items():
            p, c = L.p, L.c; l = even[p[:, 1].astype(int), p[:, 0].astype(int)] if n != 'body' else c.mean(1) / 178; sandy = c[:, 0] > c[:, 2] + 6; gold = is_gold(c) & (np.abs(p[:, 0] - 1545) < 85) & (p[:, 1] < 605) & (p[:, 1] > 385) & (c[:, 0] - c[:, 2] > 90)
            hair = sandy & (p[:, 1] < 560) & ~gold; new = np.where(hair[:, None], ramp(l * .85 - .05, self.HAIR), ramp(l * 1.05, self.SKIN)); L.c = np.where(gold[:, None], c, new)
            if n == 'body': jewel = gold & (c[:, 0] > 120) & (c[:, 0] - c[:, 2] > 100)
            if n == 'body': L.a = np.where((p[:, 1] > 770) | ((p[:, 1] > 560) & sandy & ((p[:, 0] > 1690) | (p[:, 0] < 1490))), 0, L.a); L.a = np.where(hair, np.clip(L.a * 1.5, 0, 1), L.a)
            else: L.a = np.where(sandy & (L.a < .75), 0, np.clip(L.a * 1.3, 0, 1))
        keep = self.l['body']; gold = jewel
        self.jewel = Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); self.jewel.p, self.jewel.c, self.jewel.a = keep.p[gold], keep.c[gold], keep.a[gold]
        c = Canvas(1400, 380, 480, 1060); fold = .13 * np.sin((c.xx + c.yy * .12) / 9) + .07 * np.sin((c.xx - c.yy * .1) / 4.3)       # the saree's end, behind her
        tail = [(1668, 432), (1722, 452), (1762, 560), (1800, 720), (1838, 900), (1826, 1010), (1760, 990), (1742, 820), (1710, 640), (1676, 520)]; c.blob(c.mask(tail), self.CREAM, folds=fold, base=.42)
        c.blob(c.mask(tail) & (c.yy > 930 + (c.xx - 1760) * .3), GOLD, line=0, folds=.2 * np.sin(c.xx / 4)); self.back = c.layer()
        c = Canvas(1400, 380, 480, 1060); fold = .15 * np.sin((c.xx - 1580 + (c.yy - 700) * .05) / 10 * (1 + 300 / np.maximum(c.yy - 380, 200))) + .06 * np.sin(c.xx / 4 + c.yy / 40)
        c.blob(c.mask([(1482, 466), (1530, 486), (1572, 478), (1628, 446), (1674, 424), (1704, 446), (1692, 512), (1664, 588), (1600, 594), (1498, 588), (1468, 552), (1465, 522)]), self.SILK, base=.42)
        skirt = [(1486, 655), (1570, 672), (1662, 640), (1712, 740), (1758, 900), (1808, 1060), (1850, 1200), (1846, 1300), (1782, 1252), (1738, 1346), (1690, 1290), (1648, 1402), (1600, 1300), (1548, 1340), (1518, 1234), (1462, 1262), (1450, 1100), (1456, 930), (1468, 770)]; m = c.mask(skirt); c.blob(m, self.CREAM, folds=fold, base=.46, depth=60)
        inner = nd.distance_transform_edt(m); hem = m & (inner < 26) & (c.yy > 900); c.blob(hem, GOLD, line=0, folds=.22 * np.sin((c.xx + c.yy) / 5), base=.5, depth=12)
        pleat = c.mask([(1500, 680), (1556, 680), (1576, 860), (1594, 1080), (1612, 1300), (1560, 1310), (1516, 1210), (1490, 1000), (1486, 820)]); c.blob(pleat, self.SILK, folds=fold * 1.6, base=.45, line=5)
        c.blob(pleat & ((np.abs((c.yy - 760) % 150) < 16)), GOLD, line=0, base=.55)
        sash = c.mask([(1650, 424), (1712, 446), (1690, 530), (1620, 620), (1560, 690), (1490, 690), (1486, 650), (1540, 600), (1600, 530), (1636, 470)]); c.blob(sash, self.CREAM, folds=.12 * np.sin((c.xx + c.yy * .9) / 8), base=.5); inner = nd.distance_transform_edt(sash); c.blob(sash & (inner < 13), GOLD, line=0, base=.5, depth=8)
        c.blob(c.mask([(1482, 648), (1570, 668), (1664, 634), (1672, 672), (1572, 706), (1480, 688)]), GOLD, line=5, base=.5, depth=16)
        for x, y in ((1500, 672), (1530, 680), (1562, 686), (1596, 680), (1628, 668)): c.rod([(x, y, 7), (x + .1, y, 7)], [(60, 10, 26), (170, 30, 60), (250, 130, 140)], line=3, depth=6)
        self.dress = c.layer()
        c = Canvas(1400, 200, 260, 240)                     # the mask: strips of palm leaf with writing scratched into them, and two holes for the eyes
        for k in range(5):
            y = 246 + k * 32; x0, x1 = (1452, 1450, 1454, 1468, 1484)[k], (1566, 1580, 1582, 1572, 1548)[k]; m = c.mask([(x0, y), (x1, y - 7), (x1 + 4, y + 21), (x0 + 3, y + 29)], False); c.blob(m, self.LEAF, line=4, base=.56 - k * .02, depth=12, folds=.04 * np.sin(c.yy * 1.1))
            text = m & (np.abs(c.yy - (y + 11 - (c.xx - x0) * .06)) < 4.5) & (np.sin(c.xx * .9 + k) * np.sin(c.xx * .37 + k * 2) > .12) & (nd.distance_transform_edt(m) > 6); c.im.alpha_composite(c.flat(text, (92, 54, 30)))
        for x, y, w in ((1467, 327, 11), (1513, 322, 17)): c.blob(((c.xx - x) / w) ** 2 + ((c.yy - y + (c.xx - x) * -.12) / 9) ** 2 < 1, [(140, 30, 10), (255, 150, 40), (255, 244, 190)], line=5, base=.8, depth=5)
        for x, y in ((1590, 372), (1590, 392)): c.rod([(x, y, 10 if y < 380 else 13), (x, y + 2, 10 if y < 380 else 13)], GOLD, line=4, depth=8)
        c.rod([(1470, 236, 7), (1520, 214, 8), (1560, 216, 7)], GOLD, line=4, depth=6); self.mask = c.layer()
        c = Canvas(1380, 560, 480, 500)                     # the stylus, as long as a spear
        c.rod([(1588, 998, 2), (1606, 970, 9), (1650, 900, 8), (1786, 690, 8)], [(20, 20, 30), (62, 64, 80), (130, 134, 150), (222, 226, 236)], line=5, depth=8, base=.55); c.rod([(1776, 706, 13), (1800, 668, 17), (1822, 634, 3)], GOLD, line=5, depth=10)
        for x, y in ((1744, 756), (1756, 737), (1652, 897)): c.rod([(x - 9, y - 6, 6), (x + 9, y + 6, 6)], GOLD, line=4, depth=6)
        self.stylus = c.layer()
        c = Canvas(1380, 560, 480, 400); b = lambda x, y, w, s: [c.rod([(x - w, y + d - s, 6), (x + w, y + d + s, 6)], GOLD, line=4, depth=6) for d in (0, 14, 28)]; b(1722, 704, 20, 4); self.near_ring = c.layer(); c = Canvas(1380, 560, 480, 400); c.rod([(1440, 744, 6), (1468, 758, 6)], GOLD, line=4, depth=6); c.rod([(1434, 758, 6), (1462, 772, 6)], GOLD, line=4, depth=6); self.far_ring = c.layer()
        c = Canvas(-110, -30, 220, 60); m = c.mask([(-98, -17), (98, -17), (104, 0), (98, 17), (-98, 17), (-104, 0)], False); c.blob(m, self.LEAF, line=5, base=.6, depth=10)
        for y in (-8, 0, 8): c.im.alpha_composite(c.flat((np.abs(c.yy - y) < 2) & (np.abs(c.xx) < 84) & (np.sin(c.xx * .7 + y) * np.sin(c.xx * .29 + y) > .05), (96, 56, 32)))
        for x in (-46, 46): c.rod([(x, 0, 5), (x + .1, 0, 5)], [(60, 16, 20), (150, 40, 40)], line=0)
        self.leaf = c.layer()
    def leaves(self, t, spread, spin=1.):
        """Nine palm leaves on a tilted ring around her: (is it behind her, layer)."""
        out = []; L = self.leaf
        for k in range(9):
            a = TAU * k / 9 + t * spin; x, z = np.cos(a), np.sin(a); s = .8 + .24 * z; q = about(20 * np.sin(a * 2) - 12, (0, 0))(L.p * (s * (.45 + .55 * abs(z)), s)); out.append((z < 0, (q + (1590 + 330 * spread * x, 690 + 95 * spread * z - 60 * x), L.c * (.72 + .28 * (z + 1) / 2), L.a * 1.0)))
        return out
    def pose(self, t=0., lean=0., nod=0., rise=0., near=(0, 0), far=(0, 0), glow=0., wild=1., push=0., spread=1., turn_=0.):
        L = self.l; hips = np.array([1590, 760.]); turn, head = about(lean, hips, hips + (push, rise)), about(nod, (1570, 400))
        def base(p):
            hair = ease((p[:, 0] - 1600) / 380) * ease((640 - p[:, 1]) / 100); h = np.maximum(ease((430 - p[:, 1]) / 70), hair)[:, None]; w = ease((880 - p[:, 1]) / 160)[:, None]; q = turn(p * (1 - h) + head(p) * h) * w + (p + (push, rise)) * (1 - w)
            q[:, 1] += 30 * wild * hair * np.sin(p[:, 0] / 75 - t) + 10 * wild * hair * np.sin(p[:, 0] / 38 - 2 * t + p[:, 1] / 50); s = np.clip((p[:, 1] - 760) / 600, 0, 1.1); q[:, 0] += 40 * wild * s * np.sin(p[:, 1] / 150 - t) + push * s * -.5; return q
        def cloth(p):
            s = np.clip((p[:, 1] - 480) / 500, 0, 1.1); q = turn(p); q[:, 0] += s * 34 * wild * np.sin(p[:, 1] / 110 - t); q[:, 1] -= s * 14 * wild * np.sin(t); return q
        def arm(joints, turns):
            j = [np.array(q, float) for q in joints]; m1 = about(lean + turns[0], j[0], base(j[0][None])[0]); m2 = about(lean + sum(turns), j[1], m1(j[1][None])[0]); return (lambda p: limb(p, j, [m1, m2], base, 34)), m2
        far_, _ = arm(self.FAR, far); near_, grip = arm(self.NEAR, near); ring = self.leaves(turn_ + t / 3, spread); shift = np.array([push, rise]); part = lambda q, m, k=1.: (m(q.p), q.c * k, q.a)
        m = self.mask; eyes = np.clip(np.exp(-(((m.p - (1513, 322)) / (19, 11)) ** 2).sum(1)) + np.exp(-(((m.p - (1467, 327)) / (14, 11)) ** 2).sum(1)), 0, 1)[:, None] * min(glow, 1)
        return [(p + shift, c, a) for b, (p, c, a) in ring if b] + [part(self.back, cloth), part(L['far'], far_, .85), part(self.far_ring, far_), part(L['body'], base), part(self.dress, base), part(self.jewel, base), (turn(head(m.p)), m.c + (np.array([255, 246, 200.]) - m.c) * eyes, m.a), part(self.stylus, grip), part(L['near'], near_), part(self.near_ring, near_)] + [(p + shift, c, a) for b, (p, c, a) in ring if not b]
    def idle(self, i, n):
        t = TAU * i / n; return self.pose(t=t, lean=1.5 * np.sin(t), nod=2 * np.sin(t - .8), rise=10 * np.sin(t), near=(3 * np.sin(t - .6), 4 * np.sin(t - 1.2)), far=(4 * np.sin(t - .4), 5 * np.sin(t - 1)), glow=.3 + .2 * np.sin(t))
    def strike(self, i, n):         # stabs with the stylus
        k = lambda *p: keys(i, *p); z = (0, 0); R = RELEASE
        return self.pose(t=TAU * i / n, lean=k((0, 0), (6, 9), (R, -15), (11, -13), (13, 0)), nod=k((0, 0), (6, -6), (R, 8), (13, 0)), push=k((0, 0), (6, 60), (R, -110), (11, -96), (13, 0)), near=k((0, z), (6, (-24, -46)), (R, (58, 20)), (11, (54, 18)), (13, z)), far=k((0, z), (6, (30, 16)), (R, (-30, -20)), (13, z)), glow=k((0, .3), (6, 1), (13, .3)), wild=k((0, 1), (R, 1.8), (13, 1)), spread=k((0, 1), (6, .84), (R, 1.05), (13, 1)))
    def slam(self, i, n):           # lifts the leaves with both hands and brings them down
        k = lambda *p: keys(i, *p); z = (0, 0); R = RELEASE
        return self.pose(t=TAU * i / n, rise=k((0, 0), (6, -70), (7, -72), (R, 34), (11, 30), (13, 0)), nod=k((0, 0), (6, -10), (R, 10), (13, 0)), near=k((0, z), (6, (128, 40)), (7, (128, 40)), (R, (20, 10)), (13, z)), far=k((0, z), (6, (110, 40)), (7, (110, 40)), (R, (24, 10)), (13, z)), glow=k((0, .3), (6, 1), (13, .3)), wild=k((0, 1), (R, 1.7), (13, 1)), spread=k((0, 1), (6, .8), (R, 1.22), (11, 1.18), (13, 1)))
    def cast(self, i, n):           # the leaves spin and fly out
        k = lambda *p: keys(i, *p); z = (0, 0); R = RELEASE
        return self.pose(t=TAU * i / n, lean=k((0, 0), (6, 4), (R, -5), (13, 0)), nod=k((0, 0), (6, 8), (R, -9), (13, 0)), rise=k((0, 0), (6, 16), (R, -26), (13, 0)), near=k((0, z), (6, (20, 40)), (R, (-34, -40)), (11, (-32, -38)), (13, z)), far=k((0, z), (6, (-10, 20)), (R, (74, 30)), (11, (70, 28)), (13, z)), glow=k((0, .3), (R, 1.2), (13, .3)), wild=k((0, 1), (R, 1.8), (13, 1)), spread=k((0, 1), (6, .7), (R, 1.28), (11, 1.24), (13, 1)), turn_=k((0, 0), (13, TAU / 9 * 2)))
    def rage(self, i, n):
        t = TAU * i / n; return self.flash(self.pose(t=t, push=8 * (-1) ** i, rise=-30 + 8 * np.sin(t), nod=-12, near=(-30 + 5 * np.sin(t), -30), far=(60 + 5 * np.sin(t), 26), glow=1.2, wild=2, spread=1.15, turn_=TAU / 9 * i / n), .1 + .08 * np.sin(t))
    def defeat(self, i, n):         # she comes apart like loose pages
        t = .96 * (i + 1) / n; out = []; page = np.array([226, 192, 130.])
        for p, c, a in self.pose(t=t * 5, lean=8 * t, nod=16 * t, wild=1 + t, spread=1 + .15 * t):
            q, tt = shatter(p, max(0, t - .12) / .88, 8, 44, fall=0, wind=(90, -190), spread=.3, spin=200); m = np.clip(tt * 2.2, 0, 1)[:, None]; r = np.random.default_rng(6).uniform(0, 1, 997)[((p[:, 1] // 16) * 53 + p[:, 0] // 16).astype(int) % 997]; out.append((q, c * (1 - m) + page * m * (.55 + c.mean(1, keepdims=True) / 300), a * (r > tt ** 1.5 - .02)))
        return out

ALL = {b.name: b for b in (Yaksha, Archivist, Warden, Asura)}

def pack(boss, order, ims, cols=10):         # no wider than Unreal's largest texture
    name = boss.name; w, h = ims[0].size; cols = min(cols, 8192 // w); rows = -(-len(ims) // cols); big = Image.new('RGBA', (w * cols, h * rows)); frames = {}
    piv = {'x': boss.pivot[0] / w, 'y': boss.pivot[1] / h}; size = {'w': w, 'h': h}
    for k, ((a, i), im) in enumerate(zip(order, ims)):
        x, y = k % cols * w, k // cols * h; big.paste(im, (x, y))
        frames['%s_%s_%02d' % (name, a, i)] = {'frame': {'x': x, 'y': y, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': piv}
    big.quantize(256, method=Image.Quantize.FASTOCTREE, dither=0).convert('RGBA').save(os.path.join(OUT, name + '_Sheet.png')) if boss.soft else big.save(os.path.join(OUT, name + '_Sheet.png'))
    json.dump({'frames': frames, 'meta': {'app': 'build_bosses.py', 'image': name + '_Sheet.png', 'format': 'RGBA8888', 'size': {'w': big.width, 'h': big.height}, 'scale': '1', 'target': 'paper2d'}}, open(os.path.join(OUT, name + '_Sheet.paper2dsprites'), 'w'), indent=1)
    return {'cell': [w, h], 'pivot_px': list(boss.pivot), 'height': boss.units, 'hover': boss.hover, 'animations': {a: {'frames': n, 'fps': FPS, 'loop': a in LOOPS} for a, n in boss.frames.items()}}

def main(names):
    path = os.path.join(OUT, 'Boss_Animations.json')
    for name in names:
        b = ALL[name](); order, ims = b.build(); done = pack(b, order, ims); print(name, len(ims), 'frames of', ims[0].size)
        now = json.load(open(path)) if os.path.exists(path) else {}; now[name] = done      # read late: bosses can be built side by side
        json.dump({n: now[n] for n in [*ALL, *now] if n in now}, open(path, 'w'), indent=1)

if __name__ == '__main__': main(sys.argv[1:] or ALL)
