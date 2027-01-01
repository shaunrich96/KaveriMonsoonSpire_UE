"""Any painted place but the temple: cuts its paintings up and puts its rows, blocks and story pieces together.

A place has four paintings in painted/<place>/: far.jpg, the whole background; mid.jpg, one strip that stands on the bottom edge, with its ground;
near.jpg, separate things in a row, the tallest first; tiles.jpg, three strips one under the other: walkway, wall and ledge. All but far stand on plain magenta.
PLACES says how each place uses them. A place at another hour (places.MOODS) has no paintings of its own: it takes those of its base and changes the light."""
import random, zlib
from paint_kit import *
from places import GATES, INDOORS, MOODS, STORIES, number, opened, tone
import paint_temple as temple

DEEP, N, W = '1c1322', 5, 3300
# air: the colour of the distance and how much of it lies on the middle row. behind: what the near row is mixed with. dark: what the ground sinks into
# tint: the colour of its carved stone, if not that of its wall. floor: how light the walkway and the ledges are. tall, big, small: how high the first, the second and the other things stand. roof: a ceiling closes the top. hang: lamps on chains
def place(air='7f9cc4', haze=.30, behind='5a5478', dark=DEEP, light=.80, tall=850, big=560, small=1., roof=False, hang=0, ground=1., mote='ffe282', street=.85, many=4, sky=.85, sun=1., floor=1.04, tint=None):
    return dict(air=air, haze=haze, behind=behind, dark=dark, light=light, tall=tall, big=big, small=small, roof=roof, hang=hang, ground=ground, mote=mote, street=street, many=many, sky=sky, sun=sun, floor=floor, tint=tint)
VIOLET = {'spire', 'core', 'crown', 'mine', 'lore'}                             # places with violet in them: there only plain magenta counts as background
COVERED = {'jungle': [(1, 147, 196, 46, 50)], 'spire': [(1, 144, 212, 46, 48)], 'ember': [(1, 140, 212, 46, 48), (1, 134, 368, 58, 62)]}                                       # small seated figures that get a lotus instead: (which thing, x, y, width, height)
PLACES = {
    'Bazaar': place(air='e0a088', behind='6a4468', mote='ffd070', sky=.60, sun=.94),
    'Jungle': place(air='a8c8a0', behind='3c5a58', mote='d8f090', haze=.34, tall=1000, ground=1.25),
    'Aqueduct': place(air='94c4d0', behind='34606c', mote='a8f0ff', ground=1.1, sky=.72, sun=.92, floor=.88),
    'Grove': place(air='e8c4a0', behind='6a5468', mote='ffe08c', tall=900, sky=.72, sun=.92, floor=.92),
    'Library': place(air='b88858', behind='5c3a38', mote='ffd890', haze=.36, roof=True, hang=3, tall=960, sky=.8, sun=.86, floor=.86),
    'Mine': place(air='5c5a94', behind='34305c', mote='ffb060', haze=.34, roof=True, hang=2, tall=900, big=600, ground=1.2, sky=.6, sun=.66, floor=.95, tint=(104, 100, 128)),
    'Palace': place(air='e8c8a8', behind='6a4a68', mote='ffe08c', sky=.72, sun=.90, floor=.90, ground=.92, hang=2),
    'Spire': place(air='a8b0dc', behind='4a4a84', mote='c8e0ff', haze=.34, sky=.72, sun=.90, floor=.92),
    'Core': place(air='7c3440', behind='3c1c34', mote='ff9048', haze=.30, ground=1.3, sky=.62, sun=.74, floor=1.1, tint=(96, 78, 92)),
    'Paddy': place(air='a4c4d4', behind='4c6070', mote='f0f0a0', sky=.70, sun=.92, ground=1.1),
    'Harbour': place(air='9cc4dc', behind='4a5c80', mote='e8f8ff', sky=.70, sun=.92, floor=.92),
    'Mangrove': place(air='7ca890', behind='2c4c50', mote='c8f08c', haze=.34, tall=960, ground=1.25, sky=.86, sun=1.05),
    'Tank': place(air='a8c8dc', behind='6a5a70', mote='ffe8a0', sky=.68, sun=.88, floor=.90),
    'Falls': place(air='a4d0dc', behind='34607c', mote='d8f8ff', haze=.34, tall=960, sky=.70, sun=.90, floor=.92),
    'Reef': place(air='70b8d0', behind='285a80', mote='c8f8ff', haze=.34, sky=.80, sun=.94, floor=.92),
    'Hills': place(air='b8ccd0', behind='4c6470', mote='f0f8d0', sky=.70, sun=.90),
    'Bamboo': place(air='a8c890', behind='3c5c50', mote='e0f090', haze=.34, tall=1000, sky=.80, sun=.94),
    'Boulder': place(air='e0c0a0', behind='6c5468', mote='ffe0a0', sky=.70, sun=.90, floor=.94),
    'Ember': place(air='b86050', behind='542c40', mote='ffa050', haze=.32, sky=.74, sun=.84),
    'Gorge': place(air='a0bcd0', behind='4c5470', mote='e0f0ff', haze=.32, tall=940, sky=.72, sun=.90),
    'Jasmine': place(air='d8c0d0', behind='5c5470', mote='fff8f0', sky=.72, sun=.90),
    'Banyan': place(air='88b098', behind='34504c', mote='e0f0a0', haze=.36, tall=1000, sky=.80, sun=.92, hang=2),
    'Weavers': place(air='e0c0a0', behind='6a4a60', mote='ffe0a0', sky=.70, sun=.92),
    'Carver': place(air='c8a080', behind='5c4048', mote='ffe0b0', haze=.36, roof=True, hang=3, tall=960, sky=.78, sun=.86, floor=.92),
    'Fort': place(air='c0ccd4', behind='5c5870', mote='fff0c0', sky=.70, sun=.90, floor=.94),
    'Festival': place(air='8898cc', behind='4c4070', mote='ffd880', sky=.76, sun=.92, hang=4),
    'Drums': place(air='9c4c3c', behind='501c34', mote='ffc870', haze=.36, roof=True, hang=3, tall=960, sky=.80, sun=.86, tint=(150, 104, 80)),
    'Foundry': place(air='b85c38', behind='54283c', mote='ffa848', haze=.34, tall=940, sky=.74, sun=.80),
    'Puppet': place(air='e0a860', behind='5c2c40', mote='ffe8a0', haze=.30, roof=True, hang=2, tall=900, sky=.74, sun=.84, tint=(156, 112, 78)),
    'Riverbed': place(air='a88c94', behind='544460', mote='e8d0b8', haze=.34, sky=.84, sun=.96),
    'Crown': place(air='5c4c94', behind='2c2458', mote='b8c8ff', haze=.32, tall=940, sky=.84, sun=1.),
    'Sanctum': place(air='8cc4c8', behind='34586c', mote='c8f8e8', haze=.34, tall=1000, big=500, ground=1.1, sky=.86, sun=.92, floor=.96),
    'Saltpan': place(air='d0b8dc', behind='605c8c', mote='fff0f8', sky=.72, sun=.88, floor=.84, ground=.92),
}

