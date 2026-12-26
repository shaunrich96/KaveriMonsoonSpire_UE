"""The bell foundry: rivers of molten bronze, clay moulds, furnaces, and bells taller than a house."""
from draw_parts import *
from draw_blocks import FIRE

R = random.Random(96)
BRICK = ramp('1c1c44 343864 545c84 7c88a4 b0c0cc')
BRONZE = ramp('4c2c4c 8c5448 c88c48 f0c464 fff0ac')
LAVA = ramp('c83428 f87028 ffac34 ffe060 fffcc8')
AIR = ramp('201c48 302850 483458 684058 8c5054 b46450 d88050 f0a458')
STYLE = dict(ink=rgb('140c2c'), course=9, frieze=False, top=ramp('343864 5c6890 8ca0b8 c4d4d8 f8fff4'), body=[ramp('2c3060 444c78 606c90'), ramp('20204c 343864 4c5478'), ramp('14143c 24284c 383c60'), ramp('0c0c28 14143c 24244c')], trim=ramp('8c3040 d06030 ffa838 ffdc60 fffcc8'), wood=BRONZE, cloths=(LAVA, [LAVA[0], LAVA[0], LAVA[1], LAVA[2]]), spike=ramp('8c5448 c88c48 f0c464 fff0ac ffffff'), mote=rgb('ffbc40'))
I = STYLE['ink']

