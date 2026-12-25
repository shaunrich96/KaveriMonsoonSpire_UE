"""The pictures that are not modelled: the pots, the chest, the door and the weak wall (partly cut from reference.png), flames, and the specks in the air. And pack(), which puts a sheet together."""
import json
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_dilation, distance_transform_edt, zoom

FAR_W, FAR_H = 2400, 1400
MOTES = {'Temple': (214, 196, 150), 'Bazaar': (255, 190, 90), 'Jungle': (170, 214, 226), 'Aqueduct': (190, 232, 236), 'Grove': (255, 240, 170), 'Library': (236, 214, 160), 'Mine': (120, 240, 226), 'Palace': (255, 214, 120), 'Spire': (236, 240, 255), 'Core': (255, 150, 60)}      # what drifts through the air

def ramp(*hexes): return np.array([[int(h[i:i+2], 16) for i in (0, 2, 4)] for h in hexes], float)
STONE = ramp('1a1512', '2e251d', '463829', '5f4c37', '7a6348', '9a8160', 'bda47e')
GOLD = ramp('4a2413', '7d4518', 'b3701f', 'dc9d2e', 'f6cc57', 'fff0a6')
CLAY = ramp('32120f', '59211a', '853724', 'ae5432', 'd07a48', 'eba46c')
WOOD = ramp('21100d', '3b1d14', '59301c', '7a4726', '9c6335', 'bf8650')
TEAL = ramp('0c2c3a', '125064', '1b7f8c', '39b3b0', '86e2d3', 'e2fff2')
def noise(h, w, scale, seed, octaves=3):
    r = np.random.default_rng(seed); out = np.zeros((h, w)); amp = 1.0
    for _ in range(octaves):
        g = r.random((int(h / scale) + 3, int(w / scale) + 3))
        big = zoom(g, scale, order=1)[:h, :w]
        out[:big.shape[0], :big.shape[1]] += amp * (big - 0.5)
        amp *= 0.55; scale = max(1.5, scale / 2)
    return out

def paint(v, pal, dither=0.22, seed=0):
    """Light level 0..1 to palette colors, with broken-up edges between them like brush marks"""
    h, w = v.shape
    n = len(pal) - 1
    d = noise(h, w, 4, seed + 77, 2) * dither * 2
    i = np.clip(np.rint(v * n + d * 2), 0, n).astype(int)
    return np.dstack([pal[i], np.full((h, w), 255.0)])

def over(base, top, x=0, y=0):
    h, w = top.shape[:2]; H, W = base.shape[:2]
    x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + w), min(H, y + h)
    if x1 <= x0 or y1 <= y0: return
    t = top[y0 - y:y1 - y, x0 - x:x1 - x]; b = base[y0:y1, x0:x1]
    a = t[..., 3:4] / 255
    b[..., :3] = b[..., :3] * (1 - a) + t[..., :3] * a
    b[..., 3:4] = np.maximum(b[..., 3:4], t[..., 3:4])

def bevel(h, w, m=5):
    y, x = np.mgrid[0:h, 0:w]
    v = np.zeros((h, w))
    v += np.clip(1 - y / m, 0, 1) * 0.30 + np.clip(1 - x / m, 0, 1) * 0.12
    v -= np.clip(1 - (h - 1 - y) / m, 0, 1) * 0.32 + np.clip(1 - (w - 1 - x) / m, 0, 1) * 0.16
    return v

def cracks(v, seed, count, depth=0.45):
    r = np.random.default_rng(seed); h, w = v.shape
    for _ in range(count):
        x, y = r.integers(6, w - 6), r.integers(4, h - 4); a = r.random() * 6.28
        for _ in range(r.integers(10, 34)):
            a += r.normal(0, 0.5); x += np.cos(a); y += np.sin(a)
            i, j = int(y), int(x)
            if 1 < i < h - 2 and 1 < j < w - 2:
                v[i, j] -= depth; v[i + 1, j] += depth * 0.3
    return v

def stone(h, w, seed, base=0.5, crack=2):
    v = base + noise(h, w, 22, seed) * 0.22 + bevel(h, w)
    return cracks(v, seed, crack)

def outline(img, color=(16, 10, 26)):
    a = img[..., 3] > 0
    p = np.pad(a, 1); edge = a & ~(p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:])
    img[edge, :3] = color
    return img

def mask_poly(h, w, pts):
    m = Image.new('1', (w, h)); ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=1); return np.array(m)
