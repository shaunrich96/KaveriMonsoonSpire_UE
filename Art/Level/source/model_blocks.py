"""The blocks and the traps of a place, side by side on one strip. What they are made of is each place's STYLE."""
from model_parts import *
import model_parts as parts

BLOCKS = {}                                                                # name: (left, right, bottom, top, and the point where it is held)
IRON = mat('iron', (206, 206, 220), (120, 116, 140), 6, rough=.45, metal=.35); PETAL = mat('petal', (206, 150, 104), (150, 92, 72), 6)
DEFAULT = dict(body='stone', stone=GRAN, stone2=GRAN2, edge='petals', trim=GRAN, bead=PETAL, stud=BRASS, metal=IRON, ring=BRASS, wood=TEAK, wood2=DTEAK, ledge='cloth', spikes='iron', crusher='block', raft='wheels', crumble='planks', leaf=LEAF, glow=None)
S = {}

def stones(x, z1, z0, v, face=0.):
    """Rough-cut stone a block wide, from z1 down to z0. Every second course has a stone across the joint that is the same in all pictures, so they fit together in any order"""
    z = z1; c = 0; r = random.Random(v*77)
    while z > z0+.01:
        h = (.3, .2, .28, .22)[c % 4]; cuts = [(0, .46), (.46, 1)] if c % 2 == 0 else [(.22, .78), (.78, 1.22)]
        if c % 2 == 0 and v % 3 == 1: cuts = [(0, .62), (.62, 1)]
        for a, b in cuts:
            same = b > 1; q = random.Random(c % 4) if same else r; out = q.uniform(-.035, .02); o = box(x+a+.008, x+b-.008, face+out, face+.5, z-h+.008, z-.008, S['stone'] if q.random() < .5 else S['stone2'], .035); o.pass_index = q.randrange(1, 900)
        z -= h; c += 1
    box(x-.02, x+1.02, face+.08, face+.6, z0, z1, S['glow'] or DARK, 0)

def clods(x, z1, z0, v, face=0.):
    """Earth: soil with lumps, pebbles and a few roots. The lumps on the joints are the same in all pictures"""
    n = 4; seam = lambda row, i: i == 0 and row % 2 == 0 or row % n == 0
    for row in range(math.floor(z0*n), math.ceil(z1*n)+1):
        for i in range(n):
            q = random.Random((i*7+row % n*31+5) if seam(row, i) else (v*977+row*13+i)); k = q.random(); free = not seam(row, i)
            if k > (.62 if seam(row, i) else .80): continue
            m = S['stone'] if k < .34 else S['stone2'] if k < .62 else S.get('pebble', S['stone2']); s = q.uniform(.09, .19) if k < .62 else q.uniform(.05, .12); X = x+(i+(row % 2)*.5+q.uniform(-.35, .35)*free)/n; Z = (row+q.uniform(-.35, .35)*free)/n
            o = rock(X, face+.12, Z, s, m, q.randrange(999), q.uniform(.55, .8), q.uniform(1., 1.5)); o.location[2] = Z; o.pass_index = q.randrange(1, 900)
    r = random.Random(v); o = box(x, x+1, face+.08, face+.6, z0, z1, S['stone2'], 0); o.pass_index = 7
    for i in range(3 if v % 3 == 1 else 1): a = r.uniform(.25, .75); l = r.uniform(.3, .8); limb([(x+a+.07*math.sin(t*6+v+i), face+.03, z1-.1-t) for t in np.linspace(0, l, 9)], .03, .008, S['wood2'], 6)

def body(*a): (clods if S['body'] == 'earth' else stones)(*a)

def turf(x, v, y1=1.12):
    """Grass on top, hanging over the edge"""
    r = random.Random(v*5+1); box(x, x+1, .0, y1, -.16, -.01, S['leaf'], 0); m2 = S.get('leaf2', S['leaf'])
    for i in range(26): y = r.uniform(.02, y1-.1); blades(x+r.uniform(.02, .98), y, -.03, 5, r.uniform(.1, .16), m2 if i % 3 == 0 else S['leaf'], .08, v*100+i, .022, .7)
    for i in range(15):                                                    # over the edge; those next to a joint are the same everywhere
        q = random.Random(i) if i in (0, 14) else r; l = q.uniform(.14, .36); c = x+(i+.5)/15; w = .045
        sheet(lambda a, t: (c+(a-.5)*2*w*(1-t**2*.9)+.03*math.sin(t*3+i), .03-.09*math.sin(min(1, t*3)*math.pi/2), .02-l*max(0, t-.12)), 2, 6, m2 if i % 4 == 0 else S['leaf'], .01)

