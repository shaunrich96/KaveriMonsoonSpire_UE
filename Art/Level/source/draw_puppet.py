"""The shadow theatre: a lit cloth as wide as the world, with cut leather shapes behind it, ropes, curtains and rows of lamps."""
from draw_parts import *

R = random.Random(97)
NIGHT = ramp('0c0820 1c1034 301c48 4c2c60 74487c')
CREAM = ramp('d87838 f0a048 fcc864 ffe494 fff8d0')
VELVET = ramp('2c0830 58103c 8c1c40 c03c48 e87058')
STYLE = dict(ink=rgb('0c0418'), kind='brick', course=10, top=ramp('4c1c40 8c3044 d06044 fca858 ffe8a0'), body=[ramp('201038 341c4c 48285c'), ramp('180c2c 28143c 3c204c'), ramp('100820 1c1030 2c183c'), ramp('080414 100820 1c1030')], trim=GOLD, wood=ramp('1c0c30 401c40 743848 b06450 e8a060'), cloths=(VELVET, CREAM), mote=rgb('ffd878'))
I = STYLE['ink']; S = rgb('381430')

def punched(a, seed, n, C):
    """Holes and tinted windows in the leather"""
    m = a.mask(); r = random.Random(seed); k = 0
    for _ in range(900):
        x, y = r.randrange(2, a.w - 3), r.randrange(2, a.h - 3)
        if k < n and m[y - 2:y + 3, x - 2:x + 3].all(): a.stamp(x - 1, y - 1, ('.1.', '101', '.1.'), [C[k % len(C)][2], CREAM[3]]); k += 1
    return a
def rod(a, x, h): b = Art(a.w, a.h + h); b.rect(x, a.h - 8, 2, h + 8, S); b.put(a, 0, 0); return b
def p_tree(h=120):
    a = Art(96, h); a.rect(44, 40, 7, h - 40, S); a.line([(47, h * .6), (24, 44)], S, 4); a.line([(47, h * .55), (72, 40)], S, 4)
    for k in range(17): t = k * 2.4; q = 34 * (k / 17) ** .5; x, y = 47 + q * 1.15 * math.cos(t), 34 + q * .8 * math.sin(t); a.poly([(x, y - 9), (x + 8, y), (x, y + 9), (x - 8, y)], S); a.poly([(x, y - 5), (x + 4, y), (x, y + 5), (x - 4, y)], (SPICE[2][1], TEAL[1], SPICE[2][2])[k % 3])
    return a
def p_deer():
    a = Art(74, 78); a.oval(14, 34, 42, 20, S); [a.line([(x, 48), (x + d, 62), (x + d - 2, 77)], S, 4) for x, d in ((20, -4), (27, 3), (46, 2), (51, 8))]; a.poly([(46, 40), (54, 16), (62, 16), (58, 46)], S); a.poly([(54, 12), (66, 14), (73, 22), (62, 26), (54, 24)], S); [a.line([(57, 13), (57 + d, 4), (57 + d * 2, 0)], S, 2) or a.line([(57 + d, 5), (57 + d * 2.2, 6)], S, 2) for d in (-6, 5)]; a.line([(15, 38), (8, 32)], S, 4); a.disc(63, 18, 1, CREAM[4]); return punched(a, 4, 15, (RED, SPICE[1]))
def p_elephant():
    a = Art(120, 92); a.oval(10, 16, 78, 54, S); [a.rect(x, 54, 13, 38, S) for x in (16, 34, 60, 74)]; a.oval(70, 10, 38, 44, S); a.line([(102, 34), (110, 56), (108, 74), (115, 80)], S, 9); a.line([(98, 46), (112, 50), (117, 44)], CREAM[4], 3); a.oval(66, 16, 22, 34, S); a.oval(70, 20, 14, 26, RED[1]); a.disc(96, 26, 2, CREAM[4]); a.poly([(22, 14), (72, 14), (78, 48), (16, 48)], RED[1]); a.rect(17, 43, 60, 4, SPICE[1][1]); [a.stamp(x, 26, ('..2..', '.232.', '23332', '.232.', '..2..'), SPICE[1]) for x in range(26, 70, 10)]; a.line([(12, 34), (4, 52)], S, 3); return punched(a, 7, 10, (SPICE[1], TEAL))
def p_boat():
    a = Art(110, 70); a.poly([(0, 40), (14, 50), (96, 50), (109, 34), (100, 64), (84, 69), (24, 69), (8, 60)], S); a.rect(52, 0, 4, 50, S); a.poly([(58, 4), (94, 24), (58, 44)], S); a.poly([(62, 12), (84, 24), (62, 38)], RED[1]); a.poly([(50, 8), (28, 28), (50, 44)], S); a.poly([(46, 18), (36, 29), (46, 38)], SPICE[1][1]); return punched(a, 9, 16, (TEAL, SPICE[1]))