def brick(seed=3, S=100):
    v = np.zeros((S, S))
    for r in range(5):
        off = 0 if r % 2 else -17
        for k in range(5):
            x0 = off + k * 34; a0, a1 = max(0, x0), min(S, x0 + 34)
            if a1 > a0: v[r * 20:r * 20 + 20, a0:a1] = stone(20, 34, seed * 50 + r * 9 + k, 0.55, 1)[:, a0 - x0:a1 - x0]
    v = cracks(cracks(v, 5, 9, 0.6), 8, 6, 0.6)
    img = paint(v, CLAY, seed=seed)
    # The big crack that says it can be broken
    pts = [(50, 0), (44, 18), (55, 31), (38, 48), (57, 62), (47, 80), (53, 99)]
    im = Image.fromarray(img.astype('uint8')); d = ImageDraw.Draw(im)
    d.line(pts, fill=(30, 10, 14, 255), width=4)
    d.line([(38, 48), (20, 56), (12, 70)], fill=(30, 10, 14, 255), width=3); d.line([(57, 62), (76, 55), (88, 40)], fill=(30, 10, 14, 255), width=3)
    d.line([(x + 3, y) for x, y in pts], fill=(214, 130, 80, 255), width=1)
    return outline(np.array(im).astype(float))

def turned(h, w, profile, pal, seed, base=0.62):
    """A round object from its half-widths, lit from the upper left"""
    y, x = np.mgrid[0:h, 0:w]; half = np.interp(np.arange(h), *zip(*profile))[:, None]
    u = (x - w / 2 + 0.5) / np.maximum(half, 0.5)
    v = base + 0.32 * np.cos((u + 0.45) * 1.7) - 0.28 + noise(h, w, 9, seed) * 0.16
    img = paint(v, pal, seed=seed); img[..., 3] = np.where(np.abs(u) <= 1, 255, 0)
    return img, u

def pot():
    img, u = turned(74, 66, [(0, 17), (6, 19), (9, 14), (15, 14), (24, 26), (38, 31), (54, 27), (68, 15), (73, 14)], CLAY, 4)
    y, x = np.mgrid[0:74, 0:66]; a = np.arcsin(np.clip(u, -1, 1)); inside = img[..., 3] > 0
    white = np.array([240, 220, 190])
    zig = np.abs(((a * 5.1) % 2) - 1) * 9
    for m, f in (((np.abs(y - 26) < 1.2), .9), ((np.abs(y - 47) < 1.2), .9), ((np.abs(y - 32 - zig) < 1.5), .9), (((np.abs(y - 53) < 1.6) & (np.sin(a * 16) > .1)), .85)):
        m = m & inside; img[m, :3] = img[m, :3] * (1 - f * .8) + white * f * .8 * (0.75 + .25 * np.cos(u[m] + .4))[:, None]
    return outline(img)

def chest():
    H, W = 70, 96; y, x = np.mgrid[0:H, 0:W]
    v = 0.5 + noise(H, W, 10, 6) * .2; v += np.where(y < 28, 0.28 * np.cos((y - 9) / 15), -0.06)
    v[(y % 11 == 0) & (y > 28)] -= .35; v += np.sin(x * .25 + noise(H, W, 15, 2) * 9) * .05
    img = paint(v, WOOD, seed=2)
    corner = mask_poly(H, W, [(0, 27), (3, 12), (12, 3), (24, 0), (71, 0), (83, 3), (92, 12), (95, 27), (95, 69), (0, 69)]); img[..., 3] = corner * 255
    g = paint(0.62 + noise(H, W, 6, 9) * .3 + np.where(y < 28, .15, 0) - (x % 21) * .006, GOLD, seed=3)
    m = ((x < 8) | (x > 87) | ((x > 22) & (x < 30)) | ((x > 65) & (x < 73)) | ((y > 25) & (y < 32)) | (y > 63)) & corner
    m |= ((x - 47.5) ** 2 + (y - 36) ** 2 < 95)
    e = binary_dilation(m) & ~m & corner; img[e, :3] = WOOD[0]
    img[m] = g[m]
    img[((x - 47.5) ** 2 + (y - 35) ** 2 < 7) | ((np.abs(x - 47.5) < 1.6) & (y > 34) & (y < 42))] = (30, 14, 12, 255)
    return outline(img)

# --- pieces of the reference picture ---
HERE = os.path.dirname(os.path.abspath(__file__))
REF = np.asarray(Image.open(os.path.join(HERE, 'reference.png')).convert('RGB')).astype(np.uint8)
def shrink(a, w, h):
    """Smaller, without dark or light fringes at see-through edges"""
    a = a.astype(float); al = a[..., 3:] / 255; f = lambda c: np.asarray(Image.fromarray(c.astype(np.float32)).resize((w, h), Image.BOX))
    A = f(al[..., 0]); rgb = np.dstack([f(a[..., k] * al[..., 0]) for k in range(3)]) / np.maximum(A, .01)[..., None]
    return np.dstack([rgb, np.where(A > .5, 255., 0)])

