"""The palm-leaf library at night: teak shelves full of manuscripts in cloth, reading desks, brass lamps and moonlight through pierced windows."""
from model_parts import *

WOOD = mat('wood', (176, 104, 58), (104, 56, 34), 5, grain=(1, 1, .12)); WOOD2 = mat('wood2', (118, 66, 42), (66, 34, 28), 5, grain=(.12, 1, 1)); RED = mat('redwall', (140, 62, 54), (92, 40, 46), 2.2); BRICK = mat('brick', (156, 92, 72), (96, 54, 54), 5); BRICK2 = mat('brick2', (126, 74, 66), (78, 44, 50), 5); NIGHT = mat('night', (84, 128, 224), (50, 78, 170), .8, glow=1.1); PAPER = mat('paper', (240, 214, 150), (204, 166, 98), 9, grain=(.4, 1, 8)); GOLDEN = mat('golden', (252, 198, 86), (184, 118, 44), 5, rough=.3, metal=.75, bump=.1)
STYLE = dict(body='stone', stone=BRICK, stone2=BRICK2, trim=WOOD, edge='planks', wood=WOOD, wood2=WOOD2, bead=GOLDEN, ledge='brackets', spikes='brass', metal=GOLDEN, crusher='press', raft='wheels', crumble='planks', weak=WOOD)
RANGES_HERE = {'mid': (0, 33, -.5, 19), 'far': (0, 80, -4, 43)}
WRAPS = [mat('wrap%d' % i, c, tuple(int(v*.6) for v in c), 5, bump=.2) for i, c in enumerate(((190, 48, 44), (226, 150, 44), (36, 122, 118), (54, 82, 150), (128, 52, 116), (222, 196, 142), (92, 128, 60)))]

def bundle(x, y, z, w, h=.13):
    """A manuscript: palm leaves between two boards, wrapped in cloth and tied"""
    if R.random() < .22: box(x, x+w, y, y+.3, z+.02, z+h-.02, PAPER, .005); box(x-.01, x+w+.01, y-.01, y+.31, z, z+.025, WOOD, .005); box(x-.01, x+w+.01, y-.01, y+.31, z+h-.025, z+h, WOOD, .005)
    else: box(x, x+w, y, y+.3, z, z+h, R.choice(WRAPS), .035)
    for t in (.25, .75): box(x+w*t-.015, x+w*t+.015, y-.012, y+.31, z-.002, z+h+.008, JUTE if R.random() < .5 else CREAM, 0)

def row_of_bundles(x0, x1, y, z, high):
    x = x0+.05
    while x < x1-.3:
        k = R.random(); w = min(R.uniform(.5, .78), x1-x-.04)
        if k < .74:
            for i in range(R.randint(1, max(1, int(high/.16)))): bundle(x+R.uniform(-.02, .02), y+R.uniform(0, .05), z+i*.145, w)
        elif k < .86: pot((x+.18, y+.18, z), min(.15, high/2.5), R.choice((BRASS, CLAY))); w = .36
        else:                                                              # rolls, on end or lying down
            for i in range(3): lathe([(.055, 0), (.06, .02), (.06, w-.05), (.055, w)], PAPER if i % 2 else R.choice(WRAPS), (x, y+.1, z+.06+i*.11), 8).rotation_euler = (0, math.radians(90), 0)
        x += w+R.uniform(.03, .12)

def shelves(x, w, y, h, rows, z=0.):
    box(x, x+w, y+.55, y+.62, z, z+h, WOOD2, 0); gap = (h-.5)/rows
    for p in np.linspace(x, x+w, max(2, round(w/1.7)+1)): box(p-.07, p+.07, y-.05, y+.6, z, z+h, WOOD, .02); box(p-.1, p+.1, y-.08, y, z, z+.3, WOOD2, .02)
    box(x-.12, x+w+.12, y-.12, y+.6, z, z+.18, WOOD, .02)
    for i in range(rows+1):
        b = z+.18+i*gap; box(x, x+w, y-.03, y+.6, b-.05, b, WOOD, .01)
        if i < rows: P = np.linspace(x, x+w, max(2, round(w/1.7)+1)); [row_of_bundles(a+.08, c-.08, y+.06, b, gap-.14) for a, c in zip(P, P[1:])]
    b = z+h; box(x-.15, x+w+.15, y-.16, y+.6, b, b+.12, WOOD, .03); box(x-.08, x+w+.08, y-.1, y+.6, b+.12, b+.3, WOOD2, .02); box(x-.2, x+w+.2, y-.22, y+.6, b+.3, b+.4, WOOD, .03); n = round(w/.4); [ball(.06, GOLDEN, (x+(i+.5)*w/n, y-.12, b+.21), n=6) for i in range(n)]

