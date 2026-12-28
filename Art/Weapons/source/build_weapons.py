"""The poses of Kaveri's weapon moves, and the light, shots, effects and icons of the weapons.

../../Kaveri/source/figure/build.py draws them all, on the figure of kfig.py. Angles are degrees: 0 points straight down, 90 forward, 180 up.
"""
import math, os, sys
import numpy as np
import scipy.ndimage as ni
from scipy.interpolate import PchipInterpolator
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, '..', '..', 'Kaveri', 'source'))
import build_kaveri as k
import weapon_art as art

TAU = 2*math.pi
W, H, UP = 640, 560, 100                                                 # a roomier picture than her own; UP: how much lower the floor is, in sheet pixels
FLOOR = k.GROUND+UP; PIVOT = (k.PX*k.K, FLOOR*k.K)
LIGHT = art.LIGHT

# ---------- poses ----------
STAND = dict(lean=0, head=0, lift=(0,0), legN=(-14,-10,25), legF=(6,0,45), armN=(-20,-8), armF=(22,42), hair=(0,0), scarf=(0,0), tab=0, w=0, size=1, there=1)
LUNGE = dict(legN=(-40,-46,-6), legF=(50,0,45)); DEEP = dict(legN=(-52,-60,-20), legF=(66,2,47)); COIL = dict(legN=(-4,-30,6), legF=(28,-24,22)); AIR = dict(legN=(-18,-46,-34), legF=(46,-12,14))
def pose(*parts, **q):
    p = dict(STAND)
    for a in parts: p.update(a)
    p.update(q); return p
def at_time(keys, t):
    """Smooth curves through the keys (frame, pose), so a swing speeds up and slows down instead of stopping at each key."""
    f = [a for a, _ in keys]; t = min(max(t, f[0]), f[-1]); out = {}
    for name in STAND:
        v = np.array([np.atleast_1d(p[name]) for _, p in keys], float); r = PchipInterpolator(f, v)(t); out[name] = tuple(r) if isinstance(STAND[name], tuple) else float(r[0])
    return out
def bones(q, air=0):
    """Where her joints are in a pose, without painting her."""
    real = k.Piece.paint; k.Piece.paint = lambda s, c, *a: c
    try: return body(None, q, air)
    finally: k.Piece.paint = real
def body(c, q, air=0, **more):
    p = {a: b for a, b in q.items() if a not in ('w', 'size', 'there')}
    return k.figure(c, at=(k.PX+4., FLOOR-104.-air) if air else None, floor=FLOOR-1, **p, **more)

# ---------- attacks on the run: her legs are a picture of their own under the rest of her ----------
class Hidden:
    def __init__(s, piece): s.J = piece.J
    def paint(s, c, *a): return c
def with_only(legs, draw):
    """Draws with nothing but her legs, or with everything but her legs."""
    keep = k.Q; k.Q = {n: p if n.startswith('leg') == legs else Hidden(p) for n, p in keep.items()}
    try: return draw()
    finally: k.Q = keep
STRIDE = [(0,34,2,10), (.10,16,-10,0), (.22,-10,-24,0), (.34,-32,-46,-28), (.44,-38,-74,-62), (.56,-18,-98,-84), (.70,22,-78,-62), (.82,56,-34,-24), (.92,54,-2,4)]      # one leg: when, thigh, shin, foot from flat
RUN_N, HIP, BOB, BOB_AT = 24, 105., 3.5, .13                            # frames in two steps; her hips' height, and how they rise and fall. UpdateRunningLegs() in KaveriCharacter.cpp moves the rest of her by the same
def rise(t): return -BOB*math.cos(2*TAU*(t-BOB_AT))
def run_legs(i):
    t = i/RUN_N; K = [(a+n, *v) for n in (-1, 0, 1) for a, *v in STRIDE]; f = PchipInterpolator([a for a, *_ in K], [v for _, *v in K])
    leg = lambda t, flat: (lambda a, b, d: (a, b, flat+d))(*f(t % 1)); c = k.canvas()
    with_only(True, lambda: k.figure(c, at=(k.PX+4., FLOOR-HIP-rise(t)), legN=leg(t+.5, 25), legF=leg(t, 45), hips=dict(legN=(-6,1), legF=(5,4.5)))); return k.outline(c)
def running(draw):
    """The same attack without her legs, her hips where run_legs() has them on average."""
    global body
    keep = body; body = lambda c, q, air=0, **more: k.figure(c, at=(k.PX+4., FLOOR-HIP), **{a: b for a, b in q.items() if a not in ('w', 'size', 'there')}, **more)
    try: return with_only(False, draw)
    finally: body = keep

