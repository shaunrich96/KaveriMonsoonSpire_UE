"""The spice mine: timbered galleries, carts of glowing turmeric ore on rails, and crystals that light the caves."""
from model_parts import *

ROCKM = mat('rockm', (112, 118, 146), (50, 54, 80), 2.6, bump=.9); ROCKN = mat('rockn', (86, 92, 120), (38, 42, 66), 2.6, bump=.9); BEAM = mat('beam', (190, 124, 68), (104, 60, 40), 5, grain=(1.5, 1.5, .15), bump=.7); BEAMX = mat('beamx', (190, 124, 68), (104, 60, 40), 5, grain=(.15, 1.5, 1.5), bump=.7)
CYAN = mat('cyan', (92, 240, 226), (22, 146, 186), 2, rough=.15, glow=.16, bump=.1); BLUEC = mat('bluec', (104, 160, 250), (40, 74, 190), 2, rough=.15, glow=.14, bump=.1); AMBER = mat('amber', (255, 186, 52), (236, 112, 24), 3, rough=.2, glow=.28, bump=.2); STEEL = mat('steel', (150, 156, 174), (72, 74, 96), 6, rough=.4, metal=.4); SEAM = mat('seam', (255, 170, 40), (150, 74, 30), 4, glow=.15)
# Down where she runs, only the spikes and blades are cyan, so that what hurts stands out
STYLE = dict(body='stone', stone=ROCKM, stone2=ROCKN, trim=mat('trimm', (140, 146, 172), (72, 76, 104), 3), edge='rough', bead=BLUEC, ledge='rock', spikes='crystal', metal=CYAN, crusher='block', raft='cart', crumble='planks', weak=BEAMX, wood=BEAM, wood2=mat('dbeam', (120, 74, 48), (66, 40, 34), 5), ring=mat('rust', (206, 132, 70), (124, 66, 46), 5, rough=.5, metal=.5), gem=CYAN)
RANGES_HERE = {'mid': (0, 33, -.5, 19), 'far': (0, 80, -4, 43)}

def gems(x, y, z, s, m, seed, light=26): crystal(x, y, z, s, m, seed, 8, .8); lamp((x, y-.9, z+s*.6), light*s, (.3, .9, 1.) if m is CYAN else (.4, .55, 1.) if m is BLUEC else (1., .58, .2), .3)

def frame(x, w, y, h, seed):
    """Two posts, a crossbeam, braces, wedges and a lantern"""
    r = random.Random(seed)
    for g in (x, x+w): o = box(g-.2, g+.2, y-.2, y+.2, -.1, h, BEAM, .05); o.rotation_euler = (0, r.uniform(-.02, .02), 0); [box(g-.23, g+.23, y-.23, y+.23, z, z+.1, STEEL, .01) for z in (.6, h-.9)]; [ball(.03, BRASS, (g+a, y-.24, z+.05), n=5) for z in (.6, h-.9) for a in (-.14, .14)]
    box(x-.7, x+w+.7, y-.24, y+.24, h, h+.42, BEAMX, .05)
    for g, s in ((x, 1), (x+w, -1)): o = box(-.11, .11, -.13, .13, 0, 1.5, BEAM, .03); o.location = (g+s*.62, y, h-.55); o.rotation_euler = (0, s*math.radians(45), 0)
    for i in range(int(w/.62)+2): q = x-.5+i*.62; o = box(q, q+.56, y-.35, y+2.4, h+.42, h+.52, BEAM, .02); o.rotation_euler = (0, r.uniform(-.04, .04), 0)
    c = x+w*r.uniform(.4, .6); tube([(c, y-.1, h), (c, y-.1, h-.75)], .015, STEEL); lathe([(.16, 0), (.18, .05), (.13, .08), (.13, .38), (.2, .42), (.05, .56)], STEEL, (c, y-.1, h-1.3), 10); lathe([(.14, .1), (.16, .22), (.14, .36)], mat('lantern', (255, 176, 64), (246, 130, 36), 3, glow=.8), (c, y-.1, h-1.3), 10); lamp((c, y-1.3, h-1.0), 150, (1., .6, .26), .15)

