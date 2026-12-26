"""Draws the enemies of levels 11 to 50 and packs their sheets. Three live in each group of ten levels.

Needs numpy, scipy and pillow. Run: python3 draw_beasts.py [Crab Harpooner ...]
"""
from figure_kit import *
OUT = os.path.dirname(HERE)
R = 7                                                       # the frame of an attack on which the shot leaves: 0.35 s in, as AttackLeadTime in EnemyAI.h
def swing(i, *ks): return keys(i, *ks)

# ---------------------------------------------------------------- 11 to 20: water

class Crab(Creature):
    """A mud crab with a kolam drawn on its shell. Blows bubbles"""
    name = 'Crab'; cell = (86, 60); chunk = 4
    def pose(self, t=0, walk=0, crouch=0., claws=0., puff=0., hurt=0.):
        f = self.fig(); b = 1 * sin(t) * (1 - walk) + 1.2 * abs(sin(t)) * walk + crouch * 3; y = -13 + b + hurt * 2
        for far in (1, 0):
            for k in range(3):
                p = t + k * 2.1 + far * 1.6; s = 1 if k else -1; lift = max(0, sin(p)) * 4 * walk; fx = (-13, 8, 15)[k] + 3 * cos(p) * walk + far * 3; hip = ((-9, 6, 10)[k] + far * 2, y + 3)
                knee = (hip[0] + (fx - hip[0]) * .6 + (-3 if k == 0 else 3), y - 1 + k - lift * .5); f.limb([(*hip, 1.6), (*knee, 1.5)], RED, base=.22 if far else .42); f.limb([(*knee, 1.4), (fx + (-1 if k == 0 else 2), -.5 - lift, .6)], RED, base=.22 if far else .42)
        def claw(x, yy, a, open_, base, s=1.):
            A = At(x, yy, a, s); f.put(f.poly(A.pts([(2, 3), (-4, 5), (-10, 3), (-13, -2), (-8, -1), (-3, -4), (2, -3)]), True), RED, base); B = At(*A(-2, -3), a + open_, s); f.put(f.poly(B.pts([(2, 2), (-4, 0), (-11, 0), (-9, -4), (-3, -5), (2, -3)]), True), RED, base + .08)
            f.mark(f.oval(B(-9, -2), 1.6, 1.6), RED[4])
        f.limb([(9, y, 2.4), (15, y - 6 - claws * 4, 2.2)], RED, base=.3); claw(15, y - 9 - claws * 5, 150 - claws * 20, 14 + claws * 20, .34, .8)
        f.put(f.poly([(-16, y + 1), (-13, y - 6), (-5, y - 10), (5, y - 10), (13, y - 6), (16, y + 1), (9, y + 6), (-9, y + 6)], True), RED, .55)
        f.mark((f.y > y + 2.2) & (f.y < y + 5), RED[4], f.last); shell = f.last
        for x, yy in ((0, -5), (-5, -3), (5, -3), (0, -1), (-9, -1), (9, -1)): f.mark(f.oval((x, y + yy), .9, .9), WHITE[3], shell)
        for d in ((-3, -4), (3, -4), (-3, -2), (3, -2)): f.mark(f.oval((d[0], y + d[1]), .6, .6), GOLD[3], shell)
        for x in (-9, -3): e = (x, y - 13 + (hurt * 2)); f.limb([(x + 1, y - 7, 1), (*e, 1)], RED); f.put(f.oval(e, 2.3, 2.3), WHITE, .9); f.dot((e[0] - 1.6, e[1] - (.6 if not hurt else 0)), INK, 2, 2)
        f.limb([(-10, y + 2, 2.5), (-15, y + 1 - claws * 5, 2.3)], RED); claw(-16, y - 1 - claws * 8, 10 + claws * 34, 10 + claws * 26 + 6 * sin(t), .5)
        for k in range(int(puff * 5)): f.put(f.oval((-15 - k * 3.2, y + 2 - (k * 7 % 5) * 1.6), 2.6 - k * .3, 2.6 - k * .3), COLD, .8, line=None); f.dot((-16 - k * 3.2, y + 1 - (k * 7 % 5) * 1.6), WHITE[4])
        return f
    def attack(self, i, n): return self.pose(t=0, crouch=swing(i, (0, 0), (5, 1.4), (R, -1), (13, 0)), claws=swing(i, (0, 0), (5, .2), (R, 1), (10, .9), (13, 0)), puff=swing(i, (0, 0), (R - 1, 0), (R, 1), (10, .3), (11, 0)))

class Person(Creature):
    """Two legs, two arms, a head. The clothes are added by who it is"""
    skin = SKIN; hip = 20; arm = (8, 8); leg = (10, 10); chest = 13; width = 5.
    def legs(self, f, t, walk, hips, far, base, R=None, stance=4, r=2.4):
        p = t + (math.pi if far else 0); s = 1 if far else -1; foot = (hips[0] + (stance * s + 1) * (1 - walk) + walk * 8 * cos(p), -2 - walk * 4.5 * max(0, sin(p))); knee, foot = two_bones((hips[0] + s * 1.2, hips[1]), foot, *self.leg, bend=1); R = R or self.skin
        f.limb([(hips[0] + s * 1.2, hips[1], r + .5), (*knee, r)], R, base=base); f.limb([(*knee, r - .1), (*foot, r - .7)], R, base=base); f.put(f.poly([(foot[0] + 2, foot[1] - 1.5), (foot[0] + 2.4, foot[1] + 2), (foot[0] - 4.5, foot[1] + 2), (foot[0] - 3, foot[1] - .5)]), R, base + .08); return foot
    def reach(self, f, shoulder, hand, base, R=None, r=2., bend=-1, ring=None):
        R = R or self.skin; e, h = two_bones(shoulder, hand, *self.arm, bend=bend); f.limb([(*shoulder, r + .4), (*e, r)], R, base=base); f.limb([(*e, r), (*h, r - .4)], R, base=base); m = f.last
        if ring: q = e + (h - e) * .72; f.mark(f.oval(q, 1.3, 2.2), ring, m)
        f.put(f.oval(h, 2.2, 2.2), R, base + .06); return h