def slabs(x, v, thick=.1):
    r = random.Random(v*5+1); y = 0.
    for d, cut in ((.34, .55), (.36, .3), (.42, .7)):
        for a, b in ((0, cut), (cut, 1)): o = box(x+a+.006, x+b-.006, y+.006, y+d-.006, -thick, r.uniform(-.006, .006), S['trim'] if r.random() < .6 else S['stone'], .02); o.pass_index = r.randrange(1, 900)
        y += d

def top(x, v, ledge=False):
    """What she walks on: it reaches back, and has an edge in the manner of the place"""
    e = S['edge']; r = random.Random(v*9)
    if e == 'grass': return turf(x, v)
    if e == 'planks':
        for i in range(4): y = i*.28; c = (.5, .25, .7, .4)[(i+v) % 4]; [box(x+a+.004, x+b-.004, y+.005, y+.275, -.1, r.uniform(-.006, .004), S['wood'] if (i+k+v) % 3 else S['wood2'], .015) for k, (a, b) in enumerate(((0, c), (c, 1)))]
        box(x, x+1, -.05, .1, -.13, 0, S['wood'], .02)
        if ledge: return
        box(x, x+1, -.02, .1, -.4, -.13, S['wood2'], .01); box(x, x+1, -.05, .1, -.46, -.4, S['wood'], .01)
        for i in range(4): q = x+(i+.5)/4; o = box(q-.07, q+.07, -.05, 0, -.335, -.195, S['wood'], .02); o.rotation_euler = (0, math.pi/4, 0); ball(.035, S['stud'], (q, -.06, -.265), n=6); ball(.024, S['stud'], (q+.125, -.03, -.265), n=5)
        return
    slabs(x, v); box(x, x+1, -.05, .1, -.12, 0, S['trim'], .02)
    if ledge: return
    if e == 'rough':                                                       # broken slabs with something shining between them
        for i in range(4): q = x+(i+.5)/4; h = random.Random(i+v*(0 < i < 3)).uniform(.12, .3); box(q-.12, q+.12, -.06-.03*(i % 2), .1, -.12-h, -.06, S['trim'], .04)
        for i in range(2): crystal(x+.25+i*.5+r.uniform(-.1, .1), -.05, -.2, .17, S['bead'], v*3+i, 3, .8)
        return
    for i in range(5): q = x+(i+.5)/5; lathe([(.02, -.09), (.075, -.04), (.1, .02), (.095, .06)], S['bead'], (q, -.0, -.2), 10); box(q-.02, q+.02, -.06, 0, -.24, -.12, S['stud'], .005)
    box(x, x+1, -.03, .1, -.33, -.27, S['trim'], .01)
    if e == 'moss':
        for i in range(9): q = random.Random(i) if i in (0, 8) else r; c = x+(i+.5)/9; l = q.uniform(.1, .42) if q.random() < .7 else .05; foliage([(c, -.05, -t, .05, 7) for t in np.arange(.02, l, .08)], S['leaf'], .09, v*50+i, .9)

