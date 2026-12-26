"""A garden of jasmine at night: white flowers on trellises, a round moon, ponds and small lamps."""
from draw_parts import *

R = random.Random(86)
LEAF = ramp('142c5c 1c4c70 2c787c 54ac84 a0dc98')
STONE = ramp('241c58 443c80 6c68a4 a09cc8 dcd8f0')
WHITE = ramp('8c88c8 c8c4ec f4f0ff ffffff')
SKY = ramp('141450 1c1c64 282878 38388c 4c489c 685cac 8c78bc b098c8')
CLOUD = ramp('343484 484898 645cac 8878bc')
WATER = ramp('141c5c 20347c 3c5ca0 8ca0d4 f0f0ff')
STYLE = dict(ink=rgb('140c38'), kind='brick', grass=ramp('143c64 1c6474 38947c 80cc8c d8fcb4'), top=LEAF, body=[ramp('30306c 484c88 6468a0'), ramp('242458 38386c 4c4c84'), ramp('181848 28285c 3c3870'), ramp('0c0c34 181848 282858')], trim=ramp('4c2c7c 8450ac c484d8 f4bcec fff0fc'), wood=ramp('241c4c 443068 74508c b080b0 ecc4d4'), cloths=(WHITE, [WHITE[0], WHITE[0], WHITE[1], WHITE[2]]), mote=rgb('fff4c0'))
I = STYLE['ink']

def blossom(a, x, y): a.stamp(x - 2, y - 2, ('..3..', '.232.', '33433', '.232.', '.1.3.'), [WHITE[0], WHITE[0], WHITE[1], WHITE[3], SPICE[1][3]])
def flowering(w, h, seed, n=9, ink=I):
    a = bush(w, h, LEAF[:4], seed, ink); r = random.Random(seed); m = a.mask(); k = 0
    for _ in range(300):
        x, y = r.randrange(4, w - 4), r.randrange(4, h - 3)
        if m[y, x] and k < n: blossom(a, x, y); k += 1
    return a
