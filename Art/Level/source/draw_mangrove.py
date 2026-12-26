"""Mangroves at low tide: arches of roots, dark green water, a boat between the trunks."""
from draw_parts import *

R = random.Random(73)
LEAF = ramp('0c3c50 14605c 2c8c54 64b844 b4e058')
ROOT = ramp('301840 5c3450 8c5458 bc8468 e8bc8c')
WATER = ramp('0c3c54 145c6c 248474 5cb884 b8ecac')
SKY = ramp('348c98 4ca49c 6cbca0 90cca4 b4dcac d0ecb8 e8f8c8 f8fcd8')
STYLE = dict(ink=rgb('1c1038'), kind='earth', grass=ramp('14585c 2c8054 68b048 a0d058 dcf08c'), top=LEAF, body=[ramp('54344c 7c5450 9c7058'), ramp('3c2848 604450 785c54'), ramp('281c40 443248 584450'), ramp('181438 28203c 3c3048')], trim=ROOT, wood=ROOT, cloths=(LEAF[1:], [LEAF[1], LEAF[1], LEAF[2], LEAF[3]]), spike=ramp('8c4858 c88470 f0c498 fff0d0 ffffff'), mote=rgb('d8ffb0'))

def mangrove(w, h, seed, ink=STYLE['ink'], crown_=True):
    """A trunk that stands on tall arching roots"""
    a = Art(w, h); r = random.Random(seed); c = w / 2; ry = h - round(h * r.uniform(.34, .44))
    for k in range(9):
        s = (k % 2) * 2 - 1; reach = (k + 1) / 9 * w * .47; y0 = ry - 12 + k * 3; P = [(c + s * reach * (1 - (1 - t) ** 2), y0 + (h - y0) * t ** 2.2) for t in [q / 14 for q in range(15)]]; th = 7 - k // 2
        if ink: a.line(P, ink, th + 2)
        a.line(P, ROOT[1 if s > 0 else 2], th); a.line([(x - th / 3, y) for x, y in P], ROOT[2 if s > 0 else 3], max(1, th // 3))
    T = [(c - 7, ry), (c - 5, h * .2), (c + 5, h * .2), (c + 8, ry)]; a.poly([(x + (-1 if x < c else 1), y) for x, y in T], ink or ROOT[1]); a.poly(T, ROOT[2]); a.poly([(c + 2, h * .2), (c + 5, h * .2), (c + 8, ry), (c + 2, ry)], ROOT[1]); a.rect(round(c - 4), round(h * .2), 2, round(ry - h * .2), ROOT[3])
    for s, y in ((-1, .30), (1, .36), (-1, .44)): a.line([(c, h * (y + .1)), (c + s * w * .3, h * (y - .06))], ink or ROOT[1], 7); a.line([(c, h * (y + .1)), (c + s * w * .3, h * (y - .06))], ROOT[2], 4)
    if crown_:
        for x, y, k in ((.24, .18, .50), (.76, .20, .50), (.5, .11, .62), (.5, .26, .40)): cw, ch = int(w * k), int(h * .26); m = mass(crown(cw, ch, r.randrange(99)), cw, ch, LEAF, seed); m = m.outlined(ink) if ink else m; a.put(m, w * x - cw / 2, h * y - ch / 2)
    return a
def snags(seed):
    """Breathing roots that stick up out of the mud"""
    a = Art(44, 18); r = random.Random(seed)
    for x in range(3, 42, 5): h = r.randrange(6, 16); a.poly([(x - 1, 18), (x + 1, 18 - h), (x + 3, 18)], ROOT[3 if x % 2 else 2])
    return a.outlined(STYLE['ink'])
def canoe(w=120):
    a = Art(w, 30); a.poly([(0, 4), (12, 14), (w - 14, 14), (w - 1, 2), (w - 12, 24), (w - 26, 29), (22, 29), (8, 22)], WOOD[2]); a.poly([(0, 4), (12, 14), (w - 14, 14), (w - 1, 2), (w - 6, 13), (w - 18, 19), (14, 19)], WOOD[3]); a.line([(0, 4), (12, 14), (w - 14, 14), (w - 1, 2)], WOOD[4]); a.rect(30, 10, 22, 5, CLAY[2]); a.oval(66, 5, 22, 10, SAND[2]); a.oval(66, 5, 16, 7, SAND[3]); return a.outlined(STYLE['ink'])
def reed(seed): return tuft(LEAF, 8, 26, seed, STYLE['ink'])

def near():
    a = Art(825, 275); base = 249; water(a, base - 24, 50, WATER, 2)
    for x, w, h, s in ((10, 170, 262, 1), (190, 130, 206, 2), (330, 186, 268, 3), (520, 140, 214, 4), (654, 176, 262, 6)): t = mangrove(w, h, s); a.put(t, x, base + 2 - t.h, wrap=True)
    b = canoe(); a.put(b, 232, base - 2 - b.h); a.put(b.flipped(), 590, base - 4 - b.h)
    for i, x in enumerate((6, 150, 214, 306, 470, 556, 640, 742)): t = snags(i); a.put(t, x, base + 5 - t.h, wrap=True)
    for i, x in enumerate((176, 312, 494, 636, 806)): t = reed(i); a.put(t, x, base + 6 - t.h, wrap=True)
    for i in range(22): vine(a, R.randrange(4, 820), R.randrange(0, 60), R.randrange(24, 90), LEAF)
    return behind(a, '1c5860', .76, .19, .10)

def mid():
    a = Art(396, 156); water(a, 122, 34, WATER, 5)
    for i, (x, w, h) in enumerate(((-20, 110, 150), (76, 92, 122), (150, 120, 156), (262, 88, 118), (326, 104, 144))): t = mangrove(w, h, i + 10, None); a.put(t, x, 142 - h, wrap=True)
    return hazy(a, '7cc0a0', .52, .44)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245; G = ramp('3c8c84 54a48c 78bc94 a4d4a4')
    a.disc(430, 150, 34, rgb('f4fcd4')); a.disc(430, 150, 27, rgb('ffffec'))
    for x, y, w, s in ((40, 108, 130, 1), (240, 130, 90, 2), (500, 104, 100, 3)): a.put(cloud(w, s, ramp('9cd0ac c0e4b8 dcf4c8 f4fcdc')), x, y)
    for lay, (y, C) in enumerate(((200, ramp('80c0a4 90ccac a8dcb4 c0e8bc')), (214, G))):
        for i in range(18): x = i * 36 - 20 + lay * 17; t = mass(crown(54, 34, i + lay * 30), 54, 34, C, i, .03); a.put(t, x, y - 20 + i * 7 % 11); [a.line([(x + 27, y + 10), (x + 27 + d, 236)], C[0]) for d in (-9, -3, 4, 10)]
    a.rect(0, 234, 600, 116, WATER[2]); a.rect(0, 234, 600, 1, WATER[4]); [a.rect(R.randrange(0, 585), R.randrange(236, 262), R.randrange(6, 20), 1, WATER[R.choice((1, 3))]) for _ in range(90)]; return a
