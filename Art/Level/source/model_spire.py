"""The spire above the clouds, under the eclipse: moonlit stone, silk flags, and towers that rise out of a sea of clouds."""
from model_parts import *

MOONS = mat('moons', (178, 184, 222), (108, 108, 164), 3, bump=.5); MOONT = mat('moont', (150, 154, 202), (88, 88, 148), 3, bump=.5); WHITE = mat('white', (228, 232, 250), (164, 166, 212), 4, bump=.3); SILVER = mat('silver', (232, 238, 255), (140, 146, 196), 5, rough=.3, metal=.5, bump=.1); GOLD = mat('gold', (255, 210, 110), (206, 140, 60), 5, rough=.25, metal=.7, bump=.1)
PUFF = mat('puff', (236, 230, 252), (196, 186, 236), .8, rough=1, bump=0); PUFF2 = mat('puff2', (206, 198, 240), (168, 156, 220), .8, rough=1, bump=0); TEAL = mat('teal', (56, 176, 190), (30, 112, 150), 3, rough=.5, bump=.1); SAFF = mat('saff', (255, 176, 66), (224, 118, 44), 3, rough=.5, bump=.1); GLOW = mat('glow', (170, 226, 255), (120, 180, 246), 3, glow=.5)
STYLE = dict(body='stone', stone=MOONS, stone2=MOONT, trim=WHITE, edge='petals', bead=GOLD, stud=TEAL, ledge='corbels', spikes='iron', metal=SILVER, ring=GOLD, crusher='block', raft='slab', crumble='slab', gem=GLOW)
RANGES_HERE = {'mid': (0, 33, -.5, 14)}

def bank(x, y, z, w, h, m, seed, n=60):
    """A heap of cloud"""
    r = random.Random(seed)
    for i in range(n): u = max(-2.2, min(2.2, r.gauss(0, 1))); k = math.exp(-u*u*.55); ball(r.uniform(.25, .6)*h*(.5+k*.5), m, (x+u*w*.5, y+r.uniform(-.5, .5), z+r.random()**1.4*h*k), .82, 9)

def flag(x, y, z, l, h, m, m2, seed):
    """A long silk flag in the wind"""
    f = lambda t: .22*math.sin(t*7+seed)*t+.1*math.sin(t*13+seed); sheet(lambda u, v: (x+l*u, y-.3*math.sin(u*8+seed)*u, z-h*(.08+(v)*(1-.72*u))-.5*u*u+f(u)), 34, 6, m, .015); sheet(lambda u, v: (x+l*u, y-.02-.3*math.sin(u*8+seed)*u, z-h*(.08+(.42+.16*v)*(1-.72*u))-.5*u*u+f(u)), 34, 2, m2, .02)

def lamp_tower(x, y, h, seed, broken=False):
    """A free-standing pillar with rings of small lamps"""
    box(x-.95, x+.95, y-.9, y+.9, 0, .3, MOONT, .04); box(x-.75, x+.75, y-.7, y+.7, .3, .62, MOONS, .04); box(x-.55, x+.55, y-.52, y+.52, .62, 1.9, MOONS, .04); box(x-.34, x+.34, y-.56, y-.5, .8, 1.7, WHITE, .02)
    for k in range(8): a = k*math.pi/4; ball(.1, GOLD, (x+.19*math.cos(a), y-.57, 1.25+.19*math.sin(a)), n=6)
    z = 1.9; lathe([(.62, 0), (.68, .08), (.5, .16)], WHITE, (x, y, z), 16); z += .16; i = 0
    while z < h-1.2:
        r = .42-.012*i; lathe([(r, 0), (r*.92, .55), (r*1.35, .66), (r*1.42, .74), (r*.95, .82)], MOONS if i % 2 else MOONT, (x, y, z), 16)
        if i % 2: [lathe([(.05, 0), (.07, .05), (.025, .16)], FLAME, (x+r*1.35*math.cos(a), y+r*1.35*math.sin(a), z+.74), 6) for a in np.linspace(0, 2*math.pi, 9)[:-1]]
        z += .82; i += 1
    if broken: rock(x, y, z-.15, .36, MOONT, seed, .8, 1.); return
    lathe([(.4, 0), (.8, .3), (.86, .42), (.5, .5)], WHITE, (x, y, z), 16); box(x-.5, x+.5, y-.45, y+.45, z+.5, z+.62, MOONS, .03); [box(x+a-.07, x+a+.07, y+b-.07, y+b+.07, z+.62, z+1.2, MOONS, .02) for a in (-.36, .36) for b in (-.3, .3)]; lathe([(.7, 0), (.72, .08), (.52, .2)], WHITE, (x, y, z+1.2), 8, False); lathe([(.36, 0), (.42, .06), (.36, .22), (.2, .36)], MOONS, (x, y, z+1.4), 8, False); lathe([(.12, 0), (.04, .06), (.1, .16), (.01, .42)], GOLD, (x, y, z+1.74), 12); ball(.17, FLAME, (x, y, z+.85)); lamp((x, y-.6, z+.9), 60, (1, .7, .36), .2)

