"""Draws the bosses of levels 11 to 50 and packs their sheets. Two rule each group of ten levels.

Needs numpy, scipy and pillow. Run: python3 draw_great_beasts.py [Crocodile Makara ...]
"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'Enemies', 'source'))
from figure_kit import *
from draw_beasts import HIDE, ORANGE, SEA
OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = 9                                                       # the frame on which an attack lands: 0.6 s in, as AttackWindupTime in KaveriBoss.h

class Boss(Creature):
    """Every boss has the same six moves. A move is a wind-up, w, that peaks on frame 6 and a blow, s, that lands on frame 9"""
    frames = {'Idle': 12, 'Strike': 14, 'Slam': 14, 'Cast': 14, 'Rage': 8, 'Defeat': 12}; fps = dict.fromkeys(frames, 15); chunk = 9; pixel = 3        # units for each pixel: one less than the enemies, or they would not fit on the screen
    def blow(self, i): return {'w': keys(i, (0, 0), (6, 1), (8, .3), (9, 0)), 's': keys(i, (0, 0), (6, 0), (9, 1), (11, .9), (13, 0))}
    def strike(self, i, n): return self.pose(TAU * i / n, 'Strike', **self.blow(i))
    def slam(self, i, n): return self.pose(TAU * i / n, 'Slam', **self.blow(i))
    def cast(self, i, n): return self.pose(TAU * i / n, 'Cast', **self.blow(i))
    def rage(self, i, n): f = self.pose(TAU * i / n, 'Rage', w=.8 + .2 * sin(TAU * i / n), shake=(-1) ** i); f.flash((255, 214, 150), .1 + .1 * (i % 2)); return f
    def defeat(self, i, n):
        t = i / (n - 1) * .97; f = self.pose(0, 'Defeat', w=min(1, t * 3)); f.flash(k=(.8, .1, .5, 0)[i] if i < 4 else 0); return crumble(f.image(), max(0, t - .22) / .78, 5, self.chunk, 90, 40, (f.ox, f.oy))
def spiral(c, r, turns, a0=0, way=1, n=26): return [(c[0] + r * (1 - k / n * .88) * cos(a0 + way * TAU * turns * k / n), c[1] + r * (1 - k / n * .88) * sin(a0 + way * TAU * turns * k / n)) for k in range(n + 1)]
def fig_scales(f, size, k=.12): u, v = (f.x + f.y) / size, (f.x - f.y) / size; return k * (((np.floor(u) + np.floor(v)) % 2) - .5)

CROC = ramp('1c2a4c 2f5555 55804f 92ad5a d8dc8c'); BELLY = ramp('6b5a78 b59a86 e6d3a0 fbf0cc ffffff')
class Crocodile(Boss):
    """Old Mudjaw. Three harpoons are still in his back, and he wears the bell of a boat he sank"""
    name = 'Crocodile'; cell = (250, 140); pivot = (122, 126)
    def pose(self, t=0, move='Idle', w=0., s=0., shake=0):
        f = self.fig(); st, sl, ca = move == 'Strike', move == 'Slam', move == 'Cast'; rage = move == 'Rage'; dead = move == 'Defeat'; G = CROC
        back = 9 * w * st - 16 * s * st; y = -25 + 1.2 * sin(t) - 5 * w * sl + 3 * s * sl + 7 * w * dead; P = At(back + shake * 2, y, 3 * w * sl + 2 * s * st)
        up = sl * (w * 1.1 - s * .55); tail = [P(30, 0), P(52, 5 - up * 14), P(70, 13 - up * 40 + 2 * sin(t)), P(84, 17 - up * 74 + 3 * sin(t + 1)), P(98 - up * 14, 18 - up * 88 + 3 * sin(t + 2))]; q = [(x, min(yy, -13 + 11 * k / 28)) for k, (x, yy) in enumerate(curve(tail, False, 7))]; sc = fig_scales(f, 4)
        for k in range(1, len(q) - 2, 2): a, b = np.array(q[k]), np.array(q[k + 1]); n = np.array([(b - a)[1], -(b - a)[0]]); n = n / np.hypot(*n) * (18 - k * .42); f.put(f.poly([tuple(a - (b - a)), tuple(a + n + (b - a) * .6), tuple(b + (b - a))]), G, .3)
        def leg(x, base, ph): h = P(x, 6); ft = (x + back * .3 - 3 + (4 if x > 0 else -2), -4.); kn, ft = two_bones(h, ft, 11, 11, 1 if x > 0 else -1); f.limb([(*h, 8), (*kn, 6), (*ft, 5)], G, base=base); [f.put(f.poly([(ft[0] - 2 + d, -6), (ft[0] - 11 + d * 2.4, 1.6), (ft[0] - 5 + d * 2.4, 1.6), (ft[0] + 3 + d, -5)]), G, base + .05) for d in (6, 3, 0)]; [f.dot((ft[0] - 10 + d * 2.4, .6), BONE[3], 2, 1) for d in (6, 3, 0)]
        leg(-22, .22, 1); leg(33, .22, 0); f.limb([(x, yy, 13.5 * (1 - .86 * k / len(q))) for k, (x, yy) in enumerate(q)], G, base=.46, shade=sc)
        for k in range(9): f.put(f.poly(P.pts([(-34 + k * 8, -12), (-31 + k * 8, -23 + abs(k - 4) * .9), (-25 + k * 8, -12)])), G, .34)
        f.put(f.poly(P.pts([(-40, -8), (-24, -16), (4, -18), (28, -14), (38, -4), (34, 10), (10, 15), (-20, 15), (-40, 8)]), True), G, .5, shade=sc); m = f.last; f.mark(f.y > P(0, 9)[1] + (f.x - P(0, 0)[0]) * .01, BELLY[2], m); [f.line([P(x, 9), P(x + 1, 15)], BELLY[1], m) for x in range(-36, 34, 6)]
        for x, a, l in ((-12, 24, 24), (6, -14, 30), (18, 38, 20)): A = At(*P(x, -14), a); f.limb(A.rods([(0, 0, .9), (0, -l, .9)]), WOOD, base=.6); f.put(f.poly(A.pts([(-1, -l + 1), (5, -l + 3 + 2 * sin(t)), (6, -l + 7 + 2 * sin(t)), (0, -l + 8)])), RED, .5)
        f.limb(P.rods([(-33, -14, 1.6), (-36, 0, 1.6), (-32, 12, 1.6)]), WOOD, base=.7); b = P(-34, 14); f.put(f.poly([(b[0] - 2, b[1]), (b[0] + 2, b[1]), (b[0] + 4 + sin(t), b[1] + 8), (b[0] - 4 + sin(t), b[1] + 8)]), GOLD, .6)
        op = .16 + .05 * sin(t) + st * (w * 1.0 - s * .1) + ca * (.9 * s + .25 * w) + rage * .7 + sl * .3 * w; h = At(*P(-38, -5), ca * (12 * w + 16 * s) + st * (10 * w - 4 * s) + rage * 12 - dead * 14 * w)
        L = At(*h(4, 5), -op * 26); f.put(f.poly(L.pts([(4, -4), (-12, 0), (-34, -1), (-53, 0), (-55, 4), (-36, 7), (-12, 10), (5, 9)]), True), G, .4); f.mark(f.poly(L.pts([(6, 6), (-54, 3), (-54, 8), (6, 14)])), BELLY[2], f.last)
        f.over(f.poly([h(2, 3), h(-50, 1), L(-50, 1), L(0, 2)]) & ~f.last, RED[1]) if op > .2 else None; [f.put(f.poly(L.pts([(x - 2, 0), (x, -5 - (k % 2) * 2), (x + 2, 0)])), WHITE, .9, line=None) for k, x in enumerate(range(-50, -12, 6))]
        f.put(f.poly(h.pts([(8, -9), (-4, -13), (-12, -12), (-18, -6), (-38, -4), (-48, -7), (-56, -4), (-56, 1), (-40, 3), (-10, 5), (8, 6)]), True), G, .56, shade=sc * .8)
        [f.put(f.poly(h.pts([(x - 2, 1), (x, 7 + (k % 3) * 2), (x + 2, 1)])), WHITE, .9, line=None) for k, x in enumerate(range(-53, -10, 6))]
        f.put(f.oval(h(-8, -12), 5, 4.4), G, .6); f.over(f.oval(h(-9.4, -12), 3, 2.6), FIRE[3]); f.over(f.oval(h(-10, -12), 1, 2.4), INK); f.line([h(-15, -15), h(-4, -16)], G[0]); f.dot(h(-53, -5), INK, 2, 1); f.put(f.oval(h(-24, -5), 2, 1.8), BONE, .8)
        if ca and s > .3: [f.put(f.oval(h(-40 - k * 7, 6 - (k % 2) * 6), 4 - k * .7, 4 - k * .7), COLD, .8, line=None) for k in range(4)]
        leg(-16, .48, 0); leg(40, .48, 1); return f

SCALE = ramp('16285c 1f5f8c 2ba39e 78d8a0 e0f8b0')
class Makara(Boss):
    """The sea-beast of the temple gates: a trunk, a crocodile's jaws, and a tail like a peacock's"""
    name = 'Makara'; cell = (210, 180); pivot = (108, 170)
    def pose(self, t=0, move='Idle', w=0., s=0., shake=0):
        f = self.fig(); st, sl, ca = move == 'Strike', move == 'Slam', move == 'Cast'; rage = move == 'Rage'; dead = move == 'Defeat'; S = SCALE; sc = fig_scales(f, 5, .16)
        lean = st * (14 * w - 30 * s) + ca * (12 * w - 12 * s) + sl * (10 * w - 14 * s); y = sl * (-14 * w + 10 * s) + dead * 14 * w + 2 * sin(t); X = shake * 2
        for k, a in enumerate(np.linspace(-64, 74, 8)):          # the tail: scrolls and plumes
            A = At(46 + X, -56 + y * .4, a + 14 + 3 * sin(t + k * .5)); f.put(f.poly(A.pts([(-4, 0), (-8, -24), (-3, -40), (4, -44), (9, -34), (7, -18), (4, 0)]), True), (TEAL, GOLD, PINK, BLUE)[k % 4], .5); f.mark(f.oval(A(1, -32), 3.4, 4.4, A.a), GOLD[4]); f.mark(f.oval(A(1, -32), 1.7, 2.4, A.a), INK)
        body = curve([(-2 + X, -20), (32 + X, -22 + y * .2), (48 + X, -40 + y * .5), (28 + X, -62 + y), (4 + X - lean * .3, -78 + y), (-8 + X - lean * -.7, -98 + y)], False, 9); N = len(body)
        for k in range(6): w0 = 34 - k * 4; f.put(f.oval((4 + X + (k % 2) * 6 - 3, -3 - k * 2.4), w0, 5), COLD if k % 2 else BLUE, .45 + .06 * k, line=None if k else INK)                     # the wave he rides
        for k in range(7): a = t + k * TAU / 7; f.put(f.oval((4 + 36 * cos(a), -4 + 3 * sin(a)), 4.5, 4 + 2 * sin(a * 2)), WHITE, .8, line=None)
        for k in range(3, N - 3, 5): a, b = np.array(body[k]), np.array(body[k + 1]); d = b - a; n = np.array([-d[1], d[0]]); n = n / np.hypot(*n) * 25; f.put(f.poly([tuple(a - d * 2), tuple(a + n), tuple(a + d * 3)]), RED, .5)
        f.limb([(x, yy, 11 + 7 * sin(math.pi * min(1, .25 + k / N * .9))) for k, (x, yy) in enumerate(body)], S, base=.48, shade=sc); m = f.last
        under = [(x - 9 * (1 - k / N * .2), yy + 7) for k, (x, yy) in enumerate(body[N // 2 - 6:])]; f.mark(f.rods([(x, yy, 6) for x, yy in under]), GOLD[3], m); [f.line([(x - 6, yy + 1), (x + 6, yy - 2)], GOLD[2], m & f.rods([(a, b, 6) for a, b in under])) for x, yy in under[::3]]
        for k in range(9): a = k * TAU / 9 + t; f.put(f.oval((8 + (k - 4) * 9 + 2 * sin(a), -6 - 5 * (k % 2) + 2 * cos(a)), 8 - abs(k - 4) * .7, 6), COLD, .5 + .1 * (k % 2), line=INK if k % 2 else None)      # foam in front of him
        for k in range(8): f.put(f.oval((8 + (k - 3.5) * 10 - 2 * sin(t + k), -11 - 3 * (k % 2)), 3.6, 3), WHITE, .85, line=None)
        def paw(ox, base, r_): A = At(*body[-16], 0); sh = (A.o[0] + ox, A.o[1] + 6); h = (sh[0] - 24 - r_ * 8, sh[1] + 8 - r_ * 22 + 2 * sin(t)); kn, h = two_bones(sh, h, 14, 14, -1); f.limb([(*sh, 7), (*kn, 5.4)], S, base=base); f.limb([(*kn, 5.4), (*h, 4)], S, base=base); f.mark(f.oval(kn + (h - kn) * .6, 5, 2.4, 60), GOLD[3], f.last); [f.put(f.poly([(h[0], h[1] - 3 + d), (h[0] - 9, h[1] - 1 + d * 1.8), (h[0], h[1] + 1 + d)]), BONE, .7) for d in (-2, 1, 4)]
        reach = st * (w * 1.2 - s * .3) + sl * (w * 1.4 - s * .8) + rage * .8; paw(8, .28, reach)
        h = At(*body[-1], -lean * .55 + ca * (16 * w - 4 * s) + rage * 14 - dead * 20 * w + 2 * sin(t + 1)); op = .25 + st * (.8 * w - .1 * s) + ca * s * .9 + rage * .7
        f.put(f.poly(h.pts([(4, -8), (20, -26), (33, -22), (30, -14), (38, -8), (29, -2), (32, 8), (18, 10), (6, 8)]), True), PINK, .5); [f.line([h(8, -2), h(x, yy)], PINK[1], f.last) for x, yy in ((30, -21), (35, -8), (30, 6))]       # ear fin
        L = At(*h(-4, 8), -op * 28); f.put(f.poly(L.pts([(8, -5), (-10, -2), (-30, -2), (-38, -6), (-37, 2), (-24, 7), (-6, 10), (8, 8)]), True), S, .42); f.over(f.poly([h(2, 4), h(-30, 5), L(-30, 0), L(2, 2)]) & ~f.last, RED[1]); [f.put(f.poly(L.pts([(x - 2.4, -1), (x, -7), (x + 2.4, -1)])), WHITE, .9, line=None) for x in (-32, -25, -18, -11)]
        f.put(f.poly(h.pts([(10, -14), (-2, -21), (-16, -16), (-28, -12), (-34, -4), (-30, 3), (-10, 7), (8, 9), (14, -2)]), True), S, .58, shade=sc * .6); [f.put(f.poly(h.pts([(x - 2.4, 3), (x, 10), (x + 2.4, 4)])), WHITE, .9, line=None) for x in (-26, -19, -12)]
        curl = w * .5 + s * -.4; tr = curve([h(-28, -6), h(-42, -10), h(-52, -22 - 8 * curl), h(-48, -38 - 6 * curl), h(-36, -40 - 4 * curl), h(-34, -31), h(-41, -29)], False, 6); f.limb([(x, yy, 7 - 4.6 * k / len(tr)) for k, (x, yy) in enumerate(tr)], S, base=.6); m = f.last; [f.line([(x - 5, yy + 1), (x + 5, yy - 1)], S[1], m) for x, yy in tr[4:-6:3]]
        f.put(f.poly(curve(h.pts([(-18, 2), (-28, 12), (-44, 8), (-30, 6), (-22, -1)]), True)), BONE, .8); f.put(f.oval(h(-10, -9), 6, 5.6), GOLD, .6); f.over(f.oval(h(-10.6, -9), 4, 3.8), WHITE[4]); f.over(f.oval(h(-12, -9), 2, 2.4), INK); f.line([h(-18, -15), h(-4, -17)], RED[1])
        for k in range(5): f.put(f.poly(h.pts([(-12 + k * 6, -17 + k * .4), (-8 + k * 6, -30 + abs(k - 2) * 3), (-4 + k * 6, -16)])), GOLD, .6)
        f.mark(f.oval(h(1, -22), 1.8, 1.8), RED[2]); paw(-3, .52, reach)
        if ca and s > .3: [f.put(f.oval(h(-44 - k * 8, 8 + (k % 2) * 5), 5 - k, 5 - k), COLD, .8, line=None) for k in range(4)]
        return f

GRAVE = ramp('2b2260 5b559c 97a3c8 cfdce0 ffffff')
class Vetala(Boss):
    """The one who hangs head down in the burning-ground tree and asks riddles"""
    name = 'Vetala'; cell = (190, 190); pivot = (95, 182)
    def pose(self, t=0, move='Idle', w=0., s=0., shake=0):
        f = self.fig(); st, sl, ca = move == 'Strike', move == 'Slam', move == 'Cast'; rage = move == 'Rage'; dead = move == 'Defeat'; G = GRAVE
        sw = 4 * sin(t) + st * (20 * w - 26 * s) + shake * 3; top = (0, -150); P = At(*top, sw * .55); y = sl * (-10 * w + 12 * s) + dead * 10 * w                       # P: x right, y down along the body, hung from the feet
        for k, x in enumerate((-6, 0, 7)): f.limb([(x * 1.5, -181, 2), (x + 3 * sin(k * 2), -166, 1.8), (*P(x * .5, y), 1.6)], WOOD, base=.4 + .1 * k)
        for k in range(5): f.put(f.poly([(x_ * 1. + (-10 + k * 5), yy) for x_, yy in ((0, -176), (4, -172 + k % 2 * 2), (1, -166), (-3, -172))]), GREEN, .5)
        for sgn, base in ((1, .3), (-1, .5)):                    # folded legs
            hip = P(sgn * 5, 46 + y); kn = P(sgn * (15 + 3 * w), 26 + y); ft = P(sgn * 2, 3 + y); f.limb([(*ft, 3), (*kn, 3.6)], G, base=base); f.limb([(*kn, 3.8), (*hip, 5.4)], G, base=base); f.mark(f.oval(P(sgn * 4, 7 + y), 5, 2), GOLD[3], f.last)
        cape = ca * (w * .3 + s) + rage * .7 + .15 * sin(t); 
        for sgn in (1, -1): f.put(f.poly([P(sgn * 5, 52 + y), P(sgn * (30 + 30 * cape), 44 + y - 12 * cape), P(sgn * (40 + 32 * cape), 62 + y), P(sgn * (30 + 24 * cape), 68 + y), P(sgn * (32 + 22 * cape), 84 + y), P(sgn * (20 + 14 * cape), 82 + y), P(sgn * (17 + 10 * cape), 98 + y), P(sgn * 6, 84 + y)]), NIGHT, .45 if sgn > 0 else .6, power=.3); m = f.last; [f.line([P(sgn * 6, 60 + y), P(sgn * (38 + 32 * cape) * a, (62 + 22 * b) + y)], NIGHT[1], m) for a, b in ((1, 0), (.85, 1), (.5, 1.6))]
        def arm(sgn, base):
            sh = P(sgn * 11, 80 + y); a = {'Strike': (-34 * s + 26 * w, 26 * s - 22 * w), 'Slam': (-10, -46 * w + 40 * s), 'Cast': (sgn * 30 * s - 0 * w, 12 - 34 * s)}.get(move, (0, 0)); hd = (sh[0] - 12 + (6 if sgn > 0 else -8) + a[0], sh[1] + 28 + 3 * sin(t + sgn) + a[1] * .8); hd = (hd[0], min(hd[1], -6)); e, h = two_bones(sh, hd, 21, 21, sgn); f.limb([(*sh, 4.4), (*e, 3)], G, base=base); f.limb([(*e, 3.2), (*h, 2.2)], G, base=base); f.mark(f.oval(e + (h - e) * .7, 3.6, 2, 70), GOLD[3], f.last)
            u = (h - e) / max(np.hypot(*(h - e)), 1); n = np.array([-u[1], u[0]]); [f.limb([(*h, 1.6), (*(h + u * 6 + n * d * 1.2), 1.2), (*(h + u * 13 + n * d * 1.5 - np.array([2, 0])), .4)], BONE, base=.7) for d in (-3.4, -1, 1.4, 3.8)]
        arm(1, .3); f.put(f.poly(P.pts([(-8, 42 + y), (8, 42 + y), (7, 58 + y), (13, 76 + y), (10, 88 + y), (-10, 88 + y), (-13, 76 + y), (-7, 58 + y)]), True), G, .55); m = f.last
        for k in range(5): f.line([P(-9, 66 + k * 4.4 + y), P(-1, 64 + k * 4.4 + y)], G[1], m); f.line([P(9, 66 + k * 4.4 + y), P(2, 64 + k * 4.4 + y)], G[1], m)
        f.put(f.poly(P.pts([(-9, 40 + y), (9, 40 + y), (9, 50 + y), (3, 53 + y), (0, 64 + y + 3 * sin(t)), (-4, 53 + y), (-9, 50 + y)])), RED, .5); f.line(P.pts([(-9, 49 + y), (9, 49 + y)]), GOLD[3], f.last)
        h = At(*P(-2, 98 + y), sw * .3 + 5 * sin(t + 1) + dead * 20 * w)
        for k in range(9): x = -14 + k * 3.8; l = 24 + (k * 5 % 4) * 3 - 7 * (sl * w); f.put(f.tail([h(x * .8, 4), h(x + 2 * sin(t + k * .5), 12), (h(x * 1.1, 0)[0] + 4 * sin(t + k * .4 + 1) + st * 8 * (s - w), min(h(x, l)[1], -3))], 4.2, 2.2), HAIR, .3 + .04 * (k % 3), line=INK if k in (0, 8) else None)
        for sgn in (-1, 1): f.put(f.poly(h.pts([(sgn * 9, -3), (sgn * 22, -10), (sgn * 19, -2), (sgn * 10, 4)])), G, .5); f.put(f.oval(h(sgn * 11.5, -5), 2, 2), GOLD, .7)
        f.put(f.poly(h.pts([(-10, 6), (-12, -2), (-8, -11), (0, -14), (8, -11), (12, -2), (10, 6), (0, 10)]), True), G, .62); m = f.last      # the face, upside down: chin above, brow below
        f.over(f.poly(h.pts([(-7, -7), (0, -10 - 3 * (ca * s + rage * .6)), (7, -7), (5, -4), (0, -3.4), (-5, -4)])) & m, INK); [f.over(f.poly(h.pts([(x - 1.2, -7.4 if abs(x) > 3 else -9), (x, -4), (x + 1.2, -7.4 if abs(x) > 3 else -9)])), WHITE[4]) for x in (-4.6, -1.6, 1.6, 4.6)]
        for x in (-5, 5): f.over(f.oval(h(x, 2), 3.4, 3), INK); f.over(f.oval(h(x, 2.2), 2.1, 2), FIRE[2 if not (w or s) else 3]); f.dot(h(x - .5, 1.8), WHITE[4], 1, 1)
        f.line([h(-9, 6.4), h(-2, 5)], INK); f.line([h(9, 6.4), h(2, 5)], INK); f.mark(f.oval(h(0, 7), 1.6, 2), RED[2], m); arm(-1, .55)
        if ca: [f.flame((P(sgn * 46, 92)[0], -58 - 12 * s), 5 + 9 * s * (1 - .2 * (sgn > 0)) + 3 * w, t * 2 + sgn, VIOLET) for sgn in (-1, 1)]
        return f

BARK = ramp('2e1d4a 56384f 86604f b88f5c e6c888'); LEAF = ramp('173a50 1f6152 3a9148 86c840 e2f078')
class Banyan(Boss):
    """The Banyan Mother, a grove that is one tree. The threads that villagers tied round her still hold"""
    name = 'Banyan'; cell = (230, 210); pivot = (115, 200); chunk = 11
    def pose(self, t=0, move='Idle', w=0., s=0., shake=0):
        f = self.fig(); st, sl, ca = move == 'Strike', move == 'Slam', move == 'Cast'; rage = move == 'Rage'; dead = move == 'Defeat'; B = BARK
        lean = st * (8 * w - 12 * s) + 1.2 * sin(t) + shake * 1.5; P = At(0, 0, -lean * .6); grain = -.13 * (np.sin(f.x * .9 + 2 * np.sin(f.y * .09)) > .45); dry = dead * w; LF = LEAF if not dead else ramp('3a2440 6b4038 a06a38 d0a048 f0dc88')
        def lumps(cs, base):
            for x, y, r in cs: f.put(f.oval(P(x + 1.6 * sin(t + y * .1), y + 1.2 * cos(t + x * .1)), r, r * .82), LF, base, shade=.14 * (((np.floor(f.x / 3 + f.y / 5) + np.floor(f.y / 3)) % 3) == 0), power=.5)
        lumps([(-74, -120, 15), (76, -122, 15), (-60, -132, 22), (60, -134, 23), (-46, -152, 17), (48, -154, 17), (-24, -162, 22), (26, -164, 22), (0, -172, 16), (0, -140, 34)], .3)
        for k, x in enumerate((-78, -64, -50, 48, 62, 76, 88)): l = 60 + (k * 37 % 30); f.limb([(*P(x, -126), 1.6), (P(x, 0)[0] + 2 * sin(t + k) - lean * .5, -126 + l, 1.3), (P(x, 0)[0] + 3 * sin(t + k + .8) - lean, -118 + l + 8, .6)], B, base=.35)
        for x, h_, r in ((-34, 0, 5), (36, 0, 6)): f.limb([(*P(x * 1.1, -122), r - 1), (*P(x + 3, -60), r), (x * 1.25, -1, r + 2)], B, base=.32, shade=grain)          # prop roots
        def arm(sgn, base):
            sh = P(sgn * 22, -86); a = {'Strike': (30 * w - 62 * s if sgn < 0 else 0, -34 * w + 26 * s), 'Slam': (0, -52 * w + 36 * s), 'Cast': (sgn * 14 * s, -16 * w - 44 * s)}.get(move, (0, -20 * rage)); hd = (sh[0] + sgn * 44 + a[0] * (1 if sgn < 0 else -1), sh[1] + 26 + a[1] + 2 * sin(t + sgn)); e, h = two_bones(sh, hd, 34, 34, sgn); q = curve([sh, e, h], False, 7)
            for d in (-3, 3, 0): f.limb([(x + d * sin(k * .7), yy + d * cos(k * .7), 6.4 - 3 * k / len(q)) for k, (x, yy) in enumerate(q)], B, base=base + d * .02, shade=grain)
            u = (h - e) / max(np.hypot(*(h - e)), 1); n = np.array([-u[1], u[0]]); [f.limb([(*h, 2.6), (*(h + u * 9 + n * d * 1.5), 1.8), (*(h + u * 17 + n * d * 1.2 + (0, 3)), .5)], B, base=base + .08) for d in (-5, -1.6, 1.6, 5)]; f.put(f.oval(h - u * 8, 5, 4), LF, .55)
        arm(1, .36)
        for k, x in enumerate((-46, -30, 32, 48, -14, 16)): f.limb([(*P(x * .3, -26), 9), (x * .75, -9, 6), (x + 4 * np.sign(x), -1.6, 2.4)], B, base=.4 + .03 * k, shade=grain)
        f.put(f.poly([P(-20, -118), P(20, -118), P(22, -90), P(20, -60), P(24, -30), (34, -4), (14, 1), (-14, 1), (-34, -4), P(-25, -30), P(-21, -60), P(-23, -90)], True), B, .52, shade=grain); m = f.last
        for y in (-40, -36, -32, -27): f.line(curve([P(-27, y), P(0, y + 5), P(27, y)], False), (RED[2], GOLD[3], RED[3], GOLD[4])[(-y) % 4], m)
        for x in (-12, 2, 12): c = P(x, -31); f.put(f.poly([(c[0] - 2, c[1]), (c[0] + 2, c[1]), (c[0] + 3 + sin(t), c[1] + 10), (c[0] - 2 + sin(t), c[1] + 9)]), (RED, WHITE, PINK)[(x + 12) // 8 % 3], .6)
        o = 2 + 5 * (ca * s + st * s * .6 + rage * .7) + 2 * w; f.over(f.poly(P.pts([(-15, -62), (-6, -60), (0, -61), (8, -60), (14, -63), (11, -57 + o), (3, -54 + o * 1.4), (-8, -55 + o * 1.3)])) & m, INK); f.over(f.poly(P.pts([(-10, -59), (9, -59), (5, -57 + o), (-5, -57 + o)])) & m, FIRE[1 if o > 3 else 0]) ; [f.over(f.poly(P.pts([(x - 2, -61.5), (x, -57), (x + 2, -61.5)])) & m, B[4]) for x in (-9, -1, 7)]
        for sgn in (-1, 1): c = P(sgn * 9 - 2, -80); f.over(f.oval(c, 6.6, 5), B[0]); f.over(f.oval(c, 4.4, 3), LEAF[4] if not (w or s) else FIRE[3]); f.over(f.oval((c[0] - 1, c[1]), 1.5, 2.6), INK); f.limb([(*P(sgn * 18 - 2, -91 + 3 * (w or s)), 2), (*P(sgn * 3 - 2, -85), 2)], B, base=.6)
        f.limb([(*P(-2, -80), 2.2), (*P(-4, -67), 3.6)], B, base=.62); f.mark(f.oval(P(-2, -96), 3, 3), RED[2], m); f.mark(f.oval(P(-2, -96), 1.3, 1.3), GOLD[4], m)
        lumps([(-62, -114, 11), (64, -116, 12), (-44, -118, 15), (46, -120, 15), (-52, -134, 13), (54, -137, 13), (-28, -134, 19), (30, -136, 19), (-16, -120, 13), (14, -119, 14), (-34, -152, 13), (34, -155, 13), (-2, -150, 21), (-14, -166, 11), (12, -168, 11)], .52)
        for k, (x, y) in enumerate(((-52, -112), (-34, -124), (-6, -116), (20, -122), (44, -114), (8, -146), (-24, -146))): f.put(f.oval(P(x + 1.6 * sin(t + y * .1), y), 2.8, 2.8), RED, .6)
        arm(-1, .56); return f

class Chariot(Boss):
    """A temple car that broke its ropes at the festival and never stopped rolling"""
    name = 'Chariot'; cell = (190, 220); pivot = (92, 210); chunk = 11
    def wheel(self, f, c, r, a, base):
        f.put(f.oval(c, r, r), WOOD, base, power=.2); m = f.last; f.mark(f.oval(c, r - 3, r - 3) & ~f.oval(c, r - 4.4, r - 4.4), WOOD[0], m); f.mark(~f.oval(c, r - 2, r - 2), GOLD[2], m)
        for k in range(8): q = a + k * TAU / 8; f.line([c, (c[0] + (r - 5) * cos(q), c[1] + (r - 5) * sin(q))], WOOD[0], m); p = (c[0] + (r - 6) * cos(q + .39), c[1] + (r - 6) * sin(q + .39)); f.mark(f.oval(p, 1.5, 1.5), GOLD[3], m)
        f.put(f.oval(c, 5, 5), GOLD, .6); f.mark(f.oval(c, 1.6, 1.6), INK)
    def pose(self, t=0, move='Idle', w=0., s=0., shake=0):
        f = self.fig(); st, sl, ca = move == 'Strike', move == 'Slam', move == 'Cast'; rage = move == 'Rage'; dead = move == 'Defeat'
        tilt = st * (13 * w - 11 * s) + sl * (15 * w - 5 * s) + 1.2 * sin(t) + dead * 9 * w + shake * 2; x0 = st * (12 * w - 16 * s); a = -x0 * .1 + (t if rage else 0); y = -17 + abs(sin(2 * t)) * -.8 - 0
        P = At(x0 + 28, y, tilt); L = lambda x, yy: P(x - 28, yy)                 # rears up over its back wheel
        self.wheel(f, L(-20, -3), 14, a + .3, .22); self.wheel(f, L(36, -3), 14, a + .3, .22)
        rope = curve([L(-40, -8), (L(-40, 0)[0] - 14, -7 + 2 * sin(t)), (L(-40, 0)[0] - 24, -2)], False); f.put(f.rods([(x, yy, 1.2) for x, yy in rope]), BONE, .5)
        f.put(f.poly([L(-40, -4), L(44, -4), L(48, -14), L(42, -18), L(46, -28), L(38, -34), L(-36, -34), L(-44, -28), L(-40, -18), L(-46, -14)]), WOOD, .5, power=.4); m = f.last
        for yy in (-14, -18, -28): f.line([L(-50, yy), L(50, yy)], WOOD[0], m); f.line([L(-50, yy - 1), L(50, yy - 1)], WOOD[4], m)
        for k in range(8): f.mark(f.oval(L(-32 + k * 9.6, -23), 2.6, 3.2), GOLD[2 + k % 2], m); f.mark(f.oval(L(-32 + k * 9.6, -8.6), 2, 2), RED[2], m)
        f.put(f.poly([L(-36, -34), L(38, -34), L(33, -72), L(-31, -72)]), NIGHT, .4, flat=True); fl = 5 + 9 * ca * s + 3 * w + 5 * rage; f.flame(L(1, -36), fl + 5, t, lean=.1 * sin(t)); [f.flame(L(x, -36), fl, t + x) for x in (-14, 16)]
        for x, c in ((-31, RED), (-19, GOLD), (21, GOLD), (33, RED)):          # hanging cloth, in rings
            q = 1.6 * sin(t + x) + (tilt * .12)
            for j in range(5): f.put(f.poly([L(x - 5 + q * j * .3, -72 + j * 7), L(x + 5 + q * j * .3, -72 + j * 7), L(x + 5 + q * (j + 1) * .3, -65 + j * 7), L(x - 5 + q * (j + 1) * .3, -65 + j * 7)]), (RED, GOLD, WHITE, GREEN, BLUE)[(j + (c is GOLD) * 2) % 5], .55, line=INK if j == 0 else None)
        yy, wd = -72, 41
        for j, c in enumerate((RED, GOLD, RED, GREEN, RED)):
            f.put(f.poly([L(-wd - 3, yy), L(wd + 5, yy), L(wd + 2, yy - 4), L(-wd, yy - 4)]), GOLD, .66); f.put(f.poly([L(-wd + 2, yy - 4), L(wd, yy - 4), L(wd - 5, yy - 13), L(-wd + 7, yy - 13)]), c, .52, power=.4); m = f.last; [f.mark(f.oval(L(x, yy - 8.4), 1.7, 2.2), GOLD[4] if c is not GOLD else RED[2], m) for x in np.arange(-wd + 9, wd - 6, 8)]
            for x in np.arange(-wd, wd + 3, 6): b = L(x, yy + 2); f.dot((b[0], b[1]), GOLD[4], 2, 2)
            yy -= 13; wd -= 6.4
        f.put(f.poly([L(-12, yy), L(14, yy), L(13, yy - 9), L(7, yy - 15), L(-5, yy - 15), L(-11, yy - 9)], True), GOLD, .6); f.put(f.poly([L(-2, yy - 14), L(4, yy - 14), L(5, yy - 19), L(1, yy - 27), L(-3, yy - 19)], True), GOLD, .75)
        fx, fy = L(1, yy - 27); [f.put(f.poly([(fx, fy + d), (fx + 14, fy + d + 2 + 2 * sin(t + d)), (fx + 24, fy + d + 5 + 3 * sin(t + d + 1)), (fx, fy + d + 7)]), R_, .55) for d, R_ in ((1, ORANGE),)]
        h = At(*L(-42, -30), tilt * .6)                                                      # the carved face on its prow
        o = 3 + 8 * (st * w + ca * s + rage * .8); f.put(f.poly(h.pts([(4, 4), (-10, 5 + o * .6), (-18, 2 + o), (-14, 9 + o), (2, 11 + o * .5)]), True), WOOD, .45); f.over(f.poly(h.pts([(2, 1), (-15, 2), (-14, 4 + o), (2, 7 + o * .4)])), FIRE[0]); f.flame(h(-7, 6 + o * .4), 1.5 + o * .4, t)
        for k in range(6): q = math.radians(-120 + k * 34); f.put(f.poly(h.pts([(4 + 12 * cos(q - .2), -6 + 13 * sin(q - .2)), (4 + 23 * cos(q), -6 + 24 * sin(q)), (4 + 12 * cos(q + .3), -6 + 13 * sin(q + .3))]), False), RED, .5)
        f.put(f.poly(h.pts([(10, -16), (-2, -20), (-10, -13), (-21, -11), (-22, -2), (-14, 2), (6, 4), (12, -4)]), True), ORANGE, .56); [f.put(f.poly(h.pts([(x - 2, 0), (x, 6 + (x < -14) * 3), (x + 2, 0)])), WHITE, .9, line=None) for x in (-17, -11, -5)]
        f.put(f.oval(h(-5, -9), 5.4, 5.2), WHITE, .95); f.over(f.oval(h(-7, -9), 2.2, 2.4), INK); f.dot(h(-8, -10), FIRE[3]); f.line(h.pts([(-12, -16), (-1, -17)]), RED[0]); f.dot(h(-20, -9), INK, 2, 2); f.put(f.oval(h(3, -21), 3, 3), GOLD, .7)
        self.wheel(f, L(-28, 0), 17, a, .55); self.wheel(f, L(28, 0), 17, a, .55); return f

class BronzeYali(Boss):
    """Cast in one pour a thousand years ago, and set to guard the bell foundry"""
    name = 'BronzeYali'; cell = (250, 200); pivot = (122, 190); chunk = 11
    def pose(self, t=0, move='Idle', w=0., s=0., shake=0):
        f = self.fig(); st, sl, ca = move == 'Strike', move == 'Slam', move == 'Cast'; rage = move == 'Rage'; dead = move == 'Defeat'; Z = BRONZE
        rear = sl * (24 * w - 5 * s) + st * (7 * w - 7 * s) + ca * (6 * w) + rage * 8; P = At(26 + shake * 2 + st * (8 * w - 18 * s), -46 + 1.3 * sin(t) + dead * 12 * w + sl * s * 5, rear); B = lambda x, y: P(x - 26, y)          # turns about its hips
        def pat(m, k=1): f.mark((np.sin(f.x * .5) + np.sin(f.y * .36 + 1) * k > 1.45), TEAL[2], m)                    # verdigris
        def leg(x, base, hind, fx, fy):
            hip = B(x, 8); kn, ft = two_bones(hip, (fx, fy), 21, 21, -1 if hind else 1); f.limb([(*hip, 13 if hind else 10), (*kn, 7)], Z, base=base); pat(f.last); f.limb([(*kn, 7), (*ft, 5.6)], Z, base=base); m = f.last; pat(m); q = kn + (ft - kn) * .55; f.put(f.poly([(q[0] - 7, q[1] - 2), (q[0] + 7, q[1] - 2), (q[0] + 7.6, q[1] + 2), (q[0] - 7.6, q[1] + 2)]), GOLD, .6)
            f.put(f.oval((ft[0] - 4, ft[1] + 1), 10, 5.6), Z, base + .06); [f.put(f.poly([(ft[0] - 13 + d * 5, ft[1] + 1), (ft[0] - 15 + d * 5, ft[1] + 6), (ft[0] - 9 + d * 5, ft[1] + 6)]), BONE, .75) for d in range(3)]
        lift = sl * w * 30 + st * (w * 12); fwd = st * (-34 * s) + sl * (-6 * s)
        leg(-18, .28, 0, -16 + sl * w * -6, -6 - lift * .8); leg(40, .28, 1, 46, -6)
        q = curve([B(50, -14), B(68, -20), B(76, -46 + 4 * sin(t)), B(62, -66 + 4 * sin(t)), B(50, -56 + 3 * sin(t))], False, 7); f.limb([(x, y, 5.4 - 1.6 * k / len(q)) for k, (x, y) in enumerate(q)], Z, base=.46); c = q[-1]; [f.put(f.poly([c, (c[0] + 17 * cos(a - .35), c[1] + 17 * sin(a - .35)), (c[0] + 23 * cos(a), c[1] + 23 * sin(a)), (c[0] + 13 * cos(a + .45), c[1] + 13 * sin(a + .45))], True), RED if k % 2 else GOLD, .55) for k, a in enumerate(np.linspace(-3.4, .2, 5) + .1 * sin(t))]
        f.put(f.poly([B(-32, -14), B(-10, -22), B(16, -18), B(40, -24), B(56, -12), B(54, 10), B(36, 18), B(6, 12), B(-20, 20), B(-36, 8)], True), Z, .5); m = f.last; pat(m)
        for sp in (spiral(B(42, -2), 11, 1.6), spiral(B(-20, 2), 9, 1.5, 1)): f.line(sp, Z[0], m)
        f.put(f.poly([B(-6, -24), B(24, -22), B(28, 2), B(20, 15), B(9, 9), B(0, 16), B(-8, 2)]), RED, .5); m = f.last
        for k in (0, 4): f.line([B(-7 + k * .3, 0 - k), B(0, 13 - k), B(9, 6 - k), B(20, 12 - k), B(28 - k * .3, 0 - k)], GOLD[3], m)
        for x, y in ((2, -14), (12, -12), (21, -13), (7, -4), (17, -3)): f.mark(f.oval(B(x, y), 2, 2), GOLD[4], m)
        for k, x in enumerate((-4, 8, 20)): b = B(x, 15 - (k == 1) * 6); f.put(f.poly([(b[0] - 1.6, b[1]), (b[0] + 1.6, b[1]), (b[0] + 3.4 + sin(t + k), b[1] + 7), (b[0] - 3 + sin(t + k), b[1] + 7)]), GOLD, .65)
        h = At(*B(-34, -28), rear * -.35 + st * (10 * w - 10 * s) + ca * (14 * w - 6 * s) + 2 * sin(t + .7) - dead * 16 * w)
        for ring, (r, n, R_, z) in enumerate(((27, 11, RED, 8), (19, 9, ORANGE, 7))):
            for k in range(n): a = math.radians(-128 + k * (268 / (n - 1))) + .03 * sin(t + k); c = h(8 + r * cos(a), 0 + r * sin(a)); f.put(f.oval(c, z, z), R_, .5); f.line(spiral(c, z * .62, 1.1, a, n=12), R_[0], f.last)
        o = 4 + 16 * (st * w + rage * .8 + ca * s * .9 + sl * w * .6) + 3 * s; f.put(f.poly(h.pts([(4, 8), (-16, 8 + o * .7), (-28, 6 + o), (-26, 13 + o), (-8, 18 + o * .7), (6, 18)]), True), Z, .44); f.over(f.poly(h.pts([(2, 4), (-24, 6), (-25, 7 + o), (2, 14)])), RED[0]); f.put(f.poly(h.pts([(0, 10), (-18, 8 + o * .7), (-22, 11 + o * .8), (-4, 14 + o * .4)]), True), PINK, .55, line=None); [f.put(f.poly(h.pts([(x - 2.6, 9 + o * k), (x, 1 + o * k), (x + 2.6, 10 + o * k)])), WHITE, .9, line=None) for x, k in ((-25, 1), (-18, .84), (-11, .7))]
        f.put(f.poly(h.pts([(16, -14), (4, -22), (-10, -17), (-18, -9), (-32, -9), (-34, 2), (-24, 7), (2, 9), (17, 6)]), True), Z, .58); m = f.last; pat(m, .6); [f.put(f.poly(h.pts([(x - 3, 3), (x, 12 + (x < -26) * 5), (x + 3, 4)])), WHITE, .9, line=None) for x in (-30, -21, -13)]
        f.put(f.poly(h.pts([(8, -17), (16, -34), (22, -16)])), Z, .55); f.mark(f.poly(h.pts([(11, -18), (15.6, -29), (19, -17)])), PINK[1]); [f.put(f.poly(h.pts([(x, -15 + k), (x - 6, -30 + k * 2), (x + 7, -18 + k)])), GOLD, .6) for k, x in enumerate((-4, 2))]
        f.put(f.oval(h(-8, -8), 7.4, 7), WHITE, .95); f.over(f.oval(h(-10.4, -8), 3.2, 3.4), FIRE[1] if (w or s) else INK); f.dot(h(-12, -10), WHITE[4], 2, 2); f.limb([(*h(-20, -14), 2), (*h(-9, -18), 2.4), (*h(3, -15), 1.6)], RED, base=.45); f.dot(h(-32, -6), INK, 3, 2); f.line(spiral(h(5, -2), 5, 1.2, n=12), Z[0], m)
        if ca: f.flame(h(-30, 8 + o * .6), 3 + 9 * s + 2 * w, t * 2, lean=-.6)
        leg(-26, .54, 0, -30 + fwd, -6 - lift); leg(48, .54, 1, 54, -6); return f

class Puppeteer(Boss):
    """Nobody has seen who moves the puppets. This is the shadow that the lamp throws"""
    name = 'Puppeteer'; cell = (240, 200); pivot = (120, 190); chunk = 10
    def hand(self, f, c, a, grip, base, flip=1):
        A = At(*c, a); q = lambda x, y: A(x * flip, y)
        for k, x in enumerate((-7.5, -2.6, 2.4, 7)): l = (13, 16, 15, 11)[k]; f.limb([(*q(x, 6), 2.7), (*q(x * 1.25, 6 + l * .55), 2.4), (*q(x * 1.3 - grip * 2, 6 + l * (1 - grip * .45)), 1.4)], NIGHT, base=base); f.mark(f.oval(q(x * 1.14, 10), 2.8, 1.2, A.a), GOLD[3], f.last)
        f.put(f.poly([q(-9, -6), q(8, -7), q(10, 5), q(7, 10), q(-8, 10), q(-11, 3)], True), NIGHT, base + .05); f.limb([(*q(9, 0), 3), (*q(15, 6 - grip * 2), 2.4), (*q(13, 12 - grip * 3), 1.4)], NIGHT, base=base); f.mark(f.oval(q(-1, 1), 4, 4), RED[2]); f.mark(f.oval(q(-1, 1), 2.2, 2.2), GOLD[3]); f.put(f.poly([q(-9, -10), q(8, -11), q(9, -6), q(-10, -5)]), GOLD, .6)
    def doll(self, f, c, t, k, R_):
        x, y = c; A = At(x, y, 10 * sin(t + k)); p = lambda ps, C, b=.6: f.put(f.poly(A.pts(ps)), C, b, flat=True)
        p([(-1.5, 12), (0, 12), (-2, 20), (-5, 20)], HIDE, .4); p([(1, 12), (2.6, 12), (5, 20), (2, 20)], HIDE, .4); p([(-4, 5), (4, 5), (7, 14), (-7, 14)], R_); p([(-4, 0), (4, 0), (3, 6), (-3, 6)], HIDE); p([(-3, -7), (3, -7), (3, 0), (-2, 0), (-5, -3)], HIDE, .8); p([(-4, -7), (4, -7), (0, -16)], GOLD); p([(-4, 1), (-11, 5 + 3 * sin(t * 2 + k)), (-10, 7 + 3 * sin(t * 2 + k)), (-3, 4)], HIDE, .5); p([(4, 1), (10, -3 + 3 * sin(t * 2 + k)), (11, -1 + 3 * sin(t * 2 + k)), (3, 4)], HIDE, .5); f.dot(A(-2.6, -4), INK, 1, 1)
    def pose(self, t=0, move='Idle', w=0., s=0., shake=0):
        f = self.fig(); st, sl, ca = move == 'Strike', move == 'Slam', move == 'Cast'; rage = move == 'Rage'; dead = move == 'Defeat'; X = shake * 2; y = 2 * sin(t) + dead * 16 * w - 6 * sl * w + 5 * sl * s; P = At(X, -66 + y, st * (8 * w - 12 * s) + 1.5 * sin(t))
        f.sun((P(4, -46)[0], P(0, -46)[1]), 24 + 5 * ca * s + 3 * rage, t / 12, FIRE, 16, .3)        # the lamp behind the screen
        hem = [(X + 42 - k * 7.6 + 2 * sin(t + k * .7), -4 - (k % 2) * 8 + 2 * sin(t + k)) for k in range(12)]; m = f.put(f.poly([P(-11, -26), P(12, -26), P(25, -10), P(30, 20)] + hem + [P(-30, 20), P(-24, -10)]), NIGHT, .42, shade=-.2 * (np.sin(f.x * .42 + f.y * .02 + .4 * sin(t)) > .5), power=.4)
        for j, yy in enumerate((-13, -10, -21)): f.mark((np.abs(f.y - yy - 1.6 * np.sin(f.x * .16 + t)) < (1.1 if j < 2 else .7)), GOLD[3 - (j == 1)], m)
        for k in range(7): f.mark(f.oval((X - 30 + k * 10, -17 + 1.6 * sin(t + k)), 1.5, 1.5), RED[3], m)
        f.put(f.poly(P.pts([(-9, -20), (10, -20), (15, 66), (9, 60), (2, 68), (-6, 60), (-13, 66)])), RED, .42, shade=-.15 * (np.sin(f.x * .8) > .3)); m = f.last; [f.mark(f.poly(P.pts([(1, yy - 5), (5, yy), (1, yy + 5), (-3, yy)])), GOLD[3], m) for yy in range(-10, 60, 14)]; f.put(f.poly(P.pts([(-22, -12), (-10, -25), (0, -18), (11, -25), (24, -12), (10, -9), (0, -2), (-10, -9)])), GOLD, .55); [f.mark(f.oval(P(x, yy), 1.7, 1.7), RED[2]) for x, yy in ((-12, -15), (0, -10), (13, -15))]
        h = At(*P(-2, -40), 4 * sin(t + .6) + ca * (10 * w - 8 * s) - dead * 22 * w); f.put(f.poly(h.pts([(-13, 6), (-15, -10), (-9, -20), (10, -20), (16, -8), (15, 14), (8, 20), (-8, 18)]), True), NIGHT, .3); f.put(f.poly(h.pts([(-10, -11), (0, -14), (10, -11), (11, 0), (6, 11), (0, 15), (-7, 11), (-11, 0)]), True), GOLD, .66); m = f.last
        f.over(f.poly(h.pts([(-9, -4), (-4, -6.6), (-1, -3), (-5, -1)])), INK); f.over(f.poly(h.pts([(9, -4), (4, -6.6), (2, -3), (6, -1)])), INK); e = FIRE[3] if not rage and not w else WHITE[4]; f.dot(h(-6, -3.6), e, 3, 2); f.dot(h(4, -3.6), e, 3, 2); f.line(h.pts([(-10, -8), (-5, -10), (-1, -7)]), RED[1]); f.line(h.pts([(10, -8), (5, -10), (2, -7)]), RED[1]); f.line(h.pts([(0, -5), (-2, 2), (1, 3)]), GOLD[1]); f.over(f.poly(curve(h.pts([(-7, 5), (0, 8), (7, 5), (3, 10 + 2 * s), (-3, 10 + 2 * s)]))) & m, INK); f.line(h.pts([(-4, 7.6), (4, 7.6)]), WHITE[4]); f.mark(f.oval(h(0, -9.6), 1.4, 2), RED[2], m)
        f.put(f.poly(h.pts([(-12, -10), (-14, -17), (-10, -19), (-11, -26), (-6, -28), (-5, -35), (0, -46), (5, -35), (6, -28), (11, -26), (10, -19), (14, -17), (12, -10), (0, -14)])), GOLD, .5); m = f.last; [f.line(h.pts([(-13, yy), (13, yy)]), GOLD[1], m) for yy in (-18, -27, -35)]; [f.mark(f.oval(h(x, yy), 1.7, 1.7), RED[2], m) for x, yy in ((-6, -14), (0, -16), (6, -14), (0, -23), (0, -31))]
        for sgn, base in ((1, .5), (-1, .62)):
            d = {'Strike': (-34 * s + 8 * w, -16 * w + 40 * s) if sgn < 0 else (0, 0), 'Slam': (-sgn * 8 * s, -28 * w + 50 * s), 'Cast': (sgn * 14 * s - sgn * 18 * w, -20 * s)}.get(move, (0, -8 * rage)); c = (P(sgn * 66, 0)[0] + d[0], P(0, -26)[1] + d[1] + 5 * sin(t * 1 + sgn)); sh = P(sgn * 20, -12); q = curve([sh, ((sh[0] + c[0]) / 2, max(sh[1], c[1]) + 7), (c[0] - sgn * 3, c[1] - 6)], False, 8); f.limb([(x, yy, 4.4 - 2 * sin(math.pi * k / len(q))) for k, (x, yy) in enumerate(q)], NIGHT, base=base - .1)
            if not (move in ('Strike', 'Slam') and (s > .2 or w > .7) and (sgn < 0 or sl)):
                dx, dy = c[0] + 3 * sin(t + sgn), min(c[1] + 50 + 3 * sin(2 * t + sgn), -24); [f.line([(c[0] + v, c[1] + 16), (dx + v * .7, dy + (-14 if v == 0 else 2))], VIOLET[2]) for v in (-8, 0, 8)]; self.doll(f, (dx, dy), t, sgn, GREEN if sgn < 0 else BLUE)
            self.hand(f, c, st * (sgn < 0) * (30 * w - 10 * s) + sgn * 6, .3 + .3 * sin(t + sgn) + .5 * s * (not ca), base, sgn)
        return f

DARK = ramp('140a30 2b1a5c 4b338c 7a5cc0 c4a4f4')
class Serpent(Boss):
    """The Eclipse Serpent, who swallowed the sun so that no cloud would ever rise again"""
    name = 'Serpent'; cell = (260, 230); pivot = (130, 220); chunk = 12
    def pose(self, t=0, move='Idle', w=0., s=0., shake=0):
        f = self.fig(); st, sl, ca = move == 'Strike', move == 'Slam', move == 'Cast'; rage = move == 'Rage'; dead = move == 'Defeat'; D = DARK; sc = fig_scales(f, 5, .2)
        fwd = st * (16 * w - 52 * s) + sl * (8 * w - 24 * s) + ca * (12 * w - 8 * s) + 3 * sin(t) + shake * 2; dn = st * (-8 * w + 46 * s) + sl * (-16 * w + 26 * s) + ca * (6 * w - 8 * s) + dead * 34 * w; top = np.array([-6 + fwd, -132 + dn])
        f.sun((top[0] * .5 + 18, top[1] * .7 - 40), 33 + 7 * ca * s + 3 * rage + sin(t), t / 16 + .4 * s * ca, FIRE, 20, .42)
        flick = sl * (w * 1.0 - s * .2); tl = curve([(44, -8), (78, -7 - 10 * flick), (100, -16 - 46 * flick + 3 * sin(t)), (108 - 10 * flick, -34 - 62 * flick + 4 * sin(t + 1)), (100 - 20 * flick, -46 - 70 * flick + 5 * sin(t + 1.5))], False, 7); f.limb([(x, y, 9 - 7.6 * k / len(tl)) for k, (x, y) in enumerate(tl)], D, base=.42, shade=sc); [f.put(f.oval(tl[k], 4.6 - (k % 3) * .4, 3), GOLD, .6) for k in (-9, -6, -3)]
        for y, r, x0, x1, b in ((-10, 11, -58, 62, .42), (-26, 10.4, -48, 50, .48), (-41, 9.6, -36, 40, .54)):
            f.limb([(x0, y, r), (x1, y, r)], D, base=b, shade=sc, power=.7); m = f.last; f.mark(f.y > y + r - 5, GOLD[2], m); [f.line([(x, y + r - 5), (x + 1, y + r)], GOLD[1], m) for x in range(int(x0) - 10, int(x1) + 12, 5)]; [f.mark(f.oval((x, y - 2), 3, 2.6) & ~f.oval((x, y - 2), 1.6, 1.3), FIRE[1 + (rage or ca)], m) for x in range(int(x0) + 4, int(x1), 16)]
        nk = curve([(6, -42), (32 - fwd * .1, -62 + dn * .2), (22 + fwd * .25, -88 + dn * .5), (6 + fwd * .7, -108 + dn * .8), tuple(top + (0, 6))], False, 9); f.limb([(x, y, 12.5 - 2.5 * k / len(nk)) for k, (x, y) in enumerate(nk)], D, base=.5, shade=sc); m = f.last; f.mark(f.rods([(x - 6, y + 2, 5) for x, y in nk]), GOLD[2], m); [f.line([(x - 13, y + 1), (x - 1, y + 3)], GOLD[1], m) for x, y in nk[::3]]
        a = -st * (38 * s - 14 * w) - sl * (26 * s - 16 * w) + ca * (16 * w - 4 * s) + rage * 10 - dead * 26 * w + 2 * sin(t + .8); h = At(*top, a); hd = 1 + .14 * (w + ca * s + rage) + .03 * sin(t)
        f.put(f.poly([h(x * hd, y) for x, y in ((8, -14), (24, -8), (36, 8), (36, 26), (22, 42), (4, 54), (-14, 44), (-27, 28), (-28, 10), (-18, -6))], True), D, .5, shade=sc * .7, power=.45); m = f.last
        f.mark(f.poly(h.pts([(-7, 2), (12, 2), (13, 24), (6, 52), (-4, 48), (-11, 24)]), True), GOLD[3], m); g = f.poly(h.pts([(-7, 2), (12, 2), (13, 24), (6, 52), (-4, 48), (-11, 24)]), True) & m; [f.line([h(-13, 6 + k * 5), h(15, 8 + k * 5)], GOLD[1], g) for k in range(9)]
        for x in (-19, 24): c = h(x * hd, 18); f.mark(f.oval(c, 6.4, 7.6, a), GOLD[4], m); f.mark(f.oval(c, 5, 6.2, a), INK, m); f.mark(f.oval(c, 2.4, 3, a), FIRE[2], m)
        for k in range(5): f.put(f.poly([h(-6 + k * 6, -14 + abs(k - 2)), h(0 + k * 7 - 2, -34 + abs(k - 2) * 5), h(0 + k * 6, -12)]), GOLD, .6)
        o = 3 + 15 * (st * (w + s * .3) + ca * s + rage * .8 + sl * w * .5); L = At(*h(4, 4), -o * 1.7); f.put(f.poly(L.pts([(6, -4), (-14, 0), (-34, 0), (-38, 3), (-30, 8), (-8, 12), (7, 10)]), True), D, .42); f.mark(f.y > L(-10, 7)[1] + (f.x - L(-10, 7)[0]) * math.tan(math.radians(L.a)), GOLD[2], f.last); f.over(f.poly([h(2, 1), h(-34, 0), L(-34, 1), L(2, 6)]) & ~f.last, RED[1])
        if o > 6: f.flame(((h(-8, 4)[0] + L(-8, 4)[0]) / 2, (h(-8, 4)[1] + L(-8, 4)[1]) / 2 + 3), o * .34, t * 2)
        f.put(f.poly(h.pts([(14, -10), (4, -18), (-10, -16), (-24, -9), (-40, -7), (-42, 0), (-30, 4), (-8, 6), (12, 8), (18, 0)]), True), D, .6, shade=sc * .5); m = f.last; [f.put(f.poly(h.pts([(x - 2.6, 1), (x - .5, 6 + z), (x + 2.6, 2)])), WHITE, .9, line=None) for x, z in ((-37, 11), (-28, 4), (-20, 3))]; [f.put(f.poly(L.pts([(x - 2, 1), (x, -5), (x + 2, 1)])), WHITE, .85, line=None) for x in (-33, -24)]
        f.put(f.oval(h(-14, -7), 5.8, 4.6, a), GOLD, .6); f.over(f.oval(h(-14.4, -7), 4.2, 3.2), FIRE[2]); f.over(f.oval(h(-15, -7), 1.3, 3.2), INK); f.limb([(*h(-23, -11), 1.6), (*h(-6, -14), 2)], D, base=.75); f.dot(h(-39, -5), INK, 2, 2); f.put(f.oval(h(2, -14), 3.6, 3.6), RED, .65); f.line([h(-34, 2), h(-8, 4), h(6, 2)], D[0], m); return f

ALL = {c.name: c for c in (Crocodile, Makara, Vetala, Banyan, Chariot, BronzeYali, Puppeteer, Serpent)}
if __name__ == '__main__': build_all(ALL, OUT, 'Boss_Animations.json', 'draw_great_beasts.py')