def under(x, v):
    """The underside of a platform that hangs free"""
    k = S['ledge']; r = random.Random(v*3); wood, dark = S['wood'], S['wood2']
    if k == 'cloth':
        box(x, x+1, .02, .9, -.3, -.12, wood, .02); box(x, x+1, -.03, .1, -.36, -.28, dark, .01)
        for i in range(4): p = x+(i+.5)/4; box(p-.05, p+.05, -.05, .9, -.25, -.15, dark, .01)
        A, B = map(cloth, S.get('cloths', (CLOTHS[0], CLOTHS[2]))[v-1]); [sheet(lambda u, w, i=i: (x+(i+u)/4, .03-.05*math.sin(u*math.pi)-.02*w, -.34-w*(.36+.12*math.sin(math.pi*u))), 8, 6, B if i % 2 else A, .015) for i in range(4)]
        for i in range(12): ball(.034, GOLDF if i % 2 else ORANGE, (x+(i+.5)/12, -.05, -.37-.05*math.sin(math.pi*((i+.5)/12))), n=5)
    elif k == 'root':                                                      # a fallen trunk with roots hanging from it
        for a, (y, z, q) in enumerate(((.25, -.3, .25), (.6, -.26, .22))): lathe([(q, 0), (q, 1)], wood, (x, y, z), 14).rotation_euler = (0, math.radians(90), 0)
        for i in range(7): c = x+(i+.5)/7; l = r.uniform(.15, .42); limb([(c+.04*math.sin(t*6+i), .1, -.42-t) for t in np.linspace(0, l, 5)], .025, .006, dark, 5)
        for i in range(5): c = x+(i+.5)/5; limb([(c-.12, .02, -.12), (c-.02, -.02, -.3), (c+.06, .08, -.5)], .03, .02, dark, 6)
    elif k == 'bamboo':
        for j in range(3):
            q = lathe([(.085, 0), (.085, .32), (.1, .335), (.085, .35), (.085, .82), (.1, .835), (.085, .85), (.085, 1)], S['pole'], (x, .1+j*.03, -.21-j*.17), 12); q.rotation_euler = (0, math.radians(90), 0)
        for c in (.2, .75): tube([(x+c+.02*(i % 2), .02-.03, -.12-.42*i/6) for i in range(7)], .035, JUTE); tube([(x+c+.04, .0, -.5), (x+c+.09, .0, -.68)], .015, JUTE)
    elif k == 'brackets':
        box(x, x+1, .02, .9, -.34, -.12, dark, .02); box(x, x+1, -.03, .1, -.4, -.34, wood, .01)
        for i in range(3):
            c = x+(i+.5)/3; box(c-.06, c+.06, -.04, .5, -.52, -.4, wood, .02); box(c-.045, c+.045, .02, .4, -.62, -.52, dark, .02); ball(.06, S['stud'], (c, .0, -.68), 1.3, 8)
        for i in range(6): ball(.028, S['stud'], (x+(i+.5)/6, -.0, -.23), n=5)
    elif k == 'corbels':
        for i, (z, y) in enumerate(((-.12, .02), (-.3, .1), (-.46, .2))): o = box(x, x+1, y, .9, z-.17, z, S['stone'] if i % 2 else S['stone2'], .02)
        for i in range(4): c = x+(i+.5)/4; box(c-.075, c+.075, -.02, .3, -.32, -.16, S['trim'], .03); lathe([(.01, -.14), (.05, -.09), (.075, 0), (.06, .04)], S['bead'], (c, .06, -.36), 10)
        if S['edge'] == 'moss': foliage([(x+r.random(), .0, -.15-t*.5, .06, 6) for t in np.linspace(0, 1, 12)], S['leaf'], .1, v, .9)
    else:                                                                  # rock, broken off below
        for i in range(9): c = random.Random(i) if i in (0, 8) else r; h = c.uniform(.2, .62)*(1 if i % 2 else .7); o = lathe([(.02, -h), (.08, -h*.5), (.15, 0), (.15, .1)], S['stone'] if i % 2 else S['stone2'], (x+i/8, .1+c.uniform(0, .1), -.16), 6, False)
        crystal(x+.5, .02, -.25, .24, S['bead'], v, 4, .9)

