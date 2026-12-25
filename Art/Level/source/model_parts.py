"""Things that stand in more than one place: houses, trees, lamps, market goods, and the blocks and traps of every place."""
import os, sys
from model_kit import *
import model_kit as kit
from mathutils import noise
R = random.Random(11); kit.reset()

TEAK = mat('teak', (150, 88, 48), (92, 48, 26), 5, grain=(1, 1, .12)); DTEAK = mat('dteak', (104, 58, 36), (58, 30, 22), 5, grain=(.12, 1, 1)); PLASTER = mat('plaster', (206, 142, 92), (150, 88, 66), 2.2); BLUEP = mat('bluep', (86, 142, 150), (50, 88, 104), 2.2)
STONE = mat('stone', (150, 122, 108), (92, 70, 70), 5, brick=(.62, .26)); GRAN = mat('gran', (176, 150, 126), (116, 92, 84), 7); TILE = mat('tile', (168, 84, 60), (92, 44, 42), 3); BRASS = mat('brass', (240, 176, 64), (170, 100, 34), 5, rough=.28, metal=.85, bump=.1); CLAY = mat('clay', (188, 92, 56), (128, 56, 38), 5)
JUTE = mat('jute', (184, 146, 92), (128, 94, 58), 14, rough=1); LEAF = mat('leaf', (92, 150, 62), (40, 92, 50), 5); GOLDF = mat('goldf', (255, 178, 30), (232, 120, 16), 20); ORANGE = mat('orangef', (246, 104, 24), (200, 60, 20), 20); FLAME = mat('flame', (255, 190, 90), (255, 150, 50), 3, glow=1.7); DARK = mat('dark', (60, 34, 32), (34, 18, 22), 4); WICKER = mat('wicker', (196, 142, 78), (124, 78, 42), 4, grain=(1, 1, 7)); CREAM = mat('cream', (238, 214, 170), (200, 160, 120), 4)
FLAME_DIM = mat('flamedim', (255, 170, 80), (226, 120, 50), 1.5, glow=3.6); GRAN2 = mat('gran2', (150, 122, 112), (104, 80, 80), 7)
SPICE = [('chilli', (214, 48, 30), (150, 24, 22)), ('turmeric', (246, 176, 26), (206, 122, 18)), ('coriander', (150, 150, 74), (98, 98, 48)), ('cinnamon', (164, 92, 50), (104, 52, 32)), ('cardamom', (142, 178, 88), (88, 124, 58)), ('pepper', (74, 62, 62), (38, 32, 36)), ('saffron', (232, 96, 26), (180, 56, 18))]
CLOTHS = [((196, 44, 50), (244, 220, 176)), ((232, 150, 36), (164, 34, 60)), ((30, 128, 130), (244, 220, 176)), ((120, 44, 128), (240, 180, 60)), ((40, 86, 150), (240, 200, 90))]
spice = lambda k: mat(*SPICE[k % 7], 26, bump=.9)
def cloth(c): return mat('cloth%d%d%d' % c, c, tuple(int(v*.72) for v in c), 3, bump=.1)

def heap(at, r, m, h=None): h = h or r*1.1; lathe([(r, 0), (r*.86, h*.2), (r*.5, h*.62), (r*.2, h*.92), (.01, h)], m, at, 16, wob=.03)
def sack(at, r=.27, k=0):
    x, y, z = at; lathe([(r*.86, 0), (r*1.06, r*.4), (r*1.08, r*.95), (r*.96, r*1.45), (r*1.1, r*1.62), (r*1.12, r*1.75), (r*.98, r*1.72), (r*.9, r*1.5)], JUTE, at, 16, wob=.025); heap((x, y, z+r*1.5), r*.93, spice(k), r*.95)
def basket(at, r=.25, k=0): x, y, z = at; lathe([(r*.7, 0), (r, r*.75), (r*1.08, r*.8), (r*.95, r*.72)], WICKER, at, 16); heap((x, y, z+r*.66), r*.92, spice(k), r*.75)
def pot(at, r=.2, m=None): lathe([(r*.5, 0), (r*.95, r*.5), (r, r*.95), (r*.75, r*1.4), (r*.42, r*1.65), (r*.42, r*1.85), (r*.62, r*2.02), (r*.5, r*2.05), (r*.3, r*1.8)], m or BRASS, at, 16)
def post(x, y, z0, z1, r=.085, m=None):
    m = m or TEAK; box(x-r*1.5, x+r*1.5, y-r*1.5, y+r*1.5, z0, z0+.34, m); h = z1-z0
    lathe([(r*1.3, .34), (r*1.4, .42), (r*.8, .5), (r*1.15, .6), (r, .75), (r*.85, h-.75), (r*1.3, h-.66), (r*.8, h-.6), (r*1.5, h-.46), (r*1.1, h-.4), (r*1.6, h-.3)], m, (x, y, z0), 12); box(x-r*3, x+r*3, y-r*1.4, y+r*1.4, z1-.3, z1-.16, m); box(x-r*4.6, x+r*4.6, y-r*1.4, y+r*1.4, z1-.16, z1, m)
