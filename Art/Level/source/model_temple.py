"""The temple court by day, after reference.png: carved granite pillars, brass lamps on chains, vines, a tank, pillared walks and the gate tower behind."""
from model_parts import *

CARVED = mat('carved', (206, 172, 122), (124, 94, 68), 4, bump=.7); CARVED2 = mat('carved2', (178, 144, 102), (104, 78, 60), 4, bump=.7); PALE = mat('pale', (232, 204, 152), (160, 124, 88), 5, bump=.5); MOSS = mat('moss', (128, 156, 68), (72, 100, 50), 7, rough=1, bump=1); IVY = mat('ivy', (96, 156, 70), (40, 96, 54), 3); IVY2 = mat('ivy2', (152, 184, 80), (76, 128, 56), 3)
POOL = mat('pool', (54, 140, 136), (28, 96, 106), 1.5, rough=.12, bump=.2); PAD = mat('pad', (96, 160, 84), (50, 110, 66), 3, rough=.4); SHADE = mat('shade2', (62, 62, 66), (34, 36, 44), 3); STEEL = mat('steel', (204, 208, 214), (112, 116, 132), 6, rough=.45, metal=.35)
STYLE = dict(body='stone', stone=CARVED, stone2=CARVED2, trim=PALE, edge='petals', bead=PALE, stud=CARVED2, ledge='corbels', spikes='iron', metal=STEEL, ring=BRASS, crusher='block', raft='slab', crumble='slab', leaf=IVY)
RANGES_HERE = {'mid': (0, 33, -.5, 14)}

def chained(x, y, top, z, s=1.):
    """A brass lamp with a ring of flames, on a chain"""
    n = int((top-z-.7)/.13)
    for i in range(n): c = z+.7+i*.13; tube([(x+(.03 if i % 2 else .045)*math.cos(a), y+(.045 if i % 2 else .02)*math.sin(a), c+.075*math.sin(a+.8)) for a in np.linspace(0, 2*math.pi, 8)], .012, BRASS, 4)
    lathe([(.02, -.24), (.07, -.18), (.05, -.12), (.2, -.05), (.44, .08), (.48, .14), (.4, .13), (.1, .12), (.07, .2), (.16, .26), (.18, .3), (.07, .36), (.05, .46), (.1, .52), (.02, .7)], BRASS, (x, y, z), 20)
    for a in np.linspace(0, 2*math.pi, 6)[:-1]: lathe([(.03, 0), (.042, .05), (.01, .17)], FLAME, (x+.42*math.cos(a+.3), y+.42*math.sin(a+.3), z+.14), 8)
    lamp((x, y-.5, z+.3), 70, (1, .66, .3), .15)

