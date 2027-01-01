"""The temple, painted to match Kaveri: near, mid and far, and what its blocks, traps and things are cut from. Numbers are places on the painted pictures."""
from paint_kit import *

P = 'temple'
DEEP = '1c1322'                                                            # what the ground sinks into
AIR = '7f9cc4'
FLOOR_Z = 70                                                               # the floor hides everything under this height

def tall_pillar(h):
    """The painted pillar, made taller by repeating the carved part of its shaft"""
    a = sized(painting(P, 'near')[:, 20:262], 218); a = a[np.where(a[..., 3].any(1))[0][0]:]; a = a[:np.where(a[..., 3].any(1))[0][-1] + 1]
    s, e = 298, 462; parts = [a[:s]]; short = h - len(a)
    while short > 0: parts.append(a[s:e]); short -= e - s
    return np.concatenate(parts + [a[s:]])

def hanging_lamp(h):
    a = sized(piece(painting(P, 'props'), 700, 505, 880, 870), 118); link = a[8:8 + 84]; o = empty(118, h); put(o, a, 0, h - len(a)); y = h - len(a)
    while y > 0: y -= 84; put(o, link, 0, y)
    return o

def lotus_panel(w): return sized(piece(painting(P, 'near'), 104, 703, 174, 777), w)

def covered(a, x, y, w, h):
    """Lays a carved lotus over a small seated figure: the game shows no gods"""
    f = lotus_panel(w); f = f[(len(f) - h) // 2:][:h] if len(f) > h else f; put(a, f, x, y + (h - len(f)) // 2)

def shrine():
    a = piece(painting(P, 'near'), 285, 295, 615, 866); covered(a, 143, 224, 40, 44); return a

def cloister():
    a = painting(P, 'mid').copy(); covered(a, 869, 332, 42, 48); covered(a, 868, 458, 46, 46); return a

def street(): return fit_loop(cloister()[762:896], 16, 1690, 62)

def near():
    road = street(); W = 2 * road.shape[1]; a = empty(W, 1100); y = lambda z: 1100 - z; put(a, road, 0, y(138)); put(a, road, W // 2, y(138)); a[y(138) + 125:] = a[y(138) + 124]
    wall = fit_loop(painting(P, 'tiles', True)[448:542], 60, 1390, 44); beam = fit_loop(cloister()[372:447], 1062, 212, 36)
    for x in range(0, W, wall.shape[1]): put(a, wall, x, -30)
    n = round(W / beam.shape[1]); beam = np.concatenate([beam] * n, 1); beam = sized(beam, W, 96, False); put(a, beam, 0, 62); a[155:166][a[155:166, :, 3] == 0] = [34, 22, 30, 255]
    props = painting(P, 'props'); near_ = painting(P, 'near'); lot = [round(W * k / 4) for k in range(4)]
    vine = leaves(piece(painting(P, 'tiles', True), 78, 345, 152, 522)); fern = piece(near_, 1125, 520, 1440, 866); pots = piece(near_, 830, 640, 1125, 866); tulsi = piece(near_, 1460, 535, 1640, 866); lamp = piece(near_, 650, 400, 795, 866); jar = piece(props, 345, 225, 522, 425)
    for x, w, d in ((lot[1] + 520, 230, 142), (lot[2] + 560, 190, 140), (lot[3] + 260, 210, 142), (lot[0] + 250, 170, 140)): t = sized(fern, w); put(a, t, x, y(d) - len(t) + 14, True)
    s = shrine(); put(a, s, lot[1] + 312, y(120) - len(s))
    for x in (lot[1] + 232, lot[1] + 640): t = sized(lamp, 84); put(a, t, x, y(110) - len(t))
    t = sized(tulsi, 122); put(a, t, lot[0] + 430, y(112) - len(t)); t = sized(tulsi, 122); put(a, t, lot[2] + 330, y(112) - len(t))
    t = sized(pots, 190); put(a, t, lot[3] + 480, y(108) - len(t)); put(a, t[:, ::-1], lot[0] + 610, y(106) - len(t)); t = sized(jar, 92); put(a, t, lot[2] + 500, y(106) - len(t))
    for i, x in enumerate(lot):
        p = tall_pillar(850); put(a, p, x - 20, y(100) - len(p), True)
        for k in range(2 + i % 2): v = vine[:, ::(1, -1)[(i + k) % 2]]; put(a, v, x + (6, 128, 60)[k], 158 + (0, 26, 10)[k], True); (i + k) % 3 == 0 and put(a, v, x + (6, 128, 60)[k], 158 + 130, True)
    for i, h in ((0, 400), (1, 300), (2, 470), (3, 340)): put(a, hanging_lamp(h), lot[i] + (430, 700, 420, 640)[i], 156, True)
    return shade(a, .80, '5a5478', .13, .88)

def battlements(a, y0, y1, tower):
    """The row of stone leaves on the roof, set out again so that it repeats: a painted row never comes out even"""
    leaf = a[y0:y1, 209:274].copy(); keep = a[y0:y1, tower[0]:tower[1]].copy(); a[y0:y1] = 0; a[y0:y1, tower[0]:tower[1]] = keep; free = a.shape[1] - (tower[1] - tower[0]); n = round(free / leaf.shape[1])
    for i in range(n): put(a, leaf, tower[1] + i * free / n, y0, True)

def mid():
    a = fit_loop(cloister()[205:812], 16, 1690, 62); battlements(a, 125, 164, (756, 1000)); a = sized(a, round(a.shape[1] * .72)); return shade(a, .98, AIR, .30, .9)

def far():
    a = sized(painting(P, 'far'), 2400)[253:]; o = empty(2400, 1400, '12302c'); put(o, a, 0, 0)
    t = sized(painting(P, 'spire')[90:1015, 240:840], None, 720); put(o, shade(t, 1., '8ab8e8', .24), 1226 - t.shape[1] // 2, 340); return o

N = 5                                                                      # pictures that make one floor, one after the other
def cuts(a): return [a[:, i * 100:(i + 1) * 100] for i in range(N)]

def stones(k=.85):
    """Courses of the great wall, repeating after 500"""
    a = painting(P, 'tiles', True)[352:624, 170:1420]; a = sized(a, round(a.shape[1] * k)); b = fit_loop(a, 40, 500, 60, 0); return b

def blocks():
    tiles = painting(P, 'tiles', True); o = {}; top = sized(tiles[108:236, 436:1062], 532); top = looped(top, 500, 32); wall = stones(); H = len(wall)
    floor = empty(500, 120); put(floor, shade(wall, .5), 0, 70); put(floor, top, 0, 0); floor[..., 3] = 255
    f = shade(floor, 1.04, 'ffe8dc', .10, .66)
    under = np.concatenate([wall, np.roll(wall, 230, 1)])[:400]; ground = sink(shade(under, .64, '70485c', .20, .72), DEEP, 20, 300)
    row = sized(tiles[446:542, 170:1420], None, 100, False); row = shade(fit_loop(row, 40, 500, 60, 0), .80, '70485c', .16, .74)
    led = sized(tiles[738:918, 380:1168], None, 120); led = looped(led, 500, led.shape[1] - 500)
    lotus = sized(painting(P, 'near')[698:788, 88:192], 84); niche = sized(painting(P, 'mid')[576:674, 106:194], 78); band = sized(painting(P, 'near')[385:455, 95:188], 84)
    for i in range(N):
        n = str(i + 1); s = slice(i * 100, i * 100 + 100); o['Floor' + n] = (f[:, s], (.5, 70 / 120)); o['Ground' + n] = (ground[:, s], (.5, 0)); o['Wall' + n] = (row[:, s], (.5, .5)); o['Ledge' + n] = (shade(led[:, s], 1.04, 'ffe8dc', .06, .74), (.5, 70 / 120))
        g = ground[:, s].copy(); t = shade((lotus, niche, band)[i % 3], (.62, .95, .62)[i % 3]); put(g, t, (100 - t.shape[1]) // 2, 34); o['Relic' + n] = (g, (.5, 0))
    w = sized(tiles[352:624, 170:1420], 750); shaft = np.concatenate([fit_loop(w, 60, 100, 26, 14)] * 5)[:624]; shaft = sized(shaft, 100, 624, False); shaft = sink(shade(shaft, .42, '2a1c4a', .3), DEEP, 60, 330, .12); shaft[:20] = shade(f[:20, 100:200], .7); o['Pit'] = (shaft, (.5, 20 / 624))
    m = sink(empty(800, 752, DEEP), DEEP, 0, 1); faint = np.concatenate([np.concatenate([wall] * 2, 1)[:, :800]] * 4)[:752]; m = shade(faint, .16, DEEP, .82); o['Mass'] = (m, (.5, .5)); return o

def traps():
    p = painting(P, 'props'); w = painting(P, 'water'); o = {}
    o['Spikes'] = (sized(p[636:814, 51:211], 100), (.5, 1))
    b = sized(piece(p, 400, 585, 625, 776), 152, 98); face = sized(p[640:738, 464:562], 50); put(b, sized(p[650:662, 470:560], 66, 60), 43, 22); put(b, face, 51, 24); teeth = sized(p[776:830, 408:620], 152); c = empty(152, 132); put(c, teeth[-34:], 0, 98); put(c, b, 0, 0); o['Crusher'] = (c, (.5, .5))
    c = empty(152, 152); t = sized(piece(p, 1395, 195, 1620, 405), 152); put(c, t, 0, 152 - len(t)); o['Blade'] = (c, (.5, .5))
    t = sized(piece(p, 1480, 40, 1530, 185, False), 32); o['Chain'] = (fit_loop(t.transpose(1, 0, 2), 6, 46, 10, 6).transpose(1, 0, 2), (.5, 0)); t = o['Chain'][0]; o['Chain'] = (sized(t, 32, 48), (.5, 0))
    o['Jet'] = (sized(piece(w, 1420, 183, 1535, 268), None, 48), (.5, 1))
    for i, x in enumerate((180, 497, 823, 1150)): c = empty(84, 272); t = sized(w[44:422, x - 58:x + 58], 84, 272); put(c, t, 0, 0); o['Flame%d' % (i + 1)] = (c, (.5, 1))
    t = sized(piece(p, 1205, 655, 1656, 840), 200); o['Raft'] = (t, (.5, 13 / len(t)))
    t = sized(w[582:870, 1414:1610], 100); c = empty(100, 92); put(c, t[96:], 0, 42); put(c, t[:46], 0, 0); o['Crumble'] = (c, (.5, 13 / 92)); return o

def supports():
    """What holds a platform up, or what it hangs from. Mid pieces repeat after 100 downwards, a Rope after 48 like a Chain. The game lays them one under the other"""
    a = painting(P, 'supports'); o = {}; T = (.5, 0)
    def column(name, x0, x1, top, mid, foot, w):
        """A top, a part that repeats, and a foot, cut from one painted thing. Places are heights on the painting"""
        k = w / (x1 - x0)
        if top: o[name + 'Top'] = (sized(piece(a, x0, top[0], x1, top[1], False), w), T)
        b = sized(piece(a, x0, mid[0], x1, mid[1], False), w); n = len(b) // 100 if len(b) >= 200 else 1; b = looped(b.transpose(1, 0, 2), n * 100, min(24, len(b) - n * 100)).transpose(1, 0, 2)
        for i in range(n): o[name + 'Mid%d' % (i + 1)] = (b[i * 100:i * 100 + 100], T)
        if foot: o[name + 'Foot'] = (sized(piece(a, x0, foot[0], x1, foot[1], False), w), (.5, 1))
    column('Pillar', 26, 190, (99, 304), (310, 600), (612, 839), 76)
    column('Post', 276, 354, (122, 196), (200, 760), (764, 839), 38)
    column('Trunk', 459, 582, None, (150, 720), None, 104)
    t = sized(piece(a, 680, 260, 722, 420), 17); o['Rope'] = (fit_loop(t.transpose(1, 0, 2), 4, 48, 8, 4).transpose(1, 0, 2), T); o['Rope'] = (sized(o['Rope'][0], 17, 48), T)
    t = sized(piece(a, 772, 612, 1125, 709), 300); o['Swing'] = (t, (.5, 27 / len(t)))
    o['Bell'] = (sized(piece(a, 1154, 130, 1402, 707), 118), T); o['Gate'] = (sized(piece(a, 1453, 121, 1654, 839), 100, 400), (.5, 1)); o['Lamp'] = (shade(hanging_lamp(250), .92), T); return o

def things():
    p, w, s = painting(P, 'props'), painting(P, 'water'), painting(P, 'story'); F = (.5, 1); o = {}
    for n, a, x0, y0, x1, y1, size in (('Pot', p, 345, 225, 522, 425, 74), ('Chest', p, 45, 235, 262, 414, 100), ('Door', p, 612, 25, 930, 425, 196), ('Spring', w, 66, 592, 258, 822, 112), ('SpringOpen', w, 350, 604, 594, 822, 146), ('RainBowl', w, 664, 594, 950, 822, 180), ('RainBowlEmpty', w, 1022, 594, 1308, 822, 180), ('Story1', s, 15, 160, 460, 780, 262), ('Story3', s, 505, 210, 1130, 770, 452), ('Story2', s, 1170, 390, 1650, 842, 330)): o[n] = (sized(piece(a, x0, y0, x1, y1), size), F)
    for n in ('Story1', 'Story2', 'Story3'): o[n] = (shade(o[n][0], .86, '5a5478', .1, .86), F)
    o['BreakableWall'] = (sized(piece(p, 1020, 190, 1268, 424), 100, 100), (.5, .5)); return o

def pictures():
    m = mid(); mote = empty(8, 8); mote[2:6, 1:7] = mote[1:7, 2:6] = (255, 226, 130, 255); mote[3:5, 3:5] = (255, 250, 214, 255)
    return {'Far': (far(), (.5, .5)), 'Mid': (m, (.5, 1 + 64 / len(m))), 'Near': (near(), (.5, 1)), 'Mote': (mote, (.5, .5)), **blocks(), **traps(), **supports(), **things()}