# ---------- light ----------
class Glow:
    """A layer of light in one weapon's colours."""
    def __init__(s, name): s.c = k.canvas(); s.tones = np.array(LIGHT[name], np.float32); y, x = np.mgrid[0:k.H, 0:k.W]; s.x, s.y, s.weave = x, y, (x+y) % 2 == 0
    def put(s, m, tone): s.c[m] = [*s.tones[tone], 255]
    def dot(s, p, tone, r=0): x, y = int(round(p[0])), int(round(p[1])); s.c[max(y-r, 0):max(y+r+1, 0), max(x-r, 0):max(x+r+1, 0)] = [*s.tones[tone], 255]
    def star(s, p, r, turn=0):
        old, k.CYAN = k.CYAN, s.tones; k.star(s.c, np.array(p)/k.K, r/k.K, turn); k.CYAN = old
    def line(s, a, b, tone, wide=1): g = Image.new('L', (k.W, k.H)); ImageDraw.Draw(g).line([tuple(a), tuple(b)], fill=255, width=wide); s.put(np.array(g) > 0, tone)
    def ring(s, p, r, wide, fade=0., squash=1., span=None, seed=1):
        """A wave: bright front edge, darker behind. fade from 0 to 1 breaks it up. span: the directions it covers, as for bones."""
        dx, dy = s.x-p[0], (s.y-p[1])/squash; d = np.hypot(dx, dy)-r; a = np.degrees(np.arctan2(dx, dy)); w = np.full(d.shape, float(wide))
        if span: mid, half = (span[0]+span[1])/2, (span[1]-span[0])/2; off = np.abs((a-mid+180) % 360-180); w = wide*np.sqrt(np.clip(1-(off/half)**2, 0, 1))
        n = np.random.default_rng(seed).uniform(0, TAU, 4); t = np.radians(a); cut = .5+.5*(np.sin(3*t+n[0])*.4+np.sin(7*t+n[1])*.35+np.sin(17*t+n[2])*.25); w = w*np.clip(1+(cut-1)*fade*2.2, 0, 1); on = (d < w*.3) & (d > -w) & (w > .6); tail = -d/np.maximum(w, .1)
        s.put(on & ((tail < .62) | s.weave), 2); s.put(on & (tail > .7) & s.weave, 3); s.put(on & (tail < .36), 1); s.put(on & (np.abs(tail) < .14), 0)
    def smear(s, path, seed=0):
        """The streak a blade leaves. path: from newest to oldest, the inner and outer end of its cutting part."""
        n, m = len(path)-1, 16; r = np.random.default_rng(seed); size = np.clip(np.linspace(.30, 1.1, m)+r.uniform(-.16, .16, m), .12, 1); g = Image.new('L', (k.W, k.H)); d = ImageDraw.Draw(g)
        for i in range(n-1, -1, -1):
            for j in range(m):
                age = (i+.5)/n
                if age > size[j]: continue
                e = age/size[j]; tone = 0 if e < .20 and j > 6 or j == m-1 and e < .6 else 1 if e < .42 else 2 if e < .74 else 3; at = lambda q, f: tuple(path[q][0]+(path[q][1]-path[q][0])*f); d.polygon([at(i, j/m), at(i, (j+1)/m), at(i+1, (j+1)/m), at(i+1, j/m)], fill=tone+1)
        g = np.array(g); g[s.y >= FLOOR*k.K] = 0; thin = (s.x+2*s.y) % 4 == 0      # the oldest part thins out to scattered pixels
        for tone in range(4): m = g == tone+1; s.put(m & (s.weave | (tone < 2)) if tone < 3 else m & thin, tone)
    def motes(s, p, r0, r1, n, seed, t):
        """Loose sparks between two distances, drifting with t."""
        g = np.random.default_rng(seed)
        for j in range(n): a, l = g.uniform(0, TAU)+t*g.uniform(.3, 1), g.uniform(r0, r1); s.dot((p[0]+l*math.cos(a), p[1]+l*math.sin(a)), j % 3, 1 if j % 3 == 0 else 0)
    def note(s, p, r):
        """A round note with a stem, struck off the strings."""
        s.put(((s.x-p[0])/(r*1.25))**2+((s.y-p[1])/r)**2 < 1, 1); s.line((p[0]+r, p[1]), (p[0]+r, p[1]-4.2*r), 1, 2); s.line((p[0]+r, p[1]-4.2*r), (p[0]+2.6*r, p[1]-2.9*r), 0, 2)
    def bolt(s, a, b, wild, seed, wide=2):
        g = np.random.default_rng(seed); a, b = np.array(a, float), np.array(b, float); n = max(3, int(np.hypot(*(b-a))/11)); side = np.array([-(b-a)[1], (b-a)[0]])/max(np.hypot(*(b-a)), 1); p = [a+(b-a)*j/n+side*(g.uniform(-wild, wild) if 0 < j < n else 0) for j in range(n+1)]
        for q, t in ((wide+2, 2), (wide-1, 0)):
            for u, v in zip(p, p[1:]): s.line(u, v, t, max(q, 1))

