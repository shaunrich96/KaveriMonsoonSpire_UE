"""The bed of the Kaveri, where the river has gone: cracked mud, boats on their sides, bathing steps that lead to nothing, a black sun."""
from draw_parts import *

R = random.Random(98)
MUD = ramp('3c2444 6c4450 9c6c60 cca078 f0d0a0')
OLD = ramp('342444 5c4454 88686c b49888 dcc8a8')
SKY = ramp('1c1034 341440 541c48 7c2c4c a4444c c86450 e08c5c f0b474')
CLOUD = ramp('441844 6c284c 944050 c06054')
STYLE = dict(ink=INK, kind='rock', frieze=False, top=ramp('5c3c4c 98705c d0a470 f0d094 fff4c8'), body=[ramp('4c3048 745054 946c60'), ramp('3c2440 5c3c4c 785450'), ramp('281834 442c44 5c3c4c'), ramp('180c28 281834 3c2440')], trim=ramp('1c3c5c 2c7484 50b0a8 a0e4c8 f0fff0'), wood=OLD, cloths=(TEAL, [TEAL[0], TEAL[0], TEAL[1], TEAL[2]]), mote=rgb('70e4e0'))

def cracks(a, y0, y1, C, seed):
    """Dried mud in plates that get wider towards us"""
    r = random.Random(seed); y = y0; h = 4
    while y < y1:
        a.rect(0, y, a.w, h, C[1]); a.rect(0, y, a.w, 1, C[2]); x = -r.randrange(0, 20)
        while x < a.w: n = r.randrange(3 * h, 7 * h); a.rect(x + 1, y + 1, n - 2, h - 2, C[2 if r.random() < .5 else 1]); a.rect(x + 1, y + 1, n - 2, 1, C[3]); a.line([(x, y), (x + r.choice((-2, 2)), y + h)], C[0]); x += n
        y += h; h += 2
