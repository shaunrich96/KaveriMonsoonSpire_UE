"""The spice market at sunset, drawn pixel by pixel. See pixel_kit.py for the rules."""
from draw_parts import *

R = random.Random(7)
SKY = ramp('4a3a8e 6a469e 9452a4 c25e9e e8748e fb9484 ffb888 ffd898')
CLOUD = ramp('c0609e f08a96 ffb89a ffe2b0')
TOWN = ramp('8e4a96 a4569c bc649e d67c9e f29c98')
# The floor: pale sandstone on terracotta. body: the ramps of the ground from the surface down
STYLE = dict(ink=INK, top=ramp('8c4870 b87078 e0a884 f4d0a4 fff2dc'), body=[ramp('6c2c5c 9c4060 c45c64'), ramp('4c2458 6c305c 8a4064'), ramp('381c4c 4c2454 603058'), ramp('241038 2c1440 3c1c4c')],
             trim=GOLD, wood=WOOD, cloths=(RED, CLOTH), mote=GOLD[3])

def heap(k, w=13):
    """A brass dish with a cone of spice"""
    C = SPICE[k % 5]; a = Art(w, 13); c = w // 2
    a.poly([(c, 0), (0, 9), (w - 1, 9)], C[1]); a.poly([(c, 0), (1, 9), (c + 1, 9)], C[2]); a.poly([(c, 1), (3, 7), (c - 1, 6)], C[3]); a.dot(c, 0, C[3])
    a.rect(0, 9, w, 3, GOLD[2]); a.rect(0, 9, w, 1, GOLD[4]); a.rect(w * 2 // 3, 10, w - w * 2 // 3, 2, GOLD[1]); a.rect(2, 12, w - 4, 1, GOLD[1]); return a.outlined(INK)

def sack(k):
    C = SPICE[k % 5]; a = Art(19, 22); B = SAND
    a.oval(0, 8, 19, 14, B[1]); a.rect(1, 8, 17, 8, B[1]); a.oval(0, 8, 14, 13, B[2]); a.rect(1, 9, 11, 7, B[2]); a.oval(2, 9, 6, 9, B[3])
    a.poly([(9, 0), (2, 8), (16, 8)], C[1]); a.poly([(9, 0), (2, 8), (10, 8)], C[2]); a.poly([(8, 2), (5, 6), (8, 6)], C[3])
    a.rect(0, 7, 19, 3, B[3]); a.rect(0, 7, 13, 1, B[4]); a.rect(13, 7, 6, 3, B[2]); a.rect(1, 10, 17, 1, B[0]); a.stamp(7, 13, ('..2..', '.222.', '22222', '.222.', '..2..'), C); return a.outlined(INK)

def basket(k):
    a = Art(21, 17); C = [CLAY, GREEN, GOLD, RED][k % 4]
    for x, y in ((4, 4), (9, 2), (15, 4), (6, 6), (12, 6), (17, 6)): a.disc(x, y, 3, C[1]); a.disc(x - .5, y - .6, 2, C[2]); a.dot(x - 1, y - 2, C[-1])
    a.rect(0, 7, 21, 3, WOOD[3]); a.rect(0, 7, 21, 1, WOOD[4]); a.poly([(1, 10), (19, 10), (16, 16), (4, 16)], WOOD[2])
    for y in (10, 12, 14):
        for x in range(2 + (y // 2) % 2 * 2, 18, 4): a.rect(x, y, 2, 2, WOOD[3] if x < 12 else WOOD[1])
    return a.outlined(INK)

def rolls(n):
    """Rolls of silk, seen from the end"""
    a = Art(9 * n + 1, 9)
    for i in range(n): C = (RED, TEAL, VIOLET, SPICE[1], CLOTH, SPICE[4])[R.randrange(6)]; a.disc(4 + i * 9, 4, 4, C[1]); a.disc(4 + i * 9 - .4, 3.6, 3, C[2]); a.disc(4 + i * 9, 4, 1, C[0]); a.dot(2 + i * 9, 2, C[3])
    return a

def awning(w, A, B, h=17):
    """Striped cloth that comes towards you: narrow at the top, wide at the bottom, with a scalloped edge"""
    a = Art(w, h + 6); n = max(4, round(w / 10)); top = 5
    for i in range(n):
        C = A if i % 2 else B; x0, x1 = top + (w - 2 * top) * i / n, top + (w - 2 * top) * (i + 1) / n; u0, u1 = w * i / n, w * (i + 1) / n
        a.poly([(x0, 0), (x1 - 1, 0), (u1 - 1, h - 1), (u0, h - 1)], C[2]); L = round(u0); K = round(u1) - L
        a.poly([(x0, 0), (x1 - 1, 0), (x1 - 1 + (u1 - x1) * .3, h * .3), (x0 + (u0 - x0) * .3, h * .3)], C[3])
        a.rect(L, h - 1, K, 1, C[0]); a.rect(L, h, K, 3, C[1]); a.oval(L, h - 1, K, 7, C[1]); a.rect(L + 1, h, max(1, K // 2 - 1), 3, C[2])
    a.rect(top, 0, w - 2 * top, 1, CLOTH[2]); return a.outlined(INK)

def window(lit, C=WOOD):
    a = Art(19, 24); a.rect(0, 0, 19, 24, C[1]); a.rect(1, 0, 17, 2, C[4]); a.rect(3, 3, 13, 18, SPICE[1][1] if lit else DEEP[1])
    if lit: a.rect(3, 9, 13, 12, SPICE[1][2]); a.rect(5, 15, 9, 6, SPICE[1][3])
    for x in (6, 9, 12): a.rect(x, 3, 1, 18, C[1])
    a.rect(3, 10, 13, 1, C[1]); a.rect(0, 2, 3, 20, C[3]); a.rect(16, 2, 3, 20, C[2]); a.rect(-1, 21, 21, 3, C[3]); a.rect(0, 21, 19, 1, C[4]); return a.outlined(C[0])

# ------------------------------------------------------------ shops
def shop(w, goods, cover, wall=PLASTER, upper=0, umbrella=False):
    """An open shop of w pixels. The picture's bottom is the street. upper: height of the storey above"""
    H = 170; m = 14; a = Art(w + 2 * m, H); x0, x1 = m, m + w; foot = H; sill = foot - 7; top = sill - 54
    a.rect(x0 - 4, sill, w + 8, 7, SAND[1]); a.rect(x0 - 4, sill, w + 8, 2, SAND[3]); a.rect(x0 - 4, foot - 1, w + 8, 1, SAND[0])
    for x in range(x0 + 6, x1, 17): a.rect(x, sill + 2, 1, 4, SAND[0])
    a.rect(x0, top, w, 54, DEEP[1]); c = m + w // 2                       # the dark inside, and the light of a lamp on the back wall in flat rings
    for r, k in ((w * .46, DEEP[2]), (w * .33, DEEP[3]), (w * .18, rgb('96505c'))): t = Art(a.w, H); t.oval(c - int(r), top + 24 - int(r * .62), int(2 * r), int(r * 1.24), k); g = np.array(t.im); g[:top] = 0; g[sill:] = 0; g[:, :x0] = 0; g[:, x1:] = 0; t._set(g); a.put(t, 0, 0)
    for s in (0, 1):                                                       # shelves
        y = top + 23 + s * 13; a.rect(x0 + 6, y, w - 12, 2, WOOD[2]); a.rect(x0 + 6, y, w - 12, 1, WOOD[3]); a.rect(x0 + 6, y + 2, w - 12, 1, DEEP[0]); q = x0 + 9
        while q < x1 - 18:
            if goods == 'silk': r = rolls(2); a.put(r, q, y - r.h + 1); q += 20 + R.choice((1, 3))
            else: j = jar(R.choice(('small', 'small', 'round') if s else ('small', 'round')), {'brass': GOLD, 'clay': CLAY}.get(goods) or R.choice((GOLD, CLAY, BLUE))); a.put(j, q, y - j.h + 1); q += j.w + R.choice((0, 1, 4))
    cx0, cx1, cy = x0 + 9, x1 - 9, sill - 15                               # the counter
    a.rect(cx0 - 1, cy - 1, cx1 - cx0 + 2, 17, INK); a.rect(cx0, cy + 3, cx1 - cx0, 12, WOOD[1]); n = max(2, (cx1 - cx0) // 17)
    for i in range(n): u = cx0 + (cx1 - cx0) * i // n; v = cx0 + (cx1 - cx0) * (i + 1) // n; a.rect(u + 2, cy + 5, v - u - 4, 8, WOOD[2]); a.rect(u + 2, cy + 5, v - u - 4, 1, WOOD[0]); a.rect(u + 2, cy + 12, v - u - 4, 1, WOOD[3]); a.stamp((u + v) // 2 - 2, cy + 6, ('..3..', '.343.', '34443', '.343.', '..3..'), WOOD)
    a.rect(cx0, cy, cx1 - cx0, 3, WOOD[4]); a.rect(cx0, cy + 2, cx1 - cx0, 1, WOOD[3]); q = cx0 + 3; k = R.randrange(5)
    while q < cx1 - 15:
        if goods == 'silk': r = rolls(2).outlined(INK); a.put(r, q, cy - r.h + 2); q += 23
        elif goods in ('brass', 'clay'): j = jar(R.choice(('round', 'tall')), GOLD if goods == 'brass' else CLAY); a.put(j, q, cy - j.h + 2); q += j.w + 3
        else: h = heap(k); a.put(h, q, cy - h.h + 2); q += h.w + 2
        k += 1
    P = post(54)
    for x in [x0 - 1, x1 - 10] + ([c - 5] if w > 104 else []): a.put(P, x, top)
    a.rect(x0 - 2, top - 3, w + 4, 5, WOOD[2]); a.rect(x0 - 2, top - 3, w + 4, 1, WOOD[4]); a.rect(x0, top + 2, w, 3, DEEP[0])
    for x in ([c - w // 4, c + w // 4] if w > 104 else [c]): a.put(lamp(), x - 8, top + 8)
    flowers(a, x0 + 8, c if w > 104 else x1 - 8, top + 7, 6)
    if w > 104: flowers(a, c, x1 - 8, top + 7, 6)
    y = top - 3
    if upper:                                                              # a storey above, with a balcony
        t = y - upper; a.rect(x0 + 2, t, w - 4, upper, wall[2]); a.rect(x0 + 2, t, w - 4, 7, wall[1]); a.rect(x1 - 9, t, 7, upper, wall[1]); a.rect(x0 + 2, t + 7, 3, upper - 7, wall[3])
        for _ in range(4): q, v = R.randrange(x0 + 8, x1 - 20), t + R.randrange(10, upper - 6); a.rect(q, v, 5, 1, wall[1]); a.rect(q + 2, v + 1, 5, 1, wall[1])
        n = max(2, w // 34)
        for i in range(n): a.put(window(i % 3 != 1), x0 + w * (i + .5) / n - 10, t + 9)
        b = y - 13; a.rect(x0 + 1, b - 1, w - 2, 15, WOOD[1])               # the balcony's rail
        for x in range(x0 + 4, x1 - 4, 5): a.stamp(x, b + 2, ('.3.', '333', '332', '.3.', '.3.', '332', '332', '.2.'), WOOD)
        a.rect(x0 - 2, b - 2, w + 4, 3, WOOD[3]); a.rect(x0 - 2, b - 2, w + 4, 1, WOOD[4]); a.rect(x0 - 3, y - 3, w + 6, 4, WOOD[3]); a.rect(x0 - 3, y - 3, w + 6, 1, WOOD[4])
        C = R.choice((RED, TEAL, VIOLET)); s = x0 + 10 + R.randrange(max(1, w - 50)); a.rect(s, b - 3, 17, 16, INK); a.rect(s + 1, b - 2, 15, 14, C[2]); a.rect(s + 1, b - 2, 15, 1, C[3]); a.rect(s + 12, b - 1, 4, 13, C[1]); a.rect(s + 1, b + 9, 15, 2, GOLD[3])
        rh = 24; roof(a, x0 + 12, x1 - 12, t - rh, t, 20)
    else: rh = 32; roof(a, x0 + 10, x1 - 10, y - rh - 4, y - 4, 18)
    if cover: aw = awning(w + 8, *cover); a.put(aw, x0 - 5, top - 9)
    a = a.outlined(INK); q = x0 - 2                                        # what stands in front of the step
    while q < x1 - 14:
        if abs(q + 10 - c) > w * .16:
            t = {'spice': lambda: sack(R.randrange(5)), 'brass': lambda: jar('big', GOLD), 'clay': lambda: jar('big', CLAY), 'silk': lambda: basket(R.randrange(4)), 'fruit': lambda: basket(R.randrange(4))}[goods](); a.put(t, q, a.h - t.h - R.choice((0, 0, 1))); q += t.w + R.choice((0, 2))
        else: q += 6
    return a

def parasol(C, D):
    """A temple festival's silk umbrella over a small stall"""
    a = Art(70, 92); a.rect(34, 14, 3, 78, WOOD[3]); a.rect(36, 14, 1, 78, WOOD[1])
    for i, (x0, x1) in enumerate(((3, 16), (16, 29), (29, 42), (42, 55), (55, 68))): K = C if i % 2 == 0 else D; a.poly([(35, 5), (x0, 28), (x1, 28)], K[2] if i < 3 else K[1]); a.oval(x0, 24, x1 - x0 + 1, 9, K[2] if i < 3 else K[1]); a.rect(x0 + 1, 33, x1 - x0 - 1, 2, GOLD[3]); [a.rect(x, 35, 1, 3, GOLD[2]) for x in range(x0 + 1, x1, 2)]
    a.poly([(35, 5), (8, 24), (17, 22)], C[3]); a.stamp(33, 0, ('..3..', '.343.', '..3..', '.232.', '23332', '12221'), GOLD); a.rect(7, 72, 57, 4, WOOD[4]); a.rect(7, 74, 57, 2, WOOD[3]); a.rect(10, 76, 51, 16, WOOD[1])
    for x in range(12, 60, 10): a.rect(x, 78, 7, 12, WOOD[2]); a.rect(x, 78, 7, 1, WOOD[0])
    a = a.outlined(INK)
    for i in range(4): h = heap(i); a.put(h, 8 + i * 14, 61)
    return a

def near():
    a = Art(825, 275); base = 249; street(a, base - 2, ramp('5a3270 7a447e 9a5a8a'))
    lot = [(4, shop(112, 'spice', (RED, CLOTH))), (118, banana()), (155, shop(84, 'brass', None, BLUE, 40)), (252, parasol(VIOLET, SPICE[1])), (322, shop(116, 'silk', (VIOLET, SPICE[1]))), (458, shop(88, 'clay', None)), (530, banana(46)), (585, shop(114, 'spice', (TEAL, CLOTH), PLASTER, 40)), (722, shop(84, 'fruit', (SPICE[0], CLOTH)))]
    for x, t in lot: a.rect(x + 8, base - 1, t.w - 12, 3, rgb('4a2864'))
    for x, y0, x1, y1 in ((112, 135, 180, 122), (245, 122, 340, 135), (440, 135, 478, 135), (560, 135, 600, 122), (705, 122, 745, 135), (800, 135, 850, 135)): bunting(a, x, x1, y0, y1, 9)
    for x, t in lot: a.put(t, x, base + 1 - t.h, wrap=True)
    for x, t in ((146, sack(1)), (330, jar('big', CLAY)), (536, jar('big', GOLD)), (560, basket(2)), (708, sack(0))): a.put(t, x, base + 5 - t.h, wrap=True)
    return behind(a, '6c3a86')

# ------------------------------------------------------------ further away
def house(w, h, k, lit):
    """A house of the middle row: three storeys at most, few details"""
    a = Art(w + 16, h + 40); x0 = 8; top = 40; W = (PLASTER, BLUE, CLAY)[k % 3]; a.rect(x0, top, w, h, W[2]); a.rect(x0 + w - 7, top, 7, h, W[1]); a.rect(x0, top, w, 5, W[1])
    for f in range(h // 38):
        y = top + 10 + f * 38; n = max(1, w // 24)
        for i in range(n): a.put(window((i + f + k) % 3 == 0), x0 + w * (i + .5) / n - 10, y)
        if f: a.rect(x0 - 3, y - 9, w + 6, 3, WOOD[3]); a.rect(x0 - 3, y - 6, w + 6, 1, W[0])
    roof(a, x0 + 8, x0 + w - 8, 18, top, 14, w > 60); return a.outlined(INK)

def mid():
    a = Art(396, 156); x = 4
    for i, (w, h) in enumerate(((58, 76), (44, 114), (72, 76), (50, 92), (62, 76), (42, 114))):
        if i % 2: a.put(palm(96 + 6 * i, (-8, 9)[i // 2 % 2], GREEN, WOOD), x - 40, 156 - 128 - 6 * i, wrap=True)
        t = house(w, h, i, 1); a.put(t, x - 8, 156 - t.h + 1, wrap=True); x += w + (5 if i % 2 else 12)
    return a.recoloured(lambda c: tuple(int(v) for v in np.array(c) * (.42, .40, .46) + np.array(rgb('8a4c98')) * .52))

def far():
    a = sky(SKY, (80, 104, 126, 146, 164, 181, 197))
    a.disc(330, 200, 46, rgb('ffe6a4')); a.disc(330, 200, 38, rgb('fff6cc'))
    for y, w in ((192, 76), (201, 90), (211, 92)): a.rect(330 - w // 2, y, w, 2, SKY[-1])
    for x, y, w, s in ((40, 118, 120, 1), (196, 92, 70, 2), (398, 104, 150, 3), (270, 150, 60, 5), (520, 160, 90, 6), (-20, 172, 80, 7)): a.put(cloud(w, s, CLOUD), x, y)
    foot = 245; back = ramp('d8708e e47e90 f08c90 fa9e92 ffb49a')
    for x, w, h in ((-10, 90, 30), (60, 120, 40), (190, 110, 32), (380, 130, 36), (500, 120, 44)): a.disc(x + w / 2, foot + w * .55 - h, w * .55, back[0])
    r = random.Random(3)
    for row, (C, lo, hi) in enumerate(((back, 26, 40), (TOWN, 14, 27))):
        for x, h in (((128, 116),) if row else ((470, 92),)): g = gopuram(round(h * .62), h, 7, C); a.put(g, x, foot - h)
        x = -6
        while x < 600:
            w, h = r.randrange(24, 44), r.randrange(lo, hi); a.rect(x, foot - h, w, h, C[2]); a.rect(x, foot - h, 4, h, C[3]); a.rect(x + w - 6, foot - h, 6, h, C[1]); a.poly([(x + 5, foot - h - 9), (x + w - 6, foot - h - 9), (x + w + 2, foot - h), (x - 4, foot - h)], C[1]); a.rect(x + 5, foot - h - 9, w - 10, 1, C[3]); a.rect(x - 4, foot - h, w + 7, 1, C[0])
            for q in range(x + 7, x + w - 9, 9): a.rect(q, foot - h + 6, 4, 6, SPICE[1][2] if row and r.random() < .4 else C[0])
            x += w + r.randrange(0, 6)
        for _ in range(5): p = palm(r.randrange(24, 40), r.choice((-5, 5)), [C[0], C[0], C[1], C[2]], [C[0], C[1], C[2]]); a.put(p, r.randrange(0, 560), foot - p.h)
    a.rect(0, foot, 600, 105, TOWN[0]); return a
