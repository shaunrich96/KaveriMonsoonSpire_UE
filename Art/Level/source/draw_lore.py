"""What tells the story in the scenery: the Spire with its nine gates, the hoarded rain, and what the drought has left behind.

The rain was stolen and shut behind nine gates. Until the first gate she finds dry tanks and empty pots; behind it the stolen water is kept, in sealed vessels and chained clouds;
the last lands lie under the eclipse. LEVELS puts the places in the order of the game, and STORIES says which pieces stand in each.
"""
from draw_parts import *

LEVELS = ['Temple', 'Bazaar', 'Jungle', 'Aqueduct', 'Grove', 'Library', 'Mine', 'Palace', 'Spire', 'Core',
          'Paddy', 'Harbour', 'GroveStorm', 'Mangrove', 'Tank', 'Saltpan', 'TempleStorm', 'Falls', 'AqueductNight', 'Reef',
          'Hills', 'Bamboo', 'JungleNight', 'Boulder', 'Ember', 'Gorge', 'MineEmber', 'Jasmine', 'HillsStorm', 'Banyan',
          'Weavers', 'BazaarNight', 'Carver', 'Fort', 'Festival', 'PalaceNight', 'Drums', 'TempleNight', 'LibraryDusk', 'Foundry',
          'PaddyEclipse', 'HarbourEclipse', 'JungleEclipse', 'TankEclipse', 'Puppet', 'Riverbed', 'PalaceEclipse', 'FallsEclipse', 'SpireEclipse', 'Crown']
GATES = (10, 15, 20, 25, 30, 35, 40, 45, 50)                               # the levels that end at one of the nine gates
BESIDE = ['Courtyard', 'SanctumSpring', 'SanctumFalls', 'SanctumMist', 'SanctumLamps', 'SanctumLast']      # places that are not one of the fifty levels: where she starts from, and the hidden ones
def number(place): return LEVELS.index(place) + 1 if place in LEVELS else 0
def opened(place): return sum(g < number(place) for g in GATES)            # how many gates she has opened before she comes here

RAIN = ramp('1c4c9c 2c84d4 58c4f0 a8f0fc ffffff')
STORM = ramp('28306c 3c5098 6484c4 a0c0e8 e4f4ff')
CULT = ramp('28103c 4c1c64 7c3090 b858b8')
BONE = ramp('8c7078 c8b098 ece0c0 fffce8')

# ------------------------------------------------------------ small parts
def seal(r, open_=False):
    """The eclipse seal of the Asura: a black sun in a ring of brass. Broken once its gate is open"""
    a = Art(2 * r + 13, 2 * r + 13); c = r + 6
    for k in range(12): t = k * math.pi / 6; a.poly([(c + r * math.cos(t - .16), c + r * math.sin(t - .16)), (c + (r + 5) * math.cos(t), c + (r + 5) * math.sin(t)), (c + r * math.cos(t + .16), c + r * math.sin(t + .16))], GOLD[2] if k in (5, 6, 7, 8, 9) else GOLD[1])
    a.disc(c, c, r, GOLD[1]); a.disc(c - 1, c - 1, r - 1, GOLD[3]); a.disc(c, c, r - 2, GOLD[1]); a.disc(c, c, r - 3, rgb('140824')); a.disc(c + 1, c + 1, max(1, r - 5), rgb('24103c'))
    if open_: a.line([(c - r, c - 3), (c - 2, c), (c + 1, c + 3), (c + r, c + 1)], RAIN[3], 2); a.line([(c - 2, c), (c - 4, c + r)], RAIN[2])
    return a.outlined(INK)
def links(a, P, G=GOLD):
    """A chain along the points P"""
    d = 0
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = max(1, round(math.hypot(x1 - x0, y1 - y0)))
        for i in range(n): x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n; k = d % 6; w = 1 if k in (0, 5) else 2; a.rect(round(x) - 2, round(y) - 1, 5, 3, INK) if k % 3 == 0 else None; d += 1
    d = 0
    for (x0, y0), (x1, y1) in zip(P, P[1:]):
        n = max(1, round(math.hypot(x1 - x0, y1 - y0)))
        for i in range(n): x, y = x0 + (x1 - x0) * i / n, y0 + (y1 - y0) * i / n; k = d % 6; a.rect(round(x) - (k < 4), round(y), 1 + 2 * (k < 4), 1, G[3] if k < 2 else G[2] if k < 4 else G[1]); d += 1
