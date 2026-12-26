"""The spice market at sunset, drawn pixel by pixel. See pixel_kit.py for the rules."""
from pixel_kit import *

R = random.Random(7)
INK = rgb('2c1440')                                                        # outlines are dark violet, never black
SKY = ramp('4a3a8e 6a469e 9452a4 c25e9e e8748e fb9484 ffb888 ffd898')
CLOUD = ramp('c0609e f08a96 ffb89a ffe2b0')
TOWN = ramp('8e4a96 a4569c bc649e d67c9e f29c98')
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

# The floor: pale sandstone on terracotta. body: the ramps of the ground from the surface down
STYLE = dict(ink=INK, top=ramp('8c4870 b87078 e0a884 f4d0a4 fff2dc'), body=[ramp('6c2c5c 9c4060 c45c64'), ramp('4c2458 6c305c 8a4064'), ramp('381c4c 4c2454 603058'), ramp('241038 2c1440 3c1c4c')],
             trim=GOLD, wood=WOOD, cloths=(RED, CLOTH), mote=GOLD[3])

# ------------------------------------------------------------ small things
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

def heap(k, w=13):
    """A brass dish with a cone of spice"""
    C = SPICE[k % 5]; a = Art(w, 13); c = w // 2
    a.poly([(c, 0), (0, 9), (w - 1, 9)], C[1]); a.poly([(c, 0), (1, 9), (c + 1, 9)], C[2]); a.poly([(c, 1), (3, 7), (c - 1, 6)], C[3]); a.dot(c, 0, C[3])
    a.rect(0, 9, w, 3, GOLD[2]); a.rect(0, 9, w, 1, GOLD[4]); a.rect(w * 2 // 3, 10, w - w * 2 // 3, 2, GOLD[1]); a.rect(2, 12, w - 4, 1, GOLD[1]); return a.outlined(INK)

def sack(k):
    C = SPICE[k % 5]; a = Art(19, 22); B = SAND
    a.oval(0, 8, 19, 14, B[1]); a.rect(1, 8, 17, 8, B[1]); a.oval(0, 8, 14, 13, B[2]); a.rect(1, 9, 11, 7, B[2]); a.oval(2, 9, 6, 9, B[3])
    a.poly([(9, 0), (2, 8), (16, 8)], C[1]); a.poly([(9, 0), (2, 8), (10, 8)], C[2]); a.poly([(8, 2), (5, 6), (8, 6)], C[3])
    a.rect(0, 7, 19, 3, B[3]); a.rect(0, 7, 13, 1, B[4]); a.rect(13, 7, 6, 3, B[2]); a.rect(1, 10, 17, 1, B[0]); a.stamp(7, 13, ('..2..', '.222.', '22222', '.222.', '..2..'), C); return a.outlined(INK)

def basket(k):
    a = Art(21, 17); C = [CLAY, GREEN, GOLD, RED][k % 4]
    for x, y in ((4, 4), (9, 2), (15, 4), (6, 6), (12, 6), (17, 6)): a.disc(x, y, 3, C[1]); a.disc(x - .5, y - .6, 2, C[2]); a.dot(x - 1, y - 2, C[-1])
    a.rect(0, 7, 21, 3, WOOD[3]); a.rect(0, 7, 21, 1, WOOD[4]); a.poly([(1, 10), (19, 10), (16, 16), (4, 16)], WOOD[2])
    for y in (10, 12, 14):
        for x in range(2 + (y // 2) % 2 * 2, 18, 4): a.rect(x, y, 2, 2, WOOD[3] if x < 12 else WOOD[1])
    return a.outlined(INK)

def rolls(n):
    """Rolls of silk, seen from the end"""
    a = Art(9 * n + 1, 9)
    for i in range(n): C = (RED, TEAL, VIOLET, SPICE[1], CLOTH, SPICE[4])[R.randrange(6)]; a.disc(4 + i * 9, 4, 4, C[1]); a.disc(4 + i * 9 - .4, 3.6, 3, C[2]); a.disc(4 + i * 9, 4, 1, C[0]); a.dot(2 + i * 9, 2, C[3])
    return a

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

def awning(w, A, B, h=17):
    """Striped cloth that comes towards you: narrow at the top, wide at the bottom, with a scalloped edge"""
    a = Art(w, h + 6); n = max(4, round(w / 10)); top = 5
    for i in range(n):
        C = A if i % 2 else B; x0, x1 = top + (w - 2 * top) * i / n, top + (w - 2 * top) * (i + 1) / n; u0, u1 = w * i / n, w * (i + 1) / n
        a.poly([(x0, 0), (x1 - 1, 0), (u1 - 1, h - 1), (u0, h - 1)], C[2]); L = round(u0); K = round(u1) - L
        a.poly([(x0, 0), (x1 - 1, 0), (x1 - 1 + (u1 - x1) * .3, h * .3), (x0 + (u0 - x0) * .3, h * .3)], C[3])
        a.rect(L, h - 1, K, 1, C[0]); a.rect(L, h, K, 3, C[1]); a.oval(L, h - 1, K, 7, C[1]); a.rect(L + 1, h, max(1, K // 2 - 1), 3, C[2])
    a.rect(top, 0, w - 2 * top, 1, CLOTH[2]); return a.outlined(INK)

def window(lit, C=WOOD):
    a = Art(19, 24); a.rect(0, 0, 19, 24, C[1]); a.rect(1, 0, 17, 2, C[4]); a.rect(3, 3, 13, 18, SPICE[1][1] if lit else DEEP[1])
    if lit: a.rect(3, 9, 13, 12, SPICE[1][2]); a.rect(5, 15, 9, 6, SPICE[1][3])
    for x in (6, 9, 12): a.rect(x, 3, 1, 18, C[1])
    a.rect(3, 10, 13, 1, C[1]); a.rect(0, 2, 3, 20, C[3]); a.rect(16, 2, 3, 20, C[2]); a.rect(-1, 21, 21, 3, C[3]); a.rect(0, 21, 19, 1, C[4]); return a.outlined(C[0])

def flowers(a, x0, x1, y, dip):
    """A string of marigolds and jasmine"""
    n = max(2, round((x1 - x0) / 4))
    for i in range(n + 1):
        t = i / n; x, z = x0 + (x1 - x0) * t, y + dip * 4 * t * (1 - t); C = (SPICE[1], CLOTH, SPICE[0])[(i // 2) % 3]; a.disc(x, z, 2, C[1]); a.disc(x, z - .5, 1, C[2]); a.dot(x - 1, z - 1, C[3])

# ------------------------------------------------------------ shops
def shop(w, goods, cover, wall=PLASTER, upper=0, umbrella=False):
    """An open shop of w pixels. The picture's bottom is the street. upper: height of the storey above"""
    H = 170; m = 14; a = Art(w + 2 * m, H); x0, x1 = m, m + w; foot = H; sill = foot - 7; top = sill - 54
    a.rect(x0 - 4, sill, w + 8, 7, SAND[1]); a.rect(x0 - 4, sill, w + 8, 2, SAND[3]); a.rect(x0 - 4, foot - 1, w + 8, 1, SAND[0])
    for x in range(x0 + 6, x1, 17): a.rect(x, sill + 2, 1, 4, SAND[0])
    a.rect(x0, top, w, 54, DEEP[1]); c = m + w // 2                       # the dark inside, and the light of a lamp on the back wall in flat rings
    for r, k in ((w * .46, DEEP[2]), (w * .33, DEEP[3]), (w * .18, rgb('96505c'))): t = Art(a.w, H); t.oval(c - int(r), top + 24 - int(r * .62), int(2 * r), int(r * 1.24), k); g = np.array(t.im); g[:top] = 0; g[sill:] = 0; g[:, :x0] = 0; g[:, x1:] = 0; t._set(g); a.put(t, 0, 0)
    for s in (0, 1):                                                       # shelves
        y = top + 23 + s * 13; a.rect(x0 + 6, y, w - 12, 2, WOOD[2]); a.rect(x0 + 6, y, w - 12, 1, WOOD[3]); a.rect(x0 + 6, y + 2, w - 12, 1, DEEP[0]); q = x0 + 9
        while q < x1 - 18:
            if goods == 'silk': r = rolls(2); a.put(r, q, y - r.h + 1); q += 20 + R.choice((1, 3))
            else: j = jar(R.choice(('small', 'small', 'round') if s else ('small', 'round')), {'brass': GOLD, 'clay': CLAY}.get(goods) or R.choice((GOLD, CLAY, BLUE))); a.put(j, q, y - j.h + 1); q += j.w + R.choice((0, 1, 4))
    cx0, cx1, cy = x0 + 9, x1 - 9, sill - 15                               # the counter
    a.rect(cx0 - 1, cy - 1, cx1 - cx0 + 2, 17, INK); a.rect(cx0, cy + 3, cx1 - cx0, 12, WOOD[1]); n = max(2, (cx1 - cx0) // 17)
    for i in range(n): u = cx0 + (cx1 - cx0) * i // n; v = cx0 + (cx1 - cx0) * (i + 1) // n; a.rect(u + 2, cy + 5, v - u - 4, 8, WOOD[2]); a.rect(u + 2, cy + 5, v - u - 4, 1, WOOD[0]); a.rect(u + 2, cy + 12, v - u - 4, 1, WOOD[3]); a.stamp((u + v) // 2 - 2, cy + 6, ('..3..', '.343.', '34443', '.343.', '..3..'), WOOD)
    a.rect(cx0, cy, cx1 - cx0, 3, WOOD[4]); a.rect(cx0, cy + 2, cx1 - cx0, 1, WOOD[3]); q = cx0 + 3; k = R.randrange(5)
    while q < cx1 - 15:
        if goods == 'silk': r = rolls(2).outlined(INK); a.put(r, q, cy - r.h + 2); q += 23
        elif goods in ('brass', 'clay'): j = jar(R.choice(('round', 'tall')), GOLD if goods == 'brass' else CLAY); a.put(j, q, cy - j.h + 2); q += j.w + 3
        else: h = heap(k); a.put(h, q, cy - h.h + 2); q += h.w + 2
        k += 1
    P = post(54)
    for x in [x0 - 1, x1 - 10] + ([c - 5] if w > 104 else []): a.put(P, x, top)
    a.rect(x0 - 2, top - 3, w + 4, 5, WOOD[2]); a.rect(x0 - 2, top - 3, w + 4, 1, WOOD[4]); a.rect(x0, top + 2, w, 3, DEEP[0])
    for x in ([c - w // 4, c + w // 4] if w > 104 else [c]): a.put(lamp(), x - 8, top + 8)
    flowers(a, x0 + 8, c if w > 104 else x1 - 8, top + 7, 6)
    if w > 104: flowers(a, c, x1 - 8, top + 7, 6)
    y = top - 3
    if upper:                                                              # a storey above, with a balcony
        t = y - upper; a.rect(x0 + 2, t, w - 4, upper, wall[2]); a.rect(x0 + 2, t, w - 4, 7, wall[1]); a.rect(x1 - 9, t, 7, upper, wall[1]); a.rect(x0 + 2, t + 7, 3, upper - 7, wall[3])
        for _ in range(4): q, v = R.randrange(x0 + 8, x1 - 20), t + R.randrange(10, upper - 6); a.rect(q, v, 5, 1, wall[1]); a.rect(q + 2, v + 1, 5, 1, wall[1])
        n = max(2, w // 34)
        for i in range(n): a.put(window(i % 3 != 1), x0 + w * (i + .5) / n - 10, t + 9)
        b = y - 13; a.rect(x0 + 1, b - 1, w - 2, 15, WOOD[1])               # the balcony's rail
        for x in range(x0 + 4, x1 - 4, 5): a.stamp(x, b + 2, ('.3.', '333', '332', '.3.', '.3.', '332', '332', '.2.'), WOOD)
        a.rect(x0 - 2, b - 2, w + 4, 3, WOOD[3]); a.rect(x0 - 2, b - 2, w + 4, 1, WOOD[4]); a.rect(x0 - 3, y - 3, w + 6, 4, WOOD[3]); a.rect(x0 - 3, y - 3, w + 6, 1, WOOD[4])
        C = R.choice((RED, TEAL, VIOLET)); s = x0 + 10 + R.randrange(max(1, w - 50)); a.rect(s, b - 3, 17, 16, INK); a.rect(s + 1, b - 2, 15, 14, C[2]); a.rect(s + 1, b - 2, 15, 1, C[3]); a.rect(s + 12, b - 1, 4, 13, C[1]); a.rect(s + 1, b + 9, 15, 2, GOLD[3])
        rh = 24; roof(a, x0 + 12, x1 - 12, t - rh, t, 20)
    else: rh = 32; roof(a, x0 + 10, x1 - 10, y - rh - 4, y - 4, 18)
    if cover: aw = awning(w + 8, *cover); a.put(aw, x0 - 5, top - 9)
    a = a.outlined(INK); q = x0 - 2                                        # what stands in front of the step
    while q < x1 - 14:
        if abs(q + 10 - c) > w * .16:
            t = {'spice': lambda: sack(R.randrange(5)), 'brass': lambda: jar('big', GOLD), 'clay': lambda: jar('big', CLAY), 'silk': lambda: basket(R.randrange(4)), 'fruit': lambda: basket(R.randrange(4))}[goods](); a.put(t, q, a.h - t.h - R.choice((0, 0, 1))); q += t.w + R.choice((0, 2))
        else: q += 6
    return a

def parasol(C, D):
    """A temple festival's silk umbrella over a small stall"""
    a = Art(70, 92); a.rect(34, 14, 3, 78, WOOD[3]); a.rect(36, 14, 1, 78, WOOD[1])
    for i, (x0, x1) in enumerate(((3, 16), (16, 29), (29, 42), (42, 55), (55, 68))): K = C if i % 2 == 0 else D; a.poly([(35, 5), (x0, 28), (x1, 28)], K[2] if i < 3 else K[1]); a.oval(x0, 24, x1 - x0 + 1, 9, K[2] if i < 3 else K[1]); a.rect(x0 + 1, 33, x1 - x0 - 1, 2, GOLD[3]); [a.rect(x, 35, 1, 3, GOLD[2]) for x in range(x0 + 1, x1, 2)]
    a.poly([(35, 5), (8, 24), (17, 22)], C[3]); a.stamp(33, 0, ('..3..', '.343.', '..3..', '.232.', '23332', '12221'), GOLD); a.rect(7, 72, 57, 4, WOOD[4]); a.rect(7, 74, 57, 2, WOOD[3]); a.rect(10, 76, 51, 16, WOOD[1])
    for x in range(12, 60, 10): a.rect(x, 78, 7, 12, WOOD[2]); a.rect(x, 78, 7, 1, WOOD[0])
    a = a.outlined(INK)
    for i in range(4): h = heap(i); a.put(h, 8 + i * 14, 61)
    return a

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

def near():
    a = Art(825, 275); base = 249; street(a, base - 2, ramp('5a3270 7a447e 9a5a8a'))
    lot = [(4, shop(112, 'spice', (RED, CLOTH))), (118, banana()), (155, shop(84, 'brass', None, BLUE, 40)), (252, parasol(VIOLET, SPICE[1])), (322, shop(116, 'silk', (VIOLET, SPICE[1]))), (458, shop(88, 'clay', None)), (530, banana(46)), (585, shop(114, 'spice', (TEAL, CLOTH), PLASTER, 40)), (722, shop(84, 'fruit', (SPICE[0], CLOTH)))]
    for x, t in lot: a.rect(x + 8, base - 1, t.w - 12, 3, rgb('4a2864'))
    for x, y0, x1, y1 in ((112, 135, 180, 122), (245, 122, 340, 135), (440, 135, 478, 135), (560, 135, 600, 122), (705, 122, 745, 135), (800, 135, 850, 135)): bunting(a, x, x1, y0, y1, 9)
    for x, t in lot: a.put(t, x, base + 1 - t.h, wrap=True)
    for x, t in ((146, sack(1)), (330, jar('big', CLAY)), (536, jar('big', GOLD)), (560, basket(2)), (708, sack(0))): a.put(t, x, base + 5 - t.h, wrap=True)
    air = np.array(rgb('6c3a86'), float); return a.recoloured(lambda c: tuple(int(v) for v in (np.array(c) * .78 + np.mean(c) * .22) * .66 + air * .27))      # calmer than what she stands on

# ------------------------------------------------------------ further away
def house(w, h, k, lit):
    """A house of the middle row: three storeys at most, few details"""
    a = Art(w + 16, h + 40); x0 = 8; top = 40; W = (PLASTER, BLUE, CLAY)[k % 3]; a.rect(x0, top, w, h, W[2]); a.rect(x0 + w - 7, top, 7, h, W[1]); a.rect(x0, top, w, 5, W[1])
    for f in range(h // 38):
        y = top + 10 + f * 38; n = max(1, w // 24)
        for i in range(n): a.put(window((i + f + k) % 3 == 0), x0 + w * (i + .5) / n - 10, y)
        if f: a.rect(x0 - 3, y - 9, w + 6, 3, WOOD[3]); a.rect(x0 - 3, y - 6, w + 6, 1, W[0])
    roof(a, x0 + 8, x0 + w - 8, 18, top, 14, w > 60); return a.outlined(INK)

def palm(h, lean, C, trunk):
    a = Art(70, h + 30); x, y = 35 + lean, 22
    for i in range(h + 8): t = i / (h + 8); q = x - lean * t * t; a.rect(round(q) - 1, y + i, 3, 1, trunk[1] if i % 5 else trunk[0]); a.dot(round(q) - 1, y + i, trunk[2])
    for ang, L in ((-2.9, 26), (-2.4, 24), (-1.9, 18), (-1.2, 18), (-.7, 24), (-.2, 26), (.25, 20), (2.9, 20)):
        P = [(x + math.cos(ang) * L * t, y + math.sin(ang) * L * t * .8 + 17 * t * t) for t in [k / 14 for k in range(15)]]
        for k, (u, v) in enumerate(P[1:]): n = round(6 * math.sin(math.pi * min(1, (k + 2) / 15)) ** .6); a.rect(round(u), round(v), 2, n, C[1] if k % 2 else C[0])
        a.line(P, C[2]); a.line([(u, v - 1) for u, v in P[2:9]], C[3])
    [a.disc(x + d, y + 3, 2, trunk[2]) for d in (-3, 2)]; return a

def mid():
    a = Art(396, 156); x = 4
    for i, (w, h) in enumerate(((58, 76), (44, 114), (72, 76), (50, 92), (62, 76), (42, 114))):
        if i % 2: a.put(palm(96 + 6 * i, (-8, 9)[i // 2 % 2], GREEN, WOOD), x - 40, 156 - 128 - 6 * i, wrap=True)
        t = house(w, h, i, 1); a.put(t, x - 8, 156 - t.h + 1, wrap=True); x += w + (5 if i % 2 else 12)
    haze = np.array(rgb('8a4c98'), float); lift = lambda c: tuple(int(v) for v in np.array(c) * np.array((.42, .40, .46)) + haze * .52); return a.recoloured(lift)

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

def cloud(w, seed):
    """Lit from below by the sun: pale at the foot, violet at the top"""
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

def far():
    a = Art(600, 350, SKY[-1]); edge = [80, 104, 126, 146, 164, 181, 197]                                                       # flat bands of sky, joined by two broken lines each
    y = 0
    for i, e in enumerate(edge): a.rect(0, y, 600, e - y, SKY[i]); y = e
    for i, e in enumerate(edge):
        for k in range(0, 600, 24): j = (k * 7 + i * 11) % 24; a.rect(k + j - 8, e, 13, 1, SKY[i]); a.rect(k + j + 3, e - 1, 0, 0, SKY[i]); a.rect(k + (j + 12) % 24, e + 2, 5, 1, SKY[i])
    a.disc(330, 200, 46, rgb('ffe6a4')); a.disc(330, 200, 38, rgb('fff6cc'))
    for y, w in ((192, 76), (201, 90), (211, 92)): a.rect(330 - w // 2, y, w, 2, SKY[-1])
    for x, y, w, s in ((40, 118, 120, 1), (196, 92, 70, 2), (398, 104, 150, 3), (270, 150, 60, 5), (520, 160, 90, 6), (-20, 172, 80, 7)): a.put(cloud(w, s), x, y)
    foot = 245; back = ramp('d8708e e47e90 f08c90 fa9e92 ffb49a')
    for x, w, h in ((-10, 90, 30), (60, 120, 40), (190, 110, 32), (380, 130, 36), (500, 120, 44)): a.disc(x + w / 2, foot + w * .55 - h, w * .55, back[0])
    r = random.Random(3)
    for row, (C, lo, hi) in enumerate(((back, 26, 40), (TOWN, 14, 27))):
        for x, h in (((128, 116),) if row else ((470, 92),)): g = gopuram(round(h * .62), h, 7, C); a.put(g, x, foot - h)
        x = -6
        while x < 600:
            w, h = r.randrange(24, 44), r.randrange(lo, hi); a.rect(x, foot - h, w, h, C[2]); a.rect(x, foot - h, 4, h, C[3]); a.rect(x + w - 6, foot - h, 6, h, C[1]); a.poly([(x + 5, foot - h - 9), (x + w - 6, foot - h - 9), (x + w + 2, foot - h), (x - 4, foot - h)], C[1]); a.rect(x + 5, foot - h - 9, w - 10, 1, C[3]); a.rect(x - 4, foot - h, w + 7, 1, C[0])
            for q in range(x + 7, x + w - 9, 9): a.rect(q, foot - h + 6, 4, 6, SPICE[1][2] if row and r.random() < .4 else C[0])
            x += w + r.randrange(0, 6)
        for _ in range(5): p = palm(r.randrange(24, 40), r.choice((-5, 5)), [C[0], C[0], C[1], C[2]], [C[0], C[1], C[2]]); a.put(p, r.randrange(0, 560), foot - p.h)
    a.rect(0, foot, 600, 105, TOWN[0]); return a