def cut(x0, y0, x1, y1, w=None, h=None):
    a = np.dstack([REF[y0:y1, x0:x1].astype(float), np.full((y1 - y0, x1 - x0), 255.)])
    return shrink(a, w, h) if w else a

def shots(a):
    """Where arrows, sparks and their glow cross the stone"""
    c = a[..., :3]; hi, lo = c.max(2), c.min(2); m = (hi - lo > 95) & (hi > 150) | (hi > 215) | (c[..., 2] > c[..., 0] + 45) & (hi > 95)
    return binary_dilation(m, iterations=9)

def mend(a, bad):
    """The stonework runs in level courses, so a hole is filled from the nearest stone beside it"""
    i = distance_transform_edt(bad, sampling=(12, 1), return_distances=False, return_indices=True); out = a.copy(); out[bad] = a[i[0][bad], i[1][bad]]; return out

def shrine():
    """The gateway tower and its porch. It is the same on both sides, so each half mends the other"""
    a = cut(1143, 262, 1543, 1072); b = a[:, ::-1]; h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]
    ma, mb = shots(a), shots(b); c = np.abs(x - w / 2 + .5)
    shape = c < np.interp(np.arange(h), (0, 60, 100, 165, 188, 189, 310, 311, 342, 343, h), (106, 122, 130, 146, 150, 172, 172, 197, 197, 172, 172))[:, None]
    for q, m in ((a, ma), (b, mb)): m |= ((q[..., 2] > q[..., 0] - 2) & (y < 190)) | ~shape
    out = mend(np.where((ma & ~mb)[..., None], b, a), ma & mb)
    # The porch: its columns are whole only here and there, so the plain part of the shaft is repeated
    col = a[338:720, 308:374].copy(); spark = col[..., 0] > col[..., 2] + 92; col = mend(col, binary_dilation(spark, iterations=3)); col[147:257] = np.concatenate([col[102:147][::-1], col[102:147], col[102:122][::-1]])
    aisle = (y >= 400) & (y < 718) & (c < 172); out[aisle, :3] = (np.array((52, 62, 62)) - np.clip((y[aisle] - 400) / 318, 0, 1)[:, None] * 14)
    jamb = (c < 76) & (y > 388 + 50 * (1 - np.sqrt(np.clip(1 - (c / 76) ** 2, 0, 1)))) & (y < 718); out[jamb, :3] = STONE[2] * .85; out[jamb & (np.abs(c - 67) < 2), :3] = STONE[1]
    hall = (c < 58) & (y > 402 + 45 * (1 - np.sqrt(np.clip(1 - (c / 58) ** 2, 0, 1)))) & (y < 718); out[hall, :3] = (17, 27, 33)
    wide = np.interp(np.arange(382), (0, 10, 60, 90, 95, 255, 256, 345, 382), (33, 33, 32, 26, 22, 22, 25, 26, 33))[:, None]; col[..., 3] = (np.abs(np.arange(66) - 32.5) < wide) * 255
    over(out, col, 308, 338); over(out, col[:, ::-1], w - 374, 338)
    out[..., 3] = shape * 255; return out

def door():
    """The gateway's porch around a portal"""
    a = shrine()[153:720]; h, w = a.shape[:2]; y, x = np.mgrid[0:h, 0:w]; c = np.abs(x - w / 2 + .5)
    m = mask_poly(h, w, [(199, 2), (222, 30), (262, 60), (300, 92), (310, 60), (322, 38), (352, 38), (366, 60), (372, 140), (398, 172), (398, 198), (372, 210), (372, 566), (28, 566), (28, 210), (2, 198), (2, 172), (28, 140), (34, 60), (48, 38), (78, 38), (90, 60), (100, 92), (138, 60), (177, 30)])
    a[..., 3] = m * 255; a = shrink(a, 170, 230); a[..., :3] = np.clip(a[..., :3] * 1.12, 0, 255)
    y, x = np.mgrid[0:230, 0:170]; c = np.abs(x - 84.5)
    hole = (c < 42) & (y > 92 + (1 - np.sqrt(np.clip(1 - (c / 42) ** 2, 0, 1))) * 34) & (y < 222)
    rim = binary_dilation(hole, iterations=5) & ~hole & (y < 222); g = paint(.62 + noise(230, 170, 7, 3) * .35 - .25 * (x > 85), GOLD, seed=3); a[rim] = g[rim]; a[binary_dilation(rim) & ~rim & ~hole, :3] = STONE[0]
    glow = 1.02 - c / 58 - np.abs(y - 165) / 190 + noise(230, 170, 26, 8) * .35 + .1 * np.sin(y * .13 + noise(230, 170, 30, 4) * 8)
    t = paint(glow, TEAL, seed=8); a[hole] = t[hole]; return outline(a)

