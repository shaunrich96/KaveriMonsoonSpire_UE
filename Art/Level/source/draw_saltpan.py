"""Salt flats at noon: mirrors of water, white heaps, thatched sheds and sluices, and a pink dusk of birds."""
from draw_parts import *

R = random.Random(75)
SALT = ramp('7c74b4 a8b0dc d0e0f0 f4faff ffffff')
BRINE = ramp('a86c9c d494ac f4b8b4 fcd8cc fff4e8')
CLAY_ = ramp('5c3054 94505c c87c6c ecac84 fcd8a8')
STRAW = ramp('6c3c50 a86848 dca048 f8d068 fff4a8')
SKY = ramp('58a4dc 74b8e0 94cce4 b8dce4 dce4dc f8dccc fcccbc fcbcb0')
CLOUD = ramp('f4c4c0 fce0d4 fff8f0 ffffff')
STYLE = dict(ink=rgb('3c2058'), kind='earth', frieze=False, top=ramp('8c84b8 b4bcdc e0ecf8 ffffff ffffff'), body=[ramp('844c68 b07880 cca098'), ramp('643c60 906074 b08088'), ramp('483058 6c4868 8c6478'), ramp('30204c 483058 604468')], trim=CLAY_, wood=ramp('54304c 8c5850 c08c64 ecc48c fff0c4'), cloths=(TEAL, SALT[1:]), spike=ramp('5c84c4 90bce4 c8e8f8 ffffff ffffff'), mote=rgb('ffffff'))

