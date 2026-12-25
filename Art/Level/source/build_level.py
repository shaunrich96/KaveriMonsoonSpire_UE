"""Paints the temple level: blocks, props and what is seen behind them, and packs the sprite sheet.

The pillars, gopuram, lamps, vines and floor edge are cut from reference.png, a scene chosen for the look of the game;
arrows and shots that cross them there are painted out. The rest is drawn here in the same colours.
One pixel is one Unreal unit; a block is 100 x 100. Needs numpy, scipy and Pillow. Run: python3 build_level.py
"""
import json
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import binary_closing, binary_dilation, binary_fill_holes, distance_transform_edt, gaussian_filter, label, zoom

def ramp(*hexes): return np.array([[int(h[i:i+2], 16) for i in (0, 2, 4)] for h in hexes], float)
STONE = ramp('1a1512', '2e251d', '463829', '5f4c37', '7a6348', '9a8160', 'bda47e')
GOLD = ramp('4a2413', '7d4518', 'b3701f', 'dc9d2e', 'f6cc57', 'fff0a6')
CLAY = ramp('32120f', '59211a', '853724', 'ae5432', 'd07a48', 'eba46c')
WOOD = ramp('21100d', '3b1d14', '59301c', '7a4726', '9c6335', 'bf8650')
TEAL = ramp('0c2c3a', '125064', '1b7f8c', '39b3b0', '86e2d3', 'e2fff2')
WATER = ramp('0d2a33', '123a44', '1b4f58', '27666c', '3b8486', '6fb3ae')
SKY = ramp('4f93ad', '66a9bc', '82bfca', 'a3d3d6', 'c6e4e0')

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

def wall(seed, S=100):
    """A course of cut blocks, joints staggered; the joints meet the next tile's"""
    v = np.zeros((S, S))
    for r, (y0, y1) in enumerate(((0, 34), (34, 67), (67, S))):
        cut = (0, 50, S) if r % 2 == 0 else (-25, 25, 75, 125)
        for k in range(len(cut) - 1):
            x0, x1 = cut[k], cut[k + 1]
            half = (r % 2 == 1) and (k in (0, len(cut) - 2))
            s = 900 + r * 7 if half else seed * 31 + r * 7 + k    # a block cut by the edge must match its other half
            b = stone(y1 - y0, x1 - x0, s, 0.42, 1)
            a0, a1 = max(0, x0), min(S, x1)
            v[y0:y1, a0:a1] = b[:, a0 - x0:a1 - x0]
    return v

def floor(seed, x0, x1, moss=None, S=100):
    """The worn slabs and carved edge of the reference's walkway, over cut blocks"""
    img = paint(wall(seed), STONE, seed=seed); img[..., :3] *= 1.08
    edge = cut(x0, 1262, x1, 1337, S, 40); edge[:3, :, :3] = edge[:3, :, :3] * .4 + STONE[6] * .6; edge[3:, :, :3] *= 1.12
    over(img, edge); img[40:43, :, :3] = STONE[0]; img[43:46, :, :3] *= .6
    if moss:
        m = cut(*moss); g = m[..., 1] - np.maximum(m[..., 0], m[..., 2]); m[..., 3] = np.where(binary_closing(g > 4), 255, 0); over(img, m, 24, 0)
    return img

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