def oil_lamp(at, drop, lit=26):
    x, y, z = at; tube([(x, y, z+drop), (x, y, z+.16)], .012, BRASS); lathe([(.02, -.09), (.05, -.05), (.17, .03), (.2, .07), (.12, .06), (.03, .08), (.025, .17)], BRASS, at, 14)
    for a in (-1, 1): lathe([(.03, 0), (.036, .035), (.008, .12)], FLAME, (x+a*.16, y, z+.07), 8)
    if lit: lamp((x, y-.12, z+.2), lit)
def garland(x0, x1, y, z, sag, n=None):
    L = abs(x1-x0); n = n or int(L/.085)
    for i in range(n+1): t = i/n; ball(.052, ORANGE if i//3 % 2 else GOLDF, (x0+(x1-x0)*t, y, z-sag*4*t*(1-t)), n=5)
def strings(x, y, z, l):
    for i in range(int(l/.085)): ball(.05, ORANGE if i//4 % 2 else GOLDF, (x, y, z-i*.085), n=5)
def roof(x0, x1, y0, y1, z0, z1, m=None):
    """Rows of round clay tiles from the eaves (y0, z0) up to (y1, z1)"""
    m = m or TILE; n = max(3, round((x1-x0)/.17)); rows = max(2, round(math.hypot(y1-y0, z1-z0)/.3)); w = (x1-x0)/n; v, f = [], []; S = 6
    for r in range(rows):
        a, b = r/rows, min(1.02, (r+1.25)/rows)
        for i in range(n):
            j = R.uniform(-.012, .012); c = x0+(i+.5)*w; k0 = len(v)
            for t, lift, rad in ((a, .05, .56), (b, .0, .5)):
                for q in range(S+1): an = math.pi*q/S; v.append((c-math.cos(an)*w*rad+j, y0+(y1-y0)*t, z0+(z1-z0)*t+lift+math.sin(an)*w*.62))
            f += [(k0+q, k0+q+1, k0+S+2+q, k0+S+1+q) for q in range(S)]+[tuple(k0+q for q in range(S+1))]
    obj(v, f, m); box(x0-.03, x1+.03, y0+.03, y0+.1, z0-.12, z0+.02, DTEAK)
def ridge(x0, x1, y, z):
    n = round((x1-x0)/.32); w = (x1-x0)/n
    for i in range(n): o = lathe([(.12, 0), (.135, .02), (.12, w+.03), (.11, w+.03)], TILE, (x0+i*w, y, z+.02), 10); o.rotation_euler = (0, math.radians(90), 0)
    for x in (x0+.05, x1-.05): lathe([(.13, 0), (.15, .1), (.07, .2), (.11, .3), (.02, .48)], CLAY, (x, y, z+.06), 10)
def awning(x0, x1, y0, y1, z0, z1, cols):
    A, B = map(cloth, cols); n = max(4, round((x1-x0)/.42)); w = (x1-x0)/n
    for i in range(n):
        def f(u, v, i=i):
            x = x0+(i+u)*w; t = min(1, v/.8); s = max(0, (v-.8)/.2); wave = .035*math.sin((i+u)*2*math.pi*.5+1)*(1-t*.4); y = y1+(y0-y1)*t; z = z1+(z0-z1)*t-.14*math.sin(math.pi*t)+wave*t
            return (x, y-.02*s+wave*s, z-s*(.17+.1*math.sin(math.pi*u)))
        sheet(f, 6, 14, B if i % 2 else A, .018)
    tube([(x0-.05, y0, z0-.02), (x1+.05, y0, z0-.02)], .03, TEAK)
def window(x, y, z, w=.62, h=.85, lit=True):
    box(x-w/2-.08, x+w/2+.08, y-.07, y+.1, z-.08, z, TEAK); box(x-w/2-.1, x+w/2+.1, y-.12, y+.1, z+h, z+h+.09, TEAK)
    for s in (-1, 1): box(x+s*(w/2+.04)-.04, x+s*(w/2+.04)+.04, y-.05, y+.1, z, z+h, TEAK)
    box(x-w/2, x+w/2, y+.04, y+.06, z, z+h, FLAME_DIM if lit else DARK)
    for i in range(1, 5): box(x-w/2+w*i/5-.014, x-w/2+w*i/5+.014, y-.02, y+.02, z, z+h, DTEAK, 0)
    for i in range(1, 4): box(x-w/2, x+w/2, y-.02, y+.02, z+h*i/4-.014, z+h*i/4+.014, DTEAK, 0)
def coconut_heap(x, y, z):
    for r, k in enumerate((4, 3, 2)):
        for i in range(k): ball(.14, LEAF if (r+i) % 3 else CLAY, (x+(i-(k-1)/2)*.26, y+r*.05, z+.13+r*.21))
def bolts(x, y, z, n, w=.42):
    for i in range(n):
        for r in range(3): c = CLOTHS[(i*2+r*3) % 5][(i+r) % 2]; o = lathe([(.075, 0), (.08, .01), (.08, w-.01), (.075, w)], cloth(c), (x+i*(w+.05), y, z+.08+r*.155), 10); o.rotation_euler = (0, math.radians(90), 0)
def banana(x, y, z):
    pot((x, y, z), .2, CLAY)
    for i in range(7):
        a = i*2.4; l = R.uniform(.8, 1.15); up = R.uniform(1.0, 1.7)
        def f(u, v): r = l*u*.75; wd = .17*math.sin(math.pi*min(1, u*.96+.04))**.6*(v-.5)*2; zz = z+.4+up*math.sin(u*2.0)*.8-abs(v-.5)*.1; return (x+math.cos(a)*r-math.sin(a)*wd, y+math.sin(a)*r*.5+math.cos(a)*wd, zz)
        sheet(f, 9, 4, LEAF, .01)

def street(x0, x1):
    """Paving that runs from the walkway to the shops"""
    y = -.35
    while y < 5:
        q = x0-.4; h = R.uniform(.36, .5)
        while q < x1+.4: w = R.uniform(.5, .95); box(q+.012, q+w-.012, y+.012, y+h-.012, -.2, -.02+R.uniform(-.012, .012), GRAN if R.random() < .6 else GRAN2, .02); q += w
        y += h

def palm(x, y, z, h, lean=.6):
    P = [(x+lean*(t/8)**2, y, z+h*t/8) for t in range(9)]; tube(P, .11, TEAK, 7); X, Y, Z = P[-1]
    for i in range(13):
        a = i*2.4; l = R.uniform(1.5, 2.1); up = R.uniform(-.1, .8)
        def f(u, v): r = l*u; w = .3*math.sin(math.pi*min(1, u*.95+.05))**.7*(v-.5)*2; w *= 1-.45*(int(u*14) % 2); return (X+math.cos(a)*r-math.sin(a)*w, Y+math.sin(a)*r*.6+math.cos(a)*w*.6, Z+up*u*1.5-1.5*u*u-abs(v-.5)*.35)
        sheet(f, 14, 4, LEAF, .01, False)
    for i in range(5): ball(.13, CLAY if i % 2 else LEAF, (X+R.uniform(-.2, .2), Y-.15, Z-.16-R.uniform(0, .12)))
def house(x, w, h, y=0., wall=None, floors=2, lit=3, deep=2.4):
    wall = wall or PLASTER; box(x, x+w, y, y+deep, 0, h, wall); box(x-.06, x+w+.06, y-.08, y+.1, 0, .45, STONE)
    for f in range(floors):
        z = .9+f*(h-.7)/floors; n = max(1, int(w/1.3))
        for i in range(n):
            if f == 0 and i == n//2: box(x+(i+.5)*w/n-.4, x+(i+.5)*w/n+.4, y-.06, y+.06, 0, 1.9, DTEAK); box(x+(i+.5)*w/n-.5, x+(i+.5)*w/n+.5, y-.14, y+.06, 1.9, 2.04, TEAK)
            else: window(x+(i+.5)*w/n, y-.02, z, lit=R.random()*4 < lit)
        if f: box(x-.05, x+w+.05, y-.1, y+.1, z-.42, z-.32, GRAN)
        if f and R.random() < .6: roof(x-.1, x+w+.1, y-.75, y+.02, z-.55, z-.1)
    e = R.uniform(.8, 1.2); roof(x-.3, x+w+.3, y-.6, y+deep*.5, h-.1, h+e); ridge(x-.3, x+w+.3, y+deep*.5, h+e)
def gopuram(x, y, w=7., tiers=8, m=None):
    """A gate tower: storeys that shrink towards the top, each with a row of little pavilions, and a barrel roof with finials. Carved with patterns only"""
    z = 0.; m = m or mat('tower', (222, 170, 128), (150, 98, 92), 3); d = mat('tower2', (150, 96, 88), (96, 58, 72), 4); box(x-w/2-.2, x+w/2+.2, y-1.7, y+1.7, 0, 1.2, STONE); hh = 2.6
    for t in range(tiers+1):
        k = 1-.62*(t/tiers)**.9; a, b, h = w/2*k, 1.5*k, hh if t == 0 else 1.5*k+.25; z0 = z+(1.2 if t == 0 else 0); box(x-a*.93, x+a*.93, y-b*.9, y+b, z0, z0+h, m, .02); n = 9
        for i in range(n):
            q = x+(i-(n-1)/2)*a*1.9/n; r = a*.72/n
            if i == n//2: box(q-r*1.5, q+r*1.5, y-b-.04, y-b*.85, z0, z0+h*.86, d, .01); box(q-r*2, q+r*2, y-b-.14, y-b*.85, z0+h*.86, z0+h*.96, m); continue
            box(q-r, q-r*.6, y-b-.06, y-b*.85, z0, z0+h*.7, m, .01); box(q+r*.6, q+r, y-b-.06, y-b*.85, z0, z0+h*.7, m, .01); box(q-r*.5, q+r*.5, y-b*.93, y-b*.85, z0+h*.08, z0+h*.62, d, 0)
        for j, (o, u) in enumerate(((.1, .72), (.2, .8), (.08, .9))): box(x-a-o*k, x+a+o*k, y-b-o*k, y+b, z0+h*u, z0+h*(u+.07), m, .02)
        for i in range(n+2):                                               # the little pavilions on the edge
            q = x+(i-(n+1)/2)*a*2/(n+2); lathe([(.9, 0), (1, .25), (.55, .3), (.95, .55), (.75, .95), (.2, 1.2), (.05, 1.6)], m, (q, y-b, z0+h*.97), 8); o = bpy.context.collection.objects[-1]; o.scale = (a*.8/(n+2),)*2+(a*.95/(n+2),)
        z = z0+h
    a, b = w/2*.4, .75; v = []; S = 12; sheet(lambda u, q: (x+(u-.5)*2*a*(1.08-.0*q), y-b*math.cos(math.pi*q)*1.15, z+math.sin(math.pi*q)**.7*1.25), 10, S, m, .05)
    for i in range(11): c = x+(i/10-.5)*2*a*1.06; sheet(lambda u, q: (c+(u-.5)*.07, y-b*math.cos(math.pi*q)*1.2, z+math.sin(math.pi*q)**.7*1.32), 1, S, d, .03)
    for i in range(7): lathe([(.05, 0), (.15, .12), (.15, .22), (.05, .32), (.09, .4), (.01, .68)], BRASS, (x+(i-3)*a*.3, y, z+1.24), 8)
def clouds():
    """Long banks of small puffs with flat undersides, lit from below by the low sun"""
    m = mat('cloud', (255, 206, 178), (244, 176, 160), .6, rough=1, bump=0); r = random.Random(4)
    for x, z, s in ((6, 27, 1.2), (24, 33, 1.7), (43, 26, 1.0), (57, 35, 1.5), (73, 29, 1.3), (39, 43, 1.0), (13, 42, 1.1), (66, 46, 1.2)):
        for i in range(170):
            u = max(-2.4, min(2.4, r.gauss(0, 1))); k = math.exp(-u*u*.6)*(.75+.25*math.sin(u*7+x)); ball(r.uniform(.22, .62)*s*(.5+k*.6), m, (x+u*4.4*s, 30+r.uniform(-1.2, 1.2), z+r.random()**1.5*2.5*s*k), .8, 8)

# --- growing things ---
def foliage(blobs, m, size=.2, seed=1, droop=.3):
    """Leaves on a cloud of balls: blobs are (x, y, z, radius, number of leaves). One mesh, so that a tree can have thousands"""
    r = random.Random(seed); v, f = [], []
    for x, y, z, rad, n in blobs:
        for _ in range(n):
            d = Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1)+.25)).normalized(); p = Vector((x, y, z))+Vector((d.x*rad*1.25, d.y*rad*.8, d.z*rad*.8))*r.uniform(.72, 1.05)
            tip = (d+Vector((r.uniform(-.5, .5), r.uniform(-.5, .5), r.uniform(-.2, .4)-droop))).normalized(); s = size*r.uniform(.7, 1.3); side = tip.cross(d if abs(tip.dot(d)) < .95 else Vector((0, 1, 0))).normalized()*s*.36; up = side.cross(tip).normalized()*s*.12
            k = len(v); v += [p, p+tip*s*.5+side+up, p+tip*s, p+tip*s*.5-side+up, p+tip*s*.5-up*.5]; f += [(k, k+1, k+4), (k+1, k+2, k+4), (k+2, k+3, k+4), (k+3, k, k+4)]
    me = bpy.data.meshes.new('leaves'); me.from_pydata([tuple(p) for p in v], [], f); o = bpy.data.objects.new('leaves', me); bpy.context.collection.objects.link(o); me.materials.append(m); o.pass_index = r.randrange(900); return o

