"""The palace: white pillars bound with gold, red floors, tiled roofs round a garden court."""
from draw_parts import *

R = random.Random(51)
IVORY = ramp('9470a0 d0a8b8 f4dcc8 fff4dc ffffff')
REDS = ramp('5c1448 98204c d03c4c f46c58 ffb48c')
LEAF = ramp('1c4c60 208064 44b450 9ce050 f0fc88')
SKY = ramp('2874d0 3c90dc 58ace4 7cc4e8 a4dcec ccf0ec ecfce8 fffcdc')
CLOUD = ramp('b0dcf0 dcf4f8 fcffff ffffff')
STYLE = dict(ink=INK, top=ramp('b06c74 dca088 f8dcb8 fff4dc ffffff'), body=[ramp('682044 983850 b45460'), ramp('501c44 78304c 90404c'), ramp('3c143c 641c4c 80284c'), ramp('240c30 38143c 501c44')], trim=GOLD, wood=ramp('781848 b42c50 e8485c f88068 ffd0a0'), cloths=(RED, SPICE[1]), mote=rgb('ff90b4'))

def round_pillar(h):
    """A polished pillar that swells a little, on a black foot, with gilded bands and a lotus on top"""
    a = Art(48, h); c = 24; D = ramp('241844 3c2c64 5c508c 9c94c4')
    for y in range(24, h - 18): w = 11 + round(2 * math.sin(math.pi * (y - 24) / (h - 42))); a.rect(c - w, y, 2 * w, 1, IVORY[2]); a.rect(c - w, y, round(w * .7), 1, IVORY[3]); a.rect(c - w + 3, y, 3, 1, IVORY[4]); a.rect(c + w - 6, y, 6, 1, IVORY[1])
    slab(a, c - 17, h - 8, 34, 8, D); a.oval(c - 15, h - 18, 30, 13, D[1]); a.oval(c - 15, h - 18, 22, 10, D[2]); a.rect(c - 9, h - 16, 6, 2, D[3])
    for y in (h - 26, h // 2 + 14, 46): a.rect(c - 13, y, 26, 7, GOLD[2]); a.rect(c - 13, y, 26, 1, GOLD[4]); a.rect(c - 13, y + 6, 26, 1, GOLD[0]); a.rect(c + 6, y + 1, 7, 5, GOLD[1]); [a.rect(q, y + 2, 2, 3, GOLD[4]) for q in range(c - 11, c + 5, 5)]
    for k in range(6): a.poly([(c - 15 + k * 6 - 3, 16), (c - 15 + k * 6 + 3, 16), (c - 13 + k * 5, 28)], GOLD[3 if k < 4 else 2]); a.line([(c - 15 + k * 6 - 3, 16), (c - 13 + k * 5, 28)], GOLD[1])
    a.rect(c - 18, 10, 36, 7, REDS[2]); a.rect(c - 18, 10, 36, 1, REDS[4]); a.rect(c - 18, 16, 36, 1, GOLD[3]); a.rect(0, 0, 48, 11, WOOD[2]); a.rect(0, 0, 48, 2, WOOD[4]); a.rect(0, 9, 48, 2, WOOD[1]); [a.disc(q, 5, 2, GOLD[3]) for q in (8, 24, 40)]; return a.outlined(INK)
def railing(a, x0, x1, y):
    a.rect(x0, y - 31, x1 - x0, 32, INK); a.rect(x0, y - 26, x1 - x0, 22, LEAF[1]); [a.rect(q, y - 26, 4, 3 + q * 7 % 9, LEAF[2]) for q in range(x0, x1, 5)]
    for q in range(x0 + 2, x1 - 6, 9): a.stamp(q, y - 26, ('.333.', '..32.', '.3332', '34332', '34332', '34332', '34321', '.3321', '..32.', '.3332', '.3332', '..32.', '..32.', '.3332', '33321', '33321', '.3221', '..32.', '.3332', '33332', '33321', '22211'), IVORY)
    a.rect(x0, y - 30, x1 - x0, 5, IVORY[3]); a.rect(x0, y - 30, x1 - x0, 1, IVORY[4]); a.rect(x0, y - 26, x1 - x0, 1, IVORY[0]); a.rect(x0, y - 5, x1 - x0, 5, IVORY[2]); a.rect(x0, y - 5, x1 - x0, 1, IVORY[4]); a.rect(x0, y - 1, x1 - x0, 1, IVORY[0])
def planter(seed, C=None):
    a = Art(46, 48); b = bush(44, 26, LEAF, seed); a.put(b, 0, 0); r = random.Random(seed); C = C or SPICE[4]
    for _ in range(9): a.stamp(r.randrange(5, 38), r.randrange(4, 20), ('.3.', '323', '.3.'), [C[1], C[1], GOLD[3], C[3]])
    p = turned((19, 20, 18, 18, 19, 20, 20, 20, 19, 18, 17, 15, 13, 11, 10, 12, 12), GOLD); a.put(p, 23 - p.w // 2, 29); [a.stamp(q, 35, ('.4.', '414', '.4.'), GOLD) for q in range(6, 38, 6)]; return a.outlined(INK)
def drape(w, h, C):
    """A swag of silk between two pillars"""
    a = Art(w, h + 8)
    for x in range(w): d = math.sin(math.pi * x / w); y = round(h * d * .75 + 4); k = (x * 9 // w); a.rect(x, 0, 1, y, C[2 if k % 2 else 1]); a.rect(x, 0, 1, round(y * .35), C[3] if k % 2 else C[2]); a.rect(x, y, 1, 2, GOLD[3]); a.rect(x, y + 2, 1, 2 if x % 3 else 0, GOLD[2])
    return a.outlined(INK)
def swing():
    """A brass-chained wooden swing, as in the halls of old houses"""
    a = Art(70, 150); [[a.rect(x, y, 1, 4, GOLD[3]) or a.rect(x + 1, y + 4, 1, 3, GOLD[2]) for y in range(0, 130, 7)] for x in (5, 62)]; a.rect(0, 130, 70, 6, WOOD[3]); a.rect(0, 130, 70, 1, WOOD[4]); a.rect(0, 135, 70, 2, WOOD[1]); a.rect(8, 125, 54, 5, REDS[2]); a.rect(8, 125, 54, 1, REDS[4]); a.oval(10, 114, 16, 12, SPICE[1][1]); a.oval(10, 114, 12, 9, SPICE[1][2]); return a.outlined(INK)

def near():
    a = Art(825, 275); base = 249; lot = (0, 165, 330, 495, 660)
    railing(a, 0, 825, base - 6); y = base - 6
    for i, (h, w) in enumerate(((5, 17), (7, 21), (9, 26), (12, 32))):      # a floor of red and ivory squares
        [a.rect(q, y, w, h, IVORY[2 if (q // w + i) % 2 else 1] if (q // w + i) % 2 else REDS[1]) for q in range(0, 825, w)]; a.rect(0, y, 825, 1, IVORY[1]); y += h
    a.rect(0, 0, 825, 12, REDS[2]); a.rect(0, 0, 825, 2, GOLD[3]); a.rect(0, 10, 825, 3, GOLD[2]); a.rect(0, 13, 825, 1, INK); [a.stamp(q, 4, ('..3..', '.343.', '..3..'), GOLD) for q in range(3, 825, 14)]
    for i, x in enumerate(lot): d = drape(120, 62, (REDS, ramp('1c4470 1c7c90 2cb8ac 88ecc8'))[i % 2]); a.put(d, x + 45, 13, wrap=True); a.put(lamp(), x + 97, 66 + i % 2 * 0)
    for x in (100 + 165,): [a.rect(q, 60, 1, 60, GOLD[2]) for q in ()]
    s = swing(); a.put(s, 378, base - 164)
    for x in lot: p = round_pillar(base); a.put(p, x, 0, wrap=True)
    for i, (x, t) in enumerate(((60, planter(1)), (118, planter(2, SPICE[1])), (226, standing_lamp(62)), (270, jar('big', GOLD)), (292, jar('tall', GOLD)), (560, planter(3)), (612, planter(4, SPICE[1])), (728, standing_lamp(62)), (764, planter(5, RED)))): a.put(t, x, base + 2 - t.h)
    return behind(a, '8470a4', .75, .18, .14)

def mid():
    a = Art(396, 156); w = 396                                             # the wing across the court: two storeys, deep roofs, wooden pillars
    a.rect(0, 40, w, 116, IVORY[2])
    for top, f in ((52, 0), (110, 1)):
        a.rect(0, top, w, 44, DEEP[3]); a.rect(0, top, w, 8, DEEP[2]); a.rect(0, top + 26, w, 1, WOOD[1])
        for x in range(0, w, 22): (x // 22 % 3 == 1) and (a.rect(x + 7, top + 10, 14, 34, IVORY[2]), a.rect(x + 9, top + 14, 10, 14, SPICE[1][1] if f == 0 else WOOD[1]), a.rect(x + 13, top + 14, 1, 14, WOOD[2])); a.rect(x, top, 6, 44, WOOD[3]); a.rect(x, top, 2, 44, WOOD[4]); a.rect(x + 5, top, 1, 44, WOOD[1]); a.rect(x - 2, top, 10, 4, WOOD[2])
        a.rect(0, top + 32, w, 3, WOOD[3]); a.rect(0, top + 32, w, 1, WOOD[4]); [a.rect(x, top + 35, 2, 9, WOOD[2]) for x in range(0, w, 5)]
    a.rect(0, 150, w, 6, IVORY[1]); a.rect(0, 150, w, 1, IVORY[4])
    t = Art(w + 60, 156); tiles(t, 0, w + 60, 92, 108, 0); tiles(t, 0, w + 60, 24, 52, 0); t.rect(0, 108, w + 60, 2, WOOD[1]); t.rect(0, 52, w + 60, 2, WOOD[1]); t.rect(0, 21, w + 60, 4, ROOF[3]); t.rect(0, 21, w + 60, 1, ROOF[4]); a.put(t, 0, 0)
    for x in (60, 192, 324):
        g = Art(96, 60); roof(g, 26, 70, 18, 46, 16); a.rect(x - 24, 44, 48, 8, IVORY[2]); a.put(g, x - 48, 4, wrap=True)
    for x, h in ((126, 110), (258, 104), (390, 112)): p = palm(h, 6, LEAF, WOOD); a.put(p, x - 35, 156 - p.h, wrap=True)
    for i in range(12): b = bush(34, 16, LEAF, i, None); a.put(b, i * 33, 141, wrap=True)
    return hazy(a, 'a4bcdc', .64, .34)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for x, y, w, s in ((20, 96, 160, 1), (230, 118, 110, 2), (390, 92, 160, 3), (140, 166, 90, 4), (500, 160, 110, 6), (330, 176, 80, 7)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 232, 40, ramp('88c4d8 a0d4dc bce4e0'), 6, foot); F = ramp('8c98b8 b0b4c4 d8d0cc f0e8d8 fffcec')
    for x, h in ((60, 110), (270, 130), (470, 116)): g = gopuram(round(h * .62), h, 7, F); a.put(g, x, foot - h)
    G = ramp('3c8c8c 58a88c 80c494 acdca0')
    for i in range(8): p = palm(34 + i * 11 % 24, (-5, 5)[i % 2], G, G); a.put(p, i * 74 - 10, foot - p.h)
    for i in range(20): t = mass(crown(46, 24, i), 46, 24, G, i, .03); a.put(t, i * 31 - 14, foot - 20 + (i * 5) % 7)
    a.rect(0, foot, 600, 105, G[0]); return a
