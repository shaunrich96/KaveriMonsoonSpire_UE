"""A granite fort on a hill: thick sloping walls with square teeth, round towers, war drums and banners."""
from draw_parts import *

R = random.Random(93)
WALL = ramp('3c3450 645868 948078 c4ac8c f0dcac')
SKY = ramp('3c5c9c 5074ac 6c90bc 90acc4 b4c4c4 d8d8bc f0e8b8 fcf4c4')
CLOUD = ramp('90a4bc bcc4c4 e4e0cc fcf8e0')
IRON = ramp('241c3c 403c5c 6c6c88 a4a8b8 e0e8ec')
STYLE = dict(ink=INK, course=12, top=ramp('5c4c60 8c7870 c0a884 ecd4a0 fff8d4'), body=[ramp('4c4058 746470 948080'), ramp('3c304c 5c4c60 786870'), ramp('281c3c 403450 584860'), ramp('180c2c 281c3c 3c304c')], trim=ramp('5c1440 a02040 dc4040 f88050 ffd098'), wood=ramp('38203c 6c3c48 a4644c d49458 f8cc84'), cloths=(RED, SPICE[1]), mote=rgb('fff0c0'))

def rampart(a, x0, x1, top, base, seed=1):
    """A wall of fitted blocks that leans back a little, with square teeth along the top"""
    r = random.Random(seed); W = WALL; a.rect(x0, top, x1 - x0, base - top, W[1])
    for j, y in enumerate(range(top, base, 15)):
        x = x0 - r.randrange(0, 20)
        while x < x1: n = r.randrange(22, 42); q = max(x, x0); m = min(x + n, x1) - q; m > 1 and (a.rect(q, y, m - 1, min(14, base - y), W[2 if r.random() < .75 else 1]), a.rect(q, y, m - 1, 1, W[3]), m > 12 and r.random() < .4 and a.rect(q + 4, y + 4, m // 3, 1, W[3])); x += n
    a.rect(x0, top - 5, x1 - x0, 6, W[3]); a.rect(x0, top - 5, x1 - x0, 1, W[4]); a.rect(x0, top, x1 - x0, 2, W[0])
    for x in range(x0, x1, 27): a.rect(x, top - 23, 18, 19, INK); a.rect(x + 1, top - 22, 16, 18, W[2]); a.rect(x + 1, top - 22, 5, 18, W[3]); a.rect(x + 1, top - 22, 16, 2, W[4]); a.rect(x + 8, top - 16, 3, 8, INK)
def tower(w=110, h=236, seed=1):
    """A round tower that gets wider towards its foot"""
    a = Art(w + 20, h); c = a.w / 2; W = WALL; r = random.Random(seed)
    for y in range(26, h): k = w / 2 - 9 + 12 * (y / h) ** 2; a.rect(round(c - k), y, round(2 * k), 1, W[2]); a.rect(round(c - k * .92), y, round(k * .62), 1, W[3]); a.rect(round(c + k * .45), y, round(k * .56), 1, W[1])
    for j, y in enumerate(range(34, h, 15)): k = w / 2 - 9 + 12 * (y / h) ** 2; a.rect(round(c - k), y, round(2 * k), 1, W[1]); [a.rect(round(c + k * math.sin(t)), y, 1, 15 if y + 15 < h else h - y, W[1 if t < .4 else 0]) for t in [(-1 + .36 * i + (j % 2) * .18) for i in range(6)]]
    for y in (70, 130): a.rect(round(c - 4), y, 8, 17, INK); a.rect(round(c - 2), y + 2, 4, 13, DEEP[1]); a.rect(round(c - 7), y + 17, 14, 3, W[4])
    a.rect(2, 20, w + 16, 9, W[2]); a.rect(2, 20, w + 16, 2, W[4]); a.rect(2, 28, w + 16, 2, W[0]); [a.rect(x, 2, 15, 18, W[2]) or a.rect(x, 2, 5, 18, W[3]) or a.rect(x, 2, 15, 2, W[4]) for x in range(3, w + 6, 24)]; return a.outlined(INK)
def gate(w=126, h=150):
    """A gate under a flat stone beam, its doors studded with iron"""
    a = Art(w, h); W = WALL; [slab(a, x, 24, 22, h - 24, W) for x in (0, w - 22)]; [slab(a, x - 1, y, 24, 6, W) for x in (0, w - 22) for y in (24, 60, h - 12)]; slab(a, -2, 6, w + 4, 20, W); [a.stamp(x, 11, ('..4..', '.434.', '43434', '.434.', '..4..', '.222.'), W) for x in range(8, w - 8, 14)]
    a.rect(22, 26, w - 44, h - 26, INK); D = STYLE['wood']
    for x in (24, w // 2 + 1): n = w // 2 - 25; a.rect(x, 30, n, h - 30, D[2]); [a.rect(q, 30, 1, h - 30, D[1]) for q in range(x + 7, x + n, 8)]; [a.rect(x, y, n, 7, IRON[1]) or a.rect(x, y, n, 1, IRON[3]) for y in range(38, h - 6, 28)]; [a.poly([(q, y - 4), (q + 3, y), (q, y + 4), (q - 3, y)], IRON[3]) or a.dot(q - 1, y - 1, IRON[4]) for y in range(55, h - 8, 28) for q in range(x + 7, x + n - 2, 13)]
    [a.disc(q, 98, 5, GOLD[2]) or a.disc(q, 98, 3, D[1]) for q in (w // 2 - 9, w // 2 + 9)]; return a.outlined(INK)
def war_drum():
    a = Art(56, 60); D = STYLE['wood']; [a.line([(x, 59), (28, 22)], D[1], 4) for x in (8, 48)]; a.oval(4, 4, 48, 44, D[1]); a.oval(4, 4, 40, 40, RED[1]); a.oval(9, 7, 38, 38, GOLD[2]); a.oval(12, 10, 32, 32, CLOTH[2]); a.oval(14, 11, 26, 26, CLOTH[3]); a.oval(21, 18, 14, 14, D[1]); [a.disc(28 + 21 * math.cos(k * math.pi / 6), 26 + 21 * math.sin(k * math.pi / 6), 1, GOLD[4]) for k in range(12)]; return a.outlined(INK)
def spears():
    a = Art(48, 84); D = STYLE['wood']; [a.line([(x, 83), (x + 3, 14)], D[3], 2) or a.poly([(x + 1, 14), (x + 4, 0), (x + 7, 14), (x + 4, 18)], IRON[3]) or a.line([(x + 4, 0), (x + 4, 16)], IRON[4]) or a.rect(x + 1, 18, 5, 5, RED[2]) for x in (4, 15, 26, 37)]; slab(a, 0, 46, 48, 5, D); slab(a, 0, 74, 48, 5, D); return a.outlined(INK)
def shield(C): a = Art(30, 30); a.disc(15, 15, 14, C[1]); a.disc(14, 14, 12, C[2]); a.disc(15, 15, 8, GOLD[2]); a.disc(15, 15, 6, C[1]); a.disc(15, 15, 3, GOLD[3]); a.dot(14, 14, GOLD[4]); return a.outlined(INK)
def banner(C, h=84):
    a = Art(36, h); a.rect(0, 0, 36, 4, STYLE['wood'][3]); a.poly([(3, 4), (32, 4), (32, h - 14), (18, h - 1), (3, h - 14)], C[2]); a.rect(3, 4, 8, h - 20, C[3]); a.rect(27, 4, 6, h - 20, C[1]); a.rect(3, 14, 30, 3, GOLD[2]); a.rect(3, h - 26, 30, 3, GOLD[2]); a.poly([(18, h * .3), (27, h * .45), (18, h * .6), (9, h * .45)], GOLD[2]); a.poly([(18, h * .36), (23, h * .45), (18, h * .54), (13, h * .45)], C[1]); return a.outlined(INK)

def near():
    a = Art(825, 275); base = 249; rampart(a, 0, 825, 122, base, 3); street(a, base - 6, WALL[:3])
    for x, s in ((-60, 1), (344, 2)): t = tower(112, 240, s); a.put(t, x, base + 1 - t.h, wrap=True)
    t = gate(132, 160); a.put(t, 164, base + 1 - t.h); t = gate(132, 160); a.put(t, 586, base + 1 - t.h)
    for x, t in ((112, banner(RED)), (310, banner(SPICE[1])), (500, banner(RED)), (736, banner(SPICE[1]))): a.put(t, x, 126)
    for x, t in ((84, spears()), (300, war_drum()), (484, war_drum()), (540, spears()), (724, war_drum()), (140, shield(RED)), (138, jar('big', CLAY)), (462, jar('big', CLAY))): a.put(t, x, base + 5 - t.h)
    for x in (146, 304, 572, 730): a.put(lamp(), x, 180 - 24)
    return behind(a, '706878', .77, .18, .06)

def mid():
    a = Art(396, 156); rampart(a, 0, 396, 78, 156, 8)
    for x, s in ((-34, 4), (164, 5)): t = tower(66, 128, s); a.put(t, x, 28, wrap=True)
    for x, C in ((110, RED), (300, SPICE[1])):
        a.rect(x, 8, 2, 52, WOOD[1]); a.poly([(x + 2, 9), (x + 34, 15), (x + 2, 25)], C[2]); a.poly([(x + 2, 17), (x + 34, 15), (x + 2, 25)], C[1])
    return hazy(a, 'c4c0b0', .52, .44)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for x, y, w, s in ((10, 108, 160, 1), (230, 92, 120, 2), (390, 124, 170, 3), (140, 160, 90, 4)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 226, 40, ramp('98a4a8 a8b0ac c8c8b4'), 6, foot)
    C = ramp('646c80 7c8088 989890 b8b498 dcd4ac')                         # a hill of rock with a citadel on it
    for x, y, w, h in ((150, 130, 170, 130), (240, 116, 150, 140), (330, 146, 130, 110), (90, 176, 110, 80), (430, 186, 100, 70)): a.oval(x, y, w, h, C[1]); a.oval(x, y, w * 2 // 3, h - 8, C[2]); a.oval(x + 8, y + 3, w // 3, h // 3, C[3])
    for x, y, w, h in ((262, 96, 100, 28), (236, 128, 70, 14), (326, 126, 84, 18)): a.rect(x, y, w, h, C[3]); a.rect(x, y, w // 3, h, C[4]); [a.rect(q, y - 5, 5, 5, C[3]) for q in range(x, x + w - 3, 9)]
    g = gopuram(34, 48, 4, C); a.put(g, 292, 52); a.rect(0, foot - 14, 600, 16, C[1]); [a.rect(x, foot - 19, 6, 6, C[1]) for x in range(0, 600, 11)]; a.rect(0, foot, 600, 105, C[0]); return a
