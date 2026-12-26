"""A gorge full of wind: banded red cliffs, long flags, rope bridges and clouds blown thin."""
from draw_parts import *

R = random.Random(85)
CLIFF = ramp('5c2c5c 9c4860 d47858 f4ac6c ffdc9c')
SKY = ramp('2c94b4 3ca8bc 58bcc0 7cd0c4 a0dcc4 c4e8c8 e4f4d0 fcfcdc')
CLOUD = ramp('a8dcd4 d0ece0 f4fcf0 ffffff')
BRUSH = ramp('3c4c54 6c7c50 a8a854 e0d470')
STYLE = dict(ink=INK, kind='brick', course=9, top=ramp('8c4460 c87058 f8b070 ffe09c fffcd8'), body=[ramp('7c3c5c b05c58 d48460'), ramp('602c54 8c4858 ac6858'), ramp('441c48 683450 844c54'), ramp('2c1038 441c48 602c50')], trim=ramp('1c5c74 2c98a0 58d0bc b0f4d0 f8fff0'), wood=ramp('4c2454 7c3c5c b06458 e09c64 fcd498'), cloths=(TEAL, SPICE[1]), mote=rgb('f8fff0'))

def cliff(w, h, seed, C=CLIFF, ink=INK):
    """A tower of rock in layers; the wind has worn the soft ones back"""
    a = Art(w + 12, h); r = random.Random(seed); y = 0; k = 0
    while y < h:
        n = r.randrange(9, 24); soft = k % 2; q = (7 if soft else 1) + r.randrange(0, 4) + max(0, 14 - y // 5); L, W = q, w + 12 - 2 * q; t = 1 if soft else 2; a.rect(L, y, W, n, C[t]); a.rect(L, y, W // 3 + r.randrange(-6, 7), n, C[t + 1]); a.rect(L + W * 4 // 5, y, W - W * 4 // 5, n, C[t - 1]); a.rect(L, y, W, 1, C[t + 2]); a.rect(L, y + n - 1, W, 1, C[t - 1])
        for _ in range(W // 30): x = r.randrange(L + 3, max(L + 4, L + W - 14)); a.rect(x, y + r.randrange(2, n), r.randrange(6, 14), 1, C[t + 1 if x > L + W // 3 else t])
        if not soft and n > 13: [a.rect(x, y + 3, 1, n - 5, C[t - 1]) for x in range(L + 9, L + W - 4, r.randrange(17, 29))]
        y += n; k += 1
    return a.outlined(ink) if ink else a
def flag(h, C, seed, L=64):
    """A long flag that stands straight out in the wind"""
    a = Art(L + 14, h); a.rect(2, 4, 3, h, WOOD[2]); a.rect(2, 4, 1, h, WOOD[4]); a.stamp(1, 0, ('.3.', '343', '232', '.2.'), GOLD); f = lambda x: 9 + 3.4 * math.sin(x / 7 + seed) * min(1, x / 20)
    for x in range(L): y = round(f(x)); n = round(17 * (1 - .62 * x / L)); s = math.cos(x / 7 + seed); a.rect(5 + x, y, 1, n, C[2] if s > -.3 else C[1]); a.rect(5 + x, y, 1, 2, SPICE[1][2]); a.rect(5 + x, y + n - 2, 1, 2, SPICE[1][1]); s > .7 and a.rect(5 + x, y + 4, 1, max(1, n - 8), C[3])
    return a.outlined(INK)
def bridge(a, x0, x1, y, dip):
    f = lambda x: y + dip * 4 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0))
    for x in range(x0, x1, 6): z = f(x); a.rect(x, z - 17, 1, 18, INK); a.rect(x, z, 5, 4, INK); a.rect(x, z + 1, 5, 2, STYLE['wood'][3])
    for d, c in ((-18, STYLE['wood'][4]), (-17, INK)): [a.dot(x, f(x) + d, c) for x in range(x0, x1)]
def bells():
    """Brass bells on a frame, for the wind to ring"""
    a = Art(62, 78); W = STYLE['wood']; [slab(a, x, 6, 6, 72, W) for x in (4, 52)]; slab(a, 0, 2, 62, 7, W); a.rect(2, 0, 58, 2, W[4])
    for x, n in ((14, 9), (27, 16), (41, 9)): a.rect(x + 3, 9, 1, n, INK); a.stamp(x - 1, 9 + n, ('...33....', '..2443...', '.234321..', '.234321..', '.234321..', '23443321.', '222222111', '...33....'), GOLD)
    return a.outlined(INK)
