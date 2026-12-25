"""The flooded ruins: a pillared hall with a water channel on its beams, half fallen, in front of a stepped temple tank and hills of boulders."""
from model_parts import *

STONEA = mat('stonea', (170, 172, 150), (92, 108, 108), 4, bump=.7); STONEB = mat('stoneb', (142, 150, 138), (76, 94, 100), 4, bump=.7); TRIMA = mat('trima', (206, 202, 168), (128, 136, 124), 5, bump=.6); MOSS = mat('moss', (98, 160, 82), (46, 104, 72), 6, rough=1, bump=1)
IVY = mat('ivy', (74, 158, 86), (30, 98, 74), 3); IVY2 = mat('ivy2', (132, 188, 92), (62, 134, 76), 3); PAD = mat('pad', (84, 168, 104), (44, 116, 88), 3, rough=.4); LOTUS = mat('lotusf', (255, 220, 226), (246, 160, 186), 5); FALLS = mat('falls', (196, 240, 246), (110, 200, 216), 5, rough=.3, glow=.3); FOAM = mat('foam', (242, 254, 255), (206, 240, 244), 4, glow=.4)
POOL = mat('pool', (44, 132, 146), (24, 92, 116), 1.5, rough=.12, bump=.2); BOULDER = mat('boulder', (190, 166, 140), (124, 112, 112), 1.2, bump=.6); STEEL = mat('steel', (196, 212, 220), (104, 124, 140), 6, rough=.4, metal=.35)
STYLE = dict(body='stone', stone=STONEA, stone2=STONEB, trim=TRIMA, edge='moss', bead=mat('beada', (120, 178, 176), (70, 124, 136), 5), leaf=IVY, ledge='corbels', spikes='iron', metal=STEEL, raft='boat', crumble='slab', ring=mat('bronze', (120, 176, 150), (150, 110, 60), 5, rough=.4, metal=.5))
RANGES_HERE = {'mid': (0, 33, -.5, 14)}

def lily(x, y, s, flower=False):
    r = random.Random(int(x*97)); a = r.uniform(0, 6)
    sheet(lambda u, v: (x+math.cos(a+.25+u*5.8)*s*v, y+math.sin(a+.25+u*5.8)*s*v*.9, .035+.03*v**4), 16, 3, PAD, .008)
    if flower:
        for ring, (n, l, up) in enumerate(((8, .2, .5), (6, .16, 1.1), (4, .12, 2.))):
            for i in range(n): b = i*2*math.pi/n+ring*.4; c, q = math.cos(b), math.sin(b); sheet(lambda u, v: (x+c*l*u-q*l*.33*math.sin(math.pi*min(1, u*.9+.1))*(v-.5)*2, y+q*l*u+c*l*.33*math.sin(math.pi*min(1, u*.9+.1))*(v-.5)*2, .09+l*up*u*(1.2-.3*u)), 5, 2, LOTUS, .006)
        ball(.05, GOLDF, (x, y, .14))

