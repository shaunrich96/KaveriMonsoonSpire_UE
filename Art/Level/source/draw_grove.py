"""The coconut grove by the backwaters, in the gold of the late afternoon. The water has drawn back and left mud."""
from draw_blocks import coconuts
from draw_lore import cracked
from draw_parts import *

R = random.Random(21)
LEAF = ramp('24485c 2c7c58 58b048 a4dc48 ecf878')
TRUNK = ramp('4c2c50 845060 b87c60 e4b078 fce0a0')
STRAW = ramp('6c3c50 a86848 dca048 f8d068 fff4a8')
MUD = ramp('6c3050 a84c4c d8785c f4a878 ffd8a4')
WATER = ramp('2c6c94 389ca8 6cc8b0 b8e8b0 fcf8c8')
SKY = ramp('58b8c8 7cc8c4 a4d8bc c8e4b4 e8ecac fcec a4'.replace('ec a4', 'eca4') + ' ffdc90 ffc880')
CLOUD = ramp('e8dca4 fcf0b8 fffad8 ffffff')
STYLE = dict(ink=INK, kind='earth', grass=ramp('2c6850 3c9048 70b448 acd05c dcec98'), top=STRAW, body=[ramp('8c4c50 b47858 cc9870'), ramp('6c3c54 945c58 ac7458'), ramp('4c2c50 74485c 905c5c'), ramp('301c44 4c2c50 603c54')], trim=ramp('6c3c50 a86848 dca048 f8d068 fff4a8'), wood=TRUNK, cloths=(STRAW, [STRAW[0], STRAW[1], STRAW[1], STRAW[2]]), spike=ramp('74883c a8b448 dcdc6c fcf8a8 ffffe0'), crusher=coconuts, mote=rgb('fff8b0'))