def spikes(x, z, back=0.):
    m, g = S['metal'], S['ring']; k = S['spikes']; box(x, x+1, back-.1, back+.3, z-.02, z+.1, m if k in ('iron', 'brass') else S['wood2'] if k != 'crystal' else S['stone'], .01)
    for i, (h, l) in enumerate(((.8, 0), (1.0, .03), (.86, -.03), (1.05, .02), (.78, -.02))):
        q = x+.1+i*.2; y = back+(.16 if i % 2 else 0)
        if k == 'iron': lathe([(.075, 0), (.07, h*.55), (.085, h*.57), (.085, h*.61), (.06, h*.63), (.045, h*.8), (.004, h)], m, (q, y, z), 10); lathe([(.09, 0), (.09, .035)], g, (q, y, z+h*.565), 10)
        elif k == 'brass': lathe([(.06, 0), (.045, h*.35), (.09, h*.42), (.09, h*.5), (.045, h*.56), (.075, h*.64), (.05, h*.8), (.004, h)], m, (q, y, z), 12)
        elif k == 'bamboo':
            lathe([(.075, 0), (.075, h*.28), (.09, h*.3), (.075, h*.32), (.072, h*.6), (.088, h*.62), (.072, h*.64)], m, (q, y, z), 12); o = lathe([(.072, 0), (.06, h*.1), (.004, h*.36)], S.get('cut', CREAM), (q, y, z+h*.64), 12); o.location[0] -= .01
        elif k == 'thorn': limb([(q-l*3, y, z), (q+l, y, z+h*.4), (q+l*2.5, y, z+h*.75), (q+l*5, y, z+h)], .1, .004, m, 9, .08, i); [limb([(q+a*.05, y-.04, z+h*c), (q+a*.17, y-.05, z+h*c+.1)], .035, .003, m, 6) for a, c in ((-1, .3), (1, .5))]
        else:                                                              # needles of crystal
            o = lathe([(.075, 0), (.088, h*.62), (.004, h)], m, (q, y, z), 5, False); o.rotation_euler = (0, l*3, i*.7); o = lathe([(.05, 0), (.055, h*.26), (.004, h*.42)], S['bead'], (q+.09, y-.06, z), 5, False); o.rotation_euler = (0, .22, i)

def crescent(c):
    outer = [(.7*math.cos(a), .7*math.sin(a)) for a in np.linspace(math.radians(190), math.radians(350), 24)]; P = outer+[(.62*math.cos(a), .18+.62*math.sin(a)*.8) for a in np.linspace(math.radians(350), math.radians(190), 24)]; k = len(P); m = S['metal'] if S['spikes'] in ('iron', 'crystal') else IRON
    obj([(a, y, b) for y in (-.05, .05) for a, b in P], [tuple(range(k)), tuple(range(k, 2*k))]+[(i, (i+1) % k, k+(i+1) % k, k+i) for i in range(k)], m, c, bevel=.03); x = c[0]; box(x-.07, x+.07, -.05, .05, -.95, -.05, S['ring'], .02); ball(.17, S['ring'], c, n=14); ball(.07, S.get('gem') or mat('ruby', (190, 30, 50), (120, 10, 30), 4, rough=.2), (x, -.17, c[2]))

def crusher(x):
    m, g = S['metal'], S['ring']; k = S['crusher']
    if k == 'coconuts':                                                    # a crate of them under a lid of planks
        [box(x+.02+i*.25, x+.24+i*.25, -.02, .94, -.1, 0, S['wood'] if i % 2 else S['wood2'], .015) for i in range(6)]; r = random.Random(2)
        for row, n in enumerate((5, 4, 3)): [ball(.19, S['leaf'] if r.random() < .45 else S.get('nut', CLAY), (x+.75+(i-(n-1)/2)*.29, .1+.05*(i % 2), -.28-row*.27), 1.05, 10) for i in range(n)]
        for a in range(5): tube([(x+.06+a*.345, -.1, -.1), (x+.1+a*.32, -.13, -.45), (x+.75+(a-2)*.18, -.1, -.96)], .02, JUTE)
        for z, w in ((-.4, .7), (-.68, .56)): tube([(x+.75+w*math.cos(t), .1-.24*math.sin(t), z) for t in np.linspace(0, math.pi, 12)], .02, JUTE)
        spk = [(x+.35+i*.4, -.98+(.08 if i != 1 else 0)) for i in range(3)]; [lathe([(.07, 0), (.004, .32)], m, (q, .1, z), 8).__setattr__('rotation_euler', (math.pi, 0, 0)) for q, z in spk]; return
    a, b = (S['wood'], S['wood2']) if k == 'press' else (S['trim'], S['stone'])
    if k == 'press': [box(x+.03+i*.24, x+.265+i*.24, 0, .9, -.92, -.03, a if i % 2 else b, .02) for i in range(6)]
    else: box(x+.03, x+1.47, 0, .9, -.92, -.03, a, .05); box(x+.12, x+1.38, -.02, .5, -.68, -.22, b, .02)
    [box(x, x+1.5, -.04, .94, z-.14, z, g, .02) for z in (-.02, -.76)]
    for i in range(5): ball(.055, g, (x+.15+i*.3, -.04, -.45)); lathe([(.12, 0), (.1, .06), (.004, .36)], m, (x+.15+i*.3, .15, -.92), 10).rotation_euler = (math.pi, 0, 0)
    lathe([(.3, 0), (.3, .04), (.2, .06), (.24, .09), (.05, .12)], g, (x+.75, -.0, -.47), 16).rotation_euler = (math.radians(90), 0, 0)
    if S['glow']: ball(.13, S['bead'], (x+.75, -.1, -.47), .8)