SEA = ramp('123358 1f5a72 3a8f88 74c49a c6f0b0')
class Harpooner(Person):
    """A drowned fisherman in a checked lungi and a turban of weed. Throws his harpoon"""
    name = 'Harpooner'; cell = (120, 80); skin = SEA; chunk = 5
    def harpoon(self, f, h, a, base=.6):
        A = At(*h, a); f.limb(A.rods([(20, 0, .9), (-18, 0, .9)]), WOOD, base=base); f.put(f.poly(A.pts([(-17, -2.5), (-27, 0), (-17, 2.5), (-19, 0)])), COLD, .85); f.put(f.poly(A.pts([(-15, -1.6), (-12, -4), (-13, 0), (-12, 4), (-15, 1.6)])), COLD, .6)
    def pose(self, t=0, walk=0, lean=0., arm=(8, -20), aim=0., spear=1, hurt=0., front=(-9, -26)):
        f = self.fig(); b = .8 * sin(t) * (1 - walk) + walk * 1.2 * abs(sin(t)); H = (0 + lean * .12, -21 + b); T = At(*H, -lean + 6 + hurt * 14); S = T(0, -13); self.legs(f, t, walk, H, 1, .28)
        self.reach(f, T(3, -13), (S[0] + front[0], S[1] + front[1] + 26), .3, bend=-1)
        self.legs(f, t, walk, H, 0, .5)
        # lungi, tucked up, with checks
        sw = walk * 3 * sin(t); m = f.put(f.poly([T(-6, -3), T(6, -3), (H[0] + 8 - sw * .4, H[1] + 10), (H[0] + 2, H[1] + 11.5), (H[0] - 7 - sw, H[1] + 10)]), BLUE, .5)
        for k in range(-3, 4): f.mark(np.abs(f.x - H[0] - k * 4 - (f.y - H[1]) * k * .1) < .5, BLUE[3], m)
        for k in range(4): f.mark(np.abs(f.y - H[1] - k * 4) < .5, WHITE[2], m)
        f.put(f.poly(T.pts([(-5, -1), (5, -1), (6.5, -9), (5.5, -15), (-5, -15.5), (-6, -9)]), True), self.skin, .5); body = f.last
        for k in range(3): f.line([T(-5, -5 - k * 2.6), T(-1, -4.4 - k * 2.6)], SEA[1], body)
        f.put(f.oval(T(3, -12), 2, 1.6), BONE, .8)                                              # a barnacle
        f.limb(T.rods([(-7, -3, 1.2), (6, -2.6, 1.2)]), WHITE, base=.6)
        h = At(*T(-1, -18), -lean * .3 + hurt * 18); f.put(f.oval(h(-.5, -4), 5.6, 6.2), self.skin, .55); f.put(f.poly(h.pts([(-6, -1.5), (-6.4, 2), (-2, 3), (2, 0)])), self.skin, .42)
        f.over(f.oval(h(-3.4, -4.4), 1.6, 1.5), INK); f.dot(h(-4, -4.6), GOLD[4], 2, 1); f.line([h(-6, -.4), h(-2.5, -.2)], INK)
        for k in range(5): f.limb([(*h(4 + k * .4, -7 + k), 1.3), (*h(7 + k * .5 + sin(t + k), -2 + k * 2.6), 1.2), (*h(6 + k * .4 + 1.6 * sin(t + k + 1), 4 + k * 2.4), .6)], GREEN, base=.3 + .06 * k, line=None if k % 2 else INK)
        f.put(f.poly(h.pts([(-7, -6.5), (-5, -11), (1, -12.5), (6, -10), (6.5, -5.5), (0, -7.5)]), True), RED, .55); f.line([h(-5, -8), h(1, -10.6), h(5, -9)], RED[1], f.last)
        hand = (S[0] + arm[0], S[1] + arm[1] + 13)
        if spear: self.harpoon(f, hand, aim)
        self.reach(f, T(-1, -13), hand, .55, ring=BRASS[3]); return f
    def idle(self, i, n): t = TAU * i / n; return self.pose(t, arm=(-9, -4 + .6 * sin(t)), aim=82 + 2 * sin(t), front=(4, -11))
    def move(self, i, n): t = TAU * i / n; return self.pose(t, 1, lean=8, arm=(-6 + 2 * sin(t), 1), aim=12, front=(2 - 5 * sin(t), -12))
    def attack(self, i, n):
        k = lambda *q: swing(i, *q); return self.pose(0, lean=k((0, 0), (5, -14), (R, 22), (10, 20), (13, 0)), arm=k((0, (-9, -4)), (5, (13, -21)), (R, (-15, -15)), (10, (-13, -8)), (13, (-9, -4))), aim=k((0, 82), (4, -4), (R, 0), (11, 60), (13, 82)), spear=i < R or i > 11, front=k((0, (4, -11)), (5, (-15, -20)), (R, (6, -14)), (13, (4, -11))))
    def hit(self, i, n): h = 1 - i / n; f = self.pose(0, lean=-14 * h, arm=(-9, -4), aim=82 - 20 * h, hurt=h); f.flash(k=.75 if i == 0 else .35 if i == 1 else 0); return f

ORANGE = ramp('6f2440 b34a36 e88030 ffb84a ffe9a0')
class Kingfisher(Creature):
    """The backwater kingfisher, as large as a dog. Hovers, then dives beak first"""
    name = 'Kingfisher'; frames = {'Idle': 8, 'Attack': 14, 'Hit': 5, 'Defeat': 9}; cell = (100, 90); pivot = (50, 58); chunk = 4
    def pose(self, t=0, walk=0, flap=0., pitch=0., tuck=0., hurt=0., rise=0.):
        f = self.fig(); B = At(0, -12 + rise, pitch + hurt * 30)
        def wing(far):
            up = flap; root = B(3 + far * 2, -5); span = 22 - tuck * 6; a = -66 * up + tuck * 40 - 8; W = At(*root, a + pitch * .6 + (14 if far else 0)); R1 = BLUE if not far else BLUE[:4]
            f.put(f.poly(W.pts([(-5, 1), (-3, -4), (6, -6), (span, -5), (span + 4, -1), (span - 1, 1), (span + 1, 4), (span - 5, 4), (span - 5, 7), (span - 11, 6), (span - 13, 9), (4, 6)])), R1, .3 if far else .5)
            f.mark(f.poly(W.pts([(-3, -2), (6, -4.5), (13, -4), (10, 1), (0, 2)]), True), ORANGE[1] if far else ORANGE[2]); f.mark(f.poly(W.pts([(12, -4), (16, -4), (13, 4), (10, 4)])), WHITE[3 if not far else 2])
        wing(1); f.put(f.poly(B.pts([(6, -2), (19, -1), (22, 2), (18, 4), (7, 4)])), BLUE, .45); f.line([B(9, 1.5), B(19, 1.5)], BLUE[1], f.last)
        for k in (0, 2.4): f.limb([(*B(4 + k, 6), .9), (*B(6 + k, 9 - 2 * tuck), .9)], RED, base=.6)
        f.put(f.poly(B.pts([(-9, -5), (-3, -8), (6, -6), (11, 0), (7, 6), (-2, 8), (-9, 3)]), True), ORANGE, .5); f.mark(f.poly(B.pts([(-12, -2), (-6, -4), (-2, 1), (-4, 9), (-12, 6)]), True), WHITE[3])
        f.put(f.oval(B(-9, -8), 7.4, 6.8), ORANGE, .5); f.mark(f.oval(B(-10, -3.4), 4.4, 2.6), WHITE[3])
        for k in range(3): f.put(f.poly(B.pts([(-6 + k * 2, -14), (1 + k * 3, -17 + k * 2 - flap), (-1 + k * 2, -11)])), ORANGE, .35)
        o = 5 * hurt; f.put(f.poly(B.pts([(-14, -11), (-34, -6 - o), (-15, -7)])), RED, .7); f.put(f.poly(B.pts([(-14, -7), (-32, -5 + o), (-15, -4)])), RED, .45)
        f.put(f.oval(B(-12, -10), 2.3, 2.3), WHITE, .9); f.dot(B(-13.4, -10.6), INK, 2, 2); wing(0); return f
    def idle(self, i, n): t = TAU * i / n * 2; return self.pose(flap=sin(t), rise=1.6 * cos(t))
    def attack(self, i, n): k = lambda *q: swing(i, *q); return self.pose(flap=k((0, 0), (4, 1.1), (R, .4), (13, 0)) + (.3 * sin(i * 2) if i < 5 else 0), pitch=k((0, 0), (4, 16), (R, -42), (11, -40), (13, 0)), tuck=k((0, 0), (4, 0), (R, 1), (11, .9), (13, 0)), rise=k((0, 0), (4, -6), (R, 0), (13, 0)))