def lay(c, top):
    m = top[..., 3] > 127; c[m] = top[m]; return c
def formed(im, grip, there, name, seed):
    """The weapon grows out of her fist in its own light, and leaves the same way."""
    if there >= 1: return im
    ys, xs = np.where(im[..., 3] > 127); o = np.zeros_like(im)
    if there <= .02 or not len(ys): return o
    g = np.hypot(xs-grip[0], ys-grip[1]); reach = there*(g.max()+8); m = g < reach; hot = np.clip(1-(reach-g)/34, 0, 1); col = im[ys, xs, :3].copy(); L = np.array(LIGHT[name], np.float32); weave = (xs+ys) % 2 == 0
    col[hot > .60] = L[0]; col[(hot > .3) & (hot <= .60)] = L[1]; col[(hot > .05) & (hot <= .3) & weave] = L[2]; o[ys[m], xs[m], :3] = col[m]; o[ys[m], xs[m], 3] = 255
    solid = o[..., 3] > 0; y, x = np.where(ni.binary_dilation(solid, iterations=3) & ~solid); q = (x+y) % 2 == 0; o[y[q], x[q]] = [*L[2], 255]; s = Glow(name); s.motes(grip, 8, 30+60*there, 14, seed % 5, seed*.25); return lay(o, s.c) if there < .9 else o

# ---------- one frame of a move ----------
def frame(name, q, i, air=0, far=False, light=None, under=None, flip=1, hold=True, second=None):
    """Her, the weapon in her fist, and the light in front of and behind them. far: the weapon is in her far hand."""
    q = {**q, 'wave': (2.6, i*.42)}; c = k.canvas(); fists = dict(k.Q); keep = k.Q; side = 'F' if far else 'N'
    fists['arm'+side] = {**keep}['fist'+side] if hold else keep['arm'+side]
    k.Q = fists; at = body(c, q, air); c = k.outline(c); hand = at['h'+side]*k.K
    if hold:
        tool = formed(k.outline(art.turned(TOOLS[name], c.shape[:2], hand, q['w'], q['size'], flip)), hand, q['there'], name, i)
        if far: c = lay(tool, c)
        else:
            on = at['on'](146, 97)+np.array(q['lift'])*[.3, .7]; arm = k.Q['armN'].paint(k.canvas(), k.limb('armN', on, *q['armN'])); y, x = np.mgrid[0:k.H, 0:k.W]; arm[np.hypot(x-hand[0], y-hand[1]) > 12.5] = 0; lay(lay(c, tool), arm)      # her fingers close over the grip
    k.Q = keep
    if under is not None: c = lay(under.c, c)
    return lay(c, light.c) if light is not None else c
def edge(name, q, air=0, inner=.45, outer=1., reach=0, far=False):
    """Inner and outer end of the part of a weapon that leaves a streak."""
    hand = bones(q, air)['hF' if far else 'hN']*k.K; r = reach or {'Blade': 154, 'Lotus': 30}[name]*q['size']; d = k.way(q['w']); return hand+d*r*inner, hand+d*r*outer
def streak(g, name, keys, i, lag, air=0, inner=.45, since=0, **more):
    """Adds the streak of the last `lag` frames, none of it from before frame `since`."""
    a = max(i-lag, since)
    if i-a > .2: g.smear([edge(name, at_time(keys, t), air, inner, **more) for t in np.linspace(i, a, 31)], seed=3)
def there(i, n, inn=2.5, out=4): return float(np.clip(min((i+1)/inn, (n-i)/out), 0, 1))

