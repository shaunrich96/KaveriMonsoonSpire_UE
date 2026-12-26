"""Tools for drawing characters as real pixel art, in the style of the levels: see Art/Level/README.md.

A figure is made of parts, drawn from back to front at its real pixel size. A part is a shape and a ramp; it is lit from the upper left in
a few flat tones, and gets a dark violet line round it. Every frame is drawn anew from a pose, so limbs turn without broken pixels.
Points are (x, y) with 0, 0 on the floor between the feet, x to the right and y down. Figures face left.
"""
import json, math, multiprocessing, os, sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Level', 'source'))
from pixel_kit import PIXEL, ramp, rgb
TAU = math.tau
INK = rgb('2c1440')
sin, cos = math.sin, math.cos

# Ramps, darkest first. Shadows lean to violet and lights to yellow
GOLD = ramp('6b2f3f a8542f d98a2b f7c33c fff2a0'); BRASS = ramp('4f2a45 8a4a35 c47f2e eab542 fff0a8'); BRONZE = ramp('3d2447 6e3a48 a55f3f d6944a f6d183')
FIRE = ramp('b3224a ee4a2a ff8a1f ffcf3a fffbd0'); COLD = ramp('2f3fae 3f7fe8 5cc8ff b4f2ff ffffff'); VIOLET = ramp('3a1a78 6a2fc0 a259f0 d9a0ff fff0ff')
BONE = ramp('6b5478 a68f9c d8c5ac f6ead0 ffffff'); WOOD = ramp('3f2145 6b3547 985443 c47d4c e8ae68'); STONE = ramp('4a3c68 76668c a596a8 d2c6c2 f5efe0')
RED = ramp('5a1546 9c1f4c d6374a f56a4e ffb07a'); BLUE = ramp('24246e 2f4aa8 3a82d6 5fc0ee bff0ff'); TEAL = ramp('17355c 1c5f73 25957f 5cc98a c4f2a4'); GREEN = ramp('1f3355 2a5f4f 45934a 8cc748 def07c')
SKIN = ramp('4b2348 84404c b86b4c e09a62 ffd096'); HAIR = ramp('1c0f33 34204f 54376f 8a62a0'); WHITE = ramp('5f5a94 9a98c8 cfd2ea f4f5ff ffffff'); PINK = ramp('701c62 b03078 e8558e ff94a8 ffd6c8')
NIGHT = ramp('150a2b 2a164d 45277a 7146ae ab7fe0'); CLAY = ramp('4a1f3d 7f3a41 b1603f d9905a f6c78c')

def rot(p, a):
    c, s = cos(math.radians(a)), sin(math.radians(a)); p = np.asarray(p, float); return np.stack([p[..., 0] * c - p[..., 1] * s, p[..., 0] * s + p[..., 1] * c], -1)
class At:
    """A place and a turn, in degrees and clockwise on the screen. at(x, y) is where a point of the part comes to lie"""
    def __init__(self, x=0, y=0, turn=0, size=1., on=None):
        self.o = np.array([x, y], float) if on is None else on(x, y); self.a = turn + (on.a if on else 0); self.k = size * (on.k if on else 1)
    def __call__(self, x, y): return self.o + rot((x, y), self.a) * self.k
    def pts(self, ps): return [tuple(self(x, y)) for x, y in ps]
    def rods(self, ps): return [(*self(x, y), r * self.k) for x, y, r in ps]
def curve(p, closed=True, n=8):
    p = [np.array(q, float) for q in p]; q = []; N = len(p)
    for i in range(N if closed else N - 1):
        a, b, c, d = (p[i - 1], p[i], p[(i + 1) % N], p[(i + 2) % N]) if closed else (p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, N - 1)])
        for t in np.linspace(0, 1, n, endpoint=False): q.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    if not closed: q.append(tuple(p[-1]))
    return q
def two_bones(a, c, l1, l2, bend=1):
    """Where the elbow goes when the shoulder is at a and the hand wants to be at c. Returns elbow and hand"""
    a, c = np.array(a, float), np.array(c, float); d = c - a; r = max(math.hypot(*d), .01); far = min(r, (l1 + l2) * .999); far = max(far, abs(l1 - l2) + .01); u = d / r; h = a + u * far
    x = (l1 * l1 - l2 * l2 + far * far) / (2 * far); y = math.sqrt(max(l1 * l1 - x * x, 0)); return a + u * x + np.array([-u[1], u[0]]) * y * bend, h
