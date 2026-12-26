"""Heads, wings, hair and drums for the folklore characters, drawn large and shaded like the pictures they are joined to.

Every part faces left and is made around 0, 0, the place where it joins the body.
"""
import numpy as np
from scipy import ndimage as nd
import build_enemies as be
from build_enemies import Layer, about, ease
from scales import Paint, ramp, scale_shade, spline

HORN = [(24, 16, 20), (66, 48, 44), (120, 94, 74), (182, 156, 118), (240, 224, 180)]
GOLD = [(66, 32, 14), (146, 84, 24), (214, 146, 40), (248, 200, 84), (255, 238, 170)]
BONE = [(110, 84, 62), (190, 164, 124), (240, 226, 186), (255, 252, 232)]
DARK = [(10, 5, 12), (30, 16, 24)]

def fine(L):
    """Four points for each pixel, so that a turned or enlarged part has no pinholes."""
    out = Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); out.p = np.concatenate([L.p + (dx, dy) for dx in (-.25, .25) for dy in (-.25, .25)]); out.c = np.tile(L.c, (4, 1)); out.a = np.tile(L.a, 4) * .3; return out
def placed(L, scale=1., move=(0, 0), turn=0., flip=1):
    out = Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); out.p = about(turn, (0, 0))(L.p * (flip * scale, scale)) + move; out.c = L.c; out.a = L.a * scale ** 2; return out
def joined(*layers):
    """Several layers as one, the later ones on top."""
    out = Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); out.p, out.c, out.a = (np.concatenate([getattr(L, n) for L in layers]) for n in 'pca'); return out

def fur(P, seed=1, along=(1., .5), size=2.):
    """Short strokes of light and dark, combed in one direction."""
    r = np.random.default_rng(seed).normal(0, 1, (P.h, P.w)); a = np.degrees(np.arctan2(along[1], along[0])); s = nd.gaussian_filter(r, .8 * size); t = 0
    for k in range(-5, 6): t = t + nd.shift(s, (np.sin(np.radians(a)) * k * size * 1.6, np.cos(np.radians(a)) * k * size * 1.6), order=1, mode='wrap')
    return .16 * t / t.std()
def eye(P, x, y, w, h, colour, tilt=0., pupil=.35):
    e = ((P.xx - x) / w) ** 2 + ((P.yy - y - (P.xx - x) * tilt) / h) ** 2; P.fill(e < 1, [tuple(np.array(colour) * .5), colour, (255, 250, 210)], depth=w * .7, line=w * .3, base=.75, round_=1); P.fill(((P.xx - x + w * .1) / (w * pupil)) ** 2 + ((P.yy - y) / (h * .8)) ** 2 < 1, DARK, line=0)

def buffalo(cols, horn=HORN, ring=True):
    P = Paint(-320, -380, 520, 520); f = fur(P, 3, (1., .45)); m = P.mask
    P.rod([(-60, -120, 26), (-10, -190, 26), (30, -262, 19), (34, -330, 5)], horn, depth=22, line=6, base=.36, tex=.14 * np.sin((P.yy * 1.2 - P.xx * .5) / 5.5))
    P.fill(m([(-40, -150), (-100, -136), (-150, -92), (-212, -36), (-262, 6), (-282, 40), (-264, 76), (-214, 92), (-150, 78), (-90, 74), (-30, 96), (60, 150), (150, 120), (150, -40), (70, -130)]), cols, depth=80, line=7, base=.42, tex=f, round_=8)
    P.fill(m([(-222, -14), (-262, 4), (-284, 38), (-268, 74), (-222, 86), (-196, 60), (-200, 20)]), [tuple(np.array(c) * k + 18) for c, k in zip(cols, (.7, .75, .8, .9, .95))], depth=34, line=0, base=.44, round_=5)
    P.fill(m([(-262, 24), (-244, 18), (-236, 32), (-250, 42), (-264, 38)]), DARK, line=0); P.fill(m([(-262, 62), (-210, 60), (-150, 50), (-128, 56), (-156, 62), (-212, 70)]), DARK, line=0)
    P.fill(m([(-120, -112), (-84, -122), (-50, -106), (-62, -94), (-96, -96)]), cols, depth=14, line=4, base=.58, round_=3); eye(P, -88, -76, 17, 10, (255, 90, 30), .25)
    P.fill(m([(10, -100), (60, -70), (110, -78), (150, -50), (110, -30), (56, -36), (8, -60)]), cols, depth=24, line=6, base=.46, tex=f * .8, round_=4); P.fill(m([(40, -72), (80, -62), (124, -54), (90, -46), (48, -52)]), [(70, 20, 26), (150, 60, 56)], line=0, depth=10)
    P.rod([(-20, -128, 34), (44, -162, 33), (112, -210, 27), (150, -280, 18), (138, -350, 5)], horn, depth=28, line=7, base=.44, tex=.16 * np.sin((P.xx * .9 - P.yy * .55) / 6))
    P.fill(m([(-70, -160), (-30, -176), (4, -150), (-14, -112), (-44, -88), (-58, -118), (-78, -120)]), [tuple(np.array(c) * .6) for c in cols], depth=18, line=4, base=.45, tex=2 * f, round_=3)
    if ring: P.rod([(-262, 44, 6), (-282, 66, 6), (-276, 96, 6), (-250, 98, 6), (-244, 70, 6)], GOLD, depth=8, line=4, base=.6, round_=2)
    return fine(P.layer())

