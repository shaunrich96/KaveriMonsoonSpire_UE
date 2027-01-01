"""Draws the weather on one sheet: python3 draw_weather.py. Takes a few seconds, needs numpy and pillow.

clouds.png is a painting from Canva's image tool, in greys, so that the game can give it the colour of each place. Everything small is drawn here.
A picture is named Weather_<Name>_<Number>. Those that tumble have eight, the steps of one turn. Which weather uses what is in Level/Private/WeatherKinds.cpp.
"""
import json, os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
rng = np.random.default_rng(7)
def rgb(h): return np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
def blank(w, h): return np.zeros((h, w, 4), np.uint8)
def dots(w, h, *points):
    """Single pixels: (x, y, colour[, see-through 0-255])"""
    a = blank(w, h)
    for x, y, c, *o in points: a[y, x] = [*rgb(c), o[0] if o else 255]
    return a

# ------------------------------------------------------------ the painted clouds
def smooth(m, n):
    for _ in range(n): p = np.pad(m, 1, mode='edge'); m = (p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] + 2 * m) / 6
    return m

def outside(light):
    """What is white from the border of the picture on"""
    white = light > 244; out = np.zeros_like(white); out[0], out[-1], out[:, 0], out[:, -1] = white[0], white[-1], white[:, 0], white[:, -1]
    while True:
        p = np.pad(out, 1); new = white & (out | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:])
        if (new == out).all(): return out
        out = new

def twice(a): return a.repeat(2, 0).repeat(2, 1)      # the paintings have pixels about this large
def trimmed(a): ys, xs = np.where(a[..., 3] > 0); return a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]
def steps(x, n): return np.round(x * n) / n          # few levels of see-through, like few colours

