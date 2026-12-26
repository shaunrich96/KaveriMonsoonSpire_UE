"""Things that more than one place uses, and the ramps they are made of."""
from pixel_kit import *

INK = rgb('2c1440')                                                        # outlines are dark violet, never black
WOOD = ramp('3c1c44 64304e 964a4c c87650 eca864')
ROOF = ramp('5c1e4c 98304e d04e4a f47c50 ffb468')
PLASTER = ramp('8a5a8e cc8c90 f4c49c ffe8bc fff8dc')
BLUE = ramp('343a86 3c68aa 4a9cc0 7ccccc c4f0dc')
GREEN = ramp('1e4060 1e6a64 2c9a5c 74c850 cce868')
GOLD = ramp('7c3444 c46434 f4a030 ffd850 fff8b8')
CLAY = ramp('64244c a03c48 d8604a f89460 ffc888')
RED = ramp('7a1a50 bc2850 ee4850 ff8068')
CLOTH = ramp('8a6a9c d4b4b4 fff0d0 ffffff')
VIOLET = ramp('40246c 6a34a0 9c54cc d08ce8')
TEAL = ramp('1c4470 1c7c90 2cb8ac 88ecc8')
SAND = ramp('6a3a6c a0586c d48a70 f6bc80 ffe4a4')
DEEP = ramp('241038 341848 4a2458 683660')                                 # inside shops, and what lies under the ground
SPICE = [ramp('8e2040 dc4038 ff7c48 ffb070'), ramp('a05030 f09828 ffd040 fff494'), ramp('2a5c50 58983c a8d048 e4f480'), ramp('702848 a84c40 d88448 f8c070'), ramp('8c2c7c d04c90 f884a4 ffc0c0')]