# ---------- Veena Blade: three strokes, sa ri ga ----------
SLASH = lambda legs=LUNGE: [(0, pose(armN=(70,120), w=170, lean=-2)), (2, pose(COIL, armN=(140,204), armF=(60,96), w=238, lean=-9, hair=(6,8), scarf=(8,8))), (3.4, pose(legs, armN=(92,112), armF=(10,40), w=126, lean=6, hair=(-6,-10))), (4.6, pose(legs, armN=(46,44), armF=(-34,-4), w=42, lean=17, head=-8, hair=(-16,-26), scarf=(-14,-20))), (7, pose(legs, armN=(30,22), armF=(-44,-12), w=33, lean=19, head=-10, hair=(-6,-12), scarf=(-6,-8), tab=8)), (10, pose(legs, armN=(24,18), armF=(-36,-6), w=30, lean=15, head=-6)), (13, pose(armN=(-12,4), w=30, lean=4))]
RISE = [(0, pose(LUNGE, armN=(34,24), armF=(-30,0), w=50, lean=15, head=-6)), (1.5, pose(COIL, armN=(-24,-34), armF=(50,84), w=-52, lean=18, head=-10, hair=(-4,-6))), (3.2, pose(LUNGE, armN=(50,58), armF=(16,40), w=62, lean=4)), (4.6, pose(LUNGE, armN=(118,136), armF=(-28,-6), w=158, lean=-9, hair=(8,14), scarf=(12,16))), (7, pose(LUNGE, armN=(140,164), armF=(-40,-14), w=202, lean=-12, head=4, hair=(6,8), scarf=(4,4), tab=-8)), (10, pose(LUNGE, armN=(138,162), armF=(-30,-6), w=204, lean=-9)), (13, pose(armN=(20,40), w=150, lean=0))]
STAB = [(0, pose(COIL, armN=(120,150), w=190, lean=-6)), (3, pose(COIL, armN=(-66,52), armF=(84,92), w=94, lean=-10, head=6, hair=(8,10), scarf=(10,12))), (4.2, pose(DEEP, armN=(48,86), armF=(20,20), w=91, lean=12, head=-6)), (5.2, pose(DEEP, armN=(86,92), armF=(-60,-40), w=90, lean=26, head=-18, hair=(-18,-28), scarf=(-20,-26))), (11, pose(DEEP, armN=(84,91), armF=(-54,-32), w=90, lean=24, head=-16, hair=(-4,-8), scarf=(-4,-8))), (16, pose(armN=(0,20), w=60, lean=6))]
def blade_a(i): g = Glow('Blade'); K = SLASH(); streak(g, 'Blade', K, i, 2.6, since=2) if i < 8 else None; q = at_time(K, i); q['there'] = there(i, 13); return frame('Blade', q, i, light=g)
def blade_b(i): g = Glow('Blade'); streak(g, 'Blade', RISE, i, 2.6, since=1.4) if i < 8 else None; q = at_time(RISE, i); q['there'] = there(i, 13, 1); return frame('Blade', q, i, light=g, flip=-1)
def blade_c(i):
    """The third stroke is a thrust, and the chord rings on from the point."""
    g = Glow('Blade'); q = at_time(STAB, i); q['there'] = there(i, 17, 1); tip = edge('Blade', q)[1]
    if 4 <= i < 7:
        reach = (i-3)*.34; u = np.clip((g.x-tip[0]+190)/235, 0, 1); d = np.abs(g.y-tip[1]-2); w = 19*np.sin(u**1.5*math.pi)**.8*(1.25-reach); on = (g.x > tip[0]-190+70*(i-4)) & (d < w); s = np.sin(g.y*1.9+u*3) > .1      # a spear of light round the blade
        g.put(on & (d > w*.55) & s, 2); g.put(on & (d > w*.75) & s, 1); g.line((tip[0]-10, tip[1]), (tip[0]+44-8*(i-4), tip[1]), 0, 3)
    for n in range(3):
        t = i-5-1.6*n
        if 0 <= t < 6: g.ring(tip-[44, 0], 46+t*15, 15-t*1.6, t/7, span=(22, 158), seed=n)
    if i in (5, 6): g.star(tip, 40-12*(i-5), .2)
    for n, (a, b) in enumerate(((30, -34), (58, 20), (74, -52))):
        if 7+n <= i < 13+n: g.note(tip+[a+(i-7)*4, b-(i-7)*3], 4.4)
    return frame('Blade', q, i, light=g)
def blade_air(i):
    K = SLASH(AIR); K = [(f, {**p, **AIR, 'w': p['w']*1.12-34*(f > 5), 'lean': p['lean']+6}) for f, p in K]; g = Glow('Blade'); streak(g, 'Blade', K, i, 3.4, 1, since=2) if i < 9 else None; q = at_time(K, i); q['there'] = there(i, 13); return frame('Blade', q, i, air=1, light=g)
