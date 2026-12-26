"""The hall of drums: great skins in red and gold frames, hung between dark pillars, in light that beats like they do."""
from draw_parts import *

R = random.Random(95)
TEAK = ramp('2c1038 5c1c44 942c48 d05048 f89058')
SKIN = ramp('a4685c d8a07c f4d0a0 fff0cc ffffec')
SKY = ramp('38104c 501458 701c60 942c60 b83c58 dc5850 f07c4c fca854')
STYLE = dict(ink=rgb('200830'), course=8, top=ramp('8c2c4c c84c48 f48450 ffc070 fff0b8'), body=[ramp('541c50 7c2c5c 9c4064'), ramp('401448 602454 7c305c'), ramp('280c38 441848 5c244c'), ramp('180828 280c38 401444')], trim=GOLD, wood=TEAK, cloths=(SPICE[1], RED), mote=rgb('ffd060'))
I = STYLE['ink']

def big_drum(r, C=RED, rope=0):
    """The face of a great drum: skin, a black heart of paste, and brass studs round the frame"""
    n = 2 * r + 9; a = Art(n, n + rope); c = r + 4; y = c + rope
    if rope: [a.rect(q, 0, 3, rope + r // 2, GOLD[1]) or [a.rect(q, k, 3, 2, GOLD[3]) for k in range(0, rope + r // 2, 5)] for q in (c - r * 2 // 3, c + r * 2 // 3 - 2)]
    a.disc(c, y, r + 3, C[0]); a.disc(c - 1, y - 1, r + 2, C[1]); a.disc(c - 2, y - 2, r, C[2]); a.disc(c, y, r - 3, C[0]); a.disc(c, y, r - 5, GOLD[2]); a.disc(c, y, r - 7, SKIN[1]); a.disc(c - 1, y - 2, r - 9, SKIN[2]); a.disc(c - 2, y - 4, round(r * .66), SKIN[3])
    a.disc(c, y, round(r * .36), DEEP[0]); a.disc(c, y, round(r * .36) - 2, DEEP[2]); a.disc(c - 1, y - 1, round(r * .2), DEEP[3]); k = max(12, r // 2)
    for i in range(k): u, v = c + (r - 1) * math.cos(i * 2 * math.pi / k), y + (r - 1) * math.sin(i * 2 * math.pi / k); a.disc(u, v, 1, GOLD[3]); a.dot(u - 1, v - 1, GOLD[4])
    return a.outlined(I)
def barrel(w=92):
    """A long drum on a stand, laced with cord"""
    a = Art(w, 66); f = lambda x: 15 + round(9 * math.sin(math.pi * x / w)); [a.line([(p, 65), (q, 38)], WOOD[1], 4) for p, q in ((14, 34), (w - 14, w - 34), (34, 20), (w - 34, w - 20))]
    for x in range(6, w - 6): h = f(x); a.rect(x, 26 - h, 1, 2 * h, TEAK[2]); a.rect(x, 26 - h, 1, h // 2, TEAK[4]); a.rect(x, 26 - h // 2, 1, h // 2, TEAK[3]); a.rect(x, 26 + h // 2, 1, h - h // 2, TEAK[1])
    for x in range(10, w - 12, 9): a.line([(x, 26 - f(x)), (x + 9, 26 + f(x + 9))], SKIN[2]); a.line([(x + 9, 26 - f(x + 9)), (x, 26 + f(x))], SKIN[1])
    for x in (4, w // 2 - 4, w - 11): h = f(max(6, x)) + 1; a.rect(x, 26 - h, 7, 2 * h, GOLD[2]); a.rect(x, 26 - h, 7, h // 2, GOLD[4]); a.rect(x, 26 + h // 2, 7, h // 2, GOLD[1])
    return a.outlined(I)
def pot_drum(): a = turned((9, 8, 7, 8, 11, 14, 16, 17, 18, 18, 18, 17, 16, 14, 12, 9), CLAY); b = Art(a.w + 2, a.h + 4); b.put(a, 1, 3); b.oval(b.w // 2 - 10, 0, 20, 7, SKIN[2]); b.oval(b.w // 2 - 7, 1, 13, 4, SKIN[3]); return b.outlined(I)
def cymbals(): a = Art(40, 20); [(a.oval(x, y, 22, 9, GOLD[1]), a.oval(x, y - 1, 21, 8, GOLD[2]), a.oval(x + 6, y - 2, 9, 5, GOLD[3]), a.rect(x + 9, y - 2, 3, 1, GOLD[4])) for x, y in ((1, 10), (16, 5))]; a.line([(12, 9), (20, 2), (27, 4)], RED[2]); return a.outlined(I)

def near():
    a = Art(825, 275); base = 249; street(a, base - 6, ramp('3c1448 602050 883458')); beam(a, 0, 0, 825, TEAK)
    for i, x in enumerate((-2, 163, 328, 493, 658)): t = pillar(240, TEAK, 30, GOLD, i); a.put(t, x, base - t.h)
    for x, r, C, y in ((66, 44, RED, 26), (240, 30, VIOLET, 60), (386, 52, RED, 20), (572, 34, TEAL, 52), (722, 46, RED, 24)): t = big_drum(r, C, y); a.put(t, x, 16)
    for x, t in ((62, barrel()), (216, pot_drum()), (264, pot_drum()), (392, barrel(104)), (546, barrel(80)), (636, pot_drum()), (712, barrel()), (146, cymbals()), (508, cymbals()), (310, standing_lamp(56)), (478, standing_lamp(56)), (806, standing_lamp(50))): a.put(t, x, base + 4 - t.h, wrap=True)
    for x0, x1 in ((40, 172), (206, 338), (371, 503), (536, 668), (701, 833)): flowers(a, x0, x1, 22, 12)
    return behind(a, '5c2458', .80, .16, .03)

def mid():
    a = Art(396, 156)
    for x, r, C in ((36, 34, RED), (168, 42, SPICE[1]), (302, 34, RED)): t = big_drum(r, C, 14); a.put(t, x - r // 2, 2)
    for i in range(3): t = pillar(156, TEAK, 22, GOLD, i); a.put(t, i * 132 - 4, 0)
    for x in (30, 158, 296): t = barrel(80); a.put(t, x, 92)
    return hazy(a, 'c04c58', .50, .45)

def far():
    a = Art(600, 350, SKY[2]); foot = 245
    for r, c in ((210, 1), (176, 2), (142, 3), (110, 4), (80, 5), (52, 6), (28, 7)): a.disc(300, 176, r, SKY[c])            # rings of light, like the sound of one great drum
    for k in range(40): t = k * math.pi / 20; a.line([(300 + 214 * math.cos(t), 176 + 214 * math.sin(t)), (300 + 340 * math.cos(t), 176 + 340 * math.sin(t))], SKY[1 if k % 2 else 2], 9)
    for lay, (n, c, w) in enumerate(((12, 3, 14), (8, 1, 24))):
        C = [SKY[max(0, c - 1)], SKY[c], SKY[c + 1]]
        for i in range(n): x = round((i + .5) * 600 / n - w / 2); a.rect(x, 0, w, foot, C[1]); a.rect(x, 0, w // 3, foot, C[2]); a.rect(x + w - w // 4, 0, w // 4, foot, C[0]); [a.rect(x - 3, y, w + 6, 7, C[1]) or a.rect(x - 3, y, w + 6, 1, C[2]) for y in (72, 130, 190, foot - 8)]
    a.rect(0, foot, 600, 105, SKY[1]); return a