def bush(x, y, z, s, m, seed=1, size=.17):
    r = random.Random(seed); blobs = [(x+r.uniform(-1, 1)*s, y+r.uniform(-.5, .5)*s, z+r.uniform(.15, .6)*s*(1.2-abs(i-2)*.2), s*r.uniform(.35, .55), int(70*s*s+40)) for i in range(5)]
    for b in blobs: ball(b[3]*.78, mat('bushheart', (30, 62, 40), (18, 40, 30), 5), b[:3], .8, 8)
    foliage(blobs, m, size, seed)

def blades(x, y, z, n, h, m, spread=.25, seed=1, width=.05, bend=.6):
    """A tuft: grass, reeds, ferns' stalks"""
    r = random.Random(seed); v, f = [], []
    for i in range(n):
        a = r.uniform(0, 2*math.pi); l = h*r.uniform(.6, 1.1); b = bend*r.uniform(.3, 1.2); q = Vector((x+r.uniform(-1, 1)*spread, y+r.uniform(-.5, .5)*spread, z)); w = Vector((-math.sin(a), math.cos(a)*.4, 0)).normalized()*width if abs(math.sin(a)) > .3 else Vector((width, 0, 0)); k = len(v)
        for j in range(5): t = j/4; p = q+Vector((math.cos(a)*b*l*t*t, math.sin(a)*b*l*t*t*.6, l*(t-.35*b*t*t))); e = w*(1-t**1.6)+w*.05; v += [p-e, p+e]
        f += [(k+2*j, k+2*j+1, k+2*j+3, k+2*j+2) for j in range(4)]
    return obj(v, f, m)

