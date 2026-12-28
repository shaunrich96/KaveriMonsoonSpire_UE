"""Jointed figures for enemies and bosses, cut from Canva's part sheets and bent softly at the joints.
Angles are degrees from hanging straight down; + is forward (right). Lengths in a pose are game pixels."""

import os, json, math
import numpy as np, cv2
from PIL import Image
from scipy.interpolate import PchipInterpolator

HERE = os.path.dirname(os.path.abspath(__file__))
ss = lambda t: np.clip(t, 0, 1) ** 2 * (3 - 2 * np.clip(t, 0, 1))
rad = math.radians


def turn(d):
    return complex(math.cos(rad(d)), math.sin(rad(d)))  # clockwise on screen


class Part:
    """A picture as a cloud of points, in game pixels, a little denser than the canvas."""

    def __init__(s, name, scale, R, shade=None, wide=None):
        a = np.asarray(Image.open(f'{HERE}/parts/{name}.png')).astype(np.float32)
        s.k = scale
        h, w = a.shape[:2]
        al = (a[..., 3] > 127).astype(np.float32)
        a[..., :3] *= al[..., None]
        q = 1 / (scale * R * 1.55) if scale * R * 1.55 < 1 else 1.0
        W, H = round(w * scale * R * 1.55), round(h * scale * R * 1.55)
        b = cv2.resize(np.dstack([a[..., :3], al]), (W, H), interpolation=cv2.INTER_AREA if q > 1 else cv2.INTER_LINEAR)
        m = b[..., 3] > 0.5
        y, x = np.where(m)
        c = b[m][:, :3] / b[m][:, 3:]
        s.c = c * np.array(shade or (1, 1, 1), np.float32)
        s.x = (x + 0.5) / W * w * scale
        s.y = (y + 0.5) / H * h * scale

    def pt(s, x, y):
        return complex(x * s.k, y * s.k)


class Canvas:
    def __init__(s, W, H, R):
        s.W, s.H, s.R = W, H, R
        s.a = np.zeros((H * R, W * R, 4), np.float32)

    def put(s, p, f, where=None, soft=None):
        if soft is not None:  # laid over with a soft edge
            keep = s.a
            s.a = np.zeros_like(keep)
            s.put(p, f, where)
            l = s.a
            W = Canvas.__new__(Canvas)
            W.W, W.H, W.R = s.W, s.H, s.R
            W.a = np.zeros_like(keep)
            q = type('Q', (), dict(x=p.x, y=p.y, c=np.repeat(soft[:, None], 3, 1).astype(np.float32)))
            W.put(q, f, where)
            w = W.a[..., :1] * l[..., 3:]
            s.a = keep
            s.a[:] = np.where(keep[..., 3:] > 0, keep * (1 - w) + l * w, keep)
            return
        X, Y, C = (p.x, p.y, p.c) if where is None else (p.x[where], p.y[where], p.c[where])
        u, v = f(X, Y)
        s.dots(u, v, C)

    def dots(s, u, v, C):
        i = np.floor(u * s.R).astype(int)
        j = np.floor(v * s.R).astype(int)
        g = (i >= 2) & (j >= 2) & (i < s.W * s.R - 2) & (j < s.H * s.R - 2)
        i, j, C = i[g], j[g], C[g]
        if not len(i):
            return
        x0, x1, y0, y1 = i.min() - 2, i.max() + 3, j.min() - 2, j.max() + 3
        l = np.zeros((y1 - y0, x1 - x0, 4), np.float32)
        l[j - y0, i - x0, :3] = C
        l[j - y0, i - x0, 3] = 1
        full = cv2.morphologyEx(l[..., 3], cv2.MORPH_CLOSE, np.ones((3, 3), np.uint8))
        hole = (full > 0) & (l[..., 3] == 0)
        if hole.any():
            b = cv2.blur(l, (3, 3))
            l[hole] = np.c_[b[hole][:, :3] / np.maximum(b[hole][:, 3:], 1e-6), np.ones(hole.sum())]
        m = l[..., 3] > 0
        s.a[y0:y1, x0:x1][m] = l[m]

    def finish(s):
        a = s.a.reshape(s.H, s.R, s.W, s.R, 4).mean((1, 3))
        al = a[..., 3]
        m = al > 0.5
        rgb = np.where(al[..., None] > 0, a[..., :3] / np.maximum(al[..., None], 1e-6), 0).clip(0, 255)
        edge = m & (cv2.erode(np.pad(m, 1).astype(np.uint8), np.ones((3, 3), np.uint8))[1:-1, 1:-1] == 0)
        lum = rgb.max(-1)
        rgb = np.where((al < 0.98)[..., None] & m[..., None], rgb * 0.8, rgb)
        rgb = np.where((edge & (lum > 70))[..., None], rgb * 0.42, rgb)
        return Image.fromarray(np.dstack([rgb * m[..., None], m * 255]).astype(np.uint8))


