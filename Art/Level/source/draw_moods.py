"""The same place at another hour: how a place looks at night, in a storm, on fire or under the eclipse. Each entry of MOODS is a level of its own."""
import importlib
from draw_parts import *

STARS = ramp('8c98d8 d0d8f8 ffffff')
CLEAR = (1, 2, 3)                                                          # stands for the open sky while a far picture is drawn

def warm(c): return c[0] > 205 and c[1] > 130 and c[2] < 150 and c[0] - c[2] > 80      # flames and gold keep their light
def wither(c): r, g, b = c; return (g, (r + g) * .44, min(r, b) * .7) if g > r else c   # green and water turn to straw and mud
def ember(c): r, g, b = c; return (min(255, b * 1.1), g * .62, r * .66) if b > r else c   # blue rock turns red, and the crystals turn to fire
def same(c): return c

def tone(M, much=1., keep=.8):
    """Returns the change of colour of a mood; much: 1 for scenery, less for what she stands on"""
    grey, tint, add, first = M['grey'], np.array(M['tint']), np.array(M['add']), M.get('first', same)
    def f(c):
        o = np.array(c, float); v = np.array(first(c), float); n = (v * (1 - grey) + v.mean() * grey) * tint + add; k = much * (1 - keep if warm(c) else 1); return tuple(int(min(255, max(0, q))) for q in o * (1 - k) + n * k)
    return f