def light(kind, sky, grey, tint, add): return dict(kind=kind, sky=sky, grey=grey, tint=tint, add=add, base='')
# the places beside the fifty levels: whose paintings they take, and in what light
OTHERS = {
    'Courtyard': ('Temple', light('dusk', '5c4c9c 8058a0 a8649c d07894 f09088 fcb080 ffd08c ffe8ac', .06, (1.04, .84, .84), (12, 2, 16))),
    'SanctumSpring': ('Sanctum', light('fire', '', .0, (1.0, 1.04, .90), (6, 6, 0))),                   # a spring under the dry lands
    'SanctumFalls': ('Sanctum', light('fire', '', .15, (.72, .92, 1.22), (0, 8, 22))),                  # behind a fall in the water country
    'SanctumMist': ('Sanctum', light('fire', '', .40, (1.08, .92, 1.10), (26, 16, 34))),                # among the clouds of the hills
    'SanctumLamps': ('Sanctum', light('night', '180c40 24104c 341858 4c2064 682c6c 883c70 ac5074 d47078', .35, (.98, .62, .82), (14, 2, 26))),      # a lamp-lit tank in the festival town
    'SanctumLast': ('Sanctum', light('night', '080820 0c0c2c 14143c 20204c 2c2c5c 3c3c70 505488 6c74a4', .55, (.58, .64, .92), (4, 6, 30))),       # the last clear pool under the eclipse
}

def runs(m, gap, least):
    """Where a row of yes and no is yes, forgetting gaps and specks: [(start, end)]"""
    out = []; at = np.where(m)[0]
    for i in at:
        if out and i - out[-1][1] <= gap: out[-1][1] = i + 1
        else: out.append([i, i + 1])
    return [(a, b) for a, b in out if b - a >= least]