def pergola(w, h):
    """Stone posts and beams, thick with climbing jasmine"""
    a = Art(w + 20, h); W = STYLE['wood']
    for x in range(12, w + 1, (w - 10) // 2): slab(a, x, 20, 9, h - 20, STONE); slab(a, x - 3, h - 9, 15, 9, STONE); slab(a, x - 3, 24, 15, 5, STONE)
    slab(a, 2, 14, w + 16, 7, W); [slab(a, x, 9, 5, 6, W) for x in range(4, w + 14, 14)]; a = a.outlined(I); r = random.Random(w)
    for x in range(-4, w, 26): t = flowering(44, 26, x + w, 7); a.put(t, x, 0)
    for _ in range(w // 9): x = r.randrange(6, w + 12); n = r.randrange(12, 42); vine(a, x, 22, n, LEAF); [blossom(a, x + r.choice((-1, 1)), 22 + q) for q in range(6, n + 1, 11)]
    return a
def moonlamp(h=58):
    """A stone lamp post with a small brass house for the flame"""
    a = Art(26, h); slab(a, 4, h - 7, 18, 7, STONE); slab(a, 10, 22, 6, h - 29, STONE); slab(a, 5, 20, 16, 4, STONE); a.rect(6, 8, 14, 12, GOLD[1]); a.rect(8, 9, 10, 10, SPICE[1][2]); a.rect(11, 11, 4, 8, SPICE[1][3]); a.poly([(3, 8), (22, 8), (17, 3), (8, 3)], GOLD[2]); a.rect(4, 7, 18, 1, GOLD[3]); a.stamp(11, 0, ('.3.', '232'), GOLD); return a.outlined(I)
def well():
    a = Art(74, 78); W = STYLE['wood']; slab(a, 8, 14, 6, 46, W); slab(a, 60, 14, 6, 46, W); slab(a, 4, 10, 66, 6, W); a.rect(36, 16, 1, 24, STONE[3]); a.put(jar('round', CLAY), 28, 36); a.oval(2, 46, 70, 12, STONE[4]); a.oval(8, 48, 58, 8, DEEP[0]); a.rect(2, 52, 70, 26, STONE[2]); [a.rect(x, y, 13, 1, STONE[1]) for y in (60, 68) for x in range(3, 66, 16)]; a.rect(2, 53, 24, 25, STONE[2]); a.rect(2, 58, 70, 1, STONE[4]); a.rect(56, 53, 16, 25, STONE[1]); return a.outlined(I)

def near():
    a = Art(825, 275); base = 249; a.rect(0, base - 34, 825, 60, LEAF[0]); water(a, base - 34, 24, WATER[:4], 5); [a.rect(424 + R.randrange(-22, 24), base - 33 + k, R.randrange(8, 24), 1, WATER[4]) for k in range(0, 23, 2)]
    for i in range(20): x = i * 42 + i * 11 % 17; pad(a, x, base - 28 + i * 7 % 14, 17, LEAF[1:]); i % 2 and lotus(a, x + 8, base - 27 + i * 7 % 14, WHITE)
    a.rect(0, base - 12, 825, 40, LEAF[1]); a.rect(0, base - 12, 825, 1, LEAF[3]); [a.rect(R.randrange(0, 815), R.randrange(base - 9, 272), R.randrange(4, 11), 1, LEAF[R.choice((0, 2))]) for _ in range(150)]
    for x, t in ((20, pergola(150, 170)), (300, pergola(118, 152)), (560, pergola(176, 178)), (212, tree(96, 190, LEAF[:4], STYLE['wood'], 4, I)), (450, tree(104, 214, LEAF[:4], STYLE['wood'], 7, I)), (748, tree(96, 200, LEAF[:4], STYLE['wood'], 9, I))): a.put(t, x, base - 4 - t.h, wrap=True)
    for x, t in ((0, flowering(54, 30, 1)), (186, moonlamp()), (92, well()), (250, flowering(60, 34, 2, 12)), (436, moonlamp()), (350, flowering(48, 26, 3)), (500, flowering(62, 34, 4, 12)), (620, well()), (740, moonlamp()), (706, flowering(46, 24, 5)), (560, jar('big', CLAY)), (776, flowering(52, 28, 6))): a.put(t, x, base + 5 - t.h, wrap=True)
    return behind(a, '34387c', .79, .17, .05)

def mid():
    a = Art(396, 156)
    for i, (x, w, h) in enumerate(((-24, 90, 130), (60, 80, 110), (126, 96, 140), (214, 78, 104), (278, 92, 134))): t = tree(w, h, LEAF[:4], STYLE['wood'], i + 20, None); a.put(t, x, 150 - h, wrap=True)
    for i in range(12): t = flowering(50, 28, i + 40, 6, None); a.put(t, i * 33, 130, wrap=True)
    for x in (52, 184, 330): t = moonlamp(46); a.put(t, x, 98)
    return hazy(a, '4c4c98', .54, .42)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    [a.dot(R.randrange(0, 600), R.randrange(60, 190), WHITE[R.choice((1, 2, 3))]) for _ in range(90)]; [a.stamp(R.randrange(4, 590), R.randrange(70, 170), ('.2.', '232', '.2.'), WHITE) for _ in range(11)]
    for r, c in ((52, '4c489c'), (43, '7068b4'), (34, 'f4ecd8')): a.disc(300, 142, r, rgb(c))
    a.disc(297, 139, 30, rgb('fffcf0')); [a.disc(x, y, k, rgb('e4dce0')) for x, y, k in ((288, 132, 6), (307, 148, 8), (296, 154, 3), (312, 126, 3))]
    for x, y, w, s in ((20, 120, 140, 1), (400, 110, 160, 2), (180, 168, 100, 3), (330, 176, 110, 4), (520, 168, 90, 6)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 230, 40, ramp('484898 5450a4 7068b4'), 8, foot); G = ramp('28346c 34487c 446490 5c84a0')
    for x in (90, 470): g = gopuram(58, 80, 6, ramp('28285c 343870 444c88 5c64a0 8088b8')); a.put(g, x, 238 - g.h)
    for i in range(26): t = mass(crown(46, 28, i), 46, 28, G, i, .04); a.put(t, i * 24 - 16, 220 + i * 5 % 9)
    a.rect(0, foot, 600, 105, G[0]); return a
