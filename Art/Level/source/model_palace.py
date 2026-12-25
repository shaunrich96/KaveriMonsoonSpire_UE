"""The palace by day: a verandah of polished pillars with cloth drums and brass lamps, a garden court, and golden gate towers behind."""
from model_parts import *

IVORY = mat('ivory', (250, 236, 210), (212, 184, 158), 2.2, rough=.35, bump=.15); PINKST = mat('pinkst', (238, 206, 180), (196, 152, 138), 3); REDST = mat('redst', (190, 76, 56), (128, 42, 46), 4); REDST2 = mat('redst2', (162, 60, 52), (106, 34, 44), 4); GOLD = mat('gold', (255, 204, 84), (206, 134, 40), 5, rough=.25, metal=.7, bump=.1); BLACK = mat('blackst', (62, 54, 66), (34, 28, 42), 4, rough=.2)
SILKR = mat('silkr', (206, 34, 52), (146, 18, 46), 3, rough=.5, bump=.1); SILKG = mat('silkg', (252, 190, 60), (214, 130, 34), 3, rough=.5, bump=.1); SILKT = mat('silkt', (28, 134, 128), (16, 88, 98), 3, rough=.5, bump=.1); GREEN = mat('green', (108, 172, 74), (46, 112, 62), 4); GREEN2 = mat('green2', (162, 196, 84), (86, 148, 64), 4); TANK = mat('tank', (70, 170, 186), (40, 124, 156), 1.5, rough=.1, bump=.2); JASMINE = mat('jasmine', (255, 252, 240), (240, 226, 206), 6); TOWER = mat('goldtower', (250, 206, 120), (200, 140, 78), 3)
STYLE = dict(body='stone', stone=REDST, stone2=REDST2, trim=IVORY, edge='petals', bead=GOLD, stud=SILKR, ledge='cloth', cloths=(((196, 32, 48), (250, 190, 62)), ((24, 122, 120), (250, 190, 62))), spikes='brass', metal=GOLD, ring=GOLD, crusher='block', raft='slab', crumble='slab')
RANGES_HERE = {'mid': (0, 33, -.5, 14)}

def round_pillar(x, y, h, r=.34, m=None):
    """Chettinad pillar: polished shaft that swells a little, black foot, gilded bands, a lotus and wooden brackets on top"""
    m = m or IVORY; box(x-r*1.7, x+r*1.7, y-r*1.7, y+r*1.7, 0, .22, BLACK, .04); lathe([(r*1.55, .22), (r*1.6, .32), (r*1.2, .46), (r*1.35, .56), (r*1.05, .7)], BLACK, (x, y, 0), 20); lathe([(r*1.02, .7), (r*1.05, h*.3), (r*.98, h*.6), (r*.86, h-1.35)], m, (x, y, 0), 20)
    for z in (.72, h*.24, h-1.5): lathe([(r*1.06, 0), (r*1.16, .04), (r*1.16, .1), (r*1.06, .14)], GOLD, (x, y, z), 20)
    lathe([(r*.88, 0), (r*1.0, .08), (r*1.55, .3), (r*1.6, .4), (r*1.1, .5)], GOLD, (x, y, h-1.36), 20)
    for i in range(12): a = i*math.pi/6; o = ball(r*.24, m, (x+math.cos(a)*r*1.42, y+math.sin(a)*r*1.42, h-1.08), 1.5, 6)
    for q, z in ((.55, .84), (.95, .56), (1.4, .28)): box(x-q, x+q, y-.24, y+.24, h-z, h-z+.28, TEAK, .06); [ball(.1, GOLD, (x+g*q, y-.05, h-z+.1), 1.1, 7) for g in (-1, 1)]

def drum(x, y, z, r=.3, l=1.5):
    """A cloth drum, as hung in temple halls: rings of silk with a fringe"""
    for i, m in enumerate((SILKR, SILKG, SILKT, SILKG, SILKR)): lathe([(r, 0), (r*1.03, l/10), (r, l/5)], m, (x, y, z-(i+1)*l/5), 16)
    for i in range(16): a = i*math.pi/8; q = math.cos(a), math.sin(a); sheet(lambda u, v: (x+q[0]*r*1.02-q[1]*(u-.5)*.1*(1-v), y+q[1]*r*1.02+q[0]*(u-.5)*.1*(1-v), z-l-.32*v), 2, 3, SILKG if i % 2 else SILKR, .01)

def swag(x0, x1, y, z, m, m2):
    """Silk gathered between two pillars"""
    sheet(lambda u, v: (x0+(x1-x0)*u, y-.12*math.sin(v*3)-.03*math.sin(v*30), z-.35*v-(.3+.62*v)*4*u*(1-u)), 28, 24, m, .015); tube([(x0+(x1-x0)*u, y-.05, z-.36-.94*4*u*(1-u)) for u in np.linspace(0, 1, 26)], .04, m2, 6)