def cart(x, y, ore):
    sheet(lambda u, v: (x+(u-.5)*(1.5+.4*v), y-.5-.05*v, .42+.8*v), 6, 3, STEEL, .06); box(x-.8, x+.8, y-.45, y+.5, .4, .5, STEEL, .02); [sheet(lambda u, v: (x+g*(.75+.2*v), y-.5+u*1., .42+.8*v), 3, 3, STEEL, .06) for g in (-1, 1)]; [box(x-.98, x+.98, y-.6, y-.5, z, z+.09, mat('cartrim', (206, 132, 70), (124, 66, 46), 5, metal=.4), .01) for z in (1.16,)]; [ball(.04, BRASS, (x+a, y-.56, z), n=5) for a in (-.6, -.2, .2, .6) for z in (.56, 1.02)]
    for a in (-.45, .45): lathe([(.25, 0), (.29, .02), (.29, .06), (.24, .09), (.08, .1), (.05, .16)], STEEL, (x+a, y-.42, .3), 18).rotation_euler = (math.radians(90), 0, 0)
    r = random.Random(int(x*10)); [rock(x+r.uniform(-.7, .7), y+r.uniform(-.3, .3), 1.05+r.uniform(0, .4), r.uniform(.14, .26), ore, r.randrange(99)) for _ in range(26)]; lamp((x, y-.4, 2.0), 70, (1, .6, .2), .3)

def cave(W, y, z, seed, n, s, m, m2, up=False, reach=4):
    """A mass of rock along the floor or, hanging, along the ceiling"""
    q = random.Random(seed)
    for i in range(n):
        x = (i+q.random())*W/n; k = q.randrange(999); t = s*q.uniform(.7, 1.3); around(W, x, reach, lambda X: rock(X, y+q.uniform(-.3, .3)*0, z-(t*.9 if up else t*.4), t, m if k % 2 else m2, k, .95, 1.25), k)
        if up and i % 2: l = q.uniform(.6, 2.2); around(W, x+.5, 1, lambda X: lathe([(.01, -l), (.08, -l*.6), (.2, -l*.25), (.42, 0), (.5, .4)], m2, (X, y-s*.4, z-t*.35), 9, True, .06), k)

def near():
    W = 33; q = random.Random(4)
    for i in range(7): x = -1+i*5; rock(x, 2, -2.36, 3, ROCKN, i, .8, 1.3) if 0 else None
    y = -.4
    while y < 4.8:                                                         # a floor of broken slabs
        x = -1.
        while x < 34: w = R.uniform(.5, 1.2); box(x+.02, x+w-.02, y+.02, y+.56, -.35, -.02+R.uniform(-.05, .02), ROCKM if R.random() < .5 else ROCKN, .05); x += w
        y += .58
    for g in (.55, 1.25): box(-1, 34, g-.045, g+.045, .06, .17, STEEL, .02)
    for i in range(50): c = (i+.5)*W/50; box(c-.11, c+.11, .3, 1.5, -.02, .07, BEAM, .02)
    for i, (x, w, h) in enumerate(((1.4, 4.4, 6.3), (9.2, 4.0, 5.9), (17.6, 4.6, 6.5), (26.2, 4.2, 6.1))): frame(x, w, 2.0, h, i+3)
    cart(5.0, .95, AMBER); cart(6.9, .95, mat('ore2', (224, 70, 44), (150, 30, 30), 5, glow=.12)); cart(23.2, .95, AMBER)
    for x, s, m, k in ((7.9, 1.5, BLUEC, 1), (15.3, 2.4, BLUEC, 2), (16.4, 1.3, AMBER, 3), (24.4, 1.6, BLUEC, 4), (32., 2.1, AMBER, 5), (11.4, .9, AMBER, 6), (20, .8, BLUEC, 8)): around(W, x, 2.4, lambda X: gems(X, 2.6, 0, s, m, k), k)
    for x, s, k in ((8.4, 1.4, 1), (15.8, 1.7, 2), (24.9, 1.5, 3), (32.4, 1.8, 4)):
        around(W, x, 5, lambda X: ([rock(X+R.uniform(-1., 1.), 3.6+R.uniform(-.2, .6), z*.5-.4, s*R.uniform(.4, .85), ROCKM if z % 2 else ROCKN, k*30+z, 1.1, .95) for z in range(0, 23)], [rock(X+(c := R.uniform(-.7, .7))+R.uniform(-.25, .25), 2.62, (b := R.uniform(.5, 7))+R.uniform(-.2, .2), R.uniform(.05, .13), SEAM, z*9+g, .9, 1.) for z in range(8) for g in range(6)], gems(X+.4, 2.5, 4.4+k*.3, .8, CYAN if k % 2 else BLUEC, k+20, 40)), k)
    cave(W, 2.4, 10.2, 3, 26, 1.25, ROCKM, ROCKN, True)
    for i in range(26): x = q.uniform(0, W); k = q.randrange(999); s = q.uniform(.12, .4); yy = q.uniform(1.9, 3.6); around(W, x, 1, lambda X: rock(X, yy, -.06, s, ROCKM if k % 2 else ROCKN, k), k)
    for x in (3.0, 19.2, 28.8): [sack((x+a, 2.3, 0), .27, 1+int(x+a*3)) for a in (0, .62)]
    for x in (12.6, 21.4): tube([(x, 1.9, 0), (x+.5, 2.1, 1.7)], .045, BEAM); sheet(lambda u, v: (x+.5+(u-.5)*1.1, 2.05+(v-.5)*.1, 1.72-.35*(2*u-1)**2), 10, 1, STEEL, .06)
    for a, b in ((5.8, 9.2), (13.2, 17.6), (22.2, 26.2)): tube([(a+(b-a)*t/12, 1.7, 5.6-1.2*4*(t/12)*(1-t/12)) for t in range(13)], .03, JUTE)

