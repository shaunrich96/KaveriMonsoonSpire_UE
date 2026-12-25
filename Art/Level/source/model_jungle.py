"""The banyan jungle in the rain: old banyans with hanging roots, ferns and taro, a ruined lamp pillar, and hills with waterfalls behind."""
from model_parts import *

BARK = mat('bark', (128, 98, 70), (62, 48, 42), 5, grain=(2.4, 2.4, .3), bump=1.2); ROOT = mat('root', (150, 118, 82), (78, 60, 48), 6, grain=(2, 2, .3), bump=.9); MOSS = mat('moss', (112, 152, 58), (54, 92, 46), 7, rough=1, bump=1)
LEAF1 = mat('leaf1', (104, 168, 66), (44, 108, 56), 3); LEAF2 = mat('leaf2', (62, 134, 70), (26, 78, 58), 3); LEAF3 = mat('leaf3', (168, 196, 74), (86, 146, 60), 3); FERN = mat('fern', (92, 172, 78), (40, 110, 62), 4); TARO = mat('taro', (72, 156, 92), (34, 96, 70), 2.5, rough=.35)
ROCK = mat('rock', (134, 138, 124), (72, 84, 74), 3, bump=.8); SOIL = mat('soil', (122, 88, 60), (70, 48, 40), 7, bump=.8); SOIL2 = mat('soil2', (96, 68, 50), (54, 38, 36), 7, bump=.8); FLOWER = mat('flower', (250, 236, 214), (244, 190, 120), 8); FALLS = mat('falls', (206, 240, 236), (140, 206, 210), 5, rough=.3, glow=.25)
THORN = mat('thorn', (196, 172, 128), (104, 78, 58), 6, grain=(2, 2, .4), bump=.8)
STYLE = dict(body='earth', stone=SOIL, stone2=SOIL2, pebble=ROCK, trim=ROCK, edge='grass', leaf=LEAF1, leaf2=LEAF3, ledge='root', wood=BARK, wood2=ROOT, spikes='thorn', metal=THORN, raft='logs', crumble='planks', weak=ROOT, ring=BRASS)

RANGES_HERE = {'mid': (0, 33, -.5, 19)}

def banyan(x, y, r, seed, top=9.4):
    """The trunk is many roots grown together; more hang from the branches"""
    q = random.Random(seed); limb([(x+.15*math.sin(t*3+seed), y, t*top) for t in np.linspace(0, 1, 22)], r*.86, r*.62, BARK, 40, .03, seed, .3)
    for i in range(13): a = -math.pi*(i+.5)/13; c, s = math.cos(a)*r*.8, math.sin(a)*r*.7; w = q.uniform(.13, .3)*r; limb([(x+c*(1+.25*(1-t)**6)+.15*math.sin(t*3+seed)+.12*r*math.sin(t*7+i*1.7), y+s*(1+.2*(1-t)**6), t*top) for t in np.linspace(0, 1, 26)], w*1.2, w*.8, BARK if i % 3 else ROOT, 9, .07, i)
    for i in range(15):
        a = q.uniform(-2.9, -.2); w = r*q.uniform(.12, .26); o = r*q.uniform(1.25, 2.1); c, s = math.cos(a), math.sin(a)*.8; h = q.uniform(1.2, 9)
        limb([(x+c*o, y+s*o, -.1), (x+c*r*1.15, y+s*r*1.12, .45+q.random()*.5), (x+c*r*.98, y+s*r*.98, 1.6+q.random()), (x+c*r*.92+q.uniform(-.2, .2), y+s*r*.95, 2+h*.6), (x+c*r*.7, y+s*r*.8, 2.4+h)], w, w*.5, ROOT if i % 3 else BARK, 9, .08, i)
    for g in (-1, 1):
        z = q.uniform(6.2, 7.2); P = [(x+g*r*.5, y, z-.7), (x+g*(r+1.), y-.2, z+.35), (x+g*(r+2.6), y-.3, z+.8), (x+g*(r+4.3), y-.2, z+1.6)]; limb(P, r*.42, .14, BARK, 12, .06, seed)
        for i in range(8): u = q.uniform(.9, 4.1); l = q.uniform(1.4, 7.4) if i % 3 else 9; b = z+.3+u*.28; X = x+g*(r+u); limb([(X+.09*math.sin(t*5+i), y-.25+.02*i, max(-.1, b-l*t)) for t in np.linspace(0, 1, 12)], .05 if i % 3 else .1, .02 if i % 3 else .13, ROOT, 7, .1, i)
    for i in range(3): foliage([(x+q.uniform(-1, 1)*r, y-r*1.02, q.uniform(.4, 5), q.uniform(.12, .3), 34) for _ in range(3)], LEAF2, .16, seed+i, .8)
    foliage([(x+q.uniform(-1.6, 1.6)*r, y-r*1.1+q.uniform(-.4, 0), q.uniform(.0, .5), .22, 40) for _ in range(5)], MOSS, .08, seed)