def planter(x, y, s, flowers=True):
    lathe([(.3*s, 0), (.34*s, .06), (.2*s, .16), (.42*s, .5), (.5*s, .72), (.55*s, .76), (.5*s, .8), (.44*s, .74)], IVORY, (x, y, 0), 18); lathe([(.45*s, 0), (.48*s, .06)], GOLD, (x, y, .52*s), 18); bush(x, y, .7*s, .55*s, GREEN if s > .9 else GREEN2, int(x*7), .15)
    if flowers: [ball(.05, JASMINE if int(x) % 2 else ORANGE, (x+R.uniform(-.55, .55)*s, y-.5*s, .8*s+R.uniform(.05, .6)*s), n=5) for _ in range(16)]

def near():
    W = 33; n = 6; d = W/n; H = 7.2; Y = 1.6
    for i in range(n): around(W, i*d+.6, 1.8, lambda X: round_pillar(X, Y, H), i)
    box(-1, 34, Y-.35, Y+.4, H, H+.5, TEAK, .03); box(-1, 34, Y-.42, Y+.4, H+.4, H+.52, GOLD, .02); m = 66
    for i in range(m): c = (i+.5)*W/m; o = box(c-.11, c+.11, Y-.4, Y-.34, H+.09, H+.31, GOLD if i % 2 else SILKR, .02); o.rotation_euler = (0, math.pi/4, 0)
    for i in range(44): c = (i+.5)*W/44; box(c-.07, c+.07, Y-1.25, Y+.4, H+.52, H+.7, TEAK, .02)
    roof(-.6, 33.6, Y-1.5, Y+1.6, H+.5, H+2.4)
    for i in range(n):
        x = i*d+.6; swag(x+.3, x+d/2, Y-.3, H+.02, SILKR if i % 2 else SILKT, SILKG); swag(x+d/2, x+d-.3, Y-.3, H+.02, SILKR if i % 2 else SILKT, SILKG)
        drum(x+d/2, Y-.35, H, .3, 1.5); oil_lamp((x+d*.26, Y-.2, 4.7), H-4.7, 30); oil_lamp((x+d*.76, Y-.2, 4.7), H-4.7, 30); strings(x+.42, Y-.4, H-.9, 1.4); strings(x+d-.42, Y-.4, H-.9, 1.4) if i < n-1 else None
        k = int((d-1.2)/.3); y = Y+.9                                      # the balustrade
        if i % 3 != 1: [lathe([(.05, 0), (.1, .14), (.05, .28), (.1, .46), (.05, .62)], IVORY, (x+.75+j*.3, y, .2), 10) for j in range(k)]; box(x+.5, x+d-.5, y-.14, y+.14, 0, .2, IVORY, .03); box(x+.5, x+d-.5, y-.16, y+.16, .82, .98, IVORY, .03); [box(g-.16, g+.16, y-.18, y+.18, 0, 1.12, IVORY, .03) for g in (x+.55, x+d-.55)]
        else: [box(x+.7, x+d-.7, y+j*.4, y+2, -.4-.16*j, -.02-.16*j, IVORY, .02) for j in range(4)]
    for x, s in ((3.3, 1.), (9.0, .8), (13.9, 1.05), (20.4, 1.), (25.2, .8), (30.9, 1.05)): planter(x, .85, s)
    for x in (6.7, 17.3, 28.4): lathe([(.34, 0), (.36, .08), (.1, .16), (.06, .3), (.1, .5), (.05, .7), (.05, 1.2), (.12, 1.3), (.05, 1.4), (.05, 1.7), (.3, 1.78), (.34, 1.84), (.1, 1.84), (.04, 1.95), (.08, 2.05), (.01, 2.25)], BRASS, (x, .9, 0), 16); [lathe([(.03, 0), (.036, .035), (.008, .12)], FLAME, (x+.3*math.cos(a), .9+.3*math.sin(a), 1.85), 8) for a in np.linspace(0, 5.2, 6)]; lamp((x, .3, 2.1), 24)
    for r in range(9):                                                     # a chequered floor
        for i in range(-1, 57): box(i*.6, i*.6+.592, -.35+r*.3, -.35+r*.3+.294, -.1, -.02, IVORY if (i+r) % 2 else REDST, .006) if r < 7 else None
    box(-1, 34, 2.4, 6, -.6, -.4, GREEN, 0)

