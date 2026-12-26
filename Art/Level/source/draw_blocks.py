"""The blocks she stands on and the traps, drawn pixel by pixel. A place gives its colours in a style: see draw_bazaar.STYLE.

What can be stood on has the brightest edge on the screen and what hurts is pale steel, so both stand out from the scenery.
"""
from pixel_kit import *

STEEL = ramp('3c3a78 6e74b4 a8b8dc e4f0f8 ffffff')
FIRE = ramp('b02850 f05038 ff9838 ffd850 fff8c0')

def lip(a, S, seed, y=0):
    """The upper side of a floor, seen from slightly above, its bright edge and the shadow under it"""
    T = S['top']; a.rect(0, y, 25, 5, T[2]); a.rect(0, y, 25, 1, T[1]); r = random.Random(seed); k = (8, 15, 11)[seed % 3]; a.rect(k, y + 1, 1, 4, T[1]); a.rect((k + 5) % 25, y + 2, 5, 1, T[3])
    a.rect(0, y + 5, 25, 4, T[3]); a.rect(0, y + 5, 25, 1, T[4]); a.rect(k, y + 5, 1, 4, T[1]); a.rect(k + 1, y + 6, 1, 2, T[4]); a.rect(0, y + 9, 25, 1, S['ink'])

def bricks(a, y0, y1, C, seed, h=6, w=12):
    """Courses of stone. Only some stones get a light edge, the rest stay calm"""
    r = random.Random(seed); a.rect(0, y0, a.w, y1 - y0, C[1])
    for j, y in enumerate(range(y0, y1, h)):
        a.rect(0, min(y1, y + h) - 1, a.w, 1, C[0])
        for i in range(-1, a.w // w + 1):
            x = i * w + (j % 2) * (w // 2) + (0 if a.w % w == 0 else i * (a.w % w) // max(1, a.w // w)); a.rect(x, y, 1, min(h, y1 - y), C[0])
            if r.random() < .42: a.rect(x + 1, y, w - 2, 1, C[2]); a.rect(x + 1, y, 1, min(h - 2, y1 - y), C[2])

def grass(a, S, seed, y=0):
    """A floor of grass: its upper side, tufts along the edge, and blades that hang over it"""
    G = S['grass']; r = random.Random(seed + 40); a.rect(0, y, 25, 9, G[2]); a.rect(0, y, 25, 1, G[1]); [a.rect(r.randrange(0, 21), y + r.randrange(1, 5), 4, 1, G[3]) for _ in range(4)]; a.rect(0, y + 5, 25, 1, G[4]); a.rect(0, y + 6, 25, 2, G[3])
    for x in range(25): n = (2, 4, 3, 5, 3)[(x * 2 + seed) % 5]; a.rect(x, y + 8, 1, n, G[3] if n > 3 else G[2]); a.dot(x, y + 8 + n, S['ink']); a.dot(x, y + 7 + n, G[1])
    for x in (4 + seed * 3, 15 + seed * 2): a.stamp(x % 22, y - 0, ('4.3', '434', '.3.'), G)

def earth(a, y0, y1, C, seed):
    """Soil: one flat colour with rounded stones and a few roots"""
    r = random.Random(seed); a.rect(0, y0, a.w, y1 - y0, C[1])
    for k in range(max(1, (y1 - y0) * a.w // 210)):
        x, y = r.randrange(1, a.w - 9), r.randrange(y0 + 1, max(y0 + 2, y1 - 6)); a.stamp(x, y, (('.1111.', '122211', '122110', '.1000.'), ('.111..', '12211.', '122110', '111100', '.0000.'), ('111', '110', '.0.'))[k % 3], (C[0], C[2], S_LIGHT(C)))
def S_LIGHT(C): return tuple(min(255, round(v * 1.14 + 6)) for v in C[2])

def rough(a, y0, y1, C, seed, glow=None):
    """Living rock: large flat faces and, where there is lava, bright cracks"""
    r = random.Random(seed); a.rect(0, y0, a.w, y1 - y0, C[1]); h = y1 - y0
    for j in range(max(1, h // 11)):
        y = y0 + j * 11; e = min(y1, y + 11)
        for i in range(-1, 2): x = i * 25 + (j * 9 + seed % 3 * 0) % 25; a.poly([(x + 1, y + 1), (x + 10, y), (x + 13, min(e, y + 6)), (x + 4, min(e, y + 9))], C[2]); a.line([(x + 14, y), (x + 16, min(e - 1, y + 6)), (x + 13, e - 1)], glow or C[0]); a.line([(x + 13, e - 1), (x + 25, e - 1 - (j % 2))], C[0])

def body(a, y0, y1, S, k, seed):
    C = S['body'][k]; kind = S.get('kind', 'brick')
    if kind == 'earth': earth(a, y0, y1, C, seed)
    elif kind == 'rock': rough(a, y0, y1, C, seed, S.get('glow') if k == 0 else None if k > 1 else S.get('glow2'))
    else: bricks(a, y0, y1, C, seed, *((h, 12) if (h := S.get('course')) else ()))

def frieze(a, y, S, x0=0, n=5):
    C = S.get('fringe', S['trim'])
    for i in range(n): a.stamp(x0 + i * 5, y, ('33333', '23332', '12221', '.111.'), C)

def block(S, seed):
    a = Art(25, 30); body(a, 10, 30, S, 0, seed)
    if 'grass' in S: grass(a, S, seed); return a
    lip(a, S, seed)
    if S.get('frieze', True): a.rect(0, 10, 25, 4, S['body'][0][0]); frieze(a, 10, S)
    return a

def ground(S, seed):
    """The ground sinks into one flat dark colour"""
    a = Art(25, 100); C = S['body']; y = 0
    for k, end in enumerate((24, 48)): body(a, y, end, S, k + 1, seed * 5 + k); y = end
    a.rect(0, y, 25, 100 - y, C[3][1]); r = random.Random(seed)
    for _ in range(2): q, v = r.randrange(2, 14), r.randrange(y + 3, 80); a.rect(q, v, 8, 1, C[3][2]); a.rect(q, v, 1, 3, C[3][2])
    return a

def buried(S, seed):
    """Ground with something in it, so that a long floor is not the same all the way: a carved panel or a lamp niche in masonry; roots, a lost pot or fish bones in soil; a vein of colour in rock"""
    g = ground(S, seed); a = Art(25, 109); a.put(g, 0, 9); a.rect(0, 0, 25, 9, S['body'][1][1]); C = S['body']; I = S['ink']; T = S['trim']; kind = S.get('kind', 'brick'); L = [C[2][0], C[2][1], C[1][2], C[0][2]]
    if kind == 'brick' and seed == 0: a.rect(3, 12, 19, 27, C[2][0]); a.rect(4, 13, 17, 25, C[1][1]); a.rect(4, 13, 17, 1, C[0][2]); a.rect(4, 13, 1, 25, C[0][2]); a.rect(6, 16, 13, 19, C[2][1]); a.stamp(6, 19, ('......3......', '...3..3..3...', '....33333....', '..3.32223.3..', '...3322233...', '.33322122333.', '...3322233...', '..3.32223.3..', '....33333....', '...3..3..3...', '......3......'), L)
    elif kind == 'brick' and seed == 1: a.oval(6, 13, 13, 14, I); a.rect(6, 20, 13, 18, I); a.oval(8, 15, 9, 12, C[3][1]); a.rect(8, 21, 9, 15, C[3][1]); a.rect(5, 37, 15, 3, C[0][2]); a.rect(5, 39, 15, 1, C[2][0]); a.stamp(9, 27, ('...4...', '..343..', '..343..', '...4...', '1222221', '.12221.', '..111..'), T)
    elif kind == 'brick': [a.rect(0, y, 25, 1, q) for y, q in ((14, C[0][2]), (15, C[1][1]), (24, C[1][1]), (25, C[2][0]))]; a.rect(0, 16, 25, 8, C[2][1]); [a.stamp(x, 17, ('..3..', '.323.', '32123', '.323.', '..3..', '..1..'), L) for x in (1, 7, 13, 19)]; a.line([(5, 30), (8, 35), (6, 40), (10, 47)], C[2][0]); a.line([(6, 30), (9, 35)], C[1][2])
    elif kind == 'earth' and seed == 0:
        for x, d in ((6, 2), (13, -3), (19, 1)): P = [(x, 0), (x + d, 12), (x - d, 24), (x + d * 2, 38)]; a.line(P, I, 3); a.line(P, C[0][1], 1); a.line([(x + d, 12), (x + d * 3, 20)], C[0][1])
    elif kind == 'earth' and seed == 1: a.oval(5, 17, 15, 14, I); a.oval(6, 18, 13, 12, T[1]); a.oval(7, 19, 7, 7, T[2]); a.rect(9, 14, 7, 4, I); a.rect(10, 15, 5, 2, T[2]); [a.dot(x, 24 + x % 2, T[4]) for x in range(7, 18)]; a.line([(15, 19), (13, 23), (16, 28)], I)
    elif kind == 'earth': B = (I, *S.get('bone', ((176, 150, 140), (232, 216, 190)))); a.stamp(3, 18, ('...00.0.0.0.......', '.00220202020...00.', '0221222222222002.0', '02222222222222220.', '.00220202020..0020', '...00.0.0.0.....0.'), [B[0], B[1], B[2]])
    else:
        for x, h, w in (((8, 20, 4), (16, 13, 3), (3, 10, 2)), ((13, 16, 3), (6, 11, 3), (20, 9, 2)), ((10, 11, 3), (18, 17, 3)))[seed]:
            y = 40; a.poly([(x - w - 1, y), (x - w - 1, y - h + 4), (x, y - h - 2), (x + w + 1, y - h + 4), (x + w + 1, y)], I); a.poly([(x - w, y), (x - w, y - h + 4), (x, y - h), (x + w, y - h + 4), (x + w, y)], T[1]); a.poly([(x - w, y), (x - w, y - h + 4), (x, y - h), (x, y)], T[2]); a.line([(x - w, y - h + 4), (x, y - h)], T[4]); a.line([(x - w + 1, y - h + 6), (x - w + 1, y - 2)], T[3])
        a.poly([(0, 40), (6, 37), (14, 39), (24, 36), (24, 43), (0, 43)], C[2][1]); a.line([(0, 40), (6, 37), (14, 39), (24, 36)], C[1][2])
    o = Art(25, 100); o.put(a, 0, -9); return o

def wall(S, seed): a = Art(25, 25); body(a, 0, 25, S, 0, seed + 9); return a
def mass(S):
    a = Art(200, 188, S['body'][3][1]); r = random.Random(5)
    for _ in range(38): x, y = r.randrange(0, 190), r.randrange(0, 180); a.rect(x, y, 9, 1, S['body'][3][2]); a.rect(x, y, 1, 4, S['body'][3][2])
    return a

def ledge(S, seed):
    """A platform in the air: the same bright edge on carved wood, with a cloth border hanging down"""
    a = Art(25, 30); lip(a, S, seed) if 'grass' not in S else None; W = S['wood']; a.rect(0, 10, 25, 5, W[2]); a.rect(0, 10, 25, 1, W[1]); a.rect(0, 14, 25, 1, W[0])
    for x in range(2, 25, 5): a.stamp(x - 1, 11, ('.4.', '434', '.4.'), W)
    for i in range(5): C = S['cloths'][(i + seed) % 2]; a.stamp(i * 5, 15, ('02220', '02221', '03221', '02221', '02221', '.021.', '..0..'), C)
    a.rect(0, 15, 25, 1, S['ink']); a.rect(0, 16, 25, 1, S['trim'][3])
    if 'grass' in S: grass(a, S, seed)
    return a

def pit(S):
    """The back wall of a pit: a dark shaft, with the light from above ending in steps"""
    C = S['body']; a = Art(25, 156); E = S.get('grass', S['top']); a.rect(0, 0, 25, 5, E[1]); a.rect(0, 0, 25, 1, E[2]); a.rect(0, 5, 25, 1, S['ink']); body(a, 6, 20, S, 2, 3); body(a, 20, 55, S, 3, 4); a.rect(0, 55, 25, 101, C[3][0]); a.rect(0, 54, 25, 3, C[1][1]); a.rect(0, 54, 25, 1, C[1][2]); return a

def spikes(S):
    a = Art(25, 28); M = S.get('spike', STEEL)
    for x, h in ((3, 18), (15, 17), (9, 24), (21, 21)):
        y = 25 - h; a.poly([(x, y - 1), (x - 4, 25), (x + 4, 25)], S['ink']); a.poly([(x, y + 1), (x - 3, 25), (x + 2, 25)], M[2]); a.poly([(x, y + 1), (x - 3, 25), (x - 1, 25)], M[4]); a.line([(x, y + 1), (x + 2, 25)], M[1])
    a.rect(0, 23, 25, 5, S['ink']); a.rect(0, 24, 25, 4, S['trim'][1]); a.rect(0, 24, 25, 1, S['trim'][3]); return a

def crusher(S):
    """A studded block with teeth. Flat on top, because she can stand on it"""
    a = Art(38, 33); W = S['wood']; T = S['trim']; a.rect(0, 0, 38, 24, S['ink']); a.rect(1, 1, 36, 22, W[2]); a.rect(1, 1, 36, 3, S['top'][4]); a.rect(1, 3, 36, 1, S['top'][2])
    for y in (4, 19): a.rect(1, y, 36, 4, T[2]); a.rect(1, y, 36, 1, T[3]); a.rect(1, y + 3, 36, 1, T[0]); [a.rect(x, y + 1, 2, 1, T[4]) for x in range(4, 36, 7)]
    a.rect(1, 8, 36, 11, W[2]); a.rect(1, 8, 36, 1, W[1]); a.disc(18.5, 13, 6, S['ink']); a.disc(18.5, 13, 5, T[2]); a.disc(17.8, 12.3, 3, T[3]); a.disc(17, 11, 1, T[4])
    for x in (4, 29): a.stamp(x, 10, ('..3..', '.343.', '34143', '.343.', '..3..'), T)
    for x in range(5, 38, 7): a.poly([(x - 4, 24), (x + 4, 24), (x, 33)], S['ink']); a.poly([(x - 3, 24), (x + 2, 24), (x, 31)], STEEL[2]); a.poly([(x - 3, 24), (x - 1, 24), (x, 31)], STEEL[4]); a.line([(x + 2, 24), (x, 31)], STEEL[1])
    return a

def coconuts(S):
    """The crusher of the grove: a crate of coconuts"""
    a = Art(38, 33); W = S['wood']; I = S['ink']; a.rect(0, 0, 38, 30, I); a.rect(1, 6, 36, 23, W[1])
    for y in (8, 16):
        for x in range(5, 38, 9): u = x + (y % 16 and 0); a.disc(u, y + 3, 5, I); a.disc(u, y + 3, 4, SPICE_NUT[1]); a.disc(u - 1, y + 2, 2, SPICE_NUT[2]); a.dot(u - 2, y + 1, SPICE_NUT[3])
    for y, h in ((1, 5), (22, 7)): a.rect(1, y, 36, h, W[3]); a.rect(1, y, 36, 1, W[4]); a.rect(1, y + h - 1, 36, 1, W[1])
    for x in (1, 32): a.rect(x, 1, 5, 28, W[2]); a.rect(x, 1, 1, 28, W[4]); a.rect(x + 5, 6, 1, 16, I); a.rect(x + 1, 3, 2, 2, W[0]); a.rect(x + 1, 24, 2, 2, W[0])
    a.rect(1, 1, 36, 1, W[4]); [a.poly([(x - 3, 29), (x + 3, 29), (x, 32)], I) for x in (7, 19, 31)]; return a
SPICE_NUT = ramp('5c2444 a05038 d08048 f4c070')

def blade(S):
    a = Art(38, 38); I = S['ink']; T = S['trim']; o = Art(38, 38); o.disc(18.5, 17, 17.5, STEEL[2]); o.disc(18, 16, 15.5, STEEL[4]); o.disc(18.5, 14.5, 15, STEEL[2]); g = np.array(o.im); yy, xx = np.mgrid[:38, :38]; g[(np.hypot(xx - 18.5, yy - 8) < 14.5) | (yy < 12)] = 0; o._set(g); b = o.outlined(I); a.put(b, -1, -1)
    a.rect(15, 0, 8, 24, I); a.rect(16, 0, 6, 23, T[2]); a.rect(16, 0, 2, 23, T[4]); a.rect(21, 0, 1, 23, T[1]); a.disc(18.5, 20, 5, I); a.disc(18.5, 20, 4, T[2]); a.disc(18, 19, 2, T[4]); return a
def chain(S): T = S['trim']; a = Art(4, 12); a.stamp(0, 0, ('.33.', '3..2', '3..2', '3..2', '3..2', '.22.', '.31.', '.31.', '.31.', '.31.', '.31.', '.21.'), T); return a
def jet(S):
    a = Art(21, 12); T = S['trim']; I = S['ink']; a.oval(1, 2, 19, 13, I); a.oval(2, 3, 17, 13, T[2]); a.oval(3, 3, 8, 7, T[3]); a.rect(5, 5, 3, 1, T[4]); a.rect(2, 0, 17, 4, I); a.rect(3, 0, 15, 3, T[3]); a.rect(3, 0, 8, 1, T[4]); a.rect(6, 1, 9, 2, I); a.rect(0, 10, 21, 2, I); a.rect(1, 10, 19, 1, T[1]); return a
def flame(k):
    """A jet of fire in four pictures: round tongues that climb"""
    a = Art(21, 68)
    for t, (c, s) in enumerate(((FIRE[0], 1.), (FIRE[1], .86), (FIRE[2], .66), (FIRE[4], .38))):
        for i in range(9): v = (i + k / 4.) / 9; y = 67 - v * 62; w = (3.5 + 6.5 * math.sin(math.pi * min(1, v * .9 + .18)) ** .8) * s; x = 10 + 2.4 * math.sin(i * 2.1 + k * 1.57) * v; h = 7 * s + 1; y += (1 - s) * 5; a.poly([(x - w, y), (x + math.sin(i * 2.1) * 2, y - h - 4 * s), (x + w, y)], c); a.oval(round(x - w), round(y - w * .5), round(w * 2), round(w), c)
    return a
def cart(S):
    """The moving platform: a wooden cart"""
    a = Art(50, 22); W = S['wood']; I = S['ink']; T = S['top']; a.rect(0, 0, 50, 10, I); a.rect(1, 0, 48, 3, T[2]); a.rect(1, 3, 48, 2, T[4]); a.rect(1, 5, 48, 4, W[2]); a.rect(1, 5, 48, 1, W[1])
    for x in range(7, 46, 9): a.rect(x, 0, 1, 5, T[1]); a.rect(x - 2, 6, 5, 2, S['trim'][3])
    for x in (12, 37):
        a.disc(x, 14, 7, I); a.disc(x, 14, 6, W[3]); a.disc(x, 14, 4, W[0]); a.rect(x - 4, 14, 9, 1, W[4]); a.rect(x, 10, 1, 9, W[4]); [a.dot(x + d * e, 14 + d, W[3]) for d in (-3, -2, 2, 3) for e in (-1, 1)]; a.disc(x, 14, 1, S['trim'][4])
    return a
def crumble(S):
    a = Art(25, 17); C = S['body'][0]; T = S['top']; I = S['ink']; a.rect(0, 0, 25, 10, I); a.rect(0, 0, 25, 3, T[1]); a.rect(0, 3, 25, 4, T[3]); a.rect(0, 3, 25, 1, T[4]); a.poly([(0, 8), (24, 8), (21, 13), (16, 11), (12, 16), (7, 12), (3, 14)], I); a.poly([(1, 7), (23, 7), (20, 11), (16, 9), (12, 14), (7, 10), (3, 12)], C[1]); a.rect(1, 7, 23, 1, C[0]); a.line([(8, 1), (10, 4), (8, 7), (11, 12)], I); a.line([(18, 2), (16, 5), (19, 8)], I); return a
def raindrop(c): a = Art(3, 9); a.line([(2, 0), (0, 8)], c); a.dot(0, 7, STEEL[4]); a.dot(0, 8, STEEL[4]); return a
def mote(c): a = Art(3, 3); a.stamp(0, 0, ('.0.', '010', '.0.'), [c, FIRE[4]]); return a

MIDDLE, FOOT = (.5, .5), (.5, 1)
def blocks(S):
    """Every block and trap, each with the point it is held at"""
    o = {'Mass': (mass(S), MIDDLE), 'Pit': (pit(S), (.5, 5 / 156)), 'Spikes': (spikes(S), FOOT), 'Crusher': (S.get('crusher', crusher)(S), MIDDLE), 'Blade': (blade(S), MIDDLE), 'Chain': (chain(S), (.5, 0)), 'Jet': (jet(S), FOOT), 'Raft': (cart(S), (.5, 2.5 / 22)), 'Crumble': (crumble(S), (.5, 2.5 / 17)), 'Mote': ((raindrop if S.get('rain') else mote)(S['mote']), MIDDLE)}
    for i in range(3): o['Floor%d' % (i + 1)] = (block(S, i), (.5, 17.5 / 30)); o['Ground%d' % (i + 1)] = (ground(S, i), (.5, 0)); o['Relic%d' % (i + 1)] = (buried(S, i), (.5, 0)); o['Wall%d' % (i + 1)] = (wall(S, i), MIDDLE)
    for i in range(2): o['Ledge%d' % (i + 1)] = (ledge(S, i), (.5, 17.5 / 30))
    for k in range(4): o['Flame%d' % (k + 1)] = (flame(k), FOOT)
    return o
