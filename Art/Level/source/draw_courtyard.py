"""The courtyard where Kaveri learned to dance: a pillared stage, a great neem tree, lamps and a tulsi stand, in the last light of the day."""
from draw_lore import POSES, dancer
from draw_parts import *

R = random.Random(21)
STONE = ramp('4c2c58 844c60 c07c64 ecb884 fff0c0')
SKY = ramp('5c4c9c 8058a0 a8649c d07894 f09088 fcb080 ffd08c ffe8ac')
CLOUD = ramp('b8709c e894a0 ffc0a4 ffe4bc')
LEAF = ramp('28405c 2c6c58 509848 94c048 e0e06c')
STYLE = dict(ink=INK, top=ramp('80485c b87460 e4ac78 fcdc9c fff8d4'), body=[ramp('643858 a05c58 c07c64'), ramp('4c2c58 784858 945c5c'), ramp('38204c 543050 684058'), ramp('241438 341c44 442850')], trim=ramp('6c1c4c b03050 e8604c fcb050 fff0a0'), wood=ramp('442044 7c3c4c a85c50 d88c60 f8c888'), cloths=(LEAF[1:], [LEAF[1], LEAF[1], LEAF[2], LEAF[3]]), mote=rgb('ffe48c'))

def stage():
    """The hall she danced in: carved steps, five pillars, a tiled roof, and the dancers of her line along the back wall"""
    w = 300; a = Art(w, 226); C = STONE
    slab(a, 4, 206, w - 8, 20, C); slab(a, 10, 196, w - 20, 11, C); [a.stamp(x, 211, ('..4..', '.434.', '43134', '.434.', '..4..'), C) for x in range(14, w - 16, 12)]
    a.rect(20, 74, w - 40, 122, DEEP[2]); a.rect(20, 74, w - 40, 16, DEEP[1]); a.rect(20, 164, w - 40, 32, DEEP[3]); W = ramp('341848 5c3058 844c60 a86c68 cc9074')
    for i in range(4):                                                      # the back wall
        x = 30 + i * 64; a.rect(x, 94, 48, 78, W[0]); a.rect(x + 2, 96, 44, 76, W[1]); d = dancer(POSES[i], [W[0], W[1], W[2], W[3], W[4]]); a.put(d, x + 4, 106); a.rect(x, 168, 48, 4, W[3]); a.rect(x, 168, 48, 1, W[4]); [a.stamp(x + 4 + k * 8, 97, ('22222', '.121.', '..1..'), W) for k in range(5)]
    for x in (52, 116, 180, 244): a.rect(x + 2, 74, 1, 8, GOLD[1]); a.put(lamp(), x - 5, 78)
    for i in range(5): p = pillar(128, C, 18, GOLD, i); a.put(p, 6 + i * 64 - (i == 4) * 3, 197 - p.h)
    for i in range(4): flowers(a, 32 + i * 64, 84 + i * 64, 76, 9)
    a.rect(6, 62, w - 12, 9, C[3]); a.rect(6, 62, w - 12, 1, C[4]); a.rect(6, 70, w - 12, 1, C[0]); [a.rect(x, 64, 5, 5, C[1]) for x in range(12, w - 14, 10)]
    roof(a, 46, w - 46, 16, 60, 42); return a.outlined(INK)

def tulsi():
    """The square stand with a holy basil bush, as in the middle of a house's court, with a lamp in its niche"""
    a = Art(48, 74); b = bush(36, 28, LEAF[:4], 5); a.put(b, 5, 0); slab(a, 10, 26, 28, 7, STONE); a.rect(13, 33, 22, 28, STONE[2]); a.rect(13, 33, 6, 28, STONE[3]); a.rect(31, 33, 4, 28, STONE[1]); a.rect(19, 40, 10, 14, INK); a.rect(20, 42, 8, 11, rgb('96505c')); a.stamp(22, 46, ('.3.', '343', '343', '.4.'), GOLD); slab(a, 7, 60, 34, 6, STONE); slab(a, 2, 66, 44, 8, STONE); return a.outlined(INK)

