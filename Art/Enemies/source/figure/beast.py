"""Beasts and the two-headed bird. The whole drawing stays in one piece and bends around bones; only legs, wings are lifted off and laid back.
All places are in the drawing's own pixels, angles in degrees, + turns clockwise on screen."""

import math, numpy as np, cv2
from functools import lru_cache
from puppet import Canvas, ss, rad, reach
from cut import alpha

pi2 = 2 * math.pi


def d(L):
    return [(x / 0.712, y / 0.712) for x, y in L]  # read off a preview at 0.712


B = dict(
    yali=dict(
        belly=835,
        px=188,
        floor=1112,
        hips=(380, 690),
        head=dict(at=(787, 590), way=(1, -0.35), w=230, s=-90),
        tail=dict(
            at=(310, 585), poly=d([(40, 60), (345, 60), (345, 270), (230, 262), (170, 330), (130, 400), (212, 398), (222, 462), (40, 470)]), L=460
        ),
        legs=dict(
            HN=dict(
                poly=d(
                    [
                        (170, 470),
                        (175, 585),
                        (120, 590),
                        (85, 640),
                        (85, 740),
                        (130, 745),
                        (130, 808),
                        (262, 808),
                        (262, 750),
                        (215, 740),
                        (210, 690),
                        (300, 600),
                        (305, 560),
                        (335, 520),
                        (340, 420),
                        (230, 420),
                    ]
                ),
                pts=[(379, 688), (218, 885), (246, 1046)],
                y=(610, 800),
            ),
            HF=dict(
                poly=d(
                    [
                        (304, 560),
                        (430, 570),
                        (425, 600),
                        (385, 640),
                        (375, 720),
                        (385, 740),
                        (445, 765),
                        (445, 802),
                        (318, 802),
                        (320, 745),
                        (290, 735),
                        (288, 640),
                        (301, 606),
                    ]
                ),
                pts=[(513, 702), (435, 913), (485, 1046)],
                far=1,
            ),
            FN=dict(
                poly=d(
                    [
                        (505, 500),
                        (640, 500),
                        (640, 560),
                        (616, 680),
                        (618, 740),
                        (668, 760),
                        (668, 808),
                        (545, 808),
                        (545, 760),
                        (528, 750),
                        (532, 690),
                        (520, 610),
                        (515, 580),
                    ]
                ),
                pts=[(822, 730), (801, 899), (815, 1046)],
                y=(690, 830),
            ),
            FF=dict(
                poly=d(
                    [
                        (640, 570),
                        (700, 540),
                        (697, 690),
                        (720, 740),
                        (780, 765),
                        (780, 802),
                        (668, 802),
                        (668, 752),
                        (622, 742),
                        (634, 690),
                        (618, 640),
                        (618, 600),
                    ]
                ),
                pts=[(927, 702), (927, 899), (955, 1046)],
                far=1,
            ),
        ),
    ),
    mahayali=dict(
        belly=900,
        px=297,
        floor=1180,
        hips=(290, 740),
        head=dict(at=(871, 562), way=(1, -0.2), w=260, s=-110),
        tail=dict(
            at=(240, 655), poly=d([(5, 100), (218, 100), (218, 290), (120, 292), (62, 400), (98, 452), (180, 425), (182, 505), (5, 508)]), L=460
        ),
        legs=dict(
            HN=dict(
                poly=d(
                    [
                        (130, 550),
                        (275, 570),
                        (290, 600),
                        (268, 640),
                        (200, 680),
                        (180, 700),
                        (180, 760),
                        (202, 795),
                        (202, 850),
                        (60, 850),
                        (60, 790),
                        (70, 760),
                        (66, 740),
                        (76, 690),
                        (80, 620),
                    ]
                ),
                pts=[(281, 730), (161, 913), (183, 1039)],
                y=(770, 880),
            ),
            HF=dict(
                poly=d(
                    [
                        (295, 598),
                        (390, 620),
                        (345, 665),
                        (345, 700),
                        (364, 770),
                        (414, 790),
                        (414, 842),
                        (276, 842),
                        (276, 785),
                        (262, 760),
                        (264, 690),
                        (256, 665),
                        (270, 630),
                    ]
                ),
                pts=[(463, 758), (386, 913), (428, 1046)],
                far=1,
            ),
            FN=dict(
                poly=d(
                    [
                        (480, 560),
                        (610, 600),
                        (612, 640),
                        (595, 660),
                        (574, 690),
                        (585, 760),
                        (620, 800),
                        (622, 860),
                        (478, 860),
                        (480, 790),
                        (476, 730),
                        (488, 700),
                        (483, 640),
                        (478, 600),
                    ]
                ),
                pts=[(751, 702), (744, 913), (751, 1053)],
                y=(790, 890),
            ),
            FF=dict(
                poly=d(
                    [
                        (612, 600),
                        (690, 620),
                        (712, 640),
                        (712, 700),
                        (732, 760),
                        (796, 790),
                        (796, 848),
                        (650, 848),
                        (650, 780),
                        (632, 760),
                        (640, 700),
                        (620, 670),
                    ]
                ),
                pts=[(927, 730), (934, 913), (948, 1046)],
                far=1,
            ),
        ),
    ),
    nakra=dict(
        belly=835,
        px=212,
        floor=955,
        hips=(1080, 690),
        bob=0.6,
        head=dict(at=(1720, 560), way=(1, 0), w=200, s=-60),
        jaw=dict(
            at=(1860, 548),
            poly=[
                (1790, 640),
                (1845, 560),
                (1888, 508),
                (1935, 520),
                (2000, 534),
                (2060, 540),
                (2215, 568),
                (2235, 655),
                (1950, 665),
                (1870, 692),
                (1790, 692),
            ],
            L=130,
        ),
        tail=dict(at=(930, 660), way=(-1, 0), L=760),
        legs=dict(
            HN=dict(
                poly=[
                    (960, 740),
                    (960, 700),
                    (1000, 620),
                    (1160, 620),
                    (1160, 720),
                    (1110, 790),
                    (1025, 800),
                    (1020, 880),
                    (1062, 915),
                    (1062, 972),
                    (850, 972),
                    (850, 880),
                    (880, 770),
                ],
                pts=[(1080, 690), (965, 790), (930, 890)],
                y=(640, 800),
            ),
            HF=dict(
                poly=[(1140, 770), (1290, 800), (1292, 855), (1360, 880), (1360, 940), (1140, 940), (1140, 880), (1160, 850), (1145, 790)],
                pts=[(1230, 720), (1200, 800), (1215, 885)],
                far=1,
                ext=25,
            ),
            FN=dict(
                poly=[
                    (1430, 790),
                    (1440, 700),
                    (1490, 610),
                    (1630, 610),
                    (1650, 700),
                    (1625, 790),
                    (1585, 860),
                    (1652, 915),
                    (1652, 972),
                    (1432, 972),
                    (1440, 880),
                    (1425, 830),
                ],
                pts=[(1555, 690), (1495, 790), (1505, 890)],
                y=(640, 800),
            ),
            FF=dict(
                poly=[
                    (1706, 800),
                    (1735, 745),
                    (1800, 735),
                    (1835, 800),
                    (1845, 865),
                    (1945, 895),
                    (1945, 948),
                    (1720, 948),
                    (1725, 880),
                    (1697, 845),
                ],
                pts=[(1745, 720), (1770, 800), (1785, 885)],
                far=1,
                ext=30,
            ),
        ),
    ),
    makara=dict(
        px=360,
        floor=1160,
        hips=(420, 960),
        head=dict(at=(787, 680), way=(1, -0.5), w=260, s=-90),
        jaw=dict(at=(975, 580), poly=d([(680, 405), (700, 440), (780, 447), (800, 420), (826, 415), (826, 478), (700, 478), (662, 455)]), L=130),
        trunk=dict(at=(1074, 480), poly=d([(715, 140), (860, 140), (860, 340), (800, 372), (760, 330), (712, 300)]), L=230),
        tail=dict(at=(600, 880), way=(-1, -0.25), L=560),
        fan=dict(at=(195, 560), poly=d([(30, 85), (390, 85), (390, 415), (172, 415), (150, 385), (95, 385), (30, 330)]), L=120),
        legs=dict(
            FN=dict(
                poly=d(
                    [
                        (470, 560),
                        (560, 560),
                        (578, 640),
                        (576, 700),
                        (596, 745),
                        (646, 800),
                        (648, 838),
                        (515, 838),
                        (515, 780),
                        (500, 750),
                        (505, 720),
                        (488, 690),
                        (470, 640),
                    ]
                ),
                pts=[(744, 829), (730, 969), (772, 1067)],
                y=(790, 920),
            ),
            FF=dict(
                poly=d(
                    [
                        (610, 680),
                        (660, 650),
                        (700, 640),
                        (718, 690),
                        (745, 750),
                        (806, 790),
                        (812, 830),
                        (686, 830),
                        (686, 780),
                        (655, 750),
                        (650, 720),
                        (614, 700),
                    ]
                ),
                pts=[(913, 843), (948, 969), (997, 1074)],
                far=1,
                ext=30,
            ),
        ),
    ),
    ganda=dict(
        px=225,
        floor=1190,
        hips=(780, 700),
        fly=1,
        tail=dict(at=(604, 758), way=(-1, 0.3), L=330),
        headL=dict(
            at=(890, 560), poly=d([(495, 140), (655, 140), (658, 260), (692, 350), (705, 410), (560, 410), (566, 300), (560, 230), (495, 260)]), L=230
        ),
        headR=dict(at=(1025, 585), poly=d([(660, 150), (845, 150), (845, 300), (775, 310), (772, 420), (706, 412), (692, 350), (660, 270)]), L=230),
        legN=dict(at=(702, 838), poly=d([(450, 590), (520, 590), (600, 700), (600, 800), (465, 800), (450, 640)]), L=90),
        legF=dict(at=(843, 836), poly=d([(566, 590), (650, 590), (725, 690), (725, 765), (590, 765), (566, 640)]), L=90),
        wing=dict(
            at=(800, 570),
            poly=d(
                [
                    (75, 10),
                    (135, 10),
                    (480, 175),
                    (495, 260),
                    (590, 365),
                    (596, 425),
                    (572, 440),
                    (520, 450),
                    (505, 478),
                    (430, 496),
                    (300, 494),
                    (75, 250),
                ]
            ),
            L=300,
        ),
    ),
)


