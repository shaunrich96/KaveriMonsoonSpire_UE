"""Cardamom hills in cool morning mist: tea terraces, a planter's shed on stilts and tall silver trees."""
from draw_parts import *

R = random.Random(81)
TEA = ramp('14445c 1c7460 3ca854 84d454 dcf47c')
BARK = ramp('4c3c5c 847484 b8a8a4 e4d8c0 fcf4dc')
SOIL = ramp('4c2844 844848 b87450 e4a868 fcd89c')
SKY = ramp('74b4d8 8cc4dc a4d4dc bce0dc d0ecdc e4f4dc f4fcdc fcfcdc')
CLOUD = ramp('c4e0e0 e4f4ec fcfff8 ffffff')
STYLE = dict(ink=INK, kind='earth', grass=ramp('1c6058 38905c 78c04c b4e058 ecf890'), top=TEA, body=[ramp('844c48 b46c54 d08c68'), ramp('683c48 905450 b07058'), ramp('482844 6c4048 8c5850'), ramp('301c3c 482c44 60404c')], trim=SOIL, wood=WOOD, cloths=(TEA[1:], [TEA[1], TEA[1], TEA[2], TEA[3]]), mote=rgb('f8fff0'))

def teabush(w, h, seed, ink=INK):
    """A clipped tea bush: flat on top"""
    a = Art(w, h); a.rect(2, 4, w - 4, h - 4, TEA[1]); a.oval(0, 0, w, 14, TEA[2]); a.oval(0, 2, 12, h - 2, TEA[2]); a.oval(w - 12, 2, 12, h - 2, TEA[1]); a.oval(2, 0, w - 8, 9, TEA[3]); r = random.Random(seed)
    for _ in range(w * h // 26): x, y = r.randrange(2, w - 4), r.randrange(1, h - 2); a.rect(x, y, 2, 1, TEA[4 if y < 6 else 3 if y < h // 2 else 2]); a.dot(x + 2, y + 1, TEA[1])
    a.rect(4, h - 1, w - 8, 1, TEA[0]); return a.outlined(ink) if ink else a
def silver_oak(h, seed, ink=INK):
    """A tall pale tree with short tiers of leaves"""
    a = Art(70, h); r = random.Random(seed); c = 35; [a.rect(c - 4, y, 8, 1, BARK[2]) or a.rect(c - 4, y, 3, 1, BARK[3]) or a.rect(c + 2, y, 2, 1, BARK[1]) for y in range(16, h)]; [a.rect(c - 3 + r.randrange(0, 4), y, 3, 1, BARK[1]) for y in range(40, h, 9)]
    a = a.outlined(ink) if ink else a
    for i in range(6): y = i * h * .10; k = int(30 + 28 * math.sin(math.pi * (i + 1) / 7)); s = -1 if i % 2 else 1; m = mass(crown(k, 26, seed + i), k, 26, TEA, seed + i); m = m.outlined(ink) if ink else m; a.put(m, c - k / 2 + s * 8, y)
    return a
def stilt_shed(w=124):
    a = Art(w + 28, 124); x = 14; [a.rect(q, 78, 6, 46, WOOD[2]) or a.rect(q, 78, 2, 46, WOOD[4]) for q in (x + 2, x + w // 3, x + 2 * w // 3, x + w - 8)]; a.line([(x + 6, 122), (x + w // 3, 82)], WOOD[1], 3); a.line([(x + w - 6, 122), (x + 2 * w // 3 + 4, 82)], WOOD[1], 3)
    a.rect(x, 38, w, 40, WOOD[2]); [a.rect(x, y, w, 1, WOOD[1]) for y in range(43, 78, 6)]; [a.rect(x, y + 1, w, 1, WOOD[3]) for y in range(43, 78, 6)]
    a.rect(x + 14, 46, 24, 20, INK); a.rect(x + 16, 48, 20, 16, SPICE[1][1]); a.rect(x + 25, 48, 2, 16, WOOD[2]); a.rect(x + w - 40, 44, 22, 34, INK); a.rect(x + w - 38, 46, 18, 32, WOOD[1]); a.rect(x - 8, 77, w + 16, 5, WOOD[3]); a.rect(x - 8, 77, w + 16, 1, WOOD[4]); a.rect(x - 8, 81, w + 16, 1, WOOD[0])
    roof(a, x + 22, x + w - 22, 10, 36, 30, False); return a.outlined(INK)
def tea_basket(): a = Art(26, 26); a.put(turned((9, 10, 10, 11, 11, 10, 10, 9, 9, 8, 8, 7), SOIL), 2, 12); m = mass(crown(24, 16, 3), 24, 16, TEA, 4); a.put(m, 1, 0); return a.outlined(INK)
def cardamom(seed): t = fern(TEA, 44, 40, 6); [t.stamp(20 + k * 5 - 8, 34 + k % 2 * 3, ('.2.', '232', '.1.'), SPICE[2]) for k in range(4)]; return t

def near():
    a = Art(825, 275); base = 249
    for k, y in enumerate((base - 34, base - 16)): a.rect(0, y, 825, 24, SOIL[1 + k]); a.rect(0, y, 825, 2, SOIL[3]); [a.put(teabush(44, 22 + k * 3, i + k * 30), i * 46 - 12 + k * 23, y - 14, wrap=True) for i in range(18)]
    a.rect(0, base + 2, 825, 26, SOIL[1]); a.rect(0, base + 2, 825, 2, TEA[3]); [a.rect(x, base + 4, 3, 2 + x % 3, TEA[2]) for x in range(0, 825, 6)]
    for x, t in ((40, silver_oak(262, 1)), (226, silver_oak(240, 2)), (276, stilt_shed()), (446, silver_oak(262, 3)), (560, stilt_shed(100)), (700, silver_oak(250, 4)), (762, silver_oak(262, 5))): a.put(t, x, base - 4 - t.h)
    for x, t in ((120, cardamom(1)), (196, tea_basket()), (430, cardamom(2)), (520, tea_basket()), (548, jar('big', CLAY)), (672, cardamom(3)), (2, cardamom(4)), (330, tea_basket())): a.put(t, x, base + 4 - t.h)
    return behind(a, '84a49c', .76, .18, .12)

def mid():
    a = Art(396, 156)
    for i, y in enumerate(range(44, 156, 13)):                             # rows of clipped bushes that follow the slope
        f = lambda x: y + round(12 * math.sin(2 * math.pi * x / 396 + i * .35) + 5 * math.sin(4 * math.pi * x / 396 + i))
        for x in range(396): a.rect(x, f(x), 1, 156 - f(x), TEA[1]); u = (x + i * 7) % 18; n = round(3 * math.sin(math.pi * u / 18)); a.rect(x, f(x) - n, 1, 6 + n, TEA[2]); a.rect(x, f(x) - n, 1, 2, TEA[3]); u < 7 and a.rect(x, f(x) - n, 1, 1, TEA[4])
    for x, h, s in ((60, 104, 11), (190, 122, 12), (320, 96, 13)): t = silver_oak(h, s, None); a.put(t, x - 35, 100 - h + s % 3 * 8, wrap=True)
    return hazy(a, 'bcdcd0', .54, .43)

def far():
    a = sky(SKY, (92, 118, 142, 164, 184, 202, 218)); foot = 245
    for i, (b, t, c) in enumerate(((206, 100, 'a0c4d4 b0d0d8 d0e8e4'), (222, 80, '84b4bc 98c4c0 bcdcd0'), (236, 56, '64a09c 78b4a0 a4d4b0'))):
        ridge(a, b, t, ramp(c), 21 + i, foot); [a.put(cloud(120 + i * 20, i * 5 + k, CLOUD), k * 150 - 40 + i * 60, b - 30 + k * 7 % 13) for k in range(4) if i < 2]
    ridge(a, 244, 28, ramp('40846c 54a070 90c878'), 25, foot); G = ramp('40846c 5ca474 84c47c b0dc8c')
    for i in range(24): x = i * 26 - 6; h = 16 + i * 7 % 14; a.poly([(x, foot), (x + 7, foot - h), (x + 14, foot)], G[0]); a.poly([(x, foot), (x + 7, foot - h), (x + 6, foot)], G[1])
    a.rect(0, foot, 600, 105, G[0]); return a