def near():
    W = 33; n = 8; d = W/n; Y = 2.1; q = random.Random(6); T = 6.3; tall = {0: 1, 1: 1, 2: 1, 3: 0, 4: 1, 5: 1, 6: .55, 7: 1}
    for i in range(n):
        x = (i+.5)*d
        def one(X, i=i):
            h = tall[i]
            if h == 1: pillar(X, Y, 0, T, .72, STONEA if i % 2 else STONEB, TRIMA)
            else:                                                          # broken off; the rest lies in the water
                H = 2.6 if h else 1.3; box(X-.5, X+.5, Y-.5, Y+.5, 0, .3, STONEA, .04); lathe([(.36, .3), (.35, H-.3), (.3, H-.1), (.1, H+.12)], STONEB, (X, Y, 0), 8, False, .02); [lathe([(.34, 0), (.35, .7), (.3, .78)], STONEA, (X+a, Y-1.1+b, .22), 10, False).__setattr__('rotation_euler', (math.radians(80), 0, c)) for a, b, c in ((1.1, .2, .8), (-1.2, .4, 2.2))]; rock(X+.7, Y-.9, -.05, .4, STONEB, i)
            foliage([(X+R.uniform(-.35, .35), Y-.42, R.uniform(.2, T*h if h else 1.2), .15, 26) for _ in range(12 if i % 2 else 5)], IVY, .15, i, .9)
        around(W, x, 2.4, one, i+1)
    for i in range(n):                                                     # the beams, and the channel that they carry
        a, b = (i+.5)*d, (i+1.5)*d; whole = tall[i] == 1 and tall[(i+1) % n] == 1
        def bay(X, i=i, whole=whole):
            if whole: spans = [(X, X+d)]
            else: spans = ([(X, X+1.35)] if tall[i] == 1 else [])+([(X+d-1.1, X+d)] if tall[(i+1) % n] == 1 else [])
            for s, e in spans:
                beam(s, e, Y-.55, Y+.6, T, T+.55, STONEB); box(s, e, Y-.7, Y+.75, T+.55, T+.75, TRIMA, .03); box(s, e, Y-.6, Y-.35, T+.75, T+1.35, STONEA, .03); box(s, e, Y-.66, Y-.3, T+1.35, T+1.5, TRIMA, .03)
                for k in range(int((e-s)/.55)): c = s+(k+.5)*.55; box(c-.17, c+.17, Y-.63, Y-.58, T+.83, T+1.26, STONEB, .02); lathe([(.24, 0), (.26, .05), (.16, .12), (.23, .22), (.15, .36), (.02, .5)], TRIMA, (c, Y-.48, T+1.5), 8) if R.random() < .8 else None
                foliage([(R.uniform(s, e), Y-.62, T+R.uniform(.6, 1.5), .22, 46) for _ in range(int((e-s)*1.6))], IVY if i % 2 else IVY2, .17, i, .6)
                for k in range(int((e-s)*.8)): vine(R.uniform(s+.1, e-.1), Y-.66, T+.7, R.uniform(.6, 2.6), IVY if k % 2 else IVY2, i*9+k, .15)
            if whole and i % 2 == 0:                                       # a spout, and the water that falls from it
                c = X+d/2; box(c-.62, c+.62, Y-1.05, Y-.4, T+.7, T+.86, TRIMA, .03); [box(c+g*.56-.08, c+g*.56+.08, Y-1.05, Y-.4, T+.8, T+1.12, TRIMA, .03) for g in (-1, 1)]; fall(c, Y-.95, T+.98, .02, .92, FALLS, FOAM, i)
        around(W, a, d+1.5, bay, i+20)
    # the hall's back row, and steps down into the water
    for i in range(n): x = (i+.05)*d; around(W, x, 1.5, lambda X: (pillar(X, Y+3.4, 0, T-1.2, .55, STONEB, STONEA) if i % 4 != 2 else lathe([(.3, 0), (.28, 1.8), (.1, 2.)], STONEB, (X, Y+3.4, 0), 8, False, .02)), i+40)
    beam(-1, 13.6, Y+3., Y+3.9, T-1.2, T-.7, STONEB); beam(17.2, 34, Y+3., Y+3.9, T-1.2, T-.7, STONEB)
    y = -.35
    for row in range(3):
        x = -1.
        while x < 34: w = R.uniform(.6, 1.1); box(x+.01, x+w-.01, y+.01, y+.42, -.25, -.02-.05*row+R.uniform(-.015, .01), STONEA if R.random() < .6 else STONEB, .03); x += w
        y += .43
    water(-1, 34, .7, 7, -.06, POOL, 3, .012)
    for i in range(46): x = q.uniform(0, W); y = q.uniform(1.1, 5); s = q.uniform(.16, .36); around(W, x, .6, lambda X: lily(X, y, s, i % 5 == 0), i)
    for i in range(16): x = (i+q.random())*W/16; y = q.uniform(.6, 1.2); s = q.randrange(99); around(W, x, 1, lambda X: (blades(X, y, -.1, 20, q.uniform(.6, 1.3), IVY2 if s % 2 else IVY, .2, s, .035, .5), foliage([(X+R.uniform(-.6, .6), .3, -.02, .14, 40) for _ in range(3)], MOSS, .07, s)), s)

