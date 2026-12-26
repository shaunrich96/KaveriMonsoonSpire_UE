"""Draws the title screen and the sky behind the story: ../Title_Sheet. Run: python3 draw_title.py. Takes a few seconds, needs numpy and pillow.

Same rules as the levels, see ../../Level/README.md: whole pixels, flat tones, light from the upper left. One pixel is 4 x 4 on a screen 720 high.
The pictures are 480 wide so that very wide windows are filled too; an ordinary window shows the middle 320.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Level', 'source'))
from draw_parts import *

W, H = 480, 180
NIGHT = rgb('160a34')
DUSK = ramp('1a0f48 2c1660 48207a 742c86 a83c80 dc5470 f87c58 ffac58 ffd880')
STORM = ramp('20206c 34409c 4c70cc 80b0ec c4e8fc')
STONE = ramp('3a1c5c 5c3078 8c4c8c c0788c f4b48c')
HILLS = ramp('8c3474 a84878 c86078')
LAND = ramp('3c1850 5c2458 843850 b45850 e88c58')


def bands(colours, edges, dots=0, seed=3):
    """A sky of flat bands joined by broken lines, with stars in its upper part"""
    a = Art(W, H, colours[-1]); y = 0
    for i, e in enumerate(edges): a.rect(0, y, W, e - y, colours[i]); y = e
    for i, e in enumerate(edges):
        for k in range(0, W, 24): j = (k * 7 + i * 11) % 24; a.rect(k + j - 8, e, 13, 1, colours[i]); a.rect(k + (j + 12) % 24, e + 2, 5, 1, colours[i])
    r = random.Random(seed)
    for k in range(dots):
        x, y = r.randrange(W), int(r.random() ** 1.4 * edges[-1] * .8); a.dot(x, y, rgb('b8a8f0'))
        if k % 6 == 0: a.stamp(x - 1, y - 1, ('.0.', '010', '.0.'), [rgb('8c78d8'), (255, 255, 255)])
    return a


def tower(h, C):
    """A temple gateway far away: straight sloping sides, thin storeys and a barrel roof with a row of finials"""
    w = round(h * .8); a = Art(w, h); c = w / 2; n = max(3, h // 7); foot = h - 1; top = 8
    for y in range(top, h):
        half = w * (.24 + .24 * (y - top) / (h - top)); L, R_ = round(c - half), round(c + half); a.rect(L, y, R_ - L, 1, C[1]); a.rect(L, y, round(half * .8), 1, C[2])
        if (h - y) % n == 0: a.rect(L, y, R_ - L, 1, C[0])
    half = round(w * .2); x = round(c); a.rect(x - half, 4, 2 * half, 5, C[2]); a.rect(x - half, 8, 2 * half, 1, C[0]); [a.rect(q, 1, 1, 3, C[2]) for q in range(x - half + 1, x + half, 3)]
    a.rect(x - max(1, w // 14), h - h // 5, 2 * max(1, w // 14), h // 5, C[0]); return a


def eclipse(a, x, y, r):
    """The black sun, in a torn ring of fire"""
    for k in range(28):
        t = k * math.pi / 14; n = r + (13 if k % 2 else 7) + k * 5 % 4; s = .11
        a.poly([(x + math.cos(t - s) * r, y + math.sin(t - s) * r), (x + math.cos(t) * n, y + math.sin(t) * n), (x + math.cos(t + s) * r, y + math.sin(t + s) * r)], rgb('f46848'))
    for k, c in ((5, 'f88c48'), (3, 'ffd060'), (1, 'fff8d0')): a.disc(x, y, r + k, rgb(c))
    a.disc(x + 1, y + 1, r - 1, NIGHT)


def spire(a, c, top, foot):
    """The Spire of Nine Skies: nine storeys, a shut gate in each"""
    C = STONE; tiers = 9; y = foot
    heights = [21 - i * 1.25 for i in range(tiers)]; k = (foot - top - 16) / sum(heights)
    for i, h in enumerate(heights):
        h *= k; half = 46 * (1 - i / tiers) ** .82 + 7; t = round(y - h); b = round(y); L, R_ = round(c - half), round(c + half); n = b - t
        a.rect(L - 1, t - 1, R_ - L + 2, n + 1, INK)
        a.rect(L, t, R_ - L, n, C[2]); a.rect(L, t, round(half * .5), n, C[3]); a.rect(R_ - round(half * .6), t, round(half * .6), n, C[1])
        # a ledge under each storey, with a row of small pavilions standing on it
        a.rect(L - 4, b - 4, R_ - L + 8, 4, INK); a.rect(L - 3, b - 4, R_ - L + 6, 3, C[3]); a.rect(L - 3, b - 4, R_ - L + 6, 1, C[4]); a.rect(R_ - 3, b - 3, 6, 2, C[1])
        m = max(1, int((half - 7) / 8)); ph = n - 7
        for s in (-1, 1):
            for j in range(m):
                q = round(c + s * (9 + (half - 11) * (j + .5) / m)); up = C[3] if s < 0 else C[2]
                a.rect(q - 3, b - 4 - ph, 6, ph, up); a.rect(q + 1, b - 4 - ph, 2, ph, C[1]); a.rect(q - 1, b - 2 - ph, 2, ph - 2, C[0]); a.rect(q - 4, b - 5 - ph, 8, 2, C[4] if s < 0 else C[3]); a.rect(q - 1, b - 7 - ph, 2, 2, C[4] if s < 0 else C[2])
        g = max(3, round(6 - i * .35)); gh = min(n - 4, round(13 - i * .5))
        a.rect(c - g - 1, b - 4 - gh, 2 * g + 2, gh, INK); a.rect(c - g, b - 3 - gh, 2 * g, gh - 1, SPICE[0][1]); a.rect(c - g, b - 3 - gh, g - 1, gh - 1, SPICE[0][2])
        a.rect(c - g, b - 3 - gh, 2 * g, 1, GOLD[3]); a.rect(c - 1, b - 3 - gh, 1, gh - 1, INK); a.dot(c - 3, b - 4 - gh // 2, GOLD[3]); a.dot(c + 1, b - 4 - gh // 2, GOLD[3])
        y -= h
    y = round(y); w = 10                                                    # the barrel roof and its row of finials
    a.rect(c - w - 1, y - 9, 2 * w + 2, 10, INK); a.rect(c - w, y - 8, 2 * w, 8, C[2]); a.rect(c - w + 1, y - 9, 2 * w - 2, 1, C[4]); a.rect(c - w, y - 8, w, 7, C[3]); [a.rect(q, y - 7, 1, 6, C[1]) for q in range(c - w + 3, c + w - 1, 4)]
    for q in (-8, -4, 0, 4, 8): a.stamp(c + q - 1, y - 14, ('.4.', '.3.', '343', '.2.', '.3.'), GOLD)


def swirl(a, c, y, wide, seed, front=True):
    """A piece of the storm that is held round the spire"""
    r = random.Random(seed); n = max(4, wide // 11)
    P = [(wide * (k + .5) / n + 8, 20 + 3 * math.sin(k * 2.1 + seed), 5 + 6 * math.sin(math.pi * (k + .5) / n) + r.random() * 2) for k in range(n)]
    m = mass(P, wide + 16, 40, STORM if front else STORM[:3], seed, 0, ((0, 0), (-1, -3), (-2, -6), (-3, -9), (-4, -12))); a.put(m.outlined(rgb('18145c')), c - wide / 2 - 8, y - 20)


def back():
    """Dusk over a dry land, the spire and the monsoon held at its top"""
    a = bands(DUSK, (22, 42, 60, 78, 96, 114, 130, 144), 90); c = 80 + 252
    eclipse(a, c + 6, 32, 24)
    for x, y, w, C in ((60, 118, 90, 0), (180, 128, 120, 1), (400, 122, 110, 2), (-10, 134, 100, 3), (300, 134, 90, 4)):   # thin dry clouds
        for k in range(3): a.rect(x + k * 9, y + k * 2, w - k * 24, 2, rgb('ffc46c') if k == 0 else rgb('ff9c58'))
    r = random.Random(5)
    for i, C in enumerate(HILLS[::-1]):                                    # bare hills
        for x in range(W): h = 10 - i * 2 + 7 * math.sin(x / (31 - i * 5) + i * 2) + 4 * math.sin(x / 13 + i); a.rect(x, round(150 + i * 7 - h), 1, 60, C)
        if i == 1:
            for x, h in ((104, 30), (128, 20), (404, 36), (30, 26), (452, 24)): a.put(tower(h, ramp('843464 9c4470 b85878')), x, 154 - h)
    swirl(a, c, 66, 132, 8, False); swirl(a, c, 44, 116, 3, False); spire(a, c, 12, 168)
    for x, y, w, s in ((c - 50, 82, 58, 2), (c + 52, 78, 62, 5), (c - 42, 60, 54, 9), (c + 42, 50, 56, 12)): swirl(a, x, y, w, s)
    for x in range(0, W): h = 5 + 3 * math.sin(x / 17) + 2 * math.sin(x / 7); a.rect(x, round(170 - h), 1, 40, LAND[2]); a.dot(x, round(170 - h), LAND[3])
    return a


def ledge():
    """Where Kaveri stands: a broken temple terrace over cracked earth. Its top is 14 pixels below the upper edge"""
    a = Art(W, 34)
    for x in range(W): h = 3 * math.sin(x / 23) + 2 * math.sin(x / 9); a.rect(x, round(17 + h), 1, 40, LAND[1]); a.rect(x, round(17 + h), 1, 2, LAND[3]); a.dot(x, round(17 + h), LAND[4])
    r = random.Random(2)
    for k in range(70):                                                     # cracks in the dry tank bed
        x, y = r.randrange(W), r.randrange(23, 34); P = [(x, y), (x + r.randrange(3, 8), y + r.randrange(-2, 3)), (x + r.randrange(8, 15), y + r.randrange(-2, 4))]; a.line(P, LAND[0]); a.line([(u, v + 1) for u, v in P[:2]], LAND[2])
    b = Art(150, 24); C = STONE
    for i, (x, y, w, h) in enumerate(((0, 0, 124, 7), (4, 7, 128, 8), (-6, 15, 148, 12))):
        a_x = max(0, x); b.rect(a_x, y, w, h, C[2 if i else 3]); b.rect(a_x, y, w, 1, rgb('ffe0a8')); b.rect(a_x, y + h - 1, w, 1, C[0]); b.rect(a_x, y + 1, w, 1, C[4] if i == 0 else C[3])
        for q in range(a_x + 14 + i * 9, a_x + w - 4, 27): b.rect(q, y + 1, 1, h - 1, C[1]); b.rect(q + 1, y + 2, 1, h - 3, C[3])
    for q in range(8, 128, 9): b.stamp(q, 8, ('.2.', '232', '.2.'), GOLD)
    a.put(b.outlined(INK), 80 + 100, 13)
    p = turned((5, 6, 4, 4, 6, 8, 9, 10, 10, 10, 10, 9, 8, 7, 5), CLAY).outlined(INK); a.put(p, 80 + 104, -1)      # an empty water pot
    return a


def story():
    """The night the story climbs into, with the eclipse where the lines end"""
    a = bands(ramp('0c0628 120a34 1a1044 241656 321e6c 46287c 5c3488'), (56, 88, 112, 130, 146, 160), 140, 8)
    for x, y in ((150, 40), (372, 58), (96, 78), (300, 14)): a.stamp(x - 2, y - 2, ('..0..', '..1..', '01210', '..1..', '..0..'), ramp('5c4cb0 b0a0f0 ffffff'))
    eclipse(a, W // 2, 20, 11)
    F = ramp('140a34 1c1042 2a1a58')
    for x, h in ((22, 46), (92, 34), (138, 24), (330, 26), (372, 40), (440, 50)): a.put(tower(h, F), x, H + 1 - h)
    for i in range(16): t = cloud(70, i + 3, ramp('1c1042 281a56 38286c 4c3c84')); a.put(t, i * 34 - 40, H + 13 - t.h + i * 7 % 6)
    return a


LETTERS = {'K': ('###...###', '###..###.', '###.###..', '######...', '#####....', '######...', '###.###..', '###..###.', '###...###', '###...###', '###...###'),
           'A': ('...###...', '..#####..', '..#####..', '.###.###.', '.###.###.', '.###.###.', '###...###', '#########', '#########', '###...###', '###...###'),
           'V': ('###...###', '###...###', '###...###', '###...###', '.###.###.', '.###.###.', '.###.###.', '..#####..', '..#####..', '...###...', '...###...'),
           'E': ('########', '########', '###.....', '###.....', '#######.', '#######.', '###.....', '###.....', '###.....', '########', '########'),
           'R': ('#######..', '########.', '###..####', '###...###', '###..####', '########.', '#######..', '###.###..', '###..###.', '###...###', '###...###'),
           'I': ('###', '###', '###', '###', '###', '###', '###', '###', '###', '###', '###')}
TITLE_GOLD = ramp('9c3a34 d8702c f8a830 ffd858 fff6b8')


def lettering(word, across, down):
    """Carved gold: a pale upper edge, a dark lower edge, and lighter metal above the middle"""
    w = sum((len(LETTERS[c][0]) + 1) * across for c in word); h = 11 * down; m = np.zeros((h, w), bool); x = 0
    for c in word: s = np.array([[p == '#' for p in row] for row in LETTERS[c]]); m[:, x:x + s.shape[1] * across] = np.repeat(np.repeat(s, down, 0), across, 1); x += (s.shape[1] + 1) * across
    p = np.pad(m, 1); up, dn, lf, rt = ~p[:-2, 1:-1], ~p[2:, 1:-1], ~p[1:-1, :-2], ~p[1:-1, 2:]
    m &= ~((up & lf) | (up & rt) | (dn & lf) | (dn & rt))       # softened corners
    p = np.pad(m, 1); up, dn, lf, rt = ~p[:-2, 1:-1], ~p[2:, 1:-1], ~p[1:-1, :-2], ~p[1:-1, 2:]
    y = np.mgrid[:h, :w][0]; a = Art(w, h); a.tint(m, TITLE_GOLD[2]); a.tint(m & (y < h * .45), TITLE_GOLD[3]); a.tint(m & (dn | rt), TITLE_GOLD[1]); a.tint(m & (y > h * .8), TITLE_GOLD[1]); a.tint(m & dn, TITLE_GOLD[0]); a.tint(m & (up | lf), TITLE_GOLD[4])
    return a


def logo():
    t = lettering('KAVERI', 3, 3); a = Art(t.w + 14, 62); L = 7
    a.put(t, L, 5); a = _thick(a)
    x = L + 10 * 3 + 13                                                     # a drop of rain in the first A, a red stone in the I
    a.stamp(x - 2, 20, ('...4...', '...3...', '..433..', '..332..', '.43322.', '.33322.', '.33221.', '..221..'), STORM)
    q = L + 49 * 3 + 4; a.stamp(q - 3, 17, ('...3...', '..322..', '.33221.', '3322211', '.22111.', '..211..', '...1...'), RED)
    return a


def _thick(a):
    """A dark edge all round, and a deeper one below"""
    o = a.outlined(INK, True); s = Art(o.w, o.h + 2); m = o.mask(); s.tint(np.pad(m, ((2, 0), (0, 0))), NIGHT); s.put(o, 0, 0); return s


PICTURES = {'Back': back, 'Ledge': ledge, 'Story': story, 'Logo': logo}


def main():
    pics = {n: f() for n, f in PICTURES.items()}; gap = 2; y = 0; frames = {}
    wide = W * PIXEL + 2 * gap; sheet = Image.new('RGBA', (wide, sum(a.h * PIXEL + 2 * gap for a in pics.values())))
    for n, a in pics.items():
        big = np.pad(a.big().astype(np.uint8), ((gap, gap), (gap, gap), (0, 0)), 'edge'); sheet.paste(Image.fromarray(big), (0, y)); size = {'w': a.w * PIXEL, 'h': a.h * PIXEL}
        frames['Title_' + n] = {'frame': {'x': gap, 'y': y + gap, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': {'x': .5, 'y': .5}}; y += big.shape[0]
    out = os.path.join(HERE, '..', 'Title_Sheet'); sheet.save(out + '.png', compress_level=9)
    meta = {'app': 'draw_title.py', 'image': 'Title_Sheet.png', 'format': 'RGBA8888', 'size': {'w': sheet.width, 'h': sheet.height}, 'scale': '1', 'target': 'paper2d'}
    with open(out + '.paper2dsprites', 'w') as f: json.dump({'frames': frames, 'meta': meta}, f, indent=1)


if __name__ == '__main__': main()
