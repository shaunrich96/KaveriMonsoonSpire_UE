"""A shore temple under the sea: carved stone among coral, weeds and shafts of light."""
from draw_parts import *

R = random.Random(77)
STONE = ramp('143c6c 28688c 4c9ca4 88ccb4 d0f4cc')
CORAL = [ramp('8c1c5c d03c68 fc7078 ffb49c'), ramp('a04028 e87c30 ffb448 ffe88c'), ramp('4c2c98 8450cc bc84f0 ecc4ff'), ramp('0c7078 14a88c 54e0a0 c4ffc4')]
WEED = ramp('0c4454 107858 34b058 98e45c')
SKY = ramp('3cc4d8 2cacd0 2094c4 1c7cb4 1864a0 14508c 104078 0c3468')
STYLE = dict(ink=rgb('081c48'), top=ramp('246c8c 4498a0 80d0b8 c8f8cc f8ffe4'), body=[ramp('143c6c 246088 3c8498'), ramp('103060 1c4c78 2c688c'), ramp('0c2450 183c68 245078'), ramp('08183c 102c58 183c68')], trim=ramp('7c3444 c46434 f4a030 ffd850 fff8b8'), wood=ramp('4c2c98 8450cc bc84f0 ecc4ff ffffff'), cloths=(CORAL[0], CORAL[3]), spike=ramp('a02858 f05878 ffa0a0 ffe0d0 ffffff'), mote=rgb('c8fcff'))
I = STYLE['ink']

def branch_coral(C, h, seed):
    a = Art(h + 16, h + 4); r = random.Random(seed)
    def go(x, y, d, n, w):
        if n < 1 or w < 1: a.disc(x, y, 2, C[3]); return
        u, v = x + math.cos(d) * n, y + math.sin(d) * n; a.line([(x, y), (u, v)], C[1], w); a.line([(x - 1, y), (u - 1, v)], C[2], max(1, w - 2)); [go(u, v, d + s * r.uniform(.3, .6), n * .72, w - 2) for s in (-1, 1)]
    go(a.w / 2, h + 3, -math.pi / 2, h * .32, 7); return a.outlined(I)
def fan(C, w, h):
    a = Art(w, h); c = w // 2; a.poly([(c - 2, h), (2, h * .4), (w * .2, 6), (c, 0), (w * .8, 6), (w - 2, h * .4), (c + 2, h)], C[1])
    for k in range(9): t = k / 8; a.line([(c, h - 2), (3 + (w - 6) * t, h * .42 - math.sin(math.pi * t) * h * .38)], C[2 if k % 2 else 3])
    for s in (.35, .6, .85): a.line([(c + (q / 8 - .5) * w * s, h - h * s * (.62 + .36 * math.sin(math.pi * q / 8))) for q in range(9)], C[0])
    return a.outlined(I)