def bent(seed, h=54):
    """A small tree that has grown the way the wind blows"""
    a = Art(84, h); a.line([(12, h), (16, h * .6), (28, h * .38), (44, h * .3)], STYLE['wood'][1], 6); a.line([(11, h), (15, h * .6), (27, h * .37), (43, h * .29)], STYLE['wood'][3], 2); a = a.outlined(INK)
    for x, y, w in ((20, 4, 40), (38, 9, 44), (26, 0, 30)): t = mass(crown(w, 18, seed + x), w, 18, BRUSH, seed + x).outlined(INK); a.put(t, x, y)
    return a
def grass_(seed):
    a = Art(34, 18); r = random.Random(seed); [a.line([(3 + i * 2, 17), (7 + i * 2, 9), (15 + i * 2 + r.randrange(3), 5 + r.randrange(5))], BRUSH[1 + i % 3], 2) for i in range(8)]; return a.outlined(INK)

def near():
    a = Art(825, 275); base = 249; a.rect(0, base - 8, 825, 40, CLIFF[1]); a.rect(0, base - 8, 825, 1, CLIFF[4]); [a.rect(R.randrange(0, 800), R.randrange(base - 5, 272), R.randrange(6, 22), 1, CLIFF[R.choice((0, 2, 2))]) for _ in range(130)]
    for x, w, h, s in ((-50, 128, 262, 1), (206, 84, 150, 2), (276, 120, 262, 3), (500, 100, 262, 4), (586, 66, 128, 5)): t = cliff(w, h, s); a.put(t, x, base + 2 - h, wrap=True)
    bridge(a, 84, 280, 74, 26); bridge(a, 404, 504, 60, 14); bridge(a, 608, 778, 46, 22)
    for x, t in ((104, flag(196, RED, 1)), (424, flag(150, TEAL, 3, 56)), (690, flag(206, VIOLET, 5)), (160, bells()), (640, bells()), (440, bent(3)), (12, bent(1)), (330, flag(96, SPICE[4], 2, 46)), (740, bent(8, 60))): a.put(t, x, base + 1 - t.h, wrap=True)
    for i, x in enumerate((90, 232, 300, 402, 540, 606, 720, 800)): t = grass_(i) if i % 3 else rock(34, 20, CLIFF, i); a.put(t, x, base + 5 - t.h, wrap=True)
    return behind(a, 'a0686c', .76, .19, .10)

def mid():
    a = Art(396, 156)
    for x, w, h, s in ((-20, 76, 150, 11), (70, 44, 84, 12), (140, 88, 128, 13), (238, 40, 100, 14), (290, 70, 154, 15)): t = cliff(w, h, s, CLIFF, None); a.put(t, x, 156 - h, wrap=True)
    for x0, x1, y in ((62, 146, 60), (226, 296, 48)): [a.rect(x, y + 34 * ((x - x0) / (x1 - x0)) * (1 - (x - x0) / (x1 - x0)), 3, 2, CLIFF[0]) for x in range(x0, x1, 4)]
    return hazy(a, 'c0d0b8', .48, .48)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for i in range(34): x, y, n = R.randrange(0, 560), R.randrange(84, 200), R.randrange(30, 120); a.rect(x, y, n, 2, CLOUD[2]); a.rect(x + 10, y + 2, n - 6, 1, CLOUD[1]); a.rect(x + n // 3, y - 1, n // 3, 1, CLOUD[3])
    for K, S_ in ((ramp('8cc0b8 9cccbc b0d8c4 c8e4d0 e0f0dc'), ((20, 60, 110, 1), (150, 40, 84, 2), (250, 76, 128, 3), (400, 46, 96, 4), (500, 60, 120, 5))), (ramp('a48c94 b89c98 ccb0a0 e0c8b0 f4e4c8'), ((-20, 60, 70, 6), (96, 50, 92, 7), (206, 34, 50, 8), (330, 64, 82, 9), (452, 40, 60, 10), (560, 60, 88, 11)))):
        for x, w, h, s in S_: t = cliff(w, h, s, K, None); a.put(t, x, foot - h, wrap=True)
        a.rect(0, foot - 10, 600, 12, K[1])
    a.rect(0, foot, 600, 105, rgb('a48c94')); return a
