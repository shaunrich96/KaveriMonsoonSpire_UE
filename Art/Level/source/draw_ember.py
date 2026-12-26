"""A forest that burned and still glows: black trunks with fire in their cracks, ash on the ground, one shrine that did not fall."""
from draw_parts import *

R = random.Random(84)
CHAR = ramp('1c1430 38244c 5c4060 8c6474 c49890')
FIRE = ramp('a02048 e84430 ff8c34 ffcc50 fff4b4')
ASH = ramp('58485c 7c6874 a8948c d4c0a8 f4e8d0')
SKY = ramp('581c50 7c2850 a43850 cc4c48 ec6c40 fc9444 fcb850 fcdc70')
SMOKE = ramp('702c54 8c3c54 ac5054 cc6c54')
STYLE = dict(ink=rgb('180c28'), kind='earth', frieze=False, top=ASH, body=[ramp('38284c 543c58 74546c'), ramp('2c1c40 402c4c 584058'), ramp('201434 302040 443050'), ramp('140c24 201434 302040')], trim=ramp('602048 b03840 f07038 ffb848 fff0a0'), wood=CHAR, cloths=(FIRE, [FIRE[0], FIRE[0], FIRE[1], FIRE[2]]), spike=ramp('5c4060 a87874 e4bc98 fff0d0 ffffff'), mote=rgb('ffa03c'))
I = STYLE['ink']

