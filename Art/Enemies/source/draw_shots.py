"""Draws the enemies' shots and how each one breaks, and packs them as Shot_Sheet.

The shots belong to whoever throws them: the Imp's burning clay, the Guard's carved granite, the Spirit's wisps, the
Cultist's eclipse and the Archivist's palm leaves. Bosses throw the others too. All fly to the right; the game turns them. Needs numpy, scipy and Pillow. Run: python3 draw_shots.py
"""
import json
import math
import os
import numpy as np
from PIL import Image
from scipy import ndimage as nd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ENLARGE = 2                             # drawn small and enlarged; the game shows them at 0.45, so a pixel is 0.9 units, like the enemies'
INK = (24, 16, 26)
TAU = 2 * math.pi

# Ramps from shadow to light
FIRE = [(120, 26, 14), (190, 50, 16), (236, 98, 22), (252, 160, 44), (255, 214, 96), (255, 248, 200)]
CLAY = [(52, 20, 16), (92, 34, 20), (134, 52, 26), (176, 78, 36)]
STONE = [(48, 34, 30), (82, 58, 44), (118, 86, 60), (152, 116, 80), (186, 148, 104), (218, 184, 136), (244, 220, 176)]
GOLD = [(74, 36, 14), (132, 74, 20), (190, 120, 30), (232, 170, 52), (252, 214, 104), (255, 246, 190)]
WISP = [(38, 92, 104), (66, 138, 146), (108, 186, 186), (164, 226, 218), (216, 250, 242), (255, 255, 255)]
DUST = [(96, 66, 52), (138, 100, 76), (178, 138, 104), (212, 178, 140)]
LEAF = [(96, 58, 28), (146, 98, 46), (196, 148, 78), (230, 192, 116), (250, 226, 164), (255, 246, 214)]
THREAD = [(96, 14, 30), (160, 26, 40), (216, 60, 52)]
VIOLET = [(56, 18, 108), (96, 34, 170), (142, 62, 224), (190, 112, 250), (232, 184, 255)]

class Cell:
    """A small picture with (0, 0) in its middle."""
    def __init__(self, w, h):
        self.im = np.zeros((h, w, 4), np.uint8); y, x = np.mgrid[0:h, 0:w]; self.x, self.y = x - w / 2 + .5, y - h / 2 + .5
        self.weave = ((x + y) % 2 - .5) * .5
    def put(self, m, ramp, shade):
        r = np.array(ramp); i = np.clip(np.floor(np.broadcast_to(shade, m.shape) * len(r) + self.weave), 0, len(r) - 1).astype(int); self.im[m] = np.dstack([r[i], np.full(m.shape, 255)])[m]
    def blob(self, x, y, r, ramp, shade=None):
        d = np.hypot(self.x - x, self.y - y) / max(r, .1); self.put(d < 1, ramp, 1 - d if shade is None else shade)
    def done(self, ink=True):
        o = self.im.copy(); m = o[..., 3] > 0
        if ink: o[nd.binary_dilation(m) & ~m] = INK + (255,)
        return Image.fromarray(o).resize((o.shape[1] * ENLARGE, o.shape[0] * ENLARGE), Image.NEAREST)

def turned(c, a): return c.x * math.cos(a) + c.y * math.sin(a), -c.x * math.sin(a) + c.y * math.cos(a)
def noise(seed, n): return np.random.default_rng(seed).uniform(0, 1, n)

# ---------------------------------------------------------------- the shots

def ember(i, n):
    """A lump of the Imp's own cracked clay, burning."""
    c = Cell(64, 40); t = TAU * i / n; x, y = c.x - 14, c.y; back = np.clip(-x / 40, 0, 1)
    for width, ramp, k in ((15, FIRE[:3], 0), (11, FIRE[1:5], 1), (6.5, FIRE[3:], 2)):       # three tongues, one inside the other
        sway = back * (4 * np.sin(x / 6 + t + k) + 2.5 * np.sin(x / 3.1 + 2 * t)); r = width * (1 - (back * (1 + .28 * k)) ** 1.25) * (1 + .16 * np.sin(x / 3.5 + 2 * t + k))
        c.put((x < 4) & (np.abs(y - sway) < r) | (np.hypot(x, y) < width), ramp, .95 - .75 * np.abs(y - sway) / width - .2 * back)
    for k, (p, s) in enumerate(zip(noise(3, 5), noise(4, 5))): q = (p + i / n) % 1; c.blob(8 - 36 * q, (s - .5) * 26, 1.6 * (1 - q) + .5, FIRE[3:], .5)   # sparks
    lump = np.hypot(x / 9.5, y / 8.8) < 1 + .06 * np.sin(5 * np.arctan2(y, x)); c.put(lump, CLAY, .72 - .045 * y + .015 * x)
    u, v = turned(c, 0); crack = np.abs(np.sin((x + 2 * np.sin(y / 2.2)) / 2.9)) < .24; crack |= np.abs(y - 2.2 * np.sin(x / 2.4) - .5) < .8
    c.put(lump & crack, FIRE[2:], .55 + .25 * math.sin(t)); return c.done()

