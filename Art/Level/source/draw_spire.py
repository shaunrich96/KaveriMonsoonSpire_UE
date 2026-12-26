"""The spire above the clouds, by night: pale stone, small shrines and lamp pillars, and the eclipse overhead."""
from draw_parts import *

R = random.Random(61)
MOON = ramp('3c3484 6c64b4 a4a0dc d4d4f8 ffffff')
SKY = ramp('140c40 1c1454 282070 3c308c 5848a8 8068c0 ac8cd4 d8b4e4')
CLOUDS = ramp('6c5cb4 9484d0 bcb0e8 e4dcfc')
ICE = ramp('2c4c94 3c88c4 70c8e8 c4f4fc')
STYLE = dict(ink=rgb('1c1048'), top=ramp('5c54a4 8c84cc c0bcf0 e4e4ff ffffff'), body=[ramp('3c3484 5c54a8 7c74c4'), ramp('302870 483e90 6056a4'), ramp('241c5c 342c78 443c8c'), ramp('140c3c 201850 2c2464')], trim=ramp('643878 a86478 ecb460 ffe078 fffcd4'), wood=ramp('302870 544a9c 8078c8 b4b0ec f0f0ff'), cloths=(ICE, VIOLET), mote=rgb('f0f4ff'))
SILVERGOLD = STYLE['trim']

