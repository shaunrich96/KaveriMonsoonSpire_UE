"""The flooded ruins: an old stepwell and its waterfalls, taken back by water lilies and reeds."""
from draw_parts import *

R = random.Random(9)
STONE = ramp('2c3468 4c6890 78a4ac b0d4c4 e8f8dc')
IVY = ramp('1c4468 1c7470 30a474 7cd870 d8f890')
WATER = ramp('1c3c80 2064a4 2c9cc0 6cd4d4 dcfcf0')
SKY = ramp('3c84cc 549cd4 74b4dc 98cce0 b8e0e4 d4f0e4 ecfae4 f8fce4')
CLOUD = ramp('a4d0e4 cce8ec f0fcf4 ffffff')
STYLE = dict(ink=INK, top=ramp('3c6490 5c8ca4 94c4bc c8ecd0 f4fce4'), body=[ramp('30407c 4c6c94 6c94a4'), ramp('283470 3c5484 547090'), ramp('202860 303c70 405080'), ramp('181c4c 20285c 303c70')], fringe=IVY, trim=ramp('5c3458 a05c50 d89c58 f4d488 fffad0'), wood=ramp('3c2c5c 70485c a47464 d4a878 f4dca0'), cloths=(IVY, [IVY[0], IVY[1], IVY[1], IVY[2]]), mote=rgb('dcfcfc'))

def stump(h, seed): p = pillar(h + 40, STONE, 24, seed=seed); a = Art(p.w, h); a.put(p, 0, -40); g = np.array(a.im); r = random.Random(seed); y = np.array([4 + 5 * abs(math.sin(x * .45 + seed)) + r.random() * 2 for x in range(p.w)]); g[np.mgrid[:h, :p.w][0] < y] = 0; a._set(g); return a.outlined(INK)
def reeds(seed): a = tuft(IVY, 8, 26, seed); [a.rect(x, 3 + x % 5, 2, 6, SPICE[3][1]) for x in (9, 17, 24)]; return a

