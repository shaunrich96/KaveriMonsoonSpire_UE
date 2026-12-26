"""The old pearl harbour: stitched wooden ships, cargo and cranes, by a bright sea."""
from draw_parts import *

R = random.Random(72)
SEA = ramp('14508c 1c7cb0 30b0c4 7cdccc e4fcec')
SAIL = ramp('a4586c d88c70 f8c888 fff0c0 ffffec')
HULL = ramp('3c1c44 68304c 9c4c48 cc7c4c f0b468')
QUAY = ramp('5c4870 887090 b89ca4 e0ccb8 fcf0d8')
SKY = ramp('1c88d0 38a0dc 5cb8e4 84d0ec acE4f0'.lower() + ' ccf0f0 e8fcf0 fffce4')
CLOUD = ramp('b0e4f4 dcf8fc ffffff ffffff')
STYLE = dict(ink=INK, top=ramp('8c6c60 b89070 e4c088 fce8b0 fffce0'), body=[ramp('4c4470 706890 9088ac'), ramp('3c3460 58507c 746c94'), ramp('28244c 403864 544c78'), ramp('18183c 28244c 383460')], trim=ramp('5c3058 a05848 dc9448 f8d070 fff8c0'), wood=HULL, cloths=(SAIL, TEAL), mote=rgb('ffffff'))

def ship(w=230, h=208, sail=RED):
    """A stitched trading ship: a high curved stern, two raked masts and square sails with a stripe"""
    a = Art(w + 10, h); y = h - 52; P = [(4, y - 22), (22, y + 4), (w - 40, y + 4), (w - 4, y - 34), (w - 12, y + 18), (w - 40, h - 1), (36, h - 1), (12, y + 22)]
    for x, m, sw in ((w * .34, 8, 76), (w * .64, 26, 60)):
        a.rect(round(x), m, 4, y - m + 6, WOOD[2]); a.rect(round(x), m, 1, y - m + 6, WOOD[4]); sh = y - m - 44; a.poly([(x - sw * .48, m + 10), (x + sw * .52, m + 6), (x + sw * .60, m + 10 + sh), (x - sw * .38, m + 12 + sh)], SAIL[3]); a.poly([(x + sw * .2, m + 7), (x + sw * .52, m + 6), (x + sw * .60, m + 10 + sh), (x + sw * .32, m + 11 + sh)], SAIL[2])
        for t in (.22, .68): z = m + 10 + sh * t; a.poly([(x - sw * (.48 - .10 * t), z), (x + sw * (.52 + .08 * t), z - 3), (x + sw * (.53 + .08 * t), z + 5), (x - sw * (.47 - .10 * t), z + 8)], sail[2])
        a.disc(x + 2, m + 10 + sh * .48, 8, sail[2]); a.disc(x + 2, m + 10 + sh * .48, 5, SAIL[4]); a.disc(x + 2, m + 10 + sh * .48, 2, sail[1]); a.line([(x - sw * .5, m + 9), (x + sw * .54, m + 5)], WOOD[3], 3); a.line([(x + 2, m), (w - 8, y - 32)], WOOD[1]); a.line([(x + 2, m), (8, y - 20)], WOOD[1]); a.poly([(x + 2, m - 8), (x + 22, m - 4), (x + 2, m)], GOLD[3])
    a.poly(P, HULL[2]); a.poly([(4, y - 22), (22, y + 4), (w - 40, y + 4), (w - 4, y - 34), (w - 6, y - 22), (w - 36, y + 12), (18, y + 12)], HULL[3]); a.line(P[:4], HULL[4], 2)
    for k, c in ((20, 1), (29, 1), (38, 0)): a.line([(12, y + k - 6), (30, y + k), (w - 36, y + k), (w - 14, y + k - 14)], HULL[c])
    for x in range(34, w - 40, 13): a.rect(x, y + 15, 2, 3, HULL[4]); a.rect(x + 6, y + 24, 2, 3, HULL[4])
    a.disc(w - 26, y + 6, 6, CLOTH[3]); a.disc(w - 25, y + 6, 3, INK); a.poly([(26, y + 2), (26, y - 16), (62, y - 16), (62, y + 2)], HULL[1]); tiles(a, 28, 60, y - 25, y - 15, 5, ROOF); return a.outlined(INK)