def raft(x):
    a, b = S['wood'], S['wood2']; k = S['raft']
    if k == 'logs':
        for i in range(8): q = lathe([(.115, 0), (.12, .3), (.11, .55)], a if i % 3 else b, (x+.125+i*.25, -.02, -.12), 12); q.rotation_euler = (math.radians(-90), 0, 0)
        for z in (-.27, -.33): tube([(x+.03, -.02, z), (x+1.97, -.02, z)], .045, b)
        [tube([(x+.25*i+.05, -.08, -.05), (x+.25*i+.2, -.1, -.33)], .018, JUTE) for i in range(8)]; foliage([(x+q, -.05, -.38-t, .06, 7) for q in (.3, .9, 1.5, 1.8) for t in (0, .1, .2)], S['leaf'], .1, 3, .9); return
    if k == 'slab':
        for i in range(2): box(x+i+.005, x+i+.995, 0, .5, -.13, 0, S['trim'], .02)
        box(x+.06, x+1.94, .02, .5, -.3, -.13, S['stone'], .02); box(x, x+2, -.03, .1, -.17, -.1, S['ring'], .01)
        for i in range(8): lathe([(.01, -.1), (.07, -.03), (.09, .04)], S['bead'], (x+.125+i*.25, .0, -.24), 8)
        o = lathe([(.02, -.46), (.12, -.36), (.4, -.2), (.7, -.04), (.8, 0)], S['stone2'], (x+1, .3, -.28), 12, False); o.scale = (1.1, .5, 1); ball(.09, S['ring'], (x+1, .1, -.66), n=8); return
    for i in range(8): box(x+i*.25+.01, x+i*.25+.24, 0, .5, -.1, R.uniform(-.008, .008), a if i % 3 else b, .015)
    if k == 'boat':                                                        # a hull of sewn planks under the deck
        for j in range(4): e = .03+j*.05+j*j*.03; o = sheet(lambda u, w: (x+e+(2-2*e)*u, .0+.1*(2*u-1)**2+.04*j, -.1-.11*j-.11*w+.05*(2*u-1)**4), 16, 1, a if j % 2 else b, .03)
        [ball(.02, JUTE, (x+.15+i*.17, -.01+.04*j, -.2-.11*j), n=4) for i in range(11) for j in range(3) if .1+j*.09 < i*.17 < 1.75-j*.1]; box(x, x+2, -.03, .1, -.15, -.09, S['ring'], .01); return
    if k == 'cart': box(x+.1, x+1.9, .0, .5, -.42, -.1, mat('cartside', (112, 116, 130), (64, 62, 78), 6, metal=.3), .02); [box(x+.06, x+1.94, -.03, .1, z-.06, z, S['metal'] if S['spikes'] == 'iron' else IRON, .01) for z in (-.1, -.38)]; [ball(.028, IRON, (x+.2+i*.2, -.02, -.25), n=5) for i in range(9)]
    else: box(x+.1, x+1.9, .0, .1, -.24, -.1, b, .02); [box(x+q, x+q+.12, -.02, .5, -.32, -.1, S['ring'], .02) for q in (.12, 1.76)]
    for cx in (.5, 1.5):
        lathe([(.24, 0), (.27, .02), (.27, .08), (.24, .1)], b if k != 'cart' else IRON, (x+cx, .02-.04*(k == 'cart'), -.46), 20).rotation_euler = (math.radians(90), 0, 0); lathe([(.07, 0), (.05, .1), (.02, .12)], S['ring'], (x+cx, -.09, -.46), 10).rotation_euler = (math.radians(90), 0, 0)
        for i in range(6): q = i*math.pi/6; tube([(x+cx-.24*math.cos(q), -.09-.04*(k == 'cart'), -.46-.24*math.sin(q)), (x+cx+.24*math.cos(q), -.09-.04*(k == 'cart'), -.46+.24*math.sin(q))], .018, S['ring'])

