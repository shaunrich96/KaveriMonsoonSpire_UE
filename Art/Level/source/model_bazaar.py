"""The spice market at dusk: open shops in the near row, tall houses behind them, and the town with its temple towers."""
from model_parts import *

def shop(x, w, goods, cover, floors=2, wall=None, lit=True, tall=2.15, rise=1.05):
    """A shop open to the street: a stone plinth, carved posts, shelves in the lamplight, and a storey above"""
    wall = wall or PLASTER; a, b = x, x+w; Y = 1.0; D = 2.5
    box(a-.06, b+.06, Y-.3, Y+D, 0, .3, STONE); box(a-.12, b+.12, Y-.36, Y+D, .3, .4, GRAN); box(a+w*.36, a+w*.64, Y-.68, Y-.3, 0, .2, GRAN)
    H = 3.0; box(a, b, Y+D-.1, Y+D, .4, H, wall)
    for s in (a, b-.12): box(s, s+.12, Y+.5, Y+D, .4, H, wall)
    box(a, b, Y, Y+D, H, H+.14, DTEAK)
    for i in range(int(w/.5)+1): box(a+i*w/int(w/.5)-.04, a+i*w/int(w/.5)+.04, Y-.22, Y+D, H-.12, H, TEAK)
    posts = [a+.12, b-.12]+([a+w/2] if w > 4.4 else [])
    for p in posts: post(p, Y, .4, H-.12)
    for s in range(3):                                                     # shelves along the back wall
        z = .95+s*.6; box(a+.15, b-.15, Y+D-.55, Y+D-.1, z, z+.06, TEAK); q = a+.4
        while q < b-.35:
            r = R.uniform(.12, .17); kind = goods if R.random() < .75 else R.choice('bcj')
            if kind == 'f': bolts(q-.12, Y+D-.35, z+.06, 1, .4); q += .52; continue
            pot((q, Y+D-.32, z+.06), r, {'b': BRASS, 'c': CLAY, 'j': CREAM, 's': CLAY}.get(kind, BRASS)); q += r*2+R.uniform(.05, .2)
    lo, hi = a+.45, b-.45; box(lo, hi, Y+.62, Y+1.2, .4, .92, DTEAK); box(lo-.05, hi+.05, Y+.55, Y+1.25, .92, 1.0, TEAK)      # the counter, with panels
    for i in range(int((hi-lo)/.55)): q = lo+(i+.5)*(hi-lo)/int((hi-lo)/.55); box(q-.2, q+.2, Y+.58, Y+.64, .5, .84, TEAK)
    q = lo+.25; k = R.randrange(7)
    while q < hi-.1:
        if goods == 's': basket((q, Y+.88, 1.0), .22, k); q += .52
        elif goods == 'b': pot((q, Y+.88, 1.0), R.uniform(.16, .24)); q += .5
        elif goods == 'f': bolts(q-.2, Y+.88, 1.0, 1, .42); q += .5
        elif goods == 'c': pot((q, Y+.88, 1.0), R.uniform(.15, .23), CLAY); q += .48
        else: heap((q, Y+.88, 1.0), .22, ORANGE if k % 2 else GOLDF, .24); q += .5
        k += 1
    q = a+.3; k = R.randrange(7)
    while q < b-.2:                                                        # what stands on the plinth and in the street
        if abs(q-(a+w/2)) > w*.17:
            if goods in 'sg': sack((q, Y-.02, .4), .24, k)
            elif goods == 'b': pot((q, Y-.05, .4), R.uniform(.2, .3))
            elif goods == 'c': pot((q, Y-.05, .4), R.uniform(.2, .32), CLAY)
            else: basket((q, Y-.05, .4), .25, k)
        q += .56; k += 1
    if cover == 'roof': roof(a-.25, b+.25, Y-.95, Y+.15, H-.25, H+.55)
    else: awning(a-.1, b+.1, Y-1.05, Y+.0, H-.42, H+.18, CLOTHS[cover]); [tube([(p, Y-1.02, H-.44), (p, Y, H-1.0)], .025, TEAK) for p in (a, b)]
    if lit:
        for p in ([a+w*.3, a+w*.72] if w > 4 else [a+w/2]): oil_lamp((p, Y+.25, 2.2), .72, 70)
        lamp((x+w/2, Y+1.6, 2.5), 190, (1, .62, .3), .3)
    garland(posts[0], posts[1], Y-.12, H-.34, .22)
    for p in posts[:2]: strings(p+.14, Y-.12, H-.42, .75)
    z = H+.14
    if floors > 1:
        T = z+tall; F = Y+.35; box(a, b, F, Y+D, z, T, wall); box(a-.05, b+.05, F-.05, F+.1, z+.32, z+.4, GRAN); n = max(2, int(w/1.35))
        for i in range(n): window(a+(i+.5)*w/n, F-.02, z+.72, lit=(i+int(x)) % 3 != 0)
        if cover != 'roof' and w > 3.6:                                     # a balcony on brackets
            box(a+.2, b-.2, Y-.35, F, z+.22, z+.32, TEAK); [box(a+.25, b-.25, Y-.33, Y-.27, z+v, z+v+.06, TEAK) for v in (.5, .86)]; m = int((w-.5)/.16); [lathe([(.02, 0), (.034, .12), (.018, .22), (.034, .4), (.02, .52)], TEAK, (a+.28+i*(w-.56)/m, Y-.3, z+.34), 6) for i in range(m+1)]
            c = R.choice(CLOTHS); s = a+w*.2; sheet(lambda u, v: (s+u*.75, Y-.4+.03*math.sin(u*9), z+.95-v*.9-.03*math.sin(u*7)), 10, 6, cloth(c[0]), .02)
        roof(a-.3, b+.3, F-.65, F+1.5, T-.12, T+rise); ridge(a-.3, b+.3, F+1.5, T+rise)
    else: roof(a-.3, b+.3, Y-.6, Y+1.6, z, z+rise); ridge(a-.3, b+.3, Y+1.6, z+rise)