def burnt(h, w, seed, C=CHAR, ink=I, glow=True):
    """A trunk without leaves: broken branches, and cracks that glow"""
    a = Art(150, h); r = random.Random(seed); c = 75; q = lambda y: c + 5 * math.sin(y / 46 + seed); k = lambda y: w * (.30 + .24 * y / h) + 9 * max(0, y / h - .86) * 7
    B = []
    for i in range(6): y = h * (.08 + .10 * i) + r.randrange(0, 9); s = -1 if (i + seed) % 2 else 1; L = r.randrange(26, 62); B.append([(q(y + 12), y + 12), (q(y) + s * L * .45, y), (q(y) + s * L * .7, y - L * .42), (q(y) + s * L, y - L * .62)]); B.append([B[-1][1], (B[-1][1][0] + s * L * .35, y + 3), (B[-1][1][0] + s * L * .55, y - 5)])
    for P in B: a.line(P[:2], C[1], 5); a.line(P[1:3], C[1], 3); a.line(P[2:], C[1], 2); a.line([(x, y - 1) for x, y in P[:2]], C[2], 2); a.line([(x, y - 1) for x, y in P[1:]], C[2])
    for y in range(h): x = q(y); n = k(y); a.rect(round(x - n), y, round(2 * n), 1, C[1]); a.rect(round(x - n), y, max(1, round(n * .6)), 1, C[2]); a.rect(round(x - n), y, 1, 1, C[3])
    for _ in range(h * w // 130): y = r.randrange(10, h - 8); x = round(q(y) + r.uniform(-.7, .7) * k(y)); a.rect(x, y, 1, r.randrange(4, 10), C[0])
    if glow:
        for _ in range(max(2, h // 42)):
            y = r.randrange(h // 4, h - 26); x = q(y) + r.uniform(-.4, .3) * k(y); P = [(x, y), (x + 3, y + 6), (x, y + 12), (x + 4, y + 20)]; a.line(P, FIRE[1], 3); a.line(P, FIRE[2]); a.line(P[1:3], FIRE[3])
    a = a.outlined(ink) if ink else a
    if glow: [a.stamp(P[-1][0] - 1, P[-1][1] - 3, ('.2.', '232', '343', '.3.'), FIRE) for P in B[::4]]
    return a
def fire(seed):
    """A small fire that is still alive"""
    a = Art(34, 34); r = random.Random(seed)
    for C, s in ((FIRE[1], 1), (FIRE[2], .72), (FIRE[3], .46), (FIRE[4], .24)):
        for x, h in ((9, 16), (17, 30), (25, 20)): h = h * s; a.poly([(x - 6 * s, 32), (x - 5 * s, 32 - h * .45), (x + r.choice((-2, 1, 3)) * s, 32 - h), (x + 5 * s, 32 - h * .4), (x + 6 * s, 32)], C)
    a.rect(2, 30, 30, 4, CHAR[1]); a.rect(4, 30, 22, 1, FIRE[2]); return a
def log(w=70):
    a = Art(w, 20); a.rect(6, 4, w - 10, 14, CHAR[1]); a.rect(6, 4, w - 10, 5, CHAR[2]); a.rect(6, 4, w - 10, 1, CHAR[4]); a.line([(18, 12), (28, 10), (36, 13), (48, 11)], FIRE[1], 2); a.line([(20, 12), (28, 10), (34, 12)], FIRE[3]); a.oval(0, 3, 13, 16, CHAR[3]); a.oval(3, 6, 7, 10, FIRE[1]); a.oval(5, 8, 3, 6, FIRE[3]); return a.outlined(I)
def ash(w, h, seed): return bush(w, h, ASH[:4], seed, I)
def shoot():
    """New leaves out of the ash"""
    G = ramp('1c5c50 3ca054 94dc54 e4fc90'); a = Art(16, 16); a.rect(7, 6, 2, 10, G[1]); a.oval(0, 2, 8, 6, G[2]); a.oval(8, 0, 8, 6, G[2]); a.rect(2, 3, 4, 1, G[3]); a.rect(10, 1, 4, 1, G[3]); return a.outlined(I)

def near():
    a = Art(825, 275); base = 249; a.rect(0, base - 9, 825, 40, ASH[1]); a.rect(0, base - 9, 825, 1, ASH[3]); [a.rect(R.randrange(0, 810), R.randrange(base - 6, 272), R.randrange(5, 15), 1, ASH[R.choice((0, 2, 2))]) for _ in range(180)]; [a.rect(R.randrange(0, 815), R.randrange(base - 5, 272), R.randrange(2, 6), 1, FIRE[R.choice((1, 2))]) for _ in range(46)]
    for i, (x, h, w) in enumerate(((4, 262, 30), (100, 205, 20), (196, 262, 38), (330, 190, 18), (404, 262, 32), (610, 262, 36), (706, 215, 22))): t = burnt(h, w, i + 1); a.put(t, x - 40, base + 2 - t.h, wrap=True)
    s = shrine(92, 150, 3, ramp('2c1c40 58405c 8c6470 bc9080 e8c8a0')); a.put(s, 510, base + 1 - s.h)
    for x, t in ((60, fire(1)), (150, log()), (290, ash(60, 24, 1)), (302, shoot()), (372, fire(2)), (474, log(56)), (590, fire(3)), (690, ash(70, 26, 2)), (770, log(64)), (264, fire(5)), (456, ash(44, 18, 3)), (744, shoot()), (98, ash(48, 18, 4))): a.put(t, x, base + 5 - t.h, wrap=True)
    return behind(a, '7c3848', .77, .18, .06)

def mid():
    a = Art(396, 156)
    for i in range(9): t = burnt(150 - i * 13 % 30, 12 + i % 3 * 3, i + 20, CHAR, None, i % 2 == 0); a.put(t, i * 44 - 70, 156 - t.h, wrap=True)
    for i in range(14): t = bush(50, 20, ramp('5c3454 7c4458 9c5c5c'), i, None); a.put(t, i * 29 - 8, 138, wrap=True)
    for x in (30, 160, 290): t = fire(x); a.put(t, x, 116)
    return hazy(a, 'd45c48', .52, .43)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for x, y, w, s in ((-10, 86, 170, 1), (190, 108, 130, 2), (370, 88, 190, 3), (90, 150, 100, 4), (300, 160, 110, 6), (500, 150, 90, 5)): a.put(cloud(w, s, SMOKE), x, y)
    for x in (70, 236, 420, 540):                                          # columns of smoke that lean with the wind
        for k in range(16): r = 4 + k * .9; a.disc(x + k * k * .16, 226 - k * 9, r, SMOKE[1 + (k < 8)])
    for K, n, h0, b in (('ac3c50 cc5048', 34, 40, 238), ('74284c 903850', 28, 58, foot)):
        C = ramp(K); ridge(a, b, 16, [C[0], C[0], C[1]], n, foot)
        for i in range(n): x = i * 600 / n + i * 7 % 9; h = h0 * (.6 + .4 * abs(math.sin(i * 1.7))); a.rect(x, b - h, 2 + n % 3, h, C[0]); [a.line([(x + 1, b - h * t), (x + 1 + s * h * .22, b - h * (t + .22))], C[0], 1) for t, s in ((.45, 1), (.6, -1), (.76, 1))]
    [a.rect(x, foot - 5 + x % 4, 7, 2, FIRE[2]) for x in range(5, 600, 37)]; a.rect(0, foot, 600, 105, rgb('74284c')); return a