def deer(cols, belly=BONE):
    P = Paint(-300, -470, 480, 640); f = fur(P, 5, (1., .5), 1.6); m = P.mask; X, Y = P.xx, P.yy
    def antler(dx, dy, base): 
        for pts in ([(-24, -136, 15), (6, -210, 13), (62, -280, 11), (70, -360, 8), (40, -440, 3)], [(4, -205, 10), (-40, -250, 8), (-58, -310, 3)], [(56, -276, 9), (110, -310, 7), (132, -372, 3)], [(70, -350, 8), (24, -380, 6), (0, -430, 2)]): P.rod([(x + dx, y + dy, r) for x, y, r in pts], GOLD, depth=11, line=5, base=base, round_=2, tex=.08 * np.sin((X + Y * 1.4) / 5))
    antler(-52, 6, .34); spots = np.zeros(X.shape)
    for x, y, r in ((10, 40, 11), (44, 78, 12), (70, 20, 12), (100, 70, 11), (18, -4, 8), (60, 120, 11), (108, 118, 10)): spots = np.maximum(spots, ((X - x) ** 2 + (Y - y) ** 2) < r * r)
    P.fill(m([(-30, -140), (-84, -128), (-120, -92), (-172, -46), (-224, -14), (-246, 14), (-232, 42), (-190, 50), (-130, 44), (-76, 56), (-30, 90), (20, 160), (140, 160), (130, 20), (60, -96)]), cols, depth=64, line=6, base=.46, tex=f * .8 + spots * .4, round_=7)
    P.fill(m([(-200, 22), (-150, 18), (-90, 26), (-40, 60), (10, 130), (0, 158), (-34, 100), (-84, 58), (-136, 48), (-192, 50), (-226, 40)]), belly, depth=26, line=0, base=.42, tex=f * .5, round_=4)
    P.fill(m([(-226, -14), (-250, 6), (-248, 28), (-224, 30), (-212, 6)]), DARK, depth=12, line=0, base=.5); P.fill(m([(-232, 34), (-180, 30), (-140, 20), (-176, 38), (-226, 44)]), DARK, line=0)
    P.fill(m([(-116, -100), (-82, -112), (-46, -96), (-60, -86), (-92, -88)]), cols, depth=12, line=4, base=.6, round_=3); eye(P, -80, -66, 18, 12, (140, 230, 90), .15, .3)
    P.fill(m([(-10, -110), (40, -140), (110, -158), (150, -150), (116, -104), (60, -74), (0, -70)]), cols, depth=22, line=6, base=.5, tex=f, round_=4); P.fill(m([(30, -112), (80, -132), (128, -142), (96, -108), (48, -90)]), [(110, 50, 50), (200, 130, 110)], line=0, depth=10)
    antler(0, 0, .5); P.rod([(-60, -128, 9), (-40, -140, 11), (-8, -140, 9)], GOLD, depth=8, line=3, base=.6, round_=2); return fine(P.layer())