def limb(top, joint, end, at, a0, a1, soft, side, a2=None, tip=None, wide=1.0):
    """A straight picture that hangs down: bends from a0 to a1 at joint (and to a2 at end), its top lying at `at`. side: which edge is inside the bend.
    Returns the map and the places of joint and end."""
    y0, y1 = top.imag, end.imag
    q = np.linspace(y0 - 60, y1 + 80, 700)
    dq = q[1] - q[0]
    A0, A1 = rad(a0), rad(a1)
    th = A0 + (A1 - A0) * ss((q - joint.imag + soft) / (2 * soft))
    cx = np.cumsum(np.sin(th)) * dq
    cy = np.cumsum(np.cos(th)) * dq
    cx += at.real - np.interp(y0, q, cx)
    cy += at.imag - np.interp(y0, q, cy)
    kap = np.abs(np.gradient(th, dq))
    axis = lambda Y: np.interp(Y, [y0, joint.imag, y1], [top.real, joint.real, end.real])
    P = lambda y: complex(np.interp(y, q, cx), np.interp(y, q, cy))
    E = P(y1)

    def f(X, Y):
        t = (X - axis(Y)) * (wide(Y) if callable(wide) else wide)
        kp = np.interp(Y, q, kap)
        i = t * side > 0
        t = np.where(i, t / (1 + (np.abs(t) * kp * 0.95) ** 5) ** 0.2, t)
        A = np.interp(Y, q, th)
        u = np.interp(Y, q, cx) + t * np.cos(A)
        v = np.interp(Y, q, cy) - t * np.sin(A)
        if a2 is not None:
            w = ss((Y - end.imag + tip) / (2 * tip))
            d = (X - end.real) * (wide(Y) if callable(wide) else wide) + 1j * (Y - end.imag)
            z = d * np.exp(-1j * rad(a2)) + E
            u = u * (1 - w) + z.real * w
            v = v * (1 - w) + z.imag * w
        return u, v

    return f, P(joint.imag), E


def reach(a, b, L, M, fwd=1):
    """Angles of two bones of lengths L and M from a to b; fwd: the joint points forward."""
    v = b - a
    d = min(max(abs(v), abs(L - M) + 1), (L + M) * 0.998)
    w = math.atan2(v.real, v.imag)
    p = math.acos((L * L + d * d - M * M) / (2 * L * d))
    q = math.acos((M * M + d * d - L * L) / (2 * M * d))
    return math.degrees(w + fwd * p), math.degrees(w - fwd * q)


def keys(K, t):
    """Smooth motion through poses: K is [(frame,{...})], each pose changes only what it names."""
    base = dict(K[0][1])
    full = []
    for f, p in K:
        base = {**base, **p}
        full.append((f, dict(base)))
    fr = [f for f, _ in full]
    t = min(max(t, fr[0]), fr[-1])
    o = {}
    for n in full[-1][1]:
        v = np.array([np.atleast_1d(p.get(n, full[-1][1][n])) for _, p in full], float)
        r = PchipInterpolator(fr, v)(t)
        o[n] = tuple(r) if len(r) > 1 else float(r[0])
    return o