# ------------------------------------------------------------ skies
def heaven(M):
    """The mood's own sky"""
    a = sky(ramp(M['sky']), (92, 118, 142, 164, 184, 202, 218)); r = random.Random(M['base']); kind = M['kind']
    if kind == 'night':
        for _ in range(110): a.dot(r.randrange(0, 600), r.randrange(60, 200), STARS[r.randrange(3)])
        [a.stamp(r.randrange(4, 590), r.randrange(68, 170), ('.1.', '121', '.1.'), STARS) for _ in range(9)]; x, y, k = M.get('moon', (420, 130, 26)); B = ramp(M['sky']); [a.disc(x, y, k + d, B[i]) for d, i in ((18, 3), (9, 4))]; a.disc(x, y, k, rgb('f0e8d8')); a.disc(x - 2, y - 2, k - 3, rgb('fffcf0')); [a.disc(x + p * k // 10, y + q * k // 10, max(1, k * s // 10), rgb('e0d8d4')) for p, q, s in ((-3, -3, 2), (3, 2, 3), (-2, 5, 1))]
        if M.get('sickle'): a.disc(x + k * .5, y - k * .3, k * .86, B[4])
    if kind == 'eclipse':
        [a.dot(r.randrange(0, 600), r.randrange(60, 170), STARS[r.randrange(2)]) for _ in range(40)]; black_sun(a, *M.get('sun', (300, 146, 34)), ramp(M.get('ring', '7c2c4c b84c4c e88850 fcc874 fff4c8')))
    if kind == 'storm':
        C = ramp(M['cloud']); [a.put(cloud(170 + i * 13 % 40, i, C), i * 74 - 60, 50 + i * 17 % 46) for i in range(9)]; B = ramp(M['bolt'])
        for x in (150, 452):
            P = [(x, 96)]
            while P[-1][1] < 214: P.append((P[-1][0] + r.randrange(-13, 14), P[-1][1] + r.randrange(9, 20)))
            a.line(P, B[0], 7); a.line(P, B[1], 4); a.line(P, B[2], 2); Q = P[len(P) // 2]; a.line([Q, (Q[0] + 14, Q[1] + 16), (Q[0] + 18, Q[1] + 32)], B[1], 2)
    return a

def rain(a, colour, n=420):
    r = random.Random(7)
    for _ in range(n): x, y = r.randrange(0, 600), r.randrange(50, 246); a.line([(x, y), (x - 4, y + 11)], rgb(colour))

# ------------------------------------------------------------ what is added to the near row, at its full light
def lamps(xs, h=56): return lambda a: [a.put(standing_lamp(h), x, 252 - h) for x in xs]
def lanterns(a):
    """Paper lamps on strings across the street"""
    for x0 in range(-20, 825, 141):
        for i in range(142): t = i / 141; a.dot((x0 + i) % 825, 78 + 60 * t * (1 - t) * 2, INK)
        for i, t in enumerate((.18, .5, .82)):
            C = (RED, SPICE[1], SPICE[4])[(i + x0 // 141) % 3]; b = Art(17, 25); b.rect(8, 0, 1, 5, INK); b.oval(1, 5, 15, 15, C[1]); b.oval(1, 5, 11, 14, C[2]); b.oval(4, 7, 7, 10, C[3]); b.rect(5, 4, 7, 2, GOLD[2]); b.rect(5, 19, 7, 2, GOLD[2]); b.rect(8, 21, 1, 4, C[2]); a.put(b.outlined(INK), x0 + 141 * t - 9, 77 + 120 * t * (1 - t), wrap=True)
def fireflies(a):
    r = random.Random(3)
    for _ in range(70): x, y = r.randrange(4, 815), r.randrange(66, 244); a.stamp(x, y, ('.1.', '131', '.1.') if r.random() < .6 else ('..0..', '.121.', '01310', '.121.', '..0..'), ramp('4c9c5c a0e04c d8fc6c fcffc0'))
def fires(a):
    from draw_ember import fire
    [a.put(fire(i), x, 250 - 34) for i, x in enumerate((70, 236, 262, 420, 560, 588, 744))]; r = random.Random(4); [a.rect(r.randrange(0, 820), r.randrange(66, 240), 2, 1 + r.randrange(2), rgb(('ff8c34', 'ffcc50', 'e84430')[r.randrange(3)])) for _ in range(110)]
def flood(C):
    def f(a): t = Art(825, 30); water(t, 0, 30, C, 8); a.put(t, 0, 238); r = random.Random(2); [a.oval(r.randrange(0, 800), r.randrange(241, 262), 15, 4, C[3]) for _ in range(26)]
    return f
def petals(colour):
    def f(a): r = random.Random(5); [a.stamp(r.randrange(0, 815), r.randrange(66, 246), ('.11', '110') if r.random() < .5 else ('11.', '.10'), ramp(colour)) for _ in range(60)]
    return f

# ------------------------------------------------------------ the levels
def mood(base, kind, sky_, grey, tint, add, near=None, **more): return dict(base=base, kind=kind, sky=sky_, grey=grey, tint=tint, add=add, near=near, **more)
MOODS = {
    'GroveStorm': mood('Grove', 'storm', '142c48 1c3c58 28506c 38687c 508088 709890 98b09c c0c8a8', .38, (.50, .68, .76), (8, 20, 34), cloud='0c2038 183450 284864 3c6478', bolt='4c8c9c b0e8e0 ffffff', rain='88b8b8'),
    'TempleStorm': mood('Temple', 'storm', '28284c 383864 4c5078 64708c 8090a0 a0acac c0c4b4 dcd8bc', .42, (.60, .68, .86), (8, 14, 30), flood(ramp('24386c 34588c 4c84a4 8cbcc0 e0f4e8')), cloud='1c1c40 2c3058 444c74 5c688c', bolt='7878b4 d0d0fc ffffff', rain='a8bccc'),
    'HillsStorm': mood('Hills', 'storm', '30204c 442c60 5c3c70 7c5480 a07088 c8948c e4b88c f4d898', .30, (.62, .60, .74), (18, 8, 34), cloud='241840 382454 543868 74507c', bolt='a868c4 f0c0fc ffffff', rain='c0a0bc'),
    'AqueductNight': mood('Aqueduct', 'night', '0c1c4c 142c60 1c3c74 285088 38689c 5084ac 74a4bc a0c4cc', .35, (.42, .60, .82), (8, 14, 44), moon=(300, 140, 40)),
    'JungleNight': mood('Jungle', 'night', '04203c 082c44 0c3c50 144c58 1c6060 2c7868 48946c 74b474', .20, (.36, .56, .72), (4, 12, 34), fireflies, moon=(430, 126, 22), sickle=True),
    'BazaarNight': mood('Bazaar', 'night', '1c1048 28185c 382070 502c84 6c3c94 90509c b86ca0 dc94a0', .15, (.58, .46, .80), (10, 4, 36), lanterns, moon=(160, 124, 20), sickle=True),
    'PalaceNight': mood('Palace', 'night', '08185c 0c2470 143488 20489c 3460ac 4c80bc 74a4c8 a8c8d0', .15, (.48, .52, .82), (6, 6, 40), lamps((40, 205, 370, 535, 700), 60), moon=(190, 136, 30)),
    'TempleNight': mood('Temple', 'night', '200c40 301454 441c64 602874 803878 a44c74 cc6c70 f09870', .20, (.70, .48, .66), (12, 2, 32), lamps(range(14, 825, 58), 48), moon=(450, 120, 18), sickle=True),
    'MineEmber': mood('Mine', 'fire', '', .05, (.92, .86, .84), (6, 0, 6), first=ember),
    'LibraryDusk': mood('Library', 'fire', '', .05, (.92, .54, .50), (16, 0, 10), fires),
    'PaddyEclipse': mood('Paddy', 'eclipse', '240c30 3c143c 5c2044 802c48 a4404c c45c4c e08050 f0a860', .22, (.72, .54, .56), (14, 0, 22), first=wither),
    'HarbourEclipse': mood('Harbour', 'eclipse', '0c1434 142040 203450 304c60 48686c 688474 98a080 c8bc8c', .55, (.52, .64, .66), (4, 8, 24), ring='345868 689080 b0b88c ecdca4 fffce0', sun=(200, 140, 32)),
    'JungleEclipse': mood('Jungle', 'eclipse', '10062c 1c0c40 301454 4c1c68 702878 983880 c05084 e47c90', .55, (.62, .36, .74), (6, 0, 28), petals('8c2c74 fc84b4'), ring='5c1c70 a0308c e0589c fca0b8 fff0f4', sun=(420, 140, 30)),
    'TankEclipse': mood('Tank', 'eclipse', '1c0c2c 30142c 4c1c2c 74282c 9c3c30 c45c34 e08844 f0b464', .30, (.74, .46, .44), (12, 0, 24), first=wither, sun=(330, 142, 40)),
    'PalaceEclipse': mood('Palace', 'eclipse', '0c0424 180834 280c48 40145c 602070 883080 b44c84 dc7c88', .30, (.56, .38, .66), (10, 0, 30), ring='6c1c54 b83c5c f07848 fcc458 fff8c0', sun=(300, 134, 40)),
    'FallsEclipse': mood('Falls', 'eclipse', '14102c 20183c 30284c 443c60 605878 807890 a89ca4 ccc0b4', .72, (.58, .52, .68), (10, 4, 26), ring='4c4468 8c84a0 c4bcc4 f0e8e0 ffffff', sun=(150, 138, 30)),
    'SpireEclipse': mood('Spire', 'eclipse', '08041c 140830 240c44 3c1058 5c186c 882470 bc3c70 f06870', .35, (.66, .36, .52), (10, 0, 30), petals('c04c34 ffb050'), sun=(300, 140, 50)),
}

def restyled(S, M):
    """The blocks change less than the scenery, and their tops least, so that the way stays easy to read"""
    out = {}
    for k, v in S.items():
        if not isinstance(v, (list, tuple)): out[k] = v; continue
        f = tone(M, {'top': .55, 'grass': .55, 'spike': .15, 'trim': .30, 'mote': .1}.get(k, .85), .6); g = lambda q: f(q) if isinstance(q[0], (int, float)) else type(q)(g(p) for p in q); out[k] = g(v)
    return out

def views(name):
    """Returns the near, middle and far pictures of a mood and the style of its blocks"""
    M = MOODS[name]; m = importlib.import_module('draw_' + M['base'].lower()); f = tone(M); near = m.near().recoloured(f); mid = m.mid().recoloured(f)
    if M['kind'] == 'fire': far = m.far().recoloured(f)
    else:
        old, disc = m.sky, Art.disc; m.sky = lambda C, e: Art(600, 350, CLEAR); Art.disc = lambda s, x, y, r, c: None if s.w == 600 and r >= 20 else disc(s, x, y, r, c)      # no second sun
        try: far = m.far()
        finally: m.sky, Art.disc = old, disc
        open_ = (np.asarray(far.im)[..., :3] == CLEAR).all(-1); far = far.recoloured(f); g = np.array(far.im); g[open_] = np.asarray(heaven(M).im)[open_]; far._set(g)
        if M['kind'] == 'storm': rain(far, M['rain'])
    if M['near']: M['near'](near)
    return near, mid, far, restyled(m.STYLE, M)