def canopy(W, y, z, seed, m, m2, n=26, thick=1.1):
    q = random.Random(seed)
    for i in range(n):
        x = (i+q.random())*W/n; b = z+q.uniform(-.7, .6); rr = q.uniform(.7, thick); s = q.randrange(999); mm = m if q.random() < .6 else m2
        around(W, x, 2.2, lambda X: (ball(rr*.8, mat('shade', (24, 58, 42), (14, 38, 32), 4), (X, y+.3, b+.5), .8, 8), foliage([(X, y, b, rr, 210), (X+rr, y+.2, b+.4, rr*.8, 130), (X-rr*.6, y+.1, b+.9, rr, 130)], mm, .24, s)), s)

def lamp_pillar(x, y):
    """A stone lamp pillar, half fallen and grown over"""
    m = mat('oldstone', (156, 152, 128), (86, 98, 80), 4, bump=.8); box(x-.8, x+.8, y-.6, y+.8, 0, .35, m, .05); box(x-.6, x+.6, y-.45, y+.6, .35, .65, m, .05); z = .65
    for i in range(6): lathe([(.34-.02*i, 0), (.26-.02*i, .12), (.24-.02*i, .5), (.5-.03*i, .6), (.54-.03*i, .68), (.3, .72)], m, (x+.02*i, y, z), 14); z += .7
    foliage([(x+R.uniform(-.4, .4), y-.35, R.uniform(.3, z), .16, 22) for _ in range(16)], LEAF2, .13, 4, .9); foliage([(x+R.uniform(-.8, .8), y-.55, R.uniform(.2, .7), .16, 40) for _ in range(6)], MOSS, .07, 5); rock(x+1.4, y, 0, .4, m, 5); lathe([(.3, 0), (.24, .5), (.5, .62), (.5, .7)], m, (x+1.0, y-.9, .3), 14).rotation_euler = (0, math.radians(82), .3)

def near():
    W = 33; banyans = [(5.5, 2.4, 1.35, 3), (21.6, 2.8, 1.6, 8)]
    for x, y, r, s in banyans: around(W, x, 7.5, lambda X: banyan(X, y, r, s), s)
    around(W, 13.4, 3, lambda X: lamp_pillar(X, 1.6), 5); q = random.Random(4)
    for i in range(34):                                                    # what grows on the forest floor
        x = (i+q.uniform(.1, .9))*W/34; y = q.uniform(.2, 3.2); k = q.random(); s = q.randrange(999); c = q.uniform(.8, 1.2)
        if k < .34: g = lambda X: fern(X, y, 0, 1.05*c, FERN, s, 11)
        elif k < .56: g = lambda X: bigleaf(X, y, 0, .95*c, TARO, s)
        elif k < .72: g = lambda X: (rock(X, y, -.1, .42*c, ROCK, s), foliage([(X+R.uniform(-.3, .3)*c, y-.1, .42*c, .2, 40) for _ in range(3)], MOSS, .07, s))
        elif k < .9: g = lambda X: bush(X, y+.5, 0, .75*c, LEAF1 if s % 2 else LEAF2, s)
        else: g = lambda X: (blades(X, y, 0, 26, 1.1*c, LEAF3, .3, s, .04), [ball(.055, FLOWER, (X+R.uniform(-.4, .4), y-.2, R.uniform(.5, 1.)), n=5) for _ in range(6)])
        around(W, x, 1.8, g, s)
    for i in range(70): x = q.uniform(0, W); y = q.uniform(-.3, 3.4); s = q.randrange(999); around(W, x, .5, lambda X: blades(X, y, -.02, 12, q.uniform(.2, .45), LEAF1 if s % 3 else LEAF3, .25, s, .03), s)
    box(-1, 34, -.4, 5, -.3, 0, MOSS, 0); canopy(W, 1.2, 8.9, 3, LEAF1, LEAF2, 26, .85)
    for i in range(13): x = q.uniform(0, W); l = q.uniform(1.2, 4.4); s = q.randrange(99); around(W, x, 1, lambda X: vine(X, .6, 9., l, LEAF1 if s % 2 else LEAF3, s, .15), s)