def near():
    a = Art(825, 275); base = 249; C = STONE
    water(a, base - 30, 58, WATER, 4)
    for x, w in ((60, 58), (560, 44)):                                      # water that comes down from the channel above
        f = fall(w, 220, WATER, x); a.put(f, x, 16); b = foam(w + 20, [WATER[3], WATER[4], (255, 255, 255)], x); a.put(b, x - 10, base - 26)
    for i, x in enumerate((8, 124, 306, 500, 610, 770)): p = pillar(228, C, 26, seed=i); a.put(p, x, base - 6 - p.h, wrap=True); [vine(a, x + 14 + k * 8, 26 + k * 6, R.randrange(20, 90), IVY) for k in range(3)]
    beam(a, 0, 0, 380, C); beam(a, 470, 0, 355, C); [a.rect(380 + i * 5, 0, 5, 18 - i * 6, C[1]) for i in range(3)]; [a.rect(465 - i * 5, 0, 5, 18 - i * 6, C[1]) for i in range(3)]
    for x in (62, 562): a.rect(x - 6, 14, 70 if x < 99 else 56, 9, C[2]); a.rect(x - 6, 14, 70 if x < 99 else 56, 2, C[4]); a.rect(x - 6, 22, 70 if x < 99 else 56, 1, C[0])
    for x, h, s in ((210, 74, 1), (420, 110, 2), (690, 86, 3)): p = stump(h, s); a.put(p, x, base - 4 - p.h); [vine(a, x + 12 + k * 7, base - h + 4, 20 + k * 9, IVY) for k in range(3)]
    for x, w in ((20, 22), (170, 18), (190, 26), (270, 20), (352, 24), (386, 17), (470, 26), (640, 20), (668, 28), (742, 22), (800, 18)): pad(a, x, base - 8 + w % 7, w, IVY); (w % 4 == 2) and lotus(a, x + w // 2, base - 7 + w % 7)
    for x, t in ((158, reeds(1)), (244, reeds(2)), (286, rock(36, 20, C, 4)), (372, reeds(3)), (456, rock(30, 17, C, 6)), (540, reeds(5)), (656, reeds(6)), (724, rock(40, 22, C, 8)), (806, reeds(7))): a.put(t, x, base + 6 - t.h, wrap=True)
    a.rect(0, 262, 825, 13, WATER[1]); return behind(a, '34609c', .74, .21, .1)

def mid():
    a = Art(396, 156); C = STONE; w = 396
    for i in range(6):                                                      # the steps of the well
        y = 92 + i * 11; a.rect(0, y, w, 11, C[1]); a.rect(0, y, w, 3, C[3]); a.rect(0, y + 10, w, 1, C[0])
        for x in range(i % 2 * 22, w, 44): a.poly([(x, y + 11), (x + 9, y + 2), (x + 18, y + 11)], C[2]); a.line([(x, y + 11), (x + 9, y + 2)], C[4]); a.poly([(x + 9, y + 2), (x + 18, y + 11), (x + 9, y + 11)], C[1])
    top = 32; a.rect(0, top + 16, w, 46, DEEP[3]); a.rect(0, top + 16, w, 6, DEEP[2])
    for x in range(0, w, 36): a.rect(x, top + 16, 9, 46, C[3]); a.rect(x + 6, top + 16, 3, 46, C[1]); a.rect(x - 3, top + 16, 15, 4, C[4]); a.rect(x - 2, top + 56, 13, 6, C[2]); a.rect(x - 1, top + 34, 11, 5, C[2]); a.rect(x - 1, top + 34, 11, 1, C[4])
    a.rect(0, top + 6, w, 10, C[2]); a.rect(0, top + 6, w, 2, C[4]); a.rect(0, top + 14, w, 2, C[0]); [(a.rect(x, top - 3, 9, 9, C[2]), a.rect(x, top - 3, 9, 1, C[4]), a.rect(x + 3, top - 6, 3, 3, C[3])) for x in range(0, w, 12) if not 150 < x < 200]
    for i in range(16): vine(a, R.randrange(3, 392), top + 8, R.randrange(14, 60), IVY)
    for x in (70, 262): f = fall(26, 112, WATER, x); a.put(f, x, top + 12)
    a.rect(0, 146, w, 10, WATER[2]); a.rect(0, 146, w, 1, WATER[4]); [a.put(foam(38, [WATER[3], WATER[4]], x), x - 6, 137) for x in (70, 262)]
    return hazy(a, '7cb8cc', .54, .43)

def far():
    a = sky(SKY, (88, 112, 136, 158, 180, 200, 216)); foot = 245
    for x, y, w, s in ((30, 92, 150, 1), (260, 116, 110, 2), (420, 90, 130, 3), (150, 160, 90, 4), (510, 166, 100, 6), (330, 178, 70, 7)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 230, 66, ramp('88c0d4 9cd0d8 bce4e0'), 4, foot); ridge(a, 238, 40, ramp('64a8bc 78bcc4 9cd4d0'), 7, foot)
    F = ramp('4c88a8 6ca4b4 90c0c0 b8dccc dcf0dc')
    for x, h in ((190, 96), (450, 116)): g = gopuram(round(h * .62), h, 7, F); a.put(g, x, foot - h)
    for x in range(-10, 600, 46):                                          # the channel that crosses the valley on tall stone posts
        if 180 < x < 240: continue
        a.rect(x, foot - 34, 9, 34, F[1]); a.rect(x, foot - 34, 3, 34, F[2]); a.rect(x - 4, foot - 37, 17, 4, F[2]); a.rect(x - 14, foot - 43, 47, 7, F[2]); a.rect(x - 14, foot - 43, 47, 1, F[4]); a.rect(x - 14, foot - 37, 47, 1, F[0])
    G = ramp('2c7c94 3c9498 58ac9c 84c8a4')
    for i in range(20): t = mass(crown(44, 22, i), 44, 22, G, i, .03); a.put(t, i * 31 - 14, foot - 16 + (i * 5) % 6)
    a.rect(0, foot, 600, 105, WATER[1]); a.rect(0, foot, 600, 2, WATER[3]); return a
