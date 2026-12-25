"""The coconut grove by the backwaters in the morning: palms, thatched huts, boats and nets."""
from model_parts import *

TRUNK = mat('trunk', (176, 140, 100), (104, 76, 58), 6, grain=(1, 1, 3), bump=.8); PALM = mat('palmleaf', (118, 176, 58), (50, 118, 56), 3); PALM2 = mat('palmleaf2', (176, 190, 66), (92, 140, 52), 3); THATCH = mat('thatch', (212, 168, 96), (138, 98, 56), 5, rough=1); MUD = mat('mud', (206, 146, 96), (156, 100, 70), 2.5); SAND = mat('sand', (226, 178, 112), (172, 122, 78), 7, bump=.7); SAND2 = mat('sand2', (194, 140, 86), (138, 92, 62), 7, bump=.7)
GRASS = mat('grass', (142, 188, 62), (70, 136, 56), 5); GRASS2 = mat('grass2', (204, 206, 84), (122, 162, 60), 5); POLE = mat('pole', (214, 180, 96), (146, 108, 56), 6, grain=(4, 4, .5)); LAGOON = mat('lagoon', (92, 168, 156), (58, 130, 134), 1.2, rough=.1, bump=.15); NUT = mat('nut', (150, 98, 58), (96, 58, 40), 8, bump=1); HULL = mat('hull', (92, 58, 42), (48, 32, 30), 4, grain=(.2, 1, 3)); HIBISCUS = mat('hibiscus', (248, 84, 60), (214, 40, 50), 8)
STYLE = dict(body='earth', stone=SAND, stone2=SAND2, pebble=mat('shell', (246, 222, 180), (206, 168, 124), 6), trim=SAND, edge='grass', leaf=GRASS, leaf2=GRASS2, ledge='bamboo', pole=POLE, wood=POLE, wood2=TEAK, spikes='bamboo', metal=POLE, crusher='coconuts', nut=NUT, raft='boat', crumble='planks', weak=THATCH, ring=BRASS)
RANGES_HERE = {'mid': (0, 33, -.5, 14)}

def hut(x, w, y=1.6):
    """Mud walls, a deep verandah and a thatched roof"""
    H = 2.7; box(x-.2, x+w+.2, y-1.1, y+2.6, 0, .35, MUD, .05); box(x+.2, x+w-.2, y+.4, y+2.4, .35, H, MUD); [post(p, y-.8, .35, H-.35, .07, TEAK) for p in np.linspace(x, x+w, 4)]; box(x-.2, x+w+.2, y-.9, y-.7, H-.4, H-.28, TEAK)
    c = x+w*.62; box(c-.42, c+.42, y+.34, y+.42, .35, 2.2, DTEAK); box(c-.5, c+.5, y+.3, y+.42, 2.2, 2.32, TEAK); window(x+w*.26, y+.38, 1.1, .7, .8); box(x+.2, x+w-.2, y+.38, y+.42, .35, .8, mat('ochre', (176, 76, 52), (130, 50, 44), 3))
    thatch(x-.8, x+w+.8, y-1.9, y+.9, H-.75, H+1.2, THATCH, int(x), .9); [lathe([(.16, 0), (.17, (w-.2)/12+.03)], THATCH, (x+.1+i*(w-.2)/12, y+.9, H+1.22), 8, True, .05).__setattr__('rotation_euler', (0, math.radians(90), 0)) for i in range(12)]
    pot((x+.3, y-.75, .35), .26, CLAY); pot((x+.85, y-.7, .35), .2, CLAY); pot((x+w-.2, y-.8, .35), .22); oil_lamp((c-.8, y-.6, 1.75), .6, 40); lamp((x+w/2, y-.2, 1.9), 40)
    for i in range(5): basket((x+w*.42+i*.02, y-.7, .35+i*.0), .22, 3) if i == 0 else None