def swing(a, x, y, h):
    """A plank on two ropes under the big branch"""
    [a.rect(x + d, y, 1, h, SAND[4]) for d in (0, 30)]; [a.rect(x + d + 1, y, 1, h, INK) for d in (0, 30)]; a.rect(x - 6, y + h, 43, 6, INK); a.rect(x - 5, y + h + 1, 41, 3, WOOD[3]); a.rect(x - 5, y + h + 1, 41, 1, WOOD[4]); flowers(a, x, x + 1, y + 6, 0)

def drum():
    """A mridangam on its side, on a red cushion"""
    a = Art(46, 26); a.rect(4, 20, 38, 6, RED[1]); a.rect(4, 20, 38, 1, RED[3]); a.poly([(4, 4), (18, 1), (28, 1), (42, 5), (42, 18), (28, 21), (18, 21), (4, 18)], WOOD[2]); a.poly([(4, 4), (18, 1), (28, 1), (42, 5), (42, 9), (4, 9)], WOOD[3]); [a.line([(x, 3), (x + 4, 19)], CLOTH[1]) for x in range(8, 38, 5)]; a.rect(2, 4, 4, 15, SAND[3]); a.rect(41, 5, 3, 13, SAND[2]); a.rect(2, 9, 2, 5, INK); return a.outlined(INK)

def kolam(a, x, y):
    """A pattern of rice flour on the ground, seen flat"""
    for w, h in ((60, 11), (24, 5)):
        for i in range(160): t = i * math.pi / 80; a.dot(round(x + w / 2 * math.cos(t)), round(y + h / 2 * math.sin(t)), CLOTH[3])
    for side in (-1, 1): a.line([(x, y - 5), (x + side * 29, y), (x, y + 5)], CLOTH[2])

def near():
    a = Art(825, 275); base = 249; street(a, base - 24, ramp('6c4060 a46860 c88c70 e4b080'), ((3, 27), (4, 33), (5, 41), (6, 50), (9, 62), (12, 75)))
    for x, y in ((62, 243), (462, 244), (640, 244)): kolam(a, x, y)
    t = mass(crown(128, 62, 6), 128, 62, LEAF[:4], 6).outlined(INK); a.put(t, 446, 6); t = tree(230, 214, LEAF[:4], WOOD, 12); a.put(t, 392, base - 8 - t.h); swing(a, 446, 128, 84)
    for x, t in ((106, stage()), (655, palm_hut())): a.put(t, x, base + 2 - t.h, wrap=True)
    for x, t in ((0, tulsi()), (424, jar('big', GOLD)), (446, jar('round', CLAY)), (556, drum()), (606, bush(40, 22, LEAF[:4], 3)), (84, standing_lamp(56)), (404, standing_lamp(56)), (630, standing_lamp(56)), (802, bush(30, 18, LEAF[:4], 8)), (52, jar('tall', GOLD)), (790, jar('big', CLAY))): a.put(t, x, base + 5 - t.h, wrap=True)
    r = random.Random(8); [a.stamp(r.randrange(396, 610), r.randrange(236, 262), ('.32', '21.'), LEAF) for _ in range(22)]
    return behind(a, 'a06c80', .84, .12, .06)

def palm_hut():
    """Her teacher's house: plaster walls, a carved door and a veranda"""
    a = Art(142, 138); a.rect(14, 60, 114, 70, PLASTER[2]); a.rect(14, 60, 40, 70, PLASTER[3]); a.rect(104, 60, 24, 70, PLASTER[1]); a.rect(14, 112, 114, 18, RED[1]); [a.rect(x, 112, 5, 18, CLOTH[2]) for x in range(20, 126, 12)]
    a.rect(56, 72, 32, 58, WOOD[1]); a.rect(59, 75, 26, 55, WOOD[2]); a.rect(71, 75, 2, 55, WOOD[0]); [slab(a, x, y, 9, 13, WOOD) for x in (61, 74) for y in (79, 96, 113)]; flowers(a, 56, 88, 70, 5)
    for x in (24, 102): a.rect(x, 80, 17, 20, WOOD[1]); a.rect(x + 2, 82, 13, 16, SPICE[1][1]); [a.rect(x + 2 + k * 4, 82, 1, 16, WOOD[1]) for k in (1, 2)]
    [a.put(post(72), x, 58) for x in (6, 42, 91, 125)]; slab(a, 0, 128, 142, 10, STONE); tiles(a, 34, 108, 14, 58, 32); a.rect(32, 11, 78, 4, ROOF[2]); a.rect(32, 11, 78, 1, ROOF[4]); a.rect(1, 58, 140, 3, WOOD[2]); a.rect(1, 58, 140, 1, WOOD[4]); return a.outlined(INK)

