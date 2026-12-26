"""The banyan jungle in the rain: roots that hang from the branches, ferns, and stones that somebody carved long ago."""
from draw_parts import *

R = random.Random(5)
BARK = ramp('30204c 583858 8c5c58 b88c60 e0c078')
LEAF = ramp('143c58 1c6460 2c9458 6cc84c ccf070')
DARKL = ramp('123454 18505c 207858 40a454')
SKY = ramp('6cc4b4 80d0b4 98dcb8 b0e6bc c8f0c4 dcf6cc ecfad4 f6fcdc')
MOSSY = ramp('2c3c60 4c6474 74948c a4c09c d8e8b8')
STYLE = dict(ink=INK, kind='earth', grass=ramp('145460 1c8458 3cb84c 8ce04c e0fc80'), top=LEAF, body=[ramp('4c2c50 7c4c50 a06c54'), ramp('3c2450 603c54 7c5058'), ramp('2c1c48 44305c 584060'), ramp('1c1438 281c48 382c58')], trim=ramp('3c2450 7c5450 b08858 e4c878 fff4b0'), wood=BARK, cloths=(LEAF, [LEAF[0], LEAF[0], LEAF[1], LEAF[2]]), spike=ramp('7c5450 b08858 e4c878 fff0b0 ffffe0'), mote=rgb('c8fcf0'))

def banyan(h, w, seed):
    """Many roots grown together into one trunk"""
    a = Art(w + 60, h); r = random.Random(seed); c = a.w / 2; n = 9
    for i in sorted(range(n), key=lambda i: -abs(i - n / 2)):
        u = (i + .5) / n * 2 - 1; t = Art(a.w, h); P = []
        for k in range(21): v = k / 20; x = c + u * w * .40 * (1 + .12 * math.sin(v * 5 + i)) + u * 24 * max(0, v - .8) ** 2 * 25; P.append((x, v * h))
        s = [6.5 + (i % 3) + 3 * max(0, k / 20 - .75) * 4 for k in range(21)]; L = [(x - q, y) for (x, y), q in zip(P, s)]; Q = [(x + q, y) for (x, y), q in zip(P, s)]; m = [(x - q * .25, y) for (x, y), q in zip(P, s)]; e = [(x + q * .5, y) for (x, y), q in zip(P, s)]
        t.poly(L + Q[::-1], BARK[2] if u < .5 else BARK[1]); t.poly(e + Q[::-1], BARK[1] if u < .5 else BARK[0])
        if u < .3: t.poly(L + m[::-1], BARK[3]); t.line(L[2:18], BARK[4])
        [t.line([(P[k][0] - 1, P[k][1]), (P[k][0] + 2, P[k][1] + 5)], BARK[0]) for k in range(1 + i % 3, 19, 5)]; o = t.outlined(INK); a.put(o, -1, -1)
    return a
def root(h, seed): a = Art(9, h); r = random.Random(seed); [a.rect(3 + round(math.sin(y / 17 + seed)), y, 4, 1, BARK[1]) or a.rect(3 + round(math.sin(y / 17 + seed)), y, 2, 1, BARK[3] if y % 19 > 2 else BARK[2]) for y in range(h)]; return a.outlined(INK)
def lampstone(h=74):
    """An old stone pillar with cups for oil"""
    a = Art(34, h); C = MOSSY; slab(a, 4, h - 8, 26, 8, C); slab(a, 8, h - 14, 18, 6, C); a.rect(13, 4, 8, h - 18, C[2]); a.rect(13, 4, 3, h - 18, C[3]); a.rect(19, 4, 2, h - 18, C[1])
    for k in range(4): y = 8 + k * 14; w = 7 + k * 2; a.poly([(17 - w, y), (16 + w, y), (16 + w - 4, y + 5), (17 - w + 4, y + 5)], C[2]); a.rect(17 - w, y, 2 * w, 2, C[4]); a.rect(17, y + 2, w - 3, 3, C[1]); vine(a, 17 - w + 2, y + 3, 9, LEAF)
    a.poly([(12, 5), (16, 0), (21, 5)], C[3]); return a.outlined(INK)
def big_leaf(k):
    """A clump of wide leaves"""
    a = Art(92, 60); c = 45
    for dx, up, fall_ in ((-34, 30, 26), (34, 32, 26), (-20, 40, 14), (20, 42, 14), (0, 46, 2), (-38, 8, 10), (38, 10, 10)): P = [(c + dx * t, 58 - up * (2 * t - t * t) + fall_ * t ** 2.2) for t in [j / 10 for j in range(11)]]; a.put(leaf(P, 7, LEAF), -1, -1)
    return a
