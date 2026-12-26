"""Draws what the enemies and bosses of levels 11 to 50 throw, and how it breaks, as Bolt_Sheet.

Drawn the way draw_shots.py draws the older shots, at the same size: everything flies to the right and the game turns it.
Needs numpy, scipy and Pillow. Run: python3 draw_bolts.py
"""
from draw_shots import *

STEEL = [(20, 26, 40), (46, 60, 82), (88, 110, 134), (140, 164, 182), (200, 218, 224), (246, 252, 252)]
TEAK = [(36, 18, 16), (66, 34, 24), (102, 56, 34), (142, 86, 48), (184, 126, 74), (222, 174, 112)]
POISON = [(8, 40, 30), (16, 78, 44), (40, 128, 48), (98, 180, 54), (176, 224, 86), (240, 255, 184)]
WATER = [(8, 40, 74), (14, 78, 118), (30, 130, 164), (84, 190, 208), (170, 236, 236), (248, 255, 255)]
FRUIT = [(48, 10, 26), (98, 20, 36), (156, 34, 40), (206, 66, 46), (240, 124, 74), (255, 204, 150)]
SPORE = [(34, 14, 60), (66, 30, 108), (112, 60, 164), (164, 108, 206), (214, 170, 236), (250, 232, 255)]
LEAFY = [(12, 48, 34), (26, 92, 48), (68, 142, 60), (142, 196, 88)]
EARTH = [(30, 18, 18), (58, 36, 30), (92, 60, 44), (130, 92, 64), (172, 132, 92)]

def smooth(x, a, b): q = np.clip((x - a) / (b - a), 0, 1); return q * q * (3 - 2 * q)
def grain(x, y, k=1.): return .5 * np.sin(x * .23 * k + 1.7 * np.sin(y * .5)) + .3 * np.sin(x * .61 * k + y * 1.3) + .2 * np.sin(y * 2.4 + x * .11)
def tongue(c, x, y, long, wide, ramp, t, k, light=1.):
    """A flame that streams back from its head at (0, 0); y is measured from its middle."""
    back = np.clip(-x / long, 0, 1); sway = back * wide * (.42 * np.sin(x / (wide * .72) + t + k) + .24 * np.sin(x / (wide * .37) + 2 * t + k * 2)); r = wide * (1 - back ** 1.3) * (1 + .14 * np.sin(x / (wide * .3) + 3 * t + k))
    m = np.where(x < 0, np.abs(y - sway) < r * (back < 1), np.hypot(x * .8, y) < wide); c.put(m, ramp, light * (1.02 - .72 * np.abs(y - sway) / wide - .3 * back)); return m

# ---------------------------------------------------------------- the shots

def bubble(i, n):
    """A drop of river water that has not decided to fall."""
    c = Cell(50, 50); t = TAU * i / n; ang = np.arctan2(c.y, c.x); r = np.hypot(c.x, c.y); R = 19 + 1.1 * np.sin(2 * ang + t) + .6 * np.sin(3 * ang - 2 * t); q = r / R
    swirl = np.sin(q * 7 - 2 * ang + t); c.put(q < 1, WATER, .3 + .42 * q ** 4 - .016 * c.y + .07 * swirl); c.put((q < .93) & (q > .78) & (c.x + c.y > 8), WATER, .86)
    c.put((np.hypot((c.x + 7) / 5.4, (c.y + 8) / 3.4) < 1), WATER, .99); c.blob(-11.5, -1.5, 1.7, WATER[4:], .9)
    for k in range(3): c.blob(6 * math.sin(t + k * 2.1), 9 - ((k * 6 + 18 * i / n) % 18), 1.8, WATER[3:], .8)
    return c.done()

