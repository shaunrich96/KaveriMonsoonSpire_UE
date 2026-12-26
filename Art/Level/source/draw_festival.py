"""The chariot street on the last day of the festival: tall temple cars, banners, plantains at every door and drawings of rice flour on the ground."""
from draw_parts import *

R = random.Random(94)
SKY = ramp('ec6890 f47c8c f89484 fcac7c fcc478 fcd880 fce898 fcf4b8')
CLOUD = ramp('fc9c8c fcbc94 fcd8a4 fff0c4')
STONE = ramp('7c3868 b0587c dc8c88 fcbc98 ffe8bc')
STYLE = dict(ink=INK, course=10, top=ramp('a04068 d8707c fcac8c ffdca4 fffcdc'), body=[ramp('942c5c bc4868 d86c74'), ramp('6c2054 943860 b0506c'), ramp('4c1848 702c58 884060'), ramp('301038 4c1848 682850')], trim=ramp('1c5c74 1c989c 3cd0b0 a4f4c0 fcfff0'), wood=ramp('641c50 a43454 e06050 fc9c5c ffd890'), cloths=(SPICE[1], SPICE[4]), mote=rgb('fff4a8'))

def chariot(w=132, h=250):
    """A temple car: carved wooden base on solid wheels, storeys of striped cloth and a brass pot on top"""
    W = STYLE['wood']; a = Art(w, h); c = w // 2; y0 = h - 34
    for x in (24, w - 24): a.disc(x, h - 21, 21, INK); a.disc(x, h - 21, 20, W[1]); a.disc(x - 1, h - 22, 17, W[2]); a.disc(x, h - 21, 12, W[1]); [a.rect(x - 14 + k * 9, h - 36, 2, 30, W[0]) for k in range(4)]; a.disc(x, h - 21, 6, GOLD[2]); a.disc(x - 1, h - 22, 3, GOLD[4])
    slab(a, 6, y0 - 8, w - 12, 14, W); slab(a, 0, y0 - 16, w, 8, W); slab(a, 8, y0 - 34, w - 16, 18, W); [a.rect(x, y0 - 31, 10, 12, W[1]) or a.stamp(x + 2, y0 - 29, ('..3..', '.343.', '34243', '.343.', '..3..', '.222.', '22222'), GOLD) for x in range(13, w - 20, 15)]; slab(a, 2, y0 - 40, w - 4, 6, W); y = y0 - 40
    a.rect(14, y - 44, w - 28, 44, DEEP[2]); a.oval(c - 18, y - 38, 36, 44, rgb('a04c50')); a.oval(c - 10, y - 26, 20, 24, SPICE[1][1]); a.put(standing_lamp(34, tiers=2), c - 12, y - 34)
    for x in (10, 34, w - 42, w - 18): a.rect(x, y - 46, 8, 46, W[2]); a.rect(x, y - 46, 3, 46, W[4]); [a.rect(x - 1, y - q, 10, 3, GOLD[3]) for q in (6, 24, 42)]
    for x in (18, w - 30): [a.rect(x - 2 + k % 2, y - 40 + k * 3, 3, 3, (SPICE[1][2], CLOTH[2], SPICE[0][1])[k % 3]) for k in range(10)]
    y -= 44; K = (RED, SPICE[1], CLOTH, TEAL); half = c - 2
    for i in range(5):
        n = 21 - i * 2; h1 = half * .78
        for q in range(-round(half), round(half)): t = (q + half) / (2 * half); C = K[int(t * (9 - i)) % 4]; e = abs(t - .5) * 2; a.rect(c + q, y - round(n * (1 - max(0, e - .7) * 1.6)), 1, n + 1, C[2 if t < .6 else 1])
        a.rect(c - round(half) - 1, y - 2, round(half * 2) + 2, 4, GOLD[2]); a.rect(c - round(half) - 1, y - 2, round(half * 2) + 2, 1, GOLD[4]); [a.stamp(q, y + 2, ('333', '232', '.2.'), GOLD) for q in range(c - round(half), c + round(half) - 2, 5)]; y -= n; half = h1 - 1
    a.poly([(c - 13, y + 2), (c - 10, y - 10), (c + 10, y - 10), (c + 13, y + 2)], RED[2]); a.poly([(c - 13, y + 2), (c - 10, y - 10), (c - 2, y - 10), (c - 4, y + 2)], RED[3]); a.rect(c - 14, y, 28, 3, GOLD[3]); a.stamp(c - 4, y - 21, ('....4....', '...343...', '....3....', '..23432..', '.2344322.', '.2343322.', '..23322..', '...222...', '..23332..', '.2233322.', '222222211'), GOLD); return a.outlined(INK)