# ---------------------------------------------------------------- 21 to 30: forest and hills

class Cobra(Creature):
    """A cobra as tall as a man. Rears up and spits"""
    name = 'Cobra'; cell = (96, 76); chunk = 4; frames = {'Idle': 8, 'Attack': 14, 'Hit': 5, 'Defeat': 9}; HIDE = ramp('241a4e 4a2f6e 7f5585 c08a8c f0cfa0')
    def pose(self, t=0, walk=0, rear=0., strike=0., hood=1., mouth=0., hurt=0.):
        f = self.fig(); H = self.HIDE; scale = lambda: .13 * ((np.floor((f.x + f.y) / 2) + np.floor((f.x - f.y) / 2)) % 2) - .06
        f.limb([(q[0], q[1], 3.2 * (1 - i / 16)) for i, q in enumerate(curve([(9, -3), (18, -3), (24, -2 + sin(t)), (29, -5 + 2 * sin(t))], False, 5))], H, shade=scale())
        for y, r, w in ((-4, 4.4, 15), (-10, 4., 12), (-15.5, 3.4, 8.5)): f.limb([(-w + 2, y, r), (w, y, r)], H, base=.52, shade=scale()); f.mark((f.y > y + r - 2.4), GOLD[3], f.last)
        s = 1.6 * sin(t); top = np.array([-4 + s - strike * 19 + rear * 7 + hurt * 8, -46 - rear * 5 + strike * 13 + hurt * 4.]); neck = curve([(2, -16), (9 - strike * 3 + rear * 2, -26), (3 + rear * 5 - strike * 6, -36 + strike * 4), tuple(top)], False, 7)
        f.limb([(x, y, 4.4 - .9 * i / len(neck)) for i, (x, y) in enumerate(neck)], H, base=.5, shade=scale())
        a = -8 - strike * 26 + rear * 14 + hurt * 16; h = At(*top, a); w = 5 + 6.5 * hood
        f.put(f.poly(h.pts([(3, -5), (w * .8, 0), (w, 7), (w * .55, 16), (0, 21), (-w * .5, 16), (-w * .72, 7), (-w * .5, 0)]), True), H, .58, power=.4); m = f.last
        f.mark(f.poly(h.pts([(-2, 1), (3, 1), (3.5, 8), (2, 19), (-2.5, 18), (-4, 8)]), True), GOLD[3], m)
        for k in range(5): f.line([h(-4, 4 + k * 3), h(3.6, 4.6 + k * 3)], GOLD[2], m)
        for x in (-w * .5, w * .68): f.mark(f.oval(h(x, 7), 2, 2.6), WHITE[3], m); f.mark(f.oval(h(x, 7), 1, 1.5), INK, m)
        f.put(f.poly(h.pts([(4, -6), (4, 1), (-3, 3), (-12, 1.5 + mouth * -2), (-13, -2 - mouth * 3), (-6, -7)]), True), H, .6)
        if mouth > .2:
            f.put(f.poly(h.pts([(-1, 1), (-11, 3 + mouth * 5), (-9, 6 + mouth * 5), (0, 4)])), H, .45); f.over(f.poly(h.pts([(-2, 1.4), (-11, .6), (-10, 3 + mouth * 4), (-2, 2.6)])), RED[1]); f.line([h(-10, 0), h(-9.4, 4)], WHITE[4])
        else: q = sin(t * 2) > 0; f.line([h(-13, 0), h(-18 if q else -15, 1)], RED[3])
        f.over(f.oval(h(-6, -3), 1.9, 1.6), FIRE[3]); f.dot(h(-7, -3.6), INK, 1, 2); f.line([h(-9, -5.4), h(-4, -4.8)], INK); return f
    def attack(self, i, n): k = lambda *q: swing(i, *q); return self.pose(rear=k((0, 0), (5, 1), (R, 0), (13, 0)), strike=k((0, 0), (5, 0), (R, 1), (9, .9), (13, 0)), hood=k((0, 1), (5, 1.4), (13, 1)), mouth=k((0, 0), (4, .1), (6, 1), (10, .8), (12, 0)))