def fern(x, y, z, l, m, seed=1, n=9):
    """Fronds in a ring, each with leaflets on both sides"""
    r = random.Random(seed); v, f = [], []
    for i in range(n):
        a = 2*math.pi*i/n+r.uniform(-.2, .2); L = l*r.uniform(.8, 1.15); up = r.uniform(.7, 1.3); d = Vector((math.cos(a), math.sin(a)*.6, 0)); s = Vector((-math.sin(a), math.cos(a)*.6, 0)); P = lambda t: Vector((x, y, z))+d*L*t+Vector((0, 0, L*(up*t-1.15*up*t*t)))
        for j in range(1, 15):
            t = j/15; p = P(t); w = L*.26*math.sin(math.pi*min(1, t*.85+.12))
            for g in (-1, 1): k = len(v); q = P(min(1, t+.09)); v += [p, p+(q-p)*.9, q+s*g*w-Vector((0, 0, w*.35))]; f.append((k, k+1, k+2))
    return obj(v, f, m)

def bigleaf(x, y, z, s, m, seed=1, n=7):
    """Taro: heart-shaped leaves on long stalks"""
    r = random.Random(seed)
    for i in range(n):
        a = i*2.4+r.uniform(-.3, .3); h = s*r.uniform(.6, 1.35); o = s*r.uniform(.25, .75); X, Y, Z = x+math.cos(a)*o, y+math.sin(a)*o*.5, z+h; tube([(x, y, z), (x+math.cos(a)*o*.35, y+math.sin(a)*o*.2, z+h*.65), (X, Y, Z)], .022, m, 5); l = s*r.uniform(.5, .75); c, q = math.cos(a), math.sin(a)*.5
        def g(u, w): t = u*1.25-.25; b = l*.52*math.sin(math.pi*min(1, .12+u*.88))**.7*(w-.5)*2; return (X+c*l*t-q*b*1.4, Y+q*l*t+c*b*.5-.12*l, Z-l*(.55*t*t+.25*t)-abs(w-.5)*l*.22+(.12*l if t < 0 else 0)+.25*b*(1 if c > 0 else -1)*.3)
        sheet(g, 8, 6, m, .008)