RAGA = [(0, pose(armN=(60,120), w=150)), (4, pose(COIL, armN=(158,182), armF=(120,160), w=186, lean=-8, head=6, hair=(6,10), scarf=(8,10))), (8, pose(COIL, armN=(152,212), armF=(70,110), w=236, lean=-13, head=8, hair=(10,14), scarf=(12,14))), (9.4, pose(DEEP, armN=(96,110), armF=(10,30), w=122, lean=8)), (10.6, pose(DEEP, armN=(48,44), armF=(-50,-20), w=40, lean=26, head=-14, hair=(-20,-30), scarf=(-20,-26))), (16, pose(DEEP, armN=(34,24), armF=(-46,-14), w=36, lean=24, head=-14, hair=(-4,-8))), (22, pose(armN=(-10,6), w=30, lean=4))]
def blade_raga(i):
    """Held: the strings gather sound overhead, then one long stroke lets it go as a crescent (a shot of its own)."""
    g, b = Glow('Blade'), Glow('Blade'); q = at_time(RAGA, i); q['there'] = there(i, 22); lo, hi = edge('Blade', q, inner=.2)
    if 2 <= i < 9:
        for n in range(3): t = ((i-2)/7+n/3) % 1; b.ring((lo+hi)/2, 92*(1-t)+14, 5, .55*(1-t), seed=n)
        g.motes((lo+hi)/2, 10, 62-5*(i-2), 16, 4, i*.5); g.star(hi, 6+2*(i-2), .15*i)
    streak(g, 'Blade', RAGA, i, 3.2, inner=.3, since=8) if i < 14 else None
    if 10 <= i < 14: g.star(edge('Blade', q)[1], 30-7*(i-10), .3)
    return frame('Blade', q, i, light=g, under=b)

# ---------- Lotus Shuriken ----------
FLING = [(0, pose(armN=(110,190), w=0)), (2, pose(COIL, armN=(158,246), armF=(70,86), w=80, lean=-9, hair=(6,8))), (3.4, pose(LUNGE, armN=(96,104), armF=(0,24), w=200, lean=8)), (4.6, pose(LUNGE, armN=(66,58), armF=(-36,-8), w=300, lean=15, head=-8, hair=(-14,-20), scarf=(-12,-18))), (7, pose(LUNGE, armN=(50,38), armF=(-40,-10), w=340, lean=13, head=-6)), (10, pose(armN=(0,14), w=360, lean=3))]
swap = lambda p: {**p, 'armN': p['armF'], 'armF': p['armN']}
def fling(i, far=False, air=0):
    K = [(f, swap(p) if far else p) for f, p in FLING]; K = [(f, {**p, **AIR}) for f, p in K] if air else K; g = Glow('Lotus'); q = at_time(K, i); q['there'] = min(1, (i+1)/2); hold = i < 4
    side = 'hF' if far else 'hN'
    if 2 < i < 7: g.smear([(lambda h, b: (b['P']*k.K*.35+h*.65, h+(h-b['P']*k.K)*.10))(b[side]*k.K, b) for b in (bones(at_time(K, t), air) for t in np.linspace(i, max(2, i-2.4), 25))], seed=5)
    h = bones(at_time(K, 4), air)[side]*k.K
    if 4 <= i < 8: g.star(h+[14, 0], 22-5*(i-4), .3*i); g.motes(h+[20+10*(i-4), 0], 6, 26, 9, 2, i*.4)
    return frame('Lotus', q, i, air=air, far=far, light=g, hold=hold)
DANCE = [(0, pose(armN=(0,40), armF=(30,60))), (4, pose(COIL, armN=(60,120), armF=(80,130), lean=-3, lift=(0,2))), (8, pose(legN=(-4,-2,32), legF=(92,-14,24), armN=(-88,-150), armF=(104,164), lean=-5, head=4, hair=(12,18), scarf=(12,18))), (15, pose(legN=(-4,-2,32), legF=(96,-10,28), armN=(-94,-158), armF=(108,168), lean=-6, head=4, hair=(4,8), scarf=(4,8))), (20, pose(armN=(-20,0), armF=(26,50)))]
def wheel(i):
    """Held: a dancer's pose, and six lotuses open around her (from then on they are shots of their own)."""
    g, b = Glow('Lotus'), Glow('Lotus'); q = at_time(DANCE, i); at = bones(q); mid = (at['P']+[2, -14])*k.K; t = np.clip((i-3)/5, 0, 1); c = frame('Lotus', q, i, hold=False, under=None)
    if 3 <= i < 12: b.ring(mid, 30+112*t, 9, max(0, i-8)/4, seed=3); g.motes(mid, 40, 50+110*t, 22, 7, i*.3)
    if 3 <= i < 9:
        for j in range(6):
            a = j*TAU/6+i*.45; p = mid+np.array([math.cos(a), math.sin(a)])*(20+122*t); f = formed(k.outline(art.turned(TOOLS['Lotus'], c.shape[:2], p, 40*i, .45+.45*t)), p, .5+.5*t, 'Lotus', i); c = lay(c, f) if j % 2 else lay(f, c)
    return lay(lay(b.c, c), g.c)