def rail(x0, x1, y):
    n = max(1, round((x1-x0)/.62)); box(x0, x1, y-.16, y+.16, 0, .2, MOONT, .03); box(x0, x1, y-.18, y+.18, .92, 1.1, WHITE, .03)
    for i in range(n): c = x0+(i+.5)*(x1-x0)/n; box(c-.22, c+.22, y-.06, y+.06, .2, .92, MOONS, .02); ball(.13, WHITE, (c, y-.07, .56), 1., 8); [ball(.05, GOLD, (c+.19*math.cos(a), y-.08, .56+.19*math.sin(a)), n=5) for a in np.linspace(0, 5.5, 8)]
    for i in range(n+1): c = x0+i*(x1-x0)/n; lathe([(.1, 0), (.12, .06), (.06, .12), (.1, .22), (.02, .4)], WHITE, (c, y, 1.1), 8)

def near():
    W = 33; q = random.Random(3)
    for x, h, b, s in ((3.4, 9.6, False, 1), (11.6, 6.0, True, 2), (19.8, 9.9, False, 3), (27.6, 7.2, True, 4)): around(W, x, 5, lambda X: lamp_tower(X, 1.9, h, s, b), s)
    around(W, 3.4, 6, lambda X: flag(X+.4, 1.7, 7.4, 4.6, 1.1, SAFF, WHITE, 1), 5); around(W, 19.8, 6, lambda X: flag(X+.4, 1.7, 7.7, 4.8, 1.1, TEAL, GOLD, 4), 6); around(W, 27.6, 5, lambda X: flag(X+.4, 1.7, 5.2, 3.4, .8, SAFF, GOLD, 2), 7)
    rail(4.6, 10.4, 2.6); rail(12.8, 15.4, 2.6); rail(21., 26.4, 2.6); rail(28.8, 32.2, 2.6)
    for x in (16.2, 17.3): rock(x, 1.8, 0, .4, MOONS, int(x)); lathe([(.32, 0), (.33, .8), (.28, .9)], MOONT, (17.6, 1.2, .3), 10, False).rotation_euler = (math.radians(82), 0, .9)
    y = -.4
    for r in range(5):
        x = -1.-.4*(r % 2)
        while x < 34: w = R.choice((.8, 1.2, 1.0)); box(x+.012, x+w-.012, y+.012, y+.66, -.35, -.02+R.uniform(-.015, .01), MOONS if R.random() < .5 else WHITE if R.random() < .4 else MOONT, .03); x += w
        y += .68
    for i in range(11): x = (i+.5)*W/11; s = q.randrange(99); around(W, x, 4, lambda X: bank(X, 4.6, -.7, 3.2, 1.5+q.random()*.0, PUFF if i % 2 else PUFF2, s, 50), s)
    for x in (8.2, 24.6): lathe([(.3, 0), (.34, .08), (.12, .2), (.1, .5), (.34, .7), (.4, .8), (.1, .78)], GOLD, (x, 1.1, 0), 16); lathe([(.12, 0), (.16, .1), (.03, .42)], FLAME, (x, 1.1, .8), 8); lamp((x, .5, 1.3), 40, (1, .66, .3), .15)

