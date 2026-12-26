"""The last touch on a picture: the marks that age and use leave on large flat faces. Chips, hairline cracks, worn courses and stains on stone and plaster, small leaves on foliage.

They are drawn like everything else, as small shapes of whole pixels in the neighbouring tones of the colour they lie on, and only where that colour is flat, so shapes and edges stay as clean as they were.
"""
from pixel_kit import *

# 1 is darker than the face, 3 lighter, 0 much darker
SMALL = [('.33.', '3...', '.11.'), ('111', '.31'), ('.1..', '..1.', '.1..', '1...'), ('33.', '..1'), ('1.1', '.3.'), ('3333', '...1'), ('.1', '11', '.3')]
STONE = [('..1.....', '..11....', '...1....', '...13...', '..11....', '.11.3...', '.1......', '1.......'),
         ('1111111111', '1333331333', '1.....1...', '1.....1...', '1111111111', '...1333333', '...1......', '...1111111'),
         ('.111111..', '1000001..', '100001333', '1000133..', '.1111....'),
         ('33333333.', '3......1.', '3......1.', '3......1.', '.1111111.'),
         ('...3...', '..313..', '.31013.', '3100013', '.31013.', '..313..', '...3...'),
         ('1.1.1.1', '1.1.1.1', '1.1...1', '1.....1', '..1....', '..1....'),
         ('...1....11', '..1....1..', '.1.3..1...', '.1.3.1....', '1..31.....', '1..1......', '..1.......')]
LARGE = [('....111111111111..', '..1100000000000011', '.10222222022222201', '102222222022222201', '100000000000000001', '102222022222220201', '.10222022222220201', '.10000000000000001', '..102222220222201.', '...1002222022001..', '.....110000011....'),
         ('.........1........', '........1.........', '.......113........', '......1..13.......', '.....11...13......', '....1.13...1......', '...1...13...11....', '..1.....1.....1...', '.1......13.....11.', '1........1.......1', '.........13.......', '..........1.......'),
         ('.33..33..33..33..3', '3113311331133113.1', '......1.....1.....', '3333333333333333..', '1.1.1.1.1.1.1.1.1.', '.1...1...1...1....', '1.1.1.1.1.1.1.1.1.', '1111111111111111..')]
LEAF = [('.33.', '3221', '.21.'), ('3.3', '232', '.1.'), ('..33', '.321', '321.'), ('33..', '1233', '.121')]
LEAVES = [('..33....', '.3223.33', '.3213223', '..111321', '...3.11.', '..323...', '...11...'), ('.33...33.', '3223.3223', '.1213211.', '..11311..', '...323...', '....1....')]

def flat(c, w, h):
    """True where a face of w x h pixels, whose upper left corner is here, has one colour"""
    H, W = c.shape; m = np.zeros((H, W), bool); ok = np.ones((H - h + 1, W - w + 1), bool); base = c[:H - h + 1, :W - w + 1]
    row = np.ones((H, W - w + 1), bool)
    for i in range(1, w): row &= c[:, i:W - w + 1 + i] == c[:, :W - w + 1]
    for j in range(h): ok &= row[j:H - h + 1 + j] & (c[j:H - h + 1 + j, :W - w + 1] == base)
    m[:H - h + 1, :W - w + 1] = ok; return m

def kind_of(c):
    r, g, b = (int(v) for v in c); top, low = max(c), min(c)
    if top < 44: return None
    if g >= r + 12 and g >= b + 6: return 'leaf'
    if b > r + 46 and b > 120 and g > r + 14: return None                  # water, glass and sky stay still
    return 'stone'

def aged(a, seed=1, much=1.2, below=275):
    """Returns the picture with its marks. much: how close together they are"""
    p = np.array(a.im); r = random.Random(seed); H, W = p.shape[:2]
    def lay(stamps, w, h, gap, share):
        c = p[..., 0].astype(np.int64) << 16 | p[..., 1].astype(np.int64) << 8 | p[..., 2]; c[p[..., 3] < 255] = -np.arange(1, (p[..., 3] < 255).sum() + 1)
        ys, xs = np.nonzero(flat(c, w + 2, h + 2)); order = list(range(len(ys))); r.shuffle(order); taken = np.zeros((H + gap, W + gap), bool); kinds = {}
        for k in order[:60000]:
            y, x = int(ys[k]), int(xs[k])
            if taken[y, x]: continue
            taken[max(0, y - gap):y + gap, max(0, x - gap):x + gap] = True
            if r.random() > share: continue
            col = tuple(p[y, x, :3]); kind = kinds.setdefault(col, kind_of(col))
            if kind not in stamps: continue
            s = r.choice(stamps[kind]); s = [q[::-1] for q in s] if r.random() < .5 else s; v = np.array(col, float); soft = .55 if v.mean() < 70 else 1
            T = {'0': v * (1 - .30 * soft) + (4, 0, 8), '1': v * (1 - .15 * soft) + (2, 0, 5), '2': v, '3': v * (1 + .11 * soft) + (7, 6, 1)}; ox, oy = r.randrange(0, max(1, w + 2 - len(s[0]))), r.randrange(0, max(1, h + 2 - len(s)))
            for j, line in enumerate(s):
                for i, ch in enumerate(line):
                    if ch != '.' and y + oy + j < min(H, below) and x + ox + i < W: p[y + oy + j, x + ox + i, :3] = np.clip(T[ch], 0, 255)
    lay(dict(stone=LARGE), 20, 13, round(34 / much), .8); lay(dict(stone=STONE, leaf=LEAVES), 11, 9, round(19 / much), .85); lay(dict(stone=SMALL, leaf=LEAF), 5, 4, round(11 / much), .7)
    o = Art(a.w, a.h); o._set(p); return o
