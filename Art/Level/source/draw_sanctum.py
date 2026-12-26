"""The Monsoon Sanctums: small shrines in the rock that the Drought Asura never found, where it still rains. Five of them, one for each ten levels, in SANCTUMS."""
from draw_lore import POSES, STORM, dancer
from draw_parts import *

def look(rock_, leaf_, water_, sky_, cloud_, air, flower=SPICE[4], stars=False, plant='fern', heart='shrine', seed=1): return dict(rock=ramp(rock_), leaf=ramp(leaf_), water=ramp(water_), sky=ramp(sky_), cloud=ramp(cloud_), air=air, flower=flower, stars=stars, plant=plant, heart=heart, seed=seed)
WHITE = ramp('8c98c8 c4d0ec f0f8ff ffffff')
SANCTUMS = {
    # a spring under the dry lands
    'SanctumSpring': look('1c3450 285464 407c74 68a884 b0dc9c', '14485c 1c7860 38a854 88d850 e0f880', '10406c 1c68a0 2ca4cc 80e0e0 f0fff4', '3c8ca0 54a8ac 74c0b4 94d4bc b4e4c4 d0f0cc e8f8d4 f8fcdc', '88c4bc b4dccc d8f0dc f8fff0', '4c9c94', seed=3),
    # behind a fall in the water country
    'SanctumFalls': look('142c60 204c80 3470a0 5c9cbc a4d8dc', '104460 187474 30a07c 70cc8c c8f4b0', '143c88 1c64b8 2ca0e4 84dcfc f4ffff', '2c54a0 3c70b4 5090c4 6cacd0 8cc4dc acd8e4 cce8ec e8f8f4', '7cacd0 a8cce0 d0e8f0 f4fcff', '4484b8', plant='fern', heart='dancer', seed=8),
    # among the clouds of the hills
    'SanctumMist': look('342c5c 54487c 7c6c9c a898bc dcd4e4', '24405c 346c68 5c9c70 a0cc84 e8f4b4', '2c3c84 4864a8 7098cc b0d0ec f8fcff', '7c70b0 9484bc ac9cc8 c4b4d4 d8ccdc e8dce4 f4ecec fffcf4', 'b0a4cc ccc0dc e4dcec fcf8ff', '948cb8', flower=WHITE, plant='bamboo', heart='bell', seed=5),
    # a lamp-lit tank in the festival town
    'SanctumLamps': look('401c50 6c2c60 98486c cc7874 f8b88c', '1c3c60 246460 3c9458 8cc454 f0e070', '20286c 343c98 5868bc a0a0e0 fff0d0', '180c40 24104c 341858 4c2064 682c6c 883c70 ac5074 d47078', '3c1c5c 542868 743874 985080', '6c3868', flower=SPICE[1], stars=True, plant='lamps', heart='shrine', seed=11),
    # the last clear pool under the eclipse
    'SanctumLast': look('181844 2c2c64 484c88 7880b0 b8c4dc', '183050 1c505c 30786c 70a890 c4e4c0', '101c58 1c3480 385cb0 8cb0e4 f8fcff', '080820 0c0c2c 14143c 20204c 2c2c5c 3c3c70 505488 6c74a4', '202050 303468 484c84 686ca0', '34386c', flower=WHITE, stars=True, plant='crystals', heart='dancer', seed=14),
}

def rainfall(a, C, n, x0=0, x1=None, y0=0, y1=None, seed=5, length=9):
    r = random.Random(seed); x1 = x1 or a.w; y1 = y1 or a.h
    for _ in range(n): x, y = r.randrange(x0, x1), r.randrange(y0, y1 - length); a.line([(x, y), (x - 1, y + length)], C)

def bamboo(h, C, seed):
    a = Art(46, h); r = random.Random(seed)
    for x in (8, 19, 31): t = r.randrange(0, 26); a.rect(x, t, 4, h - t, C[2]); a.rect(x, t, 1, h - t, C[3]); a.rect(x + 3, t, 1, h - t, C[1]); [a.rect(x - 1, y, 6, 1, C[4]) or a.rect(x - 1, y + 1, 6, 1, C[0]) for y in range(t + 8, h, 19)]; [a.poly([(x + 2, y), (x + 2 + s * 12, y + 5), (x + 2 + s * 4, y + 4)], C[3 if s > 0 else 2]) for y, s in ((t + 9, 1), (t + 28, -1), (t + 47, 1))]
    return a.outlined(INK)