def wreck(w=176, seed=0):
    """A river boat on its side, some planks gone so that the ribs show"""
    a = Art(w, 96); W = OLD; P = [(0, 30), (12, 58), (40, 80), (w - 44, 84), (w - 12, 62), (w - 1, 22), (w - 22, 44), (w - 60, 54), (52, 52), (20, 42)]; a.poly(P, W[1]); r = random.Random(seed)
    for k in range(4): t = k / 4; L = [(6 + 34 * t, 40 + 38 * t), (46, 60 + 21 * t), (w - 50, 61 + 20 * t), (w - 7 - 30 * t, 42 + 34 * t)]; a.line(L, W[3 - k // 2], 6); a.line([(x, y - 3) for x, y in L], W[4 - k // 2]); a.line([(x, y + 3) for x, y in L], W[0])
    for x in range(58, w - 60, 18): a.rect(x, 58, 14, 18, DEEP[1]) if r.random() < .45 else None; a.line([(x, 50), (x + 3, 80)], W[4], 3)
    a.line([(0, 30), (20, 42), (52, 52), (w - 60, 54), (w - 22, 44), (w - 1, 22)], W[4], 3); a.line([(w // 2, 54), (w // 2 + 26, 0)], W[1], 5); a.line([(w // 2, 54), (w // 2 + 25, 0)], W[3], 2); a.poly([(w // 2 + 22, 6), (w // 2 - 22, 22), (w // 2 - 8, 30), (w // 2 - 14, 40), (w // 2 + 12, 36)], CLOTH[1]); a.poly([(w // 2 + 22, 6), (w // 2 - 22, 22), (w // 2 - 12, 26), (w // 2 + 16, 18)], CLOTH[2]); a.disc(16, 40, 4, CLOTH[2]); a.disc(17, 40, 2, INK); return a.outlined(INK)
def steps(w=190, h=120):
    """Bathing steps with a small shrine on top, its lamp gone out"""
    a = Art(w, h + 90); y0 = 90; n = h // 10
    for i in range(n): L = 30 - i * 30 // n; W = w - 2 * L; slab(a, L, y0 + i * 10, W, 10, OLD); a.rect(L, y0 + i * 10 + 7, W, 3, OLD[1]); [a.rect(x, y0 + i * 10 + 1, 1, 8, OLD[1]) for x in range(L + 12 + i % 2 * 13, L + W - 4, 27)]
    a = a.outlined(INK); t = shrine(70, 92, 3, OLD, False); a.put(t, w // 2 - t.w // 2, y0 + 3 - t.h); return a
def bones():
    """What is left of a great fish"""
    a = Art(96, 34); C = CLOTH; a.line([(20, 22), (84, 24)], C[2], 3); [a.line([(x, 23), (x + 5, 23 - h)], C[2], 2) or a.line([(x, 23), (x + 5, 23 + h // 2)], C[1], 2) for x, h in ((28, 13), (36, 17), (44, 18), (52, 17), (60, 14), (68, 10))]; a.poly([(82, 24), (95, 10), (92, 24), (95, 33)], C[1]); a.poly([(0, 24), (8, 13), (22, 12), (26, 24), (18, 31), (6, 30)], C[2]); a.poly([(0, 24), (8, 13), (22, 12), (10, 20)], C[3]); a.disc(14, 20, 2, INK); a.line([(1, 26), (10, 26)], C[0]); return a.outlined(INK)
def puddle(a, x, y, w): a.oval(x - 2, y - 1, w + 4, w // 5 + 3, MUD[0]); a.oval(x, y, w, w // 5, TEAL[1]); a.oval(x + 3, y + 1, w * 2 // 3, w // 8, TEAL[2]); a.rect(x + w // 4, y + 2, w // 4, 1, TEAL[3])
def dry(seed): t = tuft(MUD, 7, 18, seed); return t

def near():
    a = Art(825, 275); base = 249; a.poly([(0, base - 30), (120, base - 22), (260, base - 34), (420, base - 20), (560, base - 32), (700, base - 22), (824, base - 30), (824, 274), (0, 274)], MUD[1]); a.line([(0, base - 30), (120, base - 22), (260, base - 34), (420, base - 20), (560, base - 32), (700, base - 22), (824, base - 30)], MUD[3]); cracks(a, base - 14, 275, MUD, 3)
    for x, t in ((186, steps(196, 112)), (610, steps(170, 96))): a.put(t, x, base - 6 - t.h)
    for x, t in ((16, wreck(176, 1)), (410, wreck(190, 2))): a.put(t, x, base + 2 - t.h)
    for x, y, w in ((210, base - 6, 60), (560, base - 4, 46), (740, base - 5, 54)): puddle(a, x, y, w)
    for x, t in ((286, bones()), (700, bones()), (190, jar('big', CLAY)), (392, rock(38, 24, OLD, 2)), (600, jar('round', CLAY)), (790, rock(44, 28, OLD, 5)), (4, dry(1)), (376, dry(2)), (580, dry(3)), (668, dry(4))): a.put(t, x, base + 5 - t.h, wrap=True)
    return behind(a, '64344c', .80, .16, .05)

def mid():
    a = Art(396, 156); cracks(a, 116, 156, MUD, 9)
    for x, t, y in ((-10, steps(150, 60), 124), (250, steps(130, 50), 122), (130, wreck(130, 5), 140)): a.put(t, x, y - t.h, wrap=True)
    for i in range(7): p = i * 58 + 20; a.rect(p, 84, 3, 44, OLD[1]); a.rect(p, 84, 1, 44, OLD[3])
    return hazy(a, 'b05c50', .52, .43)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245; black_sun(a, 300, 148, 36)
    for x, y, w, s in ((-10, 116, 160, 1), (390, 108, 180, 2), (120, 176, 110, 3), (430, 178, 110, 4)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 226, 34, ramp('8c3c4c a04c50 bc6454'), 4, foot); ridge(a, 238, 20, ramp('642c48 783848 984c50'), 9, foot); C = ramp('4c2044 642c48 7c3c4c 9c5454 c0745c')
    for x, w, h, t in ((40, 50, 74, 5), (490, 60, 88, 6)): g = gopuram(w, h, t, C); a.put(g, x, foot - h)
    a.rect(0, 232, 600, 13, rgb('a8644c')); [a.rect(R.randrange(0, 590), R.randrange(233, 244), R.randrange(6, 20), 1, rgb(R.choice(('7c4448', 'd08c60')))) for _ in range(70)]; a.rect(0, foot, 600, 105, rgb('7c4448')); return a
