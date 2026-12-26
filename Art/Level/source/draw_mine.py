"""The spice mine: timber, rails and ore carts between crystals, deep under the hill."""
from draw_parts import *

R = random.Random(41)
ROCK = ramp('1c1c4c 303470 485494 6c80bc 9cb8e0')
BEAM = ramp('38204c 6c3c50 a0644c d49858 f8cc80')
CYAN = ramp('1c4c8c 1c88b8 34c8dc 98f4f0 f4ffff')
PINK = ramp('5c2080 9834a0 d85cc0 f8a0dc fff0fc')
AMBER = ramp('8c3450 d06434 f8a42c ffdc58 ffffd0')
CAVE = ramp('14245c 183878 1c5494 2878ac')
IRON = ramp('2c2454 4c487c 7c7ca8 b4b8d4 ecf0f8')
STYLE = dict(ink=rgb('180c34'), kind='rock', frieze=False, top=ramp('303470 4c5c9c 7898cc acccec e8f8ff'), body=[ramp('242460 3c4488 5464a4'), ramp('1c1c50 303874 40508c'), ramp('181844 282c64 343c74'), ramp('100c30 181844 242458')], trim=ramp('5c3058 a05848 dc9448 f8d070 fff8c0'), wood=BEAM, cloths=(BEAM, [BEAM[0], BEAM[1], BEAM[1], BEAM[2]]), spike=ramp('1c70a8 24b0d4 64e8ec c8fffc ffffff'), mote=rgb('84f8f0'))

def frame(w, h):
    """Two posts, a crossbeam and braces"""
    a = Art(w, h)
    for s in (0, w - 14): a.rect(s, 0, 14, h, BEAM[2]); a.rect(s, 0, 4, h, BEAM[3]); a.rect(s, 0, 1, h, BEAM[4]); a.rect(s + 11, 0, 3, h, BEAM[1]); [a.rect(s + 5 + i % 2 * 3, y, 1, 11, BEAM[1]) for i, y in enumerate(range(18, h - 10, 19))]; a.rect(s - 2, h - 9, 18, 9, BEAM[1]); a.rect(s - 2, h - 9, 18, 1, BEAM[3]); [a.rect(s, y, 14, 4, IRON[1]) or a.rect(s, y, 14, 1, IRON[3]) or a.dot(s + 3, y + 2, IRON[4]) or a.dot(s + 10, y + 2, IRON[4]) for y in (44, h - 40)]
    for s, d in ((14, 1), (w - 14, -1)): a.poly([(s, 52), (s, 40), (s + d * 26, 14), (s + d * 36, 14)], BEAM[1]); a.poly([(s, 48), (s, 40), (s + d * 26, 14), (s + d * 32, 14)], BEAM[3])
    a.rect(-1, 0, w + 2, 15, BEAM[2]); a.rect(-1, 0, w + 2, 4, BEAM[3]); a.rect(-1, 0, w + 2, 1, BEAM[4]); a.rect(-1, 12, w + 2, 3, BEAM[1]); [a.rect(x, 6, 16, 1, BEAM[1]) for x in range(20, w - 20, 34)]; return a.outlined(INK)
def orecart(C):
    a = Art(66, 46); r = random.Random(len(C[0]) + C[2][0])
    for i in range(9): x = 10 + i * 6; y = 14 - round(8 * math.sin(math.pi * i / 8)); t = Art(66, 46); t.poly([(x - 6, y + 6), (x - 2, y - 4), (x + 4, y - 3), (x + 7, y + 6)], C[2]); t.poly([(x - 6, y + 6), (x - 2, y - 4), (x, y + 4)], C[3]); t.poly([(x + 4, y - 3), (x + 7, y + 6), (x + 2, y + 6)], C[1]); a.put(t.outlined(INK), -1, -1)
    a.poly([(2, 14), (63, 14), (57, 37), (8, 37)], IRON[1]); a.poly([(2, 14), (42, 14), (40, 37), (8, 37)], IRON[2]); a.rect(0, 13, 66, 4, IRON[3]); a.rect(0, 13, 66, 1, IRON[4]); a.poly([(20, 17), (24, 17), (25, 37), (22, 37)], IRON[1]); a.poly([(42, 17), (46, 17), (44, 37), (41, 37)], IRON[0]); [a.dot(x, 20, IRON[4]) for x in (10, 30, 52)]
    for x in (18, 47): a.disc(x, 39, 6, INK); a.disc(x, 39, 5, IRON[1]); a.disc(x - .5, 38.5, 3, IRON[3]); a.disc(x, 39, 1, IRON[0])
    return a.outlined(INK)
