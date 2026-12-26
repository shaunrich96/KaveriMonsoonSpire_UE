"""The crown of the eclipse: black stone and gold above the clouds, right under the ring of light."""
from draw_parts import *

R = random.Random(99)
JET = ramp('0c0824 201848 382c70 6050a0 a08cd4')
SKY = ramp('08061c 100c30 1c1448 301c60 4c2878 703890 9c50a0 cc78ac')
CLOUD = ramp('341c64 54307c 804890 b468a4')
STYLE = dict(ink=rgb('08041c'), kind='brick', course=12, top=ramp('8c4450 d08c40 fcd050 fff098 ffffec'), body=[ramp('1c1444 302460 48387c'), ramp('140c34 241850 382c68'), ramp('0c0828 181040 281c50'), ramp('06041c 0c0828 181040')], trim=ramp('5c2080 9834a0 d85cc0 f8a0dc fff0fc'), wood=ramp('2c1848 5c2c5c a45c54 e4a850 ffec90'), cloths=(VIOLET, GOLD), spike=ramp('8c4450 d08c40 fcd050 fff098 ffffff'), mote=rgb('ffe488'))
I = STYLE['ink']

def gilded(a, seed, n):
    """Seams of gold in the black stone"""
    m = a.mask(); r = random.Random(seed)
    for _ in range(n):
        x, y = r.randrange(4, a.w - 4), r.randrange(4, a.h - 4); P = [(x, y)]
        for _ in range(5): x += r.randrange(-6, 7); y += r.randrange(3, 9); P.append((x, y))
        t = Art(a.w, a.h); t.line(P, GOLD[1], 3); t.line(P, GOLD[3]); g = np.array(t.im); g[~m] = 0; t._set(g); a.put(t, 0, 0)
    return a
def halo(r, C=GOLD):
    """A ring of flames cut from gold, as behind a throne"""
    n = 2 * r + 30; a = Art(n, n); c = n // 2
    for k in range(24): t = k * math.pi / 12; u, v = math.cos(t), math.sin(t); a.poly([(c + u * r - v * 5, c + v * r + u * 5), (c + u * (r + 13), c + v * (r + 13)), (c + u * r + v * 5, c + v * r - u * 5)], C[2 if k % 2 else 3])
    a.disc(c, c, r + 3, C[1]); a.disc(c - 1, c - 1, r + 1, C[3]); a.disc(c, c, r - 3, C[1]); g = np.array(a.im); y, x = np.mgrid[:n, :n]; g[np.hypot(x - c, y - c) < r - 5] = 0; a._set(g); [a.disc(c + r * math.cos(k * math.pi / 6), c + r * math.sin(k * math.pi / 6), 2, C[4]) for k in range(12)]; return a.outlined(I)
def shard(w, h, seed): t = gilded(rock(w, h, JET, seed, I), seed, max(1, w // 26)); f = Art(w, h * 2); f.put(t, 0, 0); b = rock(w, h, JET[:2] + JET[1:3], seed + 1, I); v = Art(b.w, b.h); v.im = b.im.transpose(Image.FLIP_TOP_BOTTOM); f.put(v, 0, h - 2); return f
def dais(w=150):
    a = Art(w, 40); [slab(a, i * 9, 28 - i * 10, w - 18 * i, 12, JET) for i in range(3)]; [a.rect(i * 9, 28 - i * 10, w - 18 * i, 2, GOLD[3]) for i in range(3)]; [a.stamp(x, 32, ('.3.', '343', '.3.'), GOLD) for x in range(6, w - 6, 12)]; return a.outlined(I)
def lotus_lamp():
    a = Art(40, 74); slab(a, 8, 66, 24, 8, JET); a.rect(17, 26, 6, 40, JET[2]); a.rect(17, 26, 2, 40, JET[4]); [a.rect(14, y, 12, 3, GOLD[3]) for y in (30, 46, 60)]; [a.poly([(20 + d, 26), (20 + d * 2.4 - 4, 14 + abs(d) * .3), (20 + d * 2.2, 8 + abs(d) * .5), (20 + d * 1.4 + 4, 26)], VIOLET[2 if d < 3 else 1]) for d in (-7, 7, -3.5, 3.5, 0)]; a = a.outlined(I); a.stamp(16, 0, ('...3....', '..343...', '..344...', '.34443..', '.34443..', '.3444433', '..3443..'), GOLD); return a

def near():
    a = Art(825, 275); base = 249; street(a, base - 8, JET[:3]); a.rect(0, base - 9, 825, 2, GOLD[2])
    for i, x in enumerate((0, 118, 300, 420, 566, 706)): t = gilded(pillar((250, 206, 250, 250, 190, 250)[i], JET, 28, GOLD, i), i, 5); a.put(t, x, base - 4 - t.h)
    for x, y, w, h, s in ((176, 34, 72, 24, 1), (356, 66, 50, 18, 2), (480, 40, 76, 26, 3), (630, 78, 60, 20, 4), (770, 50, 50, 18, 5), (128, 8, 40, 14, 6), (572, 22, 44, 16, 7)): t = shard(w, h, s); a.put(t, x, y, wrap=True)
    for x, w in ((168, 134), (614, 92), (470, 98)): t = dais(w); a.put(t, x, base - 4 - t.h)
    t = halo(44); a.put(t, 235 - t.w // 2, base - 46 - t.h); s = shrine(84, 146, 3, JET); a.put(s, 519 - s.w // 2, base - 40 - s.h)
    for x, t in ((60, lotus_lamp()), (150, lotus_lamp()), (292, lotus_lamp()), (376, lotus_lamp()), (476, lotus_lamp()), (640, lotus_lamp()), (770, lotus_lamp()), (84, crystal(VIOLET + [rgb('fce8fc')], ink=I)), (330, crystal(VIOLET + [rgb('fce8fc')], ink=I)), (672, crystal(VIOLET + [rgb('fce8fc')], ink=I))): a.put(t, x, base + 4 - t.h)
    return behind(a, '3c2468', .85, .11, 0)

def mid():
    a = Art(396, 156)
    for i in range(6): t = cloud(120, i + 3, CLOUD); a.put(t, i * 66 - 20, 156 - t.h + 8 + i % 2 * 9, wrap=True)
    for i, (x, h) in enumerate(((20, 150), (112, 104), (196, 156), (300, 124))): t = gilded(pillar(h, JET, 20, GOLD, i + 9), i + 9, 3); a.put(t, x, 156 - h)
    for x, y, w, h, s in ((60, 30, 46, 16, 11), (150, 12, 40, 14, 12), (246, 50, 54, 18, 13), (350, 24, 44, 15, 14)): a.put(shard(w, h, s), x, y, wrap=True)
    for i in range(5): t = cloud(96, i + 13, CLOUD); a.put(t, i * 80, 156 - t.h + 16, wrap=True)
    return hazy(a, '64348c', .58, .37)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    [a.dot(R.randrange(0, 600), R.randrange(60, 200), (CLOTH[1], CLOTH[3], VIOLET[3])[R.randrange(3)]) for _ in range(120)]; black_sun(a, 300, 146, 58, ramp('54246c 8c3c80 d06c80 fcb468 fff4c0'))
    for x, y, w, s in ((-10, 150, 170, 1), (410, 140, 190, 2), (120, 196, 140, 3), (300, 200, 150, 4)): a.put(cloud(w, s, CLOUD), x, y)
    for i in range(9): t = cloud(130, i + 5, CLOUD[1:] + [rgb('e49cb8')]); a.put(t, i * 72 - 40, foot - t.h + 4)
    a.rect(0, foot - 4, 600, 110, CLOUD[1]); return a