def crumble(x):
    r = random.Random(3)
    if S['crumble'] == 'slab':                                             # cracked stone
        for a, b, t in ((0, .28, .02), (.28, .55, -.02), (.55, .8, .03), (.8, 1, -.01)): o = box(x+a+.014, x+b-.014, 0, .5, -.2, 0, S['trim'] if t > 0 else S['stone'], .03); o.rotation_euler = (0, t*2, 0)
        for i in range(7): rock(x+.08+i*.14, .1, -.22-r.uniform(.05, .22), r.uniform(.05, .1), S['stone2'], i)
        return
    for i in range(4): o = box(x+i*.25+.012, x+i*.25+.238, 0, .5, -.12, r.uniform(-.03, .01), S.get('weak', WICKER), .02); o.rotation_euler = (0, r.uniform(-.05, .05), 0)
    for i in range(4): box(x+i*.25+.05, x+i*.25+.19, .02, .1, -.12-r.uniform(.12, .36), -.1, S['wood'], .02)
    tube([(x, .0, -.17), (x+1, .0, -.2)], .025, JUTE); tube([(x+.02, -.02, -.05), (x+.24, -.02, -.24)], .025, JUTE)

def strip(style):
    S.update(DEFAULT); S.update(style); X = [2.]; up = .34 if S['edge'] == 'grass' else .22; hold = (.5, (up+.5)/(1+up))
    def add(name, w, z0, z1, held, gap=2.6): x = X[0]; BLOCKS[name] = (x, x+w, z0, z1, *held); X[0] += w+gap; return x
    for v in (1, 2, 3): x = add('Floor%d' % v, 1, -1, up, hold); [(top(x+n, v), body(x+n, 0 if S['body'] == 'earth' else -.32, -1.07, v)) for n in (-1, 0, 1)]
    for v in (1, 2, 3): x = add('Wall%d' % v, 1, -1, 0, (.5, .5)); [body(x+n, 1, -2, v+3) for n in (-1, 0, 1)]
    for v in (1, 2, 3): x = add('Ground%d' % v, 1, -4, 0, (.5, 0)); [body(x+n, 1, -5, v+6) for n in (-1, 0, 1)]
    for v in (1, 2): x = add('Ledge%d' % v, 1, -1, up, hold); [(top(x+n, v+4, True), under(x+n, v)) for n in (-1, 0, 1)]
    x = add('Pit', 1, -6, .22, (.5, .22/6.22))
    for n in (-1, 0, 1): body(x+n, 0, -2.0, 21, 1.0); body(x+n, -2.0, -6.2, 22, 0.); box(x+n, x+n+1, 1.0, 1.4, -.1, 0, S['trim'], .02); box(x+n, x+n+1, 0, 1.1, -2.1, -2.0, S['stone2'], .02)
    x = add('Spikes', 1, 0, 1.12, (.5, 1)); spikes(x, 0)
    crusher(add('Crusher', 1.5, -1.3, .02, (.5, .5))); raft(add('Raft', 2, -.76, .1, (.5, .1/.86))); crumble(add('Crumble', 1, -.56, .1, (.5, .1/.66)))
    x = add('Blade', 1.5, -1.5, 0, (.5, .5)); crescent((x+.75, 0, -.75))
    x = add('Chain', .14, -.48, 0, (.5, 0)); [obj(*ring(.055, .1), S['ring'], (x+.07, 0, -.12-i*.24), True) for i in range(2)]
    x = add('Jet', .84, 0, .46, (.5, 1)); lathe([(.36, 0), (.4, .08), (.3, .13), (.2, .2), (.24, .28), (.36, .36), (.38, .42), (.28, .42), (.2, .3)], S['ring'], (x+.42, .3, 0), 20)
    x = add('Mass', 8, -7.5, 0, (.5, .5), 3); [body(x+i, 1, -8, 30+i) for i in range(-1, 9)]
    return X[0]

def ring(r, h):
    v, f = [], []
    for i in range(16):
        a = 2*math.pi*i/16; c = Vector((r*math.cos(a), 0, h*math.sin(a))); d = Vector((math.cos(a), 0, math.sin(a)))
        for k in range(6): b = 2*math.pi*k/6; v.append(c+d*.022*math.cos(b)+Vector((0, .022*math.sin(b), 0)))
    return v, [(i*6+k, i*6+(k+1) % 6, (i+1) % 16*6+(k+1) % 6, (i+1) % 16*6+k) for i in range(16) for k in range(6)]
