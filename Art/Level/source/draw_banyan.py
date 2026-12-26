"""Inside the great banyan: halls of golden roots, a floor of leaves, rope swings and bells hung by those who came to ask for something."""
from draw_parts import *
from draw_jungle import banyan as roots

R = random.Random(87)
BARK = ramp('3c1c4c 743c54 b46c4c e4a454 fce088')
LEAF = ramp('74304c b84c40 ec8c38 fccc4c fcf4a0')
GREENS = ramp('3c4c4c 6c8044 b0b840 ecec70')
SKY = ramp('c46434 d87c3c e89448 f4ac54 fcc464 fcd87c fce89c fcf8c8')
STYLE = dict(ink=rgb('28103c'), kind='earth', top=ramp('90404c d07040 f8b44c ffe080 fffcd0'), body=[ramp('6c3450 984c4c bc6c4c'), ramp('502448 743c4c 905048'), ramp('38183c 582c48 744048'), ramp('200c30 38183c 542848')], trim=GOLD, wood=BARK, cloths=(RED, GREENS), mote=rgb('fff0a0'))
I = STYLE['ink']; OLD = ramp('30204c 583858 8c5c58 b88c60 e0c078')

def trunk(h, w, seed, C=BARK):
    """The jungle's banyan, in gold"""
    t = roots(h, w, seed); g = np.array(t.im)
    for o, n in [(OLD[k], C[k]) for k in range(5)] + [(INK, I)]: g[(g[..., :3] == o).all(-1) & (g[..., 3] > 0), :3] = n
    t._set(g); return t