def harpoon(i, n):
    """The Naga's spear: a leaf blade on teak, brass collars and a red cord that streams from the neck."""
    c = Cell(204, 42); t = TAU * i / n; x, y = c.x, c.y
    for k in range(5):
        back = np.clip((46 - x) / (44 + 6 * k), 0, 1); c.put((x < 46) & (back < 1) & (np.abs(y - (back * (8 * np.sin(x / 9 + t + k * .9) + (k - 2) * 4))) < 1.9 - .8 * back), THREAD, .95 - .5 * back - .08 * k)
    shaft = (x > -96) & (x < 54) & (np.abs(y) < 3.1); c.put(shaft, TEAK, .62 - .13 * y + .12 * grain(x, y))
    for at in (-88, -30, -22, 40, 47): c.put((np.abs(x - at) < 2.6) & (np.abs(y) < 4.6), GOLD, .72 - .11 * y)
    c.put((x < -90) & (x > -100) & (np.abs(y) < (x + 100) * .4), STEEL, .6 - .1 * y)
    u = np.clip((x - 52) / 48, 0, 1); half = 11.5 * np.sin(np.pi * u ** .62) ** .8 * (u > 0) * (u < 1) + (x > 50) * (x < 58) * 3.4
    c.put(np.abs(y) < half, STEEL, np.where(y < 0, .82, .42) - .16 * np.abs(y) / 10); c.put((np.abs(y) > half - 1.8) & (np.abs(y) < half) & (x > 56), STEEL, np.where(y < 0, .99, .66)); c.put((np.abs(y) < .8) & (x > 54) & (x < 92), STEEL, .12)
    for s in (-1, 1): c.put((x > 45) & (x < 60) & (np.abs(y - s * (4 + (60 - x) * .72)) < 1.9), STEEL, .7 - .2 * s)
    return c.done()

def venom(i, n):
    c = Cell(86, 48); t = TAU * i / n; x, y = c.x - 18, c.y; tongue(c, x, y, 52, 15, POISON[:4], t, 0); tongue(c, x, y, 36, 11, POISON[1:5], t, 1.4); r = np.hypot(x, y); c.put(r < 12.5, POISON, .66 - .024 * x - .034 * y - .012 * r)
    for a, b, s in ((3, 5, 2.6), (-4, 2, 2), (6, -2, 1.7)): c.put(np.abs(np.hypot(x - a, y - b) - s) < .7, POISON, .97)
    c.put(np.hypot((x + 3) / 4.6, (y + 6) / 2.4) < 1, POISON, .99)
    for k in range(5): q = (noise(5, 5)[k] + i / n) % 1; c.blob(8 - 50 * q, (noise(6, 5)[k] - .5) * 24 + 8 * q * q, 2.6 * (1 - q) + .6, POISON[2:], .7)
    return c.done()

def flame(i, n):
    c = Cell(94, 54); t = TAU * i / n; x, y = c.x - 22, c.y
    for long, wide, ramp, k in ((66, 19, FIRE[:3], 0), (54, 15, FIRE[1:4], 1.2), (42, 10.5, FIRE[2:5], 2.3), (24, 6, FIRE[4:], 3)): tongue(c, x, y, long, wide, ramp, t, k)
    for k in range(6): q = (noise(3, 6)[k] + i / n) % 1; c.blob(4 - 60 * q, (noise(4, 6)[k] - .5) * 36, 2 * (1 - q) + .5, FIRE[3:], .6)
    return c.done(False)

def beat(i, n):
    """What a drum looks like when you can see it: three arcs of sound with fire on their backs."""
    c = Cell(108, 116); t = TAU * i / n
    for j, (at, size) in enumerate(((-22, 34), (2, 45), (28, 54))):
        x, y = c.x - at, c.y; r = np.hypot(x + size * .75, y); R = size * 1.02 + 1.2 * math.sin(t + j); ang = np.arctan2(y, x + size * .75); w = 8.5 * np.clip(1 - (np.abs(ang) / 1.12) ** 2, 0, 1); lick = w * (1.5 + .8 * np.sin(ang * 11 + t + j) + .4 * np.sin(ang * 23 - 2 * t))
        c.put((r < R) & (r > R - lick - w) & (w > .4), FIRE[:4], .95 - .055 * (R - r)); c.put((r < R + 1) & (r > R - w) & (w > .6), GOLD, .5 + .5 * np.cos((R - r - 2.5) / 8 * 3)); c.put((np.abs(R - r - w * .45) < 1.7) & (np.abs(((ang * 7) % 1) - .5) < .2) & (w > 4), FIRE[4:], .6)
    return c.done()

