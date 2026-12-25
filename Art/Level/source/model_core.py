"""The eclipse core: a drowned temple in a sea of fire. Black stone with burning cracks, falls of lava and rocks that hang in the air."""
from model_parts import *

ASH = mat('ash', (122, 88, 86), (58, 38, 44), 3, bump=.9); ASH2 = mat('ash2', (92, 64, 68), (42, 28, 36), 3, bump=.9); BASALT = molten('basalt', (108, 78, 78), (48, 32, 40), 1.1, .022, 3.4); BASALT2 = molten('basalt2', (92, 66, 70), (40, 28, 36), 1.6, .02, 3.); RIM = mat('rimstone', (150, 108, 98), (78, 50, 52), 4, bump=.8)
LAVA = mat('lava', (255, 92, 16), (196, 26, 10), 1.6, rough=.8, glow=.75, bump=.4); HOT = mat('hot', (255, 186, 60), (255, 112, 24), 3, glow=.9); SHARD = mat('shard', (255, 120, 40), (176, 30, 26), 1.4, rough=.12, glow=.22, bump=.1); OBSID = mat('obsid', (92, 62, 92), (36, 22, 40), 2, rough=.1, bump=.1); BLACKGOLD = mat('blackgold', (230, 150, 66), (120, 60, 34), 5, rough=.35, metal=.6)
# Down where she runs, only the spikes and blades are of burning crystal, so that what hurts stands out
STYLE = dict(body='stone', stone=ASH, stone2=ASH2, trim=RIM, edge='rough', bead=OBSID, glow=LAVA, ledge='rock', spikes='crystal', metal=SHARD, ring=BLACKGOLD, crusher='block', raft='slab', crumble='slab', gem=HOT, wood2=ASH2)
RANGES_HERE = {'mid': (0, 33, -.5, 14)}

def shards(x, y, z, s, m, seed): crystal(x, y, z, s, m, seed, 9, .9)
def island(x, y, z, w, seed, ruins=False):
    """A rock that hangs in the air, torn off below"""
    r = random.Random(seed)
    for i in range(16): u = r.uniform(-1, 1); k = 1-abs(u)**1.5; rock(x+u*w, y+r.uniform(-.3, .3), z-.35-r.random()*.3, w*.26, BASALT if i % 2 else BASALT2, seed*20+i, .7, 1.3); lathe([(.01, -w*(.3+.75*k*r.random())), (.1*w, -w*.25), (.17*w, 0)], ASH2 if i % 3 else BASALT, (x+u*w*.8, y+.1, z-.1), 7, False, .06)
    if ruins: [pillar(x+a*w, y, z+.1, z+h, .4, ASH, RIM, False) for a, h in ((-.5, 2.4), (.05, 3.2), (.55, 1.6))]
    lamp((x, y-1, z-w*.8), 60*w, (1, .4, .12), .4)

def broken_pillar(x, y, h, w, seed):
    """Drums that have slipped, with fire between them"""
    r = random.Random(seed); box(x-w*.95, x+w*.95, y-w*.9, y+w*.9, 0, .3, RIM, .05); box(x-w*.75, x+w*.75, y-w*.72, y+w*.72, .3, .62, ASH, .05); z = .62; i = 0
    while z < h:
        t = r.uniform(.7, 1.15); o = (lathe([(w*.52, 0), (w*.55, .06), (w*.52, t-.08), (w*.5, t-.05)], BASALT if i % 2 else BASALT2, (x+r.uniform(-.07, .07), y, z), 8, False) if i % 3 else box(x-w*.5, x+w*.5, y-w*.5, y+w*.5, z, z+t-.05, BASALT, .04)); o.rotation_euler[2] = r.uniform(-.2, .2); lathe([(w*.42, 0), (w*.42, .1)], HOT, (x, y, z+t-.08), 10)
        if i % 3 == 1: lathe([(w*.6, 0), (w*.68, .06), (w*.6, .12)], RIM, (x, y, z+t*.4), 14)
        z += t; i += 1
    if h > 8: lathe([(w*.5, 0), (w*.8, .25), (w*.86, .4), (w*.6, .5)], RIM, (x, y, z), 14); [box(x-q, x+q, y-.4, y+.4, z+a, z+a+.26, ASH, .05) for q, a in ((.8, .5), (1.4, .76))]
    else: rock(x+.05, y, z-.2, w*.5, BASALT2, seed, .9, 1.)
    lamp((x+.9, y-1.1, 1.2), 60, (1, .42, .12), .3)

def lavafall(x, y, z1, z0, w, seed): rock(x, y+.25, z1-.25, w*.75, BASALT, seed, .5, 1.3); [rock(x+g*w*.75, y-.1, z1-.4, w*.4, ASH2, seed+g, .8, 1.) for g in (-1, 1)]; fall(x, y, z1, z0, w, LAVA, HOT, seed); lamp((x, y-1.4, (z0+z1)/2), 160, (1, .45, .12), .5); lamp((x, y-1.3, z0+.5), 100, (1, .5, .15), .4)