def mane(colours, spirit):
    """The Spirit's long hair by itself, joined where it grows from her head."""
    L = spirit.l['body']; p, c = L.p, L.c; k = (p[:, 1] < 640) & (c[:, 0] > c[:, 2] + 6) & (p[:, 0] > 1545) & ((p[:, 0] > 1655) | ((((p - (1655, 285)) / (108, 105)) ** 2).sum(1) < 1)); out = Layer(np.zeros((1, 1, 3)), np.zeros((1, 1))); out.p = p[k] - (1585, 270); out.c = ramp(c[k].mean(1) / 178 * .95, colours); out.a = np.clip(L.a[k] * 1.6, 0, 1); return fine(out)

def wing(membrane, bone, span=520):
    """A bat's wing opened to the right and up from the shoulder at 0, 0."""
    k = span / 520; P = Paint(-int(60 * k), -int(420 * k), int(660 * k), int(720 * k)); q = lambda pts: [(x * k, y * k) for x, y in pts]; X, Y = P.xx / k, P.yy / k
    wrist = (150, -250); tips = [(330, -360), (500, -190), (540, 30), (420, 190), (230, 240)]; edge = [(0, 10), wrist, tips[0], (400, -270), tips[1], (478, -80), tips[2], (440, 90), tips[3], (310, 175), tips[4], (150, 160), (40, 130)]
    m = P.mask(q(edge), False); rib = np.zeros(X.shape)
    for t in tips: d = np.array(t, float) - wrist; n = np.hypot(*d); u = np.clip(((X - wrist[0]) * d[0] + (Y - wrist[1]) * d[1]) / n ** 2, 0, 1); rib = np.maximum(rib, np.exp(-np.hypot(X - wrist[0] - d[0] * u, Y - wrist[1] - d[1] * u) / 26))
    veins = .07 * np.sin(np.arctan2(Y - wrist[1], X - wrist[0]) * 46 + np.hypot(X, Y) / 40); P.fill(m, membrane, depth=30 * k, line=6 * k ** .5, base=.3, tex=.36 * rib + veins + fur(P, 8, (.6, 1.), 1.6) * .4, round_=5)
    for t in tips: mid = ((wrist[0] + t[0]) / 2 + (t[1] - wrist[1]) * -.06, (wrist[1] + t[1]) / 2 - 10); P.rod([(wrist[0] * k, wrist[1] * k, 10 * k), (mid[0] * k, mid[1] * k, 8 * k), (t[0] * k, t[1] * k, 3 * k)], bone, depth=9 * k, line=4 * k ** .5, base=.5, round_=2)
    P.rod([(0, 0, 24 * k), (50 * k, -130 * k, 18 * k), (wrist[0] * k, wrist[1] * k, 14 * k)], bone, depth=16 * k, line=5 * k ** .5, base=.5, round_=3); P.rod([(wrist[0] * k, wrist[1] * k, 11 * k), (138 * k, -300 * k, 9 * k), (108 * k, -330 * k, 2)], HORN, depth=9 * k, line=4 * k ** .5, base=.7, round_=2); return fine(P.layer())

def drum(skin=BONE):
    """A chenda, the tall drum of Kerala: wood, ropes and two skins. 0, 0 is its middle."""
    P = Paint(-120, -170, 240, 340); X, Y = P.xx, P.yy; body = (np.abs(X) < 78) & (np.abs(Y) < 116); wood = [(30, 12, 14), (86, 32, 24), (146, 66, 36), (204, 116, 58), (246, 180, 104)]
    P.fill(body, wood, depth=70, line=6, base=.42, tex=.07 * np.sin(X / 4 + np.sin(Y / 24)), round_=6); z = np.abs(((Y + 116) / 232 * 1.) - np.abs(((X + 78) / 31) % 2 - 1)) < .055; P.fill(z & body & (np.abs(Y) < 108), BONE, line=0, base=.62)
    P.fill(body & (np.abs(Y) < 9), [(90, 10, 20), (190, 40, 40), (240, 110, 80)], depth=9, line=3, base=.55)
    for y in (112, -112): P.fill((X / 92) ** 2 + ((Y - y) / 24) ** 2 < 1, GOLD, depth=12, line=6, base=.48, round_=3)
    P.fill((X / 78) ** 2 + ((Y + 114) / 16) ** 2 < 1, skin, depth=20, line=3, base=.72, round_=3); return fine(P.layer())