def heart(L):
    """What stands in the middle of the pool: a shrine, a dancer of her line, or a great bell"""
    C = L['rock']; S = [C[1], C[2], tuple((np.array(C[3]) * .6 + np.array(rgb('f0d8b0')) * .4).astype(int)), tuple((np.array(C[4]) * .5 + np.array(rgb('fff0cc')) * .5).astype(int)), rgb('fffcec')]
    if L['heart'] == 'shrine': return shrine(104, 158, 3, S)
    a = Art(120, 166)
    for k, (x, w) in enumerate(((0, 120), (8, 104), (17, 86))): slab(a, x, 155 - k * 11, w, 11, S)
    [a.stamp(x, 146, ('..4..', '.434.', '43134', '.434.', '..4..'), S) for x in range(14, 104, 12)]; [slab(a, x, 34, 10, 100, S) or slab(a, x - 3, 34, 16, 6, S) or slab(a, x - 2, 126, 14, 7, S) or slab(a, x - 1, 78, 12, 10, S) for x in (18, 92)]
    slab(a, 10, 24, 100, 11, S); [a.stamp(x, 26, ('..4..', '.414.', '..4..'), S) for x in range(14, 106, 9)]; a.rect(18, 15, 84, 9, S[2]); a.rect(18, 15, 84, 1, S[4]); [slab(a, x, 10, 10, 14, S) or a.rect(x + 3, 16, 4, 8, S[0]) for x in range(22, 90, 16)]; a.rect(32, 5, 56, 6, S[2]); a.rect(32, 5, 56, 1, S[4]); [a.rect(x, 0, 1, 5, GOLD[3]) for x in range(38, 86, 9)]
    a.rect(30, 40, 60, 92, L['water'][0]); a.rect(33, 44, 54, 88, L['water'][1]); rainfall(a, L['water'][3], 26, 34, 87, 44, 130, 3)
    if L['heart'] == 'dancer':
        d = dancer(POSES[2], [GOLD[0], GOLD[1], GOLD[2], GOLD[3], GOLD[4]]); d.im = d.im.resize((d.w, d.h)); a.oval(38, 58, 44, 44, L['water'][2]); a.put(d, 40, 70); slab(a, 40, 121, 40, 11, S)
    else:
        a.rect(59, 40, 3, 16, GOLD[1]); a.poly([(46, 62), (52, 55), (68, 55), (74, 62), (77, 92), (82, 101), (38, 101), (43, 92)], GOLD[2]); a.poly([(46, 62), (52, 55), (57, 55), (52, 101), (38, 101), (43, 92)], GOLD[3]); a.poly([(70, 57), (74, 62), (77, 92), (82, 101), (73, 101)], GOLD[1]); [a.rect(44, y, 33, 1, GOLD[k]) for y, k in ((68, 4), (69, 1), (90, 4), (91, 1))]; a.rect(38, 100, 45, 2, GOLD[4]); a.disc(60, 105, 3, GOLD[2]); slab(a, 40, 121, 40, 11, S)
    return a.outlined(INK)