def knife(i, n):
    a = TAU * i / n; c = Cell(100, 100); u, v = turned(c, a); light = -.012 * (c.x + 1.6 * c.y); bend = v - .009 * (u - 6) ** 2 * (u > 6); half = np.where(u > 4, 8.5 * np.clip(1 - ((u - 14) / 34) ** 2, 0, 1) ** .7, 0)
    c.put((u > 2) & (u < 46) & (np.abs(bend) < half), STEEL, .62 + light); c.put((u > 5) & (u < 44) & (bend > half - 3) & (bend < half), STEEL, .95); c.put((u > 6) & (u < 34) & (np.abs(bend + 2.4) < .9), STEEL, .16)
    c.put((u > -30) & (u < 2) & (np.abs(v) < 5 - .8 * np.cos(u * .4)), THREAD, .62 + light + .2 * np.sin(u * 1.4 + v)); c.put((np.abs(u - 2) < 3) & (np.abs(v) < 13 - np.abs(u - 2)), GOLD, .66 + light); r = np.hypot(u + 33, v); c.put(r < 7, GOLD, .66 + light); c.put(r < 2.8, FRUIT, .8); return c.done()

def dust(i, n):
    """A pinch of the moth's wing dust with a dead light in it."""
    c = Cell(56, 76); t = TAU * i / n
    for k in range(9): q = (k / 9 + i / n) % 1; c.blob(9 * math.sin(k * 2.4 + t) * (1 - q * .3), 12 - 44 * q, 10 * (1 - q) ** .8 + 1, SPORE[:4], None)
    r = np.hypot(c.x, c.y - 14); c.put(r < 15 + math.sin(t), SPORE[1:], 1.05 - r / 15); c.put((r < 11) & (np.abs(np.sin(np.arctan2(c.y - 14, c.x) * 3 + t + r * .25)) < .34), SPORE[4:], .7); c.blob(0, 14, 4, SPORE[5:], .5)
    for k in range(6): q = (noise(8, 6)[k] + i / n) % 1; c.blob((noise(9, 6)[k] - .5) * 40, 24 - 56 * q, 1.6, SPORE[3:], .9 - .4 * q)
    return c.done(False)

def fig(i, n):
    c = Cell(56, 60); a = TAU * i / n; u, v = turned(c, a); r = np.hypot(u, v * .94 - .5); neck = (np.abs(u) < 5 + (v + 20) * .5) & (v < -8) & (v > -21); m = (r < 18) | neck; light = .6 - .017 * c.x - .026 * c.y
    c.put(m, FRUIT, light + .07 * np.sin(np.arctan2(v + 24, u) * 26)); speck = (np.sin(u * 1.9 + v) * np.sin(v * 1.7 - u * .6) > .84); c.put((r < 15) & speck, FRUIT, .95); c.put(np.hypot(u, (v - 16) * 1.5) < 4, FRUIT, .05)
    c.put((np.abs(u) < 1.8) & (v < -17) & (v > -27), TEAK, .6); c.put(np.hypot((u - 8) / 9, (v + 21 + u * .3) / 3.6) < 1, LEAFY, .7 - .03 * v - .2 * (np.abs(v + 21 + u * .3) < .8)); return c.done()

def strand(c, pts, w0, w1, ramp, seed):
    """A root through pts, from thick to a point, with bark along it."""
    p = np.array(pts, float); s = np.linspace(0, 1, 60); k = np.linspace(0, 1, len(p)); X, Y = (np.poly1d(np.polyfit(k, p[:, j], min(3, len(p) - 1)))(s) for j in (0, 1)); W = w0 + (w1 - w0) * s ** .8
    d = np.hypot(c.x[..., None] - X, c.y[..., None] - Y) / W; j = d.argmin(2); q = d.min(2); side = (c.y - Y[j]) / W[j]; c.put(q < 1, ramp, .62 - .34 * side + .16 * grain(s[j] * 190 + seed * 9, side * 7) - .2 * (q > .8))

