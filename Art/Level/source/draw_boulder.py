"""A kingdom of round granite boulders at sunset, with pillared halls between them."""
from draw_parts import *

R = random.Random(83)
GRANITE = ramp('5c2c5c a04c60 dc7c5c fcb468 ffe898')
SHADE = ramp('3c2058 743c64 b06068 dc9470 fcc88c')
SKY = ramp('5c4cac 8460b0 ac74b0 d488a4 f09c90 fcb87c ffd47c ffec94')
CLOUD = ramp('e88c98 fcb090 ffd498 fff4c0')
GREENS = ramp('2c3860 34685c 70984c b8c454 f0e888')
STYLE = dict(ink=INK, kind='rock', top=ramp('8c4464 c46c5c f0a864 ffd884 fff8c8'), body=[ramp('6c345c a45464 cc785c'), ramp('542858 844060 a85c60'), ramp('381c4c 602c58 844464'), ramp('241040 381c4c 543058')], trim=ramp('5c2c5c a85054 ec9048 fcd45c fffcc0'), wood=ramp('4c2454 84405c bc6858 ec9c60 fcd48c'), cloths=(RED, SPICE[1]), mote=rgb('ffe8a0'))

def boulder(w, h, seed, C=GRANITE, ink=INK):
    """A huge round stone: smooth, in broad curved bands of light, with one or two cracks"""
    a = Art(w, h); r = random.Random(seed); y, x = np.mgrid[:h, :w]; u, v = (x - w / 2 + .5) / (w / 2), (y - h / 2 + .5) / (h / 2); p = r.uniform(2.2, 2.9); m = np.abs(u) ** p + np.abs(v) ** p < 1; s = -u * .55 - v * .8 + r.uniform(-.06, .06); [a.tint(m & (s > k), c) for k, c in ((-9, C[1]), (-.35, C[2]), (.34, C[3]), (.80, C[4]))]
    for _ in range(2): q = w * r.uniform(.3, .75); P = [(q + r.uniform(-1, 1) * w * .08 * k, h * (.12 + k * .17)) for k in range(r.randrange(3, 5))]; a.line(P, C[1]); a.line([(i + 1, j) for i, j in P], C[4])
    for _ in range(w * h // 700): i, j = r.randrange(4, w - 8), r.randrange(4, h - 4); m[j, i] and m[j, i + 5] and a.rect(i, j, r.randrange(2, 6), 1, C[1] if s[j, i] < .2 else C[2])
    g = np.array(a.im); g[~m] = 0; a._set(g); return a.outlined(ink) if ink else a
def hall(w=150, h=104, C=SHADE):
    """An open hall: a thick flat roof on carved pillars"""
    a = Art(w + 8, h); a.rect(8, 18, w - 8, h - 24, DEEP[2]); a.rect(8, 18, w - 8, 9, DEEP[1]); n = max(3, w // 40)
    for i in range(n): x = 8 + round((w - 22) * i / (n - 1)); slab(a, x, 18, 11, h - 24, C); slab(a, x - 3, 18, 17, 5, C); [slab(a, x - 2, y, 15, 9, C) for y in (h // 2 - 4, h - 20)]; a.rect(x + 3, h // 2 - 1, 4, 3, C[4])
    slab(a, 0, 8, w + 8, 10, C); a.rect(3, 4, w + 2, 4, C[3]); a.rect(3, 4, w + 2, 1, C[4]); slab(a, 2, h - 6, w + 4, 6, C); [a.rect(x, 0, 5, 4, C[2]) for x in range(8, w, 15)]; return a.outlined(INK)
def wheel_car():
    """A small shrine cut from one stone, on stone wheels"""
    a = Art(104, 150); s = shrine(70, 112, 3, GRANITE); a.put(s, 10, 8); slab(a, 4, 118, 96, 12, GRANITE)
    for x in (24, 80): a.disc(x, 132, 17, INK); a.disc(x, 132, 16, GRANITE[2]); a.disc(x - 1, 131, 13, GRANITE[3]); a.disc(x, 132, 11, GRANITE[1]); [a.line([(x, 132), (x + 12 * math.cos(k * math.pi / 4), 132 + 12 * math.sin(k * math.pi / 4))], GRANITE[3], 2) for k in range(8)]; a.disc(x, 132, 4, GRANITE[4])
    return a.outlined(INK)
def scrub(seed): return bush(36, 20, GREENS, seed)

def near():
    a = Art(825, 275); base = 249; a.rect(0, base - 8, 825, 40, SHADE[2]); a.rect(0, base - 8, 825, 1, SHADE[4]); [a.rect(R.randrange(0, 800), R.randrange(base - 6, 272), R.randrange(6, 24), 1, SHADE[R.choice((1, 3))]) for _ in range(90)]
    for x, y, w, h, s in ((-46, 96, 172, 156, 1), (24, 26, 108, 84, 2), (218, 150, 130, 104, 3), (268, 74, 104, 88, 4), (452, 128, 178, 126, 5), (430, 52, 118, 88, 6), (552, 66, 88, 72, 7), (738, 166, 96, 86, 9)): t = boulder(w, h, s); a.put(t, x, y, wrap=True)
    for x, t in ((116, hall(112, 96)), (340, wheel_car()), (632, hall(118, 108))): a.put(t, x, base + 1 - t.h)
    t = boulder(120, 70, 12); a.put(t, 632, base + 3 - 108 - 62)
    for x, t in ((96, scrub(1)), (200, scrub(2)), (330, scrub(3)), (450, jar('big', CLAY)), (596, scrub(4)), (760, scrub(5)), (4, jar('big', CLAY)), (236, standing_lamp(44)), (724, tuft(GREENS, 7, 14, 3)), (300, tuft(GREENS, 7, 13, 5)), (520, tuft(GREENS, 8, 14, 6))): a.put(t, x, base + 4 - t.h)
    return behind(a, '7c5078', .77, .18, .06)

def mid():
    a = Art(396, 156)
    for x, y, w, h, s in ((-30, 66, 120, 96, 1), (20, 22, 80, 56, 2), (120, 86, 96, 72, 3), (208, 58, 126, 104, 4), (250, 12, 78, 56, 5), (318, 96, 80, 62, 6), (150, 52, 54, 40, 7)): t = boulder(w, h, s + 20, GRANITE, None); a.put(t, x, y, wrap=True)
    for x, w in ((86, 66), (182, 40), (330, 58)): t = hall(w, 54); a.put(t, x, 156 - t.h, wrap=True)
    return hazy(a, 'f0a890', .56, .42)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245; a.disc(210, 190, 38, rgb('fff0a0')); a.disc(210, 190, 31, rgb('fffcd8'))
    for x, y, w, s in ((40, 110, 140, 1), (280, 130, 110, 2), (440, 104, 140, 3), (150, 164, 90, 4), (520, 170, 90, 6)): a.put(cloud(w, s, CLOUD), x, y)
    C = ramp('b86488 d4808c ec9c88 fcb888 ffd49c'); D = ramp('843c74 a4507c c46c7c e08c7c f8b484')
    for K, n, b, k in ((C, 26, 236, 1), (D, 30, 250, 2)):
        r = random.Random(k)
        for i in range(n): x = i * 600 // n + r.randrange(-8, 9); m = 1 + 1.3 * abs(math.sin(i * .5 + k)); w = round(r.uniform(26, 44) * m ** .5); h = round(w * r.uniform(.6, .85)); [a.put(boulder(max(8, w - q * 9), max(6, h - q * 7), i + q * 50, K, None), x + q * 5, b - h - q * h * .62) for q in range(round(m * 1.6), -1, -1)]
    g = gopuram(56, 92, 7, D); a.put(g, 380, foot - 92); a.rect(0, foot, 600, 105, D[0]); return a