def pic_own(s, side):
    return side != 'F' or not hasattr(s, 'lgF')


class Figure:
    def __init__(s, cfg):
        s.g = cfg
        G, R = cfg['G'], cfg['R']
        n = cfg['name']
        far = cfg.get('far', (0.68, 0.68, 0.76))
        s.R = R
        P = {}
        P['torso'] = Part(n + '_torso', cfg['torso'] * G, R)
        P['sash'] = Part(n + '_sash', cfg['sash'] * G, R) if cfg.get('sash') else None
        for k in cfg['pics']:
            z = cfg[k if k in cfg else 'arm'] * G
            P[k] = Part(f'{n}_{k}', z, R)
            P[k + 'F'] = (
                Part(f'{n}_{k}', z, R, far) if k + 'F' not in cfg.get('own', ()) else Part(f'{n}_{k}F', z, R, cfg.get('farown', (0.84, 0.84, 0.90)))
            )
            if cfg.get('arms', 2) > 2 and k != 'leg':
                P[k + 'B'] = Part(f'{n}_{k}', z * 0.94, R, (0.80, 0.80, 0.86))
                P[k + 'BF'] = Part(f'{n}_{k}', z * 0.94, R, (0.58, 0.58, 0.68))
        s.P = P
        t = P['torso']
        c = cfg['at']
        s.at = {k: t.pt(*v) for k, v in c.items()}
        d = np.hypot(t.x - s.at['near'].real, t.y - s.at['near'].imag)
        s.cap = d < cfg['cap'] * t.k
        s.soft = 1 - ss((d / t.k - cfg['cap'] * 0.35) / (max(cfg['cap'], 1) * 0.62))
        x, y, rx, ry = cfg.get('buckle') or (0, 0, 1, 1)
        s.buckle = ((t.x / t.k - x) / rx) ** 2 + ((t.y / t.k - y) / ry) ** 2 < 1
        s.u = 1.0
        s.W, s.H = cfg['cell']
        s.X, s.Y = cfg['pivot']
        s.below = cfg.get('below')
        if s.below:  # no legs: a drifting tail, or a serpent's coil
            s.TH = s.SH = s.sole = s.lift = 0.0
            s.hipUp = (cfg['bottom'] - c['hip'][1]) * t.k
            return
        L = P['leg']
        s.lg = {k: L.pt(*v) for k, v in cfg['legAt'].items()}
        s.TH = s.lg['knee'].imag - s.lg['hip'].imag
        s.SH = s.lg['ankle'].imag - s.lg['knee'].imag
        s.sole = s.lg['sole'].imag - s.lg['ankle'].imag
        if cfg.get('legAtF'):
            s.lgF = {k: P['legF'].pt(*v) for k, v in cfg['legAtF'].items()}
        s.legwide = lambda Y: np.interp(Y, [0, s.lg['knee'].imag, s.lg['knee'].imag * 1.35, s.lg['sole'].imag], cfg['legWide'])
        s.lift = cfg['hipIn'] * s.P['torso'].k
        s.hipUp = s.TH + s.SH + s.sole + s.lift  # hip height when standing straight

    def torso(s, p, pelvis):
        a = s.at
        t = s.P['torso']
        k = t.k
        lean, spine = p['lean'], p['spine']
        top = a['hip'].imag - a['neck'].imag
        q = np.linspace(-(t.y.max() - a['hip'].imag) - 5, a['hip'].imag + 5, 500)
        th = np.radians(lean * (0.3 + 0.7 * ss((q - 5 * k) / (top * 0.6))) + spine * ss((q - top * 0.15) / (top * 0.8)))
        if s.below:
            return s.legless(p, pelvis, q, top)
        dq = q[1] - q[0]
        cx = np.cumsum(np.sin(th)) * dq
        cy = np.cumsum(np.cos(th)) * dq
        cx -= np.interp(0, q, cx)
        cy -= np.interp(0, q, cy)
        return s.dress(p, pelvis, q, th, cx, cy, top)

    def legless(s, p, pelvis, q, top):
        """The spine below the belt: 'tail' trails in the air, 'coil' stands on its rings and bends above them."""
        lean, spine, ph = p['lean'], p['spine'], p['ph']
        dq = q[1] - q[0]
        w = p.get('sway', 1.0)
        u = s.hipUp
        if s.below == 'tail':
            z = np.clip(-q / u, 0, 1.2)
            th = np.where(
                q > 0,
                np.radians(lean * (0.4 + 0.6 * ss(q / (top * 0.6))) + spine * ss((q - top * 0.15) / (top * 0.8))),
                np.radians(lean * 0.4 + p['swing'] * ss(z * 1.4) + p.get('trail', 0.0) * z + w * (4 + 9 * z) * np.sin(ph + z * 4.6) * ss(z * 3)),
            )
            cx = np.cumsum(np.sin(th)) * dq
            cy = np.cumsum(np.cos(th)) * dq
            cx -= np.interp(0, q, cx)
            cy -= np.interp(0, q, cy)
            return s.dress(p, pelvis, q, th, cx, cy, top)
        root = -(s.g['bottom'] - s.g['root']) * s.P['torso'].k - 0.0
        root = -u - root
        Lc = -root
        z = np.clip((q - root) / Lc, 0, 1)
        dr = p['drop']
        A = float(np.clip(math.sqrt(max(dr, 0.0) * 4 / Lc) * 1.02, 0, 0.42))
        left = max(dr - A * A / 4 * Lc, 0.0)
        S = A * np.sin(2 * np.pi * z) * (q > root) + rad(w * 5) * np.sin(ph - z * 5.5) * ss(z * 3) * (q > root) * (1 - ss((q) / (top * 0.7)))
        th = np.where(q <= root, 0.0, np.radians(lean * (0.55 * ss(z) + 0.45 * ss(q / (top * 0.6))) + spine * ss((q - top * 0.15) / (top * 0.8))) + S)
        st = np.where((q > root) & (q < 0), max(1 - left / Lc - min(dr, 0.0) / Lc, 0.12), 1.0)
        cx = np.cumsum(np.sin(th) * st) * dq
        cy = np.cumsum(np.cos(th) * st) * dq
        r0 = np.interp(root, q, cx)
        c0 = np.interp(root, q, cy)
        cx = cx - r0 + p['x'] * ss(z)
        cy = cy - c0 + root + u
        s.root = root
        return s.dress(p, complex(s.X, s.Y), q, th, cx, cy, top)

    def tail(s, p, q, th, cx, cy):
        T = s.g['tail']
        k = s.P['torso'].k
        tx, ty = T['root'][0] * k, T['root'][1] * k
        L = T['len'] * k
        ph = p['ph']
        w = p.get('sway', 1.0)
        g = float(np.atleast_1d(p.get('wag', 0.0))[0])

        def f(X, Y):
            d = np.clip(tx + 60 * k - X, 0, None) / L
            a = np.radians(g + w * 7 * np.sin(ph - d * 2.4)) * ss(d)
            x, y = X - tx, Y - ty
            return s.X + (tx + x * np.cos(a) - y * np.sin(a) - s.at['hip'].real) + 0.0, s.Y - (
                s.g['bottom'] * k - (ty + x * np.sin(a) + y * np.cos(a))
            )

        return f

    def dress(s, p, pelvis, q, th, cx, cy, top):
        a = s.at
        k = s.P['torso'].k
        head, br = p['head'], p['breath']
        fx = s.g['mane']
        ph = p['ph']
        nk = a['neck']
        N = (nk.real, nk.imag)
        hr = rad(head)
        wv = p['wave']

        def body(X, Y, raw=False):
            sx, sy, tk, kr = [v * k if j < 3 else v for j, v in enumerate(s.g['tuck'])]
            w = ss(1.35 - np.abs(Y - sy) / (110 * k))
            X = np.where(X < sx, X + (sx - X) * kr * w, X)
            X0 = X
            for nm, hx in (('near', 26), ('far', -10)):  # a raised arm takes its shoulder up with it
                z = a[nm]
                g = np.exp(-(((X0 - z.real) / (105 * k)) ** 2 + ((Y - z.imag) / (125 * k)) ** 2))
                X = X + g * s.shrug[nm] * hx * k
                Y = Y - g * s.shrug[nm] * 46 * k
            #      # the round shoulder sits closer to the chest
            h = a['hip'].imag - Y
            A = np.interp(h, q, th)
            d = X - a['hip'].real
            chest = ss(1 - np.abs(h - top * 0.72) / (top * 0.42))
            d = d * (1 + 0.022 * br * chest)
            U, V = pelvis.real + np.interp(h, q, cx) + d * np.cos(A), pelvis.imag - np.interp(h, q, cy) + d * np.sin(A) - br * 1.1 * k / (
                0.17 if not s.below else 0.30
            ) * ss(h / top)
            if s.below == 'coil' and p.get('rip'):
                V = s.Y - (s.Y - V) * (
                    1 + p['rip'] * np.sin(ph + X / k * 0.011) * (1 - ss((h - s.root) / (-s.root * 0.5)))
                )  # the rings push along the ground
            return U, V

        def f(X, Y):
            if fx:  # the mane streams, the flames of the crown lick
                x, y = X / k, Y / k
                r = np.clip((fx['x'] - x) / fx['x'], 0, 1) * ss((y - fx['y']) / 60)
                e = r**1.3
                X = X + k * e * wv * (0.5 * np.cos(ph - r * 4))
                Y = Y + k * e * (wv * np.sin(ph - r * 4.4 - x * 0.004) + p['mane'])
                for i, (ax, ay, rr) in enumerate(fx['flames']):
                    g = np.exp(-((x - ax) ** 2 + (y - ay) ** 2) / (rr * rr)) * np.clip((ay + rr * 0.7 - y) / rr, 0, 1.6)
                    X = X + k * g * 9 * np.sin(ph * 2 - y * 0.045 + i * 2)
                    Y = Y - k * g * 7 * (np.sin(ph * 2 + i * 1.7) + 0.3)
            w0 = s.g['neckband']
            x = X / k
            band = (w0 + np.clip((s.g['neckx'] - x) / s.g['neckx'], 0, 1) * w0 * 4.0) * k
            w = ss((N[1] + band - Y) / (2 * band))
            A = hr * w
            dx, dy = X - N[0], Y - N[1]
            return body(N[0] + dx * np.cos(A) - dy * np.sin(A), N[1] + dx * np.sin(A) + dy * np.cos(A))

        def lie(h, flat=s.Y + 2, m=26 * k):  # what would go below the floor spreads out on it
            def g(X, Y):
                u, v = h(X, Y)
                a = flat - m
                return u, np.where(v > a, a + m * (1 - np.exp(-np.maximum(v - a, 0) / m)), v)

            return g

        if s.below == 'coil' and s.g.get('tail'):
            up, wg = f, s.tail(p, q, th, cx, cy)
            tm = s.g['tail']['poly']
            if not hasattr(s, 'tm'):
                s.tm = np.zeros((1400, 1400), np.uint8)
                cv2.fillPoly(s.tm, [np.array(tm, np.int32)], 1)

            def f(X, Y):
                u, v = up(X, Y)
                m = s.tm[np.clip(Y / k, 0, 1399).astype(int), np.clip(X / k, 0, 1399).astype(int)] > 0
                if m.any():
                    u[m], v[m] = wg(X[m], Y[m])
                return u, v

        s.f = lie(f)
        s.body = lie(body)
        return s.f

    def here(s, z):
        u, v = s.body(np.array([z.real]), np.array([z.imag]))
        return complex(u[0], v[0])

    def above(s, f):  # nothing goes through the floor
        fl = s.Y + 2.0 + max(0.0, float(s.P['leg'].y.max()) - s.lg['sole'].imag) if s.P.get('leg') else s.Y + 2.0

        def g(X, Y):
            u, v = f(X, Y)
            return u, np.minimum(v, fl)

        return g

    def leg(s, cv, side, hip, ankle=None, ang=None, foot=0.0):
        a = ang or reach(hip, ankle, s.TH, s.SH)
        L = s.lg if pic_own(s, side) else s.lgF
        f, kn, E = limb(
            L['hip'], L['knee'], L['ankle'], hip, a[0], a[1], s.g['kneesoft'] * s.P['leg'].k, -1, foot, s.g['anklesoft'] * s.P['leg'].k, s.legwide
        )
        if cv:
            cv.put(s.P['leg' + side], s.above(f))
        return kn, E

    def arm(s, cv, side, sh, up, fore, kind='fist'):
        """Returns the middle of the fist. kind: fist or claw."""
        one = s.g.get('one')
        bent = not one and (fore - up > s.g.get('swap', 46) or kind == 'claw')
        pic = 'armB' if bent and kind == 'fist' else 'claw' if kind == 'claw' and not one else 'arm'
        p = s.P[pic + side]
        A = [p.pt(*v) for v in s.g['armAt'][pic + side if one and side else pic]]
        k = p.k
        flex = fore - up
        if not bent:
            f, _, E = limb(
                A[0],
                A[1],
                A[2],
                sh,
                up,
                fore,
                55 * k,
                1,
                wide=lambda Y: 1 + (s.g['armFat'] - 1) * (1 - 0.45 * ss((Y - A[2].imag + 45 * k) / (40 * k))),
            )
        else:
            d = rad(flex - 90)
            u = np.exp(-1j * rad(up))
            e = A[1] - A[0]
            fat = s.g['armFat'] - 1

            def g(z):
                z = z - A[1]
                w = ss((z.real + z.imag * 0.6 + 30 * k) / (110 * k))
                hand = 1 - 0.45 * ss((z.real - (A[2] - A[1]).real + 45 * k) / (40 * k))
                z = (
                    z + fat * ((z.real - (A[0] - A[1]).real) * (1 - w) + 1j * (z.imag - (A[2] - A[1]).imag) * w) * hand
                )  # as thick as in the full drawing
                return sh + (e + z * np.exp(-1j * w * d)) * u

            f = lambda X, Y: (lambda z: (z.real, z.imag))(g(X + 1j * Y))
            E = complex(g(np.array([A[2]]))[0])
        if cv:
            cv.put(p, f)
        return E

    def toward(s, sh, to):
        """Arm angles that bring the fist there, elbow behind."""
        a = [s.P['arm'].pt(*v) for v in s.g['armAt']['arm']]
        U, F = abs(a[1] - a[0]), abs(a[2] - a[1])
        aim = to
        for _ in range(8):
            t = reach(sh, aim, U, F, -1)
            aim += (to - s.arm(None, '', sh, *t)) * 0.8
        return t

    def stick(s, cv, at, deg, side='', grip=None):
        """The mace, held at `at`; deg: where its head points."""
        p = s.P['mace' + side]
        g = p.pt(*(grip or s.g['grip']))
        u = np.exp(-1j * rad(deg))

        def f(X, Y):
            z = at + (X + 1j * Y - g) * u
            return z.real, z.imag

        cv.put(p, f)
        return at + (p.pt(*s.g['head']) - g) * u

    def cloth(s, cv, pelvis, swing, ph, amp):
        p = s.P['sash']
        r = p.pt(*s.g['sashTop'])
        k = p.k
        q = s.here(s.at['sash'])
        n = np.linspace(-20, p.y.max() + 10, 300)
        th = np.radians(swing * ss(n / (p.y.max() * 0.7)) + amp * np.sin(ph - n / p.y.max() * 3) * np.clip(n / p.y.max(), 0, 1))
        dq = n[1] - n[0]
        cx = np.cumsum(np.sin(th)) * dq
        cy = np.cumsum(np.cos(th)) * dq
        cx -= np.interp(0, n, cx)
        cy -= np.interp(0, n, cy)

        def f(X, Y):
            h = Y - r.imag
            A = np.interp(h, n, th)
            t = (X - r.real) * (s.g['sashWide'])
            return q.real + np.interp(h, n, cx) + t * np.cos(A), q.imag + np.interp(h, n, cy) - t * np.sin(A)

        fl = s.Y + 2 - 22 * k / 0.17

        def g(X, Y):
            u, v = f(X, Y)
            return u, np.where(v > fl, fl + (s.Y + 2 - fl) * (1 - np.exp(-(v - fl) / (s.Y + 2 - fl))), v)  # cloth lies down on the floor

        cv.put(p, g)

    BASE = dict(
        x=0.0,
        drop=3.0,
        lean=0.0,
        spine=0.0,
        head=0.0,
        breath=0.0,
        ph=0.0,
        wave=10.0,
        mane=0.0,
        swing=0.0,
        flap=3.0,
        footN=(-26.0, 0.0, 0.0),
        footF=(30.0, 0.0, 0.0),
        armN=(-12.0, 8.0),
        armF=(16.0, 36.0),
        mace=(0.0,),
        fall=(0.0, 0.0, 0.0),
    )

    def draw(s, p, legs=None, after=None, kinds=('fist', 'fist', 'fist', 'fist', 'fist', 'fist')):
        """footN, footF: ankle x from the pivot, height above the floor, tilt. drop: how far the hips sink below straight legs. legs: angles instead (a walk)."""
        p = {**s.BASE, **p}
        cv = Canvas(s.W, s.H, s.R)
        after = after or {}
        pel = complex(s.X + p['x'], s.Y - s.hipUp + p['drop'])
        s.shrug = dict(near=0.0, far=0.0)
        s.torso(p, pel)
        for _ in range(2):  # the shoulders follow the arms, the arms follow the hands
            for n, m in (('N', 'near'), ('F', 'far')):
                up = s.toward(s.here(s.at[m]), complex(s.X + p['hand' + n][0], s.Y - p['hand' + n][1]))[0] if p.get('hand' + n) else p['arm' + n][0]
                s.shrug[m] = float(ss((abs(up) - 55) / 95))
        lift = s.g['hipIn']

        def hip(side):
            d = s.g['hips'][side]
            return pel + complex(d * s.P['torso'].k, lift * s.P['torso'].k) * turn(p['lean'] * 0.3)

        def leg(side, pic):
            if s.below:
                return
            if legs:
                a = legs[side]
                s.leg(cv, pic, hip(side), ang=a[:2], foot=a[2])
            else:
                x, h, t = p['foot' + side]
                s.leg(cv, pic, hip(side), ankle=complex(s.X + x, s.Y - s.sole - h), foot=t)

        sN, sF = s.here(s.at['near']), s.here(s.at['far'])
        r = {}
        for n, q in (('N', sN), ('F', sF)):  # hands may be led to a place: (x from the pivot, height above the floor)
            if p.get('hand' + n):
                p['arm' + n] = s.toward(q, complex(s.X + p['hand' + n][0], s.Y - p['hand' + n][1]))
            if p.get('on' + n) and p.get('on' + n)[0] > -900:  # the other hand on the mace, so many pixels along its shaft
                p['arm' + n] = s.toward(q, s.arm(None, '', sN, *p['armN']) + p['on' + n][0] * 1j * np.exp(-1j * rad(p['mace'][0])))
        if 'behind0' in after:
            after['behind0'](s, cv, r, p)
        for i, (side, ax, ay) in enumerate(s.g.get('back', ())):  # the extra arms, from behind the shoulders
            q = s.here(s.at['near' if side == 'B' else 'far'] + complex(ax, ay) * s.P['torso'].k)
            r['b%d' % i] = s.arm(cv, side, q, *p['back%d' % i], kind=kinds[2 + i])
        r['F'] = s.arm(cv, 'F', sF, *p['armF'], kind=kinds[1])
        hN = s.arm(None, '', sN, *p['armN'], kind=kinds[0])
        r['N'] = hN
        if after and 'behind' in after:
            after['behind'](s, cv, r, p)
        leg('F', 'F')
        leg('N', '')
        cv.put(s.P['torso'], s.f)
        (
            (s.cloth(cv, pel, p['swing'], p['ph'], p['flap']), cv.put(s.P['torso'], s.f, s.buckle) if s.g.get('buckle') else None)
            if s.P['sash']
            else None
        )
        if after and 'held' in after:
            after['held'](s, cv, r, p)
        s.arm(cv, '', sN, *p['armN'], kind=kinds[0])
        cv.put(s.P['torso'], s.body, s.cap, s.soft) if s.g['cap'] else None
        if after and 'over' in after:
            after['over'](s, cv, r, p)
        s.r = r
        return cv