def crane():
    a = Art(110, 190); a.rect(30, 20, 9, 170, WOOD[2]); a.rect(30, 20, 3, 170, WOOD[4]); a.line([(34, 60), (100, 14)], WOOD[1], 7); a.line([(34, 58), (100, 12)], WOOD[3], 4); a.line([(34, 110), (72, 34)], WOOD[2], 4); a.line([(34, 22), (98, 14)], CLOTH[1]); a.rect(97, 16, 1, 62, CLOTH[1]); a.put(sack_net(), 82, 76); a.disc(34, 120, 14, INK); a.disc(34, 120, 12, WOOD[3]); a.disc(34, 120, 8, WOOD[1]); [a.line([(34 + 12 * math.cos(k * math.pi / 3), 120 + 12 * math.sin(k * math.pi / 3)), (34 - 12 * math.cos(k * math.pi / 3), 120 - 12 * math.sin(k * math.pi / 3))], WOOD[4]) for k in range(3)]; a.poly([(14, 190), (26, 170), (44, 170), (56, 190)], WOOD[1]); return a.outlined(INK)
def sack_net(): a = Art(30, 32); a.line([(15, 0), (4, 12)], CLOTH[1]); a.line([(15, 0), (26, 12)], CLOTH[1]); a.oval(2, 9, 26, 22, SAND[2]); a.oval(3, 9, 19, 16, SAND[3]); [a.line([(q, 11), (q + 8, 29)], WOOD[2]) for q in (5, 12, 19)]; [a.line([(q + 8, 11), (q, 29)], WOOD[2]) for q in (3, 10, 17)]; return a
def crate(w, h, C=WOOD): a = Art(w, h); a.rect(0, 0, w, h, C[2]); [a.rect(0, y, w, 1, C[1]) for y in range(6, h, 7)]; a.rect(0, 0, w, 3, C[4]); [a.rect(x, 0, 4, h, C[3]) for x in (0, w - 4)]; a.rect(w - 1, 0, 1, h, C[1]); a.line([(4, h - 2), (w - 5, 4)], C[3], 2); return a.outlined(INK)
def pearls():
    a = Art(46, 26); a.poly([(2, 12), (44, 12), (38, 25), (8, 25)], WOOD[3]); [a.line([(q, 13), (q + 2, 25)], WOOD[1]) for q in range(8, 40, 6)]
    for x, y in ((9, 10), (17, 8), (25, 7), (33, 9), (38, 11), (13, 12), (21, 12), (29, 12)): a.disc(x, y, 4, ramp('a488b8 ')[0]); a.disc(x, y, 3, CLOTH[2]); a.dot(x - 1, y - 2, CLOTH[3]); a.dot(x - 2, y - 1, CLOTH[3])
    return a.outlined(INK)
def light_tower(h=196):
    """A stone tower with a fire in a bowl for the ships"""
    a = Art(64, h); c = 32; a.poly([(c - 16, 44), (c + 16, 44), (c + 23, h), (c - 23, h)], QUAY[2]); a.poly([(c - 16, 44), (c - 6, 44), (c - 9, h), (c - 23, h)], QUAY[3]); a.poly([(c + 8, 44), (c + 16, 44), (c + 23, h), (c + 12, h)], QUAY[1])
    for y in range(62, h, 26): a.rect(c - 24, y, 48, 5, QUAY[3]); a.rect(c - 24, y, 48, 1, QUAY[4]); a.rect(c - 24, y + 5, 48, 1, QUAY[0]); a.rect(c - 3, y + 9, 7, 10, DEEP[1]); a.rect(c - 2, y + 11, 5, 7, SPICE[1][1])
    a.rect(c - 22, 38, 44, 7, QUAY[3]); a.rect(c - 22, 38, 44, 1, QUAY[4]); a.poly([(c - 15, 26), (c + 15, 26), (c + 8, 38), (c - 8, 38)], GOLD[2]); a.rect(c - 15, 25, 30, 2, GOLD[4]); a.poly([(c - 12, 26), (c - 9, 12), (c - 4, 18), (c + 1, 2), (c + 5, 16), (c + 9, 9), (c + 12, 26)], SPICE[0][2]); a.poly([(c - 7, 26), (c - 4, 18), (c + 1, 9), (c + 6, 26)], SPICE[1][2]); g = np.array(a.im); a._set(g); return a.outlined(INK)

