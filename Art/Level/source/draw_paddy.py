"""Terraces of young rice below the hills, on a bright morning after rain."""
from draw_blocks import coconuts
from draw_parts import *

R = random.Random(71)
RICE = ramp('1c5458 2c8450 5cb838 a8e040 ecf87c')
MUD = ramp('54304c 84504c b47850 dca868 f8d898')
STRAW = ramp('6c3c50 a86848 dca048 f8d068 fff4a8')
WATER = ramp('3070a8 48a0cc 80ccdc c4ecec f8ffff')
SKY = ramp('349cd8 50b0e0 74c4e8 9cd8ec c0e8ec dcf4ec f4fce8 fffcdc')
CLOUD = ramp('b4e0f0 dcf4f8 ffffff ffffff')
STYLE = dict(ink=INK, kind='earth', grass=ramp('2c6c50 4c9c48 84c43c b8dc50 e8f48c'), top=RICE, body=[ramp('7c4850 a87050 c4905c'), ramp('643c50 885854 a07058'), ramp('482c4c 6c4454 84585c'), ramp('301c44 482c4c 5c3c54')], trim=STRAW, wood=MUD, cloths=(RICE[1:], [RICE[1], RICE[1], RICE[2], RICE[3]]), spike=ramp('74683c a8a448 dcd46c fcf4a8 ffffe0'), crusher=coconuts, mote=rgb('f4ffc0'))