class Boar(Creature):
    """A wild boar with an old war harness. Scrapes the ground and charges"""
    name = 'Boar'; cell = (100, 60); chunk = 5; H = ramp('231540 45275a 6f4468 a3707a dcae98')
    def pose(self, t=0, walk=0, low=0., run=0., steam=0., scrape=0., hurt=0.):
        f = self.fig(); H = self.H; b = .7 * sin(t) * (1 - walk) + 1.6 * sin(t) * walk; P = At(0, -19 + b, -3 * run - low * 5 + sin(t) * 3 * walk + hurt * 8)
        def leg(x, ph, base):
            hip = P(x, 5); fx = x + (cos(t + ph) * (6 + 3 * run)) * walk + (0 if x > 0 else -scrape * 4); fy = -1.5 - max(0, sin(t + ph)) * 5 * walk - (scrape * 2 if x < 0 and base > .4 else 0); kn, ft = two_bones(hip, (fx, fy), 8, 8, bend=1 if x < 0 else -1); f.limb([(*hip, 4), (*kn, 2.5)], H, base=base); f.limb([(*kn, 2.2), (*ft, 1.6)], H, base=base); f.put(f.poly([(ft[0] - 2.6, ft[1] - .4), (ft[0] + 1.8, ft[1] - .4), (ft[0] + 2, ft[1] + 1.8), (ft[0] - 3.4, ft[1] + 1.8)]), BONE, base - .1)
        leg(-9, 2.6, .22); leg(13, .6, .22)
        f.tail([P(18, -5), P(23, -8 + 2 * sin(t)), P(25, -3 + 2 * sin(t))], 1.2, .7); f.put(f.tail([P(18, -5), P(23, -8 + 2 * sin(t)), P(25, -3 + 2 * sin(t))], 1.2, .8), H, .4)
        for k in range(9): x = -12 + k * 3.6; f.put(f.poly(P.pts([(x - 3, -8), (x + 2.5 + run * 2, -16 + abs(k - 2) * .9), (x + 3, -7)])), HAIR, .45)
        f.put(f.poly(P.pts([(-17, -6), (-8, -13), (5, -11), (16, -9), (20, -1), (16, 7), (3, 9), (-10, 9), (-17, 4)]), True), H, .5, shade=.09 * (((f.x * 1.3 + f.y * 2) % 7) < 1.2)); body = f.last
        f.put(f.poly(P.pts([(-3, -13), (6, -12), (8, 9), (-1, 10)])), RED, .5); m = f.last
        for y in range(-10, 9, 4): f.mark(f.oval(P(2 + y * .1, y), 1.2, 1.2), GOLD[3], m)
        f.line([P(-3, -12), P(-1, 9)], GOLD[3], m); f.line([P(5.6, -12), P(7.4, 8)], GOLD[2], m)
        h = At(*P(-15, -1), -low * 16 + run * 4 + hurt * 20 + 2 * sin(t + 1)); f.put(f.poly(h.pts([(4, -10), (-6, -9), (-14, -2), (-19, 0), (-19, 6), (-10, 9), (3, 9)]), True), H, .56)
        f.put(f.oval(h(-19, 3), 2.2, 3.6, h.a), PINK, .5); f.dot(h(-20, 1.6), INK); f.dot(h(-20, 4), INK); f.put(f.poly(h.pts([(0, -8), (3, -17), (7, -9)])), H, .42); f.mark(f.poly(h.pts([(2, -9), (3.4, -14), (5, -9)])), PINK[1])
        f.put(f.poly(curve(h.pts([(-13, 6), (-18, 4), (-19, -5), (-15.4, 1), (-11, 3)]), True)), BONE, .8); f.over(f.oval(h(-7, -3), 1.7, 1.5), FIRE[3]); f.dot(h(-8, -3.5), INK, 1, 2); f.line([h(-10, -6), h(-5, -4.6)], INK); f.limb(h.rods([(-3, -9, 1), (-3, 8, 1)]), GOLD, base=.6)
        leg(-7, 0, .5); leg(15, 3.5, .5)
        for k in range(int(steam * 3)): f.put(f.oval(h(-24 - k * 4, 4 - k * 2), 2.6 - k * .4, 2.2 - k * .4), WHITE, .7, line=None)
        return f
    def attack(self, i, n): k = lambda *q: swing(i, *q); return self.pose(t=0, low=k((0, 0), (3, 1), (R, .8), (13, 0)), scrape=(i % 4) / 3 if i < R else 0, steam=1 if i in (2, 3, 4, 6, 7) else 0, run=k((0, 0), (R, 1), (13, .6)))

class Ghost(Creature):
    """The fire-mouthed ghost of the night fields. Drifts after her and breathes flame"""
    name = 'Ghost'; cell = (90, 90); chunk = 4; frames = {'Idle': 8, 'Attack': 14, 'Hit': 5, 'Defeat': 9}; G = ramp('3b2a78 6a62b8 a3b4e6 dcecff ffffff')
    def pose(self, t=0, walk=0, breath=0., arms=0., back=0., hurt=0.):
        f = self.fig(); G = self.G; y = -44 + 2 * sin(t); P = At(back * 4 + hurt * 4, y, back * 12 + hurt * 14)
        hair = [P(4, -8), P(14, -4 + 2 * sin(t)), P(17, 10 + 2 * sin(t + 1)), P(22, 22 + 2 * sin(t + 2))]
        for k in range(5): q = [(x + (k - 2) * 1.8 * j / 3 + k * .5, yy + k * 1.2 - j * (k % 2) * 2) for j, (x, yy) in enumerate(hair)]; f.put(f.tail(q, 3.6, .8), HAIR, .25 + .1 * k)
        def arm(x, base, ph): s = P(x, 9); h = (s[0] - 13 - arms * 3, s[1] + 3 - arms * 9 + 2 * sin(t + ph)); e, h = two_bones(s, h, 8, 8, -1); f.limb([(*s, 2), (*e, 1.7), (*h, 1.2)], G, base=base); [f.limb([(*h, .9), (h[0] - 4, h[1] + d + 1, .5)], G, base=base, line=None) for d in (-3, 0, 3)]
        arm(3, .3, 1); body = [P(-5, 6), P(5, 6), P(9, 16)] + [(P(0, 0)[0] + 9 - k * 3.4 + 2 * sin(t + k * .6) + 3, y + 40 + (5 if k % 2 else -2) + sin(t * 2 + k)) for k in range(6)] + [P(-8, 17)]
        m = f.put(f.poly(body), WHITE, .62, shade=-.16 * (np.sin((f.x + f.y * .22) * .95 + sin(t)) > .55)); f.mark(np.abs(f.y - f.x * .12 - P(0, 20)[1]) < 1.1, RED[2], m); f.mark(np.abs(f.y - f.x * .12 - P(0, 23)[1]) < .6, RED[2], m)
        f.put(f.poly([P(-6, 6), P(5, 5), P(8, 20), P(4, 20)]), WHITE, .72); f.mark(np.abs(f.x - P(0, 0)[0] - (f.y - P(0, 13)[1]) * .75) < .7, RED[2], f.last); arm(-4, .55, 0)
        h = At(*P(-1, -2), back * 10); f.put(f.oval(h(0, 0), 8, 9), G, .62); face = f.last; f.put(f.poly(h.pts([(-6, -8), (0, -12), (8, -8), (10, 3), (5, 6), (4, -3)]), True), HAIR, .4)
        o = 2.2 + breath * 2.6; f.over(f.oval(h(-4.6, 4.2), 3.2 + breath, o), INK); f.over(f.oval(h(-4.8, 4.8), 2.4 + breath, o * .74), FIRE[1]); f.over(f.oval(h(-5, 5.2), 1.6 + breath * .6, o * .5), FIRE[3])
        f.flame(h(-7 - breath * 1, 4), 3.2 + breath * 4, t * 2, lean=-.5 - breath * .5)
        for x in (-5, 1): f.over(f.oval(h(x, -2.4), 1.8, 2), INK); f.dot(h(x - .5, -2.8), FIRE[3], 1, 1)
        f.mark(f.oval(h(-3, -6), 1, 1), RED[2]); return f
    def idle(self, i, n): return self.pose(TAU * i / n)
    def attack(self, i, n): k = lambda *q: swing(i, *q); return self.pose(TAU * i / n, breath=k((0, 0), (4, .1), (R, 1), (11, .8), (13, 0)), arms=k((0, 0), (4, .5), (R, 1), (13, 0)), back=k((0, 0), (4, 1), (R, -.7), (13, 0)))

# ---------------------------------------------------------------- 31 to 40: festival, bronze and stone