def lantern(n=20): a = Art(17, n + 24); a.rect(8, 0, 1, n + 4, IRON[1]); a.rect(4, n + 3, 9, 3, IRON[2]); a.rect(3, n + 6, 11, 13, AMBER[1]); a.rect(4, n + 7, 9, 11, AMBER[2]); a.rect(5, n + 9, 6, 8, AMBER[3]); a.rect(7, n + 11, 3, 5, AMBER[4]); a.rect(8, n + 6, 1, 3, IRON[1]); a.rect(2, n + 19, 13, 3, IRON[2]); a.rect(2, n + 19, 13, 1, IRON[3]); return a.outlined(INK)
def face(w, h, seed, C, veins=None):
    """A wall of rock with facets, veins of ore and a broken outline"""
    a = Art(w, h); r = random.Random(seed); xs = [max(0, min(w, x)) for x in range(-20, w + 40, 26)]
    L = [(6 + 5 * math.sin(k * 1.7 + seed) + r.randrange(0, 6), k * h / 10) for k in range(11)]; Q = [(w - 6 - 5 * math.sin(k * 1.3 + seed) - r.randrange(0, 6), k * h / 10) for k in range(11)]; a.poly(L + Q[::-1], C[1])
    for j in range(h // 26 + 1):
        for i in range(w // 30 + 1):
            if r.random() < .38: continue
            x = i * 30 + (j % 2) * 15 + r.randrange(-3, 4); y = j * 26 + r.randrange(-3, 4); a.poly([(x + 2, y + 2), (x + 15, y - 3), (x + 24, y + 7), (x + 13, y + 14), (x + 3, y + 11)], C[2]); a.poly([(x + 2, y + 2), (x + 15, y - 3), (x + 11, y + 4)], C[3]); a.poly([(x + 24, y + 7), (x + 13, y + 14), (x + 15, y + 21), (x + 25, y + 15)], C[0])
    if veins:
        for _ in range(w * h // 1500): x, y = r.randrange(12, w - 14), r.randrange(4, h - 8); a.stamp(x, y, ('.33.', '3422', '2221', '.11.'), veins)
    o = Art(w, h); o.poly(L + Q[::-1], C[1]); g = np.array(a.im); g[~o.mask()] = 0; a._set(g); return a.outlined(INK)
def rails(a, y): a.rect(0, y, a.w, 26, ROCK[1]); a.rect(0, y, a.w, 1, ROCK[2]); [a.poly([(x + 3, y + 2), (x + 13, y + 2), (x + 11, y + 11), (x, y + 11)], BEAM[1]) or a.rect(x + 3, y + 2, 10, 2, BEAM[2]) for x in range(0, a.w, 25)]; [a.rect(0, v, a.w, 2, IRON[2]) or a.rect(0, v, a.w, 1, IRON[4]) for v in (y + 3, y + 8)]

def near():
    a = Art(825, 275); base = 249
    for x, w, s, v in ((56, 92, 1, AMBER), (330, 116, 2, AMBER), (560, 80, 3, PINK), (742, 70, 5, AMBER)): t = face(w, 262, s, ROCK, v); a.put(t, x, -4)
    rails(a, base - 9); a.rect(0, base + 8, 825, 20, ROCK[1]); [a.rect(R.randrange(0, 810), R.randrange(base + 5, 270), R.randrange(3, 10), 1, ROCK[2]) for _ in range(90)]
    for x, w in ((150, 160), (450, 150), (640, 150), (-30, 80)): f = frame(w, base - 6); a.put(f, x, 0, wrap=True)
    for x0, x1 in ((300, 460), (50, 158), (596, 645)): [a.dot(q, 26 + 30 * math.sin(math.pi * (q - x0) / (x1 - x0)) + k, BEAM[3 - k]) for q in range(x0, x1) for k in (0, 1)]
    big = ((0, 44, 8), (-13, 30, 6), (13, 34, 7), (-24, 18, 5), (25, 20, 5)); small = ((0, 24, 5), (-8, 15, 4), (8, 18, 4))
    for x, y, C, s in ((96, 92, CYAN, small), (372, 66, PINK, small), (402, 150, CYAN, small), (590, 110, CYAN, small), (770, 80, PINK, small)): t = crystal(C, s); a.put(t, x, y)
    for x, t in ((20, crystal(AMBER, big)), (88, rock(40, 24, ROCK, 3)), (178, orecart(AMBER)), (250, orecart(PINK)), (356, crystal(PINK, big)), (424, rock(34, 20, ROCK, 6)), (496, orecart(AMBER)), (578, crystal(PINK, small)), (604, rock(36, 22, ROCK, 9)), (676, crystal(AMBER, big)), (744, rock(30, 18, ROCK, 8)), (790, crystal(PINK, small))): a.put(t, x, base + (3 if t.h > 30 and t.w == 68 else 4) - t.h, wrap=True)
    for x in (228, 520, 716, 10): a.put(lantern(), x, 14)
    return behind(a, '241c60', .76, .19, .1)

def mid():
    a = Art(396, 180); C = ROCK
    for x, w, s in ((0, 60, 11), (118, 74, 12), (262, 66, 13)): t = face(w, 184, s, C, CYAN); a.put(t, x, 0)
    for x, w in ((56, 70), (196, 70), (326, 70)):                          # scaffolds with walkways
        [a.rect(q, 20, 5, 160, BEAM[2]) or a.rect(q, 20, 1, 160, BEAM[4]) for q in (x, x + w - 5)]
        for y in (52, 100, 146): a.rect(x - 5, y, w + 10, 4, BEAM[3]); a.rect(x - 5, y, w + 10, 1, BEAM[4]); a.rect(x - 5, y + 4, w + 10, 1, BEAM[0]); a.line([(x + 4, y + 40), (x + w - 5, y + 6)], BEAM[1], 2); [a.rect(q, y - 10, 1, 10, BEAM[2]) for q in range(x, x + w, 11)]; a.rect(x, y - 10, w, 1, BEAM[3])
        a.put(lantern(8), x + 26, 56)
    for x, K in ((96, CYAN), (180, AMBER), (300, CYAN), (386, PINK)): t = crystal(K); a.put(t, x, 180 - t.h, wrap=True)
    a.rect(0, 174, 396, 6, C[1]); return hazy(a, '1c5c98', .50, .42)

def far():
    a = sky(ramp('141c50 162862 183674 1c4886 205c98 2874a8 3890b4 1c4c88'), (100, 122, 144, 164, 184, 204, 222)); foot = 245; C = CAVE
    G = ramp('1c4c88 2464a0 307cb0 48a0c0')
    for i in range(16): x = i * 40 + i * 13 % 17; h = 30 + i * 29 % 50; a.poly([(x - 14, 60), (x + 14, 60), (x + 1, 80 + h), (x - 1, 80 + h)], G[0]); a.poly([(x - 14, 60), (x - 2, 60), (x - 1, 80 + h)], G[1])
    ridge(a, 238, 70, [G[0], G[0], G[2]], 5, foot)
    for i in range(12): t = crystal([G[1], G[1], G[2], G[3], rgb('7cd0dc')], ((0, 30 + i * 11 % 26, 6), (-10, 20, 5), (10, 24, 5)), None); a.put(t, i * 52 - 6, foot - t.h + 2)
    ridge(a, 242, 26, [C[1], C[1], G[0]], 9, foot); a.rect(0, 0, 600, 62, C[0]); a.rect(0, foot, 600, 105, C[1]); return a
