"""Behind and beside a great waterfall: wet dark rock, ferns, foam and a rainbow."""
from draw_parts import *

R = random.Random(76)
ROCK = ramp('1c2450 34406c 50688c 7c9cac b8d8d0')
WATER = ramp('1860a4 2c90cc 5cc0e4 a8e8f4 ffffff')
MOSS = ramp('0c4454 14705c 38a054 88d050 d8f070')
SKY = ramp('3498d4 50b0dc 74c8e4 9cdce8 c0ecec dcf8ec f0fcec fcfce8')
CLOUD = ramp('b4e4f0 dcf8f8 ffffff ffffff')
STYLE = dict(ink=rgb('141440'), kind='rock', grass=ramp('145c5c 249058 5cb850 a4dc54 e4f884'), top=MOSS, body=[ramp('24305c 445880 6c88a0'), ramp('1c2450 34446c 506488'), ramp('141c44 28345c 3c4c70'), ramp('0c1034 1c2450 283460')], trim=ramp('2c4c74 4488a4 7cc8cc c4f4e8 ffffff'), wood=WOOD, cloths=(MOSS[1:], [MOSS[1], MOSS[1], MOSS[2], MOSS[3]]), spike=ramp('5068a0 88a8cc c0dcec f0fcff ffffff'), mote=rgb('ffffff'))

def crag(w, h, seed, ink=STYLE['ink']):
    """A wall of layered rock with moss on its ledges"""
    a = Art(w, h); r = random.Random(seed); y = 0; L0, R0 = 6, w - 6
    while y < h:
        n = r.randrange(14, 27); l, q = max(0, L0 + r.randrange(-6, 7)), min(w, R0 + r.randrange(-6, 7)); a.rect(l, y, q - l, n, ROCK[1]); a.poly([(l, y), (q - 4, y), (q - 12, y + n - 5), (l + 3, y + n - 5)], ROCK[2])
        x = l
        while x < q - 8: k = r.randrange(12, 26); a.poly([(x + 1, y + 1), (min(q, x + k) - 2, y + 1), (min(q, x + k) - 6, y + n // 2), (x + 3, y + n // 2)], ROCK[3]) if r.random() < .55 else None; a.line([(min(q, x + k), y), (min(q, x + k) - 3, y + n)], ROCK[0]); x += k
        a.rect(l, y + n - 2, q - l, 2, ROCK[0])
        if r.random() < .6: m = r.randrange(16, max(17, (q - l) // 2 + 17)); u = r.randrange(l, max(l + 1, q - m)); a.rect(u, y, min(m, q - u), 3, MOSS[2]); a.rect(u, y, min(m, q - u), 1, MOSS[4]); [a.rect(p, y + 3, 2, 2 + p * 7 % 7, MOSS[1 + p % 2]) for p in range(u, min(q, u + m), 3)]
        y += n
    return a.outlined(ink) if ink else a
def rope_bridge(a, x0, x1, y, dip=16):
    n = (x1 - x0) // 6
    for i in range(n + 1): t = i / n; x = x0 + (x1 - x0) * t; v = y + dip * 4 * t * (1 - t); a.rect(round(x), round(v), 5, 3, WOOD[3]); a.rect(round(x), round(v) + 2, 5, 1, WOOD[1]); a.rect(round(x) + 2, round(v) - 15, 1, 15, WOOD[1]) if i % 2 == 0 else None; a.rect(round(x), round(v) - 16, 6, 1, WOOD[4])

def near():
    a = Art(825, 275); base = 249
    for x, w, s in ((140, 130, 1), (478, 172, 2)): f = fall(w, 262, WATER, s); a.put(f, x, 0); [a.put(rock(26 + k * 7, 20, ROCK, k + s), x + 12 + k * w // 3, 60 + k * 58 + s * 10) for k in range(2)]
    for x, w, s in ((-44, 186, 3), (268, 214, 5), (646, 140, 8)): t = crag(w, 262, s); a.put(t, x, -4, wrap=True)
    rope_bridge(a, 128, 282, 112); rope_bridge(a, 470, 662, 84, 22); water(a, base - 14, 40, WATER[:4] + [WATER[4]], 4)
    for x, w, s in ((130, 156, 1), (468, 198, 2)): b = foam(w, [WATER[2], WATER[3], WATER[4]], s); a.put(b, x, base - 24)
    for x, t in ((8, bush(48, 28, MOSS, 1)), (96, fern(MOSS, 52, 28)), (290, fern(MOSS, 54, 30)), (352, rock(50, 30, ROCK, 4)), (410, bush(52, 30, MOSS, 3)), (672, fern(MOSS, 50, 28)), (724, rock(44, 26, ROCK, 6)), (756, bush(44, 26, MOSS, 7)), (62, rock(34, 20, ROCK, 9)), (448, fern(MOSS, 40, 22))): a.put(t, x, base + 5 - t.h, wrap=True)
    for i in range(20): vine(a, R.choice((R.randrange(4, 136), R.randrange(280, 470), R.randrange(660, 780))), R.randrange(0, 50), R.randrange(24, 90), MOSS)
    return behind(a, '3c6c98', .76, .19, .1)

def mid():
    a = Art(396, 156)
    for x, w, s in ((60, 60, 1), (206, 84, 2)): a.put(fall(w, 150, WATER, s), x, 8)
    for x, w, h, s in ((-60, 130, 160, 21), (110, 108, 146, 22), (280, 74, 156, 23)): t = crag(w, h, s, None); a.put(t, x, 156 - h, wrap=True)
    a.rect(0, 142, 396, 14, WATER[2]); a.rect(0, 142, 396, 1, WATER[4]); [a.put(foam(w, [WATER[2], WATER[3], WATER[4]], w), x, 132) for x, w in ((52, 78), (198, 100))]
    for i in range(9): t = bush(40, 20, MOSS, i, None); a.put(t, (i * 47) % 396, (6 if i % 2 else 136), wrap=True) if i % 2 == 0 else None
    return hazy(a, '9cdce8', .54, .43)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for x, y, w, s in ((20, 96, 130, 1), (440, 90, 140, 3), (180, 120, 90, 2)): a.put(cloud(w, s, CLOUD), x, y)
    C = ramp('68b0c4 80c0c8 a0d4d0'); ridge(a, 200, 90, ramp('88c8d8 9cd4dc bce8e4'), 5, foot)
    for x, w, t in ((60, 150, 120), (300, 190, 104), (520, 120, 134)): a.poly([(x - 10, foot), (x, t + 8), (x + 14, t), (x + w - 10, t + 4), (x + w + 14, foot)], C[1]); a.rect(x + 12, t + 1, w - 22, 3, C[2]); f = fall(w // 4, foot - t, [C[1], rgb('a4dcec'), rgb('c8f0f4'), rgb('e8fcfc'), rgb('ffffff')], x); a.put(f, x + w // 3, t + 2)
    for k, c in enumerate(('f8a4a8', 'fcd8a0', 'f4fcb0', 'a8f0c0', 'a4d8f8')):
        for d in range(200, 341): q = math.radians(d); a.rect(round(300 + (150 - k * 3) * math.cos(q)), round(250 + (150 - k * 3) * math.sin(q)), 3, 3, rgb(c))
    G = ramp('2c8c7c 48a47c 70bc84 a0d894')
    for i in range(20): t = mass(crown(46, 26, i), 46, 26, G, i, .03); a.put(t, i * 31 - 14, foot - 20 + (i * 5) % 7)
    a.rect(0, foot, 600, 105, G[0]); return a