def boulder(i, n):
    """A broken piece of temple carving with half a lotus on it."""
    c = Cell(52, 52); a = TAU * i / n; u, v = turned(c, a); ang = np.arctan2(v, u); r = np.hypot(u, v)
    edge = 20 + 2.2 * np.sin(3 * ang + .6) + 1.5 * np.sin(5 * ang + 2); m = (r < edge) & (u < 15.5)
    light = .52 - .42 * (c.x * .45 + c.y * .8) / 20; c.put(m, STONE, light)                    # the light stays up left while it turns
    flat = m & (r < edge - 4) & (u < 12)
    for ring, (far, off) in enumerate(((15, 0), (9.5, .5))):
        k = ((ang / TAU * 8 + off + .5) % 1) - .5; leaf = np.abs(k) < .43 * np.sqrt(np.clip(1 - ((r - far * .55) / (far * .5)) ** 2, 0, 1)); rim = leaf & (np.abs(k) > .30 * np.sqrt(np.clip(1 - ((r - far * .55) / (far * .5)) ** 2, 0, 1)))
        c.put(flat & leaf, STONE, light + .16 + .06 * ring); c.put(flat & rim, STONE, light - .24)
    c.put(flat & (r < 3.6), GOLD, light + .15); chip = m & (np.abs(u - 2 - 3 * np.sin(v / 4)) < .7) & (v > 5); c.put(chip, STONE, 0.02); return c.done()

def wheel(i, n):
    """A stone chariot wheel, like the ones on Hampi's temple car. Eight spokes, so n frames turn it by an eighth."""
    c = Cell(104, 104); a = TAU / 8 * i / n; u, v = turned(c, a); r, ang = np.hypot(u, v), np.arctan2(v, u); light = .50 - .34 * (c.x * .5 + c.y * .8) / 46
    k = ((ang / TAU * 8 + .5) % 1 - .5) * TAU / 8 * r                                         # distance from the nearest spoke
    rim = (r < 46) & (r > 31); spoke = (r < 33) & (np.abs(k) < 2.6 + 2.6 * np.exp(-((r - 21) / 4.5) ** 2)); hub = r < 12.5
    c.put(rim | spoke, STONE, light); c.put(spoke & ~rim & (np.abs(k) < 1), STONE, light + .24); c.put(spoke & ~rim & (np.abs(r - 21) < 2.2), GOLD, light + .2)
    for q in (44.8, 38.7, 32.2): c.put(rim & (np.abs(r - q) < .8), STONE, light + (.26 if q > 40 else -.3))
    leaf = np.abs(((ang / TAU * 24 + .5) % 1) - .5); c.put(rim & (r > 39.5) & (r < 44) & (leaf > .36), STONE, light - .32)      # a petalled rim
    c.put(rim & (np.abs(r - 35.5) < 2) & (np.hypot((((ang / TAU * 32) % 1) - .5) * TAU / 32 * r, r - 35.5) < 1.9), GOLD, light + .22)   # brass studs
    c.put(hub, STONE, light + .06); k = np.abs(((ang / TAU * 8 + .5) % 1) - .5); c.put(hub & (r > 5) & (k > .40), STONE, light - .3); c.put(hub & (r > 11.2), STONE, light - .3); c.put(r < 4.6, GOLD, light + .2)
    return c.done()

