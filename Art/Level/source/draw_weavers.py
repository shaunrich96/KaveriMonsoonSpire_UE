"""The silk weavers' lane: long cloths hung up to dry, looms under tiled porches and vats of dye."""
from draw_parts import *

R = random.Random(91)
WALL = ramp('6c4c8c a888b0 dcc8cc fcecd8 fffcf0')
PINK = SPICE[4]; LIME = SPICE[2]; SAFF = SPICE[1]
SKY = ramp('48a8d4 60b8d8 80c8dc a0d8dc c0e4dc dcf0dc f0f8e0 fcfce8')
CLOUD = ramp('c8e4e8 e8f4f0 fcfffc ffffff')
STYLE = dict(ink=INK, course=8, top=ramp('8c5490 c08cb4 ecc8d0 fff0e4 ffffff'), body=[ramp('6c3c78 98588c b8789c'), ramp('502c68 784478 98608c'), ramp('381c50 583064 744874'), ramp('241040 381c50 54305c')], trim=ramp('8c2c7c d04c90 f884a4 ffc8bc fff4e0'), wood=ramp('4c2454 84405c bc6858 ec9c60 fcd48c'), cloths=(PINK, SAFF), mote=rgb('ffc8e0'))

def silk(w, h, C, seed, B=GOLD):
    """A sari hung over a pole: folds, a broad gold border and small gold flowers"""
    a = Art(w, h); r = random.Random(seed); f = [r.randrange(6, 12) for _ in range(w)]; x = i = 0
    while x < w: n = f[i]; d = round(3 * math.sin(i * 1.3)); a.rect(x, 0, n, h - 5 + d, C[2]); a.rect(x, 0, max(1, n // 3), h - 5 + d, C[3]); a.rect(x + n - max(1, n // 4), 0, n // 4 + 1, h - 5 + d, C[1]); a.rect(x, h - 16 + d, n, 9, B[2]); a.rect(x, h - 16 + d, n, 1, B[3]); a.rect(x, h - 9 + d, n, 1, B[1]); a.rect(x + n // 2, h - 13 + d, 2, 3, C[1]); x += n; i += 1
    for y in range(14, h - 22, 15): [a.stamp(q, y, ('.3.', '323', '.3.'), B) for q in range(5 + y % 2 * 7, w - 4, 15)]
    a.rect(0, 0, 4, h - 6, B[2]); a.rect(w - 4, 0, 4, h - 6, B[1]); return a.outlined(INK)
def line_(a, x0, x1, y, cloths):
    """A bamboo pole on two posts, with silk over it"""
    W = STYLE['wood']
    for x in (x0, x1): a.rect(x - 1, y - 6, 7, 250 - y + 2, INK); a.rect(x, y - 5, 5, 250 - y, W[2]); a.rect(x, y - 5, 2, 250 - y, W[4])
    a.rect(x0 - 8, y - 3, x1 - x0 + 21, 6, INK); a.rect(x0 - 7, y - 2, x1 - x0 + 19, 4, W[3]); a.rect(x0 - 7, y - 2, x1 - x0 + 19, 1, W[4])
    for d, w, h, C in cloths: a.put(silk(w, h, C, d + h), x0 + d, y - 2)
def loom():
    """A pit loom with a half-woven cloth on it"""
    a = Art(104, 78); W = STYLE['wood']; [slab(a, x, 4, 6, 74, W) for x in (6, 92)]; slab(a, 0, 4, 104, 6, W); slab(a, 6, 48, 92, 6, W); [a.rect(x, 10, 1, 38, CLOTH[2] if x % 6 else SAFF[2]) for x in range(16, 90, 3)]; a.rect(14, 26, 78, 5, W[3]); a.rect(14, 26, 78, 1, W[4]); a.rect(14, 54, 78, 16, RED[2]); a.rect(14, 54, 78, 2, RED[3]); a.rect(14, 65, 78, 4, GOLD[2]); [a.stamp(x, 58, ('.3.', '323', '.3.'), GOLD) for x in range(20, 88, 12)]; a.disc(98, 40, 11, W[1]); a.disc(98, 40, 9, W[3]); a.disc(98, 40, 6, W[1]); [a.line([(98, 40), (98 + 8 * math.cos(k), 40 + 8 * math.sin(k))], W[4]) for k in range(0, 6)]; return a.outlined(INK)
def vat(C):
    """A copper pan of dye on bricks"""
    a = Art(56, 38); a.rect(8, 24, 40, 14, CLAY[1]); [a.rect(x, 24, 1, 14, CLAY[0]) for x in range(16, 48, 9)]; a.rect(8, 30, 40, 1, CLAY[0]); a.poly([(0, 8), (55, 8), (46, 26), (9, 26)], CLAY[2]); a.poly([(0, 8), (18, 8), (20, 26), (9, 26)], CLAY[3]); a.oval(0, 2, 56, 13, CLAY[4]); a.oval(3, 4, 50, 9, C[1]); a.oval(8, 5, 30, 5, C[2]); a.rect(14, 6, 12, 1, C[3]); return a.outlined(INK)
def bobbins(): a = Art(48, 26); [(a.oval(x, y, 13, 10, INK), a.oval(x + 1, y + 1, 11, 8, C[2]), a.rect(x + 3, y + 2, 5, 2, C[3]), a.disc(x + 6, y + 5, 1, WOOD[1])) for x, y, C in ((0, 14, PINK), (12, 14, TEAL), (24, 14, SAFF), (35, 14, RED), (6, 6, LIME), (18, 6, VIOLET), (29, 6, PINK))]; return a
def porch(w=140):
    a = Art(w + 36, 130); x = 18; a.rect(x, 46, w, 84, WALL[2]); a.rect(x, 46, w, 12, WALL[0]); a.rect(x, 112, w, 18, PINK[0]); [a.rect(k, 112, 5, 18, WALL[3]) for k in range(x, x + w, 11)]; a.rect(x + 14, 70, 26, 42, INK); a.rect(x + 16, 72, 22, 40, WOOD[2]); a.rect(x + 26, 72, 1, 40, WOOD[0]); [a.rect(q, y, 7, 9, WOOD[1]) for q in (x + 18, x + 29) for y in (75, 88, 100)]; a.rect(x + w - 44, 72, 28, 22, INK); a.rect(x + w - 42, 74, 24, 18, SAFF[1]); [a.rect(q, 74, 2, 18, WOOD[2]) for q in range(x + w - 37, x + w - 18, 7)]
    for q in (x - 2, x + w // 2 - 4, x + w - 7): p = post(86); a.put(p, q, 44)
    roof(a, x + 24, x + w - 24, 10, 42, 38); return a.outlined(INK)

def near():
    a = Art(825, 275); base = 249; street(a, base - 6, ramp('6c4478 94608c b8849c'))
    for x, w in ((26, 146), (330, 130), (592, 146)): t = porch(w); a.put(t, x, base - 2 - t.h)
    line_(a, 208, 322, 44, ((8, 50, 158, PINK), (62, 46, 132, TEAL))); line_(a, 492, 592, 30, ((6, 44, 172, SAFF), (52, 42, 140, VIOLET))); line_(a, 760, 870, 52, ((8, 48, 150, LIME),)); line_(a, -65, 26, 52, ((62, 20, 128, RED),))
    for x, t in ((70, loom()), (216, vat(PINK)), (266, vat(TEAL)), (360, loom()), (500, vat(SAFF)), (548, bobbins()), (640, loom()), (180, bobbins()), (470, jar('big', CLAY)), (300, jar('tall', CLAY)), (736, vat(VIOLET)), (4, vat(RED))): a.put(t, x, base + 5 - t.h)
    return behind(a, 'a07898', .76, .19, .10)

def mid():
    a = Art(396, 156); K = (PINK, SAFF, TEAL, RED, VIOLET, LIME)
    for i, x in enumerate((-12, 86, 192, 296)): t = porch(74); a.put(t, x, 156 - 122, wrap=True)
    for i in range(11): t = silk(24, 70 + i * 17 % 34, K[i % 6], i); a.put(t, i * 36 + 4, 12 + i * 7 % 9, wrap=True)
    for i in range(396): a.dot(i, 12 + round(3 * abs(math.sin(i * math.pi / 99))), WOOD[1])
    return hazy(a, 'd8e0d8', .54, .43)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for x, y, w, s in ((30, 106, 150, 1), (250, 128, 110, 2), (430, 100, 150, 3), (150, 168, 90, 4)): a.put(cloud(w, s, CLOUD), x, y)
    C = ramp('8c98bc a8b0c8 c4c4d0 dcd8d8 f4ece0'); g = gopuram(70, 104, 8, C); a.put(g, 300, foot - 100); r = random.Random(2)
    for i in range(19): x = i * 32 - 6; h = 20 + i * 11 % 17; a.rect(x, foot - h, 30, h, C[3]); a.rect(x, foot - h, 10, h, C[4]); a.poly([(x - 4, foot - h), (x + 5, foot - h - 9), (x + 25, foot - h - 9), (x + 34, foot - h)], rgb('d08c98')); a.rect(x - 4, foot - h, 38, 2, rgb('b0748c')); a.rect(x + 13, foot - h + 7, 5, 6, C[1]); i % 3 == 0 and [a.rect(x + q, foot - h - 34, 7, 20, c) or a.rect(x + q, foot - h - 17, 7, 3, rgb('f0d890')) for q, c in ((4, rgb('f0a4b8')), (12, rgb('f4d088')), (20, rgb('90ccc8')))]
    a.rect(0, foot, 600, 105, C[0]); return a