TILE = ('233332', '223332', '122221', '.1221.', '..11..')
def tiles(a, x0, x1, y0, y1, slope, C=ROOF):
    """Rows of round clay tiles between y0 and y1. slope: how much wider the roof gets on each side by the bottom"""
    rows = max(1, round((y1 - y0) / 4)); n = y1 - y0
    for y in range(y0, y1 + 1): t = (y - y0) / n; a.rect(round(x0 - slope * t), y, round(x1 + slope * t) - round(x0 - slope * t), 1, C[1])
    m = a.mask(); t = Art(a.w, a.h)
    for r in range(rows + 1):
        y = y1 - r * 4 - 3
        for x in range(int(x0 - slope) // 6 * 6 - 6, int(x1 + slope) + 6, 6):
            up = 1 if r >= rows - 2 else 0; t.stamp(x + (r % 2) * 3, y, [s.replace('3', '4') if up and (x // 6 + r) % 3 == 0 else s for s in TILE], C)
    g = np.array(t.im); y, x = np.mgrid[:a.h, :a.w]; k = np.clip((y - y0) / n, 0, 1); g[~((y >= y0) & (y <= y1) & (x >= np.round(x0 - slope * k)) & (x < np.round(x1 + slope * k)))] = 0; t._set(g); a.put(t, 0, 0)

def roof(a, x0, x1, y0, y1, slope, gable=True):
    """A hipped roof with a carved gable in the middle, a ridge of round tiles and a trimmed edge"""
    tiles(a, x0, x1, y0, y1, slope); L, Q = round(x0 - slope), round(x1 + slope)
    a.rect(x0 - 2, y0 - 3, x1 - x0 + 4, 4, ROOF[2]); a.rect(x0 - 2, y0 - 3, x1 - x0 + 4, 1, ROOF[4]); a.rect(x0 - 2, y0, x1 - x0 + 4, 1, ROOF[0])
    for x in range(x0, x1, 6): a.rect(x, y0 - 2, 1, 2, ROOF[1])
    for x in (x0 - 2, x1 + 1): a.stamp(x - 2, y0 - 9, ('..3..', '.333.', '..2..', '.232.', '.121.', '22222'), GOLD)
    a.rect(L, y1, Q - L, 3, WOOD[2]); a.rect(L, y1, Q - L, 1, WOOD[4]); a.rect(L, y1 + 2, Q - L, 1, WOOD[0])
    for x in range(L + 2, Q - 2, 5): a.rect(x, y1 + 3, 2, 2, WOOD[1])
    if gable:
        c = (x0 + x1) // 2; h = min(16, y1 - y0 - 3); w = h + 3; t = y0 - 1
        a.poly([(c, t - 3), (c - w - 3, t + h + 1), (c + w + 3, t + h + 1)], INK); a.poly([(c, t - 1), (c - w, t + h), (c + w, t + h)], WOOD[1]); a.line([(c, t - 1), (c - w, t + h)], ROOF[4], 2); a.line([(c, t - 1), (c + w, t + h)], ROOF[3], 2)
        for i in range(-w + 6, w - 5, 3): z = t + 2 + abs(i) * h // w; a.rect(c + i, z + 2, 1, max(0, t + h - z - 2), WOOD[3])
        a.rect(c - w, t + h, 2 * w + 1, 2, WOOD[3]); a.disc(c, t + h // 2 + 1, 2, GOLD[3]); a.dot(c - 1, t + h // 2, GOLD[4])

def jar(kind, R_):
    p = {'round': (3, 2, 2, 4, 6, 7, 7, 7, 6, 5, 4), 'tall': (3, 3, 2, 2, 3, 5, 6, 6, 6, 6, 5, 5, 4, 3), 'big': (5, 6, 4, 4, 6, 8, 9, 10, 10, 10, 10, 9, 8, 7, 5), 'small': (2, 2, 3, 4, 4, 4, 3), 'dish': (6, 7, 6, 4)}[kind]
    a = turned(p, R_); w = a.w
    if kind in ('big', 'tall'):
        y = 7 if kind == 'big' else 6
        for x in range(1, w - 1):
            if a.im.getpixel((x, y))[3]: a.dot(x, y + (x // 2) % 2, CLOTH[2] if x < w * .6 else CLOTH[1])
    return a.outlined(INK)

def lamp():
    """A hanging brass lamp with five flames"""
    a = Art(15, 24); a.rect(7, 0, 1, 12, GOLD[1]); a.stamp(5, 9, ('..3..', '.232.', '12321', '.121.'), GOLD); a.poly([(0, 15), (14, 15), (10, 19), (4, 19)], GOLD[2]); a.rect(0, 14, 15, 2, GOLD[3]); a.rect(0, 14, 7, 1, GOLD[4]); a.rect(9, 17, 3, 2, GOLD[1]); a.stamp(6, 20, ('121', '.2.', '.1.'), GOLD); a = a.outlined(INK)
    for x in (1, 5, 9, 14): a.stamp(x - 1, 10, ('.3.', '343', '444', '.4.'), GOLD)
    return a

def post(h):
    """A carved pillar of dark wood"""
    a = Art(9, h); a.rect(2, 0, 5, h, WOOD[2]); a.rect(2, 0, 2, h, WOOD[3]); a.rect(6, 0, 1, h, WOOD[1]); a.rect(0, 0, 9, 3, WOOD[3]); a.rect(0, 0, 9, 1, WOOD[4]); a.rect(1, 3, 7, 2, WOOD[1]); a.rect(0, h - 5, 9, 5, WOOD[2]); a.rect(0, h - 5, 9, 1, WOOD[4]); a.rect(6, h - 4, 3, 4, WOOD[1])
    for y in (9, h // 2 + 2): a.oval(0, y, 9, 6, WOOD[1]); a.oval(0, y, 8, 5, WOOD[3]); a.rect(1, y + 1, 3, 1, WOOD[4]); a.rect(1, y - 2, 7, 1, GOLD[3])
    return a.outlined(INK)

def flowers(a, x0, x1, y, dip):
    """A string of marigolds and jasmine"""
    n = max(2, round((x1 - x0) / 4))
    for i in range(n + 1):
        t = i / n; x, z = x0 + (x1 - x0) * t, y + dip * 4 * t * (1 - t); C = (SPICE[1], CLOTH, SPICE[0])[(i // 2) % 3]; a.disc(x, z, 2, C[1]); a.disc(x, z - .5, 1, C[2]); a.dot(x - 1, z - 1, C[3])

def leaf(P, w, C=GREEN):
    """A long leaf along the points P: light above the rib, dark below it"""
    a = Art(90, 80); n = len(P) - 1; f = lambda k: w * math.sin(math.pi * min(1, .12 + .88 * k / n)) ** .6
    up = [(x, y - f(k)) for k, (x, y) in enumerate(P)]; dn = [(x, y + f(k)) for k, (x, y) in enumerate(P)]
    if abs(P[-1][0] - P[0][0]) < 10: up = [(x - f(k), y) for k, (x, y) in enumerate(P)]; dn = [(x + f(k), y) for k, (x, y) in enumerate(P)]
    a.poly(up + dn[::-1], C[2]); a.poly(P + dn[::-1], C[1]); [a.line([P[k], up[k + 1]], C[3]) for k in range(2, n - 1, 3)]; a.line(P, C[4]); return a.outlined(INK)

def banana(h=52):
    """A banana plant: broad leaves with a pale rib"""
    a = Art(92, 82); c, y0 = 45, 82 - h; a.rect(c - 4, y0 + 6, 8, h, INK); a.rect(c - 3, y0 + 6, 6, h, GREEN[1]); a.rect(c - 3, y0 + 6, 3, h, GREEN[2])
    for y in range(y0 + 14, 82, 9): a.rect(c - 3, y, 6, 1, GREEN[0])
    for dx, up, fall, w in ((-6, 26, 0, 5), (12, 24, 0, 5), (-30, 18, 26, 6), (32, 20, 24, 6), (-24, 4, 24, 5), (26, 6, 24, 5)):
        P = [(c + dx * t, y0 + 8 - up * (2 * t - t * t) + fall * t ** 2.4) for t in [k / 12 for k in range(13)]]; a.put(leaf(P, w), -1, -1)
    return a

def bunting(a, x0, x1, y0, y1, dip):
    n = int((x1 - x0) / 9)
    for i in range(200): t = i / 199; a.dot((x0 + (x1 - x0) * t) % a.w, y0 + (y1 - y0) * t + dip * 4 * t * (1 - t), INK)
    for i in range(n): t = (i + .5) / n; f = Art(7, 9); C = (RED, GOLD, TEAL, CLOTH, VIOLET)[i % 5]; f.poly([(0, 0), (6, 0), (3, 8)], C[2]); f.poly([(4, 0), (6, 0), (3, 8)], C[1]); f.rect(0, 0, 7, 1, C[3]); a.put(f.outlined(INK), x0 + (x1 - x0) * t - 4, y0 + (y1 - y0) * t + dip * 4 * t * (1 - t), wrap=True)

def street(a, y, C, rows=((3, 22), (4, 27), (5, 33), (7, 41), (9, 50))):
    """Paving that comes towards you: each row of slabs is deeper and wider than the one behind"""
    for i, (h, w) in enumerate(rows):
        a.rect(0, y, a.w, h, C[1]); a.rect(0, y, a.w, 1, C[2]); n = round(a.w / w)
        for k in range(n): x = round((k + (i % 2) * .5) * a.w / n); a.rect(x, y, 1, h, C[0]); (k * 7 + i * 3) % 5 == 0 and a.rect(x + 4, y + 1 + h // 3, w // 3, 1, C[2])
        y += h

def palm(h, lean, C, trunk):
    a = Art(70, h + 30); x, y = 35 + lean, 22
    for i in range(h + 8): t = i / (h + 8); q = x - lean * t * t; a.rect(round(q) - 1, y + i, 3, 1, trunk[1] if i % 5 else trunk[0]); a.dot(round(q) - 1, y + i, trunk[2])
    for ang, L in ((-2.9, 26), (-2.4, 24), (-1.9, 18), (-1.2, 18), (-.7, 24), (-.2, 26), (.25, 20), (2.9, 20)):
        P = [(x + math.cos(ang) * L * t, y + math.sin(ang) * L * t * .8 + 17 * t * t) for t in [k / 14 for k in range(15)]]
        for k, (u, v) in enumerate(P[1:]): n = round(6 * math.sin(math.pi * min(1, (k + 2) / 15)) ** .6); a.rect(round(u), round(v), 2, n, C[1] if k % 2 else C[0])
        a.line(P, C[2]); a.line([(u, v - 1) for u, v in P[2:9]], C[3])
    [a.disc(x + d, y + 3, 2, trunk[2]) for d in (-3, 2)]; return a

def gopuram(w, h, tiers, C):
    """A temple gateway tower: storeys that shrink towards a barrel roof with a row of finials"""
    a = Art(w + 8, h); c = (w + 8) // 2; y = h; bh = h * .16; a.rect(c - w // 2, int(y - bh), w, int(bh) + 1, C[2]); a.rect(c - w // 2, int(y - bh), w // 3, int(bh) + 1, C[3]); a.rect(c - 5, int(y - bh * .75), 10, int(bh), C[0]); y -= bh; th = (h * .70) / tiers
    for i in range(tiers):
        half = w / 2 * (1 - .56 * (i / tiers) ** .9); y1 = y - th; a.rect(round(c - half), round(y1), round(half * 2), round(y) - round(y1), C[2]); a.rect(round(c - half), round(y1), round(half * .7), round(y) - round(y1), C[3]); a.rect(round(c + half * .62), round(y1), round(half * .38), round(y) - round(y1), C[1])
        a.rect(round(c - half) - 2, round(y1), round(half * 2) + 4, 2, C[4]); a.rect(round(c - half) - 1, round(y1) + 2, round(half * 2) + 2, 1, C[1]); n = max(3, int(half * 2 / 8))
        for k in range(n): q = c - half + half * 2 * (k + .5) / n; a.rect(round(q) - 1, round(y1) + 5, 3, max(2, round(th) - 7), C[1] if q < c else C[0]); a.disc(q, y1 + 4, 1, C[4] if q < c else C[2])
        y = y1
    half = w * .24; L, W, T, B = round(c - half), round(half * 2), round(y - h * .10), round(y)     # the barrel roof lies along the tower: flat on top, round only at its ends
    for i in range(T, B): n = max(0, 3 - (i - T)); a.rect(L + n, i, W - 2 * n, 1, C[4] if i == T else C[2]); a.rect(L + n, i, W // 3, 1, C[4] if i == T else C[3])
    a.rect(L, B - 3, W, 1, C[1]); [a.rect(q, T + 2, 1, B - T - 5, C[1]) for q in range(L + 4, L + W - 2, 5)]
    for k in range(5): q = round(c - half + 3 + (half * 2 - 6) * k / 4); a.rect(q, round(y - h * .10 + 5), 1, 5, C[4]); a.dot(q, round(y - h * .10 + 5) + 2, C[4]); a.dot(q - 1, round(y - h * .10 + 5) + 2, C[4]); a.dot(q + 1, round(y - h * .10 + 5) + 2, C[4])
    return a

def cloud(w, seed, CLOUD):
    """A heap of cloud with a flat foot, its tones from the rim inwards"""
    r = random.Random(seed); n = max(3, w // 20); h = w // 3 + 12; C = []
    for i in range(n): t = (i + .5) / n; k = math.sin(math.pi * t) * w * .13 + 5 + r.random() * 4; C.append((10 + (w - 20) * t, h - 3 - k * .7, k))
    a = Art(w, h); g = np.zeros((h, w), int); y, x = np.mgrid[:h, :w]
    for t, (dx, dy) in enumerate(((0, 0), (1, 3), (3, 9), (5, 17))):
        m = np.zeros((h, w), bool)
        for u, v, k in C: m |= np.hypot(x - u, y - v) < k + .3
        s = np.zeros_like(m); s[dy:, :w - dx] = m[:h - dy, dx:]; g[s & m] = t + 1 if t else 1
    g[h - 3:] = 0; g[0] = 0
    for t in range(4): a.tint(g == t + 1, CLOUD[t])
    return a

def sky(C, edges):
    """Flat bands of sky, joined by broken lines"""
    a = Art(600, 350, C[-1]); y = 0
    for i, e in enumerate(edges): a.rect(0, y, 600, e - y, C[i]); y = e
    for i, e in enumerate(edges):
        for k in range(0, 600, 24): j = (k * 7 + i * 11) % 24; a.rect(k + j - 8, e, 13, 1, C[i]); a.rect(k + (j + 12) % 24, e + 2, 5, 1, C[i])
    return a

def behind(a, air, keep=.66, much=.27, grey=.22):
    """The row behind the walkway, a little greyer and closer to the colour of the air, so that it stays calmer than what she stands on"""
    air = np.array(rgb(air), float); return a.recoloured(lambda c: tuple(int(v) for v in (np.array(c) * (1 - grey) + np.mean(c) * grey) * keep + air * much))

def hazy(a, air, keep=.42, much=.52): """The middle row, half lost in the air"""; return behind(a, air, keep, much, .1)

# ------------------------------------------------------------ plants
def mass(circles, w, h, C, seed, leaves=.05, shift=((0, 0), (-1, -2), (-2, -5), (-4, -9))):
    """Leaves in rounded clumps, light from the upper left, with small marks where a few leaves catch it"""
    a = Art(w, h); y, x = np.mgrid[:h, :w]; g = np.zeros((h, w), int); r = random.Random(seed)
    for t, (dx, dy) in enumerate(shift[:len(C)]):
        k = 1 - t * .17; m = np.zeros((h, w), bool)
        for u, v, s in circles: m |= np.hypot(x - u - dx * s / 9, y - v - dy * s / 9) < s * k + .3
        g[m & ((g == t) | (t == 0))] = t + 1
    for t in range(len(C)): a.tint(g == t + 1, C[t])
    for _ in range(int((g > 0).sum() * leaves)):
        i, j = r.randrange(1, h - 2), r.randrange(1, w - 3); t = g[i, j]
        if t and g[i, j + 2] and g[i + 1, j + 1] and t < len(C): a.dot(j, i, C[t]); a.dot(j + 1, i, C[t]); a.dot(j + 1, i + 1, C[max(0, t - 2)])
    return a

def crown(w, h, seed): """Circles for a tree's crown or a bush"""; r = random.Random(seed); n = max(6, w * h // 90); return [(w / 2 + math.cos(k * 2.4) * (w / 2 - 8) * (k / n) ** .5, h / 2 + math.sin(k * 2.4) * (h / 2 - 7) * (k / n) ** .5, r.uniform(5, 8)) for k in range(n)]
def bush(w, h, C, seed, ink=INK): r = random.Random(seed); c = [(x, h - 3 - math.sin(math.pi * x / w) * (h - 9) * r.random(), r.uniform(4, 6)) for x in range(5, w - 4, 3)] + [(x, h - math.sin(math.pi * x / w) * (h - 8) * k, 5.5) for x in range(6, w - 5, 4) for k in (.35, .7, 1)]; a = mass(c, w, h, C, seed); return a.outlined(ink) if ink else a

def tree(w, h, C, W, seed, ink=INK):
    """A broad tree: a forked trunk and three or four clumps of leaves"""
    a = Art(w, h); c = w // 2; ch = int(h * .58)
    a.poly([(c - 3, ch * .6), (c + 3, ch * .6), (c + 4, h - 6), (c + 8, h), (c - 8, h), (c - 4, h - 6)], W[2]); a.poly([(c + 1, ch * .6), (c + 3, ch * .6), (c + 4, h - 6), (c + 8, h), (c + 1, h)], W[1])
    for s in (-1, 1): a.line([(c, ch * 1.15), (c + s * w * .24, ch * .7)], W[1], 4); a.line([(c - 1, ch * 1.13), (c + s * w * .24 - 1, ch * .68)], W[2], 2)
    a = a.outlined(ink) if ink else a; r = random.Random(seed)
    for x, y, k in ((.30, .42, .56), (.72, .46, .54), (.50, .24, .60), (.52, .55, .44)): cw, cc = int(w * k), int(ch * k * 1.15); m = mass(crown(cw, cc, r.randrange(99)), cw, cc, C, seed); m = m.outlined(ink) if ink else m; a.put(m, w * x - cw / 2, ch * y - cc / 2 + 4)
    return a

def vine(a, x, y, n, C=GREEN, ink=False):
    """A hanging shoot with leaves on both sides"""
    for i in range(n):
        a.dot(x, y + i, C[0]); s = 1 if i // 3 % 2 else -1
        if i % 3 == 0: a.rect(x + (1 if s > 0 else -2), y + i, 2, 1, C[3] if s < 0 else C[2]); a.rect(x + (1 if s > 0 else -2), y + i + 1, 1 + (s > 0), 1, C[1])
def tuft(C, n=7, h=13, seed=1, ink=INK):
    """Blades of grass or reeds"""
    a = Art(n * 3 + 8, h + 1); r = random.Random(seed); c = a.w / 2
    for i in range(n): x = 4 + i * 3; k = r.uniform(.55, 1) * h; q = x + (x - c) * .45; a.line([(x, h), ((x + q) / 2, h - k * .6), (q, h - k)], C[1 + i % 3], 2 if i % 2 else 1)
    return a.outlined(ink) if ink else a
def fern(C, w=46, h=26, n=7):
    a = Art(w, h + 2); c = w // 2
    for i in range(n):
        ang = math.pi * (i + .5) / n; P = [(c + math.cos(ang) * c * .92 * t, h - math.sin(ang) * h * 1.25 * t + h * .42 * t * t) for t in [k / 14 for k in range(15)]]
        for k in range(2, 15): u, v = P[k]; L = max(1, round((1 - k / 15) * 4) + 1); a.rect(round(u), round(v) - L + 1, 1 + k % 2, L * 2 - 1, C[1 + (k % 2)]); a.dot(u, v - L + 1, C[3])
        a.line(P, C[3])
    return a.outlined(INK)
def bigpalm(h, lean, C=GREEN, W=WOOD, ink=INK, reach=52):
    """A coconut palm of the near row: a ringed trunk that bends, long feathered leaves and a bunch of nuts"""
    a = Art(reach * 2 + 20 + abs(lean) * 2, h + 30); m = a.w // 2; tx = m + lean; ty = 30; q = lambda t: tx - lean * 2 * t ** 1.6 * .8
    for y in range(ty, a.h): t = (y - ty) / (a.h - ty); w = 3 + round(3 * t ** 3); x = round(q(t)); a.rect(x - w, y, 2 * w, 1, W[2]); a.rect(x - w, y, w, 1, W[3]); a.rect(x + w - 2, y, 2, 1, W[1]); (y % 6 == 0) and a.rect(x - w, y, 2 * w, 1, W[1])
    a = a.outlined(ink) if ink else a
    for ang, L, d in ((-2.7, .95, 1), (-.45, .95, 1), (-2.15, .8, 1), (-1., .8, 1), (2.9, .85, 0), (.25, .85, 0), (-1.6, .5, 0), (2.45, .55, 0), (.7, .55, 0)):
        L *= reach; f = Art(a.w, a.h); P = [(tx + math.cos(ang) * L * t, ty + math.sin(ang) * L * .62 * t + L * .55 * t * t) for t in [k / 26 for k in range(27)]]
        for k in range(1, 27): u, v = P[k]; n = round(10 * math.sin(math.pi * min(1, .1 + k / 29)) ** .7); f.poly([(u - 1, v), (u + 2, v), (u + math.cos(ang) * 3 + 1, v + n)], C[2] if k % 3 else C[1]); f.rect(round(u), round(v) - (3 if 3 < k < 22 else 1), 2, 3, C[3] if d else C[2])
        f.line(P, C[4]); a.put(f.outlined(ink) if ink else f, -1, -1)
    for dx, dy in ((-5, 4), (3, 5), (-1, 7)): a.disc(tx + dx, ty + dy, 4, ink or W[0]); a.disc(tx + dx, ty + dy, 3, SPICE[3][1]); a.disc(tx + dx - 1, ty + dy - 1, 1, SPICE[3][3])
    return a

# ------------------------------------------------------------ stone, metal and water
def slab(a, x, y, w, h, C): """A dressed stone: light above and on the left, dark below and on the right"""; a.rect(x, y, w, h, C[2]); a.rect(x, y, w, 1, C[4] if len(C) > 4 else C[3]); a.rect(x, y, 1, h, C[3]); a.rect(x + w - max(1, w // 6), y + 1, max(1, w // 6), h - 1, C[1]); a.rect(x, y + h - 1, w, 1, C[0])
def pillar(h, C, w=22, gold=None, seed=0):
    """A temple pillar: square foot, carved blocks and eight-sided shafts by turns, a pot and wide brackets on top"""
    a = Art(w + 20, h); x = 10; c = x + w // 2; s = w - 6
    slab(a, x - 4, h - 9, w + 8, 9, C); slab(a, x - 2, h - 15, w + 4, 6, C); a.rect(x + 3, 20, s, h - 35, C[2]); a.rect(x + 3, 20, s // 3, h - 35, C[3]); a.rect(x + 3 + s * 3 // 4, 20, s - s * 3 // 4, h - 35, C[1]); a.rect(x + 3 + s // 3, 20, 1, h - 35, C[4])
    n = max(2, (h - 40) // 44); step = (h - 38 - 24) / max(1, n - 1)
    for i in range(n):                                                      # square blocks with a carved flower
        y = round(20 + i * step) + 4; slab(a, x, y, w, 20, C); a.rect(x + 3, y + 3, w - 7, 14, C[1]); D = gold or C; f = c - 1; a.disc(f, y + 10, 5, C[2]); [a.disc(f + round(4 * math.cos(k * math.pi / 4)), y + 10 + round(4 * math.sin(k * math.pi / 4)), 1, C[3]) for k in range(8)]; a.disc(f, y + 10, 2, D[3]); a.dot(f - 1, y + 9, D[4]); a.rect(x - 1, y - 2, w + 2, 2, C[3]); a.rect(x - 1, y + 20, w + 2, 2, C[1])
    a.oval(x, 12, w, 9, C[1]); a.oval(x, 11, w - 2, 8, C[3]); a.oval(x + 5, 11, w - 9, 8, C[2]); a.rect(x - 1, 9, w + 2, 3, C[3]); a.rect(x - 1, 11, w + 2, 1, C[0])
    a.poly([(0, 0), (w + 19, 0), (w + 19, 4), (x + w + 2, 9), (x - 3, 9), (0, 4)], C[2]); a.rect(0, 0, w + 20, 2, C[4]); a.rect(0, 5, 3, 2, C[1]); a.rect(w + 17, 5, 3, 2, C[1]); a.line([(0, 4), (x - 3, 9)], C[1]); a.line([(w + 19, 4), (x + w + 2, 9)], C[1])
    r = random.Random(seed)
    for _ in range(h // 40): q, v = r.randrange(x + 4, x + w - 7), r.randrange(24, h - 18); a.line([(q, v), (q + 2, v + 3), (q + 1, v + 6)], C[0])
    return a.outlined(INK)
def beam(a, x, y, w, C, drip=True):
    """The stone eaves above a row of pillars, with a row of small niches"""
    slab(a, x, y, w, 7, C); a.rect(x, y + 7, w, 8, C[1])
    for k in range(x + 3, x + w - 6, 11): a.rect(k, y + 8, 7, 6, C[0]); a.rect(k + 1, y + 9, 5, 5, C[2]); a.disc(k + 3, y + 11, 1, C[4])
    a.rect(x - 2, y + 15, w + 4, 5, C[3]); a.rect(x - 2, y + 15, w + 4, 1, C[4]); a.rect(x - 2, y + 19, w + 4, 1, C[0])
    if drip: [a.stamp(k, y + 20, ('22222', '.111.', '..0..'), C) for k in range(x, x + w - 4, 7)]
def shrine(w, h, tiers, C, lit=True, gold=GOLD, body=.36):
    """A small shrine of the near row: a porch with a lamp-lit door, storeys with little pavilions, a squat eight-sided top and a brass finial"""
    a = Art(w + 12, h); c = (w + 12) // 2; bh = int(h * body); y = h; slab(a, c - w // 2 - 4, y - 6, w + 8, 6, C); slab(a, c - w // 2 - 1, y - 11, w + 2, 5, C); top = y - bh; a.rect(c - w // 2 + 3, top, w - 6, bh - 11, C[2]); a.rect(c + w // 2 - 10, top, 7, bh - 11, C[1])
    for x in (c - w // 2 + 2, c - w // 5 - 5, c + w // 5, c + w // 2 - 8): a.rect(x, top, 6, bh - 11, C[3]); a.rect(x + 4, top, 2, bh - 11, C[1]); a.rect(x - 1, top + 3, 8, 3, C[4]); a.rect(x - 1, y - 15, 8, 4, C[3])
    dw = w // 5; a.rect(c - dw, top + 8, 2 * dw, bh - 19, INK); a.rect(c - dw + 2, top + 10, 2 * dw - 4, bh - 21, DEEP[2])
    if lit: a.oval(c - dw + 2, top + 14, 2 * dw - 4, bh - 25, rgb('96505c')); a.oval(c - dw // 2, y - 27, dw, 14, SPICE[1][1]); a.rect(c - 2, y - 19, 4, 5, SPICE[1][3]); a.rect(c - 3, y - 14, 6, 3, gold[2])
    y = top; th = (h * (1 - body) - h * .20) / tiers
    for i in range(tiers):
        half = w / 2 * (1 - .56 * i / tiers); y1 = y - th; L, W = round(c - half), round(half * 2); a.rect(L + 3, round(y1), W - 6, round(th) + 1, C[1]); a.rect(L - 2, round(y) - 4, W + 4, 4, C[3]); a.rect(L - 2, round(y) - 4, W + 4, 1, C[4]); a.rect(L - 2, round(y) - 1, W + 4, 1, C[0]); n = max(3, W // 13)
        for k in range(n):                                                  # little pavilions, the middle ones oblong
            q = L + W * (k + .5) / n; b = 5; t = round(y) - 4; ph = round(th) - 5; a.rect(round(q) - b, t - ph, 2 * b, ph, C[2]); a.rect(round(q) + b - 3, t - ph, 3, ph, C[1]); a.rect(round(q) - 2, t - ph + 4, 4, ph - 4, C[0]); a.rect(round(q) - b - 1, t - ph, 2 * b + 2, 3, C[3]); a.rect(round(q) - b, t - ph - 1, 2 * b, 1, C[4]); a.rect(round(q) - 1, t - ph - 3, 2, 2, C[3])
        y = y1
    half = w * .20; t = h * .13; a.rect(round(c - half * .8), round(y - 4), round(half * 1.6), 5, C[1]); a.poly([(c - half - 3, y - 4), (c - half, y - t * .75), (c - half * .5, y - t - 2), (c + half * .5, y - t - 2), (c + half, y - t * .75), (c + half + 3, y - 4)], C[2]); a.poly([(c - half - 3, y - 4), (c - half, y - t * .75), (c - half * .5, y - t - 2), (c - half * .2, y - t - 2), (c - half * .45, y - 4)], C[3]); a.poly([(c + half * .5, y - 4), (c + half * .3, y - t - 2), (c + half * .5, y - t - 2), (c + half, y - t * .75), (c + half + 3, y - 4)], C[1]); a.rect(round(c - half - 3), round(y - 5), round(half * 2 + 7), 2, C[4])
    f = round(y - 5); a.oval(c - 6, f - 12, 13, 13, C[4]); a.oval(c - 4, f - 10, 9, 10, C[1]); a.oval(c - 3, f - 8, 7, 8, C[0]); a.rect(c - 6, f - 3, 13, 3, C[3]); a.rect(c - 7, f, 15, 1, C[0])      # the horseshoe window that every such tower has
    a.stamp(c - 2, round(y - t) - 9, ('..4..', '..3..', '.232.', '.343.', '.232.', '..2..', '12321', '.111.'), gold); return a.outlined(INK)
def standing_lamp(h=44, G=GOLD, tiers=3):
    """A brass lamp that stands on the floor, with bowls of flames one above the other"""
    a = Art(25, h); a.poly([(5, h - 1), (19, h - 1), (15, h - 6), (9, h - 6)], G[2]); a.rect(5, h - 2, 15, 2, G[1]); a.rect(8, h - 6, 5, 2, G[4]); a.rect(11, 8, 3, h - 13, G[2]); a.rect(11, 8, 1, h - 13, G[4]); a.stamp(10, 0, ('..3..', '.343.', '..2..', '.232.', '23332', '.121.'), G)
    for i in range(tiers): y = 12 + i * (h - 22) // tiers; w = 5 + i * 2; a.poly([(12 - w, y), (12 + w, y), (12 + w - 4, y + 4), (12 - w + 4, y + 4)], G[2]); a.rect(12 - w, y, 2 * w + 1, 1, G[4]); a.rect(12, y + 1, w - 2, 2, G[1])
    a = a.outlined(INK)
    for i in range(tiers): y = 12 + i * (h - 22) // tiers; w = 5 + i * 2; [a.stamp(q, y - 3, ('.3.', '343', '343', '.4.'), G) for q in (12 - w, 12 + w)]
    return a
def rock(w, h, C, seed, ink=INK):
    """A boulder with flat faces"""
    a = Art(w, h); r = random.Random(seed); n = 9; P = [(w / 2 - math.cos(math.pi * k / n) * w / 2 * r.uniform(.86, 1), h - math.sin(math.pi * k / n) ** .7 * h * r.uniform(.8, 1)) for k in range(n + 1)]; P = [(max(0, min(w - 1, x)), max(0, min(h, y))) for x, y in P]; k = r.choice((3, 4)); m = (w * r.uniform(.36, .5), h * r.uniform(.42, .55))
    a.poly(P, C[1]); a.poly([P[0], *P[1:k + 1], m, (w * .24, h)], C[2]); a.poly([*P[k - 1:7], (m[0] + w * .12, m[1] - h * .05), m], C[3]); a.line([P[k - 1], m, (w * .24, h)], C[3]); a.line([m, (w * .62, h)], C[0]); a.line([P[7], (m[0] + w * .3, m[1] + h * .3)], C[0]); a.line(P[2:7], C[-1]); a.rect(0, h - 1, w, 1, C[0]) if h > 12 else None
    g = np.array(a.im); y, x = np.mgrid[:h, :w]; o = Art(w, h); o.poly(P, C[1]); g[~o.mask()] = 0; a._set(g); return a.outlined(ink) if ink else a
def crystal(C, sizes=((0, 34, 6), (-9, 22, 5), (9, 25, 5), (-16, 13, 4), (16, 15, 4)), ink=INK):
    """A cluster of cut crystals: each has a light, a middle and a dark face"""
    H = max(s[1] for s in sizes) + 4; W = 2 * max(abs(s[0]) + s[1] // 3 + s[2] for s in sizes) + 4; a = Art(W, H); c = W // 2
    for x, h, w in sorted(sizes, key=lambda s: -s[1])[::-1][::-1]:
        t = Art(W, H); lean = x * .45; b = c + x * .75; tx = b + lean; ty = H - h; sh = ty + w * 1.3; f = [(b - w, H), (tx - w, sh), (tx, ty), (tx + w, sh), (b + w, H)]
        t.poly(f, C[2]); t.poly([(b - w, H), (tx - w, sh), (tx, ty), (tx - w * .2, sh + 2), (b - w * .3, H)], C[3]); t.poly([(tx, ty), (tx + w, sh), (b + w, H), (b + w * .4, H), (tx + w * .4, sh + 2)], C[1]); t.line([(tx - w + 1, sh), (tx, ty)], C[4]); t.line([(tx - w * .2, sh + 2), (b - w * .3, H)], C[4]); a.put(t.outlined(ink), -1, -1) if ink else a.put(t, 0, 0)
    return a
def water(a, y, h, C, seed=1):
    """Still water: flat bands that get darker towards us, and short glints"""
    r = random.Random(seed); n = len(C) - 1
    for i in range(n): a.rect(0, y + h * i // n, a.w, h - h * i // n, C[n - 1 - i])
    a.rect(0, y, a.w, 1, C[-1])
    for _ in range(a.w * h // 260): q, v = r.randrange(0, a.w - 14), y + 2 + r.randrange(0, max(1, h - 3)); w = r.randrange(4, 13); a.rect(q, v, w, 1, C[min(n, n - 1 - (v - y) * n // h + 1)]); a.rect(q + 3, v + 1, w - 3, 1, C[max(0, n - 2 - (v - y) * n // h)])
def fall(w, h, C, seed=1):
    """Falling water, or lava: long flat strips and foam below"""
    a = Art(w, h); r = random.Random(seed); a.rect(0, 0, w, h, C[2])
    for x in range(0, w, 3):
        y = -r.randrange(0, 40)
        while y < h: n = r.randrange(18, 60); a.rect(x, max(0, y), 3 if r.random() < .6 else 2, n, C[r.choice((1, 2, 2, 3, 3, 4))]); y += n + r.randrange(0, 14)
    a.rect(0, 0, 1, h, C[1]); a.rect(w - 2, 0, 2, h, C[1]); return a
def foam(w, C, seed=1): r = random.Random(seed); c = [(x, 9 + r.random() * 4, r.uniform(3, 6)) for x in range(5, w - 4, 4)]; a = lumps(c, w, 18, C); g = np.array(a.im); g[15:] = 0; a._set(g); return a
def lotus(a, x, y, C=SPICE[4]): a.stamp(x - 5, y - 6, ('....33.....', '.2.3333.2..', '.32333323..', '2233333322.', '12223322211', '.112222211.'), C)
def pad(a, x, y, w, C=GREEN): a.oval(x, y, w, max(3, w // 3), C[1]); a.oval(x, y, w - 1, max(3, w // 3) - 1, C[3]); a.rect(x + w // 2, y + 1, w // 2 - 1, 1, C[2])
def ridge(a, base, top, C, seed, foot, step=3, trees=False):
    """A line of hills across a far picture"""
    r = random.Random(seed); f = [(r.uniform(.5, 1), r.uniform(0, 6.3), k) for k in (1, 2, 3, 5)]; s = sum(q[0] / q[2] for q in f)
    for x in range(0, a.w, step): h = sum(m / k * (.5 + .5 * math.sin(x * k * 2 * math.pi / a.w + p)) for m, p, k in f) / s; y = round(base - top * h); a.rect(x, y, step, foot - y, C[1]); a.rect(x, y, step, 2, C[2])
def rows(a, x0, x1, y0, y1, C, w=14, h=7, seed=1, much=.35):
    """A wall of dressed stone"""
    r = random.Random(seed); a.rect(x0, y0, x1 - x0, y1 - y0, C[1])
    for j, y in enumerate(range(y0, y1, h)):
        a.rect(x0, min(y1, y + h) - 1, x1 - x0, 1, C[0])
        for x in range(x0 - (j % 2) * (w // 2), x1, w):
            if x >= x0: a.rect(x, y, 1, min(h, y1 - y), C[0])
            if r.random() < much and x >= x0 and x + w <= x1: a.rect(x + 1, y, w - 1, min(h - 1, y1 - y), C[2]); a.rect(x + 1, y, w - 1, 1, C[3])
def black_sun(a, x, y, r, C=ramp('7c2c4c b84c4c e88850 fcc874 fff4c8')):
    """The eclipse: a black disc with a ring of light and long rays"""
    for k in range(28): t = k * math.pi / 14; L = r * (2.3 if k % 2 == 0 else 1.7); a.poly([(x + r * math.cos(t - .06), y + r * math.sin(t - .06)), (x + L * math.cos(t), y + L * math.sin(t)), (x + r * math.cos(t + .06), y + r * math.sin(t + .06))], C[1])
    for d, c in ((r * .42, 1), (r * .26, 2), (r * .15, 3), (r * .07, 4)): a.disc(x, y, r + d, C[c])
    a.disc(x, y, r, rgb('0c0620')); a.disc(x + r * .1, y + r * .1, r * .84, rgb('180c30'))