# Where each picture is held: the middle of a block, or the foot of a prop
MIDDLE, FOOT, TOP = (.5, .5), (.5, 1), (.5, 0)
def props(): return {'BreakableWall': (brick(), MIDDLE), 'Pot': (pot(), FOOT), 'Chest': (chest(), FOOT), 'Door': (door(), FOOT)}
EMBER = ramp('2a0a10', '5e1414', 'a32a16', 'e0561b', 'ffa033', 'ffe58a')
def grid(h, w): return np.mgrid[0:h, 0:w]
def blank(h, w): return np.zeros((h, w, 4))
def shape(h, w, pts): m = Image.new('1', (w, h)); ImageDraw.Draw(m).polygon([tuple(p) for p in pts], fill=1); return np.array(m)
def flame(k):
    """One of four pictures of a jet of fire"""
    H, W = 270, 84; y, x = grid(H, W); t = 1 - y / H; wob = np.sin(y / 21. + k * np.pi / 2) * 9 * t + noise(H, W, 18, k + 3) * 16; half = 30 * (1 - t) ** .5 * (.6 + .4 * np.sin(np.pi * np.clip(t * 1.1, 0, 1))) + 5; u = np.abs(x - W / 2 + wob) / half
    img = blank(H, W)
    for lim, c in ((1.15, 2), (.95, 3), (.66, 4), (.36, 5)): img[(u < lim) & (t < 1.03 - .16 * lim - .04 * (k % 2))] = (*EMBER[c], 255)
    return img

def mote(name):
    """What drifts through the air: rain, petals, dust, sparks"""
    c = np.array(MOTES[name], float)
    if name in ('Jungle', 'Aqueduct'): img = blank(46, 5); img[:, 1:4] = (*c, 110); img[8:, 2] = (*c, 200); return img
    if name in ('Grove', 'Temple', 'Palace'): img = blank(12, 16); m = shape(12, 16, [(0, 7), (6, 1), (15, 3), (9, 10)]); img[m] = (*(c if name != 'Palace' else np.array((226, 60, 84))), 255); img[4:6, 5:11, :3] = np.clip(c * 1.15, 0, 255); return img
    img = blank(12, 12); y, x = grid(12, 12); d = np.hypot(x - 5.5, y - 5.5); img[d < 6] = (*c, 70); img[d < 3] = (*np.clip(c * 1.1, 0, 255), 235); return img

def pack(name, pics, folder):
    """Places the pictures on one sheet, each with its edge repeated round it so that no seams show"""
    M = 2; frames = {}; left = FAR_W + 4; W = left + pics['Near'][0].shape[1] + 8; places = {'Far': (0, 0), 'Near': (left, 0), 'Mass': (0, FAR_H + 4)}; x, y, row = left, pics['Near'][0].shape[0] + 8, 0
    for n, (a, _) in sorted(pics.items(), key=lambda p: -p[1][0].shape[0]):
        if n in places: continue
        h, w = a.shape[0] + 2 * M, a.shape[1] + 2 * M
        if x + w > W: x, y, row = left, y + row, 0
        places[n] = (x, y); x += w; row = max(row, h)
    H = max(places[n][1] + pics[n][0].shape[0] + 2 * M for n in places); sheet = np.zeros((H, W, 4), np.uint8)
    for n, (a, piv) in pics.items():
        h, w = a.shape[:2]; px, py = places[n]; sheet[py:py + h + 2 * M, px:px + w + 2 * M] = np.pad(np.clip(a, 0, 255).astype(np.uint8), ((M, M), (M, M), (0, 0)), 'edge'); size = {'w': w, 'h': h}
        frames[name + '_' + n] = {'frame': {'x': px + M, 'y': py + M, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': {'x': piv[0], 'y': piv[1]}}
    file = name + '_Sheet.png'; Image.fromarray(sheet).save(os.path.join(folder, file), compress_level=9)
    json.dump({'frames': frames, 'meta': {'app': 'build_level.py', 'image': file, 'format': 'RGBA8888', 'size': {'w': W, 'h': H}, 'scale': '1', 'target': 'paper2d'}}, open(os.path.join(folder, name + '_Sheet.paper2dsprites'), 'w'), indent=1)
    print('%s: %d pictures, %d x %d' % (name, len(frames), W, H))