def plume(P, root, tip, width, cols, base=.5, line=4):
    """One feather from root to tip, with a quill and slanting barbs."""
    a, b = np.array(root, float), np.array(tip, float); d = b - a; n = np.hypot(*d); d /= n; e = np.array([-d[1], d[0]]); at = lambda s, w: tuple(a + d * n * s + e * width * w)
    m = P.mask([at(0, -.25), at(.3, -.5), at(.75, -.52), at(.95, -.3), at(1, 0), at(.93, .32), at(.7, .5), at(.3, .45), at(0, .22)]); u = (P.xx - a[0]) * d[0] + (P.yy - a[1]) * d[1]; v = (P.xx - a[0]) * e[0] + (P.yy - a[1]) * e[1]
    P.fill(m, cols, depth=width * .4, line=line, base=base, round_=2, tex=.1 * np.sin((u - np.abs(v) * 1.1) / 3.6) + .26 * (np.abs(v) < 1.8) - .22 * ease(u / n * 2 - 1.1) * (np.abs(np.sin(u / n * 9)) > .6))

def feathered(cols, trim, span=520):
    """A bird's wing opened to the right and up, joined at 0, 0. trim: the colours of its small feathers."""
    k = span / 520; P = Paint(-int(120 * k), -int(660 * k), int(760 * k), int(910 * k)); W = lambda a, l, x, y: ((x) * k, (y) * k, (x + np.cos(np.radians(a)) * l) * k, (y + np.sin(np.radians(a)) * l) * k)
    for i in range(9): x0, y0, x1, y1 = W(80 - i * 7, 190 + i * 9, 30 + i * 12, -10 - i * 18); plume(P, (x0, y0), (x1, y1), 48 * k, cols, .4 + .015 * i)
    for i in range(9): x0, y0, x1, y1 = W(20 - i * 11, 330 + 18 * np.sin(i / 2.6), 150 + i * 2, -190 - i * 6); plume(P, (x0, y0), (x1, y1), 50 * k, cols, .42 + .015 * i)
    for i in range(10): x0, y0, x1, y1 = W(66 - i * 14, 130 + i * 6, 20 + i * 14, -20 - i * 20); plume(P, (x0, y0), (x1, y1), 42 * k, trim[0], .48)
    for i in range(10): x0, y0, x1, y1 = W(60 - i * 13, 74 + i * 4, 10 + i * 15, -26 - i * 21); plume(P, (x0, y0), (x1, y1), 36 * k, trim[1], .5, 3)
    P.rod([(-10 * k, 10 * k, 30 * k), (60 * k, -100 * k, 26 * k), (150 * k, -230 * k, 20 * k), (176 * k, -262 * k, 8 * k)], trim[1], depth=22 * k, line=5, base=.55, round_=3, tex=.2 * scale_shade(P.xx + 900, P.yy + 900, 16)[0]); return fine(P.layer())

def eagle(cols, crest):
    """A hooked beak, a gold eye and a swept crest."""
    P = Paint(-230, -230, 420, 340); m = P.mask
    for i in range(5): a = np.radians(-62 + i * 21); plume(P, (10 + i * 5, -62 + i * 9), (10 + np.cos(a) * (150 - i * 9), -62 + np.sin(a) * (150 - i * 9)), 30, crest, .5, 4)
    P.fill(m([(-150, -20), (-104, -10), (-52, 2), (-62, 34), (-108, 30), (-140, 12)]), GOLD, depth=20, line=6, base=.4, round_=3)
    P.fill(m([(-92, -70), (-40, -98), (30, -86), (74, -34), (80, 50), (0, 70), (-52, 40), (-84, 0)]), cols, depth=50, line=6, base=.46, tex=.2 * scale_shade(P.xx + 500, P.yy + 500, 17)[0], round_=5)
    P.fill(m([(-64, -66), (-114, -76), (-162, -58), (-196, -16), (-194, 34), (-180, 10), (-150, -10), (-100, -4), (-56, 2)]), GOLD, depth=30, line=6, base=.52, round_=4); P.fill(m([(-120, -50), (-104, -54), (-100, -44), (-114, -40)]), DARK, line=0)
    P.fill(m([(-72, -72), (-30, -82), (6, -62), (-28, -60), (-62, -56)]), crest, depth=10, line=4, base=.6, round_=2); eye(P, -30, -40, 17, 14, (255, 200, 40), 0, .35); return fine(P.layer())