def keys(i, *ks):
    """Eases between (frame, value) pairs. A value is a number or a tuple"""
    if i <= ks[0][0]: return ks[0][1]
    for (a, u), (b, v) in zip(ks, ks[1:]):
        if i <= b:
            t = (i - a) / (b - a); t = t * t * (3 - 2 * t); return tuple(p + (q - p) * t for p, q in zip(u, v)) if isinstance(u, tuple) else u + (v - u) * t
    return ks[-1][1]

class Fig:
    def __init__(self, w, h, ox=None, oy=None):
        self.w, self.h = w, h; self.ox = w // 2 if ox is None else ox; self.oy = h - 4 if oy is None else oy; self.rgb = np.zeros((h, w, 3), np.uint8); self.on = np.zeros((h, w), bool); self.last = self.on
        y, x = np.mgrid[0:h, 0:w]; self.x, self.y = x - self.ox + .5, y - self.oy + .5
    # shapes: true where the part is
    def oval(self, at, rx, ry, turn=0):
        c, s = cos(math.radians(turn)), sin(math.radians(turn)); u, v = self.x - at[0], self.y - at[1]; return ((u * c + v * s) / max(rx, .1)) ** 2 + ((v * c - u * s) / max(ry, .1)) ** 2 <= 1
    def rods(self, ps):
        """Circles (x, y, radius) joined up"""
        m = np.zeros((self.h, self.w), bool); ps = list(ps); ps = ps * 2 if len(ps) == 1 else ps
        for (x0, y0, r0), (x1, y1, r1) in zip(ps, ps[1:]):
            dx, dy = x1 - x0, y1 - y0; t = np.clip(((self.x - x0) * dx + (self.y - y0) * dy) / max(dx * dx + dy * dy, 1e-6), 0, 1); m |= np.hypot(self.x - x0 - dx * t, self.y - y0 - dy * t) <= r0 + (r1 - r0) * t
        return m
    def poly(self, ps, smooth=False):
        ps = curve(ps) if smooth else ps; k = 4; im = Image.new('L', (self.w * k, self.h * k)); ImageDraw.Draw(im).polygon([((x + self.ox) * k, (y + self.oy) * k) for x, y in ps], fill=255)
        return np.asarray(im.resize((self.w, self.h), Image.BOX)) > 127
    def tail(self, ps, r0, r1, n=8):
        """A curved rod through points, from radius r0 to r1"""
        q = curve(ps, False, n); return self.rods([(x, y, r0 + (r1 - r0) * i / (len(q) - 1)) for i, (x, y) in enumerate(q)])
    # putting them on
    def put(self, m, R, base=.5, depth=None, line=INK, flat=False, shade=None, power=.62):
        """A lit part. base: how light it is. shade: extra light for each pixel, such as folds or scales"""
        if not m.any(): return m
        if line is not None: k = nd.binary_dilation(m) & ~m; self.rgb[k] = line; self.on = self.on | k
        l = np.full(m.shape, base, float)
        if not flat:
            d = nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1]; depth = depth or max(d.max(), 1.5); h = np.sqrt(np.clip(1 - (1 - np.clip(d / depth, 0, 1)) ** 2, 0, 1)) * depth; h = nd.gaussian_filter(h, .8); gy, gx = np.gradient(h)
            n = 1 / np.sqrt(gx * gx + gy * gy + 1); l += power * ((gx * .55 + gy * .8) * n + (n - .8) * .35)
        if shade is not None: l = l + shade
        t = np.clip((l * len(R)).astype(int), 0, len(R) - 1); self.rgb[m] = np.array(R, np.uint8)[t][m]; self.on = self.on | m; self.last = m; return m
    def limb(self, ps, R, **k): return self.put(self.rods(ps), R, **k)
    def mark(self, m, c, inside=None): m = m & (self.last if inside is None else inside); self.rgb[m] = c; return m
    def over(self, m, c): self.rgb[m] = c; self.on = self.on | m
    def line(self, ps, c, inside=None, closed=False):
        im = Image.new('L', (self.w, self.h)); d = ImageDraw.Draw(im); q = [(math.floor(x + self.ox), math.floor(y + self.oy)) for x, y in ps]; d.line(q + q[:1] if closed else q, fill=255); m = np.asarray(im) > 0
        if inside is not None: m = m & inside
        self.over(m, c); return m
    def dot(self, p, c, w=1, h=1):
        x, y = math.floor(p[0] + self.ox), math.floor(p[1] + self.oy); self.rgb[max(y, 0):y + h, max(x, 0):x + w] = c; self.on[max(y, 0):y + h, max(x, 0):x + w] = True
    def ring(self, at, r, w, R, **k): return self.put(self.oval(at, r, r) & ~self.oval(at, r - w, r - w), R, **k)
    def flame(self, at, size, t, R=FIRE, lean=0.):
        """A flame that stands on a point: flat tongues inside one another"""
        for j, c in enumerate(R[1:]):
            s = size * (1 - j * .24); h = s * (1.9 + .28 * sin(t * 2 + j)); w = s * .52; q = [(at[0] + lean * h + s * .22 * sin(t + 1), at[1] - h), (at[0] + w * .9, at[1] - h * .42), (at[0] + w * .62, at[1]), (at[0] - w * .62, at[1]), (at[0] - w * .9 + s * .12 * sin(t), at[1] - h * .38)]
            if s > 1.1: self.over(self.poly(q, s > 4), c)
    def sun(self, at, r, t=0, R=FIRE, rays=12, long=.5):
        """A black sun with a burning rim and brass rays"""
        for k in range(rays):
            a = TAU * k / rays + t; l = r * (1 + long * (1 if k % 2 else .62)); self.put(self.poly([(at[0] + l * cos(a), at[1] + l * sin(a)), (at[0] + r * cos(a + 2.2 / rays), at[1] + r * sin(a + 2.2 / rays)), (at[0] + r * cos(a - 2.2 / rays), at[1] + r * sin(a - 2.2 / rays))]), GOLD, .75, flat=True)
        self.put(self.oval(at, r, r), [R[2]], flat=True); self.over(self.oval(at, r * .9, r * .9), R[3]); self.over(self.oval(at, r * .78, r * .78), NIGHT[0]); self.over(self.oval((at[0] - r * .12, at[1] - r * .14), r * .5, r * .5), NIGHT[1])
    def flash(self, c=(255, 255, 255), k=.55): self.rgb[self.on] = (self.rgb[self.on] * (1 - k) + np.array(c) * k).astype(np.uint8)
    def image(self): return Image.fromarray(np.dstack([self.rgb, self.on * np.uint8(255)]), 'RGBA')