def house(w, h, C, D):
    """A house of the street, painted, with a plaster parapet"""
    a = Art(w, h); a.rect(0, 12, w, h - 12, C[2]); a.rect(0, 12, w // 4, h - 12, C[3]); a.rect(0, 9, w, 5, CLOTH[2]); a.rect(0, 9, w, 1, CLOTH[3]); a.rect(0, 14, w, 2, C[1]); [a.rect(x, 0, 8, 9, C[3]) or a.rect(x, 0, 8, 2, CLOTH[2]) or a.rect(x + 3, 4, 2, 5, C[1]) for x in range(3, w - 6, 15)]
    for x in range(12, w - 20, 34): a.rect(x, 28, 18, 26, INK); a.rect(x + 2, 30, 14, 22, D[2]); a.rect(x + 8, 30, 2, 22, D[1]); a.rect(x - 2, 25, 22, 4, CLOTH[2]); a.rect(x - 2, 54, 22, 3, CLOTH[2])
    a.rect(0, 66, w, 5, CLOTH[2]); a.rect(0, 71, w, 2, C[1]); c = w // 2; a.rect(c - 16, h - 56, 32, 56, INK); a.rect(c - 14, h - 54, 28, 54, D[2]); a.rect(c - 1, h - 54, 2, 54, D[0]); [a.rect(q, y, 9, 11, D[1]) for q in (c - 12, c + 3) for y in (h - 50, h - 34, h - 18)]; a.rect(c - 20, h - 60, 40, 5, CLOTH[2])
    [a.stamp(q, h - 55, ('121', '.2.', '.1.'), GREEN[1:]) for q in range(c - 16, c + 15, 4)]; a.rect(0, h - 10, w, 10, C[1]); [a.rect(x, h - 10, 5, 10, CLOTH[2]) for x in range(0, w, 11)]; return a.outlined(INK)
def rice_drawing(a, x, y, w=60):
    """A drawing of rice flour, seen at a slant"""
    for k in (1, .66, .34): P = [(x + w / 2 * k * math.cos(t * math.pi / 24) * (1 - .24 * (t % 6 // 3)), y + w / 9 * k * math.sin(t * math.pi / 24) * (1 - .24 * (t % 6 // 3))) for t in range(49)]; a.line(P, CLOTH[2] if k != .66 else SPICE[1][2])

def near():
    a = Art(825, 275); base = 249; street(a, base - 10, STONE[:3])
    P = [ramp('8c3c78 b8588c d880a0 f4b0b4'), ramp('1c6484 2c90a0 5cbcb4 a4e0c8'), ramp('a04c58 d07858 f0a868 fcd494'), ramp('54509c 7c78bc a4a4d4 d0d0e8')]
    for i, (x, w, h) in enumerate(((-38, 116, 188), (214, 104, 206), (318, 98, 176), (552, 108, 200), (660, 128, 182))): t = house(w, h, P[i % 4], (WOOD, TEAL, RED, WOOD, VIOLET)[i]); a.put(t, x, base - 6 - t.h, wrap=True)
    t = chariot(); a.put(t, 80, base + 2 - t.h); t = chariot(126, 244); a.put(t, 424, base + 2 - t.h)
    [bunting(a, x0, x1, y0, y1, 12) for x0, x1, y0, y1 in ((-60, 86, 40, 60), (206, 430, 50, 44), (544, 765, 56, 40))]
    for x, t in ((222, banana(66)), (300, banana(60)), (560, banana(66)), (640, banana(60)), (0, banana(58))): a.put(t, x - 30, base + 3 - t.h, wrap=True)
    for x in (262, 360, 610, 716, 30): rice_drawing(a, x, base + 9, 56)
    for x, t in ((206, standing_lamp(48)), (404, jar('big', GOLD)), (552, standing_lamp(48)), (684, jar('big', GOLD)), (752, standing_lamp(48)), (72, jar('big', GOLD))): a.put(t, x, base + 4 - t.h)
    return behind(a, 'c0707c', .78, .18, .05)

def mid():
    a = Art(396, 156); P = [ramp('b8588c d880a0 f0a4b0 fcc8c0'), ramp('2c90a0 5cbcb4 88d0bc b8e8d0'), ramp('d07858 f0a868 fcc88c fce4b0')]
    for i in range(6): t = house(66, 96 + i * 17 % 30, P[i % 3], WOOD); a.put(t, i * 66, 156 - t.h, wrap=True)
    t = chariot(84, 200); a.put(t, 150, -4); [bunting(a, x, x + 132, 30, 30, 9) for x in (0, 132, 264)]; return hazy(a, 'fcbc88', .50, .47)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245; a.disc(440, 180, 40, rgb('fcf0a0')); a.disc(440, 180, 33, rgb('fffce0'))
    for x, y, w, s in ((20, 104, 160, 1), (210, 132, 120, 2), (350, 94, 150, 3), (510, 150, 90, 4)): a.put(cloud(w, s, CLOUD), x, y)
    C = ramp('d05c80 e07884 f0988c fcb894 fcd8a8'); [a.put(gopuram(w, h, t, C), x, foot - h) for x, w, h, t in ((60, 92, 140, 9), (260, 70, 104, 7), (520, 74, 116, 8))]
    for i in range(20): x = i * 31 - 6; h = 16 + i * 11 % 19; a.rect(x, foot - h, 29, h, C[0]); a.rect(x, foot - h, 10, h, C[1]); a.rect(x - 1, foot - h, 31, 2, C[3]); a.rect(x + 16, foot - h + 6, 4, 5, C[4])
    r = random.Random(5)
    for i in range(7): x, y = r.randrange(20, 570), r.randrange(88, 170); K = (RED, SPICE[1], TEAL)[i % 3]; a.poly([(x, y - 8), (x + 6, y), (x, y + 8), (x - 6, y)], K[2]); a.poly([(x, y - 8), (x, y + 8), (x - 6, y)], K[3]); a.line([(x, y + 8), (x + 4, y + 14), (x + 1, y + 20)], K[1])      # kites
    a.rect(0, foot, 600, 105, C[0]); return a
