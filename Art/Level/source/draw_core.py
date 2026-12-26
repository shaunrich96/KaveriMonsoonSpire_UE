"""The eclipse core: black rock that hangs over a sea of lava, with pieces of a broken temple, under a burning ring."""
from draw_parts import *

R = random.Random(71)
ROCK = ramp('240c30 4c1c44 7c3050 a84c54 d87c5c')
LAVA = ramp('9c1c40 e83c30 ff8420 ffcc38 fff8b0')
RUIN = ramp('30103c 5c2450 8c3c5c bc6064 ec9470')
SKY = ramp('1c0830 340c40 541450 80205c b03058 dc4848 f87040 ffa44c')
STYLE = dict(ink=rgb('180424'), kind='rock', frieze=False, glow=LAVA[2], glow2=LAVA[0], top=ramp('7c3050 a84c54 e08464 ffbc84 fff0c0'), body=[ramp('30103c 5c2450 7c3858'), ramp('240c34 441840 5c284c'), ramp('1c0828 341034 48183c'), ramp('100418 200828 301034')], trim=ramp('5c1440 b03048 f46c34 ffc048 fff8b0'), wood=ramp('240c30 54204c 88405c c06c68 f8b080'), cloths=(LAVA, [LAVA[0], LAVA[0], LAVA[1], LAVA[2]]), spike=ramp('b42848 ff6c28 ffb43c fff08c ffffe4'), mote=rgb('ffb43c'))
def INKED(a): return a.outlined(STYLE['ink'])

