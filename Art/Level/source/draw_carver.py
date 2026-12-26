"""The hall of a thousand chisels: half-finished pillars, stone beasts still in their blocks, scaffolds and dust in the light."""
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
def yali(w=92, k=0):
    """A stone lion-beast that steps out of its block"""
    a = Art(w, 112); S = STONE; slab(a, 0, 90, w, 22, S); [a.rect(x, 96, 9, 9, S[1]) or a.rect(x + 2, 98, 5, 5, S[3]) for x in range(5, w - 9, 14)]
    a.poly([(14, 90), (16, 56), (28, 42), (56, 44), (66, 58), (68, 90), (56, 90), (52, 70), (34, 70), (30, 90)], S[2]); a.poly([(14, 90), (16, 56), (28, 42), (40, 43), (30, 60), (26, 90)], S[3]); a.poly([(56, 90), (56, 60), (66, 58), (68, 90)], S[1])
    a.line([(16, 60), (6, 50), (8, 36), (14, 32)], S[2], 4); a.oval(38, 12, 40, 38, S[1]); [a.disc(58 + 19 * math.cos(t * .7), 31 + 18 * math.sin(t * .7), 5, S[2] if t % 2 else S[3]) for t in range(9)]; a.oval(44, 16, 30, 28, S[3]); a.rect(66, 28, 16, 9, S[3]); a.rect(66, 37, 14, 5, DARK[0]); a.rect(66, 41, 13, 4, S[2]); [a.rect(x, 37, 2, 3, S[4]) for x in (68, 73, 78)]
    a.disc(63, 25, 4, S[4]); a.disc(64, 25, 2, DARK[0]); a.rect(56, 17, 13, 3, S[1]); a.poly([(48, 16), (44, 5), (55, 13)], S[3]); a.rect(24, 48, 28, 2, STYLE['trim'][2]) if k else None; [a.rect(x, 86, 5, 4, S[4]) for x in (15, 22, 56, 63)]; return a.outlined(I)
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
    for x, t in ((66, yali()), (250, wheel()), (384, yali(92, 1)), (540, raw(66, 58, 4)), (548, raw(44, 34, 7)), (706, yali())): a.put(t, x, base + 1 - t.h - (58 if t.h == 36 or t.w == 46 else 0))
    for x, t in ((226, chips(1)), (330, tools()), (470, chips(2)), (516, chips(3)), (612, tools()), (690, chips(5)), (14, chips(6)), (146, chips(7))): a.put(t, x, base + 6 - t.h)
    return behind(a, '84808c', .78, .18, .05)

def mid():
    a = Art(396, 156); beam(a, 0, 0, 396, STONE, False)
    for i in range(6): t = pillar(156, STONE, 18, seed=i) if i % 2 else half_pillar(156, i + 4); a.put(t, i * 66, 0, wrap=True)
    for x, t in ((36, yali()), (232, wheel()), (300, raw(40, 44, 3)), (170, scaffold(56, 120))): a.put(t, x, 156 - t.h)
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