# ---------- Thunder Bow ----------
def lowered(f): o = k.canvas(); d = round(UP*k.K); o[d:] = f[:-d]; return o
def bow_air(i, hip=104.):
    """The bow shot of build_kaveri.py with her knees drawn up: same frames, same moment of release."""
    e = 16; c = k.canvas(); solid = k.forming(i, e); far = {**AIR, 'legN': (30,-52,-14), 'legF': (74,-30,18), 'scarf': (-18,-24), 'hair': (-8,-14)}
    low = {**far, 'lean': 6, 'armN': (-10,10), 'armF': (30,50)}; up = {**far, 'lean': 0, 'armN': (-34,-10), 'armF': (99,102)}; pull = {**up, 'armN': (-58,60)}; aim = 7 <= i < e+3; j = i if i < 7 else e+9-i; n = i-7 if i < e else 9+i-e; wave = (2.4, i*.35)
    if aim: q = {**up, 'lean': [0,-.6,-1.2,-1.6,-1.6,1.4,.8,.2,0,0,0,0][n]}
    else:
        F = [(-1, low), (4, up), (7, pull)]
        for (f, A), (g, B) in zip(F, F[1:]):
            if j <= g: q = k.blend(A, B, k.ease(max(0, j-f)/(g-f))); break
    P = (k.PX+4., FLOOR-hip); real = k.Piece.paint; k.Piece.paint = lambda s, c, *a: c; at = k.figure(None, P, bow=True, **q); k.Piece.paint = real; fist = at['hF']
    if solid > 0: k.draw_bow(c, fist, solid, i)
    k.figure(c, P, bow=True, near=not aim, **{**q, 'wave': wave})
    if not aim: solid > 0 and k.star(c, fist+[2, -1], 3+18*solid*(1-solid), i*.4); return bright(c)
    J = k.D['aim',].J; by = np.array(P)-J['p']+[(1-k.PULL[n])*10, (1-k.PULL[n])*1.5]; k.draw_arm(c, by); hand = J['hN']+by+[4, 0]; return bright(k.loose(c, n, solid == 1, fist, hand, fist+[70, -13]))
def bright(f):
    """Outline round her and the bow, not round the light, as in build_kaveri.draw()."""
    a = f[..., 3] > 0; glow = a & np.any([np.abs(f[..., :3]-c).max(-1) < 1 for c in k.CYAN], 0); o = f.copy(); solid = a & ~(glow & ~ni.binary_opening(a & ~glow, np.ones((2, 2)))); o[~solid] = 0; o = k.outline(o); o[glow] = f[glow]; o[glow, 3] = 255; return o
VAJRA = [7, 8, 9, 10, 11, 11, 11, 11, 12, 13, 14, 15, 16, 16, 17, 18, 19, 20, 21, 22, 23, 24, 25]
def vajra(i):
    """Held: lightning runs into the drawn arrow. It leaves on frame 8."""
    c = bright(lowered(k.shoot(VAJRA[i]))); g = Glow('Bow'); J = k.D['aim',].J; o = np.array([0, UP]); hand, tip, fist = ((J[a]+o+d)*k.K for a, d in (('hN', [4,0]), ('hF', [70,-13]), ('hF', [0,0]))); tip = hand+(tip-hand)/np.hypot(*(tip-hand))*78*k.K; top, foot = ((J['hF']+o-k.GRIP+n)*k.K for n in k.NOCK)
    if 2 <= i < 8:
        p = (i-1)/6; g.bolt(hand, tip, 5+6*p, i, 3); g.star(tip, 12+20*p, i*.5); g.motes(tip, 8, 74-46*p, 18, 3, i*.6)
        for n, a in enumerate((top, foot)): g.bolt(a, fist+(tip-fist)*.6, 11, i*2+n, 1)
        g.ring(tip, 52*(1-((i*.37) % 1))+8, 4, .5, seed=i)
    if 8 <= i < 12: t = i-8; g.star(fist+[16+10*t, -10], 58-13*t, .2); g.ring(fist+[10, -8], 26+22*t, 10-2*t, t/4, seed=2); [g.bolt(fist+[10, -8], fist+[60+30*math.cos(a), -8+(60+16*t)*math.sin(a)], 9, i*7+n, 1) for n, a in enumerate((-1.1, -.4, .5, 1.2)) if t < 3]
    return lay(c, g.c)