def wisp(i, n):
    """A small lamp flame of the Spirit's light that trails its dust."""
    c = Cell(74, 40); t = TAU * i / n; x, y = c.x / 1.45 - 13, c.y / 1.45; back = np.clip(-x / 32, 0, 1); sway = back * 3.6 * np.sin(x / 5 + t)
    c.put((x < 0) & (np.abs(y - sway * 1.3) < 6.5 * (1 - back) ** .7 * (.75 + .35 * np.sin(x / 3 + 2 * t))), DUST, .9 - .8 * back)
    for width, ramp in ((8.6, WISP[:3]), (6.2, WISP[2:5]), (3.6, WISP[4:])): c.put(np.where(x < 0, np.abs(y - sway) < width * (1 - np.clip(-x / (width * 2.6), 0, 1)) ** .8, np.hypot(x * 1.0, y) < width), ramp, .9 - .5 * np.abs(y) / width)
    return c.done()

def eclipse(i, n):
    """The Cultist's mask of the sun: a black disc, a violet ring and brass rays. Twelve rays, so n frames turn it by a twelfth."""
    c = Cell(60, 60); a = TAU / 12 * i / n; u, v = turned(c, a); r, ang = np.hypot(u, v), np.arctan2(v, u); k = np.abs(((ang / TAU * 12 + .5) % 1) - .5); long = np.floor(ang / TAU * 12 + .5) % 2 == 0
    glow = 24 + 1.2 * math.sin(TAU * i / n); c.put(r < glow, VIOLET, 1.25 - r / glow)
    tip = np.where(long, 28.5, 24); c.put((r > 13) & (r < tip) & (k * TAU / 12 * r < (tip - r) * .27), GOLD, .66 - .012 * (c.x + c.y))
    c.put((r < 14.6), GOLD, .62 - .035 * (c.x + c.y)); c.put(r < 12, [(12, 6, 20), (30, 12, 48)], .3 + .25 * (r > 10.4)); d = np.hypot(c.x + 4.6, c.y + 5); c.put((r < 11) & (np.abs(d - 5) < .7) & (c.x + c.y < -9), VIOLET, .7); return c.done()

def leaf(i, n):
    """A page of the Archivist's palm-leaf book, written on, that trails the thread it was bound with."""
    c = Cell(84, 34); t = TAU * i / n; x, y = c.x - 9, c.y; back = np.clip((-x - 24) / 24, 0, 1)
    for k in (-1, 1): c.put((x < -22) & (np.abs(y - back * (5 * np.sin(x / 5 + t) + 3 * k)) < 1.5), THREAD, .9 - .5 * back)
    bend = 2.2 * np.sin(x / 13 + t); v = y - bend; half = 5.8; m = (x > -29) & (x < 32) & (np.abs(v) < half) & (np.abs(v) + np.abs(x - 1.5) < 34.5)
    c.put(m, LEAF, .60 - .035 * v + .2 * np.cos(x / 13 + t)); c.put(m & (np.abs(v) > half - 1.4), LEAF, .12)
    for row in (-2.6, .2, 3.): c.put(m & (np.abs(v - row) < .6) & (np.abs(x) < 26) & (np.sin(x * 1.9 + row * 5) + np.sin(x * .83 + row) > -.35) & (np.abs(np.abs(x) - 13) > 3), LEAF, .02)   # writing
    for hole in (-13, 13): c.blob(hole, float(2.2 * math.sin(hole / 13 + t)), 1.6, [(48, 22, 14)], .5)
    return c.done()

# ---------------------------------------------------------------- how they break

def scatter(c, i, n, seed, count, reach, size, ramps, fall=0.):
    t = (i + 1) / n; a, s, z, w = noise(seed, count) * TAU, noise(seed + 1, count), noise(seed + 2, count), noise(seed + 3, count)
    for k in range(count):
        d = reach * (.35 + .65 * s[k]) * (1 - (1 - t) ** 2.2); c.blob(d * math.cos(a[k]), d * math.sin(a[k]) + fall * t * t, size * (.5 + .5 * z[k]) * (1 - t) ** .7 + .4, ramps[int(w[k] * len(ramps))], None if size > 5 else .75 - .5 * t)
def flash(c, i, ramp, r):
    if i < 3: q = np.hypot(c.x, c.y); a = np.arctan2(c.y, c.x); c.put(q < r * (.7, 1, .55)[i] * (.62 + .38 * np.abs(np.cos(a * 4)) ** 3), ramp, 1.15 - q / r)