def root(i, n):
    """The banyan comes up through the floor, point first."""
    c = Cell(236, 112); w = 2.4 * math.sin(TAU * i / n)
    strand(c, [(-112, -26), (-50, -34 + w), (0, -30), (34, -46)], 15, 1.5, TEAK, 1); strand(c, [(-112, 24), (-40, 32 - w), (16, 24), (62, 42)], 16, 1.5, TEAK, 2); strand(c, [(-114, 0), (-40, -7 + w), (40, 8), (112, -2)], 25, 1.5, TEAK, 3)
    strand(c, [(-112, 12), (-60, -14), (-10, 14 + w), (50, -8), (78, -20)], 8, 1., TEAK[1:], 4)
    for x, y, q in ((-28, -30, -.7), (6, 28, .8), (46, -10, -1.1), (-62, 34, 1.), (30, 12, .5)): u = (c.x - x) * math.cos(q) + (c.y - y) * math.sin(q); v = -(c.x - x) * math.sin(q) + (c.y - y) * math.cos(q); m = (u > 0) & (u < 22) & (np.abs(v) < 6.5 * np.sin(np.pi * np.clip(u / 22, 0, 1)) ** .8); c.put(m, LEAFY, .72 - .06 * v - .3 * (np.abs(v) < .8))
    return c.done()

def pillar(i, n):
    """Fire out of the ground, drawn lying down like everything else."""
    c = Cell(240, 124); t = TAU * i / n; x, y = c.x, c.y; along = np.clip((x + 116) / 230, 0, 1)
    for j, (long, wide, ramp) in enumerate(((1., 50, FIRE[:3]), (.93, 41, FIRE[1:4]), (.84, 30, FIRE[2:5]), (.7, 17, FIRE[3:]), (.52, 8, FIRE[5:]))):
        q = along / long; sway = q * (6 * np.sin(x / 19 - t + j) + 3 * np.sin(x / 8 - 2 * t + 2 * j)); r = wide * np.clip(1 - q ** 1.9, 0, 1) * (.86 + .14 * np.sin(x / 11 - t + j * 1.7) + .08 * np.sin(x / 5 - 3 * t)) * (.8 + .2 * smooth(x, -116, -90)); d = np.abs(y - sway); c.put((d < r) & (q < 1) & (x > -116), ramp, 1. - .62 * d / wide - .25 * q + .1 * np.sin(x / 9 - t + y / 6))
    for k in range(12): q = (noise(13, 12)[k] + i / n) % 1; c.blob(-90 + 200 * q, (noise(14, 12)[k] - .5) * (100 - 40 * q), 3 * (1 - q) + .7, FIRE[3:], .6)
    return c.done(False)

def warn(i, n):
    """The floor cracks and glows where something is about to come through."""
    c = Cell(172, 100); t = (i + 1) / n; g = min(1, t * 2); y = c.y - 32; edge = np.hypot(c.x / (72 * g), y / 11); rough = .1 * np.sin(c.x * .5) + .07 * np.sin(c.x * 1.3 + 1); c.put(edge < 1 + rough, EARTH, .5 - .03 * y); hot = .55 + .45 * math.sin(t * 22)
    for k in range(7): q = TAU * k / 7 + .3; line = np.abs((c.x / 6.5 * math.sin(q) - y * math.cos(q)) + 1.3 * np.sin(c.x * .3 + k)); c.put((edge < .92) & (line < 1.1) & (c.x * math.cos(q) + y * math.sin(q) * 6 > 0), FIRE[2:], hot)
    c.put(edge < .3, FIRE[2:], .4 + .5 * hot - .8 * edge)
    for k in range(11):
        h = 58 * abs(math.sin(t * 6 + k * 1.9)) * g * (.5 + .5 * noise(17, 11)[k]); x = (k - 5) * 13 * g; s = 2.6 + 2.6 * noise(18, 11)[k]; q = k + t * 9; u, v = c.x - x, c.y - 28 + h; c.put((np.abs(u * math.cos(q) + v * math.sin(q)) < s) & (np.abs(v * math.cos(q) - u * math.sin(q)) < s * .75), EARTH, .8 - .06 * v)
    return c.done()