def mushrooms():
    a = Art(26, 18)
    for x, y, w in ((8, 5, 13), (19, 10, 10), (3, 11, 8)): a.rect(x - 1, y + 2, 3, 18 - y, CLOTH[1]); a.oval(x - w // 2, y - 2, w, 8, RED[1]); a.oval(x - w // 2, y - 2, w - 3, 6, RED[2]); a.rect(x - w // 2, y + 3, w, 2, CLOTH[2]); a.dot(x - 2, y, CLOTH[3]); a.dot(x + 1, y - 1, CLOTH[3])
    return a.outlined(INK)

def near():
    a = Art(825, 275); base = 249; a.rect(0, base - 6, 825, 40, LEAF[1]); [a.rect(R.randrange(0, 815), R.randrange(base - 3, 272), R.randrange(4, 12), 1, LEAF[2]) for _ in range(150)]; a.rect(0, base - 6, 825, 1, LEAF[2])
    for i in range(24): b = bush(54, 26, DARKL, i, None); a.put(b, i * 35 - 10, base - 25 - i * 7 % 5, wrap=True)
    for i, x in enumerate((178, 196, 330, 352, 356, 520, 596, 620, 30, 790)): q = root(R.randrange(150, 246) if i % 3 else 246, i); a.put(q, x, 0)
    for x, w, s in ((60, 84, 1), (430, 66, 2), (668, 92, 3)): b = banyan(255, w, s); a.put(b, x - 30, 0)
    for x in range(-10, 825, 46): t = mass(crown(76, 40, x), 76, 40, LEAF, x).outlined(INK); a.put(t, x, -16 + x * 7 % 13, wrap=True)
    for i in range(30): vine(a, R.randrange(4, 820), 14, R.randrange(14, 70), LEAF)
    for x, t in ((250, lampstone()), (588, lampstone(62)), (18, big_leaf(0)), (205, fern(LEAF, 50, 28)), (300, big_leaf(1)), (398, fern(LEAF, 44, 24)), (534, big_leaf(2)), (640, fern(LEAF, 40, 24)), (770, fern(LEAF, 52, 30)), (180, mushrooms()), (500, mushrooms()), (292, rock(30, 18, MOSSY, 3)), (618, rock(26, 15, MOSSY, 5))): a.put(t, x, base + 5 - t.h, wrap=True)
    for i in range(16): t = tuft(LEAF, 5, 9, i); a.put(t, i * 52 + i * 13 % 21, base + 7 - t.h, wrap=True)
    return behind(a, '1c5c64', .72, .22, .12)

def mid():
    a = Art(396, 180); C = LEAF
    for i in range(9):
        x = i * 44 + i * 17 % 15; w = (9, 15, 7)[i % 3]; a.rect(x, 0, w, 180, BARK[2]); a.rect(x, 0, w // 3, 180, BARK[3]); a.rect(x + w - w // 4 - 1, 0, w // 4 + 1, 180, BARK[1]); a.poly([(x - 6, 180), (x, 150), (x + w, 150), (x + w + 6, 180)], BARK[2]); [a.rect(x + 2, y, w // 2, 1, BARK[1]) for y in range(i * 5, 180, 17)]; [vine(a, x + k, 0, R.randrange(40, 110), LEAF) for k in (2, w - 1)]
    for i in range(12): t = bush(58, 36, C, i + 40, None); a.put(t, i * 33 - 10, 180 - 34 + i * 5 % 9, wrap=True)
    for i in range(9): t = mass(crown(70, 44, i + 3), 70, 44, C, i); a.put(t, i * 44 - 12, -18 + i * 7 % 11, wrap=True)
    return hazy(a, '5cbca0', .50, .47)

def far():
    a = sky(SKY, (90, 112, 134, 156, 178, 200, 222)); foot = 245
    ridge(a, 236, 120, ramp('9cdcb8 a8e2bc c4eec8'), 3, foot); ridge(a, 240, 80, ramp('80ccac 90d4b0 b0e4bc'), 8, foot)
    G = ramp('58b49c 6cc4a0 88d4a8 a8e4b0'); r = random.Random(2)
    for i in range(17): x = i * 36 + r.randrange(0, 14); w = r.randrange(4, 9); a.rect(x, 60, w, 200, G[1]); a.rect(x, 60, 2, 200, G[2])
    for i in range(16): t = mass(crown(74, 50, i), 74, 50, G, i, .02); a.put(t, i * 40 - 20, 56 + i * 11 % 19)
    D = ramp('34988c 48a890 60bc98 84d0a0')
    for i in range(9): p = palm(r.randrange(50, 90), r.choice((-7, 7)), D, D); a.put(p, i * 66 - 10 + r.randrange(0, 20), foot - p.h + 6)
    for i in range(20): t = mass(crown(54, 30, i + 60), 54, 30, D, i, .03); a.put(t, i * 31 - 14, foot - 24 + (i * 5) % 7)
    a.rect(0, foot, 600, 105, D[0]); return a