class Yali(Creature):
    """A young yali that has stepped down from its pillar, still painted. Crouches and leaps"""
    name = 'Yali'; cell = (110, 84); chunk = 6; S = STONE; MANE = RED
    def pose(self, t=0, walk=0, crouch=0., leap=0., mouth=.25, hurt=0.):
        f = self.fig(); S = self.S; b = .8 * sin(t) * (1 - walk) + 1.4 * abs(sin(t)) * walk; P = At(2, -20 + b + crouch * 6 - leap * 2, crouch * -7 + leap * 16 + hurt * 10)
        def leg(x, ph, base, hind):
            hip = P(x, 3); fx = x + 2 + 7 * cos(t + ph) * walk + leap * (12 if hind else -10); fy = -2 - max(0, sin(t + ph)) * 5 * walk - leap * (2 if hind else 13); kn, ft = two_bones(hip, (fx, fy), 9.5, 9.5, bend=-1 if hind else 1)
            f.limb([(*hip, 4.6 if hind else 3.8), (*kn, 2.8)], S, base=base); f.limb([(*kn, 2.8), (*ft, 2.2)], S, base=base); q = kn + (ft - kn) * .6; f.mark(f.oval(q, 3.2, 1.3), GOLD[3], f.last); f.put(f.oval((ft[0] - 1.6, ft[1] + .2), 3.8, 2.3), S, base + .06); [f.dot((ft[0] - 4 + k * 2, ft[1] + 1), S[0]) for k in range(2)]
        leg(-10, 2.6, .28, 0); leg(13, .6, .28, 1)
        q = [P(18, -4), P(27, -7), P(29, -18 + 2 * sin(t)), P(23, -24 + 2 * sin(t)), P(20, -18)]; f.put(f.tail(q, 2.2, 1.4), S, .45); f.put(f.poly([(q[-1][0] + a * r_, q[-1][1] + b_ * r_) for a, b_, r_ in ((0, -7, 1), (3, -2, 1), (6, 1, 1), (1, 3, 1), (-4, 4, 1), (-3, -1, 1))], True), self.MANE, .55)
        f.put(f.poly(P.pts([(-15, -7), (-4, -9), (8, -8), (18, -8), (20, 1), (13, 6), (0, 4), (-12, 8), (-17, 1)]), True), S, .55); body = f.last
        for k in range(4): f.mark(np.abs(np.hypot(f.x - P(12, 0)[0], f.y - P(12, 0)[1]) - 2 - k * 2.2) < .5, S[1], body & (np.hypot(f.x - P(12, 0)[0], f.y - P(12, 0)[1]) < 7))
        f.put(f.poly(P.pts([(-3, -10), (8, -9), (9, 2), (3, 6), (-3, 2)])), self.MANE, .5); f.line(P.pts([(-3, 2), (3, 6), (9, 2)]), GOLD[3], f.last); f.line(P.pts([(-3, -1), (3, 3), (9, -1)]), GOLD[3], f.last)
        h = At(*P(-15, -11), leap * -14 + crouch * 8 + hurt * 16 + 1.5 * sin(t + .6))
        for k in range(7): a = math.radians(-100 + k * 34); f.put(f.oval(h(3 + 10 * cos(a), 1 + 10.5 * sin(a)), 4.6, 4.6), self.MANE, .5); f.mark(f.oval(h(3 + 10.4 * cos(a), 1 + 10.8 * sin(a)), 1.4, 1.4), self.MANE[4], f.last)
        m = 3 + mouth * 7; f.put(f.poly(h.pts([(2, 4), (-9, 4 + m), (-12, 2 + m), (-10, 7 + m), (1, 10 + m * .3)]), True), S, .42); f.over(f.poly(h.pts([(0, 2), (-11, 2), (-10, 3 + m), (0, 7)])), RED[1]); f.put(f.poly(h.pts([(-1, 5), (-9, 4 + m * .7), (-3, 7)])), PINK, .6, line=None)
        f.put(f.poly(h.pts([(6, -9), (-3, -10), (-8, -5), (-15, -5), (-16, 1), (-10, 3), (3, 4), (8, 0)]), True), S, .6); f.put(f.poly(h.pts([(4, -8), (6, -15), (9, -7)])), S, .5); f.dot(h(-15, -4), INK, 2, 1)
        for x in (-13, -9, -5): f.put(f.poly(h.pts([(x - 1.4, 1.5), (x + 1.6, 2), (x - .4, 6 if x < -11 else 4.4)])), WHITE, .9, line=None)
        f.put(f.oval(h(-4, -4.4), 3.2, 3), WHITE, .95); f.dot(h(-5.6, -5), INK, 2, 2); f.line([h(-8, -7.6), h(-1, -8.4)], RED[1]); f.line([h(-8, -8.4), h(-1, -9.4)], RED[2]); f.put(f.oval(h(1, -9.6), 1.6, 1.6), GOLD, .8)
        leg(-7, 0, .55, 0); leg(16, 3.5, .55, 1); return f
    def attack(self, i, n): k = lambda *q: swing(i, *q); return self.pose(0, crouch=k((0, 0), (5, 1), (R, 0), (13, 0)), leap=k((0, 0), (5, 0), (R, 1), (11, .8), (13, 0)), mouth=k((0, .25), (5, .1), (R, 1), (13, .25)))