def near():
    W = 33; n = 6; d = W/n; T = 7.3; Y = 1.7; q = random.Random(4)
    for i in range(n):
        def one(X, i=i):
            pillar(X, Y, 0, T, 1.0, CARVED if i % 2 else CARVED2, PALE); [box(X+g*.36-.03, X+g*.36+.03, Y-.56, Y-.4, .9, 2.5, PALE, .01) for g in (-1, 1)]
            foliage([(X+R.uniform(-.5, .5), Y-.6, R.uniform(.0, T) if i % 2 else R.uniform(0, 1), .15, 24) for _ in range(9)], IVY, .15, i, .9); foliage([(X+R.uniform(-.8, .8), Y-.75, R.uniform(.0, .3), .13, 34) for _ in range(5)], MOSS, .07, i)
        around(W, (i+.35)*d, 2.6, one, i+1)
    beam(-1, 34, Y-.6, Y+.7, T, T+.8, CARVED); m = 60
    for i in range(m): c = (i+.5)*W/m; box(c-.2, c+.2, Y-.66, Y-.55, T+.2, T+.54, CARVED2, .03); ball(.09, PALE, (c, Y-.68, T+.37), 1, 6)
    eaves(-.75, 33.75, Y-.55, T+.85, CARVED, .95)
    for i in range(20): x = (i+q.random())*W/20; s = q.randrange(99); around(W, x, 1.6, lambda X: (foliage([(X+R.uniform(-.7, .7), Y-.95, T+R.uniform(.6, 1.7), .3, 60) for _ in range(3)], IVY if s % 3 else IVY2, .2, s, .6), vine(X, Y-1.0, T+.7, q.uniform(.6, 3.2), IVY if s % 2 else IVY2, s, .17)), s)
    for i in range(n): chained((i+.85)*d % W, Y-.2, T, 4.7+(i % 3)*.55) if (i+.85)*d % W > .6 else None
    y = -.35                                                               # the walk along the tank, and steps down to it
    for r in range(4):
        x = -1.
        while x < 34: w = R.uniform(.7, 1.3); box(x+.012, x+w-.012, y+.012, y+.72, -.3, -.02+R.uniform(-.015, .012), CARVED if R.random() < .6 else PALE, .03); x += w
        y += .74
    for i in range(3): box(-1, 34, 2.6+i*.4, 3.1+i*.4, -.6, -.14-.13*i, CARVED2, .03)
    water(-1, 34, 3.4, 8, -.45, POOL, 3, .012)
    for i in range(26): x = q.uniform(0, W); yy = q.uniform(4, 7); s = q.uniform(.18, .36); a = q.uniform(0, 6); sheet(lambda u, v: (x+math.cos(a+.25+u*5.8)*s*v, yy+math.sin(a+.25+u*5.8)*s*v*.9, -.38+.03*v**4), 16, 3, PAD, .008)
    for x, k in ((4.2, 1), (9.8, 2), (15.4, 3), (20.2, 4), (26.4, 5), (31.2, 6)):
        if k % 2: around(W, x, 2, lambda X: (fern(X, 1.2, 0, 1.0, IVY, k, 12), blades(X+.5, 1.5, 0, 20, .8, IVY2, .25, k, .04)), k)
        else: pot((x, 1.0, 0), .32, CLAY); pot((x+.62, .9, 0), .22, CLAY); pot((x-.5, 1.1, 0), .2, BRASS)
    for i in range(24): x = q.uniform(0, W); yy = q.uniform(-.2, 2.4); s = q.randrange(99); around(W, x, .5, lambda X: blades(X, yy, -.03, 10, q.uniform(.15, .35), IVY2 if s % 2 else IVY, .15, s, .025), s)

def walk(x0, x1, y, z, H, n, m, back=True):
    """A pillared walk with a dark hall behind it"""
    box(x0-.2, x1+.2, y-.5, y+3, z-.6, z, CARVED2, .03); box(x0-.25, x1+.25, y-.56, y, z-.16, z, PALE, .02)
    for i in range(n+1): pillar(x0+(x1-x0)*i/n, y, z, z+H, .46, m, PALE)
    beam(x0-.3, x1+.3, y-.4, y+.6, z+H, z+H+.45, CARVED); eaves(x0-.3, x1+.3, y-.4, z+H+.45, CARVED, .75); box(x0-.2, x1+.2, y+2.2, y+2.4, z, z+H, SHADE, 0); box(x0-.2, x1+.2, y, y+2.4, z+H-.02, z+H, SHADE, 0)

def shrine(x, y, z):
    """The door of the inner hall: steps, a doorway with carved frames, and a stepped roof with a finial"""
    steps(x-1.5, x+1.5, y-2.1, 0, 5, z/5, .34, PALE); box(x-2.1, x+2.1, y-.4, y+2, 0, z, CARVED2, .03); H = 3.4
    for i in range(4): w = 1.05+i*.2; [box(x+g*w-.1, x+g*w+.1, y-.3+i*.08, y+1, z, z+H-.5+i*.12, PALE if i % 2 else CARVED, .02) for g in (-1, 1)]; box(x-w-.1, x+w+.1, y-.3+i*.08, y+1, z+H-.7+i*.12, z+H-.5+i*.12, PALE if i % 2 else CARVED, .02)
    box(x-1, x+1, y+.6, y+.8, z, z+H, DARK, 0); lamp((x, y+.2, z+1.6), 60, (1, .6, .25), .2)
    for g in (-1, 1): pillar(x+g*2.0, y-.2, z, z+H, .5, CARVED, PALE, False)
    zz = z+H; beam(x-2.5, x+2.5, y-.6, y+1.4, zz, zz+.4, CARVED); eaves(x-2.5, x+2.5, y-.6, zz+.4, PALE, .8); zz += 1.6
    for i in range(3): w = 1.9-i*.5; box(x-w, x+w, y-.2+.1*i, y+1.2, zz, zz+.55, CARVED, .03); box(x-w-.12, x+w+.12, y-.32+.1*i, y+1.2, zz+.5, zz+.64, PALE, .02); [lathe([(.17, 0), (.19, .06), (.13, .2), (.05, .32), (.01, .4)], PALE, (x-w+.2+j*(2*w-.4)/max(1, 5-i), y-.2+.1*i, zz+.64), 8) for j in range(6-i)]; zz += .8
    lathe([(.5, 0), (.48, .2)], CARVED, (x, y+.4, zz-.1), 8, False); lathe([(.78, .18), (.86, .26), (.78, .46), (.52, .68), (.26, .8)], PALE, (x, y+.4, zz-.1), 8, False); [ball(.15, CARVED, (x+.72*math.cos(g), y+.4+.72*math.sin(g), zz+.28), 1.2, 6) for g in np.linspace(0, 2*math.pi, 9)[:-1]]; lathe([(.2, 0), (.06, .08), (.16, .22), (.02, .55)], BRASS, (x, y+.4, zz+.68), 12)