def bell(w, h, C=BRONZE, rope=0, ink=I):
    """A temple bell with bands and a row of flowers cast into it"""
    a = Art(w, h + rope); c = w / 2; H = h - 9; y0 = rope
    rope and [a.rect(c - 1, k, 4, 3, BRICK[3 if k % 6 else 1]) for k in range(0, rope + 4, 3)]
    for y in range(H):
        t = y / H; n = w * (.20 + .13 * min(1, t * 5) ** .5 + .05 * t + .12 * max(0, (t - .66) / .34) ** 2); [a.rect(round(c + n * p), y0 + 6 + y, max(1, round(n * q)), 1, C[k]) for p, q, k in ((-1, 2, 2), (-1, .30, 1), (-.78, .55, 3), (-.62, .17, 4), (.45, .30, 1), (.72, .28, 0))]
    n = w * .5; a.rect(round(c - n), y0 + h - 7, round(2 * n), 4, C[3]); a.rect(round(c - n), y0 + h - 7, round(2 * n), 1, C[4]); a.rect(round(c - n), y0 + h - 4, round(2 * n), 1, C[0])
    for t in (.24, .30, .60, .66): k = round(w * (.33 + .05 * t) + (0 if t < .66 else 1)); a.rect(round(c - k), y0 + 6 + round(H * t), 2 * k, 1, C[0]); a.rect(round(c - k), y0 + 7 + round(H * t), 2 * k, 1, C[4])
    [a.stamp(round(c + q * w * .13) - 2, y0 + 6 + round(H * .43), ('.4.4.', '34443', '.444.', '34443', '.4.4.') if q < 1 else ('.2.2.', '12221', '.222.', '12221', '.2.2.'), C) for q in (-2, -1, 0, 1, 2) if w > 40]
    a.oval(c - w * .1, y0, w * .2 + 1, 10, C[2]); a.oval(c - w * .1 + 2, y0 + 2, w * .2 - 3, 5, C[0]); a.disc(c, y0 + h - 1, max(2, w // 16), C[2]); return a.outlined(ink) if ink else a
def furnace():
    """A brick furnace with a square mouth full of fire"""
    a = Art(112, 170); C = ramp('4c2444 7c3c4c b0605c d88c70 f0b890')
    for y in range(0, 170): n = round(22 + 30 * min(1, max(0, y - 70) / 34)); a.rect(56 - n, y, 2 * n, 1, C[2]); a.rect(56 - n, y, n // 2, 1, C[3]); a.rect(56 + n - n // 3, y, n // 3, 1, C[1])
    for j, y in enumerate(range(6, 170, 8)): n = round(22 + 30 * min(1, max(0, y - 70) / 34)); a.rect(56 - n, y, 2 * n, 1, C[1]); [a.rect(x, y, 1, 8, C[1]) for x in range(56 - n + 6 + j % 2 * 7, 56 + n - 2, 14)]
    for y in (0, 66, 108): n = round(25 + 30 * min(1, max(0, y - 70) / 34)); slab(a, 56 - n, y, 2 * n, 6, BRICK)
    a.rect(30, 120, 52, 50, I); a.rect(33, 123, 46, 47, LAVA[0]); a.rect(36, 132, 40, 38, LAVA[1]); [a.poly([(x - 8, 170), (x - 6, 156 - h), (x, 146 - h), (x + 6, 157 - h), (x + 8, 170)], LAVA[k]) for x, h, k in ((44, 0, 2), (56, 10, 2), (68, 2, 2), (50, -8, 3), (62, -4, 3), (56, -12, 4))]; a.rect(26, 114, 60, 6, BRICK[3]); a.rect(26, 114, 60, 1, BRICK[4]); return a.outlined(I)
def crucible():
    """A pot on chains that pours bronze"""
    a = Art(70, 150); [a.stamp(x, y, ('.3.', '3.2', '.2.'), BRICK) for x in (12, 44) for y in range(0, 62, 3)]; a.rect(6, 60, 48, 5, BRICK[2]); a.rect(6, 60, 48, 1, BRICK[4]); a.poly([(4, 66), (56, 66), (48, 100), (14, 100)], BRICK[1]); a.poly([(4, 66), (22, 66), (24, 100), (14, 100)], BRICK[2]); a.rect(2, 66, 60, 5, BRICK[3]); a.rect(8, 64, 44, 3, LAVA[3]); a.rect(54, 66, 6, 84, LAVA[2]); a.rect(56, 66, 2, 84, LAVA[4]); a = a.outlined(I); return a
def mould():
    a = Art(54, 56); C = ramp('5c3448 8c5450 b88464 dcb484'); a.poly([(8, 56), (12, 14), (20, 4), (34, 4), (42, 14), (46, 56)], C[1]); a.poly([(8, 56), (12, 14), (20, 4), (26, 4), (22, 56)], C[2]); [a.rect(8, y, 38, 3, BRICK[1]) or a.rect(8, y, 38, 1, BRICK[3]) for y in (20, 40)]; a.oval(20, 0, 14, 7, LAVA[1]); a.oval(22, 1, 10, 4, LAVA[3]); a.line([(30, 28), (33, 34), (30, 40)], LAVA[1]); return a.outlined(I)
def ingots(): a = Art(48, 24); [a.poly([(x, y + 9), (x + 3, y), (x + 13, y), (x + 16, y + 9)], BRONZE[2]) or a.rect(x + 3, y, 11, 2, BRONZE[4]) or a.rect(x, y + 8, 17, 1, BRONZE[0]) for x, y in ((0, 14), (16, 14), (31, 14), (8, 5), (24, 5))]; return a.outlined(I)

def near():
    a = Art(825, 275); base = 249; rows(a, 0, 825, base - 8, 275, BRICK, 26, 9, 4); a.rect(0, base - 8, 825, 1, BRICK[3])
    slab(a, 0, 14, 825, 12, BRICK); [a.disc(x, 20, 2, BRICK[4]) for x in range(8, 825, 22)]; [a.rect(x, 26, 10, base - 32, INK) or slab(a, x + 1, 26, 8, base - 34, BRICK) for x in (18, 238, 452, 664)]
    for x, t in ((44, furnace()), (478, furnace())): a.put(t, x, base + 1 - t.h)
    for x, w, h, q in ((262, 98, 104, 22), (366, 62, 66, 48), (690, 110, 116, 20), (166, 56, 58, 60), (606, 50, 54, 66)): t = bell(w, h, BRONZE, q); a.put(t, x, 26)
    for x in (390, 600): t = crucible(); a.put(t, x, base - 46 - t.h); a.put(mould(), x + 32, base + 3 - 56)
    for x, t in ((178, bell(54, 60)), (290, ingots()), (340, mould()), (724, bell(64, 70)), (790, ingots()), (2, ingots()), (560, ingots())): a.put(t, x, base + 4 - t.h, wrap=True)
    a.rect(0, base + 10, 825, 8, I); a.rect(0, base + 11, 825, 6, LAVA[2]); [a.rect(R.randrange(0, 800), base + 11 + R.randrange(0, 6), R.randrange(8, 26), 1, LAVA[R.choice((1, 3, 4))]) for _ in range(130)]
    return behind(a, '50385c', .82, .13, .02)

def mid():
    a = Art(396, 156); C = ramp('4c2c4c 7c4448 a86848 d49054 f4c070'); a.rect(0, 6, 396, 7, BRICK[2]); a.rect(0, 6, 396, 1, BRICK[4])
    for i, (x, w, q) in enumerate(((4, 62, 20), (84, 40, 44), (140, 78, 14), (236, 46, 36), (300, 66, 24))): t = bell(w, w, C, q, None); a.put(t, x, 13)
    for x in (56, 222, 372): a.put(fall(9, 126, LAVA, x), x, 13, wrap=True); a.oval(x - 12, 132, 33, 9, LAVA[2]); a.oval(x - 7, 134, 23, 5, LAVA[4])
    for x in (100, 264): t = furnace(); a.put(t, x, 156 - 92)
    a.rect(0, 146, 396, 10, BRICK[1]); return hazy(a, 'a85c54', .56, .39)

def far():
    a = Art(600, 350, AIR[0]); foot = 245
    for i, y in enumerate((62, 84, 110, 138, 166, 192, 216)): a.rect(0, y, 600, 350 - y, AIR[i + 1]); [a.rect(k * 24 + (k * 7 + i * 5) % 11, y - 2, 11, 1, AIR[i + 1]) for k in range(25)]
    for n, c, s in ((9, 2, 3), (7, 1, 5)):
        for i in range(n): x = i * 600 // n + s * 7; h = 96 + (i * 37 + s * 11) % 74; w = 20 + s * 3; a.rect(x, foot - h, w, h, AIR[c]); a.rect(x, foot - h, w // 3, h, AIR[c + 1]); a.rect(x - 3, foot - h, w + 6, 5, AIR[c + 1]); [a.rect(x + 5, y, 4, 6, LAVA[2 if (y + i) % 3 else 3]) for y in range(foot - h + 16, foot - 10, 17)]
    for x in (120, 330, 500): a.rect(x, 90, 10, foot - 90, LAVA[1]); a.rect(x + 2, 90, 5, foot - 90, LAVA[2]); a.rect(x + 3, 90, 2, foot - 90, LAVA[3])
    a.rect(0, foot - 7, 600, 9, LAVA[2]); a.rect(0, foot - 5, 600, 3, LAVA[3]); a.rect(0, foot, 600, 105, AIR[1]); return a