def mid():
    W = 33; q = random.Random(7); box(-1, 34, -2, 9, -.4, -.05, ROCKN, 0); cave(W, 1.6, 0, 2, 22, 1.1, ROCKM, ROCKN); cave(W, 2.4, 18.4, 5, 24, 1.9, ROCKM, ROCKN, True)
    for x, w, k in ((3, 1.9, 1), (12.5, 2.3, 2), (24.5, 2.6, 3)): around(W, x, 6, lambda X: ([rock(X+R.uniform(-.7, .7)*w, 5+R.uniform(-.4, 1), z*.7-.8, w*R.uniform(.4, .85)*(1+.02*abs(z-13)), ROCKM if z % 2 else ROCKN, k*40+z, 1.1, .95) for z in range(28)], [rock(X+(c := R.uniform(-.7, .7)*w)*0+c+R.uniform(-.3, .3), 3.6, R.uniform(1, 15), R.uniform(.08, .2), SEAM, z+90, .9, 1.) for z in range(46)]), k)
    for x, z, s, m, k in ((6.4, 0, 3.2, CYAN, 1), (9, 0, 2.1, BLUEC, 2), (17.5, 0, 3.6, BLUEC, 3), (21, 0, 2.4, AMBER, 4), (29.5, 0, 3.4, CYAN, 5), (13.4, 6.4, 1.8, CYAN, 6), (25.4, 8.5, 2., BLUEC, 7), (3.4, 9.6, 1.8, AMBER, 8)): around(W, x, 4, lambda X: gems(X, 2.8, z, s, m, k, 60), k)
    for x, w, h in ((7.2, 3.4, 4.6), (18.4, 3.6, 5.2), (28.0, 3.2, 4.4)):  # scaffolds, two storeys
        frame(x, w, 3.2, h, int(x)); [box(g-.16, g+.16, 3.05, 3.35, h+.5, h+3.6, BEAM, .04) for g in (x, x+w)]; box(x-.6, x+w+.6, 3, 3.4, h+3.6, h+3.95, BEAMX, .04); tube([(x, 3, h+.6), (x+w, 3, h+3.5)], .09, BEAM); lathe([(.5, 0), (.56, .03), (.5, .06), (.5, .14), (.56, .17), (.5, .2)], BEAM, (x+w/2, 3, h+3.2), 16).rotation_euler = (math.radians(90), 0, 0); tube([(x+w/2+.5, 2.9, h+3.2), (x+w/2+.5, 2.9, 1.8)], .025, JUTE); basket((x+w/2+.5, 2.9, 1.2), .4, 1)

def far():
    q = random.Random(3)
    for r in range(4):
        y = 6+r*7
        for i in range(26): x = -2+(i+q.random())*84/26; s = q.uniform(1.8, 3.8); h = q.uniform(.5, 1.)*(3+r*3.5); rock(x, y, h*.3-3, s, ROCKM if i % 2 else ROCKN, r*40+i, h/s*.6, 1.); rock(x+1, y, 41-r*3.5-q.uniform(0, 4), s*1.3, ROCKN, r*40+i+500, 1.2, 1.)
        for i in range(7): gems(q.uniform(0, 80), y-2.4, q.uniform(-1, 1.5)+r*2.2, q.uniform(2.6, 5), (CYAN, BLUEC, CYAN, AMBER)[(i+r) % 4], r*10+i, 190)
        for x in (q.uniform(2, 26), q.uniform(30, 52), q.uniform(56, 78)): [rock(x+q.uniform(-1, 1), y+2, z*3-3, 2.6+.13*abs(z-6)**1.5*.6, ROCKM if z % 2 else ROCKN, r*99+z, .9, 1.) for z in range(15)]
    for x, z in ((33, 16), (55, 21), (12, 22)): crystal(x, 24, z, 5, CYAN, int(x), 7, .8); lamp((x, 20, z+2), 1100, (.3, .9, 1), .5)
    box(-2, 82, 34, 35, -4, 44, ROCKN, 0); box(-2, 82, 0, 34, -4.4, -3, ROCKN, 0)

if __name__ == '__main__': run(globals(), ((-35, 48, 1.15, (.74, .84, 1.)), ((.28, .46, .74), .55)), STYLE)