def banks():
    """Two each of thunderclouds, mist and rolling dust, as rows of the painting"""
    light = np.asarray(Image.open(os.path.join(HERE, 'clouds.png')).convert('L')).astype(float); H, W = light.shape; o = {}
    for name, top, bottom in (('Cloud', 0, .385), ('Mist', .42, .62), ('Dust', .66, .97)):
        for i in (0, 1):
            g = light[int(top * H):int(bottom * H), i * W // 2:(i + 1) * W // 2]; solid = ~outside(g); h, w = g.shape
            if name == 'Mist':      # thin, and thinner towards its edges
                see = smooth(smooth(solid.astype(float), 5) * solid, 2); see = steps(np.clip(see * 1.3 - .3, 0, 1) * np.clip((262 - g) / 70, .25, 1), 5); tone = 205 + (g - g[solid].mean()) * .9
            else:                   # the outline goes: there are no lines round clouds in the far pictures
                inner = solid.copy()
                for _ in range(3): p = np.pad(inner, 1); inner = inner & p[:-2, 1:-1] & p[2:, 1:-1] & p[1:-1, :-2] & p[1:-1, 2:]
                see = np.clip(smooth(inner.astype(float), 3), 0, 1); see = steps(np.where(see > .25, see, 0), 4); tone = np.clip(g * 1.12, 0, 255)
                if name == 'Cloud': see *= np.clip((h * .97 - np.arange(h))[:, None] / 30, .3, 1)
            a = np.dstack([np.clip(tone, 0, 255)] * 3 + [see * 255]).astype(np.uint8); a = trimmed(a); o['%s_%02d' % (name, i)] = a if name != 'Dust' else np.asarray(Image.fromarray(a).convert('RGBa').resize((a.shape[1] * 3 // 5, a.shape[0] * 3 // 5), Image.BOX).convert('RGBA'))
    return o

# ------------------------------------------------------------ rain and lightning
def streak(w, h, colour):
    """Brightest at its lower end"""
    a = blank(w, h); a[..., :3] = rgb(colour); y = np.linspace(0, 1, h)
    for x in range(w): a[:, x, 3] = 255 * steps(np.clip(y * (1 if x == w // 2 else .5), 0, 1), 5)
    return a

SPLASH = (('......aa......', '......aa......', '.....abba.....', '....bccccb....'),
          ('.....a..a.....', '...a.a..a.a...', '....ab..ba....', '..cbbccccbbc..'),
          ('...a......a...', '.a...a..a...a.', '....b....b....', '.cbb..cc..bbc.'),
          ('..............', 'a...a....a...a', '..............', 'cb..........bc'))
def splash():
    """A little crown of water and the ring it leaves, darker below, so that it also shows on pale stone"""
    ink = dict(a='f4ffff', b='a8e0f4', c='4484b0'); return {'Splash_%02d' % i: twice(dots(14, 4, *[(x, y, ink[k]) for y, row in enumerate(f) for x, k in enumerate(row) if k != '.'])) for i, f in enumerate(SPLASH)}

def bolt(seed):
    """A jagged line from the top down, with branches that thin out"""
    r = np.random.default_rng(seed); W, H = 340, 560; a = blank(W, H); core = []
    def strike(x, y, end, lean, width):
        while y < end and 4 < x < W - 5:
            length = int(r.integers(14, 42)); step = lean + r.normal(0, .75)
            for _ in range(length):
                y += 1; x += step
                if y >= end or not 4 < x < W - 5: return
                core.append((int(x), int(y), max(1, round(width * (1 - .55 * y / H))))) 
            if width > 1 and r.random() < .42: strike(x, y, y + int(r.integers(50, 170)), lean + r.choice((-1, 1)) * r.uniform(.5, 1.1), 1)
    strike(W / 2, 0, H - 6, r.uniform(-.15, .15), 4)
    for extra, colour, see in ((3, '8c98f0', 60), (1, 'c0ccff', 170), (0, 'ffffff', 255)):
        for x, y, w in core: a[max(0, y - extra):y + extra + 1, max(0, x - w // 2 - extra):x + (w + 1) // 2 + extra] = [*rgb(colour), see]
    return a

# ------------------------------------------------------------ what the wind carries
def tumbling(w, h, paint):
    """Eight steps of a turn of something flat. paint(u, v) gives the colour at a point of it, both -1 to 1, or None beside it"""
    o = []; size = int(np.ceil(np.hypot(w, h))) + 2
    for k in range(8):
        turn = 2 * np.pi * k / 8; lean = .55 * np.sin(turn) - .5; thin = .45 + .55 * abs(np.cos(turn * .5 + .6)); a = blank(size, size); S = 3; lit = 1.12 if k < 4 else .88
        for y in range(size):
            for x in range(size):
                got = []
                for sy in range(S):
                    for sx in range(S):
                        X, Y = x + (sx + .5) / S - size / 2, y + (sy + .5) / S - size / 2; u = X * np.cos(lean) + Y * np.sin(lean); v = (-X * np.sin(lean) + Y * np.cos(lean)) / thin; c = paint(2 * u / w, 2 * v / h)
                        if c is not None: got.append(rgb(c))
                if len(got) * 2 > S * S: a[y, x] = [*np.clip(np.mean(got, 0) * lit, 0, 255), 255]
        o.append(a)
    return o

def leaf(light, mid, dark, rib, tip=1.):
    def f(u, v):
        if abs(u) >= 1: return None
        edge = (1 - u * u) ** .8 * (1 - .45 * tip * u) * .9
        if abs(v) > edge: return None
        if abs(v) < .13 or (abs(v) < edge * .8 and abs((u * 4 - abs(v) * 1.5) % 1) < .16): return rib
        return dark if abs(v) > edge * .72 or v > .35 * edge else light if v < -.2 * edge else mid
    return f
def petal(light, mid, dark):
    def f(u, v):
        edge = np.sqrt(max(0, 1 - u * u)) * (.75 + .25 * u)
        if edge <= 0 or abs(v) > edge: return None
        return dark if u < -.45 or v > .5 * edge else light if v < -.15 * edge and u > -.1 else mid
    return f
def jasmine(u, v):
    r, t = np.hypot(u, v), np.arctan2(v, u); edge = .5 + .5 * abs(np.cos(2.5 * t))
    return None if r > edge else 'f0c848' if r < .2 else 'd0d8e8' if r > edge * .78 or abs(np.cos(2.5 * t)) < .35 else 'ffffff'
def page(u, v):
    if abs(u) > .97 - .08 * np.sin(9 * v) or abs(v) > .92: return None
    return '8c5c30' if abs(v) > .68 or abs(u) > .9 else 'a87c48' if abs(u) < .8 and int((v + 1) * 4.5) % 2 and int(u * 23) % 5 else 'f0d8a0' if v < .1 else 'd8b878'
def frond(u, v):
    spine = .16 * u * u - .08; d = v - spine; reach = .95 * (1 - u * u) ** .5 if abs(u) < 1 else 0
    if abs(d) < .07 and abs(u) < .98: return 'a8b050'
    if abs(d) > reach or (u * 11 - abs(d) * 3.5) % 1 < .34: return None
    return '509040' if d < 0 else '306838'
def scrap(u, v):
    edge = .8 + .17 * np.sin(5 * np.arctan2(v, u) + 1) + .07 * np.sin(11 * np.arctan2(v, u)); r = np.hypot(u, v)
    return None if r > edge else 'ffd860' if r > edge - .13 and v < .2 else 'f07020' if r > edge - .3 and v < .5 else '30242c' if u + v > 0 else '483840'

def pictures():
    o = banks()
    o['White_00'] = np.full((8, 8, 4), 255, np.uint8)
    o['RainFar_00'], o['RainNear_00'] = streak(2, 40, 'b8dcec'), streak(3, 74, 'd8f0fc'); o.update(splash())
    for i in range(4): o['Bolt_%02d' % i] = bolt(21 + i)
    for i, (w, lift) in enumerate(((230, 9), (150, 5))):       # a line of wind with a curl
        a = blank(w, 24)
        for x in range(w): y = 12 + lift * np.sin(x / w * 5.2 + i); a[int(y), x] = a[int(y) + 1, x] = [255, 255, 255, int(230 * steps(np.sin(np.pi * x / w) ** .7, 5))]
        o['Gust_%02d' % i] = a
    for name, size, f in (('Leaf', (34, 18), leaf('a0d050', '68a83c', '3c7834', 'c8e078')), ('DryLeaf', (34, 14), leaf('f0b850', 'c88434', '885028', 'f8d880', .5)), ('Frond', (74, 30), frond),
                          ('Marigold', (21, 15), petal('ffd050', 'f89c20', 'd06410')), ('Hibiscus', (22, 16), petal('f05858', 'd02840', '881830')), ('Jasmine', (23, 23), jasmine), ('Page', (60, 16), page), ('Scrap', (23, 18), scrap)):
        for k, a in enumerate(tumbling(*size, f)): o['%s_%02d' % (name, k)] = a
    for name, sizes in (('Grain', ((3, 3), (4, 4), (2, 2))), ('Sand', ((26, 2), (15, 2), (7, 3)))):        # dust that hangs, and dust that flies
        for i, (w, h) in enumerate(sizes): a = np.full((h, w, 4), 255, np.uint8); a[-1, :, :3] = 200; a[:, :, 3] = np.linspace(255, 90, w) if w > 6 else 255; o['%s_%02d' % (name, i)] = a
    o['Ash_00'] = dots(5, 4, *[(x, y, c) for y, row in enumerate(('.ab..', 'abba.', '.bbca', '..c..')) for x, k in enumerate(row) if k != '.' for c in [dict(a='b8b0b8', b='8c848c', c='5c545c')[k]]])
    o['Ash_01'] = dots(4, 3, (1, 0, 'a8a0a8'), (2, 0, 'c0b8c0'), (0, 1, '787078'), (1, 1, '989098'), (2, 1, '888088'), (3, 1, '605860'), (1, 2, '585058'))
    o['Ash_02'] = dots(3, 2, (0, 0, 'c8c0c8'), (1, 0, '9c949c'), (1, 1, '686068'), (2, 1, '787078'))
    for i in range(3): o['Ash_%02d' % i] = twice(o['Ash_%02d' % i])
    def glow(size, hot, warm_, halo, rim):
        a = blank(size, size); y, x = np.mgrid[:size, :size]; d = np.hypot(x - size // 2, y - size // 2) / (size / 2)
        for limit, colour, see in ((1., halo, 50), (.66, halo, 110), (.42, warm_, 255), (rim, hot, 255)): a[d <= limit] = [*rgb(colour), see]
        return a
    for i, s in enumerate((17, 13, 9)): o['Spark_%02d' % i] = glow(s, 'fff8c0', 'ffa030', 'f04810', .2)
    for i, s in enumerate((25, 21, 17)): o['Firefly_%02d' % i] = glow(s, 'ffffe0', 'e8f860', 'a0d838', .2)
    for i, s in enumerate((21, 14, 9)):
        a = blank(s, s); y, x = np.mgrid[:s, :s]; c = (s - 1) / 2; d = np.hypot(x - c, y - c); ring = (d <= s / 2) & (d > s / 2 - 1.3); a[d <= s / 2] = [*rgb('80d8e8'), 50]; a[ring] = [*rgb('b8f0f8'), 220]
        shine = np.hypot(x - c * .6, y - c * .6) < max(.8, s * .1); a[shine] = 255; o['Bubble_%02d' % i] = a
    return o

def main():
    M = 2; W = 1600; x = y = row = 0; spots = {}; pics = pictures()
    for n, a in sorted(pics.items(), key=lambda p: -p[1].shape[0]):
        h, w = a.shape[0] + 2 * M, a.shape[1] + 2 * M
        if x + w > W: x, y, row = 0, y + row, 0
        spots[n] = x + M, y + M; x += w; row = max(row, h)
    H = y + row; sheet = blank(W, H); frames = {}
    for n, a in sorted(pics.items()):
        h, w = a.shape[:2]; px, py = spots[n]
        if n.startswith('White'): sheet[py - M:py + h + M, px - M:px + w + M] = 255     # stretched over the whole view, so its edge must not fade
        sheet[py:py + h, px:px + w] = a; size = {'w': w, 'h': h}
        frames['Weather_' + n] = {'frame': {'x': px, 'y': py, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': {'x': .5, 'y': 1 if n.startswith('Splash') else .5}}
    Image.fromarray(sheet).save(os.path.join(OUT, 'Weather_Sheet.png'), optimize=True)
    json.dump({'frames': frames, 'meta': {'app': 'draw_weather.py', 'image': 'Weather_Sheet.png', 'format': 'RGBA8888', 'size': {'w': W, 'h': H}, 'scale': '1', 'target': 'paper2d', 'tight': True}}, open(os.path.join(OUT, 'Weather_Sheet.paper2dsprites'), 'w'), indent=1)
    print(len(frames), 'pictures,', W, 'x', H)

if __name__ == '__main__': main()
