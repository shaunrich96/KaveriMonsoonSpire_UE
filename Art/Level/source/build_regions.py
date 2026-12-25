"""Paints the nine regions above the temple, and the traps of all ten, and packs one sprite sheet for each region.

Uses the brushes of build_level.py, which paints the temple itself. Colours and materials of a region are in REGIONS,
its scenery is in the functions named after it. One pixel is one Unreal unit; a block is 100 x 100.
Run: python3 build_regions.py [region ...]
"""
import json
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation
from build_level import (CLAY, GOLD, STONE, WATER, WOOD, MIDDLE, FOOT, TOP, bevel, courses, greenery, lamp, noise,
                         outline, over, paint, parapet, pillar, ramp, shrine, shrink, stone, turned, wall)

FAR_W, FAR_H, FOOT_ROW = 2400, 1400, 990            # the far picture, and the row that lies level with the floor
NEAR_W, NEAR_TOP, NEAR_H = 1648, 1050, 1100         # the near one repeats; NEAR_TOP is the height of its top above the floor blocks
GROUND = NEAR_TOP - 50                              # its row that lies on the floor

IRON = ramp('15171c', '2a2f38', '464e5a', '6b7583', '9aa5b1', 'd6dee4')
LEAF = ramp('0d2417', '17402a', '22603a', '378148', '5da554', '9acb6c')
BAMBOO = ramp('2a2410', '51461e', '7d6d2e', 'a8954a', 'cdbb6c', 'ece0a0')
EMBER = ramp('2a0a10', '5e1414', 'a32a16', 'e0561b', 'ffa033', 'ffe58a')
MOON = ramp('1b1838', '2f2c5e', '4b4d8c', '7480b8', 'aebbe0', 'eef4ff')
CRYSTAL = ramp('0b2a3c', '10526a', '1a8a98', '3cc4bc', '92f0dc', 'effff8')
SPICE = ramp('3b1408', '74270d', 'b34a12', 'd97b1e', 'f0ae3a', 'ffdd84')
THORN = ramp('1a1210', '33241c', '54402c', '7c6340', 'a88f5c', 'd9c48e')

REGIONS = {
    #            stone of the blocks, trim of the floor, metal of spikes and traps, tint of a pit, drifting specks
    'Temple':   (STONE, STONE, IRON, (.55, .75, .8), (214, 196, 150)),
    'Bazaar':   (ramp('1d1016', '3a2024', '5f3630', '88523e', 'b0744f', 'd29c68', 'f0cd94'), SPICE, BAMBOO, (.75, .5, .55), (255, 190, 90)),
    'Jungle':   (ramp('120f0c', '211b14', '35291d', '4c3c29', '665238', '83704c', 'a8976a'), LEAF, THORN, (.45, .7, .5), (170, 214, 226)),
    'Aqueduct': (ramp('10181f', '1d2b35', '304551', '486370', '64828c', '89a6a9', 'bcd2cc'), WATER, IRON, (.5, .8, .95), (190, 232, 236)),
    'Grove':    (ramp('24160f', '452b1b', '6e482b', '99693d', 'c08f56', 'dfb67a', 'f8e2ae'), LEAF, BAMBOO, (.85, .65, .5), (255, 240, 170)),
    'Library':  (ramp('150f1a', '281c2c', '41303f', '5f4751', '806264', 'a78879', 'd6bb9a'), WOOD, GOLD, (.6, .5, .8), (236, 214, 160)),
    'Mine':     (ramp('0c0d13', '181b25', '272c39', '3b4250', '535c69', '747e87', 'a5aeae'), CRYSTAL, CRYSTAL, (.45, .55, .8), (120, 240, 226)),
    'Palace':   (ramp('24090f', '45131a', '6d2024', '963a30', 'bb6243', 'd99463', 'f6d29c'), GOLD, GOLD, (.8, .45, .5), (255, 214, 120)),
    'Spire':    (ramp('16142c', '272549', '3e3d6a', '5b5c8c', '7f84ae', 'aab2d0', 'dde5f2'), MOON, MOON, (.55, .55, .95), (236, 240, 255)),
    'Core':     (ramp('0a0709', '181014', '291a1d', '3e282a', '573b38', '75534a', '9c7663'), EMBER, EMBER, (.9, .35, .25), (255, 150, 60)),
}

# --- brushes ---
def grid(h, w): return np.mgrid[0:h, 0:w]
def blank(h, w): return np.zeros((h, w, 4))
def smooth(w, scale, seed): return noise(1, w, scale, seed, 4)[0]
def tint(a, f): b = a.copy(); b[..., :3] = np.clip(b[..., :3] * np.array(f), 0, 255); return b
def mist(a, colour, amount): b = a.copy(); b[..., :3] = b[..., :3] * (1 - amount) + np.array(colour) * amount; return b
def flip(a): return a[:, ::-1]
def resize(a, w, h): return np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).resize((int(w), int(h)), Image.NEAREST)).astype(float)
def loop(w, scale, seed):
    """Noise that meets itself after w pixels"""
    n = smooth(w * 2, scale, seed); t = np.linspace(0, 1, w); return n[:w] * t + n[w:w * 2] * (1 - t)

def wrap(base, top, x, y):
    """Puts a piece on a picture that repeats"""
    for at in (-base.shape[1], 0, base.shape[1]): over(base, top, int(x) + at, int(y))

def glow(img, cx, cy, radius, colour, strength=62):
    """Light in seven steps, laid over what is there, or see-through where nothing is"""
    H, W = img.shape[:2]; y0, y1 = max(0, cy - 3 * radius), min(H, cy + 3 * radius); y, x = np.mgrid[y0:y1, 0:W]
    dx = np.abs(x - cx); dx = np.minimum(dx, W - dx); g = np.floor(np.exp(-((dx ** 2 + (y - cy) ** 2) / (2. * radius ** 2))) * 7) / 7
    part = img[y0:y1]; a = g ** 1.6 * strength / 255; empty = part[..., 3] < 1
    part[..., :3] = np.where(empty[..., None], np.array(colour), part[..., :3] * (1 - a[..., None]) + np.array(colour) * a[..., None])
    part[..., 3] = np.where(empty, a * 255, part[..., 3])

def sky(pal, seed, top=0, bottom=FOOT_ROW, clouds=None, puffs=.42, at=520, spread=190.):
    y, x = grid(FAR_H, FAR_W); img = paint(np.clip((y - top) / (bottom - top), 0, 1) + noise(FAR_H, FAR_W, 200, seed) * .12, pal, .05, seed)
    if clouds is not None:
        p = noise(FAR_H, FAR_W, 190, seed + 4, 5) + .5 * np.exp(-((y - at) / spread) ** 2) - puffs
        for level, c in zip((0, .1, .2), clouds): img[p > level, :3] = c
    return img

def disc(img, cx, cy, r, colour, rim=None):
    y, x = grid(*img.shape[:2]); d = np.hypot(x - cx, y - cy); img[d < r, :3] = colour
    if rim is not None: img[(d < r) & (d > r - 6), :3] = rim

def ridge(img, base, height, scale, seed, pal, haze=None, amount=0., rough=6):
    """Hills or a line of treetops: lighter along the crest"""
    H, W = img.shape[:2]; top = base - (loop(W, scale, seed) + .5) * height - np.abs(loop(W, rough, seed + 1)) * rough * 2.5
    y, x = grid(H, W); d = y - top; v = np.clip(.8 - d / (height * 1.3), .12, .85) + noise(H, W, max(rough * 2, 8), seed + 2) * .35
    a = paint(v, pal, .2, seed); a[..., 3] = (d > 0) * 255.; over(img, mist(a, haze, amount) if haze is not None else a)

def shape(h, w, pts): m = Image.new('1', (w, h)); ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=1); return np.array(m)

def slab(h, w, pal, seed, base=.55, crack=1): return paint(stone(h, w, seed, base, crack), pal, seed=seed)

def leaves(h, w, seed, pal=LEAF, count=None, size=(9, 20), spots=None):
    """A clump of leaves, dark inside and light on top. `spots` are its middles and radii, else it fills the picture"""
    r = np.random.default_rng(seed); im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); spots = spots or [(w / 2, h / 2, w * .42, h * .4)]
    count = count or int(sum(a * b for _, _, a, b in spots) / 26)
    for i in range(count):
        cx, cy, rx, ry = spots[r.integers(len(spots))]; t, q = r.random() * 6.283, np.sqrt(r.random()); x, y = cx + np.cos(t) * q * rx, cy + np.sin(t) * q * ry
        s = r.uniform(*size); lit = (i / count) * .62 + .22 * (cy - y) / ry + r.normal(0, .1); c = pal[int(np.clip(lit * len(pal), 0, len(pal) - 1))]
        a = r.uniform(.2, 2.9); dx, dy = np.cos(a) * s, np.sin(a) * s * .7; nx, ny = -dy * .32, dx * .32
        d.polygon([(x - dx / 2, y - dy / 2), (x + nx, y + ny), (x + dx / 2, y + dy / 2), (x - nx, y - ny)], fill=tuple(int(k) for k in c) + (255,))
    return np.array(im).astype(float)

def vine(h, seed, pal=LEAF, w=40):
    r = np.random.default_rng(seed); im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); k = r.random() * 6; x = lambda y: w / 2 + np.sin(y / 37 + k) * 7
    d.line([(x(y), y) for y in range(0, h, 4)], fill=tuple(int(c) for c in pal[1]) + (255,), width=3)
    for y in range(6, h, 9):
        s = r.choice((-1, 1)); c = tuple(int(q) for q in pal[r.integers(2, len(pal) - 1)]) + (255,); d.polygon([(x(y), y), (x(y) + s * 8, y - 3), (x(y) + s * 15, y + 6), (x(y) + s * 6, y + 6)], fill=c)
    return np.array(im).astype(float)