def near_of(L):
    a = Art(825, 275); base = 249; C, G, W = L['rock'], L['leaf'], L['water']; r = random.Random(L['seed'])
    water(a, base - 40, 34, W, L['seed'])
    for x0, w in ((16, 152), (330, 150), (600, 128)):                        # walls of rock between which the rain comes in
        y = 0; j = 0
        while y < base - 20:
            h = r.randrange(26, 40); q = x0 - r.randrange(0, 13); e = x0 + w + r.randrange(-6, 14)
            while q < e: k = r.randrange(28, 58); k = min(k, e - q) if e - q > 14 else e - q; slab(a, q, y, k, h, C); a.poly([(q + 3, y + 3), (q + k * .55, y + 3), (q + k * .42, y + h * .6), (q + 5, y + h * .5)], C[3]); q += k
            y += h; j += 1
        for q in range(x0 - 4, x0 + w, 23): n = r.randrange(14, 74); vine(a, q, r.choice((0, 34, 70)), n, G)
        for _ in range(5): q = x0 + r.randrange(0, w - 40); y = r.randrange(40, 190); a.rect(q, y, 38, 3, G[3]); a.rect(q, y, 38, 1, G[4]); [a.rect(q + i, y + 3, 1, 1 + (i * 3 + q) % 4, G[2]) for i in range(38)]
    for x, w in ((186, 34), (296, 18), (496, 22), (742, 44)): f = fall(w, base - 34, W, x); a.put(f, x, 0); m = foam(w + 22, [W[2], W[3], W[4], W[4]], x); a.put(m, x - 11, base - 49)
    h = heart(L); x = 524 if L['heart'] == 'shrine' else 516; b = Art(150, 60); [b.put(rock(54, 26, C[:4], k + L['seed']), k * 46, 30) for k in range(3)]; a.put(b, x - 10, base - 60); a.put(h, x, base - 18 - h.h); h2 = shrine(56, 88, 2, [C[0], C[1], C[2], C[3], C[4]]); a.put(h2, 232, base - 22 - h2.h)
    a.rect(0, base - 10, 825, 40, C[1]); a.rect(0, base - 10, 825, 1, C[4]); a.rect(0, base - 9, 825, 3, C[3]); [a.rect(r.randrange(0, 810), r.randrange(base - 5, 272), r.randrange(6, 16), 1, C[r.choice((0, 2))]) for _ in range(150)]
    for i in range(24): q = i * 35 + r.randrange(0, 12); pad(a, q, base - 20 + r.randrange(0, 7), 17, G); (i % 2 == 0) and lotus(a, q + 8, base - 20 + r.randrange(0, 5), L['flower'])
    for i, x in enumerate((40, 118, 344, 430, 610, 690, 790)):
        t = {'fern': lambda: fern(G, 48, 26), 'bamboo': lambda: bamboo(150, G, i), 'lamps': lambda: standing_lamp(58), 'crystals': lambda: crystal([C[0], W[1], W[2], W[3], W[4]])}[L['plant'] if i % 2 == 0 or L['plant'] == 'lamps' else 'fern'](); a.put(t, x, base + 4 - t.h, wrap=True)
    for x in (4, 90, 380, 470, 640, 730): t = bush(38, 20, G[:4], x); a.put(t, x, base + 5 - t.h, wrap=True)
    for x in (226, 292, 512, 650): t = standing_lamp(42, tiers=2); a.put(t, x, base + 2 - t.h)
    a = a.recoloured(lambda c: c); a = behind(a, L['air'], .82, .14, .06); return a

def mid_of(L):
    a = Art(396, 156); C, G, W = L['rock'], L['leaf'], L['water']; r = random.Random(L['seed'] + 1)
    for x, w, h in ((-20, 90, 150), (100, 60, 96), (190, 96, 156), (310, 54, 110)): t = rock(w, h, C[:4], r.randrange(50), None); a.put(t, x, 156 - h, wrap=True)
    for x in (70, 166, 288): a.put(fall(16, 156, W, x), x, 0)
    for x in (86, 300): s = shrine(50, 84, 2, C); a.put(s, x, 156 - s.h, wrap=True)
    for i in range(12): t = mass(crown(46, 28, i), 46, 28, G[:4], i); a.put(t, i * 33, 132, wrap=True)
    return hazy(a, L['air'], .52, .44)

def far_of(L):
    a = sky(L['sky'], (92, 118, 142, 164, 184, 202, 218)); foot = 245; r = random.Random(L['seed'] + 2); C = L['cloud']
    if L['stars']: [a.dot(r.randrange(0, 600), r.randrange(60, 190), WHITE[r.choice((1, 2, 3))]) for _ in range(110)]
    for i in range(10): a.put(cloud(150 + i * 17 % 50, i + L['seed'], C), i * 66 - 60, 56 + i * 23 % 50)
    ridge(a, 226, 50, [L['rock'][2], L['rock'][3], L['rock'][3]] if not L['stars'] else L['rock'][:3], 3, foot); ridge(a, 240, 26, [L['rock'][1], L['rock'][2], L['rock'][3]], 6, foot); rainfall(a, C[3], 420, 0, 600, 60, 246, 9, 11); a.rect(0, foot, 600, 105, L['rock'][0]); return a

def style_of(L):
    C, G = L['rock'], L['leaf']; mix = lambda p, q, k: tuple(int(u * (1 - k) + v * k) for u, v in zip(p, q))
    return dict(ink=INK, kind='brick', grass=[G[0], G[1], G[2], G[3], G[4]], top=[C[1], C[2], C[3], C[4], mix(C[4], (255, 255, 255), .6)], body=[[C[0], C[1], C[2]], [mix(C[0], INK, .3), mix(C[0], C[1], .5), C[1]], [mix(C[0], INK, .6), mix(C[0], INK, .2), C[0]], [mix(INK, (0, 0, 20), .4), mix(C[0], INK, .7), mix(C[0], INK, .4)]], trim=[L['water'][0], L['water'][1], L['water'][2], L['water'][3], L['water'][4]], wood=WOOD, cloths=(G[1:], [G[1], G[1], G[2], G[3]]), mote=L['water'][3], rain=True)

def views(name): L = SANCTUMS[name]; return near_of(L), mid_of(L), far_of(L), style_of(L)