def near():
    W = 33; q = random.Random(9)
    for x, h, w, s in ((2.8, 9.2, 1., 1), (8.6, 4.2, .9, 2), (17.4, 9.6, 1.1, 3), (25.0, 5.6, .95, 4), (30.0, 2.4, .9, 5)): around(W, x, 2.2, lambda X: broken_pillar(X, 2.0, h, w, s), s)
    for x, h, s in ((5.7, 4.6, 1), (13.1, 3.4, 2), (21.4, 5.2, 3), (27.6, 3.2, 4)):      # walls of rock with fire running down
        def crag(X):
            for i in range(24): u = R.uniform(-1, 1); k = (1-abs(u)**1.6); z = R.random()*h*k; rock(X+u*2.1, 4.2+R.uniform(-.3, .5), z-.4, R.uniform(.5, .95), (ASH, ASH2, BASALT, BASALT2)[i % 4], s*50+i, 1., 1.)
        around(W, x, 3.5, crag, s)
        if s % 2: lavafall(x, 3.6, h-.1, .0, .8, s)
    for x, z, w, s in ((11.0, 7.6, 1.5, 3), (22.6, 8.4, 1.9, 5), (32.2, 7.4, 1.3, 7)): around(W, x, 3, lambda X: island(X, 3, z, w, s), s)
    for x, k, m, s in ((6.9, 1, OBSID, 1.2), (11.4, 2, OBSID, 1.9), (15.0, 3, OBSID, 1.0), (19.6, 4, OBSID, 1.5), (23.3, 5, OBSID, 1.4), (28.6, 6, OBSID, 1.7), (32.4, 7, OBSID, .9)): around(W, x, 2.2, lambda X: shards(X, 1.7, 0, s, m, k), k)
    y = -.4
    while y < 3.0:
        x = -1.
        while x < 34: w = R.uniform(.6, 1.3); o = box(x+.03, x+w-.03, y+.03, y+.62, -.3, -.02+R.uniform(-.06, .02), (ASH, ASH2, BASALT2)[R.randrange(3)], .04); x += w
        y += .65
    water(-1, 34, -.4, 9, -.16, LAVA, 4, .02)
    for i in range(20): x = q.uniform(0, W); s = q.uniform(.12, .36); k = q.randrange(999); yy = q.uniform(1.5, 3); around(W, x, 1, lambda X: rock(X, yy, -.05, s, ASH2 if k % 2 else ASH, k), k)

def mid():
    W = 33; q = random.Random(7); water(-1, 34, -2, 20, -.1, LAVA, 4, .03)
    for i in range(34): x = q.uniform(0, W); y = q.uniform(-1, 14); k = q.randrange(999); s = q.uniform(.5, 1.3); around(W, x, 2.4, lambda X: rock(X, y, -.45*s, s, (ASH, ASH2, BASALT2)[k % 3], k, .5, 1.7), k)
    for x, y, h, s in ((4.4, 5, 7.4, 1), (12.2, 8, 9.8, 2), (20.0, 5, 6.4, 3), (28.6, 7, 9.0, 4)):
        def crag(X):
            for i in range(44): t = R.random(); u = R.uniform(-1, 1)*(1-t*.8)*2.7; rock(X+u, y+R.uniform(-.6, .6), t*h-.6, R.uniform(.6, 1.25)*(1.15-t*.6), (ASH, ASH2, BASALT, BASALT2)[i % 4], s*60+i, 1.25, .85)
        around(W, x, 5, crag, s); lavafall(x+.3, y-1.5, h*.5, .0, 1., s) if s % 2 else None
    for x, z, w, s in ((8.4, 6.6, 1.8, 1), (16.4, 9.4, 2.4, 2), (24.6, 7.6, 2.0, 3)): around(W, x, 4, lambda X: island(X, 3, z, w, s, True), s)
    for a in (8., 24.2):                                                   # what is left of a hall
        [pillar(a+i*1.7, 4, -.3, 3.4 if i != 1 else 1.8, .5, ASH, RIM, i != 1) for i in range(3)]; beam(a+1.7+.7, a+4.2, 3.6, 4.5, 3.4, 3.9, ASH)
    for i in range(12): x = (i+q.random())*W/12; lamp((x, 1, .5), 60, (1, .42, .1), .5)

def far():
    q = random.Random(3); water(-2, 82, -8, 44, -.4, LAVA, 4, .05); t = mat('tower', (134, 88, 84), (70, 40, 48), 3); gopuram(14, 24, 9, 8, t); gopuram(64, 26, 10, 8, t)
    for r in range(4):
        for j in range(5):
            x = (j+q.random())*80/5; h = q.uniform(5, 9)+r*2.2; y = 4+r*8
            for i in range(26): u = q.random(); a = q.uniform(-1, 1)*(1-u*.85)*3.6; rock(x+a, y+q.uniform(-1, 1), u*h-1.5, q.uniform(1., 2.)*(1.2-u*.75), (ASH, ASH2, BASALT, BASALT2)[i % 4], r*999+j*40+i, 1.4, .8)
            if j % 2 == r % 2: lavafall(x, y-2.6, h*.5, -.3, 1.3, j)
        for i in range(12): rock(q.uniform(-2, 82), 2+r*8+q.uniform(-2, 2), -.9, q.uniform(1, 2.6), ASH2, r*80+i, .35, 1.8)
    for x, z, w, s in ((26, 17, 3, 1), (44, 13, 4, 2), (74, 19, 3.4, 3), (5, 20, 3, 4)): island(x, 18, z, w, s, s % 2 == 0)

if __name__ == '__main__': run(globals(), ((-34, 40, 2.1, (1., .62, .42)), ((.52, .24, .28), .75)), STYLE)
