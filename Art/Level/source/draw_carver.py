"""The hall of a thousand chisels: half-finished pillars, stone elephants, scaffolds and dust in the light."""
from draw_parts import *

R = random.Random(92)
STONE = ramp('54506c 848090 b4acac dcd4c4 fcf8e4')
DARK = ramp('2c2848 484464 6c6880 908c98')
CANE = ramp('6c4058 a87854 dcb060 f8dc84 fffcc4')
AIR = ramp('585878 74748c 9490a0 b4b0b0 d4ccbc ece4c8 f8f4d8 fffce8')
STYLE = dict(ink=rgb('201c40'), course=12, top=STONE, body=[ramp('605c78 848090 a09ca4'), ramp('484464 686480 848094'), ramp('302c50 4c4868 645f7c'), ramp('1c1838 302c50 444060')], trim=ramp('743c54 b06448 e8a44c fcd878 fffcd0'), wood=CANE, cloths=(RED, CLOTH), mote=rgb('fff8d8'))
I = STYLE['ink']

def raw(w, h, seed):
    """A block straight from the quarry, with chisel marks"""
    a = Art(w, h); r = random.Random(seed); slab(a, 0, 0, w, h, STONE); a.rect(1, 1, w // 3, h - 2, STONE[3]); [a.rect(r.randrange(2, w - 5), r.randrange(4, h - 6), 1, r.randrange(2, 6), STONE[r.choice((1, 1, 4))]) for _ in range(w * h // 70)]; [a.rect(x, 0, 4, 5, STONE[0]) for x in range(6, w - 4, 13)]; return a.outlined(I)
def half_pillar(h, seed):
    """A pillar that is carved at the top and still raw stone at the foot"""
    p = pillar(h, STONE, 26, seed=seed); a = Art(p.w, h); a.put(p, 0, 0); n = 50 + seed * 17 % 34; b = raw(36, n, seed); a.put(b, a.w // 2 - 19, h - n - 1); return a
def elephant(k=0):
    """A stone elephant with a carved cloth and bells, larger than life"""
    a = Art(128, 118); S = STONE; slab(a, 6, 102, 104, 16, S); [a.rect(x, 106, 8, 8, S[1]) or a.stamp(x + 1, 107, ('..4..', '.434.', '43434', '.434.', '..4..'), S) for x in range(11, 104, 12)]
    b = Art(128, 118)
    for x, c in ((30, 0), (72, 0)): b.poly([(x, 60), (x + 15, 60), (x + 14, 102), (x, 102)], S[c + 1])                  # the far legs
    b.oval(14, 20, 78, 58, S[1]); b.oval(14, 20, 72, 50, S[2]); b.oval(18, 21, 52, 28, S[3])
    for x in (18, 60): b.poly([(x - 1, 54), (x + 19, 54), (x + 18, 102), (x, 102)], S[2]); b.poly([(x - 1, 54), (x + 6, 54), (x + 6, 102), (x, 102)], S[3]); b.rect(x + 14, 60, 4, 42, S[1]); b.rect(x, 92, 18, 2, S[1]); b.rect(x, 94, 18, 1, S[4]); [b.rect(q, 98, 4, 4, S[4]) for q in range(x + 1, x + 17, 5)]
    b.line([(16, 40), (11, 52), (12, 68)], S[1], 3); b.rect(10, 67, 5, 6, S[1]); a.put(b.outlined(I), -1, -1)
    c = Art(128, 118); c.poly([(32, 21), (66, 21), (74, 62), (26, 62)], S[2]); c.poly([(32, 21), (44, 21), (40, 62), (26, 62)], S[3]); [c.line([(32 - q, y), (66 + q, y)], S[4 if y != 58 else 1]) for q, y in ((1, 27), (5, 55), (5, 58))]
    for y, xs in ((36, (36, 48, 60)), (46, (32, 44, 56, 67))): [c.stamp(x - 2, y - 2, ('..4..', '.414.', '41414', '.414.', '..4..'), S) for x in xs]
    [c.rect(x, 62, 3, 4, S[3]) or c.rect(x, 66, 3, 1, S[1]) for x in range(27, 74, 6)]; a.put(c.outlined(I), -1, -1)
    h = Art(128, 118); h.poly([(100, 40), (112, 46), (115, 66), (112, 84), (118, 92), (124, 88), (125, 93), (117, 99), (107, 93), (104, 80), (104, 66), (96, 58)], S[2]); h.line([(101, 42), (106, 52), (106, 74), (107, 88)], S[3], 3); [h.line([(105, y), (113, y - 1)], S[1]) for y in range(56, 90, 5)]
    h.oval(74, 14, 38, 42, S[2]); h.oval(76, 14, 26, 26, S[3]); h.oval(84, 11, 18, 12, S[3]); h.rect(88, 12, 8, 2, S[4]); h.poly([(101, 56), (118, 66), (121, 62), (105, 50)], S[4]); h.line([(103, 57), (117, 65)], S[1])
    h.rect(99, 32, 6, 1, S[1]); h.rect(98, 33, 8, 3, S[0]); h.rect(100, 34, 3, 1, S[4]); h.rect(98, 37, 7, 1, S[1]); [h.disc(82 + q * 5, 20 + abs(q - 2), 1, S[4]) for q in range(1, 5)]; a.put(h.outlined(I), -1, -1)
    e = Art(128, 118); e.poly([(72, 22), (84, 18), (92, 30), (91, 46), (84, 58), (76, 52), (70, 38)], S[2]); e.poly([(72, 22), (84, 18), (87, 24), (78, 36), (76, 52), (70, 38)], S[3]); e.line([(80, 28), (83, 40), (81, 50)], S[1]); a.put(e.outlined(I), -1, -1); return a
def scaffold(w, h):
    """Bamboo poles tied with rope, and planks to stand on"""
    a = Art(w, h)
    for x in range(3, w, (w - 10) // 2): a.rect(x, 0, 5, h, CANE[2]); a.rect(x, 0, 2, h, CANE[3]); a.rect(x + 4, 0, 1, h, CANE[1]); [a.rect(x, y, 5, 1, CANE[1]) for y in range(8, h, 21)]
    a.line([(5, h - 8), (w - 6, h * .52)], CANE[1], 3)
    for y in range(20, h - 20, 62): a.rect(0, y, w, 5, WOOD[3]); a.rect(0, y, w, 1, WOOD[4]); a.rect(0, y + 4, w, 1, WOOD[1]); [a.rect(x, y - 2, 7, 9, RED[1]) for x in range(2, w, (w - 10) // 2)]
    return a.outlined(I)
def tools():
    a = Art(56, 28); slab(a, 2, 12, 52, 5, WOOD); [a.rect(x, 17, 4, 11, WOOD[1]) for x in (7, 45)]; [a.line([(x, 12), (x + 4, 2)], c, 2) for x, c in ((8, STONE[4]), (14, STONE[3]), (20, STONE[4]))]; a.rect(31, 6, 14, 6, STONE[1]); a.rect(31, 6, 14, 2, STONE[3]); a.rect(44, 8, 9, 2, WOOD[3]); return a.outlined(I)
def chips(seed): a = Art(44, 14); r = random.Random(seed); [a.put(rock(r.randrange(8, 15), r.randrange(5, 10), STONE, seed + k, I), r.randrange(0, 30), 14 - r.randrange(7, 12)) for k in range(6)]; return a
def wheel():
    """A chariot wheel cut from stone, as high as a person"""
    a = Art(76, 76); S = STONE; a.disc(38, 38, 36, S[2]); a.disc(36, 36, 33, S[3]); a.disc(38, 38, 29, S[1]); [a.line([(38, 38), (38 + 31 * math.cos(k * math.pi / 6), 38 + 31 * math.sin(k * math.pi / 6))], S[3], 4 if k % 2 == 0 else 2) for k in range(12)]; a.disc(38, 38, 11, S[2]); a.disc(37, 37, 9, S[4]); a.disc(38, 38, 5, S[1]); a.disc(38, 38, 2, S[4]); [a.disc(38 + 33 * math.cos(k * math.pi / 12), 38 + 33 * math.sin(k * math.pi / 12), 1, S[4]) for k in range(24)]; return a.outlined(I)

def near():
    a = Art(825, 275); base = 249; street(a, base - 6, STONE[:3]); beam(a, 0, 0, 825, STONE)
    for i, x in enumerate((10, 170, 326, 482, 640, 772)): t = half_pillar(236, i) if i % 2 else pillar(236, STONE, 26, seed=i); a.put(t, x, base - t.h, wrap=True)
    for x, w, h in ((150, 92, 200), (616, 92, 178)): a.put(scaffold(w, h), x, base + 1 - h)
    for x, t in ((48, elephant()), (250, wheel()), (374, elephant()), (540, raw(66, 58, 4)), (548, raw(44, 34, 7)), (688, elephant())): a.put(t, x, base + 1 - t.h - (58 if t.h == 36 or t.w == 46 else 0))
    for x, t in ((226, chips(1)), (330, tools()), (470, chips(2)), (516, chips(3)), (612, tools()), (690, chips(5)), (14, chips(6)), (146, chips(7))): a.put(t, x, base + 6 - t.h)
    return behind(a, '84808c', .78, .18, .05)

def mid():
    a = Art(396, 156); beam(a, 0, 0, 396, STONE, False)
    for i in range(6): t = pillar(156, STONE, 18, seed=i) if i % 2 else half_pillar(156, i + 4); a.put(t, i * 66, 0, wrap=True)
    for x, t in ((20, elephant()), (232, wheel()), (300, raw(40, 44, 3)), (170, scaffold(56, 120))): a.put(t, x, 156 - t.h)
    return hazy(a, 'd4ccb8', .46, .50)

def far():
    a = Art(600, 350, AIR[4]); foot = 245
    for lay, (n, w, c) in enumerate(((20, 12, 5), (12, 20, 3), (6, 32, 2))):
        C = [AIR[max(0, c - 1)], AIR[c], AIR[min(7, c + 1)]]; r = 600 / n
        for i in range(n): x = round(i * r + r / 2 - w / 2); a.rect(x, 0, w, foot, C[1]); a.rect(x, 0, w // 3, foot, C[2]); a.rect(x + w - w // 4, 0, w // 4, foot, C[0]); [a.rect(x - 3, y, w + 6, 8, C[1]) or a.rect(x - 3, y, w + 6, 1, C[2]) for y in range(70, foot, 48 + lay * 10)]; a.rect(x - 4, foot - 9, w + 8, 9, C[1])
        lay < 2 and a.rect(0, foot - 6 + lay * 3, 600, 6, C[0])
    g = np.array(a.im); y, x = np.mgrid[:350, :600]
    for q, w in ((60, 34), (250, 50), (460, 40)): m = (x + y * .5 - q - 90 > 0) & (x + y * .5 - q - 90 < w) & (y < foot); g[m, :3] = np.minimum(255, g[m][:, :3].astype(int) + (28, 24, 12))      # light that falls through the roof
    a._set(g); a.rect(0, foot, 600, 105, AIR[2]); return a