def gait(fig, n, lean, stride=1.0, foot=0.9, swing=1.0, m='walk', flat=-18):
    """A recorded human walk on this figure. Returns poses, leg angles, and how far the ground moves in a cycle."""
    toe, heel = (fig.lg['toe'] - fig.lg['ankle']), (fig.lg['heel'] - fig.lg['ankle'])
    F = []
    low = []
    ax = []
    mt = np.mean(MO[m]['trunk'])
    for i in range(n):
        o = sample(m, i / n)
        q = {}
        y = {}
        for s, S in (('n', 'N'), ('f', 'F')):
            mean = np.mean(MO[m][s + 'th'])
            more = (stride - 1) * (o[s + 'th'] - mean)
            th = o[s + 'th'] + more
            b = o[s + 'th'] - o[s + 'sh']
            kn = knee(b)
            t = th - (b - kn) * 0.35
            ft = (o[s + 'ft'] + more * 0.5 - flat) * foot
            q[S] = (t, t - kn, ft)
            u = np.exp(-1j * rad(ft))
            _, E = fig.leg(None, '', 0j, ang=q[S][:2], foot=ft)
            y[S] = (E.imag + max((toe * u).imag, (heel * u).imag), E.real)
        F.append((o, q))
        low.append(max(y['N'][0], y['F'][0]))
        ax.append((y['N'], y['F']))
    f = np.fft.rfft(low)
    f[6:] = 0
    hip = np.minimum(np.fft.irfft(f, n), low)
    out = []
    go = []
    for i, (o, q) in enumerate(F):
        a, b = ax[i], ax[(i + 1) % n]
        j = 0 if a[0][0] > a[1][0] else 1
        go.append(a[j][1] - b[j][1])
        ph = 2 * math.pi * i / n
        out.append(
            (
                dict(
                    drop=fig.hipUp - fig.lift - hip[i],
                    lean=lean + (o['trunk'] - mt),
                    head=-(lean + o['trunk'] - mt) * 0.7,
                    ph=2 * ph,
                    breath=0.3 * math.sin(ph),
                    swing=2 + 7 * math.sin(ph * 2 + 0.6) * 0.5,
                    armN=(o['nup'] * swing, o['nup'] * swing + (o['nfo'] - o['nup']) * 0.9),
                    armF=(o['fup'] * swing, o['fup'] * swing + (o['ffo'] - o['fup']) * 0.9),
                ),
                q,
            )
        )
    return out, float(np.median(go)) * n


MO = json.load(open(f'{HERE}/motion.json'))


def sample(m, p):
    o = {}
    for n, v in MO[m].items():
        if isinstance(v, list):
            x = p % 1 * len(v)
            i = int(x)
            o[n] = v[i] * (1 - x + i) + v[(i + 1) % len(v)] * (x - i)
    return o


def knee(b):
    b -= 12.0
    return 5 * math.log1p(math.exp(b / 5)) if b < 60 else b