def lamp_of_gate(lit):
    """One of nine lamps along the wall, for the nine gates of the Spire. It burns once she has been past its gate"""
    a = Art(19, 42); S = STONE; slab(a, 1, 36, 17, 6, S); slab(a, 6, 16, 7, 20, S); slab(a, 3, 11, 13, 5, S); a.poly([(2, 8), (16, 8), (13, 11), (5, 11)], GOLD[2] if lit else S[1]); a.rect(2, 7, 15, 1, GOLD[4] if lit else S[2]); a = a.outlined(INK)
    if lit: a.stamp(7, 0, ('...3...', '..33...', '..343..', '.34443.', '.34443.', '..343..'), GOLD)
    return a
def dance_stone():
    """The round stone in the floor where she took her first steps, with a lotus cut into it and her anklets beside it"""
    a = Art(64, 17); a.oval(0, 3, 64, 14, STONE[0]); a.oval(0, 1, 64, 13, STONE[2]); a.oval(0, 0, 62, 12, STONE[4]); a.oval(3, 2, 57, 9, STONE[3]); a.oval(24, 4, 15, 5, GOLD[3])
    for k in range(12): t = k * math.pi / 6; a.line([(31 + 9 * math.cos(t), 6 + 3 * math.sin(t)), (31 + 24 * math.cos(t), 6 + 4 * math.sin(t))], RED[2], 1); a.dot(31 + 26 * math.cos(t), 6 + 4 * math.sin(t), CLOTH[3])
    return a.outlined(INK)
def own(): return {'GateLamp': (lamp_of_gate(False), (.5, 1)), 'GateLampLit': (lamp_of_gate(True), (.5, 1)), 'DanceStone': (dance_stone(), (.5, 1))}

def mid():
    a = Art(396, 156); C = STONE; top = 86
    for x, s, k in ((-20, 96, 31), (118, 88, 32), (240, 104, 33)): t = tree(s, 124, LEAF[:4], WOOD, k, None); a.put(t, x, 22, wrap=True)
    a.rect(0, top, 396, 70, C[1]); rows(a, 0, 396, top + 12, 156, [C[0], C[1], C[1], C[2]], 20, 9)
    a.rect(0, top + 8, 396, 5, C[3]); a.rect(0, top + 8, 396, 1, C[4]); [slab(a, x, top - 2, 12, 10, C) for x in range(0, 396, 18)]
    for x in range(20, 396, 66): a.rect(x, top + 24, 14, 22, C[0]); a.rect(x + 2, top + 27, 10, 18, DEEP[2]); a.stamp(x + 6, top + 36, ('.3.', '343', '343', '.4.'), GOLD)
    g = gopuram(104, 146, 6, C); a.put(g, 176, 156 - g.h); return hazy(a, 'd08c94', .58, .38)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    a.disc(470, 190, 26, rgb('ffe4a0')); a.disc(470, 190, 22, rgb('fff8d0'))
    for x, y, w, s in ((30, 124, 130, 1), (180, 170, 90, 4), (420, 116, 150, 3), (380, 184, 100, 6), (-30, 186, 90, 7), (520, 180, 90, 8)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 232, 34, ramp('a86c98 b87c9c d09ca4'), 9, foot); ridge(a, 240, 22, ramp('844c80 945c88 b07894'), 4, foot); G = ramp('4c3c6c 645078 846c80 b09084')
    for x, h in ((60, 74), (150, 58), (548, 78)): g = gopuram(round(h * .64), h, 6, ramp('70487c 885c84 a87890 c89c98 e4bca0')); a.put(g, x, foot - h)
    for i in range(22): t = mass(crown(44, 24, i), 44, 24, G, i, .03); a.put(t, i * 28 - 14, foot - 20 + i * 5 % 7)
    for x, h in ((110, 48), (250, 40), (400, 50), (500, 42)): p = palm(h, (-5, 5)[x % 4 == 0], G, G); a.put(p, x, foot - p.h)
    a.rect(0, foot, 600, 105, G[0]); return a