def near():
    X = 0.
    shop(.3, 4.7, 's', 0, 1, rise=1.0); shop(5.6, 3.3, 'b', 'roof', 2, BLUEP, tall=2.0, rise=.8); shop(11.1, 4.6, 'f', 3, 1, rise=.9); shop(16.6, 3.3, 'c', 'roof', 1, rise=1.1); shop(21.7, 4.5, 's', 1, 2, tall=2.1, rise=.8); shop(27.4, 4.4, 'g', 2, 1, rise=1.0)
    banana(9.7, 1.2, 0); banana(20.4, 1.3, 0); sack((10.15, .75, 0), .3, 0); sack((20.7, .7, 0), .32, 1); coconut_heap(31.6, 1.2, 0); pot((9.35, .7, 0), .3); pot((15.75, .5, 0), .26, CLAY)
    basket((25.9, .5, 0), .3, 4)
    # lines of flags and lamps from house to house, and flowers at the eaves
    for a, b, z, y in ((8.9, 21.5, 5.6, .6), (-6.8, 5.6, 5.5, .6), (26.2, 38.6, 5.5, .6)):
        P = [(a+(b-a)*t/20, y, z-.065*(b-a)*4*(t/20)*(1-t/20)) for t in range(21)]; tube(P, .014, DARK); n = max(1, int((b-a)/1.7))
        for i in range(n): k = P[round((i+.5)*20/n)]; oil_lamp((k[0], k[1], k[2]-.62), .6, 34)
        for i in range(int((b-a)/.42)):
            t = (i+.5)/int((b-a)/.42); q = a+(b-a)*t; h = z-.065*(b-a)*4*t*(1-t); sheet(lambda u, v: (q-.13+.26*u*(1-v*.25)+.13*v*.25, y+.03*math.sin(v*4+i), h-v*.34), 2, 5, cloth(CLOTHS[i % 5][(i//5) % 2]), .01)
    street(-1, 34)
def mid():
    walls = [PLASTER, BLUEP, CREAM, PLASTER, mat('rose', (188, 112, 104), (134, 72, 84), 2.2)]; x = .4
    for i, (w, h, f, y) in enumerate(((3.4, 5.4, 2, 0), (2.8, 7.4, 3, .8), (4.2, 5.0, 2, 0), (3.0, 6.6, 3, .4), (3.6, 4.8, 2, 0), (3.2, 7.8, 3, 1.), (4.0, 5.6, 2, 0), (3.1, 6.9, 3, .5))):
        house(x, w, h, y, walls[i % 5], f); x += w+(.5 if i % 3 else 1.9)
        if i % 3 == 0: palm(x-.95, 1.2, 0, R.uniform(7, 8.6), R.choice((-.7, .6)))
    street(-1, 37)
def far():
    for r in range(5):
        x = -2.+r*.7; y = r*3.6
        while x < 82: w = R.uniform(2.6, 4.6); h = R.uniform(2.6, 5.4); house(x, w, h, y, R.choice([PLASTER, CREAM, BLUEP, PLASTER]), 2 if h > 3.6 else 1, 2.2, 1.8); x += w+R.uniform(.2, 1.5)
        for i in range(5): palm(R.uniform(0, 80), y+2.6, 0, R.uniform(5, 7.5), R.choice((-.6, .6)))
    gopuram(22, 21, 10.5, 9); gopuram(61, 24, 7.6, 7)

if __name__ == '__main__': run(globals(), light=((-42, 34, 3.4, (1., .70, .44)), ((.36, .32, .66), .5)))