def ember_break(i, n):
    c = Cell(84, 84); scatter(c, i, n, 11, 16, 34, 10, [FIRE[:4], FIRE[1:5], FIRE[2:]]); scatter(c, i, n, 15, 9, 38, 3.4, [CLAY], 10); flash(c, i, FIRE[3:], 24); return c.done()
def stone_break(i, n):
    c = Cell(108, 108); scatter(c, i, n, 21, 13, 40, 9, [DUST, DUST[1:]]); t = (i + 1) / n
    for k in range(13):                                                                        # square chips, some with gilding
        a, s = noise(25, 13)[k] * TAU, noise(26, 13)[k]; d = 46 * (.4 + .6 * s) * (1 - (1 - t) ** 2); u, v = c.x - d * math.cos(a), c.y - d * math.sin(a) + 4 - 20 * t * t; q = a + 5 * t; z = (3 + 4 * s) * (1 - t ** 3)
        c.put((np.abs(u * math.cos(q) + v * math.sin(q)) < z) & (np.abs(v * math.cos(q) - u * math.sin(q)) < z * .7), GOLD if k % 5 == 0 else STONE, .72 - .05 * v)
    flash(c, i, STONE[4:], 24); return c.done()
def wheel_break(i, n):
    """The wheel itself comes apart: eight pieces of rim, eight spokes and the hub fly up, turn and fall."""
    c = Cell(224, 200); whole = np.array(wheel(0, 4))[::ENLARGE, ::ENLARGE]; whole[(whole[..., :3] == INK).all(2)] = 0; h, w = whole.shape[:2]; t = (i + 1) / n; y0 = 10
    y, x = np.mgrid[0:h, 0:w]; u, v = x - w / 2 + .5, y - h / 2 + .5; r, ang = np.hypot(u, v), np.arctan2(v, u); rim = r > 31
    part = np.where(r < 12.5, 16, np.where(rim, np.floor(ang / TAU * 8 + 8.0).astype(int) % 8, 8 + np.floor(ang / TAU * 8 + 8.5).astype(int) % 8))
    for k in range(9): a = noise(51, 9)[k] * TAU; d = 52 * (1 - (1 - t) ** 2) * (.4 + .6 * noise(52, 9)[k]); c.blob(d * math.cos(a), y0 + 14 + d * .5 * math.sin(a), 15 * (1 - t) ** .8 + .3, DUST)      # dust behind the pieces
    rnd = np.random.default_rng(53); push = rnd.uniform(.75, 1.25, 17); spin = rnd.uniform(-5, 5, 17); order = list(range(16, -1, -1))
    for k in order:
        m = part == k; cu, cv = u[m & (whole[..., 3] > 0)].mean(), v[m & (whole[..., 3] > 0)].mean(); a = math.atan2(cv, cu); far = 62 * push[k] * (1.1 if k < 8 else .7)
        dx, dy = (cu + far * t * math.cos(a), cv + far * t * math.sin(a) * .8 - 62 * push[k] * t + 100 * t * t) if k < 16 else (6 * t, -55 * t + 90 * t * t)
        q, s = spin[k] * t, 1 if t < .7 else max(.05, 1 - (t - .7) / .32); px, py = c.x - dx, c.y - y0 - dy                                        # they shrink away at the end
        iu = np.round((px * math.cos(q) + py * math.sin(q)) / s + cu + w / 2 - .5).astype(int); iv = np.round((-px * math.sin(q) + py * math.cos(q)) / s + cv + h / 2 - .5).astype(int)
        ok = (iu >= 0) & (iu < w) & (iv >= 0) & (iv < h); iu[~ok] = 0; iv[~ok] = 0; ok &= (part[iv, iu] == k) & (whole[iv, iu, 3] > 0); c.im[ok] = whole[iv, iu][ok]
    c.y = c.y - y0; flash(c, i, STONE[4:], 34); return c.done()
def wisp_break(i, n):
    c = Cell(68, 68); t = (i + 1) / n; r = np.hypot(c.x, c.y); c.put(np.abs(r - 28 * t ** .6) < 3 * (1 - t) + .3, WISP[1:5], .9 - .6 * t); scatter(c, i, n, 31, 10, 28, 3.6, [WISP[2:], DUST]); flash(c, i, WISP[3:], 18); return c.done()