class Drummer(Person):
    """A bronze temple drummer that never stopped playing. Its beat runs along the floor"""
    name = 'Drummer'; cell = (90, 84); skin = BRONZE; chunk = 5; hip = 21; leg = (10.5, 10.5)
    def pose(self, t=0, walk=0, a=0., b=0., lean=0., hurt=0., ring=0.):
        f = self.fig(); y = .7 * sin(t) * (1 - walk) + walk * abs(sin(t)); H = (3 + lean * .1, -22 + y); T = At(*H, -lean + hurt * 14); self.legs(f, t, walk, H, 1, .3, r=2.8)
        D = At(*T(-10, 4), -14 - lean * .4); drum = lambda s: D(0, s)
        self.reach(f, T(3, -14), D(-5, -13 - 9 * a), .34, bend=-1, r=2.2); hf = D(-5, -13 - 9 * a); f.limb([(*hf, .8), (hf[0] - 5, hf[1] + 3 - a * 5, .9)], WOOD, base=.7)
        self.legs(f, t, walk, H, 0, .5, r=2.8)
        f.put(f.poly([T(-7, -3), T(7, -3), (H[0] + 9, H[1] + 9), (H[0] + 5, H[1] + 13), (H[0] - 6 - walk * 2 * sin(t), H[1] + 13), (H[0] - 8, H[1] + 8)]), WHITE, .6, shade=-.14 * (np.sin(f.x * 1.5) > .4)); f.mark(np.abs(f.y - H[1] - 11.2) < .9, GOLD[2], f.last); f.put(f.poly([T(-2, -3), T(4, -3), (H[0] + 3, H[1] + 12), (H[0] - 1, H[1] + 12)]), RED, .5)
        f.put(f.poly(T.pts([(-6, -1), (6, -1), (8, -10), (7, -17), (-6, -17), (-7.5, -10)]), True), self.skin, .5); body = f.last; f.line(T.pts([(-6, -15), (0, -9), (6, -15)]), GOLD[3], body); f.mark(f.oval(T(0, -8.4), 1.7, 1.7), RED[2], body); f.limb(T.rods([(-7, -2.6, 1.4), (7, -2.6, 1.4)]), GOLD, base=.6)
        h = At(*T(-1, -20), -lean * .4 + hurt * 16 + 3 * sin(t)); f.put(f.oval(h(0, -4), 5.8, 6.4), self.skin, .55); f.put(f.poly(h.pts([(-6.4, -6), (-6.4, -9), (-5, -10), (-5, -12), (-3.4, -13), (-3.4, -15.5), (-1.6, -16.5), (0, -21), (1.6, -16.5), (3.4, -15.5), (3.4, -13), (5, -12), (5, -10), (6.4, -9), (6.4, -6), (0, -7.6)])), GOLD, .6); m = f.last; f.line([h(-5, -10), h(5, -10)], GOLD[1], m); f.line([h(-4, -13.4), h(4, -13.4)], GOLD[1], m); f.mark(f.oval(h(-1, -8.4), 1.1, 1.1), RED[2])
        f.dot(h(-5, -4.6), INK, 4, 3); f.dot(h(-5, -4), FIRE[3], 3, 1); f.limb([(*h(-5.4, -1.4), .9), (*h(-1, -.8), .9)], HAIR, base=.3, line=None); f.dot(h(-7, -3), self.skin[3], 2, 2); f.put(f.oval(h(3.4, -1), 1.6, 2.2), GOLD, .7)
        f.line([T(6, -16), D(2, -10)], RED[1]); f.put(f.poly(D.pts([(-6, -10), (6, -10), (7.4, 0), (6, 10), (-6, 10), (-7.4, 0)]), True), WOOD, .55); m = f.last
        for k in range(-3, 4): f.line([D(k * 2.1, -10), D(k * 2.1 + 1, 0), D(k * 2.1, 10)], BONE[2], m)
        for s in (-10, 10): f.put(f.oval(D(0, s), 7, 2.4, D.a), BONE, .75); f.mark(f.oval(D(0, s), 3.2, 1.1, D.a), INK)
        hn = D(2, -14 - 9 * b); self.reach(f, T(-2, -14), hn, .56, bend=1, r=2.2, ring=GOLD[4]); f.limb([(*hn, .8), (hn[0] - 6, hn[1] + 3 - b * 5, 1)], WOOD, base=.7)
        if ring > 0:
            for s in (-1, 1): f.line(curve([(s * (18 + 14 * ring) - 3, -1), (s * (20 + 15 * ring) - 3, -8), (s * (17 + 13 * ring) - 3, -15)], False), GOLD[4 if ring < .5 else 3])
        return f
    def idle(self, i, n): t = TAU * i / n; return self.pose(t, a=.25 + .25 * sin(2 * t), b=.25 - .25 * sin(2 * t))
    def move(self, i, n): t = TAU * i / n; return self.pose(t, 1, a=.2 + .2 * sin(t), b=.2 - .2 * sin(t), lean=4)
    def attack(self, i, n): k = lambda *q: swing(i, *q); return self.pose(0, a=k((0, .2), (5, 1.1), (R, 0), (13, .2)), b=k((0, .2), (5, 1.1), (R, 0), (13, .2)), lean=k((0, 0), (5, -9), (R, 12), (10, 10), (13, 0)), ring=max(0, (i - R + 1) / 6) if R <= i <= R + 4 else 0)

class Lampling(Creature):
    """A brass temple lamp on thin legs. Runs at her, flares up and bursts"""
    name = 'Lampling'; cell = (70, 84); chunk = 4
    def pose(self, t=0, walk=0, flare=0., squat=0., hurt=0., shake=0.):
        f = self.fig(); b = .6 * sin(t) + walk * 2 * abs(sin(t)); P = At(shake, -14 + b + squat * 5, -9 * walk + 4 * sin(t) * walk + hurt * 14)
        for s, base in ((1, .3), (-1, .5)):
            p = t + (math.pi if s > 0 else 0); ft = (s * 4 + walk * 8 * cos(p), -1.8 - walk * 5 * max(0, sin(p))); hip = P(s * 3, 0); kn, ft = two_bones(hip, ft, 7.5, 7.5, 1); f.limb([(*hip, 1.7), (*kn, 1.5), (*ft, 1.3)], BRASS, base=base); f.put(f.poly([(ft[0] + 2, ft[1] - 1), (ft[0] + 2, ft[1] + 1.8), (ft[0] - 5, ft[1] + 1.8), (ft[0] - 2, ft[1] - 1)]), BRASS, base)
        prof = [(9, 2), (10, -1), (6, -4), (3.4, -7), (4.6, -10), (3, -13), (3, -17), (5, -19), (2.8, -22), (4, -24), (11, -26), (14, -29), (13, -31)]
        f.put(f.poly(P.pts([(-x, y) for x, y in prof] + [(x, y) for x, y in prof[::-1]])), BRASS, .55, depth=5); m = f.last
        for y, w in ((-1, 10), (-10, 5), (-19, 5), (-27, 12)): f.line([P(-w, y), P(w, y)], BRASS[1], m); f.line([P(-w, y - 1), P(w * .2, y - 1)], BRASS[4], m)
        for x in (-3.4, 1): f.over(f.oval(P(x - 1, -14.6), 1.8, 2), INK); f.dot(P(x - 1.6, -15), FIRE[3 if flare < .5 else 4], 2, 1)
        f.line([P(-5, -11), P(-2, -10.4), P(1, -11.4)], INK)
        for s in (-1, 1): q = P(s * 5, -18); f.limb([(*q, 1.2), (q[0] + s * 5, q[1] + 3 + 2 * sin(t + s), 1.1), (q[0] + s * 8, q[1] - 2 - 6 * flare + 2 * sin(t + s), 1.3)], BRASS, base=.5)
        f.put(f.poly(P.pts([(-2, -30), (-1.6, -36), (0, -39), (1.6, -36), (2, -30)])), BRASS, .7)
        for k, x in enumerate((-12, -6, 6, 12)): f.flame(P(x, -31), 3.6 + flare * 3.6, t * 2 + k * 1.7, lean=.25 * walk)
        if flare > .6: f.flash((255, 230, 140), (flare - .6) * 1.1)
        return f
    def attack(self, i, n): k = lambda *q: swing(i, *q); return self.pose(i * 1.3, flare=k((0, 0), (R, 1), (13, .5)), squat=k((0, 0), (4, 1), (R, -.6), (13, 0)), shake=(-1) ** i if i < R else 0)

# ---------------------------------------------------------------- 41 to 50: shadow and eclipse