def clean(folder, name):
    """A painting whose reds have lost the magenta that shone into them"""
    a = painting(folder, name).copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); m = (b > g + 30) & (r > b * 1.12) & (r > 90); a[..., 2] = np.where(m, g + (b - g) // 5, b)
    if folder not in VIOLET: over = np.minimum(r, b) - g; m = ~m & (over > 14) & (np.abs(r - b) < 60); a[..., 0] = np.where(m, r - over, r); a[..., 2] = np.where(m, b - over, a[..., 2])
    return a

def parts(m):
    """Numbers the separate islands of a mask"""
    out = np.zeros(m.shape, int); n = 0; H, W_ = m.shape
    for y, x in zip(*np.where(m)):
        if out[y, x]: continue
        n += 1; out[y, x] = n; todo = [(y, x)]
        while todo:
            q, p = todo.pop()
            for v, u in ((q - 1, p), (q + 1, p), (q, p - 1), (q, p + 1), (q - 1, p - 1), (q + 1, p + 1), (q - 1, p + 1), (q + 1, p - 1)):
                if 0 <= v < H and 0 <= u < W_ and m[v, u] and not out[v, u]: out[v, u] = n; todo.append((v, u))
    return out, n

def items(folder, name='near'):
    """The separate things on a painting, from left to right. Loose roots, ropes and sparks go with what is nearest"""
    most = {'near': 6, 'gate': 2}.get(name, 4); a = clean(folder, name); H, W_ = a.shape[0] // 4 * 4, a.shape[1] // 4 * 4; a = a[:H, :W_]; m = a[..., 3].reshape(H // 4, 4, W_ // 4, 4).max((1, 3)) > 0; mark, n = parts(m)
    size = np.bincount(mark.ravel(), minlength=n + 1); size[0] = 0; great = [k for k in np.argsort(-size)[:most] if size[k] > 60]; where = {k: np.argwhere(mark == k) for k in great}; home = np.zeros(n + 1, int)
    for k in range(1, n + 1):
        if k in great: home[k] = k
        elif size[k] > 1: c = np.argwhere(mark == k).mean(0); home[k] = min(great, key=lambda g: ((where[g] - c) ** 2).sum(1).min())
    mark = np.repeat(np.repeat(home[mark], 4, 0), 4, 1); out = []
    for k in sorted(great, key=lambda k: where[k][:, 1].mean()): c = a.copy(); c[mark != k] = 0; out.append(piece(c, 0, 0, W_, H))
    for i, x, y, w, h in COVERED.get(folder if name == 'near' else name, ()): f = temple.lotus_panel(w); f = f[:h] if len(f) > h else f; t = out[i]; near_ = t[max(0, y - 20):y + h + 20, max(0, x - 40):x + w + 40]; near_ = near_[near_[..., 3] > 0][:, :3]; c = np.median(near_, 0); f = stone(f, c); k = min(1.2, np.percentile(near_.mean(1), 70) / f[..., :3].mean()); put(t, shade(f, k), x, y + (h - len(f)) // 2)
    return out

_strips = {}
def strips(folder):
    """Walkway, wall and ledge, without their ends. Two places share a painting"""
    if folder in _strips: return _strips[folder]
    file = next(f[:-4] for f in sorted(os.listdir(os.path.join(PAINTED, 'tiles'))) if folder in f[:-4].split('_')); second = 3 * (file.split('_')[0] != folder)
    a = clean('tiles', file); full = (a[..., 3] > 0).mean(1) > .30; out = _strips[folder] = []
    if folder == 'harbour': g = a[..., 1].astype(int); a[..., 1] = np.maximum(g, (a[..., 0].astype(int) * 11 + a[..., 2]) // 13); a[..., 2] = np.minimum(a[..., 2], a[..., 1])      # its pale planks had soaked up the magenta
    for y0, y1 in runs(full, 6, 40)[second:second + 3]:
        while y1 < len(a) and (a[y1, :, 3] > 0).mean() > .02 and y1 - y0 < 260: y1 += 1
        s = a[max(0, y0 - 3):y1]; xs = np.where((s[:40, :, 3] > 0).mean(0) > .5)[0]; w = xs.max() - xs.min(); out.append(s[:, xs.min() + w // 24:xs.max() - w // 24].copy())
    return out

def ringed(a, period, overlap=70, give=40): return fit_loop(a, 0, min(period, a.shape[1] - overlap - give), overlap, give)
def solid(a):
    """Fills what is see-through with the nearest colour above"""
    a = a.copy()
    for y in range(1, len(a)): m = a[y, :, 3] == 0; a[y, m] = a[y - 1, m]
    m = a[..., 3] == 0; a[m] = (28, 19, 34, 255); return a

# ------------------------------------------------------------ rows
def made_up(folder):
    """A middle row for a place that has no painting of one: its tall things as a colonnade, its great and small things between them, on a low wall of its own blocks"""
    w, h = 1650, 700; a = empty(w, h); top, wall, _ = strips(folder); things = items(folder); wall = sized(ringed(wall, wall.shape[1]), w // 2 + 1, None, False); top = sized(ringed(top, top.shape[1]), w // 2 + 1, None, False)
    def stand(t, x, z, flip=False): put(a, t[:, ::-1] if flip else t, x - t.shape[1] / 2, h - z - len(t), True)
    for i in range(4): x = w * i / 4; stand(shade(sized(things[0], None, 520), .74, '3a3450', .2), x, 100, i % 2); stand(shade(sized(things[1], None, 380), .80, '3a3450', .1), x + w / 8, 100, i % 2)
    for i in range(8): t = things[2 + (i * 3 + 1) % max(1, len(things) - 2)]; stand(shade(sized(t, max(20, round(t.shape[1] * .56))), .92), w * (i + .5) / 8 + (-34, 34)[i % 2], 96, i % 3 == 1)
    for x in (0, w // 2): put(a, shade(wall[:130], .72), x, h - 130); put(a, shade(top[:70], .9), x, h - 150)
    a[-1:] = a[-2:-1]; return a[(a[..., 3] > 0).any(1).argmax():]
def strip(folder): return made_up(folder) if not os.path.exists(os.path.join(PAINTED, folder, 'mid.jpg')) else ringed(painting(folder, 'mid'), painting(folder, 'mid').shape[1] - 130, 90)

def near(folder, P):
    m = strip(folder); H = m.shape[0]; road = solid(m[int(H * P['street']):]); road = sized(road, None, 138, False); k = max(1, round(W / road.shape[1])); w = k * road.shape[1]
    a = empty(w, 1100); y = lambda z: 1100 - z; [put(a, road, i * road.shape[1], y(138)) for i in range(k)]; r = random.Random(zlib.crc32(folder.encode())); things = items(folder); n = P['many']; lot = [w * i // n for i in range(n)]; step = w // n
    if P['roof']:
        wall = strips(folder)[1]; wall = ringed(wall, wall.shape[1]); c = max(1, round(w / wall.shape[1])); wall = sized(wall, w // c + 1, None, False); [put(a, wall[-170:], x, 0) for x in range(0, w, wall.shape[1])]; a[150:158] = shade(a[150:158], .4); a[158:166] = [34, 22, 30, 255]
    tall, big, rest = things[0], things[1], things[2:]
    def stand(t, x, z, flip=False): put(a, t[:, ::-1] if flip else t, x - t.shape[1] / 2, y(z) - len(t), True)
    for i, x in enumerate(lot):                                             # what grows or stands low goes behind, then the great thing, then the tall ones
        t = sized(tall, None, int(P['tall'] * (1, .93, 1.04, .96)[i % 4])); order = rest[i % len(rest):] + rest[:i % len(rest)]; c = x + step / 2
        def low(j, at, z): t = order[j % len(order)]; stand(sized(t, max(24, round(t.shape[1] * .66 * P['small']))), at, z, r.random() < .4)
        if i % 2: low(0, c - step * .30, 116); stand(sized(big, None, P['big']), c, 118); low(1, c + step * .30, 112)
        else: low(0, c - step * .24, 114); low(1, c + step * .02, 118); low(2, c + step * .25, 108)
        stand(t, x, 102, i % 2 == 1)
    for i in range(P['hang']): x = w * (i + .5) / P['hang'] + r.randrange(-60, 60); put(a, temple.hanging_lamp(r.randrange(290, 470)), x, 156 if P['roof'] else -20, True)
    return shade(a, P['light'], P['behind'], .13, .88)

def mid(folder, P): m = strip(folder); m = sized(m, round(m.shape[1] * .72)); return shade(m, .98, P['air'], P['haze'], .9)

def spire(height, free=0):
    """The Spire. The gates she has opened, from the lowest up, shine blue with the freed water; the others are red"""
    a = sized(painting('temple', 'spire')[90:1015, 240:840], None, height); k = height / 740; x = round(239 * k); w = max(3, round(4 * k))
    for y in (522, 483, 415, 385, 352, 318, 282, 248, 188)[:free]:
        y = round(y * k); h = round(9 * k); a[y - h - 3:y + h + 2, x - w - 2:x + w + 3] = (34, 44, 110, 255); a[y - h:y + h, x - w:x + w + 1] = (70, 190, 250, 255); a[y - h // 2:y + h, x - w // 2:x + w // 2 + 1] = (225, 252, 255, 255)
    return a
def far(folder, P, name):
    whole = painting(folder, 'far'); whole = whole[262:752, 382:1222] if folder == 'puppet' else whole      # only the lit cloth, for one stands behind it
    a = shade(sized(whole, 2400), P['sun'], P['air'], .08, P['sky']); over = max(0, len(a) - 1400); a = a[over // 2:][:1400]; o = empty(2400, 1400); o[:len(a)] = a; o[len(a):] = np.median(a[-6:], axis=(0, 1)).astype(np.uint8)
    if name not in INDOORS and not name.startswith('Sanctum'):              # the Spire stands in every open sky, and is higher the closer she has come
        t = spire(700 + number(name), opened(name)); air = '%02x%02x%02x' % tuple(int(v) for v in np.median(a[420:560, :, :3], axis=(0, 1))); put(o, shade(t, 1., air, .30), 1226 - t.shape[1] // 2, 1060 - len(t))
    return o

# ------------------------------------------------------------ blocks
def fit(a, w, scale):
    """A strip that repeats after w"""
    a = sized(a, round(a.shape[1] * scale)); o = 60
    if a.shape[1] < w + o: a = np.concatenate([a, a[:, ::-1]], 1)
    return fit_loop(a, 0, w, o, 0)

def blocks(folder, P):
    top, wall, led = strips(folder); o = {}; body = solid(fit(wall, 500, .85)); H = len(body)
    while len(body) < 640: body = np.concatenate([body, np.roll(body[:H], 230, 1)])
    t = fit(top, 500, min(1., 118 / len(top))); floor = empty(500, 120); put(floor, shade(body[:50], .5), 0, 70); put(floor, t[:120], 0, 0); m = floor[..., 3] == 0; floor[m] = np.roll(floor, 1, 0)[m]; floor = solid(floor); floor[..., 3] = 255
    f = shade(floor, P['floor'], 'ffe8dc', .10, .72); g = sink(shade(body[:400], .64 * P['ground'], '70485c', .16, .78), P['dark'], 20, 300); row = shade(body[H // 2 - 50:H // 2 + 50], .80 * P['ground'], '70485c', .14, .8); l = shade(fit(led, 500, 120 / len(led)), P['floor'], 'ffe8dc', .06, .78)
    lotus = temple.lotus_panel(74); tint = P['tint'] or tuple(int(v) for v in body[..., :3].mean((0, 1)))
    for i in range(N):
        n = str(i + 1); s = slice(i * 100, i * 100 + 100); o['Floor' + n] = (f[:, s], (.5, 70 / 120)); o['Ground' + n] = (g[:, s], (.5, 0)); o['Wall' + n] = (row[:, s], (.5, .5)); led_ = empty(100, 120); put(led_, l[:120, s], 0, 0); o['Ledge' + n] = (led_, (.5, 70 / 120))
        q = g[:, s].copy(); put(q, shade(stone(lotus, tint), .8), 13, 34); o['Relic' + n] = (q, (.5, 0))
    pit = sink(shade(np.concatenate([body[:, 200:300]] * 2)[:624], .42, '2a1c4a', .3), P['dark'], 60, 330, .12); pit[:20] = shade(f[:20, 100:200], .7); o['Pit'] = (pit, (.5, 20 / 624))
    o['Mass'] = (shade(np.concatenate([np.concatenate([body, body[:, :300]], 1)] * 2)[:752], .16, P['dark'], .82), (.5, .5)); return o

# ------------------------------------------------------------ the story
def stone(a, tint, much=.62):
    """Carved stone in the colour of the place. Flames, gold, water and red keep theirs"""
    o = a.copy(); f = a[..., :3].astype(np.float32); hi, lo = f.max(2), f.min(2); grey = f @ np.array([.3, .59, .11], np.float32); t = np.array(tint, np.float32); t = t / max(1, t @ np.array([.3, .59, .11])); own = (f[..., 2] > f[..., 0]) | (f[..., 1] < f[..., 0] * .42) | (hi > 232); k = np.where(own & ((hi - lo) > hi * .3), much * .1, much)[..., None]
    o[..., :3] = np.clip(f * (1 - k) + grey[..., None] * t * k, 0, 255); return o

# picture, which thing on it from the left, width in the game
PIECES = dict(theft=('lore1', 0, 430), gates=('lore1', 1, 430), climb=('lore1', 2, 430), record=('lore1', 3, 330), vessel=('lore2', 0, 260), dry_vessel=('lore2', 1, 260), cloud=('lore2', 2, 330), net=('lore2', 3, 330), altar=('lore3', 0, 330), veena=('lore3', 1, 330), pots=('lore3', 2, 330), bones=('lore3', 3, 330))
def lore(name):
    if name in ('well', 'carving', 'carving2', 'offering'): a = painting('temple', 'story'); x0, y0, x1, y1, w = dict(well=(15, 160, 460, 780, 262), offering=(1170, 390, 1650, 842, 330)).get(name, (505, 210, 1130, 770, 452)); a = piece(a, x0, y0, x1, y1)
    else: s, i, w = PIECES[name]; a = items('lore', s)[i]
    return sized(a, w)

def story(name, tint, P):
    o = {}; calm = lambda a: shade(stone(a, tint), .84, P['behind'], .1, .80)
    for i, p in enumerate(STORIES.get(name, '').split()): o['Story%d' % (i + 1)] = (calm(lore(p)), (.5, 1))
    if number(name) in GATES: o['Door'] = (stone(sized(items('lore', 'gate')[0], 330), tint, .4), (.5, 1))
    if number(name) - 1 in GATES: o['OpenGate'] = (calm(sized(items('lore', 'gate')[1], 330)), (.5, 1))
    return o

# ------------------------------------------------------------ another hour
def graded(a, f, much=1., keep=True):
    """Changes the colours of a picture by a rule for single colours, looked up in a table"""
    g = np.arange(0, 257, 16).clip(0, 255); t = np.array([[[f((r, G, b)) for b in g] for G in g] for r in g], np.float32); c = a[..., :3].astype(np.float32) / 16; i = np.minimum(c.astype(int), 15); d = c - i; out = np.zeros_like(c)
    for x in (0, 1):
        for y in (0, 1):
            for z in (0, 1): out += t[i[..., 0] + x, i[..., 1] + y, i[..., 2] + z] * (np.where(x, d[..., 0], 1 - d[..., 0]) * np.where(y, d[..., 1], 1 - d[..., 1]) * np.where(z, d[..., 2], 1 - d[..., 2]))[..., None]
    c *= 16; r, G, b = c[..., 0], c[..., 1], c[..., 2]; fire = np.clip((r - 150) / 40, 0, 1) * np.clip(((r - b) / np.maximum(r, 1) - .60) / .10, 0, 1) * (G > r * .36) * (much if keep else 0)      # flames and polished gold keep their light
    k = (much * (1 - .85 * fire))[..., None]; o = a.copy(); o[..., :3] = np.clip(c * (1 - k) + out * k, 0, 255); return o

def heaven(a, M, f):
    """The painted background in the mood's own sky: its brightness picks a colour of that sky, dark above and light below"""
    ramp = np.array([[int(c[i:i + 2], 16) for i in (0, 2, 4)] for c in M['sky'].split()], np.float32); l = a[..., :3] @ np.array([.3, .59, .11]) / 255; h = np.clip(np.arange(len(a)) / 1060, 0, 1)[:, None]; k = np.clip(h * 5.2 + (l - .55) * 4.2, 0, 7); i = np.minimum(k.astype(int), 6); d = (k - i)[..., None]; s = ramp[i] * (1 - d) + ramp[i + 1] * d
    o = graded(a, f, 1., False); w = np.clip((1010 - np.arange(len(a))) / 300, .25, .92)[:, None, None]; o[..., :3] = np.clip(o[..., :3] * (1 - w) + s * w, 0, 255); return o

def rainy(a, colour, n):
    r = random.Random(7); c = [int(colour[i:i + 2], 16) for i in (0, 2, 4)]; H, W_ = a.shape[:2]
    for _ in range(n):
        x, y, l = r.randrange(20, W_), r.randrange(0, H - 60), r.randrange(24, 52)
        for j in range(l): q = a[y + j, x - j // 4]; q[:3] = (q[:3] * .5 + np.array(c) * .5)
def bolts(a, colours, xs):
    from PIL import ImageDraw
    im = Image.fromarray(a); d = ImageDraw.Draw(im); r = random.Random(3)
    for x in xs:
        p = [(x, 330)]
        while p[-1][1] < 830: p.append((p[-1][0] + r.randrange(-52, 56), p[-1][1] + r.randrange(26, 70)))
        q = p[len(p) // 2]; side = [q, (q[0] + 50, q[1] + 56), (q[0] + 66, q[1] + 120)]
        for c, w in zip(colours.split(), (9, 5, 2)): d.line(p, '#' + c, w, 'curve'); d.line(side, '#' + c, max(2, w // 2), 'curve')
    return np.array(im)

def burning_ring(a, height):
    """The ring round the black sun keeps its fire, with a glow round it, when everything else is dimmed"""
    t = sized(painting('temple', 'spire')[90:1015, 240:840], None, height)[:round(height * .16)]; f = t.astype(int); m = (t[..., 3] > 0) & (f[..., 0] > 170) & (f[..., 0] > f[..., 2] + 60); x0, y0 = 1226 - t.shape[1] // 2, 1060 - height; ys, xs = np.where(m); cy, cx = y0 + (ys.min() + xs.max() - xs.min() + ys.min()) / 2, x0 + (xs.min() + xs.max()) / 2; R = (xs.max() - xs.min()) / 2
    Y, X = np.mgrid[:len(a), :a.shape[1]]; d = np.hypot(X - cx, Y - cy) - R; k = (np.clip(1 - d / 90, 0, 1) ** 2 * (d > 0) * .55)[..., None]; a[..., :3] = a[..., :3] * (1 - k) + np.array((255, 150, 60)) * k; w = a[y0:y0 + len(t), x0:x0 + t.shape[1]]; w[m] = t[m]

def mooded(M, pics, name=''):
    kind = M['kind']; f = tone(M, 1., 0 if kind == 'storm' else .9); g = tone(M, .55, .7); out = {}
    for n, (a, at) in pics.items():
        if n == 'Far':
            a = graded(a, f) if kind == 'fire' else heaven(a, M, f); r = random.Random(M['base'])
            if kind in ('night', 'eclipse'):
                for _ in range(260 if kind == 'night' else 110):
                    x, y, s = r.randrange(4, 2390), r.randrange(260, 760), r.choice((2, 2, 3))
                    if a[y, x, :3].mean() < 120: a[y:y + s, x:x + s, :3] = (232, 236, 255)
            if kind == 'eclipse' and name not in INDOORS: burning_ring(a, 700 + number(name))
            if kind == 'storm': a = bolts(a, M['bolt'], (640, 1760)); rainy(a, M['rain'], 900)
        elif n in ('Near', 'Mid', 'Pit', 'Mass') or n[:5] in ('Story', 'OpenG'): a = graded(a, f, 1., n != 'Mid')
        elif n != 'Mote': a = graded(a, g)
        out[n] = (a, at)
    if 'lit' in M: out['Near'] = (alight(out['Near'][0], M['lit']), out['Near'][1])
    return out

def alight(a, what):
    """Puts burning things into the near row, which keep their light: fireflies, fires on the ground, broad and dull so that nobody takes them for the jets that hurt, or lamps on their stands and on chains"""
    a = a.copy(); W_ = a.shape[1]; r = random.Random(4)
    if what == 'lamps':
        def dim(t): f = t[..., :3].astype(int); lit = ((f[..., 0] > 225) & (f[..., 1] > 120))[..., None]; o = shade(t, .66, '4c2c5c', .24); o[..., :3] = np.where(lit, t[..., :3], o[..., :3]); return o      # only the flames are bright: golden lions prowl here
        lamp = dim(piece(painting('temple', 'near'), 650, 400, 795, 866))
        for i in range(6): t = sized(lamp, None, r.randrange(250, 300)); put(a, t, W_ * (i + .5) / 6 + r.randrange(-60, 60) - t.shape[1] / 2, 1100 - 108 - len(t), True)
        for i in range(5): put(a, dim(temple.hanging_lamp(r.randrange(330, 520))), W_ * (i + .1) / 5 + r.randrange(-50, 50), 100, True)
        return a
    if what == 'fireflies':
        for _ in range(90):
            x, y, n = r.randrange(20, W_ - 20), r.randrange(330, 960), r.choice((2, 3, 3, 4)); Y, X = np.mgrid[-14:15, -14:15]; glow = np.clip(1 - np.hypot(X, Y) / (4 * n), 0, 1)[..., None] * .45; q = a[y - 14:y + 15, x - 14:x + 15]; q[..., :3] = q[..., :3] * (1 - glow) + np.array((196, 240, 90)) * glow
            a[y - n // 2:y - n // 2 + n, x - n // 2:x - n // 2 + n] = (236, 255, 150, 255)
        return a
    flames = [temple.traps()['Flame%d' % i][0] for i in (1, 2, 3, 4)]
    for i in range(20): t = flames[i % 4]; t = t[(t[..., 3] > 0).any(1).argmax():]; h = r.choice((34, 44, 56, 90)); t = shade(sized(t, h * 3 // 4, h, False), .62, '8c2c28', .34); put(a, t[:, ::-1] if i % 2 else t, W_ * (i // 3 + .5) / 7 + r.randrange(-130, 130), 1100 - 106 - len(t), True)
    return a

def mote(c): a = empty(8, 8); a[2:6, 1:7] = a[1:7, 2:6] = [int(c[i:i + 2], 16) for i in (0, 2, 4)] + [255]; a[3:5, 3:5] = 255; return a

# ------------------------------------------------------------ the courtyard
def yard():
    """The near row where she learned to dance: the stage, the neem tree, a swing, and what a house's court has"""
    road = temple.street(); w = 2 * road.shape[1]; a = empty(w, 1100); y = lambda z: 1100 - z; [put(a, road, x, y(138)) for x in (0, w // 2)]; a[y(138) + 125:] = a[y(138) + 124]
    tree, stage, tulsi, drum, pots, swing = items('courtyard'); whole = empty(tree.shape[1] + 84, len(tree)); put(whole, tree[:510, :150:-1], 0, 8); put(whole, tree, 84, 0); tree = whole      # its crown is cut off on the painting
    lamp = piece(painting('temple', 'near'), 650, 400, 795, 866); fern = piece(painting('temple', 'near'), 1125, 520, 1440, 866)
    def stand(t, h, x, z=112, flip=False): t = sized(t, None, h); put(a, t[:, ::-1] if flip else t, x - t.shape[1] / 2, y(z) - h, True)
    for x, h in ((160, 190), (1420, 170), (2240, 200), (2950, 170)): stand(fern, h, x, 128)
    stand(tree, 960, 1690, 116); stand(tree, 820, 3190, 116, True); stand(stage, 740, 760, 118); stand(swing, 430, 2120, 114); stand(stage, 560, 2690, 118)
    for x in (300, 1225, 2370, 3010): stand(lamp, 270, x)
    for t, h, x in ((tulsi, 280, 1350), (tulsi, 250, 60), (drum, 130, 1500), (pots, 160, 1880), (pots, 140, 2450), (drum, 120, 3060)): stand(t, h, x, 106)
    return shade(a, .84, '5a5478', .10, .90)

def shrines():
    """The nine lamps for the nine gates, which burn once she has been past their gate, and the stone where she took her first steps"""
    lit = sized(piece(painting('temple', 'near'), 650, 400, 795, 866), None, 200); cold = lit.copy(); r, g, b = (cold[..., i].astype(int) for i in range(3)); fire = np.zeros(cold.shape[:2], bool); top = round(len(cold) * .25)
    f = (r > 225) & (g > 60); f[top:] = False; c = cold.shape[1] // 2; f[:, c - 9:c + 9] = False; fire[:] = grown(f, 3); fire[top:] = False; fire[:, c - 9:c + 9] = False; cold[fire] = 0; cold = shade(cold, .62, '4c4470', .22, .35)
    leaf = lotus_ring(); return {'GateLamp': (cold, (.5, 1)), 'GateLampLit': (lit, (.5, 1)), 'DanceStone': (leaf, (.5, 1))}

def lotus_ring():
    """A round stone seen flat, with the temple's lotus cut into it"""
    from PIL import ImageDraw
    w, h, k = 256, 68, 4; im = Image.new('RGBA', (w * k, h * k)); d = ImageDraw.Draw(im); oval = lambda cy, rx, ry, c: d.ellipse([(w / 2 - rx) * k, (cy - ry) * k, (w / 2 + rx) * k, (cy + ry) * k], fill=c)
    oval(39, 127, 27.5, '#2c1c30'); oval(38, 125, 26, '#7c5850'); oval(29, 127, 28, '#2c1c30'); oval(29, 125, 26.5, '#f0c890'); oval(29.5, 118, 24.5, '#8c6050'); oval(30, 115, 23, '#c4946c')
    for n, far_, wide, back, front in ((16, 1., .17, '#6c4040', '#e0a478'), (10, .72, .24, '#6c4040', '#f0bc88'), (7, .44, .32, '#6c4040', '#fcd8a0')):
        for grow, c in ((1.07, back), (.88, front)):
            for i in range(n):
                t = 2 * np.pi * (i + .5) / n; f = [(q * far_ * grow, side * wide * np.sin(np.pi * min(1, q * 1.02)) ** .8 * grow) for side in (1, -1) for q in (np.linspace(.1, 1, 14) if side == 1 else np.linspace(1, .1, 14))]
                d.polygon([((w / 2 + 108 * (q * np.cos(t) - v * np.sin(t))) * k, (30 + 21.5 * (q * np.sin(t) + v * np.cos(t))) * k) for q, v in f], fill=c)
    oval(30, 15, 3.6, '#6c4040'); oval(29.6, 13, 2.8, '#ffd45c'); return sized(np.array(im), w, h)

def beside(name):
    base, M = OTHERS[name]
    if base == 'Temple': o = {n: p for n, p in temple.pictures().items() if n[:5] != 'Story'}; o['Near'] = (yard(), (.5, 1))
    else: o = {**pictures(base), **(blocks('deep', PLACES[base]) if name in ('SanctumFalls', 'SanctumLast') else {})}      # these two have the slate floor
    o = mooded(M, o); return {**o, **shrines()} if name == 'Courtyard' else o

def pictures(name):
    if name in OTHERS: return beside(name)
    base = MOODS[name]['base'] if name in MOODS else name
    if base == 'Temple': o = {n: p for n, p in temple.pictures().items() if n[:4] in ('Far', 'Mid', 'Near', 'Pit', 'Mass', 'Mote') or n[:5] in ('Floor', 'Groun', 'Wall1', 'Wall2', 'Wall3', 'Wall4', 'Wall5', 'Ledge', 'Relic')}; P = place(); tint = (150, 118, 80)
    else:
        P = PLACES[base]; F = base.lower(); m = mid(F, P); o = {'Far': (far(F, P, name), (.5, .5)), 'Mid': (m, (.5, 1 + 64 / len(m))), 'Near': (near(F, P), (.5, 1)), 'Mote': (mote(P['mote']), (.5, .5)), **blocks(F, P)}; tint = P['tint'] or tuple(int(v) for v in strips(F)[1][..., :3].mean((0, 1)))
    o.update(story(name, tint, P)); return mooded(MOODS[name], o, name) if name in MOODS else o
