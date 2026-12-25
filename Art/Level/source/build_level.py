"""Paints the temple level: blocks, props and what is seen behind them, and packs the sprite sheet.

One pixel is one Unreal unit; a block is 100 x 100. Needs numpy, scipy and Pillow. Run: python3 build_level.py
"""
import json
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy.ndimage import gaussian_filter, zoom, binary_dilation

def ramp(*hexes): return np.array([[int(h[i:i+2], 16) for i in (0, 2, 4)] for h in hexes], float)
STONE = ramp('1d1830', '2c2543', '3d3558', '52496f', '6a6187', '877d9f', 'aaa0b8')
GOLD = ramp('4a2413', '7d4518', 'b3701f', 'dc9d2e', 'f6cc57', 'fff0a6')
CLAY = ramp('32120f', '59211a', '853724', 'ae5432', 'd07a48', 'eba46c')
WOOD = ramp('21100d', '3b1d14', '59301c', '7a4726', '9c6335', 'bf8650')
TEAL = ramp('0c2c3a', '125064', '1b7f8c', '39b3b0', '86e2d3', 'e2fff2')
BACK = ramp('0f0d1e', '15122a', '1d1937', '272145', '332b54', '413663')
SKY = ramp('1a1533', '2b1f47', '452b57', '683a5e', '93505c', 'c0705a', 'dd9660')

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

def floor(seed, S=100):
    img = paint(wall(seed), STONE, seed=seed)
    # A gold lotus border under a worn step
    y, x = np.mgrid[0:S, 0:S]
    step = paint(stone(12, S, seed + 5, 0.72, 1), STONE, seed=seed); over(img, step)
    band = 0.35 + noise(20, S, 14, seed + 9) * 0.15; band[0] -= .3; band[-1] -= .3
    over(img, paint(band, STONE, seed=seed), 0, 12)
    for cx in (0, 25, 50, 75, 100):
        for dx, tall, wide in ((-7, 9, 4.5), (7, 9, 4.5), (0, 14, 5)):
            yy, xx = np.mgrid[0:S, 0:S]
            t = (30 - yy) / tall
            half = wide * np.sin(np.clip(t, 0, 1) * np.pi) ** 0.7 * (1.1 - 0.5 * np.clip(t, 0, 1))
            m = (t > 0) & (t < 1) & (np.abs(xx - cx - dx) <= half)
            lit = 0.75 - 0.5 * np.abs(xx - cx - dx) / wide + 0.25 * t - (xx > cx + dx) * 0.15
            g = paint(lit + noise(S, S, 7, seed + 3) * .25, GOLD, seed=seed); g[..., 3] = np.where(m, 255, 0)
            e = binary_dilation(m) & ~m; img[e, :3] = STONE[0]
            over(img, g)
    img[29:31, :, :3] = GOLD[2]; img[31, :, :3] = STONE[0]
    img[:1, :, :3] = STONE[6]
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

def door():
    H, W = 230, 170; y, x = np.mgrid[0:H, 0:W]; c = np.abs(x - W / 2 + .5)
    img = np.zeros((H, W, 4))
    top = mask_poly(H, W, [(0, 62), (12, 48), (12, 40), (30, 34), (30, 26), (52, 20), (56, 10), (76, 7), (85, 0), (94, 7), (114, 10), (118, 20), (140, 26), (140, 34), (158, 40), (158, 48), (169, 62)])
    frame = top | ((y >= 62) & (c < 78)) | ((y > 212))
    v = 0.46 + noise(H, W, 20, 12) * .22 - .1 * (x > W / 2)
    for yy in (62, 48, 34, 20, 212): v[yy:yy + 2] -= .35; v[yy + 2:yy + 4] += .25
    v[(np.abs(c - 62) < 1.2) & (y > 62)] -= .3; v[(np.abs(c - 60) < 1) & (y > 62)] += .2
    s = paint(cracks(v, 3, 6), STONE, seed=5); s[..., 3] = frame * 255; over(img, s)
    hole = (c < 46) & (y > 98 + (1 - np.sqrt(np.clip(1 - (c / 46) ** 2, 0, 1))) * 34) & (y < 213)
    rim = binary_dilation(hole, iterations=6) & ~hole & (y < 213)
    g = paint(.62 + noise(H, W, 7, 3) * .35 - .25 * (x > W / 2), GOLD, seed=3); img[rim] = g[rim]
    img[binary_dilation(rim) & ~rim & ~hole & frame, :3] = STONE[0]
    glow = 1.02 - c / 62 - np.abs(y - 165) / 190 + noise(H, W, 26, 8) * .35 + .1 * np.sin(y * .13 + noise(H, W, 30, 4) * 8)
    t = paint(glow, TEAL, seed=8); img[hole] = t[hole]
    for px, py, r in ((85, 80, 7), (40, 52, 4), (130, 52, 4), (85, 27, 4)):    # lotus studs
        m = (x - px) ** 2 + (y - py) ** 2 < r * r; img[binary_dilation(m, iterations=2), :3] = STONE[0]; img[m] = g[m]
    return outline(img)

def lamp():
    H, W = 120, 44; img = np.zeros((H, W, 4)); y, x = np.mgrid[0:H, 0:W]; c = np.abs(x - 21.5)
    ch = (c < 1.6) & (y < 84); img[ch] = (*GOLD[1], 255); img[ch & (y % 6 < 3)] = (*GOLD[3], 255)
    b, _ = turned(26, 40, [(0, 19), (5, 19), (13, 12), (18, 5), (22, 3), (25, 5)], GOLD, 5); over(img, outline(b), 2, 92)
    for r, col in ((9, (255, 140, 40)), (6, (255, 205, 80)), (3, (255, 248, 210))):
        yy = (y - 86) / 1.7; m = (c + np.clip(-yy, 0, 9) * .5 < r) & (np.abs(yy) < r); img[m] = (*col, 255)
    return img