HIDE = ramp('3a0f3f 8a1f46 d6492e ff9a35 ffe28a')
class Puppet(Creature):
    """A leather shadow puppet without a hand to hold it. Folds away and unfolds behind her, then throws its knives"""
    name = 'Puppet'; frames = {'Idle': 8, 'Attack': 14, 'Hit': 5, 'Defeat': 9}; cell = (100, 106); chunk = 4
    def pose(self, t=0, walk=0, fold=1., arm=(0., 0.), kick=0., tilt=0., knives=1, hurt=0.):
        f = self.fig(); X = lambda x: x * fold; y = -24 + 1.6 * sin(t); P = At(0, y, tilt + 3 * sin(t) + hurt * 16)
        def piece(ps, R=HIDE, base=.55, holes=()):
            m = f.put(f.poly([(X(x), yy) for x, yy in ps]), R, base, flat=True)
            for x, yy, r in holes: f.mark(f.oval((X(x), yy), r * max(fold, .3), r), INK, m)
            return m
        def bone(a, ang, l, w, R=HIDE, base=.55):
            A = At(*a, ang); piece(A.pts([(-w, 0), (w, 0), (w * .7, l), (-w * .7, l)]), R, base, [(*A(0, l * k), .8) for k in (.3, .6)]); f.mark(f.oval((X(A(0, 0)[0]), A(0, 0)[1]), 1, 1), GOLD[4]); return A(0, l)
        for s in (0, 1): f.line([(X(P(-9 + s * 16, -20)[0]), P(0, -20)[1]), (X(-14 + s * 26), -91)], VIOLET[1])            # its strings go up into the dark
        def arm_(s, a, base):
            e = bone(P(s * 7, -15), P.a + s * -34 + a, 10, 2.2, base=base); h = bone(e, P.a + s * -8 + a * 1.6 + 60, 9, 1.8, base=base)
            if knives: K = At(*h, P.a + a * 1.6 + 40); piece(K.pts([(-1.2, 0), (1.2, 0), (2.4, 7), (0, 13), (-2.4, 7)]), COLD, .75)
        def leg_(s, base): k = bone(P(s * 4, 0), -s * 12 + 8 * sin(t + s) - kick * 30 * (s < 0), 11, 2.8, base=base); q = bone(k, 10 + 8 * sin(t + s + 1), 10, 2.2, base=base); piece([(q[0] + 2, q[1] - 1), (q[0] + 2, q[1] + 2), (q[0] - 7, q[1] + 2), (q[0] - 3, q[1] - 1)], base=base)
        arm_(1, arm[1], .3); leg_(1, .3); leg_(-1, .5)
        piece(P.pts([(-8, -4), (8, -4), (13, 8), (6, 6), (4, 11), (0, 7), (-4, 11), (-6, 6), (-13, 8)]), GREEN, .5, [(*P(x, 3), 1.1) for x in (-7, -2.4, 2.4, 7)]); piece(P.pts([(-6, -3), (6, -3), (8, -16), (4, -18), (-4, -18), (-8, -16)]), HIDE, .55, [(*P(x, yy), .9) for x, yy in ((-4, -13), (0, -14), (4, -13), (-2, -9), (2, -9), (0, -6))]); piece(P.pts([(-7, -5), (7, -5), (7, -2), (-7, -2)]), GOLD, .7)
        h = At(*P(-1, -18), tilt * .4 + hurt * 14); piece(h.pts([(-3, 0), (4, 0), (6, -6), (4, -12), (-5, -12), (-7, -8), (-12, -6), (-7, -4), (-7, -1)]), HIDE, .75); piece(h.pts([(-7, -10), (7, -10), (9, -14), (6, -14), (7, -18), (4, -18), (4, -22), (2, -22), (0, -29), (-2, -22), (-4, -22), (-4, -18), (-7, -18), (-6, -14), (-9, -14)]), GOLD, .65, [(*h(x, yy), .9) for x, yy in ((-3.4, -12.6), (0, -12.6), (3.4, -12.6), (-2, -16.4), (2, -16.4), (0, -20))])
        f.over(f.poly([(X(x), yy) for x, yy in h.pts([(-6, -8), (-2, -10), (1, -8), (-2, -6.4)])]), WHITE[4]); f.dot((X(h(-3.4, -8)[0]), h(0, -8.6)[1]), INK, 2, 2); piece(h.pts([(5, -7), (9, -3), (6, 1)]), GOLD, .6); arm_(-1, arm[0], .6); return f
    def idle(self, i, n): t = TAU * i / n; return self.pose(t, arm=(8 * sin(t), -8 * sin(t)))
    def attack(self, i, n):          # turns like a card, throws
        k = lambda *q: swing(i, *q); return self.pose(0, arm=(k((0, 0), (5, 95), (R, -10), (13, 0)), k((0, 0), (5, 110), (R, 0), (13, 0))), tilt=k((0, 0), (5, 10), (R, -14), (13, 0)), knives=i < R or i > 11, kick=k((0, 0), (5, 1), (R, 0), (13, 0)))

class Moth(Creature):
    """An eclipse moth. Flies over and lets burning dust fall"""
    name = 'Moth'; frames = {'Idle': 8, 'Attack': 14, 'Hit': 5, 'Defeat': 9}; cell = (110, 96); pivot = (55, 62); chunk = 4; W = ramp('1a0c38 3a1c66 6b349c b06ad0 f2b8ff')
    def pose(self, t=0, walk=0, flap=0., drop=0., hurt=0.):
        f = self.fig(); W = self.W; y = -12 - 2 * flap + drop * 3; P = At(0, y, hurt * 24)
        def wing(s, far):
            k = .72 + .3 * (1 - abs(flap)); up = -flap * 16; g = lambda x, yy: P(s * x * k, yy + up * (x / 26))
            f.put(f.poly([g(2, 2), g(12, 4), g(20, 11), g(16, 20), g(12, 17), g(8, 21), g(3, 10)], True), W, .34 if far else .44, power=.3); f.mark(f.oval(g(12, 11), 2.6, 2.6), FIRE[2]); f.mark(f.oval(g(12, 11), 1.6, 1.6), INK)
            m = f.put(f.poly([g(1, -3), g(9, -14), g(24, -19), g(33, -14), g(28, -8), g(29, -2), g(20, 3), g(9, 5)], True), W, .42 if far else .55, power=.3); c = g(20, -8)
            for a in (.25, .5): f.line([g(3, -2), g(27, -16 + a * 24)], W[1], m)
            f.mark(f.oval(c, 5.2, 5.2), GOLD[3], m); f.mark(f.oval(c, 4, 4), INK, m); f.mark(f.oval((c[0] - 1, c[1] - 1), 1.6, 1.6), NIGHT[2], m); f.line([g(29, -14), g(27, -8), g(27, -3)], W[4], m)
        wing(1, 1); wing(-1, 0)
        f.put(f.poly(P.pts([(-4, -2), (4, -2), (5, 8), (1 + drop * 1, 20), (-1, 20), (-5, 8)]), True), GOLD, .45); m = f.last
        for k in range(5): f.line([P(-6, 3 + k * 3.4), P(6, 3 + k * 3.4)], W[1], m)
        f.put(f.oval(P(0, -4), 6, 5.4), WHITE, .6); f.put(f.oval(P(-1, -10), 4.4, 4), W, .55)
        for x in (-3, 1.6): f.put(f.oval(P(x, -10), 1.9, 2.1), FIRE, .75, line=None)
        for s in (-1, 1): q = curve([P(s, -13), P(s * 5, -19 + sin(t)), P(s * 11, -20 + 2 * sin(t))], False, 5); f.line(q, GOLD[3]); [f.line([q[j], (q[j][0] + s, q[j][1] + 3)], GOLD[2]) for j in range(3, len(q), 2)]
        if drop > .3:
            for k in range(5): f.dot(P(-4 + k * 2, 22 + (k * 5 % 7) * drop), FIRE[2 + k % 3], 2, 2)
        return f
    def idle(self, i, n): t = TAU * i / n * 2; return self.pose(t, flap=sin(t))
    def attack(self, i, n): return self.pose(0, flap=swing(i, (0, 0), (4, 1), (R, -1), (13, 0)), drop=swing(i, (0, 0), (4, 0), (R, 1), (10, .8), (13, 0)))