def pillar():
    """Capital, plain shaft, carved panel and foot. The shaft is from another pillar, since shots hide this one's"""
    cap = cut(940, 210, 1246, 575); h, w = cap.shape[:2]; y, x = np.mgrid[0:h, 0:w]
    left = mask_poly(h, w, [(2, 48), (4, 92), (22, 104), (34, 90), (40, 100), (62, 112), (66, 132), (88, 140), (98, 152), (93, 170), (103, 182), (103, 364), (153, 364), (153, 0), (96, 0), (96, 48)])
    cap[..., 3] = (left | left[:, ::-1]) * 255; cap[(cap[..., 2] > cap[..., 0] - 4) & (cap[..., 1] > 70), 3] = 0; cap[..., 3] = binary_fill_holes(cap[..., 3] > 0) * 255
    shaft = cut(408, 718, 508, 888); shaft = np.concatenate([shaft, shaft[::-1]]); shaft[168:172, :, :3] *= .45; shaft[:, 66:, :3] *= .74
    foot = cut(1003, 903, 1187, 1188); fh, fw = foot.shape[:2]
    foot[..., 3] = mask_poly(fh, fw, [(42, 0), (147, 0), (147, 145), (160, 152), (160, 172), (166, 180), (166, 252), (182, 262), (183, 284), (8, 284), (10, 262), (27, 252), (27, 180), (36, 172), (36, 152), (44, 145)]) * 255
    foot = np.where(shots(foot)[..., None], mend(foot, shots(foot)), foot)
    tone = cap[250:, 110:200, :3].mean((0, 1)) / shaft[..., :3].mean((0, 1)); shaft[..., :3] *= tone
    img = np.zeros((365 + 340 + fh, 306, 4)); over(img, shaft, 103, 365); over(img, foot, 61, 705); over(img, cap)
    return shrink(img, 153, img.shape[0] // 2)

def lamp(long):
    a = cut(548, 636, 672, 740); r, b = a[..., 0], a[..., 2]; m = binary_dilation(binary_fill_holes(r > b + 50), iterations=2); lab, _ = label(m); a[..., 3] = (lab == np.bincount(lab[m]).argmax()) * 255
    l = shrink(a, 74, 62); link = cut(600, 580, 622, 640); link[..., 3] = binary_dilation(link[..., 0] > link[..., 2] + 22) * 255; link = shrink(link, 13, 36)
    img = np.zeros((long, 74, 4))
    for z in range(long - 58, -36, -36): over(img, link, 31, z - 36)
    over(img, l, 0, long - 62); return img

def greenery(x0, y0, x1, y1, w, h, away=4, light=255):
    a = cut(x0, y0, x1, y1); g = a[..., 1]; a[..., 3] = binary_closing((g > a[..., 0] + away) & (g > a[..., 2] + away) & (a[..., 0] < light)) * 255
    lab, n = label(a[..., 3] > 0); size = np.bincount(lab.ravel()); size[0] = 0; a[size[lab] < 60, 3] = 0
    return shrink(a, w, h)

def parapet(w):
    """Rounded battlements over a carved railing, repeated"""
    a = cut(967, 442, 1024, 584, 38, 95); a[(a[..., 2] > a[..., 0] - 6) & (np.mgrid[0:95, 0:38][0] < 40), 3] = 0
    return np.concatenate([a] * (w // 38 + 1), 1)[:, :w]

def water(h, w, seed):
    """Still temple tank water with level glints"""
    y, x = np.mgrid[0:h, 0:w]; v = .34 + noise(h, w, 60, seed) * .07 - y / h * .15
    r = np.random.default_rng(seed)
    for _ in range(h * w // 2600):
        a, b, n = r.integers(0, h), r.integers(0, w), r.integers(12, 60); v[a:a + 2, b:b + n] += r.choice((-.18, .16, .3))
    return paint(v, WATER, .08, seed)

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

def far(W=2400, H=1400, foot=990):
    """The courtyard across the tank: sky, gopurams, palms and a pillared hall. It follows the camera, a little slower"""
    y, x = np.mgrid[0:H, 0:W]; img = paint(np.clip((y - 150) / 650, 0, 1) * .8 + noise(H, W, 200, 1) * .1, SKY, .05, 1)
    puff = noise(H, W, 170, 5, 5) + .5 * np.exp(-((y - 480) / 170.) ** 2) - .42; img[puff > 0, :3] = (205, 226, 222); img[puff > .1, :3] = (228, 238, 230)
    s = shrine(); hall = foot - 53; roof = hall - 268                          # rows of the hall's foot and of the parapet's foot
    tower = shrink(s[:312], 200, 156); tier = shrink(s[0:118], 200, 59)
    def gopuram(cx, at, k, haze):
        parts = []; w = 118 * k
        q = Image.fromarray(np.clip(tower, 0, 255).astype(np.uint8)); body = np.asarray(q.resize((int(200 * k), int(156 * k)), Image.BOX)).astype(float); parts.append(body)
        t = np.asarray(Image.fromarray(np.clip(tier, 0, 255).astype(np.uint8))).astype(float)
        for i in range(1, 6): f = k * .83 ** i; parts.append(np.asarray(Image.fromarray(t.astype(np.uint8)).resize((int(200 * f), int(59 * f ** .7 * k ** .3)), Image.BOX)).astype(float))
        yy = at
        for q in parts: yy -= q.shape[0]; e = q.copy(); e[..., 3] = np.where(e[..., 3] > 128, 255, 0); over_haze(img, e, int(cx - q.shape[1] / 2), int(yy), haze)
        bw = int(parts[-1].shape[1] * .62); bh = int(46 * k); ys, xs = np.mgrid[0:bh, 0:bw]; u = (xs - bw / 2 + .5) / (bw / 2)      # the barrel roof and its row of brass pots
        b = paint(.72 - .3 * np.abs(u + .2) - (np.abs(ys - bh * .75) < 2) * .3 + .1 * np.sin(xs * 1.2), STONE, seed=4); b[..., 3] = np.where(ys > bh * (1 - np.sqrt(np.clip(1 - np.abs(u) ** 3, 0, 1))), 255, 0); outline(b, (50, 38, 28)); over_haze(img, b, int(cx - bw / 2), yy - bh + 2, haze)
        for i in range(5):
            f, _ = turned(int(26 * k), int(12 * k), [(0, .6), (9 * k, 1), (11 * k, 5 * k), (18 * k, 5 * k), (21 * k, 2), (26 * k, 4 * k)], GOLD, 5); over_haze(img, f, int(cx + (i - 2) * bw * .2 - 6 * k), int(yy - bh - 17 * k + abs(i - 2) * 2 * k), haze)
    def over_haze(base, top, px, py, haze): t = top.copy(); t[..., :3] = t[..., :3] * (1 - haze) + np.array((150, 196, 200)) * haze; over(base, t, px, py)
    gopuram(300, roof - 20, 1.05, .3); gopuram(2080, roof - 20, 1.05, .3)
    palm = greenery(700, 312, 886, 455, 186, 143, 0, 150); crown = np.concatenate([palm[:, :0:-1], palm], 1); over(crown, palm[:, ::-1], 14); over(crown, palm, 171)
    palm = crown; yy, xx = np.mgrid[0:palm.shape[0], 0:palm.shape[1]]; palm[yy < 14 + 30 * noise(1, palm.shape[1], 24, 3) + (np.abs(xx - 185) / 34) ** 2, 3] = 0
    for i, px in enumerate((-160, 440, 680, 1370, 1640, 2190)):
        over(img, palm[:, ::-1] if i % 2 else palm, px, roof - palm.shape[0] - 10 - (i * 37 % 45))
    # The hall: columns before a dark aisle
    dim = np.clip((y - roof) / 268, 0, 1); shade = np.dstack([30 + 22 * dim, 42 + 20 * dim, 46 + 16 * dim]); aisle = (y >= roof) & (y < hall); img[aisle, :3] = shade[aisle]
    half = s[338:718, 59:126]; col = np.concatenate([half[:, ::-1], half], 1); u = np.abs(np.arange(134) - 66.5)
    col[..., 3] = (u < np.interp(np.arange(380), (0, 12, 54, 62, 80, 95, 255, 256, 345, 380), (67, 67, 50, 34, 26, 22, 22, 25, 26, 33))[:, None]) * 255; col = shrink(col, 84, 238); col[..., :3] *= .8
    for px in range(20, W, 137): over(img, col, px, roof + 30)
    over(img, paint(.5 + noise(34, W, 30, 6) * .3, STONE, seed=6), 0, roof - 4); img[roof + 28:roof + 31, :, :3] = STONE[0]
    p = parapet(W); over(img, p, 0, roof - 95)
    steps = paint(np.clip(.6 - ((y[:53] % 18) > 13) * .25 + noise(53, W, 26, 8) * .3, 0, 1), STONE, seed=8); steps[..., :3] *= .8; over(img, steps, 0, hall)
    cx = 1200; q = shrink(s, 200, 405); k = 1.2; q = np.asarray(Image.fromarray(np.clip(q, 0, 255).astype(np.uint8)).resize((int(200 * k), int(405 * k)), Image.NEAREST)).astype(float); yy, xx = np.mgrid[0:q.shape[0], 0:q.shape[1]]
    gopuram(cx, hall + 53 - q.shape[0] + int(156 * k), k, .06); over(img, q[int(150 * k):], cx - q.shape[1] // 2, hall + 53 - q.shape[0] + int(150 * k))
    over(img, water(H - foot, W, 3), 0, foot)
    img[roof - 95:, :, :3] *= .88; return np.clip(img, 0, 255)

NEAR_TOP, NEAR_BOTTOM = 1500, -400      # heights above the middle of the floor blocks
def near(W=1648):
    """Granite pillars that carry a carved beam, with brass lamps and vines. Below, the tank that pits open into. It repeats every W pixels"""
    H = NEAR_TOP - NEAR_BOTTOM; row = lambda z: NEAR_TOP - z; img = np.zeros((H, W, 4)); y, x = np.mgrid[0:H, 0:W]; gap = W // 4
    p = pillar(); p[..., :3] *= .84; top = row(50) - p.shape[0]
    def put(a, cx, py):
        for at in (-W, 0, W): over(img, a, cx - a.shape[1] // 2 + at, py)
    centres = [gap // 2 + i * gap for i in range(4)]
    for i, cx in enumerate(centres):
        long = (190, 120, 210, 150)[i]; gx, gy = (cx + gap // 2) % W, top + 26 + long - 38
        dx = np.abs(x - gx); dx = np.minimum(dx, W - dx); g = np.floor(np.exp(-((dx ** 2 + (y - gy) ** 2) / (2 * 48 ** 2))) * 7) / 7
        m = g > 0; img[m] = np.dstack([np.full(g.shape, 255.), np.full(g.shape, 176.), np.full(g.shape, 84.), g ** 1.6 * 62])[m]
        put(lamp(long), gx, top + 26)
        put(p, cx, top)
    beam = cut(1087, 146, 1414, 262, gap // 2, 58); beam[..., :3] *= .95; beam = np.concatenate([beam] * 8, 1)
    over(img, beam, 0, top - 32)
    rail = parapet(38 * 43)[:, :W]; rail = np.asarray(Image.fromarray(np.clip(rail, 0, 255).astype(np.uint8)).resize((W, 80), Image.NEAREST)).astype(float); rail[..., :3] *= .7; over(img, rail, 0, top - 110)
    v1 = greenery(30, 365, 336, 600, 214, 165); v2 = greenery(2330, 270, 2660, 545, 231, 192)
    for a, cx in ((v1, 150), (v2, 640), (v1[:, ::-1], 1010), (v2[:, ::-1], 1450)): a = a.copy(); a[..., :3] = np.clip(a[..., :3] * 1.25, 0, 255); put(a, cx, top - 30)
    yy = row(50); over(img, water(H - yy - 95, W, 9), 0, yy + 95); img[yy + 95:, :, :3] *= .8
    bank = np.concatenate([paint(wall(1 + i % 5), STONE, seed=i) for i in range(17)], 1)[:95, :W]; bank[..., :3] *= .5; over(img, bank, 0, yy)
    return np.clip(img, 0, 255)

def courses(w, h, seed, fade):
    """Plain masonry, for the ground under the floor and beyond the end walls, darker away from the light"""
    img = np.concatenate([np.concatenate([paint(wall((seed * 7 + i * 3 + j * 5) % 6 + 1), STONE, seed=i + j) for i in range(w // 100)], 1) for j in range(-(-h // 100))])[:h]
    img[..., :3] *= fade(*np.mgrid[0:h, 0:w])[..., None]; return img
def ground(seed): return courses(100, 400, seed, lambda y, x: np.floor(np.clip(.86 - y / 480, .16, 1) * 12) / 12)
def mass(): return courses(800, 750, 2, lambda y, x: np.full(y.shape, .42))

# Where each picture is held: the middle of a block, or the foot of a prop
MIDDLE, FOOT, TOP = (.5, .5), (.5, 1), (.5, 0)
def pictures():
    return {'Floor1': (floor(1, 636, 859), MIDDLE), 'Floor2': (floor(2, 1187, 1410, (1680, 1250, 1816, 1342, 60, 41)), MIDDLE), 'Floor3': (floor(4, 1410, 1633), MIDDLE), 'Wall1': (paint(wall(1), STONE, seed=1), MIDDLE), 'Wall2': (paint(wall(2), STONE, seed=2), MIDDLE), 'Wall3': (paint(wall(5), STONE, seed=5), MIDDLE),
            'BreakableWall': (brick(), MIDDLE), 'Pot': (pot(), FOOT), 'Chest': (chest(), FOOT), 'Door': (door(), FOOT), 'Ground1': (ground(1), TOP), 'Ground2': (ground(2), TOP), 'Ground3': (ground(3), TOP),
            'Mass': (mass(), MIDDLE), 'Far': (far(), MIDDLE), 'Near': (near(), (.5, NEAR_TOP / (NEAR_TOP - NEAR_BOTTOM)))}

def main():
    out = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); M = 2     # each picture's edge is repeated round it, so no seams show
    places = {'Far': (0, 0), 'Near': (2404, 0), 'Mass': (0, 1404)}; x, y = 808, 1404; frames = {}; pics = pictures()
    for n, (a, _) in pics.items():
        if n not in places:
            if x + a.shape[1] + 2 * M > 2400: x, y = 808, y + 404
            places[n] = (x, y); x += a.shape[1] + 2 * M
    sheet = np.zeros((2160, 4060, 4), np.uint8)
    for n, (a, piv) in pics.items():
        h, w = a.shape[:2]; px, py = places[n]; b = np.pad(np.clip(a, 0, 255).astype(np.uint8), ((M, M), (M, M), (0, 0)), 'edge'); sheet[py:py + h + 2 * M, px:px + w + 2 * M] = b
        size = {'w': w, 'h': h}
        frames['Temple_' + n] = {'frame': {'x': px + M, 'y': py + M, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': {'x': piv[0], 'y': piv[1]}}
    Image.fromarray(sheet).save(os.path.join(out, 'Temple_Sheet.png'), compress_level=9)
    json.dump({'frames': frames, 'meta': {'app': 'build_level.py', 'image': 'Temple_Sheet.png', 'format': 'RGBA8888', 'size': {'w': sheet.shape[1], 'h': sheet.shape[0]}, 'scale': '1', 'target': 'paper2d'}}, open(os.path.join(out, 'Temple_Sheet.paper2dsprites'), 'w'), indent=1)
    print('%d pictures' % len(frames))

if __name__ == '__main__': main()