def mid():
    """A stepped tank: terraces with small stairs that run down from both sides, and a pillared walk round the top"""
    W = 33; H = .95; D = 1.15
    water(-1, 34, -1, 1.2, -.05, POOL, 3, .012)
    for t in range(5):
        y = 1.2+t*D; z = t*H; box(-1, 34, y, 12, z-.2, z+H, STONEA if t % 2 else STONEB, .03); box(-1, 34, y-.06, y+.2, z+H-.14, z+H, TRIMA, .02); n = 6 if t % 2 else 6
        for i in range(n+1):
            c = (i+(.5 if t % 2 else 0))*W/n; k = 6
            for j in range(k): w = (k-j)*.3; box(c-w, c+w, y-.55+.03*j, y, z+j*H/k, z+(j+1)*H/k, TRIMA if j % 2 else STONEA, .02)
            box(c-.24, c+.24, y-.6, y, z, z+.55, STONEB, .02); box(c-.13, c+.13, y-.62, y-.5, z+.02, z+.42, DARK, 0)
    y = 1.2+5*D; z = 5*H; T = z+3.6; q = random.Random(3)
    for i in range(12):
        x = (i+.5)*W/12
        if i not in (4, 9): around(W, x, 1.3, lambda X: pillar(X, y+.5, z, T, .5, STONEB, STONEA), i)
    for a, b in ((-1, 11.6), (14., 24.8), (27.6, 34)): beam(a, b, y+.1, y+1.2, T, T+.4, STONEB); eaves(a, b, y+.1, T+.35, STONEA, .8)
    box(-1, 34, y+2.6, y+2.8, z, T-.4, STONEB, 0)
    for i in range(26): x = q.uniform(0, W); s = q.randrange(99); around(W, x, 1.4, lambda X: foliage([(X+R.uniform(-.6, .6), y-.5-R.randrange(3)*D, z-R.randrange(3)*H+.1, .32, 60) for _ in range(3)], IVY if s % 2 else IVY2, .24, s, .6), s)
    for x, s in ((13., 4), (26.3, 8)): around(W, x, 4, lambda X: (limb([(X+.3*math.sin(t*3), y+1.4, z+t*4.6) for t in np.linspace(0, 1, 8)], .3, .16, TEAK, 8, .05), [ball(.95, mat('heart', (34, 84, 62), (22, 58, 50), 4), (X+a, y+1.4, z+4.6+b)) for a, b in ((0, .5), (-1.1, 0), (1.1, .1))], foliage([(X+a, y+1.2, z+4.6+b, 1.1, 300) for a, b in ((0, .7), (-1.2, .1), (1.2, .2), (.5, 1.4))], IVY, .3, s)), s)

def far():
    q = random.Random(5); m = mat('tower', (206, 190, 166), (140, 132, 134), 3)
    for x, y, r, h in ((6, 34, 13, 17), (30, 36, 15, 14), (56, 34, 14, 19), (76, 36, 13, 15), (43, 30, 9, 10)):      # hills made of great round boulders
        for i in range(60): u = q.uniform(-1, 1); t = q.random(); k = (1-abs(u)**1.6); s = q.uniform(1.3, 3.2)*(1.1-.4*t); rock(x+u*r, y-q.uniform(0, 5)*(1-t), h*k*t*.92-1, s, BOULDER, q.randrange(999), .8, 1.25)
        for i in range(12): foliage([(x+q.uniform(-1, 1)*r*.8, y-6, h*q.uniform(.0, .45), 1.1, 60)], IVY, .7, i)
    gopuram(20, 22, 9, 8, m); gopuram(65, 25, 7, 6, m)
    for x, w in ((36, 11), (50, 8), (5, 9)):
        n = int(w/1.6); y = 14.; box(x-w/2-.4, x+w/2+.4, y-.4, y+3, -2, .9, STONEB); [pillar(x-w/2+i*w/n, y, .9, 4.2, .5, m, m) for i in range(n+1)]; beam(x-w/2-.4, x+w/2+.4, y-.4, y+2.5, 4.2, 4.7, m); eaves(x-w/2-.4, x+w/2+.4, y-.4, 4.7, m, .9); box(x-w/2, x+w/2, y+2, y+2.2, .9, 4.2, DARK, 0)
    for i in range(70): x = q.uniform(-1, 81); y = q.uniform(6, 20); s = q.uniform(.8, 1.7); ball(s*.8, IVY, (x, y+.3, s*.5), .9, 8); foliage([(x, y, s*.6, s, 120)], IVY if i % 3 else IVY2, .5, i, .2)
    water(-2, 82, -8, 13, -.4, POOL, 3, .03)

if __name__ == '__main__': run(globals(), ((-38, 46, 3.3, (1., .95, .84)), ((.44, .66, .86), .7)), STYLE)