def lamp_pillar(h):
    """A tall round pillar with rings of lamps"""
    a = Art(48, h); c = 24; C = MOON; slab(a, c - 18, h - 10, 36, 10, C); slab(a, c - 15, h - 40, 30, 30, C); a.disc(c, h - 25, 9, SILVERGOLD[1]); a.disc(c, h - 25, 8, SILVERGOLD[2]); a.disc(c - 1, h - 26, 5, SILVERGOLD[3]); a.disc(c, h - 25, 2, C[1]); [a.dot(c + round(7 * math.cos(k * math.pi / 5)), h - 25 + round(7 * math.sin(k * math.pi / 5)), SILVERGOLD[4]) for k in range(10)]; slab(a, c - 17, h - 45, 34, 5, C)
    a.rect(c - 9, 20, 18, h - 65, C[2]); a.rect(c - 9, 20, 6, h - 65, C[3]); a.rect(c - 7, 20, 1, h - 65, C[4]); a.rect(c + 4, 20, 5, h - 65, C[1])
    n = max(2, (h - 70) // 34)
    for k in range(n + 1): y = 22 + k * (h - 80) // n; a.poly([(c - 18, y), (c + 18, y), (c + 11, y + 7), (c - 11, y + 7)], C[2]); a.rect(c - 18, y, 36, 2, C[4]); a.rect(c + 4, y + 2, 11, 3, C[1]); a.oval(c - 11, y + 7, 22, 8, C[1]); a.oval(c - 11, y + 7, 17, 6, C[3])
    a.poly([(c - 10, 20), (c - 6, 8), (c + 6, 8), (c + 10, 20)], C[2]); a.poly([(c - 10, 20), (c - 6, 8), (c - 1, 8), (c - 3, 20)], C[3]); a.stamp(c - 2, 0, ('..4..', '.343.', '..2..', '.232.', '23332', '.121.', '12321'), SILVERGOLD); a = a.outlined(STYLE['ink'])
    for k in range(n + 1): y = 22 + k * (h - 80) // n; [a.stamp(q, y - 4, ('.3.', '343', '444', '.4.'), SILVERGOLD) for q in (c - 17, c - 9, c + 7, c + 16)]
    return a
def heap_of_cloud(w, seed, C=CLOUDS): t = cloud(w, seed, C); return t
def parapet(a, x0, x1, y):
    C = MOON; a.rect(x0, y - 40, x1 - x0, 40, STYLE['ink']); a.rect(x0, y - 34, x1 - x0, 30, C[1]); a.rect(x0, y - 39, x1 - x0, 6, C[3]); a.rect(x0, y - 39, x1 - x0, 1, C[4]); a.rect(x0, y - 34, x1 - x0, 1, C[0]); a.rect(x0, y - 6, x1 - x0, 6, C[2]); a.rect(x0, y - 6, x1 - x0, 1, C[4])
    for q in range(x0 + 4, x1 - 24, 30): slab(a, q, y - 31, 24, 23, C); a.disc(q + 11.5, y - 20, 8, C[1]); a.disc(q + 11.5, y - 20, 6, SILVERGOLD[1]); a.disc(q + 11, y - 21, 4, SILVERGOLD[3]); a.disc(q + 11.5, y - 20, 1, C[1])
    for q in range(x0, x1, 15): a.stamp(q + 3, y - 48, ('...4...', '..343..', '.33332.', '3333322', '3333321', '.33321.', '3333321', '2222211'), C)
def flag(C, seed):
    a = Art(64, 26)
    for x in range(60): y = 5 + round(3 * math.sin(x / 8 + seed) * x / 40); h = max(2, 13 - x // 5); a.rect(x, y, 1, h, C[2 if math.sin(x / 8 + seed + .8) > -.2 else 1]); a.dot(x, y, C[3])
    return a.outlined(STYLE['ink'])

def near():
    a = Art(825, 275); base = 249; parapet(a, 0, 825, base - 4); street(a, base - 6, ramp('5048a0 7c74c4 a8a4e4'))
    for i, x in enumerate((70, 372, 610)): s = shrine((104, 88, 112)[i], (176, 150, 184)[i], (4, 3, 4)[i], MOON, True, SILVERGOLD, .28); f = flag((ICE, VIOLET, ICE)[i], i); a.rect(x + s.w // 2, base - s.h - 14, 1, 16, SILVERGOLD[2]); a.put(f, x + s.w // 2 + 1, base - s.h - 16); a.put(s, x, base + 1 - s.h)
    for x, h in ((4, 236), (250, 214), (520, 232), (752, 206)): p = lamp_pillar(h); a.put(p, x, base + 2 - p.h, wrap=True)
    for x, w, s in ((186, 74, 1), (306, 60, 2), (468, 66, 3), (706, 72, 4), (790, 70, 5), (50, 50, 6)): t = heap_of_cloud(w, s); a.put(t, x, base + 6 - t.h, wrap=True)
    for x, t in ((222, standing_lamp(40, SILVERGOLD)), (580, standing_lamp(40, SILVERGOLD)), (488, jar('big', SILVERGOLD)), (354, jar('big', ICE + [rgb('ffffff')]))): a.put(t, x, base + 4 - t.h)
    return behind(a, '4838a0', .80, .16, .08)

def mid():
    a = Art(396, 156); C = MOON
    for x, w, h, t in ((10, 70, 132, 6), (146, 56, 104, 5), (262, 80, 150, 7)): g = gopuram(w, h, t, [C[0], C[1], C[2], C[3], C[4]]); a.put(g, x, 156 - h, wrap=True)
    for i in range(9): t = cloud(96, i + 20, CLOUDS); a.put(t, i * 44 - 20, 156 - t.h + 6 + i * 5 % 11 - 12, wrap=True)
    a.rect(0, 146, 396, 10, CLOUDS[3]); return hazy(a, '7c6cc4', .56, .42)

def far():
    a = sky(SKY, (100, 124, 146, 166, 186, 204, 220)); foot = 245; r = random.Random(4)
    for _ in range(130): x, y = r.randrange(0, 600), int(r.random() ** 1.3 * 190); a.dot(x, y, rgb('d4d0ff')); (r.random() < .2) and a.stamp(x - 1, y - 1, ('.0.', '010', '.0.'), [rgb('9488dc'), (255, 255, 255)])
    for k, c in ((44, '4c3c9c'), (38, '8468c8'), (34, 'f0d0f0'), (32, 'ffffff')): a.disc(420, 128, k, rgb(c))
    a.disc(422, 129, 31, rgb('100830'))
    for x, y, w, s in ((40, 128, 140, 1), (240, 156, 100, 2), (500, 170, 110, 6)): a.put(cloud(w, s, ramp('3c3090 5444a8 7060bc 9080d0')), x, y)
    F = ramp('4c3ca0 6454b4 8474c8 a494dc ccc0f4')
    for x, h in ((110, 120), (300, 96), (520, 130)): g = gopuram(round(h * .58), h, 8, F); a.put(g, x, foot - h + 10)
    for i in range(12): t = cloud(130, i + 3, ramp('6454b4 8878cc b0a0e0 d8ccf4')); a.put(t, i * 54 - 40, foot - t.h + 10 + i * 7 % 9)
    a.rect(0, foot + 6, 600, 99, rgb('d8ccf4')); return a