def p_sun(r=26):
    a = Art(2 * r + 24, 2 * r + 24); c = r + 12; [a.poly([(c + (r - 2) * math.cos(t - .12), c + (r - 2) * math.sin(t - .12)), (c + (r + 10) * math.cos(t), c + (r + 10) * math.sin(t)), (c + (r - 2) * math.cos(t + .12), c + (r - 2) * math.sin(t + .12))], S) for t in [k * math.pi / 8 for k in range(16)]]; a.disc(c, c, r, S); a.disc(c, c, r - 5, RED[1]); a.disc(c, c, r - 9, S); return punched(a, 3, 14, (SPICE[1],))
def curtain(w, h, seed=0):
    a = Art(w, h); C = VELVET
    for x in range(w): k = (x + seed) % 11; a.rect(x, 0, 1, h - round(3 * abs(math.sin((x + seed) * math.pi / 11))), C[3 if k in (2, 3) else 2 if k < 7 else 1])
    a.rect(0, h - 16, w, 3, GOLD[2]); a.rect(0, h - 11, w, 2, GOLD[1]); a.rect(0, 40, w, 7, GOLD[2]); a.rect(0, 40, w, 1, GOLD[4]); return a.outlined(I)
def footlight(): a = Art(27, 22); a.poly([(2, 12), (24, 12), (19, 20), (7, 20)], GOLD[2]); a.rect(1, 11, 25, 2, GOLD[4]); a = a.outlined(I); a.stamp(9, 0, ('...3....', '..343...', '..344...', '.34443..', '.34443..', '34444433', '.344443.', '.3444433', '..3443..', '...33...'), GOLD); return a

def near():
    a = Art(825, 275); base = 249; W = STYLE['wood']; a.rect(0, base - 10, 825, 40, W[1]); a.rect(0, base - 10, 825, 1, W[3]); [a.rect(x, base - 9, 1, 40, W[0]) for x in range(6, 825, 23)]; [a.rect(R.randrange(0, 790), R.randrange(base - 7, 272), R.randrange(8, 24), 1, W[2]) for _ in range(60)]
    for x, w, s in ((-24, 62, 0), (246, 54, 4), (520, 62, 7)): t = curtain(w, base - 10, s); a.put(t, x, 0, wrap=True)
    for x, t, y in ((66, p_tree(140), 0), (150, p_deer(), 0), (320, p_elephant(), 6), (424, p_sun(24), 66), (610, p_boat(), 26), (716, p_tree(116), 0), (190, p_sun(16), 96), (596, p_sun(14), 110)): b = rod(t, t.w // 2, 20 + y + (60 if y > 60 else 0)); a.put(b, x, base - 12 - b.h)
    for x in range(12, 825, 55): t = footlight(); a.put(t, x, base + 5 - t.h)
    [a.rect(x, 0, 2, 40 + x % 37, W[2]) or a.rect(x - 2, 40 + x % 37, 6, 10, W[3]) for x in range(100, 825, 71)]
    return behind(a, '58284c', .86, .10, 0)

def mid():
    a = Art(396, 156); H = ramp('b85c3c d88048 f0a858')                       # paler shadows, further from the cloth
    def pale(t): return t.recoloured(lambda c: H[0] if sum(c) < 260 else H[1] if sum(c) < 560 else H[2])
    for x, t in ((-10, p_tree(130)), (92, p_boat()), (196, p_tree(150)), (276, p_elephant()), (150, p_sun(20))): t = pale(t); a.put(t, x, (20 if t.w == 64 else 156 - t.h), wrap=True)
    a.rect(0, 148, 396, 8, H[0]); return a

def far():
    a = Art(600, 350, CREAM[2]); foot = 245
    for r, c in ((200, 'fcd070'), (150, 'ffdc84'), (104, 'ffe8a0'), (60, 'fff4c4')): a.oval(300 - r * 1.4, 170 - r * .8, r * 2.8, r * 1.6, rgb(c))
    [a.rect(0, y, 600, 1, rgb('f8c464')) for y in range(66, foot, 26)]; [a.rect(x, 0, 1, foot, rgb('f8c464')) for x in range(75, 600, 150)]
    C = ramp('e49c50 ecac58'); r = random.Random(3)
    for x, w, h, t in ((40, 62, 104, 6), (300, 80, 130, 8), (480, 56, 90, 6)): g = gopuram(w, h, t, [C[0]] * 2 + [C[0], C[1], C[1]]); a.put(g, x, foot - h)
    ridge(a, foot, 24, [C[0], C[0], C[1]], 5, foot); a.rect(0, foot, 600, 105, rgb('a04c3c')); return a
