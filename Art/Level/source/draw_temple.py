"""The temple by its tank, in the light of the morning. The tank is dry: the monsoon did not come."""
from draw_lore import cracked
from draw_parts import *

R = random.Random(11)
STONE = ramp('54385c 94685c cc9c70 f0cc94 fff0c4')
SKY = ramp('2c8cc0 40a4cc 64bcd4 90d4d8 b8e6d8 dcf2d8 f8f6dc fff4d0')
CLOUD = ramp('a4dcdc d4f0e4 f6fcec ffffff')
WATER = ramp('1c4c78 246c90 34a0a4 7cd4b8 d8f8d8')
MOSS = ramp('244858 2c6c58 4c9c50 94c84c dcec70')
STYLE = dict(ink=INK, top=ramp('94685c c08c68 e4c08c f8e4b4 fffae0'), body=[ramp('6c4458 a47058 c48c68'), ramp('54345c 7c5058 986458'), ramp('3c2850 58385c 6c4860'), ramp('281a40 342048 44305c')], trim=ramp('6c4458 b07850 dca868 f8dc98 fffae0'), wood=ramp('4c2c50 84544c b07858 d8a470 f8d49c'), cloths=(MOSS[1:], [MOSS[1], MOSS[1], MOSS[2], MOSS[3]]), mote=rgb('ffe890'))

def near():
    a = Art(825, 275); base = 249
    cracked(a, 0, base - 26, 825, ramp('6c4a5c a07860 c49c70 e4c48c'), 3); [a.oval(x, base - 16, w, 7, WATER[1]) or a.oval(x + 1, base - 15, w - 3, 4, WATER[2]) or a.rect(x + 6, base - 14, w // 3, 1, WATER[4]) for x, w in ((120, 40), (560, 54))]; street(a, base - 2, ramp('8c6470 b08878 d0ac8c'))                  # the tank, with its steps down and what is left of the water
    for x, w in ((128, 12), (142, 10), (572, 15), (594, 12)): pad(a, x, base - 15 + w % 5, w, MOSS); (w % 2 == 0) and lotus(a, x + w // 2, base - 15 + w % 5)
    a.rect(0, base - 4, 825, 3, STONE[2]); a.rect(0, base - 4, 825, 1, STONE[4])
    lot = (0, 206, 412, 618); H = 236
    for i, x in enumerate(lot):
        p = pillar(H, STONE, 28, seed=i); a.put(p, x + 8, base + 1 - p.h); [vine(a, x + 20 + k * 9 + i % 2 * 5, 24 + 14 * k, R.randrange(22, 60), MOSS) for k in range(3 if i % 2 else 2)]
    beam(a, 0, 0, 825, STONE)
    for x in (100, 515, 720): 
        for k in range(5): a.rect(x, 22 + k * 7, 1, 5, GOLD[1]); a.dot(x, 24 + k * 7, GOLD[3])
        a.put(lamp(), x - 8, 48)
    for i in range(4): flowers(a, lot[i] + 52, lot[i] + 212, 24, 22)
    s = shrine(84, 118, 3, STONE); a.put(s, 288, base + 2 - s.h)
    for x, t in ((64, tuft(MOSS, 6, 12, 2)), (150, jar('big', GOLD)), (172, jar('round', CLAY)), (262, standing_lamp(48)), (386, standing_lamp(48)), (404, bush(30, 18, MOSS, 4)), (470, jar('big', CLAY)), (492, jar('big', CLAY)), (540, fern(MOSS, 42, 22)), (590, bush(34, 20, MOSS, 7)), (672, fern(MOSS, 38, 20)), (700, jar('tall', GOLD)), (724, jar('big', GOLD)), (786, bush(36, 19, MOSS, 9)), (2, bush(26, 15, MOSS, 5))): a.put(t, x, base + 4 - t.h, wrap=True)
    return behind(a, '8c7088', .80, .15, .10)

def mid():
    a = Art(396, 156); C = STONE; w = 396; top = 74
    for x, s, k in ((10, 86, 1), (140, 96, 2), (270, 90, 3)): t = tree(s, 116, MOSS, WOOD, k); a.put(t, x, 20, wrap=True)
    a.rect(0, top, w, 82, C[1]); rows(a, 0, w, top + 16, 156, [C[0], C[1], C[1], C[2]], 18, 9)
    for x in range(0, w, 33):                                               # the pillared walk round the court
        if x // 33 % 4 == 2: continue
        a.rect(x + 7, top + 26, 26, 50, DEEP[3]); a.rect(x + 7, top + 26, 26, 5, DEEP[2]); a.rect(x, top + 24, 7, 54, C[3]); a.rect(x + 5, top + 24, 2, 54, C[1]); a.rect(x - 2, top + 24, 11, 4, C[4]); a.rect(x - 1, top + 72, 9, 6, C[2]); a.rect(x - 1, top + 46, 9, 5, C[2]); a.rect(x - 1, top + 46, 9, 1, C[4])
    a.rect(0, 150, w, 6, C[2]); a.rect(0, 150, w, 1, C[4]); a.rect(0, top + 14, w, 9, C[3]); a.rect(0, top + 14, w, 2, C[4]); a.rect(0, top + 22, w, 2, C[0])
    for x in range(0, w, 11): a.rect(x + 1, top + 4, 8, 10, C[2]); a.rect(x + 1, top + 4, 8, 1, C[4]); a.rect(x + 3, top + 1, 4, 3, C[3]); a.rect(x + 7, top + 5, 2, 9, C[1]); a.dot(x + 4, top - 1, C[4]); a.rect(x + 4, top + 7, 2, 7, C[0])
    for x in (62, 194, 326): s = shrine(58, 122, 3, C, True); a.put(s, x - 12, 156 - s.h, wrap=True)
    return hazy(a, '90b4b0', .60, .37)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for x, y, w, s in ((60, 112, 130, 1), (250, 96, 90, 2), (430, 120, 150, 3), (150, 168, 80, 4), (340, 176, 100, 6), (-30, 180, 90, 7), (540, 186, 90, 8)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 232, 34, ramp('88c8c8 9cd4cc b4e0d0'), 2, foot); ridge(a, 240, 24, ramp('5cac a0'.replace(' ', '') + ' 78bcac 94ccb4'), 5, foot)
    F = ramp('6c8c8c 90a898 b4c4a4 d8dcb4 f4f0cc')
    for x, h in ((90, 128), (400, 104), (505, 80)): g = gopuram(round(h * .64), h, 7, F); a.put(g, x, foot - h)
    G = ramp('2c7c74 48987c 70b484 a0cc8c')
    for i in range(20): t = mass(crown(46, 26, i), 46, 26, G, i, .03); a.put(t, i * 31 - 14, foot - 22 + (i * 5) % 7)
    for x, h in ((40, 44), (210, 52), (330, 40), (560, 48)): p = palm(h, (-5, 5)[x % 3 == 0], G, ramp('48706c 7c9078 a8ac80')); a.put(p, x, foot - p.h)
    a.rect(0, foot, 600, 105, rgb('2c7c74')); return a