def wing(x, w, y, floors, h=2.9):
    """Part of the palace: a pillared walk below, pierced windows above, deep tiled eaves"""
    box(x, x+w, y+1.4, y+4, 0, h*floors, IVORY); box(x-.2, x+w+.2, y-.3, y+4, 0, .4, PINKST, .03); n = max(2, round(w/1.7))
    for i in range(n+1): lathe([(.24, 0), (.26, .1), (.15, .25), (.17, 1.), (.14, 1.9), (.24, 2.05), (.26, 2.2)], BLACK if i % 2 else REDST, (x+.15+i*(w-.3)/n, y, .4), 12)
    box(x-.1, x+w+.1, y-.15, y+1.5, h-.3, h, TEAK, .02)
    for i in range(n): c = x+(i+.5)*w/n; box(c-.4, c+.4, y+1.34, y+1.42, .4, 2.2, DTEAK if i % 2 else DARK, .02); box(c-.5, c+.5, y+1.3, y+1.42, 2.2, 2.32, GOLD, .02)
    roof(x-.4, x+w+.4, y-.9, y+1.4, h-.1, h+.75)
    for f in range(1, floors):
        z = h*f; [lattice(x+(i+.5)*w/n, y+1.25, z+1.0, w/n*.56, 1.25, TEAK, DARK) for i in range(n)]; box(x-.05, x+w+.05, y+1.3, y+1.45, z+h-.35, z+h-.2, GOLD, .02)
        if f < floors-1: roof(x-.3, x+w+.3, y+.4, y+1.5, z+h-.2, z+h+.3)
    z = h*floors; roof(x-.5, x+w+.5, y+.3, y+2.7, z-.1, z+1.4); ridge(x-.5, x+w+.5, y+2.7, z+1.4)

def mid():
    W = 33; wing(.6, 9.0, 5, 2); wing(10.4, 5.4, 4, 3); wing(17.0, 8.4, 5, 2); wing(26.4, 5.8, 4.4, 3)
    for x in (13.1, 29.3):                                                 # a gable of carved wood on the tall parts
        z = 10.1; sheet(lambda u, v: (x+(u-.5)*3.2*(1-v), 3.6, z-1.7+v*1.7), 8, 8, TEAK, .1); [tube([(x+g*1.8, 3.4, z-1.8), (x, 3.4, z+.15)], .1, REDST) for g in (-1, 1)]; lathe([(.05, 0), (.14, .12), (.05, .3), (.01, .6)], GOLD, (x, 3.4, z+.1), 10); ball(.24, GOLD, (x, 3.45, z-1.1), .9)
    box(-1, 34, -3, 9, -.4, 0, GREEN2, 0); box(2, 14, -.6, 2.4, 0, .4, PINKST, .04); box(2.3, 13.7, -.3, 2.1, .3, .44, TANK, 0); lathe([(.7, 0), (.6, .2), (.2, .4), (.18, .9), (.9, 1.2), (1, 1.3), (.8, 1.28), (.12, 1.3), (.1, 1.8), (.4, 2.), (.42, 2.06), (.05, 2.06)], IVORY, (8, 1, .4), 20)
    for i in range(30): a = i*.7; [ball(.045, JASMINE, (8+math.cos(a)*.75*t, 1+math.sin(a)*.5*t, 2.5+1.6*t-2.6*t*t), n=4) for t in (.25, .6, 1.)]
    for i in range(17): x = (i+.5)*W/17; s = R.randrange(999); around(W, x, 1.4, lambda X: (bush(X, 3, 0, .8, GREEN if s % 2 else GREEN2, s, .24), [ball(.09, (ORANGE, JASMINE, SILKR)[s % 3], (X+R.uniform(-.8, .8), 2.3, R.uniform(.3, .9)), n=5) for _ in range(9)]), s)
    for x, l, s in ((9.9, -.6, 1), (16.4, .7, 2), (25.9, .5, 3)): coco(x, 2.6, 0, 8.6, l, s, GREEN, TEAK, .9)
    for x in (17.5, 21.5, 24.5): lathe([(.4, 0), (.3, .1), (.25, .8), (.45, 1.), (.45, 1.1)], PINKST, (x, 0, 0), 12); bush(x, 0, 1.1, .5, GREEN2, int(x), .2)

def far():
    q = random.Random(3); gopuram(24, 20, 11, 9, TOWER); gopuram(57, 24, 8.5, 8, TOWER); gopuram(74, 27, 6, 7, TOWER); gopuram(5, 27, 6, 6, TOWER); hill = mat('hill', (150, 176, 140), (116, 146, 130), .5, bump=.2)
    for i in range(8): rock(i*11, 42, -3.5, q.uniform(7, 11), hill, i, .8, 1.6)
    for r in range(3):
        x = -2.+r
        while x < 82: w = q.uniform(3, 5.5); h = q.uniform(2.8, 4.8)+r*.5; house(x, w, h, 6+r*4, IVORY if q.random() < .6 else PINKST, 2 if h > 3.8 else 1, .6, 1.8); x += w+q.uniform(.3, 2.2)
        for i in range(9): coco(q.uniform(0, 80), 5+r*4, 0, q.uniform(5, 7.5), q.uniform(-.8, .8), i, GREEN, TEAK, .9)
        for i in range(20): x = q.uniform(-1, 81); s = q.uniform(.7, 1.4); ball(s*.8, GREEN, (x, 5+r*4, s*.4), .9, 8); foliage([(x, 4.6+r*4, s*.5, s, 90)], GREEN if i % 2 else GREEN2, .45, i, .2)
    box(-2, 82, -8, 40, -4.2, -.05, GREEN2, 0)

if __name__ == '__main__': run(globals(), ((-40, 44, 3.5, (1., .93, .78)), ((.56, .70, .92), .7)), STYLE)