def vine(x, y, z, l, m, seed=1, size=.13, sway=.12):
    r = random.Random(seed); P = [(x+math.sin(t*1.7+seed)*sway*t/l*2, y, z-t) for t in np.linspace(0, l, max(3, int(l*3)))]; tube(P, .016, m, 4); foliage([(*p, .07, 5) for p in P[::1]]+[((a[0]+b[0])/2, y, (a[2]+b[2])/2, .07, 5) for a, b in zip(P, P[1:])], m, size, seed, 1.)

def rock(x, y, z, s, m, seed=1, flat=.75, wide=1.2, cuts=20):
    """A weathered boulder: a ball with faces cut off, and small dents"""
    r = random.Random(seed); b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3 if s < .3 else 5 if s > 1.4 else 4, radius=1); D = [(Vector((r.gauss(0, 1), r.gauss(0, 1), r.gauss(0, 1))).normalized(), r.uniform(.66, .93)) for _ in range(cuts)]; o = Vector((seed*1.7 % 50, seed*.9 % 31, 0))
    for v in b.verts:
        p = v.co.copy()
        for d, k in D:
            e = p.dot(d)-k
            if e > 0: p -= d*e*.95
        if s > .3: p *= 1+.05*noise.noise(p*3.2+o)+.03*noise.noise(p*8+o)
        v.co = Vector((p.x*s*wide, p.y*s*.9, p.z*s*flat))
    me = bpy.data.meshes.new('rock'); b.to_mesh(me); b.free(); me.polygons.foreach_set('use_smooth', [s < .3]*len(me.polygons)); o = bpy.data.objects.new('rock', me); bpy.context.collection.objects.link(o); o.location = (x, y, z+s*flat*.55); me.materials.append(m); o.pass_index = r.randrange(900); return o