def cracked(a, seed, n):
    """Lava in the cracks: lines that fork, bright in the middle"""
    r = random.Random(seed); m = a.mask(); t = Art(a.w, a.h)
    for _ in range(n):
        x, y = r.randrange(0, a.w), r.randrange(0, a.h); P = [(x, y)]
        for _ in range(r.randrange(3, 7)): x += r.randrange(-9, 10); y += r.randrange(3, 12); P.append((x, y))
        t.line(P, LAVA[1], 2); t.line(P[1:-1] or P, LAVA[3]); k = P[len(P) // 2]; t.line([k, (k[0] + r.choice((-9, 9)), k[1] + 5)], LAVA[2])
    g = np.array(t.im); g[~m] = 0; t._set(g); a.put(t, 0, 0); return a
def broken(h, seed): p = pillar(h + 40, RUIN, 28, seed=seed); a = Art(p.w, h); a.put(p, 0, -40); g = np.array(a.im); r = random.Random(seed); y = np.array([4 + 7 * abs(math.sin(x * .3 + seed)) + r.random() * 2 for x in range(p.w)]); g[np.mgrid[:h, :p.w][0] < y] = 0; a._set(g); return INKED(cracked(a, seed, 5))
def heap_of_rock(w, h, seed): a = Art(w, h); r = random.Random(seed); [a.put(cracked(rock(q, k, ROCK, i + seed, STYLE['ink']), i, 2), x, h - k - y) for i, (x, y, q, k) in enumerate(((w * .18, h * .34, int(w * .6), int(h * .62)), (0, 0, int(w * .5), int(h * .55)), (w * .42, 0, int(w * .55), int(h * .5)), (w * .26, 0, int(w * .34), int(h * .32))))]; return a
def island(w, h, seed, ruin=True):
    """A rock that hangs in the air, torn off below"""
    a = Art(w, h + 50); r = random.Random(seed); n = 9; P = [(w * k / n, 50 + h * (.25 + .75 * math.sin(math.pi * k / n)) * r.uniform(.6, 1)) for k in range(n + 1)]; a.poly([(0, 50), *P, (w, 50)], ROCK[1]); a.poly([(0, 50), *P[:5], (w * .4, 54)], ROCK[2]); a.rect(2, 49, w - 4, 4, ROCK[3]); a.rect(2, 49, w - 4, 1, ROCK[4]); cracked(a, seed, 3)
    if ruin: [slab(a, x, 49 - q, 8, q, RUIN) or a.rect(x - 2, 49 - q, 12, 3, RUIN[3]) for x, q in ((w * .2, 26), (w * .42, 38), (w * .66, 20))]
    return INKED(a)
def shards(C, k): t = crystal(C, ((0, 30, 6), (-10, 18, 5), (9, 22, 5)) if k else ((0, 20, 5), (8, 13, 4)), STYLE['ink']); return t

def near():
    a = Art(825, 275); base = 249; a.rect(0, base - 10, 825, 40, ROCK[1]); a.rect(0, base - 10, 825, 1, ROCK[3])
    for i in range(40): x, y = R.randrange(0, 800), R.randrange(base - 8, 268); a.poly([(x, y), (x + 14, y - 2), (x + 20, y + 3), (x + 5, y + 5)], ROCK[2])
    for x, w in ((96, 34), (560, 40)): f = fall(w, 250, LAVA, x); a.put(INKED(f), x, 0); b = foam(w + 26, [LAVA[2], LAVA[3], LAVA[4]], x); a.put(b, x - 12, base - 14)
    for x, t in ((20, broken(170, 1)), (300, INKED(cracked(pillar(232, RUIN, 30, seed=3), 3, 9))), (496, broken(120, 4)), (650, INKED(cracked(pillar(232, RUIN, 30, seed=6), 6, 9))), (770, broken(90, 7)), (150, heap_of_rock(110, 96, 2)), (380, heap_of_rock(112, 112, 8)), (690, heap_of_rock(84, 74, 14))): a.put(t, x, base + 2 - t.h, wrap=True)
    D = ramp('240c34 48205c 74348c b45cb4 f0a0d8')
    for i, x in enumerate((74, 138, 262, 356, 478, 542, 616, 744, 806)): t = shards(D, i % 2); a.put(t, x, base + 4 - t.h, wrap=True)
    for x, y, w, h in ((216, 40, 66, 34), (430, 26, 54, 30), (728, 60, 60, 30)): t = island(w, h, x); a.put(t, x, y - 30)
    return behind(a, '541440', .80, .16, .06)

def mid():
    a = Art(396, 156); water(a, 118, 38, LAVA, 6)
    for x, w, h, s in ((0, 90, 96, 3), (130, 70, 70, 9), (236, 100, 110, 15), (340, 60, 60, 21)): t = heap_of_rock(w, h, s); a.put(t, x, 140 - h, wrap=True)
    for x, y, w, h, s in ((80, 6, 56, 30, 1), (196, -14, 70, 36, 2), (330, 0, 50, 28, 5)): t = island(w, h, s); a.put(t, x, y, wrap=True)
    f = fall(18, 90, LAVA, 3); a.put(f, 214, 40); f = fall(12, 100, LAVA, 5); a.put(f, 40, 50); return hazy(a, 'a42c4c', .62, .33)

def far():
    a = sky(SKY, (84, 110, 134, 156, 178, 198, 216)); foot = 245; cx, cy = 330, 140; r = random.Random(1)
    for rr, c in ((66, 'b03058'), (58, 'f87040'), (52, 'ffcc38'), (47, 'fff8c8')):
        a.disc(cx, cy, rr - 4, rgb(c))
        for k in range(18): t = k * math.pi / 9 + rr; q = rr + (5 if k % 3 else 13) * (rr / 60); a.poly([(cx + math.cos(t - .16) * (rr - 6), cy + math.sin(t - .16) * (rr - 6)), (cx + math.cos(t + .06) * q, cy + math.sin(t + .06) * q), (cx + math.cos(t + .2) * (rr - 6), cy + math.sin(t + .2) * (rr - 6))], rgb(c))
    a.disc(cx, cy, 42, rgb('14041c'))
    for x, y, w, s in ((30, 110, 150, 1), (430, 100, 150, 3), (170, 172, 90, 4), (500, 172, 90, 6)): a.put(cloud(w, s, ramp('54144c 7c1c54 a82c54 d04850')), x, y)
    ridge(a, 226, 70, ramp('5c1448 80205c b03058'), 3, foot); F = ramp('3c0c3c 5c1448 80205c a83058 d85050')
    for x, h in ((110, 90), (480, 104)): g = gopuram(round(h * .6), h, 7, F); a.put(g, x, foot - h)
    ridge(a, 240, 26, ramp('340c3c 4c1044 80205c'), 8, foot); a.rect(0, foot - 6, 600, 111, LAVA[1]); a.rect(0, foot - 6, 600, 2, LAVA[3]); [a.rect(r.randrange(0, 590), r.randrange(foot - 4, foot + 20), r.randrange(6, 22), 1, LAVA[r.choice((2, 3))]) for _ in range(80)]; return a