def ladder(x, y, h, lean):
    for g in (0, .62): tube([(x+g, y-lean, 0), (x+g, y, h)], .045, WOOD, 6)
    for i in range(1, int(h/.36)): t = i*.36/h; tube([(x, y-lean*(1-t), h*t), (x+.62, y-lean*(1-t), h*t)], .03, WOOD, 6)

def desk(x, y):
    """A low writing desk with an open manuscript, a lamp, and a cushion"""
    box(x-.62, x+.62, y-.3, y+.3, .5, .58, WOOD, .02); [box(x+a-.06, x+a+.06, y+b-.06, y+b+.06, 0, .5, WOOD2, .02) for a in (-.52, .52) for b in (-.22, .22)]; box(x-.5, x+.5, y-.26, y-.2, .3, .48, WOOD, .01)
    for i in range(5): o = box(x-.36+i*.02, x+.3+i*.02, y-.2+i*.07, y-.14+i*.07, .6+i*.03, .625+i*.03, PAPER, .004); o.rotation_euler = (0, .02*i, 0)
    lathe([(.1, 0), (.03, .05), (.03, .25), (.11, .3), (.13, .33), (.05, .33)], BRASS, (x+.45, y, .58), 12); lathe([(.03, 0), (.036, .035), (.008, .12)], FLAME, (x+.45, y-.05, .92), 8); lamp((x+.45, y-.3, 1.1), 26)
    ball(.34, WRAPS[int(x) % 5], (x-1.0, y, .16), .45, 10); [bundle(x+.85, y-.1, i*.14, .6) for i in range(int(2+x % 4))]

def tall_pillar(x, y, h, r=.26):
    box(x-r*1.6, x+r*1.6, y-r*1.6, y+r*1.6, 0, .22, GRAN2, .04); lathe([(r*1.4, .22), (r*1.5, .32), (r*1.1, .45), (r*1.25, .55), (r*1.0, .7), (r*1.02, h*.35), (r*1.2, h*.355), (r*1.2, h*.375), (r*1.0, h*.38), (r*.85, h-1.5), (r*1.15, h-1.42), (r*.9, h-1.3), (r*1.4, h-1.05), (r*1.5, h-.95), (r*1.0, h-.82), (r*1.2, h-.7)], WOOD, (x, y, 0), 18)
    for z in (h*.355, h-1.44): lathe([(r*1.22, 0), (r*1.26, .05), (r*1.22, .1)], GOLDEN, (x, y, z), 18)
    for i, (q, z) in enumerate(((.5, .7), (.85, .46), (1.2, .22))): box(x-q, x+q, y-.2, y+.2, h-z, h-z+.24, WOOD if i % 2 == 0 else WOOD2, .04)

def near():
    W = 33; n = 7; d = W/n; Y = 1.0; H = 7.6
    for i in range(n): around(W, i*d+.02, 1.5, lambda X: (tall_pillar(X, Y, H), lathe([(.02, 0), (.15, .04), (.15, .1), (.04, .14)], GOLDEN, (X, Y-.3, 2.4), 12)), i)
    box(-1, 34, Y-.25, Y+.25, H, H+.3, WOOD2, .03); box(-1, 34, Y-.32, Y+.3, H+.3, H+.42, WOOD, .03); m = 132
    for i in range(m): c = (i+.5)*W/m; ball(.055, GOLDEN, (c, Y-.26, H+.15), n=5) if i % 2 else None
    for i in range(66): c = (i+.5)*.5; box(c-.09, c+.09, Y-.5, Y+3.4, H+.42, H+.62, WOOD, .02)                                  # the joists of the gallery, its rail, and more shelves up there
    box(-1, 34, Y-.45, Y+3.5, H+.62, H+.72, WOOD2, .01)
    for i in range(99): c = (i+.5)/3; lathe([(.03, 0), (.055, .12), (.025, .25), (.06, .42), (.03, .62)], WOOD, (c, Y-.35, H+.72), 8)
    box(-1, 34, Y-.43, Y-.27, H+1.34, H+1.44, WOOD, .02); box(-1, 34, Y+3.3, Y+3.4, H+.7, 12.4, RED, 0)
    kinds = 'swsoswo'
    for i, k in enumerate(kinds):
        x = i*d
        if k == 's': shelves(x+.45, d-.9, Y+1.3, 6.6, 8); shelves(x+.4, d-.8, Y+2.4, 2.6, 3, H+.72); ladder(x+(1.0 if i % 2 else 2.9), Y+1.15, 6.4, .55) if i != 4 else None
        elif k == 'w':
            y = Y+2.6; box(x-.1, x+d+.1, y, y+.3, 0, 1.6, RED, 0); [box(a, b, y, y+.3, 1.6, H+.4, RED, 0) for a, b in ((x-.1, x+.95), (x+d-.95, x+d+.1))]; box(x, x+d, y, y+.3, 6.6, H+.4, RED, 0); lattice(x+d/2, y, 1.75, d-2.1, 4.7, WOOD, NIGHT); box(x-.1, x+d+.1, y-.06, y+.1, 1.25, 1.4, WOOD, .02)
            lamp((x+d/2, y-.9, 4), 90, (.45, .62, 1.), .5)
        if k != 's': shelves(x+.4, d-.8, Y+2.4, 2.6, 3, H+.72)
        if k == 'w': shelves(x+.6, d-1.2, y-.62, 1.25, 1)
        oil_lamp((x+d/2, Y-.1, 5.2), H-5.2, 120); lamp((x+d/2, Y-1.4, 5.0), 60, (1, .62, .3), .3)
        for a in (.2, .8): strings(x+d*a, Y-.3, H-.02, .5)
    for i in (1, 3, 6): desk(i*d+2.3, .7)
    pot((2*d+1.0, .6, 0), .3); pot((4*d+3.9, .7, 0), .28, CLAY); [lathe([(.05, 0), (.055, .9)], PAPER if j % 2 else WRAPS[j % 7], (4*d+3.75+j*.08, .7, .45), 8).__setattr__('rotation_euler', (0, .1*(j-2), 0)) for j in range(5)]
    for i in range(4): bundle(5*d+.6, .5, i*.145, .8, .14)
    y = -.35; r = 0
    while y < 5.5:                                                         # floorboards
        x = -1.-.7*(r % 2)
        while x < 34: w = R.choice((1.6, 2.1, 2.6)); box(x+.008, x+w-.008, y+.006, y+.294, -.12, -.02+R.uniform(-.008, .004), WOOD if R.random() < .6 else WOOD2, .01); x += w
        y += .3; r += 1