def boat(x, y, l, z=0., cabin=False):
    """A long boat of sewn planks with raised ends; the big ones have a house of mats on them"""
    b = l*.09+.12
    for s in (-1, 1): sheet(lambda u, v: (x+(u-.5)*l, y+s*b*math.sin(math.pi*u)**.6*math.sin(v*math.pi/2+.0), z-.15+(.5+.05*l)*v**1.4*1.0+(.12*l)*abs(2*u-1)**4), 26, 5, HULL, .04)
    sheet(lambda u, v: (x+(u-.5)*l*.86, y+(v-.5)*2*b*math.sin(math.pi*u)**.6*.9, z+.3+.02*l), 14, 2, TEAK, .03); [lathe([(.05, 0), (.12, .1), (.03, .3), (.01, .5)], BRASS, (x+g*l*.49, y, z+.35+.17*l), 8) for g in (-1, 1)]
    if cabin:
        w, h = l*.62, 1.5
        for i in range(7): c = x-w/2+i*w/6; sheet(lambda u, v: (c+(u-.5)*.07, y-b*1.06*math.cos(math.pi*v), z+.35+(h+.04)*math.sin(math.pi*v)**.5), 1, 14, TEAK, .03)
        sheet(lambda u, v: (x+(u-.5)*w, y-b*math.cos(math.pi*v), z+.35+h*math.sin(math.pi*v)**.5), 20, 14, THATCH, .05); [box(x+g-.32, x+g+.32, y-b*1.05, y-b*.8, z+.8, z+1.3, DARK, .02) for g in (-w*.25, w*.08)]

def fence(x0, x1, y):
    n = round((x1-x0)/.5)
    for i in range(n+1): lathe([(.05, 0), (.05, .4), (.062, .42), (.05, .44), (.045, .95+.1*(i % 3))], POLE, (x0+(x1-x0)*i/n, y, 0), 8)
    for z in (.4, .78): tube([(x0-.1, y-.05, z), ((x0+x1)/2, y-.05, z-.03), (x1+.1, y-.05, z)], .035, POLE)

def pandan(x, y, s, seed):
    r = random.Random(seed); blades(x, y, .05, 36, 1.35*s, PALM, .1, seed, .085*s, 1.1); blades(x, y-.1, .05, 14, .9*s, PALM2, .12, seed+1, .08*s, 1.4)

def near():
    W = 33; q = random.Random(12); box(-1, 34, -.4, 4.8, -.3, -.02, GRASS, 0)
    for x, y, h, l, s in ((1.6, 1.4, 8.4, 1.1, 1), (4.6, 2.6, 7.2, -1.2, 2), (13.2, 1.6, 8.0, 1.5, 3), (15.8, 2.9, 7.0, -.7, 4), (22.6, 1.3, 8.3, -1.3, 5), (24.4, 2.7, 6.9, 1.2, 6), (31.2, 2.4, 7.6, .8, 8)): around(W, x, 4.5, lambda X: coco(X, y, -.1, h, l, s, PALM if s % 2 else PALM2, TRUNK), s)
    hut(7.0, 4.2); hut(26.6, 3.4, 1.9); fence(16.8, 21.6, 1.5); around(W, 0, 3, lambda X: fence(X-1.2, X+1.0, 1.7), 3)
    coconut_heap(5.6, .9, 0); coconut_heap(6.1, .6, 0); coconut_heap(25.4, .9, 0); boat(19.2, .9, 4.4, .12); banana(12.2, 1.5, 0); banana(25.2, 2.2, 0)
    for x, s in ((3.2, 1.), (12.6, .8), (16.4, 1.0), (22.9, .8), (30.9, 1.1), (28.9, .55)): around(W, x, 2, lambda X: pandan(X, .9, s, int(x)), int(x))
    for i in range(12): x = (i+q.random())*W/12; y = q.uniform(2.8, 3.8); s = q.randrange(99); around(W, x, 1.6, lambda X: (bush(X, y, 0, .85, GRASS if s % 2 else PALM, s, .19), [ball(.075, HIBISCUS, (X+R.uniform(-.8, .8), y-.7, R.uniform(.3, .9)), n=5) for _ in range(8 if s % 2 else 0)]), s)
    for i in range(110): x = q.uniform(0, W); y = q.uniform(-.3, 4); s = q.randrange(999); around(W, x, .5, lambda X: blades(X, y, -.03, 12, q.uniform(.16, .45), GRASS if s % 3 else GRASS2, .25, s, .028), s)
    for x in (9.5, 21.2, 29.7): lathe([(.13, 0), (.15, .1), (.12, .2), (.02, .24)], NUT, (x, .3, 0), 10)

