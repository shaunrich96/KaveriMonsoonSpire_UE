"""A stepped temple tank: flight below flight of small stairs down to green water."""
from draw_parts import *

R = random.Random(74)
STONE = ramp('4c3450 8c5c50 c8905c f0c880 fff0bc')
WATER = ramp('0c5058 148068 30b880 88e4a4 e4fcd0')
SKY = ramp('2c78c4 4494d0 64b0dc 8ccce4 b4e0e4 d8f0e0 f8f8dc fff0c8')
CLOUD = ramp('c0dcec e4f0f0 ffffff ffffff')
STYLE = dict(ink=INK, course=8, top=ramp('985c54 c48864 ecc084 fce8ac fffce0'), body=[ramp('743c54 a86454 cc8c64'), ramp('582c50 844c54 a46c5c'), ramp('3c2048 643858 845060'), ramp('24143c 3c2048 543054')], trim=ramp('184858 1c8080 4cc09c a4ecb8 f4ffe4'), wood=ramp('582c50 984c50 d08058 f4b874 fff0b4'), cloths=(TEAL, SPICE[1]), mote=rgb('e8ffd0'))

def stairs(a, x0, x1, y0, y1, C, unit=33, step=17, shade=0):
    """The wall of the tank: rows of little double stairs, each row standing in front of the one above"""
    a.rect(x0, y0, x1 - x0, y1 - y0, C[1])
    for j, y in enumerate(range(y0, y1, step)):
        a.rect(x0, y, x1 - x0, 3, C[3]); a.rect(x0, y, x1 - x0, 1, C[4]); a.rect(x0, y + 3, x1 - x0, 1, C[0])
        for x in range(x0 - unit + (j % 2) * unit // 2, x1, unit):
            for k in range(6):                                              # up on the left in the light, down on the right in shadow
                h = (step - 4) * (6 - k) // 6; u = unit // 2 - k * 2 - 2
                for s, t in ((-1, 2), (1, 0)):
                    q = x + unit // 2 + (s * (k * 2 + 1) - (2 if s < 0 else 0))
                    if x0 <= q < x1 - 1: a.rect(q, y + step - h, 2, h, C[t]); a.rect(q, y + step - h, 2, 1, C[t + 2])
def pavilion(w=96, h=150):
    """A pillared hall at the edge of the water with a small tower on it"""
    a = Art(w + 20, h); x = 10; top = h - 74; a.rect(x, top, w, 74, DEEP[2]); a.rect(x, top, w, 12, DEEP[1])
    a.oval(x + w // 2 - 12, h - 40, 24, 30, rgb('8c4858')); a.stamp(x + w // 2 - 2, h - 24, ('.3.', '343', '444', '.4.'), GOLD)
    for q in (x, x + w // 3 - 3, x + 2 * w // 3 - 5, x + w - 10): slab(a, q, top, 10, 74, STONE); slab(a, q - 2, top, 14, 5, STONE); slab(a, q - 2, h - 42, 14, 8, STONE); slab(a, q - 2, h - 8, 14, 8, STONE)
    slab(a, 2, top - 9, w + 16, 9, STONE); [a.stamp(q, top - 6, ('.4.', '141', '.1.'), STONE) for q in range(8, w + 10, 9)]; s = shrine(48, 66, 2, STONE, False); g = s.im.crop((0, 0, s.w, 50)); t = Art(s.w, 50); t.im = g; a.put(t, x + w // 2 - s.w // 2, top - 58)
    return a.outlined(INK)

def near():
    a = Art(825, 275); base = 249; stairs(a, 0, 825, 122, base - 22, STONE, 55, 26); water(a, base - 22, 48, WATER, 3)
    for x, w in ((0, 60), (270, 74), (548, 66), (772, 60)): slab(a, x, 96, w, base - 116, STONE); [slab(a, x, y, w, 7, STONE) for y in range(96, base - 24, 32)]; slab(a, x - 4, 92, w + 8, 7, STONE); slab(a, x - 3, base - 30, w + 6, 9, STONE)
    for x, t in ((92, pavilion()), (392, pavilion(110, 164)), (656, pavilion(88, 140))): a.put(t, x, 126 - t.h)
    for x in (30, 306, 580): l = standing_lamp(56); a.put(l, x - 12, 94 - l.h)
    a.rect(0, base - 23, 825, 2, STONE[4])
    for x, w in ((40, 26), (86, 18), (200, 24), (226, 16), (360, 28), (470, 20), (500, 26), (640, 22), (700, 28), (764, 18)): pad(a, x, base - 14 + w % 7, w, ramp('10484c 18705c 38a058 8cd860')); (w % 4 == 2) and lotus(a, x + w // 2, base - 13 + w % 7)
    for x, t in ((8, jar('big', GOLD)), (290, jar('big', CLAY)), (314, jar('round', GOLD)), (566, jar('big', CLAY)), (800, jar('tall', GOLD))): a.put(t, x, 94 - t.h)
    street(a, base - 2, [STONE[0], STONE[1], STONE[2]]); return behind(a, 'a09488', .84, .14, .04)

def mid():
    a = Art(396, 156); stairs(a, 0, 396, 58, 156, STONE, 33, 14); a.rect(0, 50, 396, 8, STONE[2]); a.rect(0, 50, 396, 1, STONE[4])
    for x in range(0, 396, 22): a.rect(x, 24, 5, 27, STONE[3]); a.rect(x + 3, 24, 2, 27, STONE[1]); a.rect(x + 5, 28, 17, 23, DEEP[3])
    a.rect(0, 16, 396, 9, STONE[2]); a.rect(0, 16, 396, 2, STONE[4]); a.rect(0, 24, 396, 1, STONE[0])
    for x in (60, 192, 324): g = gopuram(44, 62, 4, STONE); a.put(g, x - 22, 52 - 62 + 8, wrap=True)
    return hazy(a, 'b8c4b8', .58, .38)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for x, y, w, s in ((40, 102, 120, 1), (230, 92, 150, 5), (450, 116, 120, 3), (150, 166, 90, 4), (540, 170, 80, 6)): a.put(cloud(w, s, CLOUD), x, y)
    ridge(a, 236, 40, ramp('88bccc a4d0d0 c8e4d8'), 12, foot); F = ramp('7c7c94 a898a0 ccb8a8 ecd8b8 fff4d4')
    for x, h in ((60, 132), (250, 98), (440, 142), (548, 84)): g = gopuram(round(h * .62), h, 8, F); a.put(g, x, foot - h)
    G = ramp('348070 509878 78b484 a8d094')
    for i in range(20): t = mass(crown(44, 24, i), 44, 24, G, i, .03); a.put(t, i * 31 - 14, foot - 18 + (i * 5) % 7)
    a.rect(0, foot, 600, 105, G[0]); return a