def trunk(h, w, profile, pal, seed, lean=0., rings=0):
    """A tree trunk from its half-widths. It leans `lean` pixels over its height"""
    img, u = turned(h, w, profile, pal, seed, .5); y, x = grid(h, w); bark = np.sin(x * .55 + noise(h, w, 26, seed + 3) * 14) * .1
    if rings: bark += ((y + 5 * np.sqrt(np.clip(1 - u ** 2, 0, 1))) % rings < 3) * -.3
    half = paint(.62 + .3 * np.cos((u + .45) * 1.7) - .3 + bark + noise(h, w, 14, seed) * .2, pal, .2, seed); half[..., 3] = img[..., 3]
    if not lean: return half
    pad = int(abs(lean)) + 2; out = blank(h, w + pad)
    for i in range(h): s = int(abs(lean) * (1 - i / h) ** 1.6) if lean > 0 else int(pad - abs(lean) * (1 - i / h) ** 1.6); out[i, s:s + w] = half[i]
    return out

def fronds(size, seed, pal=LEAF, count=11):
    """The crown of a coconut palm: arching ribs with hanging leaflets"""
    r = np.random.default_rng(seed); S = size * 2; im = Image.new('RGBA', (S, S)); d = ImageDraw.Draw(im); c = S / 2
    order = np.linspace(-.35, np.pi + .35, count); r.shuffle(order)
    for i, a in enumerate(order):
        L = size * r.uniform(.8, .97); tip = (c + np.cos(a) * L, c - np.sin(a) * L * .45 + L * .42); mid = (c + np.cos(a) * L * .55, c - np.sin(a) * L * .72 - L * .1)
        pts = [((1 - t) ** 2 * c + 2 * t * (1 - t) * mid[0] + t * t * tip[0], (1 - t) ** 2 * c + 2 * t * (1 - t) * mid[1] + t * t * tip[1]) for t in np.linspace(0, 1, 26)]
        shade = 1 + int(3 * i / count)
        for k, (x, y) in enumerate(pts[2:]):
            ln = size * .3 * np.sin(np.pi * min(1, (k + 4) / 27)) + 4; q = tuple(int(v) for v in pal[min(len(pal) - 1, shade + (k % 3 == 0))]) + (255,)
            for s in (-1, 1): d.line([(x, y), (x + s * ln * .42 + np.cos(a) * ln * .4, y + ln * (.75 if s * np.cos(a) > 0 else .95))], fill=q, width=3)
        d.line(pts, fill=tuple(int(v) for v in pal[min(len(pal) - 1, shade + 1)]) + (255,), width=3)
    for k in range(5): x, y = c - 16 + k * 8, c + 6 + (k % 2) * 8; d.ellipse([x - 8, y - 8, x + 8, y + 9], fill=(74, 52, 28, 255)); d.ellipse([x - 5, y - 6, x + 1, y], fill=(140, 104, 56, 255))
    return np.array(im).astype(float)

def palm(h, seed, size=150, lean=60, leaf=LEAF):
    t = trunk(h, 44, [(0, 10), (h * .7, 13), (h - 30, 16), (h, 21)], WOOD, seed, lean, 17); f = fronds(size, seed, leaf); out = blank(h + size, size * 2 + abs(lean) + 40)
    over(out, t, size - 20, size)
    x = size - 20 + 22 + (abs(lean) if lean > 0 else 0); over(out, f, x - size, 0); return out

def column(h, pal, seed, w=96, metal=None):
    """A turned pillar: foot, ringed shaft and a spreading capital"""
    k = w / 96; prof = [(0, 46 * k), (22, 46 * k), (24, 36 * k), (50, 26 * k), (56, 30 * k), (64, 30 * k), (68, 21 * k), (h * .5 - 14, 23 * k), (h * .5 - 12, 28 * k), (h * .5 + 12, 28 * k), (h * .5 + 14, 23 * k), (h - 66, 24 * k), (h - 62, 31 * k), (h - 46, 31 * k), (h - 42, 38 * k), (h - 18, 38 * k), (h - 16, 46 * k), (h, 46 * k)]
    img, u = turned(h, w, prof, pal, seed, .58); y, x = grid(h, w)
    for z in (23, 57, 67, h * .5 - 13, h * .5 + 13, h - 64, h - 44, h - 17): img[np.abs(y - z) < 1.6, :3] *= .45
    if metal is not None:
        g, _ = turned(h, w, prof, metal, seed + 1, .66)
        for a, b in ((57, 66), (h * .5 - 12, h * .5 + 12), (h - 61, h - 46)): m = (y > a) & (y < b); img[m] = g[m]
    return outline(img)