def far(W=2400, H=1400, horizon=1000):
    """Dusk sky, the eclipse and gopuram towers far off. It follows the camera, a little slower"""
    y, x = np.mgrid[0:H, 0:W]
    n = noise(H, W, 150, 1) * .12 + noise(H, W, 40, 2) * np.clip(1 - np.abs(y - 760) / 340, 0, 1) * .12
    img = paint(np.clip((y - 250) / (horizon - 250), 0, 1) ** 1.3 * .72 + n, SKY, .12, 1)
    img[..., :3] *= .62
    ex, ey = 1290, 560; img[(x - ex) ** 2 + (y - ey) ** 2 < 86 ** 2, :3] = SKY[6] * .9; img[(x - ex + 8) ** 2 + (y - ey + 4) ** 2 < 80 ** 2, :3] = SKY[0] * .75
    def tower(cx, base, tiers, w, col):
        yb = base; ww = w
        for t in range(tiers):
            h = int(w * .19 * (1 - t * .035)); half = ww / 2
            m = (y <= yb) & (y > yb - h) & (np.abs(x - cx) < half + 3 * (y > yb - 5)); img[m, :3] = col
            for k in range(int(ww // 16)):    # niches
                nx = cx - half + 8 + k * 16; img[(np.abs(x - nx) < 3) & (y < yb - 7) & (y > yb - h + 6), :3] = col * .7
            img[(np.abs(y - yb + h - 1) < 1.5) & (np.abs(x - cx) < half), :3] = col * 1.18
            yb -= h; ww *= .86
        for k in range(5):
            nx = cx + (k - 2) * ww * .2; img[(np.abs(x - nx) < 4 * np.clip((y - yb + 26) / 26, 0, 1)) & (y <= yb) & (y > yb - 26), :3] = col
    for cx, tiers, w, col in ((190, 8, 300, (62, 38, 74)), (560, 9, 330, (58, 36, 72)), (980, 7, 230, (66, 40, 74)), (1560, 10, 380, (50, 32, 68)), (1900, 7, 240, (66, 40, 74)), (2230, 9, 320, (56, 35, 71))):
        tower(cx, horizon, tiers, w, np.array(col, float))
        img[(y > horizon) & (np.abs(x - cx) < w / 2 + 14), :3] = np.array(col) * .8        # its base, seen through pits
    return np.clip(img, 0, 255)

NEAR_TOP, NEAR_BOTTOM = 1500, -400      # heights above the middle of the floor blocks
def near(W=1650):
    """A row of temple pillars with lamps between them, see-through elsewhere. It repeats every W pixels"""
    H = NEAR_TOP - NEAR_BOTTOM; row = lambda z: NEAR_TOP - z; img = np.zeros((H, W, 4)); y, x = np.mgrid[0:H, 0:W]
    for i, px in enumerate(range(119, W, 330)):
        w = 92; v = .55 + noise(H, w, 24, 30 + i) * .25; xx = np.arange(w)
        v += .28 * np.cos((xx / w - .3) * 3.2)[None] - .22; v -= (np.abs((xx % 18) - 9) > 7.6)[None] * .18
        for z in (1080, 840, 600, 230, 110): v[row(z):row(z) + 4] -= .4; v[row(z) + 4:row(z) + 8] += .2
        for lampz in (560, 1010):                 # warm light in rings
            gx, gy = (px + 211) % W, row(lampz)
            dx = np.abs(x - gx); dx = np.minimum(dx, W - dx); g = np.floor(np.exp(-((dx ** 2 + (y - gy) ** 2) / (2 * 62 ** 2))) * 6) / 6
            m = (img[..., 3] < 250) & (g > 0); img[m] = np.dstack([np.full(g.shape, 214.), np.full(g.shape, 120.), np.full(g.shape, 48.), g ** 1.7 * 74])[m]
        over(img, paint(v, BACK, seed=i), px, 0)
        for z, ww in ((1118, 128), (1142, 164), (1166, 210), (82, 124), (56, 150)): over(img, paint(stone(28 if z < 200 else 24, ww, i * 9 + z, .55, 0), BACK, seed=i), px + (w - ww) // 2, row(z))
    over(img, paint(stone(H - row(1190), W, 99, .4, 0)[:row(1190)], BACK, seed=9)[:row(1190)], 0, 0)
    l = lamp(); l[..., :3] *= .72
    for px in range(119, W, 330):
        for lampz in (560, 1010):
            gx, gy = (px + 211) % W, row(lampz)
            for at in (gx - 22, gx - 22 - W, gx - 22 + W): over(img, l, at, gy - 88)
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
    return {'Floor1': (floor(1), MIDDLE), 'Floor2': (floor(2), MIDDLE), 'Floor3': (floor(4), MIDDLE), 'Wall1': (paint(wall(1), STONE, seed=1), MIDDLE), 'Wall2': (paint(wall(2), STONE, seed=2), MIDDLE), 'Wall3': (paint(wall(5), STONE, seed=5), MIDDLE),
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
    Image.fromarray(sheet).save(os.path.join(out, 'Temple_Sheet.png'), optimize=True)
    json.dump({'frames': frames, 'meta': {'app': 'build_level.py', 'image': 'Temple_Sheet.png', 'format': 'RGBA8888', 'size': {'w': sheet.shape[1], 'h': sheet.shape[0]}, 'scale': '1', 'target': 'paper2d'}}, open(os.path.join(out, 'Temple_Sheet.paper2dsprites'), 'w'), indent=1)
    print('%d pictures' % len(frames))

if __name__ == '__main__': main()