# ---------------------------------------------------------------- how they break

def smash(ramp, chips, seed, reach=66, size=16, square=False, ring=None):
    """A puff of ramp and pieces of chips that fly out, turn and fall."""
    def draw(i, n):
        c = Cell(int(reach * 2.6), int(reach * 2.6)); t = (i + 1) / n; r = np.hypot(c.x, c.y)
        if ring: c.put(np.abs(r - reach * t ** .55) < 5 * (1 - t) + .4, ring, .95 - .6 * t)
        scatter(c, i, n, seed, 18, reach * .85, size, [ramp[:4], ramp[1:5], ramp[2:]]); rnd = np.random.default_rng(seed + 60)
        for k in range(15):
            a, s, z, q0 = rnd.random(4); a *= TAU; d = reach * (.45 + .65 * s) * (1 - (1 - t) ** 2); u, v = c.x - d * math.cos(a), c.y - d * math.sin(a) - reach * .35 * t * t; q = q0 * 6 + 5 * t; e = (4 + 5 * z) * (1 - t ** 3) + .01; p, w = u * math.cos(q) + v * math.sin(q), v * math.cos(q) - u * math.sin(q)
            c.put((np.abs(p) < e * 1.5) & (np.abs(w) < e * .5) if square else p * p / (e * e * 1.6) + w * w / (e * e * .5) < 1, chips, .8 - .06 * v)
        flash(c, i, ramp[3:], reach * .55); return c.done()
    return draw
def big_burst(i, n):
    c = Cell(440, 440); t = (i + 1) / n; r, a = np.hypot(c.x, c.y), np.arctan2(c.y, c.x); c.put(np.abs(r - 205 * t ** .5) < 12 * (1 - t) + .5, FIRE[2:], .95 - .5 * t); scatter(c, i, n, 71, 46, 175, 52, [FIRE[:3], FIRE[1:4], FIRE[2:5], FIRE[3:]]); scatter(c, i, n, 75, 34, 205, 8, [EARTH, GOLD], 50); scatter(c, i, n, 79, 30, 205, 4, [FIRE[3:]], 20); flash(c, i, FIRE[3:], 120); return c.done()

BOLTS = {'Bubble': (bubble, 8, 14, True), 'Harpoon': (harpoon, 6, 16, True), 'Venom': (venom, 6, 16, True), 'Flame': (flame, 8, 20, True), 'Beat': (beat, 6, 16, True), 'Knife': (knife, 8, 24, True), 'Dust': (dust, 8, 14, True), 'Fig': (fig, 8, 14, True), 'Root': (root, 4, 12, True), 'Pillar': (pillar, 6, 18, True), 'Warn': (warn, 12, 16, False),
         'BubbleBreak': (smash(WATER, WATER[2:], 1, ring=WATER[2:]), 7, 24, False), 'WoodBreak': (smash(EARTH, TEAK, 2, 74, square=True), 7, 24, False), 'VenomBreak': (smash(POISON, POISON[1:], 3), 7, 24, False), 'FlameBreak': (smash(FIRE, EARTH, 4), 7, 24, False), 'GoldBreak': (smash(FIRE, GOLD, 5, square=True, ring=GOLD[2:]), 7, 24, False),
         'DustBreak': (smash(SPORE, SPORE[2:], 6, 72, ring=SPORE[2:]), 7, 24, False), 'FigBreak': (smash(FRUIT, LEAFY, 7), 7, 24, False), 'BigBurst': (big_burst, 10, 24, False)}

if __name__ == '__main__': pack_shots('Bolt', BOLTS, 'draw_bolts.py', 2048, trim=True)