def paw(cols, claws=BONE, size=1.):
    """A foot flat on the ground: 0, 0 is its ankle and the sole is 40 below."""
    P = Paint(-110, -50, 190, 110); m = P.mask
    P.fill(m([(-34, -34), (34, -34), (44, 10), (34, 38), (-60, 40), (-84, 24), (-70, 0)]), cols, depth=34, line=6, base=.5, round_=4, tex=fur(P, 2, (1., .8)))
    for x in (-62, -36, -8): P.fill(m([(x - 18, 14), (x, 2), (x + 16, 16), (x + 12, 40), (x - 16, 40)]), cols, depth=15, line=3, base=.58, round_=3); P.fill(m([(x - 24, 24), (x - 8, 22), (x - 8, 36), (x - 30, 42)]), claws, depth=8, line=3, base=.6, round_=1)
    return placed(fine(P.layer()), size)

def jaws(cols, belly=BONE, teeth=BONE, eyes=(255, 190, 40)):
    """A crocodile's long jaws, the upper and the lower, both hinged at 0, 0."""
    P = Paint(-520, -230, 700, 330); m = P.mask; sh, r = scale_shade(P.xx + 900, P.yy + 900 - P.xx * .06, 25); sh2, r2 = scale_shade(P.xx + 900, P.yy + 700, 13); near = ease((P.xx + 260) / 300); tex = (.24 * sh + .16 * (r - .5)) * near + (.18 * sh2 + .14 * (r2 - .5)) * (1 - near)
    for x in range(-452, -40, 40): y = 2 + 5 * np.sin(x / 40); h = 34 + 12 * (np.sin(x * .37) > 0); P.fill(m([(x - 13, y - 14), (x + 13, y - 14), (x + 2, y + h)], False), teeth, depth=10, line=4, base=.55, round_=1)
    P.fill(m([(112, -118), (60, -138), (20, -168), (-40, -172), (-76, -140), (-140, -98), (-260, -74), (-380, -70), (-430, -92), (-480, -80), (-500, -44), (-484, -8), (-420, 8), (-340, -2), (-240, 12), (-130, 2), (-40, 18), (60, 40), (124, 34), (168, -36)]), cols, depth=70, line=7, base=.44, tex=tex, round_=6)
    P.fill(m([(-462, -74), (-438, -80), (-430, -64), (-452, -58)]), DARK, line=0); P.fill(m([(-90, -132), (-40, -160), (16, -140), (-20, -128), (-60, -118)]), cols, depth=16, line=5, base=.62, round_=3); eye(P, -40, -112, 22, 17, eyes, 0, .16)
    P.fill(m([(-480, -10), (-420, 5), (-340, -5), (-240, 9), (-130, -1), (-40, 15), (-40, 22), (-130, 8), (-240, 18), (-340, 5), (-420, 14)]), DARK, line=0); upper = fine(P.layer())
    P = Paint(-520, -90, 700, 260); m = P.mask; sh, r = scale_shade(P.xx + 900, P.yy + 900, 22)
    P.fill(m([(40, 0), (-120, 2), (-300, 4), (-430, 0), (-420, 24), (-200, 40), (40, 40)]), [(60, 8, 20), (140, 30, 44), (206, 80, 80)], depth=20, line=0, base=.45)
    for x in range(-436, -60, 44): P.fill(m([(x - 12, 20), (x + 12, 20), (x + 1, -20 - 8 * (np.sin(x) > 0))], False), teeth, depth=10, line=4, base=.55, round_=1)
    P.fill(m([(150, 20), (40, 14), (-120, 18), (-300, 14), (-430, 6), (-462, 22), (-440, 50), (-300, 66), (-120, 96), (20, 128), (110, 118), (140, 60)]), cols, depth=50, line=7, base=.44, tex=.22 * sh + .14 * (r - .5), round_=6); P.fill(m([(150, 90), (20, 92), (-120, 66), (-300, 46), (-420, 40), (-300, 60), (-120, 88), (20, 120), (150, 124)]), belly, depth=16, line=0, base=.4, tex=-.2 * (np.sin(P.xx / 8) > .8), round_=3)
    return upper, fine(P.layer())