def eclipse_break(i, n):
    c = Cell(84, 84); t = (i + 1) / n; r, a = np.hypot(c.x, c.y), np.arctan2(c.y, c.x); c.put(np.abs(r - 36 * t ** .6) < 4.5 * (1 - t) + .4, VIOLET, .95 - .6 * t)
    for k in range(12): q = k * TAU / 12 + .2; d = 34 * (1 - (1 - t) ** 2); u, v = c.x * math.cos(q) + c.y * math.sin(q), -c.x * math.sin(q) + c.y * math.cos(q); w = u - d; c.put((w > -5 * (1 - t) - 1) & (w < 5 * (1 - t) + 1) & (np.abs(v) < 1.8 * (1 - t) + .3), GOLD, .85 - .3 * t)
    scatter(c, i, n, 41, 8, 24, 5, [VIOLET[:3]]); flash(c, i, VIOLET[2:], 22); return c.done()

def leaf_break(i, n):
    c = Cell(84, 84); t = (i + 1) / n
    for k in range(12):                                                                        # torn strips that flutter down
        a, s = noise(51, 12)[k] * TAU, noise(52, 12)[k]; d = 34 * (.35 + .65 * s) * (1 - (1 - t) ** 2); u, v = c.x - d * math.cos(a), c.y - d * math.sin(a) - 10 * t * t; q = a + 4 * t; z = 1 - t ** 3
        c.put((np.abs(u * math.cos(q) + v * math.sin(q)) < (4 + 4 * s) * z) & (np.abs(v * math.cos(q) - u * math.sin(q)) < 2.4 * z), THREAD if k % 6 == 0 else LEAF, .85 - .35 * t)
    flash(c, i, LEAF[3:], 20); return c.done()

# name: (drawing, frames, frames per second, loops)
SHOTS = {'Ember': (ember, 8, 16, True), 'Boulder': (boulder, 12, 14, True), 'Wheel': (wheel, 4, 36, True), 'Wisp': (wisp, 8, 14, True), 'Eclipse': (eclipse, 6, 16, True),
         'EmberBreak': (ember_break, 8, 24, False), 'StoneBreak': (stone_break, 8, 22, False), 'WheelBreak': (wheel_break, 16, 24, False), 'WispBreak': (wisp_break, 7, 24, False), 'EclipseBreak': (eclipse_break, 8, 24, False),
         'Leaf': (leaf, 8, 14, True), 'LeafBreak': (leaf_break, 8, 22, False)}

def pack_shots(kind, shots, tool, wide=1024, trim=False):
    """Draws shots, packs them as <kind>_Sheet and lists them in Enemy_Animations.json."""
    x, y, row, frames, cells = 0, 0, 0, {}, []
    for name, (draw, n, _, _) in shots.items():
        for i in range(n):
            im = draw(i, n); w, h = im.size
            if trim:                                                                           # the same off both sides, so that the middle stays the middle
                a, b, c, d = im.getbbox() or (w // 2 - 2, h // 2 - 2, w // 2 + 2, h // 2 + 2); a, b = min(a, w - c), min(b, h - d); im = im.crop((a, b, w - a, h - b)); w, h = im.size
            if x + w > wide: x, y, row = 0, y + row, 0
            cells.append((im, x, y)); size = {'w': w, 'h': h}; row = max(row, h)
            frames['%s_%s_%02d' % (kind, name, i)] = {'frame': {'x': x, 'y': y, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': {'x': .5, 'y': .5}}
            x += w
    sheet = Image.new('RGBA', (wide, y + row))
    for im, x, y in cells: sheet.paste(im, (x, y))
    picture = kind + '_Sheet.png'; sheet.save(os.path.join(OUT, picture), optimize=True)
    json.dump({'frames': frames, 'meta': {'app': tool, 'image': picture, 'format': 'RGBA8888', 'size': {'w': sheet.width, 'h': sheet.height}, 'scale': '1', 'target': 'paper2d'}}, open(os.path.join(OUT, kind + '_Sheet.paper2dsprites'), 'w'), indent=1)
    path = os.path.join(OUT, 'Enemy_Animations.json'); info = json.load(open(path))
    info[kind] = {'animations': {name: {'frames': n, 'fps': fps, 'loop': loops} for name, (_, n, fps, loops) in shots.items()}}
    json.dump(info, open(path, 'w'), indent=1); print(kind, sheet.size, len(cells), 'pictures')

if __name__ == '__main__': pack_shots('Shot', SHOTS, 'draw_shots.py')