def molten(name, col, dark, scale=1.6, width=.03, glow=5., hot=(255, 120, 24)):
    """Stone with glowing cracks"""
    m = mat(name, col, dark, 4, bump=.7); n = m.node_tree.nodes; l = m.node_tree.links; b = n['Principled BSDF']
    co = n.new('ShaderNodeTexCoord'); inf = n.new('ShaderNodeObjectInfo'); mul = n.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 2.3; l.new(inf.outputs['Object Index'], mul.inputs[0]); ad = n.new('ShaderNodeVectorMath'); l.new(co.outputs['Object'], ad.inputs[0]); l.new(mul.outputs[0], ad.inputs[1])
    no = n.new('ShaderNodeTexNoise'); no.inputs['Scale'].default_value = 3; l.new(ad.outputs[0], no.inputs['Vector']); sc = n.new('ShaderNodeVectorMath'); sc.operation = 'SCALE'; sc.inputs['Scale'].default_value = .35; l.new(no.outputs['Color'], sc.inputs[0]); a2 = n.new('ShaderNodeVectorMath'); l.new(ad.outputs[0], a2.inputs[0]); l.new(sc.outputs[0], a2.inputs[1])
    vo = n.new('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = scale; l.new(a2.outputs[0], vo.inputs['Vector']); mr = n.new('ShaderNodeMapRange'); mr.inputs[1].default_value = 0; mr.inputs[2].default_value = width; mr.inputs[3].default_value = glow; mr.inputs[4].default_value = 0; l.new(vo.outputs['Distance'], mr.inputs[0])
    b.inputs['Emission Color'].default_value = tuple((v/255)**2.2 for v in hot)+(1,); l.new(mr.outputs[0], b.inputs['Emission Strength']); return m

def limb(P, r0, r1, m, n=10, knots=0., seed=1, flute=0):
    """A trunk or a root: thickness goes from r0 to r1, `flute` gives it buttresses"""
    r = random.Random(seed); P = [Vector(p) for p in P]; v, f = [], []; ph = r.uniform(0, 6)
    for i, p in enumerate(P):
        t = i/(len(P)-1); d = (P[min(i+1, len(P)-1)]-P[max(i-1, 0)]).normalized(); a = d.cross(Vector((0, 1, 0))).normalized(); b = d.cross(a); q = r0+(r1-r0)*t
        for k in range(n): g = 2*math.pi*k/n; e = q*(1+knots*r.uniform(-1, 1)+flute*(1-t)**2*(.5+.5*math.sin(g*5+ph))); v.append(p+a*e*math.cos(g)+b*e*math.sin(g))
    for i in range(len(P)-1): f += [(i*n+k, i*n+(k+1) % n, (i+1)*n+(k+1) % n, (i+1)*n+k) for k in range(n)]
    f.append(tuple((len(P)-1)*n+k for k in range(n))); return obj(v, f, m, (0, 0, 0), True)

def crystal(x, y, z, s, m, seed=1, n=6, spread=.5):
    r = random.Random(seed)
    for i in range(n):
        h = s*r.uniform(.45, 1.1)*(1.15 if i == 0 else .8); w = h*r.uniform(.13, .19); o = lathe([(w*.8, -.1), (w, h*.7), (.004, h)], m, (x+(r.uniform(-1, 1)*s*spread*.6 if i else 0), y+r.uniform(-.3, .3)*s*.6, z), 6, False); o.rotation_euler = (r.uniform(-.2, .2), (o.location[0]-x)/s*1.1+r.uniform(-.1, .1), r.uniform(0, 1))

# --- buildings of stone ---
def pillar(x, y, z0, z1, w=.5, m=None, trim=None, brackets=True):
    """A temple pillar: square foot, a shaft that changes between square, eight and sixteen sides, and a capital with lotus brackets"""
    m = m or GRAN; h = z1-z0; a = w/2; t = trim or m
    box(x-a*1.5, x+a*1.5, y-a*1.5, y+a*1.5, z0, z0+.16, m, .03); box(x-a*1.28, x+a*1.28, y-a*1.28, y+a*1.28, z0+.16, z0+.3, t, .03); s = z0+.3; H = h-1.05-.3
    box(x-a, x+a, y-a, y+a, s, s+H*.26, m, .03); box(x-a*.62, x+a*.62, y-a-.03, y, s+H*.05, s+H*.21, t, .02)                          # a carved panel: a plain lotus
    for k in range(8): g = k*math.pi/4; ball(a*.2, m, (x+math.cos(g)*a*.33, y-a-.03, s+H*.13+math.sin(g)*a*.33), n=6)
    lathe([(a*1.05, 0), (a*1.0, H*.22)], m, (x, y, s+H*.26), 8, False); lathe([(a*1.16, 0), (a*1.2, .05), (a*1.1, .1)], t, (x, y, s+H*.48), 16)
    lathe([(a*.92, 0), (a*.88, H*.24)], m, (x, y, s+H*.48+.1), 16, False); box(x-a, x+a, y-a, y+a, s+H*.72+.1, s+H*.86, m, .03)
    lathe([(a*.9, 0), (a*.8, .1), (a*1.25, .24), (a*1.35, .32), (a*1.0, .42), (a*.8, .46), (a*1.5, .6), (a*1.55, .66)], t, (x, y, s+H*.86), 16)
    c = s+H*.86+.66; box(x-a*1.7, x+a*1.7, y-a*1.5, y+a*1.5, c, c+.14, m, .02); c += .14
    if brackets:
        for g in (-1, 1):
            for i, (q, d) in enumerate(((1.6, .3), (2.5, .2), (3.3, .12))): box(min(x, x+g*a*q), max(x, x+g*a*q), y-a*.8, y+a*.8, z1-d, z1-d+.14 if i < 2 else z1, m, .02)
            ball(a*.42, t, (x+g*a*3.1, y-a*.2, z1-.26), 1.3, 8)
    box(x-a*1.5, x+a*1.5, y-a*.9, y+a*.9, c-.02, z1, m, .02)

def beam(x0, x1, y0, y1, z0, z1, m=None, beads=True):
    m = m or GRAN; h = z1-z0; box(x0, x1, y0+.06, y1, z0, z1, m, .02); box(x0, x1, y0-.02, y1, z0+h*.72, z1, m, .02); box(x0, x1, y0+.02, y1, z0, z0+h*.16, m, .02)
    if beads:
        n = max(1, round((x1-x0)/.25))
        for i in range(n): ball(h*.13, m, (x0+(i+.5)*(x1-x0)/n, y0+.05, z0+h*.45), n=6)

def eaves(x0, x1, y, z, m=None, deep=.7):
    """The curved stone eaves of a hall, with a row of small pavilions on top"""
    m = m or GRAN; S = lambda u, v: (x0+(x1-x0)*u, y-deep*math.sin(v*math.pi/2), z+.42-.42*(1-math.cos(v*math.pi/2))); sheet(S, 1, 8, m, .07); n = max(1, round((x1-x0)/.8))
    for i in range(n+1): q = x0+(x1-x0)*i/n; sheet(lambda u, v: (q+(u-.5)*.07, y-(deep+.03)*math.sin(v*math.pi/2), z+.45-.42*(1-math.cos(v*math.pi/2))), 1, 8, m, .07)
    box(x0, x1, y-.1, y+.6, z+.42, z+.56, m, .02)
    for i in range(n):
        q = x0+(x1-x0)*(i+.5)/n; box(q-.24, q+.24, y-.02, y+.4, z+.56, z+.8, m, .02); box(q-.1, q+.1, y-.04, y, z+.58, z+.78, DARK, 0); lathe([(.3, 0), (.32, .05), (.22, .1), (.29, .2), (.2, .33), (.05, .42), (.07, .47), (.01, .58)], m, (q, y+.2, z+.8), 8)

def lattice(x, y, z, w, h, m, back=None):
    """A window of pierced stone or wood"""
    box(x-w/2-.12, x+w/2+.12, y, y+.2, z-.12, z, m); box(x-w/2-.12, x+w/2+.12, y, y+.2, z+h, z+h+.12, m); [box(x+g*(w/2+.06)-.06, x+g*(w/2+.06)+.06, y, y+.2, z, z+h, m) for g in (-1, 1)]; s = .3; nx, nz = max(1, round(w/s)), max(1, round(h/s))
    for i in range(nx+1): box(x-w/2+i*w/nx-.022, x-w/2+i*w/nx+.022, y+.06, y+.12, z, z+h, m, 0)
    for j in range(nz+1): box(x-w/2, x+w/2, y+.06, y+.12, z+j*h/nz-.022, z+j*h/nz+.022, m, 0)
    for i in range(nx):
        for j in range(nz): lathe([(.07, 0), (.085, .02), (.085, .05), (.07, .07)], m, (x-w/2+(i+.5)*w/nx, y+.13, z+(j+.5)*h/nz), 8).rotation_euler = (math.radians(90), 0, 0)
    if back: box(x-w/2, x+w/2, y+.3, y+.32, z, z+h, back, 0)

def steps(x0, x1, y0, z0, n, rise, run, m=None):
    m = m or GRAN
    for i in range(n): box(x0, x1, y0+i*run, y0+(n+1)*run, z0+i*rise, z0+(i+1)*rise, m if i % 2 else GRAN2, .02)

def water(x0, x1, y0, y1, z, m, seed=1, wave=.02):
    r = random.Random(seed); w = [(r.randrange(2, 9)*2*math.pi/33, r.uniform(1, 4), r.uniform(0, 6)) for _ in range(7)]; n = int((x1-x0)*5)
    return sheet(lambda u, v: (x0+(x1-x0)*u, y0+(y1-y0)*v, z+wave*sum(math.sin((x0+(x1-x0)*u)*a*3+(y0+(y1-y0)*v)*b+c) for a, b, c in w)), n, max(4, int((y1-y0)*7)), m, .01)

def fall(x, y, z1, z0, w, m, foam=None, seed=1):
    """Falling water: many strands side by side"""
    r = random.Random(seed); n = int(w/.05)
    for i in range(n):
        q = x-w/2+(i+.5)*w/n; d = r.uniform(-.06, .06); t = 0.; back = sheet(lambda u, v: (q+(u-.5)*w/n*1.1, y+.02-.33*min(1, v*4)**.5, z1-(z1-z0)*v), 1, 10, m, .01) if i % 2 == 0 else None
        while t < 1: l = r.uniform(.04, .22); a, b = t, min(1, t+l); tube([(q+.03*math.sin(s*9+d*50), y+d-.35*min(1, s*4)**.5, z1-(z1-z0)*s) for s in np.linspace(a, b, 5)], r.uniform(.015, .05), foam if foam and r.random() < .4 else m, 5); t = b+r.uniform(0, .05)
    for i in range(int(w*22)): ball(r.uniform(.05, .17), foam or m, (x+r.gauss(0, .55)*w, y-.4+r.uniform(-.3, .2), z0+r.uniform(0, .2)), .7, 5)

def coco(x, y, z, h, lean, seed, m=None, trunk=None, size=1.):
    """A coconut palm: a ringed trunk in a curve, feathered fronds and a bunch of nuts"""
    r = random.Random(seed); m = m or LEAF; P = [Vector((x+lean*t**1.7, y, z+h*t)) for t in np.linspace(0, 1, 15)]; limb(P, .27*size, .15*size, trunk or TEAK, 12, .03, seed, .5); X, Y, Z = P[-1]
    for i, p in enumerate(np.linspace(0, .97, int(h/.24))): q = Vector((x+lean*p**1.7, y, z+h*p)); w = (.27-.12*p)*size; o = lathe([(w*1.0, 0), (w*1.13, .03), (w*.98, .07)], trunk or TEAK, q, 12); o.rotation_euler = (0, math.atan(lean*1.7*p**.7/h), 0)
    v, f = [], []; N = 17
    for i in range(N):
        a = i*2.4+r.uniform(-.2, .2); L = r.uniform(2.3, 3.1)*size; up = r.uniform(.15, 1.15) if i < 11 else r.uniform(-.5, .1); d = Vector((math.cos(a), math.sin(a)*.65, 0)); s = Vector((-math.sin(a), math.cos(a)*.65, 0)); F = lambda t: Vector((X, Y, Z+.05))+d*L*(t-.18*t*t)+Vector((0, 0, L*(up*t-(.55+up*.75)*t*t)))
        for j in range(1, 27):
            t = j/27; p = F(t); g0 = (F(min(1, t+.02))-F(t-.02)).normalized(); w = L*.27*math.sin(math.pi*min(1, t*.80+.17))**.8
            for g in (-1, 1): k = len(v); e = p+s*g*w*.8+g0*w*.55-Vector((0, 0, w*r.uniform(.45, .8))); v += [p-g0*.035*size, p+g0*.05*size, (p+e)/2+Vector((0, 0, w*.1))+g0*.05*size, e]; f += [(k, k+1, k+2), (k, k+2, k+3)]
        tube([F(t) for t in np.linspace(0, 1, 9)], .025*size, m, 4)
    obj(v, f, m)
    for i in range(8): ball(.15*size, CLAY if i % 3 == 0 else LEAF, (X+r.uniform(-.3, .3)*size, Y-.22*size, Z-.12-r.uniform(0, .3)*size), 1.1, 8)

def thatch(x0, x1, y0, y1, z0, z1, m, seed=1, hip=0.):
    """A slope of palm leaves in ragged layers, from the eaves (y0, z0) up to (y1, z1)"""
    r = random.Random(seed); rows = max(3, round(math.hypot(y1-y0, z1-z0)/.3)); v, f = [], []
    for j in range(rows):
        t = (j+1)/rows
        for i in range(int((x1-x0)/.055)):
            c = x0+i*.055+r.uniform(-.03, .03); l = r.uniform(.4, .62)/math.hypot(y1-y0, z1-z0); b = max(-.12, t-l); w = .04; q = r.uniform(-.06, .06)
            if not x0+hip*t-.05 < c < x1-hip*t+.05: continue
            k = len(v); A = (y0+(y1-y0)*t, z0+(z1-z0)*t+.05); B = (y0+(y1-y0)*b-.04, z0+(z1-z0)*b+.03+.05*r.random()); v += [(c-w, *A), (c+w, *A), (c+q+w*.6, *B), (c+q-w*.6, *B)]; f.append((k, k+1, k+2, k+3))
    obj(v, f, m); sheet(lambda u, w: (x0+hip*w+(x1-x0-2*hip*w)*u, y0+(y1-y0)*w, z0+(z1-z0)*w-.05), 2, 2, m, .05)

def around(width, x, reach, f, seed=1):
    """Things at the edge of a picture that repeats stand at the other edge as well, exactly the same"""
    for q in (x-width, x, x+width):
        if q+reach > -.2 and q-reach < width+.2: R.seed(seed); kit.R.seed(seed); f(q)

RANGES = {'near': (0, 33, -.5, 10.5), 'mid': (0, 33, -.5, 12.5), 'far': (0, 80, -4, 34), 'clouds': (0, 80, 14, 54)}
def run(place, light, style=None):
    """Called by each place's file: scene, picture, samples, pixels to one block"""
    import json
    what, out, samples, unit = sys.argv[1], sys.argv[2], int(sys.argv[3]), float(sys.argv[4]); s = bpy.context.scene; s.cycles.samples = samples; (turn, up, power, col), (air, much) = light
    sun(turn, up, power, col); sky(air, much)
    if what == 'blocks':
        import model_blocks; w = math.ceil(model_blocks.strip(style or {})); render(out, 0, w, -8, 2, unit); json.dump({'width': w, 'top': 2, 'at': model_blocks.BLOCKS}, open(out[:-4]+'.json', 'w')); return
    x0, x1, z0, z1 = {**RANGES, **place.get('RANGES_HERE', {})}[what]
    if len(sys.argv) > 6: x0, x1 = float(sys.argv[5]), float(sys.argv[6])      # only a part of it, to try things
    place.get(what, clouds)(); render(out, x0, x1, z0, z1, unit)