class Husk(Creature):
    """The mud of a dead rice field, risen with a painted pot for a head and the drought burning inside. Broken, it goes on as two"""
    name = 'Husk'; cell = (120, 104); chunk = 7; C = ramp('4a3350 7d6068 b0907c d8bd96 f4e4bc'); big = 1.
    def pose(self, t=0, walk=0, arm=0., lean=0., glow=0., hurt=0.):
        f = self.fig(); C = self.C; k = self.big; b = 1 * sin(t) * (1 - walk) + 2 * abs(sin(t)) * walk; rng = np.random.default_rng(4); O = At(0, 0, 0, k)
        crack = np.zeros(f.x.shape, bool); g = rng.uniform(-1, 1, (90, 2)) * (40, 34) * k + (0, -30 * k); d = np.sort(np.hypot(f.x[..., None] - g[:, 0], f.y[..., None] - g[:, 1] - b), -1); crack = d[..., 1] - d[..., 0] < .9; hot = np.sin(f.x * .16 / k + 1) + np.sin(f.y * .2 / k) + glow * 2 > .35
        def clay(m, base):
            m = f.put(m, C, base)
            if m.any(): inner = nd.binary_erosion(m); f.mark(crack, C[0], inner); f.mark(crack & hot, FIRE[2 if glow < .5 else 3], inner)
        def leg(s, base):
            p = t + (math.pi if s > 0 else 0); ft = np.array([s * 7 + walk * 7 * cos(p), -3 - walk * 5 * max(0, sin(p))]); hip = np.array([s * 5 + lean * .1, -22 + b]); kn = (hip + ft) / 2 + (-2, 0); clay(f.rods([(*O(*hip), 5 * k), (*O(*kn), 5.4 * k), (*O(*ft), 5 * k)]), base); clay(f.poly(O.pts([(ft[0] + 6, ft[1] - 2), (ft[0] + 6, ft[1] + 3), (ft[0] - 9, ft[1] + 3), (ft[0] - 7, ft[1] - 2)])), base)
        def arm_(s, base, up):
            sh = B(s * 15, -22); a = math.radians(90 + 10 * s - up * 150 + 6 * sin(t + s)); e = (sh[0] - 11 * k * cos(a) * (1 if up else .4) + s * 2 * k, sh[1] + 12 * k * sin(a)); h = (e[0] - 12 * k * cos(a) - 3 * k, e[1] + 12 * k * sin(a)); clay(f.rods([(*sh, 5.4 * k), (*e, 4.6 * k)]), base); clay(f.rods([(*e, 5 * k), (*h, 7 * k)]), base + .04)
        B = At(*O(lean * .16, -22 + b), -lean + hurt * 10, k); leg(1, .3); arm_(1, .32, arm); leg(-1, .5)
        for j, (x, l) in enumerate(((9, 9), (12, 13), (15, 10), (17, 7))): f.limb([(*B(x, -25), 1), (*B(x + 2 + j, -26 - l), .5)], GOLD, base=.35)
        clay(f.poly(B.pts([(-11, 0), (11, 0), (17, -12), (18, -24), (9, -30), (-10, -30), (-18, -24), (-15, -11)]), True), .52)
        if k > .8: f.over(f.oval(B(-2, -15), 5 + glow, 5.6 + glow), INK); f.over(f.oval(B(-2, -14.6), 3.8 + glow, 4.4 + glow), FIRE[1]); f.over(f.oval(B(-2, -13.8), 2.4 + glow, 3 + glow), FIRE[3])
        h = At(*B(-4, -31), -lean * .3 + hurt * 12, k * (1 if k > .8 else 1.35)); f.put(f.poly(h.pts([(-5, 3), (5, 3), (9, -2), (9, -8), (4, -13), (-5, -13), (-10, -8), (-10, -2)]), True), ORANGE, .56); m = f.last
        f.put(f.poly(h.pts([(-6, -12), (5, -12), (7, -16), (-8, -16)])), ORANGE, .66); f.line([h(-6, -15), h(5, -15)], INK)
        for x in (-9, -5, -1, 3, 7): f.mark(f.oval(h(x, -10.4), .8, .8), WHITE[3], m)                 # a row of rice-flour dots
        for ps in (((-9, -8), (-3.4, -5.6), (-4, -3), (-8, -4)), ((5, -8), (-.8, -5.6), (0, -3), (4, -4))): f.mark(f.poly(h.pts(ps)), INK, m); c = np.mean(ps, 0); f.mark(f.oval(h(*c), 1.4, 1), FIRE[3], m)
        f.line(h.pts([(-8, .4), (-6, -1), (-4, 1), (-2, -.6), (0, 1), (2, -1), (4, .4)]), INK, m); f.line(h.pts([(-6, 0), (-4, 2), (-2, .4), (0, 2), (2, 0)]), FIRE[2], m)
        arm_(-1, .55, arm); return f
    def attack(self, i, n): q = lambda *a: swing(i, *a); return self.pose(0, arm=q((0, 0), (5, 1), (R, .22), (10, .22), (13, 0)), lean=q((0, 0), (5, -9), (R, 14), (10, 13), (13, 0)), glow=q((0, 0), (5, 1), (R, 1), (13, 0)))

class Shard(Husk):
    """Half a Husk, small and quick"""
    name = 'Shard'; cell = (70, 60); big = .5; chunk = 4

ALL = {c.name: c for c in (Crab, Harpooner, Kingfisher, Cobra, Boar, Ghost, Yali, Drummer, Lampling, Puppet, Moth, Husk, Shard)}
if __name__ == '__main__': build_all(ALL, OUT, 'Enemy_Animations.json', 'draw_beasts.py')