def near():
    a = Art(825, 275); base = 249; water(a, base - 34, 34, SEA, 4); street(a, base - 6, [QUAY[0], QUAY[1], QUAY[2]])
    for x, t in ((54, ship()), (440, ship(214, 188, BLUE))): a.put(t, x, base + 2 - t.h)
    street(a, base - 6, [QUAY[0], QUAY[1], QUAY[2]])
    for x, t in ((312, light_tower()), (690, crane()), (-40, crane())): a.put(t, x, base + 1 - t.h, wrap=True)
    for x in range(12, 825, 103): a.rect(x, base - 18, 9, 16, INK); a.rect(x + 1, base - 17, 7, 14, WOOD[2]); a.rect(x + 1, base - 17, 7, 3, WOOD[4]); a.rect(x + 1, base - 9, 7, 3, CLOTH[1])
    for x, t in ((30, crate(34, 28)), (66, jar('big', CLAY)), (88, jar('big', CLAY)), (76, jar('tall', CLAY)), (280, crate(28, 22)), (376, crate(38, 30)), (384, crate(26, 58)), (418, pearls()), (640, crate(36, 30)), (676, jar('big', TEAL)), (792, crate(30, 24)), (254, pearls()), (604, jar('big', CLAY)), (586, jar('round', CLAY))): a.put(t, x, base + 2 - t.h)
    return behind(a, '6478a0', .77, .17, .12)

def mid():
    a = Art(396, 156); water(a, 104, 52, SEA, 3)
    for x, k in ((-10, 1), (120, .8), (262, .92)): t = ship(170, 134, (RED, TEAL, VIOLET)[round(k * 10) % 3]); a.put(t, x, 128 - t.h + round(k * 6), wrap=True)
    a.rect(0, 140, 396, 16, QUAY[2]); a.rect(0, 140, 396, 2, QUAY[4]); [a.rect(x, 142, 1, 14, QUAY[1]) for x in range(0, 396, 18)]
    return hazy(a, '94d0e0', .60, .38)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for x, y, w, s in ((20, 90, 160, 1), (250, 112, 120, 2), (430, 100, 140, 3), (130, 160, 90, 4), (500, 168, 100, 6)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 236, 34, ramp('7cc0dc 94d0e0 b8e4e8'), 9, foot); a.rect(0, 226, 600, 124, SEA[2]); a.rect(0, 226, 600, 1, SEA[4])
    for _ in range(120): y = R.randrange(228, 262); a.rect(R.randrange(0, 585), y, 4 + (y - 226) // 3, 1, SEA[R.choice((1, 3, 4))])
    F = ramp('6c98b4 90b4c0 b8d0cc dce8dc f8fcec'); a.rect(60, 222, 150, 8, F[1]); g = gopuram(50, 86, 7, F); a.put(g, 96, 224 - 86); g = gopuram(28, 44, 4, F); a.put(g, 160, 224 - 44)
    for x, y, k in ((300, 230, 14), (380, 236, 20), (520, 232, 16)): a.poly([(x - k, y), (x + k, y - 2), (x + k * .7, y + k * .3), (x - k * .7, y + k * .3)], HULL[2]); a.poly([(x - 1, y - 2), (x - 1, y - k * 1.8), (x + k * .9, y - 4)], SAIL[4]); a.poly([(x - 3, y - 2), (x - 3, y - k * 1.5), (x - k * .8, y - 3)], SAIL[3])
    return a