def vimana(x, y, z, s, m, m2):
    """The stepped top of a shrine tower"""
    for t in range(6):
        w = s*(1-.13*t); h = s*.42; box(x-w, x+w, y-w*.7, y+w*.7, z, z+h*.8, m if t % 2 else m2, .02); box(x-w*1.07, x+w*1.07, y-w*.76, y+w*.7, z+h*.72, z+h*.86, WHITE, .02); n = 7-t
        for i in range(n): c = x-w+(i+.5)*2*w/n; r = w/n*.8; box(c-r*.5, c+r*.5, y-w*.7-.05, y-w*.7, z+.04, z+h*.6, DARK if i % 2 else m2, 0); lathe([(r, 0), (r*1.1, r*.25), (r*.7, r*.4), (r*1., r*.7), (r*.6, r*1.2), (.02, r*1.9)], m, (c, y-w*.68, z+h*.86), 8)
        z += h
    lathe([(s*.22, 0), (s*.2, s*.16)], m2, (x, y, z), 8, False); lathe([(s*.34, s*.14), (s*.4, s*.18), (s*.37, s*.3), (s*.26, s*.42), (s*.12, s*.5)], m, (x, y, z), 8, False); [ball(s*.09, WHITE, (x+s*.35*math.cos(a), y+s*.35*math.sin(a), z+s*.24), 1.2, 6) for a in np.linspace(0, 2*math.pi, 9)[:-1]]; lathe([(s*.1, 0), (s*.03, s*.05), (s*.07, s*.12), (.01, s*.3)], GOLD, (x, y, z+s*.48), 12)

def mid():
    W = 33; q = random.Random(5)
    for x, y, z, s, k in ((4.5, 4, 1.2, 2., 1), (13.8, 6, 3.0, 2.5, 2), (23.2, 4.4, .8, 1.8, 3), (29.6, 7, 3.6, 2.2, 4)): around(W, x, 4, lambda X: (box(X-s*1.1, X+s*1.1, y-s*.8, y+s*.7, -1, z, MOONT, .03), [box(X+a*s*.3-.12*s, X+a*s*.3+.12*s, y-s*.86, y-s*.8, z-1.6, z-.1, MOONS, .02) for a in range(-3, 4)], vimana(X, y, z, s, MOONS, MOONT), flag(X, y, z+s*3.35, s*1.5, .5, SAFF if k % 2 else TEAL, WHITE, k)), k)
    for a, b, z in ((6.6, 11.4, 2.6), (25.1, 27.6, 2.2)):                  # bridges between them
        box(a, b, 5, 6, z, z+.3, WHITE, .03); [box(c-.12, c+.12, 5, 5.6, -1, z, MOONT, .02) for c in np.arange(a+.6, b, 1.3)]; [box(c-.05, c+.05, 4.95, 5.05, z+.3, z+.7, MOONS, .01) for c in np.arange(a+.1, b, .3)]; box(a, b, 4.92, 5.1, z+.7, z+.8, WHITE, .01)
    for r in range(4):
        for i in range(12): x = (i+q.random())*W/12; s = q.randrange(999); around(W, x, 6, lambda X: bank(X, 7.5-r*2.4, -.6+.55*(3-r), 4.6, 2.3-.25*r, PUFF if (i+r) % 2 else PUFF2, s, 46), s)

def far():
    q = random.Random(2); t = mat('tower', (176, 172, 222), (118, 112, 174), 3); gopuram(20, 20, 11, 11, t); gopuram(48, 26, 8, 9, t); gopuram(68, 17, 9, 9, t); gopuram(36, 32, 6, 8, t); gopuram(4, 30, 6, 7, t)
    for r in range(7):
        for i in range(13): bank(-2+(i+q.random())*84/13, 2+r*5, -3.6+r*1.35, 8.5, 3.4, PUFF if (i+r) % 2 else PUFF2, r*20+i, 60)
    for x, z, w in ((10, 24, 9), (57, 27, 11), (34, 21, 7), (76, 22, 8)): bank(x, 36, z, w, 1.6, PUFF2, int(x), 70)

if __name__ == '__main__': run(globals(), ((36, 46, 2.9, (.86, .90, 1.)), ((.42, .42, .80), .75)), STYLE)