def mid():
    W = 33; water(-1, 34, -2, 2.4, -.1, POOL, 5, .012); q = random.Random(6)
    for i in range(3): box(-1, 34, 2.3+i*.4, 9, -.4, .16*(i+1)-.05, CARVED if i % 2 else CARVED2, .03)
    walk(-1.2, 5.2, 5, 1., 3.6, 4, CARVED); shrine(8.2, 4.8, 1.0); walk(11.2, 21.6, 5, 1., 3.6, 6, CARVED); shrine(24.6, 4.8, 1.0); walk(27.6, 34.2, 5, 1., 3.6, 4, CARVED)
    for x, s, k in ((6., 1.1, 1), (22.2, 1.2, 3), (13.9, .9, 4), (31, 1.0, 5)):    # trees that look over the wall
        c = [(a*s, b*s) for a, b in ((0, 1.4), (-1.3, .5), (1.3, .6), (.5, 2.2), (-.6, 1.9))]; around(W, x, 4, lambda X: (limb([(X+.2*math.sin(t*4), 8.6, 7.6*t) for t in np.linspace(0, 1, 9)], .34*s, .22*s, TEAK, 9, .05), [ball(1.15*s, mat('heart', (52, 92, 50), (28, 58, 40), 4), (X+a, 8.6, 7+b)) for a, b in c], foliage([(X+a, 8.3, 7+b, 1.35*s, 260) for a, b in c], IVY if k % 2 else IVY2, .3, k)), k)
    for x, h, l, s in ((17.5, 9.6, .9, 2), (28.6, 10.2, -.8, 4), (2.6, 9.2, -.7, 6)): coco(x, 8, 0, h, l, s, IVY2 if s % 4 else IVY, TEAK, .95)
    for i in range(16): x = (i+q.random())*W/16; s = q.randrange(99); around(W, x, 1.4, lambda X: (fern(X, 2.4, .1, .9, IVY, s, 10), blades(X+.6, 2.3, .0, 18, .8, IVY2, .3, s, .05)), s)

def far():
    q = random.Random(2); tower = mat('tower', (236, 200, 146), (168, 126, 96), 3); gopuram(26, 18, 12, 9, tower); gopuram(62, 24, 8.4, 8, tower); gopuram(6, 27, 6.4, 6, tower)
    for r in range(4):
        for i in range(24): x = -2+(i+q.random())*84/24; y = 4+r*5; h = 1.6+r*1.1+q.uniform(-.8, 1); s = q.uniform(1.1, 1.9); ball(s*.85, mat('heart2', (72, 118, 62), (44, 84, 52), 2), (x, y+.4, h-.3), .85, 9); foliage([(x, y, h, s, 200)], IVY if (i+r) % 3 else IVY2, .5, r*50+i, .2)
        for i in range(8): coco(q.uniform(0, 80), 5+r*5, 0, q.uniform(5.5, 8.5)+r*.5, q.uniform(-.9, .9), i+r*9, IVY if i % 2 else IVY2, TEAK, 1.05)
    hill = mat('hill', (142, 170, 128), (110, 144, 120), .5, bump=.2); [rock(i*11, 44, -3.5, q.uniform(8, 12), hill, i, .8, 1.6) for i in range(8)]
    box(-2, 82, 0, 40, -4.2, .2, IVY, 0)

if __name__ == '__main__': run(globals(), ((-38, 50, 3.6, (1., .92, .74)), ((.50, .68, .82), .62)), STYLE)