def turnall(z, at, a):
    return at + (z - at) * np.exp(1j * np.radians(a))


class Beast:
    def __init__(s, n):
        g = s.g = B[n]
        s.n = n
        a, fg = alpha(n)
        y, x = np.where(fg)
        if n == 'nakra':
            q = a[770:850, 1680:1790]
            w = q.min(-1) > 120
            q[w] = (q[w] * np.array((0.80, 0.58, 0.28))).astype(np.uint8)  # a pale smudge on the anklet
        H = y.max() - y.min()
        G = s.G = g['px'] / 0.6 / (g['px'] and H)
        s.R = 3 if H * G < 330 else 2
        s.up = max(1, int(math.ceil(G * s.R * 1.5 - 0.001)))
        H2, W2 = fg.shape
        sc = G * s.R * 1.55
        W, Hh = round(W2 * sc), round(H2 * sc)
        al = fg.astype(np.float32)
        b = cv2.resize(np.dstack([a * al[..., None], al]).astype(np.float32), (W, Hh), interpolation=cv2.INTER_AREA if sc < 1 else cv2.INTER_LINEAR)
        m = b[..., 3] > 0.5
        yy, xx = np.where(m)
        s.c = b[m][:, :3] / b[m][:, 3:]
        s.z = (xx + 0.5) / sc + 1j * (yy + 0.5) / sc
        s.lab = lambda poly: s._in(poly)
        s.fig = (W2, H2)
        s.legs = {}
        own = np.zeros(len(s.z), bool)
        s.box = (x.min(), x.max())
        for k, L in g.get('legs', {}).items():
            i = s._big(s._in(L['poly']))
            P = [complex(*p) for p in L['pts']]
            q = dict(P=P, z=s.z[i], c=s.c[i] * (1 if not L.get('far') else 0.92), far=L.get('far'))
            if L.get('far'):
                y0 = q['z'].imag.min() + 0.0
                j = i & (s.z.imag < y0 + L.get('ext', 90) + 60)
                xs, tp = s._top(q['z'])
                f = np.zeros((s.fig[1] + 10, s.fig[0] + 10), np.uint8)
                X_, Y_ = s.z.real.astype(int), s.z.imag.astype(int)
                f[Y_[i], X_[i]] = 1
                f = cv2.erode(cv2.morphologyEx(f, cv2.MORPH_CLOSE, np.ones((5, 5), np.uint8)), np.ones((1, 19), np.uint8))
                j &= f[Y_, X_] > 0
                j &= (s.z.imag - np.interp(s.z.real, xs, tp)) < L.get('ext', 90)
                e = s.z[j]
                ce = s.c[j]  # goes on up behind the belly
                top = np.interp(e.real, *s._top(q['z']))
                w = 2 * top - e.imag
                q['z'] = np.r_[q['z'], e.real + 1j * w]
                q['c'] = np.r_[q['c'], ce * 0.8]
                own |= i
                q['y'] = None
            else:
                q['y'] = L['y']
                own |= i & (s.z.imag > L['y'][1])
            q['foot'] = np.array([z for z in q['z'] if 0])
            s.legs[k] = q
        if 'wing' in g:
            i = s._in(g['wing']['poly'])
            s.wing = (s.z[i], s.c[i])
            dd = np.abs(s.z - complex(*g['wing']['at']))
            own |= i & (dd > 150)
        q = np.zeros((s.fig[1] + 10, s.fig[0] + 10), np.uint8)
        X, Y = s.z.real.astype(int), s.z.imag.astype(int)
        q[Y[~own], X[~own]] = 1
        q = cv2.dilate(q, np.ones((3, 3), np.uint8))
        _, l, t, _ = cv2.connectedComponentsWithStats(q, connectivity=8)
        own |= t[l[Y, X], 4] < 1500
        own |= s.z.imag > g.get('belly', 9e9)
        s.body = (s.z[~own], s.c[~own])
        s.sets = {}
        k = max(s.box[1] - s.box[0], H) * G
        s.W = int(max((s.box[1] - s.box[0]) * G * 1.45, H * G * 1.7))
        s.H = int(H * G * (2.0 if n == 'nakra' else 1.55 if not g.get('fly') else 1.9))
        s.X = int(s.W * 0.47)
        s.Y = int(s.H * (0.94 if not g.get('fly') else 0.80))
        s.mid = (s.box[0] + s.box[1]) / 2
        s.u = g['px'] / 188.0
        s.hipUp = (g['floor'] - g['hips'][1]) * G

    def _in(s, poly):
        q = np.zeros((s.fig[1] + 10, s.fig[0] + 10), np.uint8)
        cv2.fillPoly(q, [np.array(poly, np.int32)], 1)
        return q[s.z.imag.astype(int), s.z.real.astype(int)] > 0

    def _big(s, i):
        q = np.zeros((s.fig[1] + 10, s.fig[0] + 10), np.uint8)
        X, Y = s.z.real.astype(int), s.z.imag.astype(int)
        q[Y[i], X[i]] = 1
        q = cv2.dilate(q, np.ones((3, 3), np.uint8)) if s.G * s.R * 1.55 < 1 else q
        _, l, t, _ = cv2.connectedComponentsWithStats(q, connectivity=8)
        return i & (l[Y, X] == 1 + np.argmax(t[1:, 4]))

    def _top(s, z):
        xs = np.arange(int(z.real.min()), int(z.real.max()) + 1, 4.0)
        t = []
        for x in xs:
            m = np.abs(z.real - x) < 4
            t.append(z.imag[m].min() if m.any() else 1e9)
        t = np.array(t)
        ok = t < 1e8
        return xs[ok], t[ok]

    def bend(s, z, p, key):
        """Bones from the tips inwards."""
        g = s.g
        ph = p.get('ph', 0.0)
        z0 = z
        z = z.copy()
        done = np.zeros(len(z), bool)

        def part(name, extra=0.0):
            nonlocal z, done
            b = g.get(name)
            if not b:
                return
            at = complex(*b['at'])
            m = None
            if 'poly' in b:
                kk = (key, name)
                if kk not in s.sets:
                    q = np.zeros((s.fig[1] + 300, s.fig[0] + 10), np.uint8)
                    cv2.fillPoly(q, [np.array(b['poly'], np.int32)], 1)
                    s.sets[kk] = q[np.clip(z0.imag, 0, s.fig[1]).astype(int), np.clip(z0.real, 0, s.fig[0]).astype(int)] > 0
                m = s.sets[kk]
                m = m & ~done
                done |= m
                w = ss(np.abs(z0 - at) / b['L']) * m
                r = np.abs(z0 - at) / b['L']
            elif 'L' in b:
                v = complex(*b['way'])
                v /= abs(v)
                r = ((z0 - at) * v.conjugate()).real / b['L']
                w = ss(r)
                r = np.clip(r, 0, None)
            else:
                v = complex(*b['way'])
                v /= abs(v)
                r = (((z0 - at) * v.conjugate()).real - b['s']) / b['w']
                w = ss(r)
                r = np.clip(r, 0, 1)
            a = p.get(name, 0.0) * w + p.get(name + 'wave', 0.0) * np.sin(ph * p.get('n', 1) - r * 2.2) * w
            z = turnall(z, at, a) if m is None else np.where(m, turnall(z, at, a), z)

        for name in ('trunk', 'jaw', 'fan', 'headL', 'headR', 'legN', 'legF', 'head', 'tail'):
            part(name)
        if p.get('breath') and not g.get('fly'):
            mid = complex((g['hips'][0] + s.legs['FN']['P'][0].real) / 2, g['hips'][1])
            r = np.abs((z0 - mid) / 300)
            z = z + (z - mid) * 0.018 * p['breath'] * np.exp(-(r**2))
        return z

    def world(s, z, p):
        """The body pitches around its hips; then to the canvas."""
        h = complex(*s.g['hips'])
        z = turnall(z, h, p.get('pitch', 0.0))
        return (z.real - s.mid) * s.G + s.X + p.get('x', 0.0), (z.imag - s.g['floor']) * s.G + s.Y + p.get('y', 0.0)

    def place(s, z, p, key='one'):
        u, v = s.world(s.bend(np.atleast_1d(z), p, key + str(len(np.atleast_1d(z)))), p)
        return u, v

    def leg(s, cv, k, p):
        """p['foot'+k]=(x,height,tilt): how far the paw is from where it stands in the drawing."""
        q = s.legs[k]
        P = q['P']
        U = lambda c: complex((c.real - s.mid) * s.G + s.X, (c.imag - s.g['floor']) * s.G + s.Y)
        f = p.get('foot' + k, (0.0, 0.0, 0.0))
        hx, hy = s.world(np.array([P[0]]), p)
        hip = complex(hx[0], hy[0])
        an = U(P[2]) + complex(f[0], -f[1])
        L, M = abs(P[1] - P[0]) * s.G, abs(P[2] - P[1]) * s.G
        ang = lambda v: math.degrees(math.atan2(v.real, v.imag))
        r0, r1 = ang(P[1] - P[0]), ang(P[2] - P[1])
        fwd = 1 if r0 >= r1 + -0.0 else -1
        a0, a1 = reach(hip, an, L, M, fwd)
        w0, w1 = reach(0j, (P[2] - P[0]) * s.G, L, M, fwd)
        da, db = a0 - w0, a1 - w1
        dt = f[2]
        z = q['z']
        Y = z.imag
        e = P[2].imag - P[1].imag
        kw = ss((Y - P[1].imag + 0.45 * e) / (0.9 * e))
        fw = ss((Y - P[2].imag + 0.22 * e) / (0.5 * e))
        A = lambda z: hip + (z - P[0]) * s.G * np.exp(-1j * rad(da))
        kn = A(P[1])
        E = lambda z: kn + (z - P[1]) * s.G * np.exp(-1j * rad(db))
        ak = E(P[2])
        T = lambda z: ak + (z - P[2]) * s.G * np.exp(-1j * rad(dt))
        w = (A(z) * (1 - kw) + E(z) * kw) * (1 - fw) + T(z) * fw
        if q['y']:
            y0, y1 = q['y']
            t = ss((Y - y0) / (y1 - y0))
            u, v = s.place(z, p, k)
            w = (u + 1j * v) * (1 - t) + w * t
        v = w.imag
        fl = s.Y + 2.0
        v = np.where(v > fl, fl, v)
        cv.dots(w.real, v, q['c'])

    def draw(s, p):
        cv = Canvas(s.W, s.H, s.R)
        g = s.g
        if 'wing' in g:
            wz, wc = s.wing
            at = complex(*g['wing']['at'])

            def wing(off, add, shade, sq):
                r = np.abs(wz - at) / 650.0
                w = ss(np.abs(wz - at) / g['wing']['L'])
                a = (p.get('wing', 0.0) + add) * w + p.get('lag', 0.0) * np.clip(r, 0, 1.3) ** 1.5
                q = wz - at
                ax = np.exp(1j * rad(48))
                q = q * ax
                q = q.real + 1j * q.imag * sq
                q = q / ax
                q = at + q * np.exp(1j * np.radians(a)) * 1.0
                u, v = s.world(q + off, p)
                cv.dots(u, v, wc * np.array(shade, np.float32))

            wing(90 - 20j, p.get('far', 8.0), (0.55, 0.55, 0.66), 0.92)
        for k in s.legs:
            if s.legs[k]['far']:
                s.leg(cv, k, p)
        z, c = s.body
        u, v = s.place(z, p)
        fl = s.Y + 2
        m = 16.0
        v = np.where(v > fl - m, fl - m + m * (1 - np.exp(-np.maximum(v - fl + m, 0) / m)), v) if not g.get('fly') else v
        cv.dots(u, v, c)
        for k in s.legs:
            if not s.legs[k]['far']:
                s.leg(cv, k, p)
        if 'wing' in g:
            wing(0, 0.0, (1, 1, 1), p.get('fold', 1.0))
        return cv


@lru_cache(None)
def beast(n):
    return Beast(n)