# ---------- shots and effects: no Kaveri in these, their middle is the pivot ----------
C = (320., 280.)
def shot(f):
    def draw(i): return f(i)
    return draw
def fx_arrow(i): g = Glow('Bow'); g.line((C[0]-40, C[1]), (C[0]+30, C[1]), 2, 5); g.line((C[0]-40, C[1]), (C[0]+30, C[1]), 0, 2); [g.line((C[0]+34-n, C[1]-n*.6), (C[0]+34-n, C[1]+n*.6), 0 if n < 9 else 1, 1) for n in range(15)]; [g.line((C[0]-40+n*8, C[1]), (C[0]-52+n*8, C[1]+s*8), 1, 2) for n in range(3) for s in (1, -1)]; g.bolt((C[0]-66, C[1]), (C[0]+10, C[1]), 6, i, 1); return g.c
def fx_vajra(i):
    g = Glow('Bow'); y = lambda x: 3*np.sin(x/16+i*1.6)
    g.bolt((C[0]-130, C[1]), (C[0]+40, C[1]), 13, i, 3); g.bolt((C[0]-110, C[1]), (C[0]+30, C[1]), 20, i+9, 1); g.line((C[0]-90, C[1]), (C[0]+50, C[1]), 1, 9); g.line((C[0]-96, C[1]), (C[0]+52, C[1]), 0, 5); [g.line((C[0]+66-n, C[1]-n*.72), (C[0]+66-n, C[1]+n*.72), 0 if n < 17 else 1 if n < 23 else 2, 1) for n in range(28)]; g.star((C[0]+52, C[1]), 24+5*(i % 2), .35*i); return g.c
def fx_wave(i):
    g = Glow('Blade'); p = (C[0]-70, C[1])
    for r, w, s in ((92, 26, 74), (62, 12, 60), (40, 8, 50)): g.ring(p, r+2*math.sin(i*TAU/4), w, .0 if r > 80 else .25, span=(90-s, 90+s), seed=i)
    [g.note((C[0]-52-16*n, C[1]+(-20, 26, -4)[n]+4*math.sin(i*TAU/4+n)), 3.6) for n in range(3)]; return g.c
def fx_lotus(i): g = Glow('Lotus'); [g.ring(C, 33, 8, .1, span=(a, a+100), seed=i) for a in np.array([0, 180])-i*7.5]; return lay(g.c, k.outline(art.turned(TOOLS['Lotus'], (k.H, k.W), C, -i*45/6., .82)))
def fx_hit(name):
    def f(i): g = Glow(name); g.star(C, 34-5*i, .4) if i < 5 else None; g.ring(C, 12+i*9, 8-1.1*i, i/6, seed=1); g.motes(C, 10+i*8, 20+i*13, 12, 4, 0); return g.c
    return f
def fx_charge(name):
    """Plays round her while attack is held: sparks fall inwards, faster and closer."""
    def f(i):
        g = Glow(name); r = np.random.default_rng(6)
        for j in range(26):
            a, u = r.uniform(0, TAU), (r.random()+i/12) % 1; d = 118*(1-u)**1.4+6; q = np.array([math.cos(a+1.6*u), math.sin(a+1.6*u)]); g.line(np.array(C)+q*d, np.array(C)+q*(d+4+13*(1-u)*u*3), 0 if u > .7 else 1 if u > .35 else 2, 2)
        g.ring(C, 104*(1-i/12)+8, 4, .5, seed=2); return g.c
    return f
def fx_summon(name):
    """Switching: the new weapon forms above her, turns once to show itself and scatters."""
    def f(i):
        s = min(1, (i+1)/5, (18-i)/6); g = Glow(name); i < 6 and g.ring(C, 20+i*11, 9-1.3*i, i/6, seed=3)
        if name == 'Bow':
            im = np.zeros((k.H, k.W, 4), np.float32); b = k.BOWART; m = b[..., 3] > 127; ys, xs = np.where(m); o = np.round(np.array(C)-[k.GRIP[0]*k.K-14, k.GRIP[1]*k.K]).astype(int); im[ys+o[1], xs+o[0]] = b[ys, xs]; im = k.outline(im)
        else: d = {'Blade': 135, 'Lotus': 0}[name]; mid = {'Blade': 54, 'Lotus': 0}[name]; turn = 8*i if name == 'Lotus' else 5*math.sin(i*.35); im = k.outline(art.turned(TOOLS[name], (k.H, k.W), np.array(C)-k.way(d+turn)*mid, d+turn))
        im = formed(im, C, s, name, i); i in (4, 5, 6) and g.star(np.array(C)+[24, -26], 16-4*abs(i-5), .2); return lay(im, g.c)
    return f