def weed(h, seed):
    a = Art(34, h); r = random.Random(seed)
    for k in range(4): x = 6 + k * 7; n = h * r.uniform(.6, 1); [a.rect(round(x + 3 * math.sin(i / 7 + k)), h - i, 4 if i < n * .7 else 2, 1, WEED[1 + (i // 6 + k) % 2]) or (i % 6 == 0 and a.rect(round(x + 3 * math.sin(i / 7 + k)) - 1, h - i, 2, 1, WEED[3])) for i in range(int(n))]
    return a.outlined(I)
def fish(C, w=18): a = Art(w + 6, w * 2 // 3); h = a.h; a.oval(0, 1, w, h - 2, C[1]); a.oval(1, 1, w - 4, h // 2, C[2]); a.poly([(w - 3, h // 2), (w + 5, 1), (w + 5, h - 2)], C[1]); a.rect(w // 2, 2, 2, h - 4, C[3]); a.disc(4, h // 2 - 1, 1, CLOTH[3]); a.dot(4, h // 2 - 1, I); return a.outlined(I)
def urn(): return jar('big', ramp('1c4c6c 387c84 68b09c b0e4b8 ecffdc'))

def near():
    a = Art(825, 275); base = 249; SAND_ = ramp('28688c 50a0a0 90d0b0 d0f0c4'); a.rect(0, base - 14, 825, 40, SAND_[1]); a.rect(0, base - 14, 825, 1, SAND_[3]); [a.rect(R.randrange(0, 800), R.randrange(base - 12, 272), R.randrange(6, 20), 1, SAND_[R.choice((0, 2, 2))]) for _ in range(110)]
    for i, (x, h) in enumerate(((14, 236), (182, 236), (350, 150), (520, 236), (688, 236))): p = pillar(h, STONE, 28, seed=i); a.put(p, x, base - 6 - p.h)
    beam(a, 0, 0, 236, STONE); beam(a, 506, 0, 319, STONE); [a.rect(236 + i * 6, 0, 6, 18 - i * 5, STONE[1]) for i in range(3)]; [a.rect(500 - i * 6, 0, 6, 18 - i * 5, STONE[1]) for i in range(3)]
    for x, t in ((78, shrine(80, 130, 3, STONE, False)), (404, shrine(96, 156, 4, STONE, False)), (586, shrine(74, 116, 3, STONE, False))): a.put(t, x, base - 4 - t.h)
    for x, t in ((60, branch_coral(CORAL[0], 46, 1)), (166, fan(CORAL[2], 50, 46)), (236, weed(80, 1)), (268, branch_coral(CORAL[1], 60, 2)), (330, weed(56, 2)), (380, branch_coral(CORAL[3], 40, 3)), (506, fan(CORAL[0], 56, 52)), (560, weed(70, 3)), (664, branch_coral(CORAL[1], 44, 4)), (736, weed(96, 4)), (766, branch_coral(CORAL[2], 58, 5)), (140, urn()), (490, urn()), (316, rock(36, 20, STONE, 5)), (712, urn()), (2, weed(64, 6))): a.put(t, x, base + 4 - t.h, wrap=True)
    for i, (x, y) in enumerate(((250, 70), (276, 82), (300, 64), (322, 90), (120, 60), (470, 40), (640, 78), (662, 66), (760, 90))): a.put(fish((CORAL[1], CORAL[1], CORAL[1], CORAL[1], CORAL[0], CORAL[2], CORAL[3], CORAL[3], CORAL[0])[i], 14 + i % 3 * 3), x, y)
    return behind(a, '1c5c98', .76, .20, .06)

def mid():
    a = Art(396, 156); C = STONE
    for x, w, h, t in ((14, 78, 124, 5), (150, 104, 152, 7), (300, 64, 98, 4)): g = gopuram(w, h, t, C); a.put(g, x, 152 - h, wrap=True)
    for x, k in ((96, 0), (128, 2), (262, 1), (372, 3)): t = branch_coral(CORAL[k], 50, k + 9); a.put(t, x, 156 - t.h, wrap=True)
    for i in range(7): t = weed(50 + i * 13 % 50, i + 20); a.put(t, i * 58, 156 - t.h, wrap=True)
    a.rect(0, 148, 396, 8, C[2]); a.rect(0, 148, 396, 1, C[4]); return hazy(a, '3894c4', .50, .46)

def far():
    a = sky(SKY, (70, 100, 128, 154, 180, 204, 226)); foot = 245
    for x, w, s in ((60, 40, 80), (170, 26, 70), (290, 52, 96), (430, 30, 76), (520, 44, 90)):    # shafts of light
        t = Art(600, 260); t.poly([(x, 0), (x + w, 0), (x + w - s, 250), (x - s - w // 2, 250)], (255, 255, 255)); m = np.asarray(t.im)[..., 3] > 0; g = np.array(a.im); q = np.zeros((350, 600), bool); q[:260] = m; keep = {rgb(c): rgb(d) for c, d in zip('3cc4d8 2cacd0 2094c4 1c7cb4 1864a0 14508c 104078'.split(), '6ce0e4 4cc4dc 34acd4 2890c0 2074ac 185c98 144884'.split())}; a.swap(q, keep)
    ridge(a, 224, 60, ramp('18609c 1c6ca4 2c84b0'), 5, foot); F = ramp('145488 1c689c 2c80ac 449cbc 70c0c8')
    for x, h in ((80, 100), (260, 124), (470, 110)): g = gopuram(round(h * .62), h, 7, F); a.put(g, x, foot - h + 6)
    ridge(a, 242, 26, ramp('104880 14548c 2070a0'), 9, foot); a.rect(0, foot, 600, 105, rgb('0c3468'))
    for i in range(16): x, y = R.randrange(20, 580), R.randrange(100, 210); a.rect(x, y, 5, 2, rgb('80dce0')); a.dot(x + 5, y - 1, rgb('80dce0')); a.dot(x + 5, y + 2, rgb('80dce0'))
    return a