def mid():
    """The backwater, with boats, and palms on the bank beyond"""
    W = 33; q = random.Random(8); water(-1, 34, -2, 15, 0, LAGOON, 4, .012); boat(8, 3.2, 7.5, 0, True); boat(24.5, 6.5, 6.2, 0, True); boat(17, 1.5, 3.6); boat(30, 2.2, 3.2)
    for x in (13.2, 20.5):                                                 # poles for the nets
        [tube([(x+a, 5, -.2), (x+a*.2, 5, 3.6)], .05, TEAK) for a in (-.9, .9)]; sheet(lambda u, v: (x+(u-.5)*3.2, 4.6+(v-.5)*1.6, 2.7-1.5*(1-abs(2*u-1)**2)*(1-abs(2*v-1)**2)+.9*abs(2*u-1)), 14, 8, JUTE, .01).modifiers.new('w', 'WIREFRAME').__setattr__('thickness', .03); tube([(x-1.6, 4.6, 3.6), (x, 5, 3.7), (x+1.6, 4.6, 3.6)], .03, TEAK)
    box(-1, 34, 15, 22, -.5, .35, GRASS, .1)
    for i in range(20): x = (i+q.random())*W/20; s = q.randrange(99); h = q.uniform(3.6, 6.2); y = q.uniform(15.5, 19); around(W, x, 3, lambda X: coco(X, y, .3, h, q.uniform(-1, 1), s, PALM if s % 2 else PALM2, TRUNK, .85), s)
    for i in range(30): x = (i+q.random())*W/30; s = q.randrange(99); around(W, x, 1.4, lambda X: bush(X, 15.4, .2, .8, PALM if s % 2 else GRASS, s, .26), s)
    for x, w in ((4, 2.6), (16, 2.4), (27, 2.8)): box(x, x+w, 16, 17.5, .3, 1.7, MUD); thatch(x-.4, x+w+.4, 15.2, 16.6, 1.3, 2.4, THATCH, int(x), .5)
    for i in range(9): x = q.uniform(0, W); around(W, x, 1, lambda X: blades(X, -.4, -.05, 16, 1., GRASS, .3, i, .04), i)

def far():
    q = random.Random(2); water(-2, 82, -8, 40, -.3, LAGOON, 3, .02)
    for i, (y, h) in enumerate(((16, 1.), (26, 1.5), (36, 2.))):
        for x0 in range(-4, 84, 11):
            w = q.uniform(5, 10); x = x0+q.uniform(-2, 4)+i*3; ball(w*.62, GRASS, (x, y+2, -.3), .14, 10)
            for k in range(int(w*1.0)): a = x+q.uniform(-.5, .5)*w; coco(a, y+q.uniform(0, 2), .2, q.uniform(3.6, 6.4), q.uniform(-.9, .9), q.randrange(99), PALM if k % 2 else PALM2, TRUNK, 1.05)
            foliage([(x+q.uniform(-.5, .5)*w, y, .5, .9, 60) for _ in range(6)], PALM, .5, x0)
    for x, y, l in ((12, 6, 8), (44, 10, 7), (67, 5, 6)): boat(x, y, l, -.3, True)
    hill = mat('hill', (120, 160, 120), (92, 134, 110), .5, bump=.2)
    for i in range(9): rock(i*10, 46, -3.5, q.uniform(7, 10), hill, i, .75, 1.7)

if __name__ == '__main__': run(globals(), ((-40, 38, 3.6, (1., .86, .58)), ((.56, .74, .78), .65)), STYLE)