def crumble(im, t, seed=1, cell=6, fall=60, burst=26, pivot=None):
    """Falls apart in square chunks, t from 0 to 1. The chunks drop to the floor and vanish one by one"""
    a = np.array(im); h, w = a.shape[:2]; out = np.zeros_like(a); rng = np.random.default_rng(seed); ox, oy = pivot or (w // 2, h - 4); ny, nx = h // cell + 1, w // cell + 1; r = rng.random((ny, nx, 3))
    for j in range(ny):
        for i in range(nx):
            c = a[j * cell:(j + 1) * cell, i * cell:(i + 1) * cell]
            if not c[..., 3].any(): continue
            start = .28 * r[j, i, 0]; u = max(0, (t - start) / (1 - start))
            if u > .55 + .45 * r[j, i, 1]: continue
            dx = (i * cell - ox) / max(w / 2, 1) * burst * u + (r[j, i, 2] - .5) * burst * u; dy = -burst * 1.2 * u * r[j, i, 1] + fall * u * u; x, y = round(i * cell + dx), round(min(j * cell + dy, oy - c.shape[0] + 1) if u else j * cell)
            if u > .5: c = c[1:-1, 1:-1]
            x0, y0 = max(0, x), max(0, y); x1, y1 = min(w, x + c.shape[1]), min(h, y + c.shape[0])
            if x1 > x0 and y1 > y0: c = c[y0 - y:y1 - y, x0 - x:x1 - x]; m = c[..., 3] > 0; out[y0:y1, x0:x1][m] = c[m]
    return Image.fromarray(out, 'RGBA')

class Creature:
    """name, size of the drawing cell and pose(**) are set by each creature; the moves are made of poses"""
    name = ''; cell = (80, 70); pivot = None; frames = {'Idle': 8, 'Move': 8, 'Attack': 14, 'Hit': 5, 'Defeat': 9}; fps = {'Idle': 10, 'Move': 12, 'Attack': 20, 'Hit': 16, 'Defeat': 20}; loops = ('Idle', 'Move', 'Rage'); chunk = 5; pixel = PIXEL
    def fig(self): return Fig(*self.cell, *(self.pivot or (self.cell[0] // 2, self.cell[1] - 6)))
    def pose(self, **k): raise NotImplementedError
    def idle(self, i, n): return self.pose(t=TAU * i / n)
    def move(self, i, n): return self.pose(t=TAU * i / n, walk=1)
    def hit(self, i, n): f = self.pose(t=0, hurt=1 - i / n); f.flash(k=.75 if i == 0 else .35 if i == 1 else 0); return f
    def defeat(self, i, n):
        t = i / (n - 1) * .97; f = self.pose(t=0, hurt=1.); f.flash(k=.7 if i == 0 else 0); return crumble(f.image(), t, 3, self.chunk, 46, 22, (f.ox, f.oy))
    def frame(self, move, i): f = getattr(self, move.lower())(i, self.frames[move]); return f.image() if isinstance(f, Fig) else f
    def build(self):
        order = [(m, i) for m, n in self.frames.items() for i in range(n)]; ims = [self.frame(m, i) for m, i in order]; f = self.fig(); b = np.array([im.getbbox() for im in ims if im.getbbox()]); W, H = self.cell; x0, y0 = b[:, :2].min(0); x1, y1 = b[:, 2:].max(0)
        if x0 == 0 or y0 == 0 or x1 == W or y1 == H: print('  %s touches the edge of its cell: %s' % (self.name, tuple(map(int, (x0, y0, x1, y1)))))
        x0, y0, x1, y1 = int(max(x0 - 1, 0)), int(max(y0 - 1, 0)), int(min(x1 + 1, W)), int(min(max(y1, f.oy) + 1, H)); return order, [im.crop((x0, y0, x1, y1)) for im in ims], (f.ox - x0, f.oy - y0)

def pack(c, out, tool, cols=8):
    """The sheet, its description for Unreal's Paper2D importer, and what Enemy_Animations.json or Boss_Animations.json says about it"""
    order, ims, piv = c.build(); K = c.pixel; w, h = (v * K for v in ims[0].size); rows = -(-len(ims) // cols); big = Image.new('RGBA', (w * cols, h * rows)); frames = {}; size = {'w': w, 'h': h}; p = {'x': piv[0] * K / w, 'y': piv[1] * K / h}
    for k, ((a, i), im) in enumerate(zip(order, ims)):
        x, y = k % cols * w, k // cols * h; big.paste(im.resize((w, h), Image.NEAREST), (x, y)); frames['%s_%s_%02d' % (c.name, a, i)] = {'frame': {'x': x, 'y': y, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': p}
    big.save(os.path.join(out, c.name + '_Sheet.png'), optimize=True)
    json.dump({'frames': frames, 'meta': {'app': tool, 'image': c.name + '_Sheet.png', 'format': 'RGBA8888', 'size': {'w': big.width, 'h': big.height}, 'scale': '1', 'target': 'paper2d'}}, open(os.path.join(out, c.name + '_Sheet.paper2dsprites'), 'w'), indent=1)
    print(c.name, 'cell', ims[0].size, 'sheet', big.size); return {'cell': [w, h], 'pivot_px': [piv[0] * K, piv[1] * K], 'animations': {a: {'frames': n, 'fps': c.fps[a], 'loop': a in c.loops} for a, n in c.frames.items()}}

def _pack(job): cls, out, tool = job; return cls.name, pack(cls(), out, tool)
def build_all(all_, out, listing, tool):
    """Builds the named creatures side by side, or all of them"""
    path = os.path.join(out, listing)
    with multiprocessing.Pool() as pool: done = pool.map(_pack, [(all_[n], out, tool) for n in sys.argv[1:] or list(all_)], 1)
    now = json.load(open(path)) if os.path.exists(path) else {}; now.update(done); json.dump(now, open(path, 'w'), indent=1)