def hut(w):
    """Mud walls, a verandah on round posts, and a deep roof of palm thatch"""
    H = 118; a = Art(w + 40, H); x0 = 20; foot = H; wall = foot - 58; c = x0 + w // 2
    a.rect(x0 - 4, foot - 9, w + 8, 9, MUD[1]); a.rect(x0 - 4, foot - 9, w + 8, 2, MUD[3]); a.rect(x0 + 5, wall, w - 10, 49, MUD[2]); a.rect(x0 + 5, wall, w - 10, 14, MUD[0]); a.rect(x0 + 5, foot - 22, w - 10, 13, RED[1]); a.rect(x0 + 5, foot - 22, w - 10, 1, CLOTH[2])
    for k in range(x0 + 10, x0 + w - 10, 8): a.stamp(k, foot - 18, ('.2.', '222', '.2.'), CLOTH)
    a.rect(c + 8, foot - 44, 24, 35, INK); a.rect(c + 10, foot - 42, 20, 33, WOOD[2]); a.rect(c + 20, foot - 42, 1, 33, WOOD[0]); [a.rect(q, y, 6, 8, WOOD[1]) for q in (c + 12, c + 23) for y in (foot - 39, foot - 28, foot - 17)]
    a.rect(c - 42, foot - 44, 24, 18, INK); a.rect(c - 40, foot - 42, 20, 14, SPICE[1][1]); [a.rect(q, foot - 42, 2, 14, WOOD[2]) for q in (c - 35, c - 29, c - 23)]
    for x in (x0, x0 + w // 3, x0 + w * 2 // 3, x0 + w - 5): a.rect(x, wall - 4, 6, 53, TRUNK[2]); a.rect(x, wall - 4, 2, 53, TRUNK[4]); a.rect(x + 4, wall - 4, 2, 53, TRUNK[1]); a.rect(x - 1, foot - 13, 8, 4, TRUNK[3]); [a.rect(x, y, 6, 1, TRUNK[1]) for y in range(wall, foot - 14, 9)]
    top = 6; r = random.Random(w)                                          # the thatch: courses of straw, each with a ragged edge
    for k in range(6):
        y0 = top + k * 9; t0, t1 = k / 6, (k + 1) / 6; L0, L1 = x0 + 22 * (1 - t0) - 18 * t0, x0 + 22 * (1 - t1) - 18 * t1; W = x0 * 2 + w
        a.poly([(L0, y0), (W - L0, y0), (W - L1, y0 + 9), (L1, y0 + 9)], STRAW[2])
        for x in range(round(L1), round(W - L1), 2): n = r.randrange(1, 5); a.rect(x, y0 + 8, 2, n + 1, STRAW[(2, 3, 2, 1)[x // 2 % 4]]); a.rect(x, y0 + 2 + n, 1, 5, STRAW[1 if x % 3 else 3]); a.dot(x, y0 + 9 + n, STRAW[0])
        a.rect(round(L0) + 2, y0 + 1, round(W - 2 * L0) - 4, 1, STRAW[3 if k else 4])
    a.rect(x0 + 18, top - 4, w - 36, 7, STRAW[1]); a.rect(x0 + 18, top - 4, w - 36, 2, STRAW[4]); [a.rect(x, top - 4, 2, 7, WOOD[2]) for x in range(x0 + 24, x0 + w - 22, 14)]; return a.outlined(INK)
def nuts():
    a = Art(44, 26)
    for x, y in ((7, 20), (19, 20), (31, 20), (13, 11), (25, 11), (37, 20), (19, 4)): C = SPICE[3] if x % 4 == 3 else LEAF; a.disc(x, y, 6, INK); a.disc(x, y, 5, C[1]); a.disc(x - 1, y - 1, 3, C[2]); a.dot(x - 2, y - 3, C[3]); a.dot(x - 3, y - 2, C[3])
    return a
def net():
    """The big fishing net that hangs from poles over the water"""
    a = Art(90, 92); [a.line([(45, 90), (x, 8)], WOOD[2 + (x > 40)], 2) for x in (4, 30, 60, 86)]
    for k in range(1, 6): t = k / 6; a.line([(45 - 41 * t, 90 - 82 * t), (45, 90 - 60 * t), (45 + 41 * t, 90 - 82 * t)], CLOTH[1])
    for k in range(9): t = k / 8; a.line([(4 + 82 * t, 8 + 20 * math.sin(math.pi * t)), (45, 88)], CLOTH[1])
    [a.dot(4 + 82 * t / 40, 8 + 20 * math.sin(math.pi * t / 40), CLOTH[2]) for t in range(41)]; return a
def boat(w=110):
    """A long wooden boat with a raised prow and a woven roof"""
    a = Art(w, 44); a.poly([(0, 14), (6, 26), (w - 8, 26), (w - 1, 10), (w - 5, 32), (w - 16, 41), (14, 41), (3, 30)], WOOD[1]); a.poly([(0, 14), (6, 26), (w - 8, 26), (w - 1, 10), (w - 3, 24), (w - 10, 31), (8, 31), (2, 26)], WOOD[2]); a.line([(0, 14), (6, 26), (w - 8, 26), (w - 1, 10)], WOOD[4]); a.oval(26, 4, 58, 44, STRAW[1]); g = np.array(a.im); y, x = np.mgrid[:44, :w]; g[(y > 25) & (y < 26)] = 0; a._set(g)
    a.poly([(28, 26), (32, 10), (44, 4), (66, 4), (78, 10), (82, 26)], STRAW[2]); [a.rect(q, 7 + abs(q - 55) // 6, 2, 18 - abs(q - 55) // 6, STRAW[3 if q < 55 else 1]) for q in range(34, 80, 6)]; a.rect(28, 25, 54, 2, WOOD[0]); a.rect(8, 28, w - 18, 10, WOOD[1]); a.rect(8, 28, w - 18, 2, WOOD[3]); return a.outlined(INK)
def hibiscus(seed):
    a = bush(48, 30, LEAF, seed); r = random.Random(seed)
    for _ in range(7): x, y = r.randrange(6, 40), r.randrange(8, 24); a.stamp(x, y, ('.33.', '3223', '3412', '.21.'), [*RED[:3], RED[3], GOLD[3]])
    return a

def near():
    a = Art(825, 275); base = 249; a.rect(0, base - 8, 825, 40, LEAF[2]); a.rect(0, base - 8, 825, 1, LEAF[4]); [a.rect(R.randrange(0, 815), R.randrange(base - 5, 272), R.randrange(4, 12), 1, LEAF[R.choice((1, 3))]) for _ in range(170)]
    for x, h, l in ((-34, 138, 16), (142, 122, -14), (300, 215, 18), (384, 130, -12), (548, 200, -16), (700, 128, 14)): p = bigpalm(h, l, LEAF, TRUNK); a.put(p, x, base + 2 - p.h, wrap=True)
    for x, t in ((62, hut(108)), (590, hut(124)), (412, net())): a.put(t, x, base + 1 - t.h)
    for x, t in ((14, hibiscus(1)), (206, nuts()), (258, hibiscus(2)), (296, jar('big', CLAY)), (340, banana(44)), (500, hibiscus(3)), (548, nuts()), (764, hibiscus(5)), (736, jar('big', CLAY)), (246, fern(LEAF, 40, 22)), (478, fern(LEAF, 40, 20)), (190, jar('round', CLAY))): a.put(t, x, base + 5 - t.h, wrap=True)
    for i in range(16): t = tuft(LEAF, 5, 9, i); a.put(t, i * 52 + i * 13 % 21, base + 7 - t.h, wrap=True)
    return behind(a, '806c70', .72, .20, .16)

def mid():
    a = Art(396, 156); cracked(a, 0, 114, 396, ramp('7c5a50 b08860 d4b078 ecd49c'), 2); [a.oval(x, 122, w, 7, WATER[1]) or a.oval(x + 2, 123, w - 5, 4, WATER[3]) for x, w in ((70, 60), (300, 44))]
    for i in range(14): t = bush(44, 24, LEAF, i, None); a.put(t, i * 29 - 8, 112 - 18 + i * 5 % 7, wrap=True)
    for i, (h, l) in enumerate(((116, 9), (96, -8), (124, 7), (104, -10), (112, 8), (94, -7))): p = bigpalm(h, l, LEAF, TRUNK, None, 36); a.put(p, i * 66 - 30, 122 - p.h, wrap=True)
    b = boat(); a.put(b, 120, 134 - b.h); h = hut(104); a.put(h, 262, 116 - h.h, wrap=True)
    a.rect(0, 140, 396, 16, LEAF[1]); a.rect(0, 139, 396, 1, LEAF[3])
    for i in range(16): t = tuft(LEAF, 6, 12, i, None); a.put(t, i * 25, 132)
    return hazy(a, 'd0bc94', .50, .44)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245; a.disc(350, 196, 40, rgb('ffecac')); a.disc(350, 196, 32, rgb('fffce0'))
    for x, y, w, s in ((50, 104, 140, 1), (240, 128, 90, 2), (430, 112, 140, 3), (140, 170, 80, 4), (520, 176, 90, 6)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 228, 46, ramp('e0c890 ecd498 f8e4ac'), 3, foot); ridge(a, 236, 26, ramp('b4bc80 c4cc88 dcdc9c'), 6, foot)
    a.rect(0, 232, 600, 13, WATER[3]); [a.rect(R.randrange(0, 590), R.randrange(233, 244), R.randrange(6, 18), 1, WATER[4]) for _ in range(60)]
    G = ramp('6c9c68 88b068 a8c870 ccdc88')
    for i in range(17): p = palm(24 + i * 7 % 22, (-5, 5)[i % 2], G, ramp('8c8460 a49868 c4b47c')); a.put(p, i * 36 - 20, 238 - p.h)
    for i in range(20): t = mass(crown(40, 16, i), 40, 16, G, i, .03); a.put(t, i * 31 - 14, 226 + (i * 5) % 5)
    a.rect(0, foot, 600, 105, WATER[1]); return a