F = FLOOR*k.K
# name: (drawing, frames, frames a second, loops)
MOVES = {'BladeA': (blade_a, 13, 30, False), 'BladeB': (blade_b, 13, 30, False), 'BladeC': (blade_c, 17, 30, False), 'BladeAir': (blade_air, 13, 30, False), 'BladeHeld': (blade_raga, 22, 30, False),
         'RunLegs': (run_legs, RUN_N, 30, True), 'BowRun': (lambda i: running(lambda: bow_air(i, HIP)), 26, 30, False), 'LotusRunA': (lambda i: running(lambda: fling(i)), 11, 30, False), 'LotusRunB': (lambda i: running(lambda: fling(i, True)), 11, 30, False),
         'BowAir': (bow_air, 26, 30, False), 'BowHeld': (vajra, 23, 30, False),
         'LotusA': (fling, 11, 30, False), 'LotusB': (lambda i: fling(i, True), 11, 30, False), 'LotusAir': (lambda i: fling(i, False, 1), 11, 30, False), 'LotusHeld': (wheel, 21, 30, False)}
EFFECTS = {'Arrow': (fx_arrow, 3, 20, True), 'Vajra': (fx_vajra, 4, 20, True), 'Wave': (fx_wave, 4, 16, True), 'Petal': (fx_lotus, 6, 30, True)}
for n in LIGHT: EFFECTS['Hit'+n] = (fx_hit(n), 6, 24, False); EFFECTS['Charge'+n] = (fx_charge(n), 12, 24, True); EFFECTS['Summon'+n] = (fx_summon(n), 18, 24, False)

def prepare():
    global TOOLS
    k.prepare(); widen(); TOOLS = art.all_weapons()
def widen(): k.W, k.H = W, H
def draw(job): name, i = job; return ({**MOVES, **EFFECTS}[name][0](i)).clip(0, 255).astype(np.uint8)

# ---------- files ----------
def icon(name):
    """A 96 pixel tile for the weapon bar: the weapon on dark blue, in a gold frame with lotus-bud corners."""
    n = 96; y, x = np.mgrid[0:n, 0:n]; edge_ = np.minimum(np.minimum(x, y), np.minimum(n-1-x, n-1-y)); o = np.zeros((n, n, 4), np.float32); o[..., 3] = 255; r = np.hypot(x-48, y-48)
    o[..., :3] = np.where((r < 34)[..., None], (34,46,92), np.where(((r < 42) & ((x+y) % 2 == 0))[..., None], (28,38,78), (20,26,58))); o[edge_ < 5, :3] = (232,170,52); o[(edge_ < 5) & (x+y < n), :3] = (252,214,104); o[edge_ < 1, :3] = (60,30,14); o[edge_ == 5, :3] = (74,36,14)
    for cx, cy in ((6,6), (89,6), (6,89), (89,89)): d = np.abs(x-cx)+np.abs(y-cy); o[d < 11, :3] = (74,36,14); o[d < 9, :3] = (232,170,52); o[d < 5, :3] = np.array(LIGHT[name][1])
    if name == 'Bow': b = k.BOWART; ys, xs = np.where(b[..., 3] > 127); big = np.zeros((260, 260, 4), np.float32); big[ys-ys.min()+10, xs-xs.min()+80] = b[ys, xs]; big = Image.fromarray(k.outline(big).astype(np.uint8)).rotate(-38, Image.NEAREST); w = big.crop(big.getbbox()); w.thumbnail((74, 74), Image.BOX); w = np.asarray(w).astype(np.float32); im = np.zeros((n, n, 4), np.float32); a, c = (n-w.shape[0])//2, (n-w.shape[1])//2; im[a:a+w.shape[0], c:c+w.shape[1]] = w; im[..., 3] = (im[..., 3] > 100)*255
    else: d, at, s = {'Blade': (135, (31, 65), .44), 'Lotus': (0, (48, 48), 1.0)}[name]; im = k.outline(art.turned(TOOLS[name], (n, n), at, d, s))
    return lay(o, im).clip(0, 255).astype(np.uint8)

def owner(name):
    """The weapon that a move or effect belongs to, by its name."""
    return {'RunLegs': 'Bow', 'Arrow': 'Bow', 'Vajra': 'Bow', 'Wave': 'Blade', 'Petal': 'Lotus'}.get(name) or next(w for w in LIGHT if w in name)