def terrace(a, y, h, seed, x0=0, x1=None):
    """One step of a hillside field: an earth bank, a sheet of water and rows of young rice"""
    x1 = x1 or a.w; r = random.Random(seed); a.rect(x0, y, x1 - x0, h, WATER[2]); a.rect(x0, y, x1 - x0, 1, WATER[4]); [a.rect(r.randrange(x0, x1 - 12), y + r.randrange(1, max(2, h - 8)), r.randrange(5, 13), 1, WATER[3 if k % 2 else 1]) for k in range((x1 - x0) // 14)]
    for row in range(max(1, (h - 7) // 6)):
        for x in range(x0 + 2 + row * 4, x1 - 6, 9): v = y + 1 + row * 6; a.stamp(x, v - 4, ('3...3', '.3.3.', '.232.', '..2..', '..1..'), RICE)
    a.rect(x0, y + h - 6, x1 - x0, 6, MUD[2]); a.rect(x0, y + h - 6, x1 - x0, 2, RICE[3]); a.rect(x0, y + h - 1, x1 - x0, 1, MUD[0]); [a.rect(q, y + h - 5, 3, 2 + q % 3, RICE[2]) for q in range(x0, x1, 7)]

def farmhouse(w=112):
    a = Art(w + 24, 92); x = 12; a.rect(x + 6, 46, w - 12, 46, PLASTER[3]); a.rect(x + 6, 46, w - 12, 9, PLASTER[1]); a.rect(x + 6, 80, w - 12, 12, RED[1]); a.rect(x + 6, 80, w - 12, 1, CLOTH[3]); [a.rect(q, 82, 4, 8, CLOTH[2]) for q in range(x + 10, x + w - 12, 9)]
    a.rect(x + w // 2 - 11, 55, 22, 37, INK); a.rect(x + w // 2 - 9, 57, 18, 35, WOOD[2]); a.rect(x + w // 2, 57, 1, 35, WOOD[0]); a.rect(x + w // 2 - 9, 57, 18, 3, GOLD[2])
    for q in (x + 14, x + w - 34): a.rect(q, 58, 20, 15, INK); a.rect(q + 2, 60, 16, 11, BLUE[1]); [a.rect(q + k, 60, 1, 11, BLUE[3]) for k in (5, 9, 13)]
    for q in (x + 2, x + w // 3 - 2, x + 2 * w // 3 - 2, x + w - 7): a.put(post(48), q, 44)
    roof(a, x + 26, x + w - 26, 12, 44, 30, False); return a.outlined(INK)
def haystack(): a = lumps([(26, 34, 17), (16, 44, 14), (38, 44, 14), (27, 20, 10)], 54, 56, STRAW[1:]); r = random.Random(3); [a.rect(r.randrange(8, 44), r.randrange(14, 52), 1, 5, STRAW[r.choice((1, 3, 4))]) for _ in range(50)]; a.rect(26, 2, 2, 12, WOOD[2]); g = np.array(a.im); g[54:] = 0; a._set(g); return a.outlined(INK)
def scarecrow():
    """Straw arms, a shirt and a painted pot for a head: it keeps the evil eye off the field"""
    a = Art(50, 78); a.rect(24, 20, 3, 58, WOOD[2]); a.rect(2, 32, 46, 3, WOOD[3]); a.poly([(8, 29), (42, 29), (42, 39), (35, 38), (37, 60), (14, 60), (16, 38), (8, 39)], RED[2]); a.poly([(32, 29), (42, 29), (42, 39), (35, 38), (37, 60), (31, 60)], RED[1]); a.rect(14, 46, 23, 2, GOLD[3]); a.disc(25, 17, 10, CLAY[1]); a.disc(24, 16, 9, CLAY[2]); a.disc(21, 13, 4, CLAY[3]); a.rect(20, 5, 11, 3, CLAY[3])
    for q in (20, 28): a.disc(q, 16, 2, CLOTH[3]); a.dot(q, 16, INK)
    a.line([(18, 22), (22, 24), (28, 24), (32, 22)], CLOTH[3]); [a.line([(q, 34), (q + d, 40)], STRAW[3]) for q in (4, 44) for d in (-2, 0, 2)]; return a.outlined(INK)
def egret(): a = Art(20, 26); W = ramp('9cb4d4 dce8f4 ffffff'); a.oval(5, 10, 13, 8, W[1]); a.oval(5, 10, 10, 6, W[2]); a.line([(6, 13), (4, 8), (7, 3)], W[2], 2); a.rect(1, 3, 5, 1, GOLD[2]); a.dot(6, 3, INK); a.rect(10, 18, 1, 8, WOOD[1]); a.rect(13, 18, 1, 7, WOOD[1]); return a.outlined(INK)
def buffalo():
    a = Art(70, 42); C = ramp('2c2048 443860 645884 9088ac'); a.oval(10, 8, 48, 24, C[1]); a.oval(10, 8, 42, 18, C[2]); a.oval(18, 9, 24, 7, C[3]); [a.rect(x, 26, 6, 16, C[1]) for x in (16, 26, 42, 50)]; a.oval(48, 10, 18, 15, C[1]); a.oval(49, 10, 14, 11, C[2]); a.rect(60, 18, 7, 6, C[3]); a.dot(60, 15, CLOTH[3]); a.line([(54, 10), (46, 4), (38, 6)], CLOTH[1], 2); a.line([(60, 10), (66, 3), (62, 1)], CLOTH[1], 2); a.line([(11, 14), (6, 28)], C[0], 2); return a.outlined(INK)

def near():
    a = Art(825, 275); base = 249; terrace(a, base - 14, 18, 1); terrace(a, base + 4, 22, 2)
    for x, t in ((60, farmhouse()), (470, farmhouse(132)), (222, haystack()), (640, haystack()), (330, scarecrow()), (396, buffalo()), (742, scarecrow().flipped())): a.put(t, x, base - 4 - t.h)
    for x, h, l in ((20, 188, 12), (290, 226, -16), (446, 172, 10), (704, 210, 14)): p = bigpalm(h, l); a.put(p, x - p.w // 2, base - 6 - p.h, wrap=True)
    for x, t in ((6, banana(56)), (560, banana(48)), (190, bush(32, 18, GREEN, 2)), (380, tuft(RICE, 9, 16, 4)), (624, bush(30, 17, GREEN, 5)), (790, bush(38, 20, GREEN, 6)), (302, egret()), (690, egret()), (214, jar('big', CLAY)), (196, jar('round', CLAY))): a.put(t, x, base + 1 - t.h, wrap=True)
    for i in range(18): t = tuft(RICE, 6, 12, i); a.put(t, i * 46 + i * 11 % 17, base + 8 - t.h, wrap=True)
    return behind(a, '7c9088', .76, .18, .14)

def mid():
    a = Art(396, 156)
    for i, y in enumerate(range(30, 156, 18)):                             # the hillside, field above field, each edge in curves
        for x in range(396): v = y + round(7 * math.sin(2 * math.pi * x / 396 * (1 + i % 3) + i * 1.7)); a.rect(x, v, 1, 156 - v, (WATER[2], RICE[3], RICE[2])[i % 3]); a.rect(x, v, 1, 2, RICE[4]); a.rect(x, v - 4, 1, 4, MUD[2]); a.rect(x, v - 4, 1, 1, RICE[3]); (i % 3 and x % 5 < 2) and a.rect(x, v + 5 + x % 3, 1, 3, RICE[1]); (i % 3 == 0 and x % 23 < 9) and a.rect(x, v + 7, 1, 1, WATER[4])
    for x, y, h, l in ((40, 66, 58, 6), (170, 96, 70, -7), (300, 74, 60, 6)): p = palm(h, l, GREEN, WOOD); a.put(p, x, y - p.h, wrap=True)
    for x, y in ((92, 70), (236, 112), (350, 88)): h = Art(60, 40); h.rect(12, 22, 36, 16, PLASTER[3]); h.rect(26, 26, 8, 12, WOOD[1]); tiles(h, 18, 42, 6, 22, 12); a.put(h, x, y - 38, wrap=True)
    return hazy(a, 'a8d8cc', .60, .38)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for x, y, w, s in ((30, 96, 150, 1), (260, 118, 110, 2), (420, 92, 150, 5), (150, 164, 90, 4), (520, 172, 80, 6)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 226, 88, ramp('7cbcd8 94ccdc b8e0e4'), 11, foot); ridge(a, 236, 56, ramp('5ca8a8 70b8a4 a0d4b0'), 5, foot); ridge(a, 244, 30, ramp('5cac74 7cc470 b4e080'), 8, foot)
    F = ramp('6c9ca4 98b8ac c4d0b4 e8e4c0 fcf8dc'); g = gopuram(52, 80, 6, F); a.put(g, 400, foot - 80)
    G = ramp('348c78 54a870 88c868 c0e078')
    for i in range(15): p = palm(22 + i * 7 % 18, (-4, 4)[i % 2], G, G); a.put(p, i * 41 - 18, foot - p.h + 2)
    a.rect(0, foot, 600, 105, G[1]); return a