def gateway(h, w, pal, seed, depth=26, metal=None):
    """A wall w wide with an opening down to its foot, closed at the top by stepped stones as in old temple halls"""
    y, x = grid(h, w); c = (x - w / 2 + .5); half = w / 2 - depth; rise = half * .22
    steps = np.clip(np.ceil((34 + rise * 4 - y) / rise), 0, 4); hole = (y > 34) & (np.abs(c) < half * (1 - .17 * steps))
    img = blank(h, w)
    for i in range(0, h, 100): over(img, np.concatenate([paint(wall((seed + i // 100 * 3 + j) % 6 + 1), pal, seed=i + j) for j in range(-(-w // 100))], 1)[:, :w], 0, i)
    rim = binary_dilation(hole, iterations=11) & ~hole; img[rim] = paint(.7 - .3 * (c > 0) + noise(h, w, 8, seed) * .3, pal if metal is None else metal, seed=seed)[rim]; img[binary_dilation(rim) & ~rim & ~hole, :3] = pal[0]
    img[hole] = 0; return img

def lantern(colour, seed=1, drop=90):
    """A paper lamp on a string"""
    pal = np.array([[v * f for v in colour] for f in (.3, .5, .72, .9, 1, 1.15)]).clip(0, 255); b, u = turned(48, 44, [(0, 9), (4, 14), (14, 21), (32, 21), (43, 13), (47, 8)], pal, seed, .8)
    b[:, :, :3] *= np.where(np.abs((np.arange(44) - 21.5)[None, :]) % 9 < 1.2, .7, 1)[..., None]; img = blank(drop + 48 + 16, 44); img[:drop, 21:23] = (40, 24, 20, 255); over(img, outline(b), 0, drop)
    for i in range(16): img[drop + 48 + i, 18:26:3] = (*pal[3], 255)
    return img

def cloth(w, h, colours, seed, scallop=0, sag=0):
    """Striped or draped cloth, lit in folds, with a scalloped hem"""
    y, x = grid(h, w); k = (x // max(1, w // 9)) % len(colours); fold = np.sin(x / 7. + noise(h, w, 40, seed) * 3) * .1 - y / h * .22
    img = np.dstack([np.array(colours, float)[k] * (np.floor((1 + fold + noise(h, w, 10, seed) * .15) * 9) / 9)[..., None], np.full((h, w), 255.)])
    top = sag * (1 - ((x - w / 2) / (w / 2)) ** 2); hem = h - 1 - scallop * (1 - np.abs(np.sin(np.pi * x / max(1, 2 * scallop))))
    img[(y < top) | (y > hem)] = 0; img[..., :3] = img[..., :3].clip(0, 255); return outline(img, (40, 16, 24))

def garland(w, sag, seed, pal=SPICE):
    """Marigolds on a string between two posts"""
    img = blank(sag + 26, w); r = np.random.default_rng(seed); y, x = grid(14, 14); d = np.hypot(x - 6.5, y - 6.5)
    for px in range(0, w, 9): f = blank(14, 14); f[d < 7] = (*pal[r.integers(2, 4)], 255); f[np.hypot(x - 5, y - 5) < 3.4] = (*pal[r.integers(4, 6)], 255); t = px / w; over(img, f, px - 3, int(sag * 4 * t * (1 - t)))
    return img

def crystal(h, w, seed, pal=CRYSTAL, count=5):
    """A cluster of faceted shards that grow from one foot"""
    r = np.random.default_rng(seed); im = Image.new('RGBA', (w, h)); d = ImageDraw.Draw(im); col = lambda i: tuple(int(v) for v in pal[i]) + (255,)
    for i, a in enumerate(sorted(np.linspace(-.62, .62, count), key=lambda v: -abs(v))):
        L = h * (1 - abs(a) * .75) * r.uniform(.8, .97); b = w * r.uniform(.07, .11); fx, fy = w / 2 + a * w * .28, h; tx, ty = fx + np.sin(a) * L * .55, h - np.cos(a * .7) * L; nx, ny = np.cos(a) * b, np.sin(a) * b * .5; sx, sy = fx + (tx - fx) * .74, fy + (ty - fy) * .74
        d.polygon([(fx - nx, fy), (sx - nx, sy - ny), (tx, ty), (sx, sy)], fill=col(4 if i % 2 else 3)); d.polygon([(fx, fy), (sx, sy), (tx, ty), (sx + nx, sy + ny), (fx + nx, fy)], fill=col(2)); d.polygon([(sx - nx, sy - ny), (tx, ty), (sx, sy)], fill=col(5)); d.line([(fx, fy), (sx, sy), (tx, ty)], fill=col(4), width=2)
    return outline(np.array(im).astype(float), tuple(pal[0]))

def books(h, w, seed):
    """Shelves of palm-leaf books: long bundles between boards, tied with cord, some wrapped in cloth"""
    r = np.random.default_rng(seed); img = tint(paint(.18 + noise(h, w, 20, seed) * .15, WOOD, seed=seed), .8); cloths = (SPICE, ramp('2a0d18', '5a1a2c', '8c2f3e', 'b85a54', 'd98f76'), ramp('0f2430', '1c4650', '2f6d72', '5a9a92', '98c8b4'), THORN, BAMBOO)
    for top in range(0, h, 74):
        x = 8
        while x < w - 30:
            bw = int(min(r.integers(46, 104), w - 8 - x)); z = top + 62
            for _ in range(r.integers(1, 4)):
                bh = int(r.integers(12, 20)); pal = cloths[r.integers(len(cloths))]
                if z - bh < top + 6: break
                b = paint(.5 + bevel(bh, bw, 3) + noise(bh, bw, 7, int(r.integers(999))) * .25 - (np.arange(bh)[:, None] % 4 == 3) * .12, pal, .1, 1); b[:, [int(bw * .28), int(bw * .72)], :3] = (226, 196, 140); over(img, outline(b), x, z - bh); z -= bh
            x += bw + int(r.integers(3, 16))
        over(img, slab(12, w, WOOD, seed + top, .7, 0), 0, top + 62)
    for x in (0, w - 9): over(img, slab(h, 9, WOOD, seed + 5, .75, 0), x, 0)
    return outline(img)

def gopuram(k=1.):
    """The temple's gateway tower with its tiers and brass pots, to stand far away"""
    s = shrine(); parts = [shrink(s[:312], int(200 * k), int(156 * k))]; tier = s[0:118]
    for i in range(1, 6): f = k * .83 ** i; parts.append(shrink(tier, int(200 * f), int(59 * f ** .7 * k ** .3)))
    out = blank(sum(p.shape[0] for p in parts) + int(60 * k), int(200 * k) + 2); y = out.shape[0]
    for p in parts: y -= p.shape[0]; over(out, p, (out.shape[1] - p.shape[1]) // 2, y)
    for i in range(5): f, _ = turned(int(34 * k), int(12 * k), [(0, .6), (12 * k, 1), (15 * k, 5 * k), (25 * k, 5 * k), (28 * k, 3), (34 * k, 5 * k)], GOLD, 5); over(out, f, int(out.shape[1] / 2 + (i - 2) * 13 * k - 6 * k), y - int(30 * k))
    return out

def rows(img, piece, y, step, start=0):
    for x in range(start - piece.shape[1], img.shape[1], step): over(img, piece, x, y)

def sheen(img, top, pal, seed):
    """Water from a row down, with level glints"""
    H, W = img.shape[:2]; h = H - top; y, x = grid(h, W); v = .5 + noise(h, W, 60, seed) * .1 - y / h * .4; r = np.random.default_rng(seed)
    for _ in range(h * W // 2600): a, b, n = r.integers(0, h), r.integers(0, W), r.integers(14, 90); v[a:a + 2, b:b + n] += r.choice((-.18, .16, .3))
    over(img, paint(v, pal, .08, seed), 0, top)

def falls(h, w, seed, pal=WATER):
    """Falling water, and the spray at its foot"""
    y, x = grid(h, w); r = np.random.default_rng(seed); lines = r.random(w); v = .62 + (lines[None, :] - .5) * .5 + np.sin(y / 23. + lines[None, :] * 40) * .12 + noise(h, w, 9, seed) * .2; img = paint(v, np.concatenate([pal[2:], [(226, 246, 242)]]), .1, seed)
    img[np.abs(x - w / 2 + .5) > w / 2 - 2 - noise(h, w, 10, seed + 2) * 8, 3] = 0; return img

# --- scenery: what lies far away, and what stands just behind her ---
def bazaar():
    dusk = ramp('2b2350', '4a2f68', '7c3f72', 'b85a6a', 'e88a5c', 'f8bd72'); far = sky(dusk, 11, 100, 900, ((150, 72, 112), (206, 108, 104), (240, 156, 112)), .5, 430)
    disc(far, 1800, 640, 96, (255, 214, 140), (255, 236, 180)); over(far, mist(gopuram(1.25), (190, 96, 104), .62), 420, 190); over(far, mist(gopuram(.8), (190, 96, 104), .7), 1480, 440)
    tile = ramp('2c0f1c', '541d26', '86332c', 'b1502f', 'd8783c'); r = np.random.default_rng(4)
    for layer, (base, haze) in enumerate(((760, .45), (870, .2), (990, 0.))):       # tiled roofs that step down to the street
        x = -60 - layer * 70
        while x < FAR_W:
            w, h = int(r.integers(190, 330)), int(r.integers(130, 250)); house = blank(h + 90, w + 60); over(house, tint(slab(h, w, REGIONS['Bazaar'][0], int(r.integers(99)), .45), (.8, .7, .8)), 30, 90)
            y, q = grid(90, w + 60); m = y > np.abs(q - (w + 60) / 2) * 90 / ((w + 60) / 2) * .92; roof = paint(.62 - (y % 14 > 10) * .3 - (q % 12 > 9) * .14 - (q > w / 2 + 30) * .16, tile, .15, layer); roof[..., 3] = m * 255; over(house, outline(roof), 0, 0)
            for k in range(w // 74): over(house, np.concatenate([np.full((40, 26, 3), (255, 196, 96) if r.random() < .7 else (70, 34, 52)), np.full((40, 26, 1), 255)], 2), 54 + k * 72, 116 + (k % 2) * 6)
            over(far, mist(outline(house), (190, 96, 104), haze), x, base - h - 90); x += int(w * r.uniform(.8, 1.05))
    for i in range(3): rows(far, garland(400, 60, i), 560 + i * 110, 400, i * 130)
    over(far, tint(np.concatenate([paint(wall(i % 6 + 1), REGIONS['Bazaar'][0], seed=i) for i in range(24)], 1), .7), 0, FOOT_ROW); far[FOOT_ROW + 100:, :, :3] = (44, 24, 34)

    near = blank(NEAR_H, NEAR_W); r = np.random.default_rng(9); pairs = (((196, 58, 44), (246, 224, 176)), ((226, 142, 30), (150, 40, 60)), ((28, 122, 122), (244, 214, 150)), ((150, 48, 104), (246, 186, 66)))
    for i, colours in enumerate(pairs):
        x = i * 412 + 26; w = 330; back = tint(slab(250, w - 30, WOOD, 20 + i, .3, 3), .62); over(near, back, x + 15, GROUND - 250)
        for z in (92, 170): over(near, slab(12, w - 34, WOOD, i + z, .7, 0), x + 17, GROUND - z)
        for k in range(8):                                                           # brass pots and sacks of spice
            brass, _ = turned(40, 34, [(0, 8), (4, 11), (8, 8), (14, 14), (26, 16), (39, 9)], GOLD if (k + i) % 3 else CLAY, k); over(near, tint(outline(brass), .92), x + 24 + k * 36, GROUND - (170 if k % 2 else 92) - 40)
        for k in range(4):
            heap, _ = turned(62, 74, [(0, 1), (22, 27), (24, 32), (40, 36), (61, 30)], (SPICE, ramp('4a0f0c', '8a1f14', 'c43a1c', 'e8662a'), BAMBOO, ramp('2c3a10', '54701c', '86a32e', 'bcd05a'))[(k + i) % 4], k + 7); heap[24:, :, :3] = heap[24:, :, :3] * .35 + np.array((150, 116, 78)) * .55; over(near, outline(heap), x + 18 + k * 76, GROUND - 60)
        for px in (x, x + w - 14): over(near, outline(slab(400, 14, WOOD, px, .6, 1)), px, GROUND - 400)
        roof = cloth(w + 50, 104, colours, i, 18); over(near, roof, x - 25, GROUND - 424); over(near, garland(w, 34, i), x, GROUND - 334)
        wrap(near, lantern(((255, 170, 60), (255, 96, 70), (255, 206, 110), (238, 120, 170))[i], i, 60 + i * 14), x + w + 20, GROUND - 520); glow(near, (x + w + 42) % NEAR_W, GROUND - 520 + 84 + i * 14, 40, (255, 170, 84), 70)
    rope = blank(10, NEAR_W); rope[2:6] = (54, 30, 30, 255); over(near, rope, 0, GROUND - 524)
    for i in range(8): wrap(near, cloth(44, 66, (pairs[i % 4][0], pairs[i % 4][0]), i), 30 + i * 206, GROUND - 520)
    return far, near

def jungle():
    far = sky(ramp('4a6f6c', '5f8880', '7aa294', '9bbca6', 'bdd3b8'), 21, 100, 800, ((150, 180, 170), (174, 200, 186), (196, 216, 200)), .5, 330); fog = (150, 182, 164)
    for i, (base, height, amount) in enumerate(((620, 260, .72), (740, 260, .52), (860, 230, .32))): ridge(far, base, height, 150 - i * 20, 30 + i, LEAF, fog, amount, 14 + i * 5)
    for x, w, h in ((560, 90, 520), (1730, 64, 420)): over(far, mist(falls(h, w, x), fog, .25), x, FOOT_ROW - h)
    for i in range(9): over(far, mist(trunk(900, 90, [(0, 26), (700, 30), (899, 44)], THORN, i, (i % 3 - 1) * 40), fog, .34 if i % 2 else .16), i * 280 - 40, FOOT_ROW - 890)
    ridge(far, 1010, 130, 90, 44, LEAF, fog, .1, 16); y, _ = grid(FAR_H, FAR_W); far[..., :3] = far[..., :3] * (1 - .35 * np.clip((y - 700) / 300, 0, 1)[..., None])

    near = blank(NEAR_H, NEAR_W); bark = ramp('120f0d', '241c16', '3b2f22', '564632', '756245', '98845f')
    for i, x in enumerate((190, 1010)):                                              # banyans: many stems and hanging roots
        t = trunk(GROUND, 330, [(0, 60), (300, 74), (700, 82), (880, 110), (GROUND - 1, 160)], bark, i + 2); wrap(near, t, x - 165, 0)
        for k in range(11): h = int(330 + (k * 137 + i * 60) % 620); root = trunk(h, 26, [(0, 9), (h - 1, 4 if h < 800 else 9)], bark, k + 9 * i); wrap(near, tint(root, .8), x - 330 + k * 62, 60)
        for k in range(5): wrap(near, trunk(210, 60, [(0, 7), (120, 13), (209, 26)], bark, k + 40, (k - 2) * 26), x - 190 + k * 76, GROUND - 210)
    for i in range(7): wrap(near, leaves(300, 420, 60 + i, spots=[(210, 130, 200, 110), (110, 190, 100, 70), (310, 180, 100, 80)], size=(14, 32)), i * 236 - 60, 0 + (i % 3) * 26)
    for i in range(12): wrap(near, vine(260 + i * 53 % 260, i), i * 137 + 20, 180)
    for i in range(9): wrap(near, leaves(130, 210, 90 + i, spots=[(105, 86, 96, 40)], size=(16, 40)), i * 183 - 30, GROUND - 118)
    near[..., :3] *= .8; return far, near

def aqueduct():
    far = sky(ramp('52707f', '66899a', '83a5b0', 'a5c1c4', 'c9d9d4'), 31, 60, 850, ((150, 178, 186), (178, 200, 204), (206, 220, 218)), .46, 380); fog = (150, 182, 190); pal = REGIONS['Aqueduct'][0]
    for cx, k in ((420, 1.4), (1300, 1.9), (2080, 1.2)): g = gopuram(k); over(far, mist(tint(g, (.7, .9, 1.)), fog, .5), int(cx - g.shape[1] / 2), 700 - g.shape[0])
    ridge(far, 830, 190, 260, 5, ramp('2c4a4e', '3c6062', '527a76', '6d958a'), fog, .55, 8)
    for y0, k, haze in ((420, .62, .5), (520, 1., .16)):                              # two storeys of gateways that carried the river
        a = gateway(int(330 * k), int(270 * k), pal, 3, int(30 * k)); b = gateway(int(250 * k), int(135 * k), pal, 5, int(18 * k)); top = slab(int(40 * k), int(270 * k), pal, 8, .6)
        rows(far, mist(top, fog, haze), y0 - top.shape[0], top.shape[1]); rows(far, mist(b, fog, haze), y0, b.shape[1]); rows(far, mist(a, fog, haze), y0 + b.shape[0], a.shape[1])
    for i, x in enumerate((230, 900, 1480, 2060)): f = falls(FOOT_ROW - 540, 54 + i * 16 % 40, i); over(far, mist(f, fog, .1), x, 520); over(far, leaves(50, 150, i, ramp('bcd8d8', 'd6eae6', 'f2fbf8'), 260, (6, 14)), x - 40, FOOT_ROW - 40)
    sheen(far, FOOT_ROW - 30, WATER, 4)

    near = blank(NEAR_H, NEAR_W); w = NEAR_W // 4
    post = tint(pillar(), (.62, .86, .92))
    for i in range(4):
        a = gateway(620, w, pal, i * 2, 44)
        if i in (1, 3): y, x = grid(620, w); a[(y < 130 + 90 * np.abs(smooth(w, 50, i + 2))[None, :] + (np.abs(x - w * .55) < 90) * 110)] = 0     # broken open to the sky
        over(near, a, i * w, GROUND - 620)
        if i in (0, 2): over(near, slab(60, w, pal, i, .66), i * w, GROUND - 676); over(near, tint(parapet(w), (.62, .8, .86))[-60:], i * w, GROUND - 730)
        spout = slab(34, 70, pal, i + 5, .7); x = i * w; f = falls(400, 34, i + 3)
        if i % 2 == 0: wrap(near, f, x - 17, GROUND - 400); wrap(near, spout, x - 35, GROUND - 420)
        if i % 2: wrap(near, post, x - post.shape[1] // 2, GROUND - post.shape[0])
        wrap(near, vine(200 + i * 40, i + 4), x + 70, GROUND - 600); wrap(near, leaves(70, 190, i, spots=[(95, 40, 90, 24)]), x + 250 * (i % 2) - 60, GROUND - 640 + (i % 2) * 90); wrap(near, leaves(60, 180, i + 8, spots=[(90, 44, 84, 18)]), x - 80, GROUND - 52)
    near[..., :3] *= .82; return far, near

def grove():
    far = sky(ramp('3f8fa6', '62a9b0', '93c0b0', 'cfcf9f', 'eccb8c'), 41, 40, 780, ((206, 214, 180), (232, 226, 184), (246, 236, 200)), .5, 360); fog = (222, 200, 146); disc(far, 1240, 560, 100, (255, 246, 206), (246, 222, 160))
    ridge(far, 800, 110, 300, 3, LEAF, fog, .62, 7); water = ramp('3a5a5c', '5c7f76', '93a583', 'c9bd88', 'f0dca2'); sheen(far, 790, water, 6)
    y, x = grid(FAR_H, FAR_W); path = (np.abs(x - 1240) < 40 + (y - 790) * .5 + noise(FAR_H, FAR_W, 16, 8) * 90) & (y > 792) & (y % 9 < 5); far[path, :3] = (255, 246, 206)
    for px, k, f in ((480, 1., 0), (1690, .66, 1)):                                   # rice boats with woven roofs
        b = blank(130, 420); hull = shape(130, 420, [(0, 60), (40, 88), (380, 88), (419, 56), (392, 118), (330, 129), (90, 129), (30, 116)]); b[hull] = paint(.5 + noise(130, 420, 18, 3) * .3 - (grid(130, 420)[0] - 90) / 120, WOOD, seed=3)[hull]
        yy, xx = grid(130, 420); hood = (((xx - 210) / 140.) ** 2 + ((yy - 92) / 84.) ** 2 < 1) & (yy < 92); b[hood] = paint(.55 + .25 * np.sin(xx * .5) * np.sin(yy * .5) - (xx > 260) * .2, BAMBOO, seed=5)[hood]; b[hood & (np.abs(xx - 210) < 26) & (yy > 48)] = (52, 34, 24, 255)
        b = outline(b); b = flip(b) if f else b; over(far, mist(resize(b, 420 * k, 130 * k), fog, .14 + f * .2), px, int(900 - 130 * k - f * 50))
    for i in range(16): h = 330 + i * 71 % 170; over(far, mist(palm(h, i, 105, (-60, 50, 80)[i % 3]), fog, .5 if i % 2 else .3), i * 160 - 170, (850 if i % 2 else 930) - h - 105)
    ridge(far, FOOT_ROW + 10, 90, 80, 12, LEAF, fog, .12, 14)

    near = blank(NEAR_H, NEAR_W)
    for i in range(6): h = (640, 760, 560, 700, 610, 780)[i]; p = palm(h, i + 20, 210, (70, -60, 50, -80, 90, -50)[i]); wrap(near, p, i * 275 - 200, GROUND - h - 210)
    for i in range(5):                                                               # banana plants and a thin rail fence
        w = 260; d = Image.new('RGBA', (w, 300)); g = ImageDraw.Draw(d)
        for k, a in enumerate((-1.15, 1.1, -.72, .75, -.3, .28)):
            L = 230 - abs(a) * 60; tip = np.array((130 + np.sin(a) * L, 290 - np.cos(a) * L)); base = np.array((130, 290)); n = np.array((np.cos(a), np.sin(a))) * 27; mid = (base + tip) / 2 + np.array((0, -20))
            g.polygon([tuple(base), tuple(mid - n), tuple(tip), tuple(mid)], fill=tuple(int(v) for v in LEAF[3 + k % 2]) + (255,)); g.polygon([tuple(base), tuple(mid), tuple(tip), tuple(mid + n)], fill=tuple(int(v) for v in LEAF[2 + k % 2]) + (255,)); g.line([tuple(base), tuple(mid), tuple(tip)], fill=(196, 214, 120, 255), width=3)
        wrap(near, outline(np.array(d).astype(float), (18, 40, 26)), i * 330 + 90, GROUND - 292)
    y, x = grid(76, NEAR_W); f = paint(.42 + noise(76, NEAR_W, 9, 4) * .2, BAMBOO, seed=9); post = (x % 206 > 90) & (x % 206 < 100); rail = (np.abs(y - 22 - 2 * np.sin(x * np.pi * 2 / 206)) < 4) | (np.abs(y - 50) < 4)
    f[~(post | rail)] = 0; over(near, tint(outline(f), .7), 0, GROUND - 76)                                                       # open and dark, so that it can't pass for blocks
    return far, near

def library():
    pal = REGIONS['Library'][0]; far = blank(FAR_H, FAR_W); far[..., 3] = 255; far[..., :3] = pal[1]
    for i in range(FAR_W // 300):                                                     # tall cases, and windows with moonlight
        x = i * 300
        if i % 4 == 2:
            over(far, tint(np.concatenate([courses(300, 700, i, lambda y, x: np.ones(y.shape)), courses(300, 700, i + 1, lambda y, x: np.ones(y.shape))]), (.55, .5, .7)), x, 0); a = blank(560, 220); yy, xx = grid(560, 220); c = np.abs(xx - 109.5); hole = (c < 88) & (yy > 40) & (yy < 520)
            a[hole] = paint(.2 + yy / 700. + noise(560, 220, 60, 3) * .3, ramp('1d2c5c', '2f4a86', '5072ac', '86a8d0', 'c6dcee'), seed=2)[hole]; cu, cv = (xx - 109.5) % 44 - 22, (yy - 40) % 48 - 24; lattice = (np.abs(np.abs(cu) / 22 + np.abs(cv) / 24 - 1) < .24) | (np.abs(np.hypot(cu, cv) - 8) < 3.2)
            jali = paint(.5 + noise(560, 220, 12, 3) * .3, STONE, seed=4); a[hole & lattice] = jali[hole & lattice]     # a pierced stone screen, as in a temple
            sill = (c < 106) & (np.abs(yy - 26) < 12) | (c < 106) & (np.abs(yy - 534) < 12); a[sill] = jali[sill]; a[binary_dilation(hole, iterations=9) & ~hole & ~sill] = (*WOOD[3], 255); over(far, a, x + 40, 300)
        else: over(far, tint(books(FOOT_ROW, 290, i + 1), (.5, .46, .62)), x + 5, 0)
    for i in (2, 6):
        y, x = grid(FAR_H, FAR_W); ray = (x - (i * 300 + 60) - (y - 300) * .35 > 0) & (x - (i * 300 + 230) - (y - 300) * .5 < 0) & (y > 300) & (y < FOOT_ROW); far[ray, :3] = far[ray, :3] * .78 + np.array((130, 160, 214)) * .22
    over(far, np.concatenate([slab(60, 300, WOOD, i, .4) for i in range(8)], 1), 0, FOOT_ROW - 60); far[FOOT_ROW:, :, :3] = pal[0]

    near = blank(NEAR_H, NEAR_W); w = NEAR_W // 4
    for i in range(4):
        x = i * w; wrap(near, tint(column(700, WOOD, i, 120, GOLD), .9), x - 60, GROUND - 700)
        if i % 2 == 0:
            over(near, books(430, 250, i + 30), x + 82, GROUND - 430)
            ladder = blank(470, 60); ladder[:, 0:8] = ladder[:, 52:60] = (*WOOD[4], 255); ladder[(np.arange(470) % 46) < 8, 8:52] = (*WOOD[3], 255); over(near, outline(ladder), x + 262, GROUND - 470)
        else:                                                                        # a reading desk, a lamp and scattered leaves
            over(near, outline(slab(16, 210, WOOD, i, .7, 0)), x + 104, GROUND - 96)
            for q in (118, 286): over(near, outline(slab(80, 18, WOOD, q, .5, 0)), x + q, GROUND - 80)
            for k in range(4): over(near, outline(slab(9, 88 - k * 12, BAMBOO, k, .7, 0)), x + 120 + k * 6, GROUND - 105 - k * 9)
        l = lamp(190 + i * 30 % 70); wrap(near, l, x + w // 2 - 37, GROUND - 660); glow(near, x + w // 2, GROUND - 660 + 160 + i * 30 % 70, 54, (255, 184, 96), 74)
    beam = np.concatenate([slab(54, 103, WOOD, i, .55) for i in range(16)], 1); over(near, beam, 0, GROUND - 712); over(near, np.concatenate([slab(14, 206, GOLD, i, .5, 0) for i in range(8)], 1), 0, GROUND - 664)
    return far, near

def mine():
    pal = REGIONS['Mine'][0]; y, x = grid(FAR_H, FAR_W); far = paint(.34 + noise(FAR_H, FAR_W, 130, 7, 5) * .5 - .2 * np.exp(-((y - 620) / 260.) ** 2), tint(np.dstack([pal[None, :6], np.zeros((1, 6))]), (.8, .85, 1.05))[0, :, :3], .2, 7)
    hole = noise(FAR_H, FAR_W, 260, 12, 4) + .55 * np.exp(-((y - 660) / 210.) ** 2) > .34; far[hole, :3] = (16, 24, 40); far[binary_dilation(hole, iterations=5) & ~hole, :3] = pal[4]
    vein = np.abs(noise(FAR_H, FAR_W, 170, 19, 4)) < .012; vein = binary_dilation(vein, iterations=2) & ~hole; far[vein, :3] = SPICE[3]; far[np.abs(noise(FAR_H, FAR_W, 170, 19, 4)) < .006, :3] = SPICE[5]     # the deep spice
    for i in range(11): s = 90 + i * 61 % 130; px = i * 223 + 20; cy = FOOT_ROW - 60 - i * 97 % 260; glow(far, px + s // 2, cy - s // 3, s, (60, 206, 200) if i % 3 else (240, 130, 60), 120); over(far, tint(crystal(s, s, i, CRYSTAL if i % 3 else SPICE), .8), px, cy - s)
    for i in range(26): h = int(100 + i * 83 % 240); s = shape(h, 80, [(0, 0), (79, 0), (44, h - 1)]); a = paint(.5 + noise(h, 80, 14, i) * .4 - grid(h, 80)[1] / 160., pal, seed=i); a[..., 3] = s * 255; over(far, a, i * 94 - 20, 0 + i * 31 % 60); over(far, a[::-1][-h // 2:], i * 94, FOOT_ROW - h // 2)
    far[FOOT_ROW:, :, :3] = pal[0]

    near = blank(NEAR_H, NEAR_W); w = NEAR_W // 4
    roof = paint(.42 + noise(260, NEAR_W, 40, 3, 4) * .5, pal, .2, 3); edge = 130 + loop(NEAR_W, 90, 5) * 130 + np.abs(loop(NEAR_W, 22, 6)) * 40; roof[grid(260, NEAR_W)[0] > edge[None, :]] = 0; over(near, outline(roof), 0, GROUND - 860); over(near, tint(courses(NEAR_W // 100 * 100 + 100, 150, 2, lambda y, x: np.full(y.shape, .5)), (.5, .55, .7))[:, :NEAR_W], 0, 0)
    for i in range(4):                                                               # pit props, lamps, crystals and ore
        x = i * w + 40
        for px in (x, x + 230): over(near, outline(slab(560, 36, WOOD, px, .5, 3)), px, GROUND - 560)
        over(near, outline(slab(44, 330, WOOD, i, .6, 3)), x - 32, GROUND - 596)
        im = Image.new('RGBA', (266, 90)); d = ImageDraw.Draw(im); d.polygon([(36, 89), (36, 60), (90, 0), (114, 0)], fill=(*[int(v) for v in WOOD[2]], 255)); d.polygon([(230, 89), (230, 60), (176, 0), (152, 0)], fill=(*[int(v) for v in WOOD[1]], 255)); over(near, np.array(im).astype(float), x, GROUND - 552)
        h = 70 + i * 40 % 60; wrap(near, tint(crystal(h, 150, i + 50, CRYSTAL if i != 2 else SPICE), (.34, .4, .5)), x + 290, GROUND - h)     # low and dull: the bright ones are the spikes
        l = lantern((255, 190, 90), i, 70); over(near, l, x + 112, GROUND - 554); glow(near, x + 134, GROUND - 554 + 94, 46, (255, 190, 100), 84)
    rail = blank(26, NEAR_W); rail[4:10] = (*IRON[3], 255); rail[4:6] = (*IRON[4], 255); rail[12:22, (np.arange(NEAR_W) % 52) < 30] = (*WOOD[2], 255); over(near, rail, 0, GROUND - 24)
    return far, near

def palace():
    pal = REGIONS['Palace'][0]; far = sky(ramp('142a5a', '20427a', '35639a', '5a8cb4', '8fb8c8', 'd8dcc0'), 51, 60, 900, ((52, 88, 138), (86, 126, 166), (132, 168, 190)), .55, 460)
    for i in range(70): r = np.random.default_rng(i); a, b = r.integers(0, 420), r.integers(0, FAR_W); far[a:a + 3, b:b + 3, :3] = (236, 236, 214)
    ivory = ramp('3c3a54', '6a6478', '9a8d92', 'c8b6a6', 'e8d8bc', 'fff4da'); tiles = ramp('2c0f1c', '541d26', '86332c', 'b1502f', 'd8783c')
    for cx, k in ((300, 1.), (1200, 2.1), (2100, 1.)):                                  # gilded gateway towers, and halls with tiled roofs between them
        g = gopuram(k); over(far, mist(tint(g, (1.5, 1.2, .8)), (96, 130, 170), .18 if k > 1.5 else .4), int(cx - g.shape[1] / 2), 790 - g.shape[0])
    for cx, w in ((680, 420), (1720, 420)):
        yy, xx = grid(150, w); over(far, slab(80, w - 70, ivory, cx, .5), cx - w // 2 + 35, 690); m = yy > np.abs(xx - w / 2) * 150 / (w / 2) - 34 + 12 * np.cos((xx - w / 2) * np.pi / w); roof = paint(.66 - (yy % 14 > 10) * .28 - (xx % 12 > 9) * .12, tiles, .15, 3); roof[..., 3] = m * 255; over(far, outline(roof), cx - w // 2, 560)
    yy, xx = grid(190, 120); c = np.abs(xx - 59.5); front = slab(190, 120, ivory, 2, .5); front[(yy > 24) & (c < 40 - 9 * (yy < 34) - 9 * (yy < 44) - 9 * (yy < 54) * (yy >= 24))] = 0; front = outline(front); back = np.dstack([np.full((190, 120), v) for v in (88., 52., 66., 255.)]); over(back, front); rows(far, np.concatenate([slab(30, 120, ivory, 4, .7), back]), 760, 120)
    ridge(far, FOOT_ROW + 6, 60, 70, 9, LEAF, (30, 50, 90), .3, 12)

    near = blank(NEAR_H, NEAR_W); w = NEAR_W // 4
    for i in range(4):
        x = i * w; over(near, np.concatenate([slab(18, w, GOLD, i, .6, 0), slab(50, w, WOOD, i + 9, .55), slab(16, w, GOLD, i + 4, .6, 0)]), x, GROUND - 684)     # an open hall: carved beam on great ivory pillars
        frieze = tint(parapet(w), (1.1, .74, .5)); over(near, frieze, x, GROUND - 778); wrap(near, column(600, ivory, i, 120, GOLD), x - 60, GROUND - 600)
        c = cloth(w - 90, 120, ((150, 24, 48), (176, 34, 54)), i); yy, xx = grid(120, w - 90); swag = 34 + 62 * np.abs(np.sin(xx * np.pi * 3 / (w - 90))); c[yy > swag] = 0; c[(yy <= swag) & (yy > swag - 8)] = (*GOLD[4], 255); over(near, outline(c), x + 45, GROUND - 602)
        for q in (.31, .69):                                                          # thombai: the hanging cloth drums of a festival hall
            d, _ = turned(150, 52, [(0, 8), (10, 24), (44, 24), (48, 20), (92, 20), (96, 25), (136, 22), (149, 26)], ramp('4a0a1c', '7c1230', 'b01c3c', 'd8404c', 'f07c5c'), i); band = grid(150, 52)[0]; d[((band // 12) % 4 == 1) & (d[..., 3] > 0), :3] = GOLD[4]; over(near, outline(d), int(x + w * q) - 26, GROUND - 590)
        for side in (-1, 1):                                                          # stepped wooden brackets
            for k in range(3): wrap(near, outline(slab(26, 74 - k * 22, WOOD, i + k, .62 - k * .06, 0)), x + (44 if side > 0 else -44 - 74 + k * 22), GROUND - 600 + k * 26)
        l = lamp(150); wrap(near, l, x + w // 2 - 37, GROUND - 566); wrap(near, tint(l, 1.08), x + w // 2 - 37, GROUND - 566); glow(near, x + w // 2, GROUND - 440, 62, (255, 206, 120), 90)
    return far, near

def spire():
    far = sky(ramp('120f36', '241d5a', '46327e', '7d4f98', 'bd76a0', 'f0a89c', 'ffd8a8'), 61, 60, 980); r = np.random.default_rng(5)
    for _ in range(260): a, b, s = r.integers(0, 560), r.integers(0, FAR_W), r.integers(2, 5); far[a:a + s, b:b + s, :3] = (232, 230, 255)
    glow(far, 1650, 330, 170, (255, 214, 170), 190); disc(far, 1650, 330, 128, (255, 226, 170)); disc(far, 1662, 324, 118, (28, 20, 58))       # the eclipse
    fog = (150, 104, 168)
    for cx, k, haze in ((300, 1.5, .55), (1080, 2.3, .28), (2140, 1.2, .6)):
        g = gopuram(k); over(far, mist(tint(g, (.62, .6, 1.)), fog, haze), int(cx - g.shape[1] / 2), 930 - g.shape[0]); base = tint(courses(int(200 * k) // 100 * 100, 400, 3, lambda y, x: np.ones(y.shape)), (.6, .58, .95)); over(far, mist(base, fog, haze), int(cx - base.shape[1] / 2), 925)
    puff = ramp('7a5c9c', 'a87bae', 'd8a0b4', 'f6c8bc', 'ffe9d2')
    for i, (base, h) in enumerate(((820, 130), (910, 150), (1010, 150))):              # a sea of cloud in heaped rows
        y, x = grid(FAR_H, FAR_W); bump = np.zeros(FAR_W)
        for _ in range(34): c, rad = r.integers(0, FAR_W), r.integers(50, 130); d = np.abs(np.arange(FAR_W) - c); d = np.minimum(d, FAR_W - d); bump = np.maximum(bump, np.sqrt(np.clip(rad ** 2 - d ** 2, 0, None)) * h / 130)
        top = base - bump; a = paint(np.clip(.95 - (y - top) / 170., .05, 1) + noise(FAR_H, FAR_W, 40, i) * .3, puff, .1, i); a[..., 3] = (y > top) * 255; over(far, mist(a, (122, 92, 158), .3 - i * .14))

    near = blank(NEAR_H, NEAR_W); pal = REGIONS['Spire'][0]; w = NEAR_W // 4
    for i in range(4):                                                               # slim open pillars, streaming flags, no walls
        h = (640, 360, 640, 250)[i]; x = i * w + 90; c = column(h, pal, i, 88, MOON)
        if i % 2: yy, xx = grid(h, 88); c[yy < 40 + 34 * np.sin(xx / 11.) + xx * .3] = 0
        over(near, c, x, GROUND - h)
        if i % 2 == 0:
            over(near, outline(slab(40, 210, pal, i, .7)), x - 61, GROUND - h - 38); brass, _ = turned(74, 40, [(0, 1), (18, 3), (24, 12), (46, 16), (58, 8), (73, 16)], GOLD, 3); over(near, outline(brass), x + 24, GROUND - h - 110)
            im = Image.new('RGBA', (300, 150)); d = ImageDraw.Draw(im); col = ((206, 66, 120), (72, 126, 206))[i // 2]
            top = [(t, 20 + 14 * np.sin(t / 34.) + t * .12) for t in range(0, 300, 6)]; d.polygon(top + [(t, y + 60 * (1 - t / 330.)) for t, y in top[::-1]], fill=(*col, 255)); d.line(top, fill=(255, 226, 150, 255), width=4); over(near, outline(np.array(im).astype(float), (30, 22, 60)), x + 84, GROUND - h + 20)
    p = tint(parapet(NEAR_W + 38), (.66, .68, 1.05))[:, :NEAR_W]; p = resize(p, NEAR_W, 72); p[:, 520:700] = 0; p[:, 1290:1420] = 0; over(near, p, 0, GROUND - 72)
    return far, near

def core():
    far = sky(ramp('0d0508', '260a10', '4c1014', '862017', 'c2421a', 'f07c2a'), 71, 60, 960, ((58, 16, 20), (84, 24, 22), (120, 38, 24)), .4, 480, 300.)
    glow(far, 1200, 430, 330, (255, 120, 40), 200); y, x = grid(FAR_H, FAR_W); d = np.hypot(x - 1200, y - 430); t = np.arctan2(y - 430, x - 1200); flare = 236 + 34 * np.abs(np.sin(t * 9 + noise(FAR_H, FAR_W, 90, 3) * 3)) + noise(FAR_H, FAR_W, 40, 4) * 60
    for grow, c in ((34, (255, 140, 46)), (14, (255, 206, 104)), (0, (255, 244, 196))): far[d < flare + grow - 26, :3] = c
    far[d < 222, :3] = (14, 6, 12)                                                    # the swallowed sun
    rock = ramp('0a0506', '1a0c0d', '321614', '55241a', '8a3a1e'); r = np.random.default_rng(8)
    for i in range(9):                                                               # islands torn from the ground
        w, h = int(r.integers(130, 320)), int(r.integers(90, 190)); prof = np.abs(np.arange(w) - w / 2) / (w / 2); yy, xx = grid(h, w); m = yy < h * (1 - prof ** 1.5) * (.8 + smooth(w, 18, i) * .7)
        a = paint(.55 - yy / h * .5 + noise(h, w, 16, i) * .4, rock, seed=i); a[..., 3] = (m & (yy > 8 + smooth(w, 30, i + 3) * 14)) * 255; over(far, outline(a), int(i * 285 - 80), int(330 + r.integers(0, 330)))
    ridge(far, 930, 320, 210, 8, rock, (150, 44, 26), .35, 20); ridge(far, FOOT_ROW, 190, 160, 9, rock, None, 0, 22)
    crack = np.abs(noise(FAR_H, FAR_W, 110, 14, 4)) < .014; m = binary_dilation(crack, iterations=2) & (y > 800); far[m, :3] = EMBER[3]; far[crack & (y > 800), :3] = EMBER[5]

    near = blank(NEAR_H, NEAR_W); pal = REGIONS['Core'][0]; w = NEAR_W // 4
    for i in range(4):
        h = (700, 430, 560, 300)[i]; x = i * w + 80; p = pillar(); p = resize(p, 153, p.shape[0]); reps = np.concatenate([p, p[-260:-90]] if h > p.shape[0] else [p])[:h] if i % 2 == 0 else p[-h:]; c = reps.copy(); g = c[..., :3].mean(2, keepdims=True); c[..., :3] = g * np.array((.5, .36, .36)); n = noise(c.shape[0], 153, 60, i + 3, 4); m = (np.abs(n) < .03) & (c[..., 3] > 0); c[binary_dilation(m, iterations=1) & (c[..., 3] > 0), :3] = EMBER[3]; c[m, :3] = EMBER[5]
        if i % 2: yy, xx = grid(c.shape[0], 153); c[yy < 30 + 26 * np.sin(xx / 13.) + xx * .35] = 0
        over(near, outline(c), x, GROUND - c.shape[0]); glow(near, x + 76, GROUND - 120, 90, (255, 104, 34), 60)
        spikes = crystal(150 + i * 40 % 110, 210, i + 70, ramp('0a0507', '140a0c', '201012', '2e1716', '40201a', '5a2c1e'), 6); wrap(near, spikes, x + 190, GROUND - spikes.shape[0] + 6)
        chain = blank(420 - i * 60, 16); yy, xx = grid(*chain.shape[:2]); chain[(np.hypot((xx - 7.5) * 1.3, (yy % 26) - 13) < 12) & (np.hypot((xx - 7.5) * 1.3, (yy % 26) - 13) > 6)] = (*IRON[1], 255); over(near, chain, x + 270, 0)
    top = paint(.4 + noise(330, NEAR_W, 50, 4, 4) * .5, rock, .2, 4); edge = 150 + loop(NEAR_W, 120, 5) * 190 + np.abs(loop(NEAR_W, 24, 6)) * 60; top[grid(330, NEAR_W)[0] > edge[None, :]] = 0; over(near, outline(top), 0, 0)
    return far, near

# --- blocks and traps ---
def edge(name, seed, S=100):
    """The top of a floor block, in the material of the region. Its ends meet the next block's"""
    pal, trim, metal, _, _ = REGIONS[name]; y, x = grid(S, S); img = blank(S, S); lip = slab(26, S, trim, seed + 60, .74, 1); r = np.random.default_rng(seed)
    if name in ('Jungle', 'Grove', 'Aqueduct'):
        deep = 20 + 9 * np.sin(x * np.pi / 25 + seed) * np.sin(x * np.pi / 100) + noise(S, S, 6, seed) * 9; green = LEAF if name != 'Aqueduct' else ramp('16302c', '24504a', '3a7466', '62997c', '9cc49a')
        m = y < deep; img[m] = paint(.85 - y / 30. + noise(S, S, 5, seed) * .4, green, seed=seed)[m]; img[binary_dilation(m, iterations=3) & ~m] = (*pal[0], 160)
        for k in range(9): a = int(r.integers(2, 96)); img[int(deep[0, a]):int(deep[0, a]) + int(r.integers(4, 18)), a:a + 3] = (*green[int(r.integers(1, 4))], 255)
    elif name == 'Bazaar':
        over(img, lip); k = (x[:26] // 25) % 2; img[8:20, :, :3] = np.where(k[8:20, :, None], np.array((36, 112, 116)), np.array((240, 214, 160))) * (.8 + noise(12, S, 5, seed)[..., None] * .4); img[26:30] = (*pal[0], 200)
    elif name == 'Library':
        over(img, slab(16, S, WOOD, seed, .85, 1)); over(img, slab(10, S, GOLD, seed + 1, .55, 0), 0, 16); img[26:30] = (*pal[0], 220)
        for k in range(4): img[20:23, 11 + k * 25:15 + k * 25] = (*GOLD[5], 255)
    elif name == 'Mine':
        jag = 16 + np.abs(((x + seed * 9) % 25) - 12) * .8; m = y < jag; img[m] = paint(.9 - y / 34. + noise(S, S, 8, seed) * .3, pal, seed=seed)[m]; img[binary_dilation(m, iterations=2) & ~m] = (*pal[0], 220); c = crystal(30, 40, seed, CRYSTAL if seed % 2 else SPICE, 4); over(img, c[::-1], 12 + seed * 21 % 50, 18)
    elif name == 'Palace':
        over(img, slab(14, S, ramp('6a5a5a', 'a08a80', 'd0bba4', 'f0e0c4', 'fffaf0'), seed, .8, 1)); over(img, slab(24, S, GOLD, seed, .6, 0), 0, 14); u = ((x + 0) % 25) - 12; m = (np.hypot(u, y - 26) < 9) & (y > 17); img[m] = (150, 26, 44, 255); img[(np.hypot(u, y - 26) < 4)] = (*GOLD[5], 255); img[38:42] = (*pal[0], 220)
    elif name == 'Spire':
        over(img, slab(20, S, MOON, seed, .85, 2)); over(img, slab(12, S, pal, seed, .4, 0), 0, 20); img[23:26, :, :3] = MOON[3]; img[32:36] = (*pal[0], 220)
    elif name == 'Core':
        over(img, slab(24, S, pal, seed + 3, .8, 5)); m = (np.abs(noise(S, S, 26, seed + 7, 3)) < .018) & (y < 27); img[binary_dilation(m, iterations=1)] = (*EMBER[2], 255); img[m] = (*EMBER[4], 255); img[24:27] = (*EMBER[3], 255)
    return img

def earth(name, seed):
    """Soil with stones and roots in it. It meets itself on all sides"""
    pal = REGIONS[name][0]; y, x = grid(100, 100); fade = lambda n: n[:100, :100] * (x / 100) + n[:100, 100:200] * (1 - x / 100); v = .42 + fade(noise(100, 200, 24, seed)) * .5; r = np.random.default_rng(seed); img = paint(v, pal, seed=seed)
    for _ in range(4):
        w, h = int(r.integers(16, 34)), int(r.integers(11, 20)); s, _u = turned(h, w, [(0, w * .25), (h * .3, w * .44), (h * .7, w * .47), (h - 1, w * .3)], np.clip(pal * 1.12, 0, 255), seed, .66); over(img, outline(s, tuple(pal[1])), int(r.integers(4, 96 - w)), int(r.integers(8, 92 - h)))
    root = THORN if name == 'Jungle' else WOOD; px = int(r.integers(20, 80)); path = [(px + 12 * np.sin(k / 9. + seed), k) for k in range(int(r.integers(40, 90)))]
    for a, b in path: q = int(np.clip(a, 2, 96)); img[b, q:q + 4, :3] = root[3]; img[b, q + 3, :3] = root[1]
    return img

def block(name, seed):
    if name in ('Jungle', 'Grove'): return earth(name, seed)
    img = paint(wall(seed), REGIONS[name][0], seed=seed)
    if name == 'Core': n = noise(100, 100, 30, seed + 5, 3); m = np.abs(n) < .018; img[binary_dilation(m), :3] = EMBER[2]; img[m, :3] = EMBER[4]
    if name == 'Mine' and seed in (3, 6): n = np.abs(noise(100, 100, 40, seed + 5, 3)); img[n < .03, :3] = SPICE[3]; img[n < .012, :3] = SPICE[5]
    if name == 'Library': img = img * .45 + slab(100, 100, WOOD, seed, .45, 2) * .55
    if name == 'Aqueduct': m = noise(100, 100, 18, seed + 9, 3) > .32; g = paint(.45 + noise(100, 100, 6, seed) * .5, LEAF, seed=seed); img[m, :3] = g[m, :3]
    return img

def ledge(name, seed):
    """A block that hangs free: the floor's edge above, and an underside of its own"""
    pal, trim, metal, _, _ = REGIONS[name]; y, x = grid(100, 100); img = block(name, seed) if name != 'Temple' else paint(wall(seed), STONE, seed=seed)
    if name == 'Bazaar': img = slab(100, 100, WOOD, seed, .5, 1); img[34:] = cloth(100, 66, ((196, 58, 44), (246, 224, 176)) if seed % 2 else ((28, 122, 122), (246, 214, 150)), seed, 12)
    if name in ('Jungle', 'Grove'): img = trunk(100, 100, [(0, 50), (99, 50)], THORN if name == 'Jungle' else WOOD, seed); img = np.rot90(img[:, :, :]).copy()
    if name == 'Grove': img = slab(100, 100, BAMBOO, seed, .55, 0); img[(x % 25) < 3, :3] *= .6; img[(y % 50) > 46, :3] *= .6
    foot = {'Bazaar': 100, 'Jungle': 84, 'Grove': 74, 'Library': 70}.get(name, 82); under = foot + (6 * np.sin(x * np.pi / 25) if name in ('Aqueduct', 'Mine', 'Core', 'Spire', 'Jungle') else 0); img[y > under] = 0
    img[(y > under - 8) & (y <= under), :3] *= .55; return img

def under(name, i, start=0):
    """The ground below the floor, darker with depth. `start` counts blocks down"""
    if name == 'Temple': from build_level import ground; g = ground(i); return np.concatenate([g[start * 100:], g[400 - start * 100:]])
    return np.concatenate([tint(block(name, (i * 7 + k * 5) % 6 + 1), max(.16, .82 - k * .2)) for k in range(start, start + 4)])

def pit(name):
    """The shaft of a pit: its back wall gets darker towards a floor strewn with rubble, two blocks down. Under that, solid ground"""
    pal, trim, metal, shade, _ = REGIONS[name]; back = np.concatenate([block(name, s) if name != 'Temple' else paint(wall(s), STONE, seed=s) for s in (2, 5)]); y, x = grid(200, 100); back[..., :3] *= (np.floor((.52 - y / 200. * .26) * 14) / 14)[..., None] * np.array(shade) * 1.25
    if name in ('Aqueduct', 'Temple', 'Jungle', 'Grove'): sheet = blank(200, 100); sheen(sheet, 132, WATER if name != 'Jungle' else ramp('10241c', '1c3c2a', '2f5a38', '4d7c48', '8cb06a'), 3); back[132:, :, :3] = sheet[132:, :, :3] * .9; back[131:134, :, :3] = (150, 206, 200)
    if name in ('Core', 'Mine', 'Palace'): c = np.array({'Core': (255, 104, 30), 'Mine': (60, 214, 206), 'Palace': (255, 170, 70)}[name]); a = np.floor(np.clip((y - 60) / 140., 0, 1) ** 1.5 * 9) / 9 * .62; back[..., :3] = back[..., :3] * (1 - a[..., None]) + c * a[..., None]
    if name in ('Spire', 'Bazaar', 'Library'): c = np.array({'Spire': (190, 150, 210), 'Bazaar': (214, 100, 80), 'Library': (110, 130, 206)}[name]); a = np.floor(np.clip((y - 90) / 110., 0, 1) * 7) / 7 * .45; back[..., :3] = back[..., :3] * (1 - a[..., None]) + c * a[..., None]
    low = under(name, 2, 1); over(low, tint(slab(16, 100, pal, 3, .5, 2), .8)); return np.concatenate([back, low])

def spikes(name):
    """Five points in a row, each region's own"""
    _, _, metal, _, _ = REGIONS[name]; H, W = 112, 100
    if name in ('Mine', 'Core'): img = blank(H, W); [over(img, crystal(h, 52, s, metal, 4), x, H - h) for x, h, s in ((-8, 84, 3), (52, 90, 5), (22, 108, 4))]; return img
    im = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(im); col = lambda i: tuple(int(v) for v in metal[i]) + (255,)
    for k, h in enumerate((84, 102, 90, 108, 80)):
        x = 10 + k * 20; t = H - h; lean = (0, 1, -1, 1, 0)[k] * 3; b = 9 if name != 'Library' else 6
        if name == 'Jungle': d.polygon([(x - 10, H), (x - 3 + lean * 2, H - h * .5), (x + lean * 5, t), (x + 5 + lean * 2, H - h * .45), (x + 10, H)], fill=col(2)); d.polygon([(x - 10, H), (x - 3 + lean * 2, H - h * .5), (x + lean * 5, t), (x - 1, H)], fill=col(4)); d.polygon([(x + 4, H - h * .4), (x + 14, H - h * .56), (x + 7, H - h * .3)], fill=col(3)); continue
        d.polygon([(x - b, H), (x + lean, t), (x + b, H)], fill=col(1)); d.polygon([(x - b, H), (x + lean, t), (x, H)], fill=col(3)); d.line([(x - b + 1, H), (x + lean, t)], fill=col(5), width=2)
        if name in ('Bazaar', 'Grove'):
            for z in range(int(H - h * .55), H, 20): d.line([(x - b, z), (x + b, z)], fill=col(0), width=2)
        if name in ('Temple', 'Aqueduct'): d.polygon([(x - 5, t + 30), (x + lean, t), (x + 5, t + 30)], fill=col(4)); d.line([(x - 6, t + 32), (x + 6, t + 32)], fill=(116, 52, 34, 255), width=4)
        if name in ('Palace', 'Library', 'Spire'): z = H - h * .42; d.ellipse([x - 7, z - 7, x + 7, z + 7], fill=col(4)); d.ellipse([x - 4, z - 5, x + 1, z], fill=col(5))
    over_base = slab(12, W, metal, 5, .4, 0); img = np.array(im).astype(float); over(img, over_base, 0, H - 12); return outline(img)

def blade(name):
    """What swings on a chain: a crescent of the region's metal round a boss. Held at its middle"""
    metal = REGIONS[name][2]; S = 150; y, x = grid(S, S); c = (S - 1) / 2; d = np.hypot(x - c, y - c); cut = np.hypot(x - c, y - c + 44)
    img = paint(.5 + (d / 74.) * .4 - (x > c) * .18 + noise(S, S, 9, 2) * .2, metal, seed=3); m = (d < 72) & (cut > 62) | (d < 22) | (np.abs(x - c) < 6) & (y < c); img[..., 3] = m * 255.; img[(d < 72) & (d > 66) & (cut > 62), :3] = metal[5]
    hub = paint(.6 + .3 * np.cos((x - c) / 14.), GOLD, seed=2); q = d < 20; img[q, :3] = hub[q, :3]; img[d < 7, :3] = (176, 30, 44); return outline(img)
def chain(name):
    img = blank(48, 14); y, x = grid(48, 14); r = np.hypot((x - 6.5) * 1.5, (y % 24) - 11.5); img[(r < 12) & (r > 6)] = (*REGIONS[name][2][2], 255); img[(r < 12) & (r > 9.5)] = (*REGIONS[name][2][1], 255); return img

def crusher(name):
    """What falls from above. Coconuts in the grove, a book press in the library, else a studded block. Held at its middle"""
    pal, _, metal, _, _ = REGIONS[name]; img = blank(130, 150)
    if name == 'Grove':
        for k, (x, y) in enumerate(((8, 18), (52, 6), (92, 20), (28, 58), (74, 56))): b, _ = turned(62, 54, [(0, 6), (8, 18), (28, 26), (46, 22), (61, 7)], THORN if k % 2 else WOOD, k); over(img, outline(b), x, y)
        over(img, leaves(40, 120, 3), 14, 0); return img
    over(img, outline(slab(96, 150, WOOD if name == 'Library' else pal, 7, .55, 3)));
    for z in (10, 70): over(img, outline(slab(14, 150, metal, z, .6, 0)), 0, z)
    b = spikes(name)[:, :]; b = resize(b, 100, 44)[::-1]; over(img, np.concatenate([b, b], 1)[:, :150], 0, 88); return img

def jet(name):
    img, _ = turned(46, 84, [(0, 34), (6, 40), (10, 34), (26, 20), (36, 26), (45, 38)], REGIONS[name][2] if name != 'Core' else IRON, 4); return outline(img)
def flame(k):
    """One of four pictures of a jet of fire"""
    H, W = 270, 84; y, x = grid(H, W); t = 1 - y / H; wob = np.sin(y / 21. + k * np.pi / 2) * 9 * t + noise(H, W, 18, k + 3) * 16; half = 30 * (1 - t) ** .5 * (.6 + .4 * np.sin(np.pi * np.clip(t * 1.1, 0, 1))) + 5; u = np.abs(x - W / 2 + wob) / half
    img = blank(H, W)
    for lim, c in ((1.15, 2), (.95, 3), (.66, 4), (.36, 5)): img[(u < lim) & (t < 1.03 - .16 * lim - .04 * (k % 2))] = (*EMBER[c], 255)
    return img

def raft(name):
    """A platform two blocks wide that travels: a boat, a mine cart, a cloud or a slab. Held at its middle, its top is level"""
    pal, trim, metal, _, _ = REGIONS[name]; img = blank(76, 200); y, x = grid(76, 200)
    if name in ('Grove', 'Aqueduct', 'Jungle', 'Bazaar'):
        for k in range(8): over(img, outline(slab(28, 25, BAMBOO if name != 'Jungle' else THORN, k, .66, 0)), k * 25, 0)
        m = (y > 26) & (np.abs(x - 99.5) < 96 - (y - 26) * .7) & (y < 60); img[m] = paint(.5 - (y - 26) / 90. + noise(76, 200, 14, 4) * .3, WOOD, seed=4)[m]; img[26:32, 8:192, :3] = WOOD[1]; return outline(img)
    if name == 'Mine':
        over(img, outline(slab(20, 200, WOOD, 3, .7, 2))); m = (y > 18) & (y < 54) & (np.abs(x - 99.5) < 92 - (y - 18) * .5); img[m] = paint(.5 + noise(76, 200, 12, 4) * .3 - (y - 18) / 90., IRON, seed=4)[m]
        for cx in (46, 154): d = np.hypot(x - cx, y - 58); img[d < 17] = (*IRON[1], 255); img[(d < 13)] = (*IRON[3], 255); img[d < 5] = (*IRON[5], 255)
        return outline(img)
    over(img, slab(56, 200, pal, 6, .6, 3)); over(img, slab(14, 200, metal, 4, .75, 0)); img[14:18, :, :3] = pal[0]; m = y > 56 - np.abs(x - 99.5) * .22 + 8; img[m] = 0
    if name in ('Spire', 'Core'): over(img, crystal(34, 90, 4, metal)[::-1], 55, 40)
    return outline(img)

def crumble(name):
    """A block that gives way: cloth in the market, planks or a cracked slab elsewhere"""
    pal, trim, metal, _, _ = REGIONS[name]; y, x = grid(56, 100)
    if name == 'Bazaar': img = cloth(100, 56, ((238, 168, 46), (176, 44, 66)), 4, 10); over(img, outline(slab(10, 100, BAMBOO, 3, .7, 0))); return img
    img = np.concatenate([slab(44, 25, {'Grove': BAMBOO, 'Jungle': THORN, 'Library': BAMBOO, 'Mine': WOOD}.get(name, pal), k + 9, .68, 3) for k in range(4)], 1); out = blank(56, 100); over(out, img); out[(y > 40 + 9 * np.sin(x / 5.) * np.sin(x / 13.)), 3] = 0; n = np.abs(noise(56, 100, 22, 8, 3)) < .03; out[n & (out[..., 3] > 0), :3] = pal[0]; return outline(out)

def mote(name):
    """What drifts through the air: rain, petals, dust, sparks"""
    c = np.array(REGIONS[name][4], float)
    if name in ('Jungle', 'Aqueduct'): img = blank(46, 5); img[:, 1:4] = (*c, 110); img[8:, 2] = (*c, 200); return img
    if name in ('Grove', 'Temple', 'Palace'): img = blank(12, 16); m = shape(12, 16, [(0, 7), (6, 1), (15, 3), (9, 10)]); img[m] = (*(c if name != 'Palace' else np.array((226, 60, 84))), 255); img[4:6, 5:11, :3] = np.clip(c * 1.15, 0, 255); return img
    img = blank(12, 12); y, x = grid(12, 12); d = np.hypot(x - 5.5, y - 5.5); img[d < 6] = (*c, 70); img[d < 3] = (*np.clip(c * 1.1, 0, 255), 235); return img

def traps(name):
    made = {'Ledge%d' % i: (ledge(name, i), MIDDLE) for i in (1, 2)}
    for i in (1, 2):
        if name == 'Temple': from build_level import floor; over(made['Ledge%d' % i][0], floor(i, 636 if i == 1 else 1187, 859 if i == 1 else 1410)[:46])
        else: over(made['Ledge%d' % i][0], edge(name, i))
    made.update(Pit=(pit(name), TOP), Spikes=(spikes(name), FOOT), Blade=(blade(name), MIDDLE), Chain=(chain(name), TOP), Crusher=(crusher(name), MIDDLE), Jet=(jet(name), FOOT), Raft=(raft(name), TOP), Crumble=(crumble(name), TOP), Mote=(mote(name), MIDDLE))
    made.update({'Flame%d' % (k + 1): (flame(k), FOOT) for k in range(4)}); return made

def pictures(name):
    far, near = globals()[name.lower()](); pal = REGIONS[name][0]; out = {'Far': (far, MIDDLE), 'Near': (near, (.5, NEAR_TOP / NEAR_H))}
    for i in (1, 2, 3):
        b = block(name, i * 2 - 1); over(b, edge(name, i)); out['Floor%d' % i] = (b, MIDDLE); out['Wall%d' % i] = (block(name, i * 2), MIDDLE); out['Ground%d' % i] = (under(name, i), TOP)
    mass = np.concatenate([np.concatenate([block(name, (k * 3 + j * 5) % 6 + 1) for k in range(8)], 1) for j in range(8)])[:750]; out['Mass'] = (tint(mass, .42), MIDDLE); out.update(traps(name)); return out

def pack(name, pics, folder, title=None):
    """Places the pictures on one sheet, each with its edge repeated round it so that no seams show"""
    M = 2; big = 'Far' in pics; title = title or name; frames = {}
    W = FAR_W + NEAR_W + 12 if big else 1024; places = {'Far': (0, 0), 'Near': (FAR_W + 4, 0), 'Mass': (0, FAR_H + 4)} if big else {}
    x, y, row = (FAR_W + 4, NEAR_H + 8, 0) if big else (0, 0, 0)
    for n, (a, _) in sorted(pics.items(), key=lambda p: -p[1][0].shape[0]):
        if n in places: continue
        h, w = a.shape[0] + 2 * M, a.shape[1] + 2 * M
        if x + w > W: x, y, row = (0 if not big else FAR_W + 4), y + row, 0
        places[n] = (x, y); x += w; row = max(row, h)
    H = max(places[n][1] + pics[n][0].shape[0] + 2 * M for n in places); sheet = np.zeros((H, W, 4), np.uint8)
    for n, (a, piv) in pics.items():
        h, w = a.shape[:2]; px, py = places[n]; sheet[py:py + h + 2 * M, px:px + w + 2 * M] = np.pad(np.clip(a, 0, 255).astype(np.uint8), ((M, M), (M, M), (0, 0)), 'edge'); size = {'w': w, 'h': h}
        frames[name + '_' + n] = {'frame': {'x': px + M, 'y': py + M, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': {'x': piv[0], 'y': piv[1]}}
    Image.fromarray(sheet).save(os.path.join(folder, title + '_Sheet.png'), compress_level=9)
    json.dump({'frames': frames, 'meta': {'app': 'build_regions.py', 'image': title + '_Sheet.png', 'format': 'RGBA8888', 'size': {'w': W, 'h': H}, 'scale': '1', 'target': 'paper2d'}}, open(os.path.join(folder, title + '_Sheet.paper2dsprites'), 'w'), indent=1)
    print('%s: %d pictures, %d x %d' % (title, len(frames), W, H))

if __name__ == '__main__':
    out = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    for region in sys.argv[1:] or REGIONS:
        if region == 'Temple': pack(region, traps(region), out, 'TempleTraps')      # the rest of it is on Temple_Sheet
        else: pack(region, pictures(region), out)