def heap(w, h, seed):
    """A heap of raked salt"""
    a = Art(w, h); r = random.Random(seed); c = w * .46; a.poly([(0, h), (c - 5, 3), (c, 0), (c + 6, 3), (w, h)], SALT[2]); a.poly([(0, h), (c - 5, 3), (c, 0), (c + 2, 6), (w * .40, h)], SALT[3]); a.poly([(c + 6, 3), (w, h), (w * .66, h), (c + 3, h * .4)], SALT[1])
    for _ in range(w * h // 150): x, y = r.randrange(0, w - 4), r.randrange(4, h - 1); a.im.getpixel((x, y))[3] and a.im.getpixel((x + 3, y))[3] and a.rect(x, y, 3, 1, SALT[4 if x < c else 2])
    return a.outlined(STYLE['ink'])
def shed(w=130):
    """An open shed with a roof of palm leaves over the stored salt"""
    a = Art(w + 24, 96); t = heap(w - 34, 48, w); a.put(t, 28, 96 - t.h)
    for x in (16, w // 2 + 8, w): a.rect(x, 34, 6, 62, WOOD[2]); a.rect(x, 34, 2, 62, WOOD[4]); a.line([(x + 3, 50), (x + 16, 34)], WOOD[1], 3)
    r = random.Random(w)
    for k in range(5): y = 4 + k * 7; L = 30 - k * 6; a.poly([(L, y), (w + 24 - L, y), (w + 30 - L, y + 8), (L - 6, y + 8)], STRAW[2]); [a.rect(x, y + 5, 2, r.randrange(3, 7), STRAW[r.choice((1, 2, 3))]) for x in range(max(0, L - 5), w + 28 - L, 2)]; a.rect(L, y, w + 24 - 2 * L, 1, STRAW[4 if k == 0 else 3])
    return a.outlined(STYLE['ink'])
def lift_beam():
    """A well-sweep: the long pole that lifts sea water into the pans"""
    a = Art(130, 130); a.rect(56, 44, 7, 86, WOOD[2]); a.rect(56, 44, 2, 86, WOOD[4]); a.rect(66, 44, 5, 86, WOOD[1]); a.line([(4, 72), (122, 8)], WOOD[1], 6); a.line([(4, 70), (122, 6)], WOOD[3], 3); a.rect(119, 8, 1, 84, CLOTH[1]); j = jar('big', CLAY); a.put(j, 109, 90); a.oval(0, 64, 18, 16, CLAY_[1]); a.oval(0, 64, 14, 12, CLAY_[3]); a.rect(52, 50, 22, 4, WOOD[4]); return a.outlined(STYLE['ink'])
def flamingo(): a = Art(24, 40); P = ramp('d85c80 f890a4 fcc4c8'); a.oval(4, 12, 15, 10, P[1]); a.oval(4, 12, 11, 7, P[2]); a.line([(6, 16), (3, 9), (7, 3), (10, 5)], P[1], 2); a.rect(10, 5, 3, 3, INK); a.rect(11, 22, 1, 18, P[0]); a.rect(14, 22, 1, 17, P[0]); a.oval(14, 14, 6, 5, P[0]); return a.outlined(STYLE['ink'])
def basket(): t = turned((9, 12, 13, 13, 12, 11, 10, 9), STRAW); a = Art(28, 20); a.oval(3, 0, 20, 16, SALT[3]); a.oval(9, 1, 14, 12, SALT[2]); a.put(t, 1, 10); return a.outlined(STYLE['ink'])

def near():
    a = Art(825, 275); base = 249
    for k, (y, h) in enumerate(((base - 28, 10), (base - 16, 14), (base + 2, 26))):
        a.rect(0, y, 825, h, BRINE[2 - k % 2 + (k == 0)]); a.rect(0, y, 825, 1, BRINE[4]); [a.rect(R.randrange(0, 800), y + R.randrange(2, h), R.randrange(8, 26), 1, BRINE[R.choice((3, 4))]) for _ in range(30)]
        a.rect(0, y + h - 2, 825, 4, CLAY_[2]); a.rect(0, y + h - 2, 825, 1, SALT[4]); [a.poly([(x - k * 6, y + h), (x + 5 - k * 6, y + h), (x + 12 + k * 5, y), (x + 8 + k * 5, y)], CLAY_[2]) for x in range(30 + k * 20, 825, 118)]
    for x, t in ((40, heap(120, 82, 1)), (188, shed()), (356, lift_beam()), (500, heap(92, 60, 2)), (566, heap(140, 104, 3)), (706, shed(98)), (150, heap(52, 34, 4))): a.put(t, x, base - 3 - t.h)
    for x, t in ((20, basket()), (330, basket()), (486, flamingo()), (170, flamingo()), (350, flamingo().flipped()), (680, basket()), (708, jar('big', CLAY)), (540, jar('big', CLAY)), (800, flamingo())): a.put(t, x, base + 2 - t.h, wrap=True)
    return behind(a, '9c84ac', .76, .20, .1)

def mid():
    a = Art(396, 156)
    for i, y in enumerate(range(84, 156, 13)):
        a.rect(0, y, 396, 13, BRINE[(3, 2, 3, 4)[i % 4]]); a.rect(0, y, 396, 2, SALT[4]); a.rect(0, y + 2, 396, 1, CLAY_[2]); [a.poly([(x, y), (x + 3, y), (x + 11, y + 13), (x + 7, y + 13)], CLAY_[3]) for x in range(i * 17 % 50, 396, 66)]
    for x, w, h, y in ((14, 62, 38, 92), (96, 40, 24, 106), (164, 78, 48, 100), (270, 48, 30, 94), (330, 58, 38, 118)): t = heap(w, h, x); a.put(t, x, y - t.h, wrap=True)
    for x in (120, 250): t = shed(60); a.put(t, x, 26, wrap=True) if x == 250 else None
    return hazy(a, 'fcd4c8', .56, .43)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245; a.disc(300, 184, 34, rgb('fff0d8')); a.disc(300, 184, 27, rgb('ffffff'))
    for x, y, w, s in ((20, 104, 130, 1), (180, 126, 90, 2), (430, 100, 150, 3), (100, 172, 80, 4), (520, 160, 90, 6)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 236, 22, ramp('c4a8c4 d8b8c4 f0ccc8'), 14, foot); a.rect(0, 230, 600, 120, BRINE[3]); a.rect(0, 230, 600, 1, SALT[4]); [a.rect(R.randrange(0, 580), R.randrange(232, 264), R.randrange(10, 30), 1, BRINE[R.choice((2, 4))]) for _ in range(100)]
    for x, w, h in ((50, 40, 18), (110, 26, 12), (380, 46, 22), (470, 30, 14), (560, 36, 16)): a.poly([(x, 234), (x + w * .45, 234 - h), (x + w, 234)], SALT[2]); a.poly([(x, 234), (x + w * .45, 234 - h), (x + w * .5, 234)], SALT[3])
    for x, y in ((200, 90), (214, 84), (228, 80), (242, 86), (256, 92), (190, 96)): a.line([(x - 4, y - 2), (x, y), (x + 4, y - 3)], rgb('e878a0'))
    return a