def sag(x0, y0, x1, y1, dip, n=10): return [(x0 + (x1 - x0) * t, y0 + (y1 - y0) * t + dip * 4 * t * (1 - t)) for t in [k / n for k in range(n + 1)]]
def drop(a, x, y, big=False): a.stamp(x, y, ('..3..', '..3..', '.232.', '23432', '12321', '.121.') if big else ('.3.', '232', '121'), RAIN)
def plinth(w, h, C):
    a = Art(w, h); slab(a, 3, 0, w - 6, 5, C); a.rect(6, 5, w - 12, h - 10, C[2]); a.rect(6, 5, 3, h - 10, C[3]); a.rect(w - 10, 5, 4, h - 10, C[1]); slab(a, 0, h - 5, w, 5, C)
    for x in range(12, w - 14, 9): a.stamp(x, 5 + (h - 10) // 2 - 2, ('..4..', '.434.', '43134', '.434.', '..4..')[:max(3, min(5, h - 11))], C)
    return a
def dancer(pose, C):
    """A dancer in relief, of the line that Kaveri comes from: bent knees, a hand on the hip or raised, hair in a bun with flowers, and a pleated cloth"""
    a = Art(40, 54); c = 20; B, H, D, K = C[3], C[4], C[1], C[0]
    hip, neck = (c + pose['lean'], 29), (c - pose['lean'] // 2, 15); x, y = neck[0] + pose['head'], neck[1] - 6
    def limb(P, *w):
        for k, (p, q) in enumerate(zip(P, P[1:])): a.line([p, q], K, w[k] + 2)
        for k, (p, q) in enumerate(zip(P, P[1:])): a.line([p, q], B, w[k]); a.line([(p[0] - 1, p[1]), (q[0] - 1, q[1])], H)
    arms = [[(neck[0] + (4 if e[0] > 0 else -4), neck[1] + 3), (c + e[0], e[1]), (c + h[0], h[1])] for e, h in pose['arms']]
    for P in arms: limb(P, 3, 2); a.rect(P[1][0] - 1, P[1][1], 3, 1, C[2])
    a.disc(x + 4, y - 2, 4, K); a.disc(x, y, 5, K); a.rect(neck[0] - 2, neck[1] - 3, 5, 5, K); a.rect(neck[0] - 1, neck[1] - 3, 3, 5, B)
    a.rect(x - 4, y - 2, 6, 5, B); a.rect(x - 3, y + 3, 4, 1, B); a.rect(x - 4, y - 2, 3, 3, H); a.dot(x - 3, y, K); a.dot(x, y, K); a.rect(x - 4, y - 4, 8, 2, D); a.stamp(x + 3, y - 5, ('4.4', '.4.'), C); a.dot(x - 1, y - 5, H); a.dot(x + 3, y + 3, H)
    for knee, foot in pose['legs']: limb([hip, (c + knee[0], knee[1]), (c + foot[0], foot[1])], 6, 3); a.rect(c + foot[0] - 3, foot[1], 5, 2, B); a.rect(c + foot[0] - 2, foot[1] - 3, 4, 1, H)
    L, R_ = neck[0] - 5, neck[0] + 5; a.poly([(L - 1, neck[1]), (R_ + 1, neck[1]), (hip[0] + 5, hip[1]), (hip[0] - 5, hip[1])], K); a.poly([(L, neck[1] + 1), (R_, neck[1] + 1), (neck[0] + 3, neck[1] + 8), (hip[0] + 4, hip[1]), (hip[0] - 4, hip[1]), (neck[0] - 3, neck[1] + 8)], B); a.rect(L + 1, neck[1] + 4, 9, 3, D); a.rect(L + 1, neck[1] + 4, 4, 1, C[2]); a.line([(L, neck[1] + 1), (neck[0], neck[1] + 4), (R_, neck[1] + 1)], H)
    a.poly([(hip[0] - 6, hip[1] - 1), (hip[0] + 6, hip[1] - 1), (hip[0] + 9, hip[1] + 7), (hip[0] + 1, hip[1] + 13), (hip[0] - 1, hip[1] + 13), (hip[0] - 9, hip[1] + 7)], K); a.poly([(hip[0] - 5, hip[1]), (hip[0] + 5, hip[1]), (hip[0] + 7, hip[1] + 6), (hip[0], hip[1] + 11), (hip[0] - 7, hip[1] + 6)], C[2]); [a.line([(hip[0] + k, hip[1] + 1), (hip[0] + k * 1.5, hip[1] + 8)], D) for k in (-3, 0, 3)]; a.rect(hip[0] - 5, hip[1] - 1, 11, 2, H); a.dot(hip[0], hip[1] + 1, H); return a
POSES = [dict(lean=2, head=1, legs=(((-11, 37), (-8, 50)), ((12, 37), (8, 50))), arms=(((-13, 14), (-10, 3)), ((12, 22), (3, 27)))),
         dict(lean=-2, head=-1, legs=(((-9, 38), (-9, 50)), ((13, 33), (3, 38))), arms=(((-13, 20), (-17, 11)), ((13, 16), (15, 5)))),
         dict(lean=1, head=0, legs=(((-12, 36), (-13, 49)), ((12, 36), (13, 49))), arms=(((-10, 9), (-1, 1)), ((11, 9), (2, 1)))),
         dict(lean=3, head=2, legs=(((-10, 38), (-7, 50)), ((10, 31), (17, 40))), arms=(((-13, 17), (-18, 21)), ((11, 13), (17, 8))))]

# ------------------------------------------------------------ the pieces. C is the stone of the place
def carving(C, first=0):
    """A row of carved dancers between pillars: the women who danced for the rain before her"""
    n = 3; a = Art(n * 46 + 22, 104); W = a.w; slab(a, 0, 94, W, 10, C); slab(a, 4, 86, W - 8, 8, C); a.rect(8, 20, W - 16, 66, C[0])
    for i in range(n):
        x = 13 + i * 46; a.rect(x + 2, 26, 38, 60, C[1]); a.rect(x + 2, 26, 38, 2, C[0]); [a.stamp(x + 3 + k * 6, 28, ('22222', '.121.', '..1..'), C) for k in range(6)]; a.rect(x + 2, 84, 38, 2, C[0]); a.put(dancer(POSES[(i + first) % 4], C), x + 1, 32)
    for i in range(n + 1): x = 5 + i * 46; slab(a, x, 20, 10, 66, C); slab(a, x - 2, 20, 14, 5, C); slab(a, x - 1, 48, 12, 9, C); a.stamp(x + 3, 50, ('.4.', '414', '.4.'), C); slab(a, x - 2, 80, 14, 6, C)
    slab(a, 0, 12, W, 8, C); [a.stamp(x, 14, ('.4.', '414', '.4.'), C) for x in range(5, W - 6, 9)]; a.rect(4, 7, W - 8, 5, C[2]); a.rect(4, 7, W - 8, 1, C[4]); [a.stamp(x, 1, ('..4..', '.343.', '33233', '33133', '32123', '32123'), C) for x in range(8, W - 12, 15)]; return a.outlined(INK)

def tale(C, part=0):
    """A painted panel that tells how the rain was stolen: 0 he takes the clouds, 1 he shuts them behind the gates, 2 she climbs"""
    a = Art(132, 98); a.rect(6, 12, 120, 74, INK); S = [ramp('342058 582c74 8c4080 d06c78'), ramp('1c1840 30205c 502c78 884890'), ramp('6c2c60 b04860 ec7c50 fcc068')][part]
    for k, y in enumerate((14, 34, 52, 66)): a.rect(8, y, 116, 84 - y, S[k])
    if part == 0:                                                           # a horned shadow reaches over the land and pulls the clouds in
        [a.put(cloud(w, s, STORM[:4]), x, y) for x, y, w, s in ((74, 20, 44, 1), (86, 40, 38, 2))]; K = rgb('180828')
        a.poly([(8, 84), (8, 54), (14, 47), (24, 45), (40, 45), (50, 50), (55, 62), (52, 84)], K); a.rect(26, 40, 12, 8, K); a.oval(22, 26, 20, 20, K); a.poly([(23, 32), (13, 27), (11, 17), (17, 23), (27, 27)], K); a.poly([(41, 32), (51, 27), (53, 17), (47, 23), (37, 27)], K); a.poly([(26, 27), (32, 18), (38, 27)], GOLD[2]); a.line([(26, 27), (32, 18)], GOLD[4]); a.rect(24, 27, 16, 2, GOLD[3])
        a.line([(48, 52), (64, 50), (80, 38)], K, 7); a.line([(50, 62), (66, 66), (82, 56)], K, 7); [a.line([(80, y), (88, y + d)], K, 2) for y in (38, 56) for d in (-6, -1, 4)]; [a.rect(x, y, 3, 7, GOLD[2]) for x, y in ((61, 47), (62, 62))]
        a.poly([(25, 33), (30, 35), (25, 36)], FIRE_EYE); a.poly([(39, 33), (34, 35), (39, 36)], FIRE_EYE); a.rect(27, 40, 11, 2, RED[2]); a.dot(28, 42, CLOTH[3]); a.dot(36, 42, CLOTH[3]); a.line([(16, 50), (32, 59), (48, 50)], GOLD[2], 2); a.disc(32, 60, 3, GOLD[3]); [drop(a, x, y) for x, y in ((92, 66), (100, 72), (110, 64), (76, 72))]
        [a.poly([(x, 84), (x + 5, 77), (x + 10, 84)], S[0]) for x in range(56, 122, 11)]
    if part == 1:                                                           # nine gates, one above the other, and the rain above them
        [a.put(cloud(38, s, STORM[:4]), x, y) for x, y, s in ((20, 16, 1), (74, 15, 2), (48, 12, 3))]
        for i in range(9): w = 62 - i * 5; y = 78 - i * 6; a.rect(66 - w // 2, y, w, 6, S[2] if i % 2 else rgb('6c3c80')); a.rect(66 - w // 2, y, w, 1, S[3]); a.rect(64, y + 1, 4, 5, RED[2]); a.dot(65, y + 3, GOLD[3])
        for x0, x1 in ((10, 40), (122, 92)): links(a, sag(x0, 60, x1, 24, 8), GOLD)
        s = seal(6); a.put(s, 66 - s.w // 2, 18)
    if part == 2:                                                           # a small dancer on the steps, rain behind her
        for i in range(9): a.rect(8 + i * 11, 80 - i * 5, 116 - i * 11, 5, rgb('5c2c60') if i % 2 else rgb('6c3468')); a.rect(8 + i * 11, 80 - i * 5, 116 - i * 11, 1, S[3])
        r = random.Random(3); [a.line([(x, y), (x - 2, y + 5)], RAIN[2]) for x, y in ((r.randrange(12, 122), r.randrange(16, 36)) for _ in range(26))]; d = dancer(POSES[3], [rgb('581c3c'), rgb('58203c'), BLUE[1], rgb('a85c3c'), rgb('e09458')]); [a.line([(56 + k, 23 + k), (46, 25 + k), (37, 32 + k), (32, 30 + k * 2)], rgb(q), 3) for k, q in ((4, '9c1c68'), (2, 'd83484'), (0, 'f868ac'))]; a.put(d.flipped(), 38, 14); a.poly([(52, 17), (60, 15), (65, 19), (60, 20), (56, 24), (52, 26)], rgb('d83484')); a.put(seal(5), 104, 16)
    for r_, c in ((0, 2), (1, 4), (4, 1)): [a.rect(*q, C[c]) for q in ((r_, 6 + r_, 132 - 2 * r_, 1), (r_, 91 - r_, 132 - 2 * r_, 1), (r_, 6 + r_, 1, 86 - 2 * r_), (131 - r_, 6 + r_, 1, 86 - 2 * r_))]
    for q in ((0, 6, 132, 7), (0, 85, 132, 9)): slab(a, *q, C); [a.stamp(x, q[1] + 2, ('.4.', '414', '.4.'), C) for x in range(5, 128, 9)]
    slab(a, 0, 12, 7, 74, C); slab(a, 125, 12, 7, 74, C); a.rect(14, 94, 8, 4, C[1]); a.rect(110, 94, 8, 4, C[1]); [flowers(a, x, x + 22, 11, 2) for x in range(0, 131, 22)]; return a.outlined(INK)
FIRE_EYE = rgb('ffb030')

def vessel(C, full=True):
    """A brass vessel taller than a man, full of stolen rain, chained and shut with the seal of the eclipse"""
    p = [16, 17, 17, 15, 13, 12, 12, 13, 15, 18, 21, 24, 26, 28, 30, 31, 32, 33, 33, 34, 34, 34, 34, 34, 34, 33, 33, 32, 32, 31, 30, 29, 28, 26, 25, 23, 21, 19, 17, 15]; p = [q for q in p for _ in (0, 1)]; a = Art(108, 126); b = turned(p, GOLD); y0 = 26; a.put(b, 54 - b.w // 2, y0)
    m = a.mask(); c = 54
    for y, C2 in ((y0 + 22, 1), (y0 + 25, 4), (y0 + 52, 1), (y0 + 55, 4)): [a.dot(x, y + round(3 * (1 - ((x - c) / 36) ** 2)), GOLD[C2]) for x in range(a.w) if m[y, x]]
    for x in range(24, 86, 8):
        if m[y0 + 60, x] and m[y0 + 60, x + 4]: a.stamp(x, y0 + 60 + round(3 * (1 - ((x - c) / 36) ** 2)), ('..3..', '.343.', '34143', '.343.', '..1..'), GOLD)
    if full: a.rect(39, y0 - 2, 30, 4, RAIN[2]); a.rect(39, y0 - 2, 30, 1, RAIN[4]); [a.rect(x, y0 + 1, 2, h, RAIN[3 if x % 4 else 2]) for x, h in ((42, 11), (46, 6), (63, 16), (66, 8))]; [drop(a, x, y, True) for x, y in ((44, 8), (60, 3), (52, 14))]
    else: a.oval(41, y0 - 2, 26, 5, INK); a.line([(66, y0 + 14), (62, y0 + 26), (68, y0 + 34), (63, y0 + 46), (67, y0 + 58)], INK, 2); a.line([(63, y0 + 46), (56, y0 + 52)], INK)
    a.rect(36, y0 + 78, 36, 3, GOLD[1]); a.put(plinth(80, 20, C), 14, 106)
    if full: links(a, sag(20, 104, 88, y0 + 30, 14)); links(a, sag(88, 104, 20, y0 + 30, 14)); s = seal(9); a.put(s, c - s.w // 2, y0 + 34)
    return a.outlined(INK)

def bound_cloud(C):
    """A rain cloud held down by chains. Its rain falls upwards, towards the Spire"""
    a = Art(132, 124); b = cloud(104, 7, STORM[1:]); a.put(b.outlined(INK), 13, 34); r = random.Random(4)
    for _ in range(16): x, y = r.randrange(24, 108), r.randrange(4, 34); a.line([(x, y), (x + 2, y - 5)], RAIN[2]); a.dot(x, y + 1, RAIN[4])
    a.poly([(66, 46), (58, 60), (65, 60), (60, 72), (74, 56), (67, 56), (72, 46)], INK); a.poly([(67, 48), (61, 58), (67, 58), (63, 68), (71, 57), (65, 57), (70, 48)], GOLD[4])
    for x, u in ((10, 34), (122, 98)):
        a.put(plinth(20, 16, C), x - 10, 108); a.disc(x, 105, 4, INK); a.disc(x, 105, 3, GOLD[2]); a.disc(x, 105, 1, INK); links(a, sag(x, 101, u, 74, 5))
    links(a, sag(18, 62, 114, 62, 7)); return a

def well(C, water_=False):
    """A village well with its wheel, and pots waiting in a row. Dry, with cracked earth round it"""
    a = Art(128, 92); base = 90; a.rect(26, 22, 5, 52, WOOD[2]); a.rect(26, 22, 2, 52, WOOD[4]); a.rect(75, 22, 5, 52, WOOD[2]); a.rect(75, 22, 2, 52, WOOD[4]); a.rect(20, 18, 66, 6, WOOD[3]); a.rect(20, 18, 66, 1, WOOD[4]); a.rect(20, 23, 66, 1, WOOD[0])
    tiles(a, 32, 74, 4, 17, 14); a.rect(30, 1, 46, 4, ROOF[2]); a.rect(30, 1, 46, 1, ROOF[4]); a.disc(53, 30, 7, WOOD[1]); a.disc(53, 30, 5, WOOD[3]); a.disc(53, 30, 2, WOOD[0]); a.rect(47, 30, 1, 28, SAND[4]); a.rect(59, 30, 1, 14, SAND[4]); a.put(jar('small', CLAY), 55, 42)
    a.oval(14, 54, 78, 16, C[4]); a.oval(19, 56, 68, 11, INK); a.oval(21, 58, 64, 9, RAIN[1] if water_ else DEEP[1]); a.poly([(14, 62), (91, 62), (91, 84), (86, 90), (19, 90), (14, 84)], C[2]); a.oval(14, 54, 78, 16, C[3]); a.oval(14, 54, 76, 14, C[4]); a.oval(20, 57, 66, 10, INK); a.oval(22, 60, 62, 7, RAIN[2] if water_ else DEEP[2])
    for j, y in enumerate((70, 76, 82, 88)): a.rect(14 + (j == 3) * 4, y, 78 - (j == 3) * 8, 1, C[0]); [a.rect(x, y, 1, 6, C[0]) for x in range(18 + j % 2 * 6, 90, 12) if y < 88]; [a.rect(x, y + 1, 9, 1, C[3]) for x in range(19 + j % 2 * 6, 60, 24) if y < 88]
    a.rect(80, 70, 12, 18, C[1]); a = a.outlined(INK)
    for x, k, R_ in ((96, 'big', CLAY), (112, 'round', GOLD), (2, 'round', CLAY)): j = jar(k, R_); a.put(j, x, base + 3 - j.h)
    return a

def cracked(a, x, y, w, C, seed=1):
    """The bed of something that held water: plates of dried mud that curl at their edges"""
    r = random.Random(seed); a.rect(x, y, w, 24, C[1]); a.rect(x, y, w, 1, C[3]); v = y + 1; n = 3
    while v < y + 24:
        q = x - r.randrange(0, 12)
        while q < x + w: k = r.randrange(9 + n * 2, 16 + n * 4); l, e = max(x, q), min(x + w, q + k - 2); (e > l) and (a.rect(l, v, e - l, n, C[2]), a.rect(l, v, e - l, 1, C[3]), a.rect(l, v + n - 1, e - l, 1, C[1])); a.rect(max(x, min(x + w - 1, q + k - 2)), v, 1, n + 1, C[0]); q += k
        a.rect(x, v + n, w, 1, C[0]); v += n + 1; n += 1

def altar(C):
    """An altar of the Parched, who worship the eclipse: a black sun on a stand, purple cloth, and bowls turned over because nobody may drink"""
    a = Art(104, 112); c = 52; s = seal(21); a.rect(c - 2, 50, 5, 34, GOLD[2]); a.rect(c - 2, 50, 1, 34, GOLD[4]); a.put(s, c - s.w // 2, 6); a.put(plinth(88, 26, C), 8, 86)
    a.poly([(20, 80), (84, 80), (88, 94), (16, 94)], CULT[1]); a.rect(20, 78, 64, 6, CULT[2]); a.rect(20, 78, 64, 1, CULT[3]); [a.poly([(x, 84), (x + 10, 84), (x + 5, 102)], CULT[1 + i % 2]) or a.dot(x + 5, 98, GOLD[3]) or a.rect(x, 84, 10, 1, GOLD[3]) for i, x in enumerate(range(18, 82, 11))]
    for x in (28, 70): a.poly([(x - 6, 78), (x + 6, 78), (x + 3, 73), (x - 3, 73)], CLAY[2]); a.rect(x - 6, 77, 13, 1, CLAY[4]); a.rect(x - 2, 73, 4, 1, CLAY[4])
    a = a.outlined(INK)
    for x in (6, 100):
        a.rect(x - 1, 34, 3, 78, INK); a.rect(x, 34, 1, 78, GOLD[3]); f = Art(15, 38); f.poly([(0, 0), (14, 0), (14, 32), (7, 37), (0, 32)], CULT[2]); f.rect(0, 0, 4, 32, CULT[3]); f.rect(0, 0, 15, 2, GOLD[3]); f.disc(7, 14, 4, GOLD[3]); f.disc(7, 14, 3, rgb('140824')); f.rect(3, 24, 9, 1, GOLD[2]); a.put(f.outlined(INK), x - 8, 36)
    return a

def offering(C):
    """What pilgrims left on the way up: a small shrine for lamps, garlands, fruit and pots of the last water"""
    a = Art(92, 84); s = shrine(44, 74, 2, C); a.put(s, 46 - s.w // 2, 84 - s.h); flowers(a, 24, 70, 50, 3)
    for x, t in ((2, standing_lamp(40, tiers=2)), (68, jar('big', GOLD)), (60, jar('small', CLAY)), (22, jar('small', CLAY))): a.put(t, x, 85 - t.h)
    [a.stamp(x, 80, ('.3.', '343', '222'), GOLD) for x in (30, 40, 50)]; return a

def veena(C):
    """A veena on a stand between two lamps, as it is played for the rain"""
    a = Art(112, 70); a.put(plinth(76, 22, C), 18, 48); a.poly([(24, 44), (88, 44), (92, 52), (20, 52)], RED[1]); a.rect(24, 43, 64, 3, RED[2]); a.rect(24, 43, 64, 1, GOLD[3]); a.rect(20, 51, 72, 1, GOLD[3])
    a.line([(30, 33), (90, 22)], INK, 7); a.line([(30, 33), (90, 22)], WOOD[2], 5); a.line([(30, 31), (90, 20)], WOOD[4], 1); [a.rect(40 + k * 4, 29 - round(k * .74), 1, 5, GOLD[3]) for k in range(12)]
    for x, y, r in ((30, 32, 12), (76, 34, 8)): a.disc(x, y, r + 1, INK); a.disc(x, y, r, WOOD[2]); a.disc(x - 1, y - 1, r - 2, WOOD[3]); a.disc(x - 3, y - 3, max(2, r - 7), WOOD[4])
    a.disc(30, 31, 3, WOOD[0]); a.rect(24, 24, 13, 2, BONE[2]); a.line([(28, 29), (91, 18)], CLOTH[3]); a.poly([(88, 24), (92, 18), (99, 14), (104, 18), (100, 21), (97, 20), (95, 25)], INK); a.poly([(89, 23), (93, 19), (99, 15), (102, 18), (96, 19), (94, 24)], GOLD[3]); [a.rect(x, y, 2, 4, WOOD[4]) for x, y in ((84, 27), (90, 26))]
    a = a.outlined(INK); [a.put(standing_lamp(44, tiers=2), x, 72 - 46) for x in (-3, 90)]; return a

def pots(C):
    """Empty water pots in a long row, as people leave them where a tap or a well used to run"""
    a = Art(118, 34); K = (CLAY, GOLD, CLAY, TEAL, CLAY, GOLD, RED + [rgb('ffc8b0')])
    for i, x in enumerate(range(0, 100, 17)): j = jar(('big', 'round', 'tall', 'big', 'round', 'big')[i % 6], K[i % 7]); a.put(j, x, 34 - j.h)
    j = jar('big', CLAY); t = Art(j.h, j.w); t.im = j.im.rotate(90, expand=True); a.put(t, 100, 35 - t.h); a.stamp(97, 30, ('.1.', '121'), RAIN); return a

def bones(C):
    """The ribs of a great fish, half sunk where the water stood"""
    a = Art(126, 54); B = BONE; P = sag(16, 34, 112, 40, -8)
    a.line(P, INK, 6); a.line(P, B[1], 4); a.line([(x, y - 1) for x, y in P], B[3])
    for k in range(9): x = 38 + k * 8; h = round(26 * math.sin(math.pi * (k + 2.2) / 12)); y = 28 + k * .5; q = [(x, y), (x + 5, y - h * .7), (x + 1, y - h)]; a.line(q, INK, 4); a.line(q, B[2], 2); a.dot(x + 4, y - h * .6, B[3]); a.line([(x, y + 3), (x + 3, y + 14)], INK, 3); a.line([(x, y + 3), (x + 3, y + 13)], B[1])
    a.poly([(2, 38), (8, 24), (22, 20), (34, 28), (34, 42), (18, 48), (6, 46)], INK); a.poly([(4, 38), (9, 26), (22, 22), (32, 29), (32, 40), (18, 45), (7, 44)], B[2]); a.poly([(4, 38), (9, 26), (22, 22), (26, 25), (12, 31), (9, 41)], B[3]); a.disc(20, 32, 4, INK); a.line([(4, 40), (18, 41)], INK); a.poly([(110, 38), (124, 26), (120, 40), (125, 52)], INK); a.poly([(112, 39), (122, 30), (118, 40), (122, 49)], B[1])
    a.poly([(0, 54), (8, 47), (30, 45), (60, 48), (96, 46), (126, 54)], C[1]); a.line([(8, 47), (30, 45), (60, 48), (96, 46), (122, 53)], C[3]); return a

def cloud_net(C):
    """A frame of poles with nets, in which clouds are caught on the hills"""
    a = Art(134, 118)
    b = cloud(84, 5, STORM[1:]); a.put(b.outlined(INK), 24, 34)
    for i in range(-6, 14): a.line([(14 + i * 9, 26), (14 + i * 9 + 52, 78)], CLOTH[1]); a.line([(120 - i * 9, 26), (120 - i * 9 - 52, 78)], CLOTH[1])
    g = np.array(a.im); y, x = np.mgrid[:a.h, :a.w]; g[(x < 12) | (x > 122) | (y > 78) | (y < 26)] = 0; a._set(g)
    for x, l in ((10, -4), (122, 4)): a.line([(x + l, 118), (x, 12)], INK, 7); a.line([(x + l, 118), (x, 12)], WOOD[2], 5); a.line([(x + l - 1, 118), (x - 1, 12)], WOOD[4]); [a.rect(x - 4, yy, 9, 3, GOLD[2]) for yy in (24, 60, 96)]
    a.rect(4, 18, 126, 6, INK); a.rect(5, 19, 124, 4, WOOD[3]); a.rect(5, 19, 124, 1, WOOD[4]); a.rect(8, 78, 118, 2, INK); a.rect(8, 78, 118, 1, SAND[4])
    for x in (40, 66, 90): a.line([(x, 80), (x + (66 - x) * .3, 98)], SAND[3]); drop(a, x, 84)
    v = jar('big', GOLD); a.put(v, 56, 119 - v.h); return a

def record(C):
    """A rack of palm leaves on which every rainfall was written. The lower ones have been scraped blank"""
    a = Art(108, 92); a.rect(0, 0, 108, 92, WOOD[1]); a.rect(0, 0, 108, 4, WOOD[4]); a.rect(0, 0, 5, 92, WOOD[3]); a.rect(103, 0, 5, 92, WOOD[2]); a.rect(5, 4, 98, 84, DEEP[1]); r = random.Random(6)
    for j, y in enumerate(range(9, 78, 13)):
        x0 = 9 + j % 2 * 3; P = SAND if j < 3 else BONE; a.rect(x0, y, 86, 8, P[2]); a.rect(x0, y, 86, 1, P[3]); a.rect(x0, y + 7, 86, 1, P[1]); a.rect(x0 - 2, y + 1, 2, 6, P[1]); a.rect(x0 + 86, y + 1, 2, 6, P[1]); a.dot(x0 + 28, y + 4, INK); a.dot(x0 + 58, y + 4, INK)
        if j < 3:
            for v in (y + 2, y + 5):
                q = x0 + 3
                while q < x0 + 82: w = r.randrange(2, 6); a.rect(q, v, w, 1, WOOD[0]); a.dot(q + w // 2, v + 1, WOOD[0]); q += w + 2
        else: a.line([(x0 + 10, y + 5), (x0 + 24, y + 3)], P[1]); a.line([(x0 + 40, y + 5), (x0 + 72, y + 2)], P[1])
        a.line([(x0 + 28, y + 8), (x0 + 28, y + 13)], RED[2]); a.line([(x0 + 58, y + 8), (x0 + 58, y + 13)], RED[2])
    slab(a, 0, 86, 108, 6, WOOD); a = a.outlined(INK); l = jar('small', CLAY); a.put(l, 92, 94 - l.h); return a

PIECES = dict(carving=carving, carving2=lambda C: carving(C, 2), theft=lambda C: tale(C, 0), gates=lambda C: tale(C, 1), climb=lambda C: tale(C, 2), vessel=vessel, dry_vessel=lambda C: vessel(C, False), cloud=bound_cloud, well=well, altar=altar, offering=offering, veena=veena, pots=pots, bones=bones, net=cloud_net, record=record)
STORIES = {
    'Temple': 'offering well carving', 'Bazaar': 'pots theft offering', 'Jungle': 'offering altar carving', 'Aqueduct': 'dry_vessel gates bones', 'Grove': 'well pots bones', 'Library': 'record theft gates', 'Mine': 'pots well altar', 'Palace': 'veena climb carving', 'Spire': 'gates altar offering', 'Core': 'altar dry_vessel theft',
    'Paddy': 'vessel cloud offering', 'Harbour': 'vessel gates cloud', 'GroveStorm': 'cloud vessel offering', 'Mangrove': 'vessel altar cloud', 'Tank': 'vessel carving gates', 'Saltpan': 'bones vessel pots', 'TempleStorm': 'cloud carving vessel', 'Falls': 'cloud vessel altar', 'AqueductNight': 'vessel gates cloud', 'Reef': 'bones vessel carving',
    'Hills': 'net offering cloud', 'Bamboo': 'net pots offering', 'JungleNight': 'offering altar net', 'Boulder': 'carving gates net', 'Ember': 'altar bones dry_vessel', 'Gorge': 'net cloud offering', 'MineEmber': 'altar pots dry_vessel', 'Jasmine': 'veena offering carving2', 'HillsStorm': 'net cloud vessel', 'Banyan': 'offering veena theft',
    'Weavers': 'theft pots gates', 'BazaarNight': 'pots offering altar', 'Carver': 'carving gates carving2', 'Fort': 'altar vessel gates', 'Festival': 'climb pots veena', 'PalaceNight': 'veena vessel carving', 'Drums': 'veena theft carving2', 'TempleNight': 'offering carving altar', 'LibraryDusk': 'record altar theft', 'Foundry': 'vessel altar pots',
    'PaddyEclipse': 'well dry_vessel bones', 'HarbourEclipse': 'bones altar dry_vessel', 'JungleEclipse': 'altar dry_vessel offering', 'TankEclipse': 'bones pots altar', 'Puppet': 'theft gates climb', 'Riverbed': 'bones well dry_vessel', 'PalaceEclipse': 'altar dry_vessel veena', 'FallsEclipse': 'altar bones dry_vessel', 'SpireEclipse': 'gates altar dry_vessel', 'Crown': 'altar vessel cloud'}

# ------------------------------------------------------------ gates
def gate(C, open_, big=True):
    """One of the nine gates, at the end of its level, shut with a seal until its keeper falls; or open, where she has just come through"""
    a = Art(88, 92); c = 44; a.rect(10, 28, 68, 64, C[1]); a.rect(20, 34, 48, 58, INK)
    if open_:
        for k, col in enumerate(RAIN): a.rect(22 + k * 4, 36 + k * 4, 44 - k * 8, 56 - k * 4, col)
        [a.rect(26 + k * 5, 44 + k * 13 % 30, 1, 10, RAIN[4]) for k in range(8)]
        for x, s in ((14, 1), (74, -1)): a.poly([(x, 34), (x + 9 * s, 40), (x + 9 * s, 92), (x, 92)], RED[1]); a.line([(x, 34), (x + 9 * s, 40)], GOLD[3]); [a.dot(x + 4 * s, y, GOLD[3]) for y in range(46, 90, 9)]
    else:
        for x, k in ((22, 2), (45, 1)): a.rect(x, 36, 21, 56, RED[k]); a.rect(x, 36, 21, 1, RED[3]); [slab(a, x + 2 + i * 9, y, 8, 13, [RED[0], RED[0], RED[k], RED[k + 1], RED[3]]) or a.stamp(x + 4 + i * 9, y + 5, ('.3.', '343', '.1.'), GOLD) for i in (0, 1) for y in (40, 57, 74)]
        a.rect(22, 54, 44, 3, GOLD[2]); a.rect(22, 54, 44, 1, GOLD[4]); a.rect(22, 72, 44, 3, GOLD[2]); a.rect(22, 72, 44, 1, GOLD[4]); links(a, sag(20, 44, 68, 82, 3)); links(a, sag(68, 44, 20, 82, 3))
    for x in (4, 68): slab(a, x, 28, 16, 64, C); a.rect(x + 3, 38, 8, 42, C[1]); [a.stamp(x + 4, y, ('..4..', '.434.', '43134', '.434.', '..4..'), C) for y in (42, 54, 66)]; slab(a, x - 3, 28, 22, 6, C); slab(a, x - 2, 82, 20, 10, C)
    slab(a, 0, 20, 88, 9, C); [a.stamp(x, 22, ('..4..', '.414.', '..4..'), C) for x in range(4, 82, 9)]; a.rect(8, 12, 72, 8, C[2]); a.rect(8, 12, 72, 1, C[4]); [slab(a, x, 9, 9, 11, C) or a.rect(x + 3, 14, 3, 6, C[0]) for x in range(12, 72, 13)]; a.rect(20, 5, 48, 5, C[2]); a.rect(20, 5, 48, 1, C[4]); [a.rect(x, 1, 1, 4, GOLD[3]) for x in range(26, 64, 6)]
    s = seal(8, open_); a.put(s, c - s.w // 2, 18 if open_ else 52); return a.outlined(INK)

# ------------------------------------------------------------ the Spire in the distance
INDOORS = {'Library', 'Mine', 'Spire', 'Core', 'MineEmber', 'Drums', 'LibraryDusk', 'Puppet', 'SpireEclipse', 'Crown', 'Carver', 'Banyan', 'Bamboo'}   # no open sky, or the Spire itself
WHERE = {'Courtyard': 250, 'Temple': 330, 'Bazaar': 330, 'Harbour': 340}
def spire(h, gates, C):
    """The Spire of Nine Skies: nine storeys with a gate in each, red while shut and bright once she has opened it"""
    w = round(h * .52); a = Art(w + 16, h + 14); c = a.w // 2; y = a.h; sh = h * .93 / sum(1.12 - i * .055 for i in range(9))
    for i in range(9):
        n = sh * (1.12 - i * .055); half = w / 2 * (1 - i * .092); t = round(y - n); b = round(y); L, W = round(c - half), round(half * 2); a.rect(L, t, W, b - t, C[1]); a.rect(L, t, W // 3, b - t, C[2]); a.rect(L + W - W // 4, t, W // 4, b - t, C[0])
        for x in range(L + 3, L + W - 3, 5): a.rect(x, t + 5, 2, max(2, b - t - 7), C[0] if x < c + half * .4 else C[1])
        a.rect(L - 2, t, W + 4, 3, C[2]); a.rect(L - 2, t, W + 4, 1, C[3]); a.rect(L - 1, t + 3, W + 2, 1, C[0]); g = 5 if h > 120 else 4; a.rect(c - g, t + 4, 2 * g, b - t - 4, INK)
        if i < gates: a.rect(c - g + 1, t + 5, 2 * g - 2, b - t - 5, RAIN[2]); a.rect(c - 1, t + 6, 2, b - t - 6, RAIN[4])
        else: a.rect(c - g + 1, t + 5, g - 1, b - t - 5, rgb('d84844')); a.rect(c, t + 5, g - 1, b - t - 5, rgb('983050')); a.rect(c - g + 1, t + 5 + (b - t - 5) // 2, 2 * g - 2, 1, GOLD[3])
        y -= n
    a.rect(c - 7, round(y) - 5, 14, 6, C[1]); a.rect(c - 7, round(y) - 5, 5, 6, C[2]); a.rect(c - 7, round(y) - 5, 14, 1, C[3]); [a.rect(c - 5 + k * 3, round(y) - 9, 1, 4, GOLD[3]) for k in range(4)]; return a
def in_the_sky(far, place):
    """Puts the Spire into a far picture. It stands on the clouds, and is higher the closer she has come"""
    n = number(place)
    if place in INDOORS or place.startswith('Sanctum'): return far
    p = np.asarray(far.im)[..., :3].astype(float); sky_ = p[150:172].reshape(-1, 3); air = np.median(sky_, 0); dark = air.mean() < 120; h = round(94 + n * .4); x = WHERE.get(place, 300); foot = 207
    B = ramp('5c3474 84508c b47c9c e8b4b0') if not dark else ramp('4c3478 6c4c98 9470b4 d0a4d0'); C = [tuple(int(v) for v in np.array(c) * .66 + air * .34) for c in B]; s = spire(h, opened(place), C); top = foot - h
    K = [tuple(int(min(255, v)) for v in air * k + np.array(b) * (1 - k)) for k, b in ((.62, STORM[1]), (.60, STORM[2]), (.55, STORM[3]), (.5, STORM[4]))]
    if n < 41: r = 13; a = Art(120, 120); black_sun(a, 60, 60, r); far.put(a, x - 60, top - 66)            # the eclipse stands over it
    for dx, dy, w, k in ((-72, 2, 70, 2), (8, -4, 74, 5)): far.put(cloud(w, k, K), x + dx, top + dy)
    far.put(s, x - s.w // 2, foot - s.h)
    for dx, dy, w, k in ((-60, 22, 52, 3), (16, 18, 56, 1)): far.put(cloud(w, k, K), x + dx, top + dy)
    r = random.Random(n)
    for _ in range(26): u, v = x + r.randrange(-64, 70), top + r.randrange(-14, 14); far.line([(u, v), (u + 1, v - 4)], K[3])
    for dx, dy, w, k in ((-78, -20, 84, 4), (2, -22, 88, 6), (-44, -12, 92, 8)): far.put(cloud(w, k, K), x + dx, foot + dy)      # its foot is lost in the clouds
    return far

def pictures_for(place, S, light=None):
    """The story pieces of a place, in its own stone and, for a place at another hour, in its light; and the gates"""
    T, B = S['top'], S['body']; C = [B[1][0], *[tuple(int(v) for v in np.array(q) * .92) for q in ((B[0][1]), T[2], T[3], T[4])]] if 'grass' not in S else ramp('4c3450 7c5868 ac8478 d8b494 f8e4bc'); out = {}
    lit = light or (lambda c: c); calm = lambda a: a.recoloured(lambda c: tuple(int(v * .86 + w * .12) for v, w in zip(lit(c), B[0][1])))
    for i, name in enumerate(STORIES.get(place, '').split()): out['Story%d' % (i + 1)] = (calm(PIECES[name](C)), (.5, 1))
    if number(place) in GATES: out['Door'] = (gate(C, False), (.5, 1))
    if number(place) - 1 in GATES: out['OpenGate'] = (calm(gate(C, True)), (.5, 1))
    return out