def areca(x, y, h, s):
    q = random.Random(s); limb([(x+.1*math.sin(t*3+s), y, h*t) for t in np.linspace(0, 1, 9)], .11, .08, ROOT, 8); X = x+.1*math.sin(3+s)
    for i in range(9):
        a = i*2.4; l = q.uniform(1.3, 1.9); up = q.uniform(.5, 1.4)
        def f(u, v): r = l*u; w = .32*math.sin(math.pi*min(1, u*.9+.08))**.7*(v-.5)*2*(1-.5*(int(u*16) % 2)); return (X+math.cos(a)*r-math.sin(a)*w, y+math.sin(a)*r*.6+math.cos(a)*w*.6, h+up*u*1.4-1.6*u*u-abs(v-.5)*.3)
        sheet(f, 16, 4, LEAF1, .01, False)

def mid():
    W = 33; q = random.Random(9); box(-1, 34, -.5, 8, -.3, 0, LEAF2, 0)
    for i in range(13):
        x = (i+q.uniform(.2, .8))*W/13; y = q.uniform(1, 5); s = q.randrange(999); r = q.uniform(.22, .55)
        if i % 3 == 1: around(W, x, 2.2, lambda X: areca(X, y-1, q.uniform(6, 9), s), s)
        else: around(W, x, 3, lambda X: (limb([(X+.3*math.sin(t*2.5+s), y, 17*t) for t in np.linspace(0, 1, 18)], r, r*.7, BARK, 16, .05, s, .8), foliage([(X+R.uniform(-.5, .5)*r, y-r, R.uniform(.5, 15), .25, 40) for _ in range(8)], LEAF2, .2, s, .9)), s)
    for i in range(24): x = (i+q.random())*W/24; s = q.randrange(999); y = q.uniform(-.2, 3); around(W, x, 2, lambda X: bush(X, y, 0, 1.1, (LEAF1, LEAF2, LEAF3)[s % 3] if s % 5 else FERN, s, .26), s)
    canopy(W, 1.5, 16.4, 7, LEAF2, LEAF1, 22, 1.5)

def far():
    q = random.Random(2); m = [mat('hill%d' % i, c, tuple(int(v*.66) for v in c), .7, rough=1, bump=.3) for i, c in enumerate(((70, 132, 72), (86, 148, 92), (112, 168, 116)))]
    for i, (x, y, r, h) in enumerate(((8, 26, 13, 22), (32, 30, 16, 27), (60, 27, 14, 20), (78, 31, 13, 25), (46, 20, 11, 13), (20, 19, 10, 12), (70, 18, 11, 11))): rock(x, y, -h*.55, r, ROCK if i < 4 else m[1], i+2, h/r*.9, 1.0)
    for x, z in ((25.5, 17.), (57.5, 13.)): fall(x, 14.5 if x < 30 else 13., z, 3, 1.3, FALLS, None, int(x))
    for r in range(6):                                                     # the crowns of the forest, row behind row
        for i in range(30): x = -2+(i+q.random())*84/30; y = 1+r*3.; h = 1.8+r*1.55+q.uniform(-.8, 1.7); s = q.uniform(1.2, 2.1); mm = m[min(2, r//2)]; ball(s*.85, mm, (x, y+.4, h-.3), .85, 9); foliage([(x, y, h, s, 230)], mm, .5, r*50+i, .2); box(x-.12, x+.12, y+.3, y+.5, -4, h, BARK, 0)
    box(-2, 82, 0, 1, -4.2, -.2, m[0], 0)

if __name__ == '__main__': run(globals(), ((-35, 52, 3.0, (.92, 1., .82)), ((.50, .78, .72), .75)), STYLE)