def mid():
    W = 33; H = 8.6; Y = 2.; n = 6; d = W/n
    for lvl in range(2):
        z = lvl*(H+.8)
        for i in range(n):
            x = i*d
            if i in (1, 4): box(x, x+d, Y+3.6, Y+3.8, z, z+H, RED, 0); lattice(x+d/2, Y+3.1, z+1.2, d-1.8, H-2.6, WOOD, NIGHT); lamp((x+d/2, Y+1.6, z+4.5), 160, (.45, .62, 1.), .6)
            elif i != 3 or lvl: shelves(x+.35, d-.7, Y+.6, H-1.1, 8, z)
            oil_lamp((x+d/2, Y-.4, z+5.6), 2.8, 130); lamp((x+d/2, Y-2, z+5), 80, (1, .6, .3), .4)
        for i in range(n): around(W, i*d, 1.5, lambda X: [setattr(o, 'location', (o.location[0], o.location[1], o.location[2]+z)) for o in new_things(lambda: tall_pillar(X, Y, H, .3))], i)
        box(-1, 34, Y-.4, Y+3.5, z+H, z+H+.8, WOOD2, .03); box(-1, 34, Y-.5, Y+.3, z+H+.7, z+H+.8, WOOD, .02); [box(c-.08, c+.08, Y-.5, Y, z+H+.4, z+H+.6, WOOD, .02) for c in np.arange(.25, 33, .5)]
    box(-1, 34, -2, 8, -.3, 0, WOOD2, 0)
    for i in range(5): desk(3+i*6.4, .6)
def new_things(f): old = set(bpy.data.objects); f(); return [o for o in bpy.data.objects if o not in old]

def far():
    """The end of the hall: tall windows between shelves, floor above floor"""
    for r in range(4):
        z = r*10.5
        for i in range(10):
            x = i*8.
            if i % 3 == 1: box(x, x+8, 6.5, 6.8, z, z+10, RED, 0); lattice(x+4, 5.9, z+1.4, 5, 7., WOOD, NIGHT)
            else: shelves(x+.6, 6.8, 5, 8.4, 6, z)
            o = new_things(lambda: tall_pillar(x, 4, 9.6, .5)); [setattr(k, 'location', (k.location[0], k.location[1], k.location[2]+z)) for k in o]; lamp((x+4, 1, z+5), 420, (1, .62, .32) if i % 3 != 1 else (.5, .66, 1), .5)
        box(-1, 81, 3.4, 7, z+9.6, z+10.5, WOOD2, .03); box(-1, 81, 3.2, 3.6, z+10.3, z+10.5, WOOD, .02)
    box(-1, 81, -6, 8, -4.2, 0, WOOD2, 0)

if __name__ == '__main__': run(globals(), ((-32, 40, 1.5, (1., .82, .62)), ((.46, .40, .62), .55)), STYLE)