def arch(a, x0, x1, y, th=20, C=BARK):
    """A thick branch from one trunk to another, with roots that hang from it"""
    f = lambda x: round(y - 20 * math.sin(math.pi * (x - x0) / (x1 - x0))); t = Art(a.w, a.h); r = random.Random(x0)
    for x in range(x0, x1): n = round(th * (1 - .35 * math.sin(math.pi * (x - x0) / (x1 - x0)))); z = f(x); X = x % a.w; t.rect(X, z, 1, n, C[2]); t.rect(X, z, 1, n // 3, C[3]); t.rect(X, z, 1, 1, C[4]); t.rect(X, z + n * 3 // 4, 1, n - n * 3 // 4, C[1])
    [t.line([(x, f(x) + 5), (x + 9, f(x) + 6 + x % 3)], C[1]) for x in range(x0 + 4, min(x1 - 10, a.w - 12), 15)]
    for x in range(x0 + 14, x1 - 10, 15): n = r.randrange(20, 90); X = x % a.w; [t.rect(X + round(math.sin(v / 13 + x)), f(x) + 10 + v, 3, 1, C[2]) or t.rect(X + round(math.sin(v / 13 + x)), f(x) + 10 + v, 1, 1, C[3]) for v in range(n)]
    a.put(t.outlined(I), -1, -1)
def bell(n, k=0): a = Art(17, n + 20); a.rect(8, 0, 1, n + 2, RED[2]); a.stamp(3, n, ('....33.....', '...2443....', '..234321...', '..234321...', '..234321...', '..234321...', '.23443321..', '.22222211..', '....33.....', '....2......'), GOLD); return a.outlined(I)
def cradle(n):
    """A small wooden cradle, hung as a wish"""
    a = Art(24, n + 16); a.line([(12, 0), (12, n - 8), (3, n + 2)], SPICE[1][1]); a.line([(12, n - 8), (21, n + 2)], SPICE[1][1]); a.poly([(1, n + 2), (22, n + 2), (18, n + 12), (5, n + 12)], WOOD[2]); a.rect(1, n + 2, 22, 2, WOOD[4]); a.rect(6, n + 4, 12, 4, RED[2]); return a.outlined(I)
def seat(w=96):
    """A round stone seat about the foot of the tree, with little lamps on it"""
    S = ramp('5c3454 8c5460 bc8068 e8b47c fce0a8'); a = Art(w, 34); slab(a, 4, 12, w - 8, 22, S); slab(a, 0, 8, w, 6, S); [a.rect(x, 19, 8, 9, S[1]) or a.stamp(x + 1, 20, ('..4..', '.434.', '43434', '.434.', '..4..'), S) for x in range(9, w - 12, 13)]; a = a.outlined(I); [a.stamp(x, 0, ('..3..', '.343.', '.343.', '..4..', '22222', '.111.'), GOLD) for x in range(8, w - 6, 16)]; return a
def leaves(w, h, seed): return mass(crown(w, h, seed), w, h, LEAF, seed, .08).outlined(I)

def near():
    a = Art(825, 275); base = 249; a.rect(0, base - 9, 825, 40, LEAF[1]); [a.rect(R.randrange(0, 815), R.randrange(base - 9, 273), R.randrange(3, 9), R.randrange(1, 3), LEAF[R.choice((0, 2, 2, 3))]) for _ in range(420)]
    T = ((-6, 108, 1), (212, 74, 2), (396, 128, 3), (640, 90, 4))
    for (x, w, s), (x2, w2, _), y in zip(T, T[1:] + ((819, 108, 1),), (74, 56, 82, 60)): arch(a, x + w // 2 + 12, x2 + w2 // 2 + 28, y)
    for x, w, s in T: b = trunk(264, w, s); a.put(b, x, base + 3 - b.h, wrap=True)
    for i, x in enumerate(range(-20, 825, 52)): t = leaves(86, 42, i); a.put(t, x, -16 + i * 7 % 12, wrap=True)
    for x, t in ((160, bell(52)), (186, bell(78)), (204, cradle(60)), (322, cradle(84)), (346, bell(50)), (374, bell(70)), (566, bell(82)), (590, cradle(58)), (614, bell(54)), (760, bell(66)), (784, cradle(82))): a.put(t, x, 26)
    for x, t in ((30, seat()), (436, seat(112)), (188, jar('big', CLAY)), (330, standing_lamp(52)), (584, standing_lamp(52)), (770, jar('big', CLAY)), (300, fern(GREENS, 42, 22)), (610, fern(GREENS, 42, 22)), (160, fern(GREENS, 36, 18)), (748, fern(GREENS, 36, 18))): a.put(t, x, base + 5 - t.h)
    return behind(a, 'a86448', .77, .19, .08)

def mid():
    a = Art(396, 156)
    for i, (x, w) in enumerate(((-34, 44), (44, 30), (112, 54), (206, 34), (280, 46))): t = trunk(158, w, i + 9); a.put(t, x, 0, wrap=True)
    for x in range(8, 396, 21): n = 40 + x * 7 % 70; a.rect(x, 0, 2, n, BARK[2])
    for i in range(12): t = mass(crown(60, 34, i), 60, 34, LEAF, i); a.put(t, i * 33 - 10, -10 + i % 3 * 5, wrap=True)
    a.rect(0, 146, 396, 10, LEAF[1]); a.rect(0, 146, 396, 1, LEAF[3]); return hazy(a, 'f4b45c', .42, .54)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245; a.disc(260, 176, 62, rgb('fcf0b0')); a.disc(260, 176, 46, rgb('fffcdc'))
    for n, K, w in ((22, 'f4b858 fccc70', 9), (13, 'dc8c44 eca450', 17)):
        C = ramp(K)
        for i in range(n):
            x = i * 600 / n + i * 7 % 13; [a.line([(x + d, foot), (x + d * .5 + 3 * math.sin(i), 150), (x + d * 1.6, 50)], C[k], 3 + w // 6) for d, k in ((-w * .5, 1), (0, 1), (w * .5, 0))]; i % 2 and a.line([(x, 90 + i * 5 % 40), (x + 300 / n, 72 + i * 5 % 40), (x + 600 / n, 90)], C[0], 3 + w // 5)
            [a.rect(x + q, 70, 1, 60 + (i * q) % 70, C[0]) for q in (w, w + 9, w + 17)]
    G = ramp('c87038 e09040 f0b04c fccc6c')
    for i in range(24): t = mass(crown(60, 36, i), 60, 36, G, i, .04); a.put(t, i * 26 - 20, 58 + i * 11 % 18)
    for i in range(24): t = mass(crown(44, 18, i), 44, 18, G, i, .04); a.put(t, i * 26 - 16, foot - 12)
    a.rect(0, foot, 600, 105, G[0]); return a
