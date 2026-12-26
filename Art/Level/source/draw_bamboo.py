"""A bamboo grove with green light between the stems, a spring with a bamboo spout and woven fences."""
from draw_parts import *

R = random.Random(82)
CANE = ramp('1c4850 38785c 7cb04c c0dc5c f8fc98')
DRY = ramp('5c3c50 98704c d0a850 f0dc78 fffcc0')
LEAF = ramp('145054 24845c 58b454 a0dc5c e8f88c')
SKY = ramp('4cac8c 64bc90 80cc94 a0d89c bce4a4 d8f0b0 ecf8c0 f8fcd0')
WATER = ramp('1c5474 2c88a0 54c0b8 a8ecd0 f4fff0')
STYLE = dict(ink=rgb('182040'), kind='earth', frieze=False, top=DRY, body=[ramp('5c5048 84744c a89458'), ramp('483c48 6c5c4c 8c7850'), ramp('302c44 50444c 6c5c50'), ramp('20183c 302c44 48404c')], trim=CANE, wood=CANE, cloths=(LEAF[1:], CANE[1:]), spike=ramp('54783c a0b848 dcdc78 fcfcc0 ffffff'), mote=rgb('d8f088'))
I = STYLE['ink']

def cane(h, w, lean, seed, C=CANE, ink=I, leaves=True):
    """A stem of bamboo with rings and thin leaves"""
    a = Art(80 + abs(lean), h); r = random.Random(seed); b = 40 if lean >= 0 else 40 - lean; q = lambda y: b + lean * (1 - y / h) ** 1.6
    for y in range(h): x = round(q(y)); a.rect(x, y, w, 1, C[2]); a.rect(x, y, max(1, w // 3), 1, C[3]); a.rect(x + w - max(1, w // 4), y, max(1, w // 4), 1, C[1])
    K = list(range(r.randrange(8, 22), h, 27))
    for y in K: x = round(q(y)); a.rect(x - 1, y, w + 2, 2, C[4]); a.rect(x - 1, y + 2, w + 2, 1, C[0])
    a = a.outlined(ink) if ink else a
    if leaves:
        for y in K[:max(2, len(K) * 2 // 3)]:
            s = r.choice((-1, 1)); x = q(y) + (w if s > 0 else 0)
            for k in range(4): u = r.uniform(.1, 1.1); L = r.randrange(14, 27); P = [(x, y), (x + s * L * .5, y + L * .3 * u), (x + s * L, y + L * u)]; a.line(P, LEAF[r.choice((1, 2))], 4); a.line([(m, n - 1) for m, n in P], LEAF[r.choice((3, 3, 4))], 1)
    return a
def fence(a, x0, x1, y, h=40):
    for x in range(x0, x1, 9): k = (x // 9) % 3; a.rect(x, y - h + k * 3, 7, h - k * 3, I); a.rect(x + 1, y - h + k * 3 + 1, 5, h, DRY[2]); a.rect(x + 1, y - h + k * 3 + 1, 2, h, DRY[3]); a.rect(x, y - h // 2 + k * 5, 7, 1, DRY[1])
    for v in (y - h + 12, y - 12): a.rect(x0, v, x1 - x0, 4, I); a.rect(x0, v + 1, x1 - x0, 2, DRY[4])
def spout():
    """Spring water runs down a split cane into a stone bowl"""
    a = Art(86, 66); a.line([(0, 8), (52, 22)], CANE[1], 7); a.line([(0, 6), (52, 20)], CANE[3], 3); a.rect(50, 22, 4, 28, WATER[3]); a.rect(51, 22, 1, 28, WATER[4]); a.line([(16, 66), (22, 14)], CANE[2], 5); a.line([(30, 66), (22, 14)], CANE[1], 4); S = ramp('343c5c 5c6c80 8ca09c c0d0b8 f0f4d8'); a.poly([(32, 48), (76, 48), (70, 66), (38, 66)], S[2]); a.poly([(32, 48), (46, 48), (48, 66), (38, 66)], S[3]); a.oval(32, 43, 45, 10, S[4]); a.oval(35, 45, 39, 7, WATER[2]); a.rect(46, 47, 12, 1, WATER[4]); return a.outlined(I)
def hut_():
    a = Art(140, 126); a.rect(20, 56, 100, 70, DRY[2]); [a.rect(x, 56, 1, 70, DRY[1]) or a.rect(x + 1, 56, 2, 70, DRY[3]) for x in range(20, 120, 6)]; a.rect(58, 74, 26, 52, I); a.rect(60, 76, 22, 50, DEEP[2]); a.oval(62, 90, 18, 26, rgb('a06844')); a.stamp(69, 98, ('.3.', '343', '444', '.4.'), GOLD); [a.rect(x, y, 100 if x == 20 else 100, 3, DRY[4]) for x, y in ((20, 66), (20, 104))]; a.rect(60, 76, 22, 50, DEEP[2]); a.oval(63, 92, 16, 24, SPICE[1][0]); a.stamp(69, 100, ('.3.', '343', '444', '.4.'), GOLD); r = random.Random(4)
    for k in range(6): y = 4 + k * 9; L = 42 - k * 8; a.poly([(L, y), (140 - L, y), (147 - L, y + 10), (L - 7, y + 10)], LEAF[1]); [a.rect(x, y + r.randrange(2, 7), 3, r.randrange(4, 8), (LEAF[1], LEAF[2], DRY[2], LEAF[3])[r.randrange(4)]) for x in range(max(0, L - 6), 144 - L, 3)]
    a.rect(38, 2, 64, 4, DRY[3]); return a.outlined(I)

def near():
    a = Art(825, 275); base = 249; a.rect(0, base - 12, 825, 40, LEAF[1]); a.rect(0, base - 12, 825, 1, LEAF[3]); [a.rect(R.randrange(0, 815), R.randrange(base - 8, 272), R.randrange(4, 11), 1, (DRY[2], LEAF[2], LEAF[0])[R.randrange(3)]) for _ in range(200)]
    for i, x in enumerate(range(-30, 790, 58)): t = cane(262, 5 + i % 2, (18, -12, 8, -22, 14)[i % 5], i + 50, [LEAF[0], LEAF[1], CANE[1], CANE[2], CANE[2]]); a.put(t, x, base - 6 - t.h, wrap=True)
    t = hut_(); a.put(t, 300, base - 6 - t.h); fence(a, 456, 626, base - 4); fence(a, 40, 168, base - 4, 34)
    for i, (x, l) in enumerate(((-20, 24), (12, -16), (150, 20), (196, -26), (224, 12), (424, -20), (470, 26), (616, -14), (652, 24), (690, -22), (724, 10))): t = cane(262, 9 + i % 3 * 2, l, i, DRY if i % 4 == 2 else CANE); a.put(t, x, base + 1 - t.h, wrap=True)
    for x, t in ((66, spout()), (520, spout()), (182, fern(LEAF, 40, 22)), (286, jar('big', CLAY)), (446, fern(LEAF, 46, 26)), (640, rock(38, 22, ramp('343c5c 5c6c80 8ca09c c0d0b8'), 3)), (764, fern(LEAF, 44, 24)), (270, jar('round', CLAY))): a.put(t, x, base + 5 - t.h)
    return behind(a, '58886c', .76, .19, .12)

def mid():
    a = Art(396, 156)
    for lay, C in enumerate(([LEAF[1], LEAF[1], LEAF[2], LEAF[2], LEAF[3]], CANE)):
        for i in range(15 - lay * 5): t = cane(162, 3 + lay * 3, (10, -8, 14, -12)[i % 4], i + 90 + lay * 9, C, None); a.put(t, i * (26 + lay * 13) - 44 + lay * 11, -4, wrap=True)
    for i in range(12): t = bush(44, 22, LEAF, i, None); a.put(t, i * 33, 136, wrap=True)
    return hazy(a, 'b0dc9c', .50, .46)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for lay, (n, w, c, d) in enumerate(((44, 4, '84c494', 'a4d8a4'), (30, 6, '5cac84', '80c890'))):
        for i in range(n): x = round(i * 600 / n + (i * 7 + lay * 5) % 9); a.rect(x, 0, w, foot, rgb(c)); a.rect(x, 0, w // 3, foot, rgb(d)); [a.rect(x - 1, y, w + 2, 1, rgb(d)) for y in range((i * 13) % 30, foot, 30)]
    for i in range(26): t = mass(crown(60, 30, i), 60, 30, ramp('4c9c7c 68b484 90cc90 b8e4a0'), i, .05); a.put(t, i * 25 - 30, 62 + i * 17 % 30 if i % 2 else foot - 22 + i % 5)
    for x, w in ((120, 26), (330, 38), (480, 22)): t = Art(600, 350); t.poly([(x, 80), (x + w, 80), (x + w - 70, foot), (x - 70 - w // 2, foot)], (255, 255, 255)); m = np.asarray(t.im)[..., 3] > 0; g = np.array(a.im); g[m, :3] = np.minimum(255, g[m][:, :3].astype(int) + (26, 20, 14)); a._set(g)
    a.rect(0, foot, 600, 105, rgb('3c8c74')); return a
