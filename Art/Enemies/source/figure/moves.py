"""Every move of the two-legged characters. Distances are written for the guard and scaled by F.u."""

import math, numpy as np
from functools import lru_cache
from PIL import Image
from puppet import gait, keys, ss, rad
import cast

pi2 = 2 * math.pi
REF = 167.0
DIST = ('x', 'drop', 'mane')


def scaled(F, p):
    u = F.u
    o = dict(p)
    for k in DIST:
        if k in o:
            o[k] = o[k] * u
    for k in ('footN', 'footF'):
        if k in o:
            x, h, t = o[k]
            o[k] = (x * u, h * u, t)
    for k in ('handN', 'handF'):
        if k in o:
            o[k] = (o[k][0] * u, o[k][1] * u)
    return o


STAND = dict(
    footN=(-30.0, 0.0, 0.0),
    footF=(38.0, 0.0, 0.0),
    x=0.0,
    drop=5.0,
    lean=-2.0,
    spine=0.0,
    head=2.0,
    armN=(-10.0, 8.0),
    armF=(10.0, 30.0),
    mace=(0.0,),
    mane=0.0,
    swing=0.0,
    breath=0.0,
    flap=3.0,
)


def T(p, **k):
    return {**p, **k}


# what each one holds and how
STYLE = dict(
    imp=dict(kind='claw', armN=(-4.0, 84.0), armF=(12.0, 40.0), attack='throw', lean=2.0, gait=(16, 24, 0, 1.0, 0.7), walkN=(-2.0, 82.0)),
    kutti=dict(kind='claw', armN=(-4.0, 84.0), armF=(12.0, 40.0), attack='flare', lean=2.0, gait=(14, 26, 2, 1.12, 0.8), walkN=(-6.0, 78.0)),
    cultist=dict(hold='staff', armN=(44.0, 92.0), armF=(4.0, 20.0), attack='staff'),
    jala=dict(
        kind='claw',
        kindF='claw',
        armN=(-14.0, 58.0),
        armF=(16.0, 86.0),
        attack='breath',
        lean=5.0,
        gait=(18, 20, 5, 0.86, 0.5),
        walkN=(-10.0, 62.0),
        walkF=(20.0, 88.0),
    ),
    mahisha=dict(hold='mace', attack='mace', mg=0.30, gait=(18, 22, 2, 1.05, 0.8)),
    rakta=dict(hold='mace', attack='mace', mg=0.30, gait=(20, 20, 0, 1.0, 0.8)),
    bindu=dict(hold='mace', attack='mace', mg=0.30, gait=(16, 24, 0, 1.05, 0.8)),
    guard=dict(hold='mace', attack='mace', mg=0.29, gait=(20, 20, -1, 1.02, 0.8)),
    bhuta=dict(hold='drum', armN=(6.0, 86.0), armF=(22.0, 84.0), attack='drum', gait=(18, 22, 0, 0.95, 0.4), walkN=(6.0, 88.0), walkF=(22.0, 86.0)),
    nisha=dict(hold='wings', armN=(-16.0, 26.0), armF=(18.0, 60.0), attack='drop', fly=1),
    maricha=dict(hold='blade', armN=(-4.0, 72.0), armF=(10.0, 34.0), attack='knife'),
)


def prop(F, n):
    """How the held thing is drawn, and with which hand."""
    st = STYLE[n]
    h = st.get('hold')

    def held(s, cv, r, p):
        if h in ('mace', 'staff', 'blade') and not p.get('gone'):
            P = s.P[h]
            W, H = P.x.max(), P.y.max()
            sz = {'mace': (0.5, st.get('mg', 0.3)), 'staff': (0.5, 0.42), 'blade': (0.55, 0.80)}[h]
            g = p.get('grip', (sz[1],))
            g = g[0] if isinstance(g, tuple) else g
            m = p['mace'][0]
            L = (H * (1 - g) + 3) if h == 'mace' else 0
            while L and abs(m) < 90 and r['N'].imag + L * math.cos(rad(m)) > s.Y + 3:
                m += 2 if m >= 0 else -2  # its head rests on the floor, never in it
            u = np.exp(-1j * rad(m))
            c = complex(W * sz[0], H * g)

            def f(X, Y):
                z = r['N'] + (X + 1j * Y - c) * u
                return z.real, z.imag

            cv.put(P, f)

    def drum(s, cv, r, p):
        P = s.P['drum']
        q = s.here(s.at['hip'] + complex(W0 * 0.44, -W0 * 0.02))
        u = np.exp(-1j * rad(p.get('tilt', (8.0,))[0]))
        c = complex(P.x.max() / 2, P.y.max() * 0.12)
        cv.put(P, lambda X, Y: (lambda z: (z.real, z.imag))(q + (X + 1j * Y - c) * u))

    def wing(s, cv, r, p, back):
        P = s.P['wingF' if back else 'wing']
        a = p.get('wings', (0.0,))[0]
        q = s.here((s.at['far'] if back else s.at['near']) * 1 + complex(W0 * (-0.42 if back else 0.20), W0 * (-0.10 if back else -0.04)))
        c = complex(P.x.max() * F.g.get('wingAt', (0.95, 0.78))[0], P.y.max() * F.g.get('wingAt', (0.95, 0.78))[1])
        lag = p.get('wlag', (0.0,))[0]

        def f(X, Y):
            z = X + 1j * Y - c
            R = np.abs(z) / P.x.max()
            th = rad(a + (9 if back else 0)) + rad(lag) * np.clip(R, 0, 1.3) ** 1.5
            z = z * np.exp(1j * th)
            return q.real + z.real * (0.94 if back else 1), q.imag + z.imag

        cv.put(P, s.above(f))

    W0 = F.P['torso'].x.max()
    o = {}
    if h in ('mace', 'staff', 'blade'):
        o['held'] = held
    if h == 'drum':
        o['held'] = drum
    if h == 'wings':
        o['behind0'] = lambda s, cv, r, p: (wing(s, cv, r, p, 1), wing(s, cv, r, p, 0))
    return o


def shot(n, p, legs=None, G=None):
    F = cast.fig(n, G)
    st = STYLE[n]
    k = p.pop('kind', 0) or st.get('kind', 'fist')
    kf = p.pop('kindF', 0) or st.get('kindF', 'fist')
    if 'mace' in p and not isinstance(p['mace'], tuple):
        p['mace'] = (p['mace'],)
    for q in ('wings', 'wlag', 'tilt', 'grip'):
        if q in p and not isinstance(p[q], tuple):
            p[q] = (p[q],)
    return F.draw(p, legs=legs, after=prop(F, n), kinds=(k, kf)).finish()


def base(n):
    st = STYLE[n]
    b = T(STAND, lean=-2.0 + st.get('lean', 0), armN=st.get('armN', (-10.0, 8.0)), armF=st.get('armF', (8.0, 26.0)))
    if st.get('hold') == 'mace':
        b.pop('armN')
        b.update(handN=(36.0, cast.fig(n).P['mace'].y.max() * 0.925 / cast.fig(n).u + 1), mace=3.0, grip=0.075)
    if st.get('hold') == 'staff':
        b.update(mace=-3.0, grip=0.42)
    if st.get('hold') == 'blade':
        b.update(mace=-52.0, grip=0.8)
    if st.get('fly'):
        b.update(wings=0.0, wlag=0.0, drop=-26.0, lean=st.get('lean', 8.0), footN=(-44.0, 20.0, -34.0), footF=(6.0, 34.0, -20.0))
    return b


def add(p, **k):
    o = dict(p)
    for a, v in k.items():
        o[a] = tuple(np.add(o[a], v)) if isinstance(o[a], tuple) else o[a] + v
    return o


def flap(a):
    return dict(wings=-16 + 26 * math.cos(a), wlag=20 * math.sin(a))  # tips trail behind the arm of the wing


def idle(n, i, N, G=None):
    F = cast.fig(n, G)
    st = STYLE[n]
    a = pi2 * i / N
    b = 0.5 - 0.5 * math.cos(a)
    p = base(n)
    if st.get('fly'):
        f = flap(2 * a)
        p = T(
            add(
                p,
                drop=9 * math.sin(2 * a + 0.5),
                lean=1.5 * math.sin(a),
                armN=(3 * math.sin(a), 5 * math.sin(a + 0.6)),
                armF=(3 * math.sin(a + 1), 5 * math.sin(a + 1.6)),
            ),
            **f
        )
        p['footN'] = (-44 + 4 * math.sin(2 * a), 20 - 7 * math.sin(2 * a + 0.3), -34.0 + 5 * math.sin(2 * a))
        p['footF'] = (6 + 4 * math.sin(2 * a + 0.6), 34 - 7 * math.sin(2 * a + 0.8), -20.0 + 5 * math.sin(2 * a + 0.6))
    else:
        p = add(p, breath=b, drop=1.2 * b, x=1.4 * math.sin(a), head=-1.5 * b, armF=(1.5 * b, 3 * b))
        if 'handN' in p:
            p = add(p, handN=(0.0, -1.0 * b))
        else:
            p = add(p, armN=(-1.5 * b, 2.5 * b))
        if st.get('hold') == 'drum':
            p['tilt'] = 8 + 1.0 * b
    return shot(n, T(scaled(F, p), ph=a), G=G)


@lru_cache(None)
def steps(n, N, G=None):
    st = STYLE[n]['gait']
    return gait(cast.fig(n, G), N, -3 + st[2], stride=st[3], swing=st[4])


def walk(n, i, N, G=None):
    F = cast.fig(n, G)
    st = STYLE[n]
    p, q = steps(n, N, G)[0][i]
    b = math.sin(2 * pi2 * i / N + 0.5)
    p = dict(p, x=0.0)
    if st.get('hold') == 'mace':
        p.update(handN=(8 * F.u + 1.0 * b, F.hipUp - p['drop'] + 70 * F.u + 1.4 * b * F.u), mace=-113 + 2.0 * b, head=p['head'] + 2, grip=st['mg'])
    if 'walkN' in st:
        s = p['armN']
        w = st['walkN']
        p['armN'] = (w[0] + s[0] * 0.3, w[1] + s[0] * 0.3 + 2 * b)
    if 'walkF' in st:
        s = p['armF']
        w = st['walkF']
        p['armF'] = (w[0] + s[0] * 0.3, w[1] + s[0] * 0.3 - 2 * b)
    if st.get('hold') == 'drum':
        p['tilt'] = 8 + 3 * b
    return shot(n, p, legs=q, G=G)


def K(n, L):
    b = base(n)
    return [(L[0][0], b)] + [(f, {k: v for k, v in p.items()}) for f, p in L[1:-1]] + [(L[-1][0], b)]


# attacks at 20 frames a second: 14 frames, the blow or the shot at frame 7
def attack(n, t, G=None):
    F = cast.fig(n, G)
    a = STYLE[n]['attack']
    b = base(n)
    ex = {}
    if a == 'mace':
        L = [
            (0, b),
            (
                2.6,
                dict(
                    x=-10.0,
                    drop=12.0,
                    lean=-9.0,
                    spine=-5.0,
                    head=8.0,
                    handN=(26.0, 232.0),
                    mace=100.0,
                    armF=(40.0, 80.0),
                    swing=-6.0,
                    breath=1.0,
                    footF=(36.0, 2.0, 8.0),
                    grip=0.18,
                ),
            ),
            (
                5.3,
                dict(
                    x=-12.0,
                    drop=9.0,
                    lean=-14.0,
                    spine=-8.0,
                    head=12.0,
                    handN=(-40.0, 300.0),
                    mace=226.0,
                    armF=(122.0, 196.0),
                    swing=-8.0,
                    footF=(50.0, 12.0, 14.0),
                ),
            ),
            (
                7,
                dict(
                    x=18.0,
                    drop=24.0,
                    lean=12.0,
                    spine=8.0,
                    head=-8.0,
                    handN=(82.0, 196.0),
                    mace=118.0,
                    armF=(76.0, 104.0),
                    swing=8.0,
                    breath=0.0,
                    footF=(74.0, 2.0, 8.0),
                ),
            ),
            (
                8,
                dict(
                    x=26.0,
                    drop=38.0,
                    lean=24.0,
                    spine=14.0,
                    head=-20.0,
                    handN=(92.0, 96.0),
                    mace=66.0,
                    armF=(46.0, 68.0),
                    swing=12.0,
                    footF=(78.0, 0.0, 0.0),
                ),
            ),
            (9.8, dict(x=27.0, drop=42.0, lean=26.0, spine=15.0, head=-22.0, handN=(92.0, 90.0), mace=60.0, armF=(42.0, 62.0), swing=8.0)),
            (
                12,
                dict(
                    x=16.0,
                    drop=22.0,
                    lean=12.0,
                    spine=6.0,
                    head=-8.0,
                    handN=(74.0, 140.0),
                    mace=34.0,
                    armF=(24.0, 48.0),
                    swing=-4.0,
                    footF=(66.0, 3.0, 4.0),
                    grip=0.18,
                ),
            ),
            (14, b),
        ]
    elif a in ('throw', 'knife'):
        L = [
            (0, b),
            (
                2.5,
                dict(x=-8.0, drop=12.0, lean=-8.0, spine=-5.0, head=7.0, armN=(-62.0, 24.0), armF=(48.0, 70.0), swing=-5.0, breath=1.0, mace=-20.0),
            ),
            (
                5,
                dict(
                    x=-14.0,
                    drop=10.0,
                    lean=-14.0,
                    spine=-9.0,
                    head=12.0,
                    armN=(-150.0, -62.0),
                    armF=(82.0, 96.0),
                    footF=(48.0, 14.0, 14.0),
                    swing=-8.0,
                    mace=60.0,
                ),
            ),
            (6.2, dict(x=4.0, drop=14.0, lean=0.0, spine=0.0, head=2.0, armN=(-196.0, -128.0), armF=(64.0, 84.0), footF=(66.0, 6.0, 10.0), mace=0.0)),
            (
                7.2,
                dict(
                    x=20.0,
                    drop=22.0,
                    lean=13.0,
                    spine=9.0,
                    head=-9.0,
                    armN=(-268.0, -250.0),
                    armF=(20.0, 56.0),
                    footF=(74.0, 0.0, 0.0),
                    swing=10.0,
                    mace=-90.0,
                ),
            ),
            (9, dict(x=26.0, drop=28.0, lean=21.0, spine=12.0, head=-16.0, armN=(-332.0, -316.0), armF=(-20.0, 20.0), swing=6.0)),
            (
                11.5,
                dict(x=12.0, drop=14.0, lean=8.0, spine=4.0, head=-5.0, armN=(-354.0, -318.0), armF=(2.0, 34.0), footF=(58.0, 3.0, 4.0), swing=-3.0),
            ),
            (14, T(b, armN=(b['armN'][0] - 360, b['armN'][1] - 360))),
        ]
        if t > 7.0:
            ex = dict(kind='fist') if a == 'throw' and t < 12.5 else dict(gone=1) if a == 'knife' and t < 12.5 else {}
    elif a == 'swipe':  # rakes with both hands, one after the other
        L = [
            (0, b),
            (3, dict(x=-10.0, lean=-6.0, spine=-6.0, head=9.0, armN=(-70.0, -20.0), armF=(70.0, 120.0), swing=-8.0)),
            (5.4, dict(x=-14.0, lean=-10.0, spine=-9.0, head=12.0, armN=(-150.0, -110.0), armF=(108.0, 160.0), swing=-12.0)),
            (7, dict(x=26.0, lean=20.0, spine=12.0, head=-16.0, armN=(-268.0, -244.0), armF=(60.0, 86.0), swing=16.0)),
            (9, dict(x=30.0, lean=24.0, spine=14.0, head=-20.0, armN=(-326.0, -302.0), armF=(20.0, 52.0), swing=10.0)),
            (14, T(b, armN=(b['armN'][0] - 360, b['armN'][1] - 360))),
        ]
    elif a == 'staff':
        L = [
            (0, b),
            (3, dict(x=-8.0, drop=9.0, lean=-7.0, spine=-5.0, head=5.0, armN=(44.0, 128.0), armF=(38.0, 92.0), mace=6.0, breath=1.4, swing=-5.0)),
            (
                5.5,
                dict(x=-10.0, drop=8.0, lean=-9.0, spine=-6.0, head=8.0, armN=(74.0, 150.0), armF=(66.0, 132.0), mace=14.0, footF=(50.0, 8.0, 10.0)),
            ),
            (
                7,
                dict(
                    x=16.0,
                    drop=18.0,
                    lean=9.0,
                    spine=6.0,
                    head=-6.0,
                    armN=(62.0, 92.0),
                    armF=(84.0, 108.0),
                    mace=-34.0,
                    footF=(66.0, 0.0, 0.0),
                    swing=9.0,
                    breath=0.0,
                ),
            ),
            (9, dict(x=19.0, drop=20.0, lean=11.0, spine=7.0, head=-8.0, armN=(60.0, 88.0), armF=(76.0, 98.0), mace=-38.0, swing=4.0)),
            (14, b),
        ]
    elif a == 'breath':
        L = [
            (0, b),
            (3, dict(x=-8.0, drop=8.0, lean=-10.0, spine=-9.0, head=13.0, armN=(-42.0, 26.0), armF=(-14.0, 50.0), breath=3.0)),
            (
                5.2,
                dict(
                    x=-10.0, drop=8.0, lean=-13.0, spine=-11.0, head=17.0, armN=(-52.0, 14.0), armF=(-24.0, 42.0), breath=4.0, footF=(44.0, 4.0, 8.0)
                ),
            ),
            (
                7,
                dict(
                    x=16.0,
                    drop=22.0,
                    lean=20.0,
                    spine=14.0,
                    head=-20.0,
                    armN=(24.0, 92.0),
                    armF=(44.0, 112.0),
                    breath=-1.0,
                    footF=(62.0, 0.0, 0.0),
                    swing=9.0,
                ),
            ),
            (10, dict(x=17.0, drop=23.0, lean=21.0, spine=15.0, head=-19.0, armN=(18.0, 88.0), armF=(40.0, 108.0), breath=-2.0)),
            (14, b),
        ]
    elif a == 'flare':
        L = [
            (0, b),
            (3, dict(x=0.0, drop=22.0, lean=10.0, spine=10.0, head=-6.0, armN=(-20.0, 96.0), armF=(6.0, 110.0), breath=0.0)),
            (7, dict(x=0.0, drop=-2.0, lean=-8.0, spine=-8.0, head=10.0, armN=(152.0, 214.0), armF=(112.0, 178.0), breath=4.0, mane=-8.0)),
            (10, dict(x=0.0, drop=0.0, lean=-10.0, spine=-9.0, head=12.0, armN=(158.0, 224.0), armF=(118.0, 186.0), breath=4.0)),
            (14, b),
        ]
        q = keys(L, t)
        w = float(ss(t / 5)) * 3 * math.sin(t * 3.7)
        q = add(q, armN=(w, w), armF=(-w, -w))
        q = scaled(F, q)
        q.update(kindF='claw' if t > 1 else 'fist', ph=t * 1.3, wave=13)
        return shot(n, q, G=G)
    elif a == 'drum':
        L = [
            (0, b),
            (3, dict(x=-5.0, drop=8.0, lean=-6.0, spine=-5.0, head=7.0, armN=(70.0, 158.0), armF=(18.0, 80.0), breath=1.0, tilt=4.0)),
            (5.5, dict(x=-8.0, drop=6.0, lean=-9.0, spine=-7.0, head=10.0, armN=(118.0, 192.0), armF=(26.0, 92.0), tilt=2.0)),
            (7, dict(x=8.0, drop=16.0, lean=8.0, spine=7.0, head=-9.0, armN=(14.0, 82.0), armF=(48.0, 120.0), tilt=15.0, breath=0.0, swing=5.0)),
            (8.6, dict(x=4.0, drop=11.0, lean=3.0, spine=3.0, head=-3.0, armN=(34.0, 104.0), armF=(20.0, 78.0), tilt=9.0)),
            (10.2, dict(armN=(8.0, 84.0), armF=(38.0, 108.0), tilt=11.0)),
            (14, b),
        ]
        L[0] = (0, T(b, tilt=8.0))
        L[-1] = (14, T(b, tilt=8.0))
    elif a == 'drop':
        L = [
            (0, b),
            (
                4,
                dict(
                    drop=-40.0,
                    lean=-6.0,
                    spine=-5.0,
                    head=10.0,
                    armN=(-120.0, -60.0),
                    armF=(110.0, 170.0),
                    wings=22.0,
                    wlag=-10.0,
                    footN=(-34.0, 30.0, -40.0),
                ),
            ),
            (
                7,
                dict(
                    drop=-6.0,
                    lean=22.0,
                    spine=12.0,
                    head=-16.0,
                    armN=(30.0, 62.0),
                    armF=(52.0, 80.0),
                    wings=-52.0,
                    wlag=24.0,
                    footN=(-66.0, 26.0, -50.0),
                    footF=(-20.0, 42.0, -40.0),
                ),
            ),
            (9.5, dict(drop=-14.0, lean=20.0, spine=10.0, head=-14.0, armN=(16.0, 50.0), armF=(40.0, 72.0), wings=-30.0, wlag=-14.0)),
            (14, b),
        ]
        w0 = flap(0)
        L[0] = (0, T(b, **w0))
        L[-1] = (14, T(b, **w0))
    p = keys(L, t)
    return shot(n, T(scaled(F, p), ph=t * 0.6, **ex), G=G)


def hit(n, t, G=None):
    F = cast.fig(n, G)
    b = base(n)
    st = STYLE[n]
    arms = dict(armF=tuple(np.add(b['armF'], (42.0, 34.0))))
    if 'handN' in b:
        arms['handN'] = (20.0, b['handN'][1] + 13)
        arms['mace'] = 22.0
    else:
        arms['armN'] = tuple(np.add(b['armN'], (-34.0, -18.0)))
    L = [
        (0, add(b, x=-4.0, lean=-5.0, head=-6.0)),
        (1.2, dict(x=-20.0, drop=b['drop'] + 11, lean=b['lean'] - 17.0, spine=-11.0, head=-13.0, swing=10.0, **arms)),
        (2.6, dict(x=-17.0, drop=b['drop'] + 13, lean=b['lean'] - 11.0, spine=-5.0, head=8.0)),
        (5, b),
    ]
    if 'wings' in b:
        L[1][1].update(wings=14.0, wlag=-16.0)
    return shot(n, T(scaled(F, keys(L, t)), ph=t, kind='fist' if st.get('hold') or n != 'jala' and t < 4 else None), G=G)


def fall(n, t, N, G=None):
    if STYLE[n].get('fly') and STYLE[n].get('hold') != 'wings' or STYLE[n].get('coil'):
        return fade(n, t)
    """Knees give way, the body goes down on its back and breaks up into embers and dust. t: 0 to 1."""
    F = cast.fig(n, G)
    b = base(n)
    H = F.hipUp / F.u
    low = H - 26.0 - F.lift / F.u
    if 'handN' in b:
        b.pop('handN')
        b['armN'] = (34.0, 70.0)
    L = [
        (0, add(b, x=-6.0, lean=-6.0, head=-8.0)),
        (0.16, dict(x=-18.0, drop=22.0, lean=-16.0, spine=-12.0, head=-16.0, armN=(-50.0, -24.0), armF=(72.0, 104.0), swing=8.0)),
        (
            0.36,
            dict(
                x=-34.0,
                drop=H * 0.50,
                lean=-24.0,
                spine=-8.0,
                head=-6.0,
                armN=(-62.0, -40.0),
                armF=(58.0, 96.0),
                footN=(0.0, 0.0, 0.0),
                footF=(66.0, 0.0, 6.0),
            ),
        ),
        (
            0.58,
            dict(
                x=-58.0,
                drop=low,
                lean=-74.0,
                spine=-8.0,
                head=4.0,
                armN=(-96.0, -104.0),
                armF=(-150.0, -128.0),
                footN=(54.0, 2.0, 24.0),
                footF=(92.0, 10.0, 44.0),
                swing=30.0,
            ),
        ),
        (
            0.70,
            dict(
                x=-60.0,
                drop=low - 3.0,
                lean=-80.0,
                spine=-2.0,
                head=14.0,
                armN=(-104.0, -96.0),
                armF=(-158.0, -150.0),
                footN=(72.0, 4.0, 58.0),
                footF=(96.0, 6.0, 66.0),
                swing=60.0,
            ),
        ),
        (1.0, dict(x=-60.0, drop=low, lean=-84.0, spine=0.0, head=8.0, armN=(-100.0, -92.0), armF=(-160.0, -156.0))),
    ]
    if 'wings' in b:
        L[2][1].update(wings=-20.0, wlag=-10.0)
        L[3][1].update(wings=-40.0)
        L[4][1].update(wings=-34.0)
    if 'mace' in b:
        L[2][1]['mace'] = 60.0
        L[3][1]['mace'] = 88.0
    im = shot(n, T(scaled(F, keys(L, t)), ph=t * 6, flap=0.0, kind='fist', kindF='fist'), G=G)
    return dissolve(im, (t - 0.62) / 0.38, F) if t > 0.62 else im


@lru_cache(4)
def noise(h, w):
    import cv2

    r = np.random.default_rng(5)
    a = sum(
        cv2.resize(r.random((h // s + 2, w // s + 2)).astype(np.float32), (w, h), interpolation=cv2.INTER_NEAREST if s < 4 else cv2.INTER_LINEAR) * k
        for s, k in ((14, 0.5), (5, 0.3), (2, 0.2))
    )
    return (a - a.min()) / (a.max() - a.min()), r.random((h, w)), r.random((h, w))


def dissolve(im, q, F=None, glow=((255, 214, 120), (235, 120, 40)), rise=70):
    """Burns away in patches; the loose bits float up."""
    a = np.asarray(im).copy()
    h, w = a.shape[:2]
    n, r1, r2 = noise(h, w)
    n = np.clip((n - 0.2) / 0.6, 0, 1)
    e = q * 1.15
    m = a[..., 3] > 0
    o = a.copy()
    o[m & (n < e)] = 0
    k = m & (n >= e) & (n < e + 0.05)
    o[k, :3] = glow[0]
    k = m & (n >= e + 0.05) & (n < e + 0.10)
    o[k, :3] = glow[1]
    y, x = np.where(m & (n < e) & (n > e - 0.38) & (r1 < 0.05))
    age = (e - n[y, x]) / 0.38
    Y = (y - rise * age * (0.4 + r2[y, x])).astype(int)
    X = (x + 10 * np.sin(age * 5 + r2[y, x] * 6)).astype(int)
    ok = (Y > 1) & (Y < h - 2) & (X > 1) & (X < w - 2)
    Y, X, age = Y[ok], X[ok], age[ok]
    big = age < 0.5
    for dy, dx in ((0, 0), (0, 1), (1, 0), (1, 1)):
        s = slice(None) if (dy, dx) == (0, 0) else big
        o[Y[s] + dy, X[s] + dx] = np.where((age[s] < 0.35)[:, None], (*glow[0], 255), (*glow[1], 255))
    return Image.fromarray(o)


def slither(n, i, N):
    """The rings push, the body above them sways and leans into the way it goes."""
    F = cast.fig(n)
    a = pi2 * i / N
    big = STYLE[n].get('boss')
    b = bbase(n) if big else base(n)
    s = math.sin(a)
    p = T(
        add(
            b,
            lean=10.0,
            spine=-3.0 + 2 * math.sin(a - 1.0),
            head=-6.0 + 2 * math.sin(a - 0.6),
            armN=(-6.0 + 7 * s, 4 + 7 * s),
            armF=(6 - 7 * s, 10 - 7 * math.sin(a - 0.5)),
        ),
        drop=b['drop'] + 14 + 9 * math.cos(a),
        x=9 * s,
        sway=1.9,
        wag=(6 * math.sin(a + 0.8),),
        rip=0.055,
    )
    return (bshot if big else shot)(n, T((bs if big else scaled)(F, p), ph=a))


def fade(n, t):
    """Ghosts come apart in the air; serpents sink down on their rings."""
    F = cast.fig(n)
    st = STYLE[n]
    big = st.get('boss')
    b = bbase(n) if big else base(n)
    m = 2.0 if big else 1.0
    H = F.hipUp / (bu(F) if big else F.u)
    if st.get('fly'):
        L = [
            (0, add(b, x=-6.0 * m, lean=-6.0, head=-8.0)),
            (
                0.2,
                dict(x=-22.0 * m, drop=b['drop'] - 10 * m, lean=-20.0, spine=-14.0, head=-16.0, armN=(-60.0, -34.0), armF=(80.0, 112.0), swing=16.0),
            ),
            (
                0.55,
                dict(x=-26.0 * m, drop=b['drop'] + 6 * m, lean=-26.0, spine=-16.0, head=-24.0, armN=(-88.0, -70.0), armF=(104.0, 132.0), swing=26.0),
            ),
            (1.0, dict(x=-26.0 * m, drop=b['drop'] + 26 * m, lean=-14.0, spine=10.0, head=-30.0, armN=(-36.0, -16.0), armF=(30.0, 46.0), swing=8.0)),
        ]
        c = 0.34
    else:
        L = [
            (0, add(b, x=-6.0 * m, lean=-6.0, head=-8.0)),
            (0.16, dict(x=-20.0 * m, drop=b['drop'] + 8, lean=-20.0, spine=-12.0, head=-16.0, armN=(-58.0, -30.0), armF=(78.0, 108.0), wag=(14.0,))),
            (0.38, dict(x=8.0 * m, drop=H * 0.22, lean=14.0, spine=12.0, head=-22.0, armN=(8.0, 22.0), armF=(24.0, 44.0), wag=(-6.0,))),
            (0.62, dict(x=22.0 * m, drop=H * 0.46, lean=44.0, spine=30.0, head=-36.0, armN=(18.0, 22.0), armF=(26.0, 34.0), wag=(-18.0,))),
            (0.72, dict(x=20.0 * m, drop=H * 0.44, lean=41.0, spine=28.0, head=-32.0)),
            (1.0, dict(x=22.0 * m, drop=H * 0.48, lean=46.0, spine=30.0, head=-38.0, wag=(-24.0,))),
        ]
        L[0][1]['wag'] = (0.0,)
        c = 0.62
    im = (bshot if big else shot)(n, T((bs if big else scaled)(F, keys(L, t)), ph=t * 5))
    return dissolve(im, (t - c) / (1 - c), F) if t > c else im


def table(n):
    """name of each move: frames, frames a second, loops, painter"""
    st = STYLE[n]
    o = dict(Idle=(16 if not st.get('fly') else 20, 11 if not st.get('fly') else 16, True, lambda i: idle(n, i, 16 if not st.get('fly') else 20)))
    if 'gait' in st:
        N, f = st['gait'][:2]
        o['Move'] = (N, f, True, lambda i: walk(n, i, N))
    if st.get('coil'):
        o['Move'] = (18, 18, True, lambda i: slither(n, i, 18))
    o['Attack'] = (14, 20, False, lambda i: attack(n, i))
    o['Hit'] = (5, 16, False, lambda i: hit(n, i))
    o['Defeat'] = (18, 18, False, lambda i: fall(n, i / 17, 18))
    return o


# ---- the bosses. Their distances are written for the Yaksha (hip height 288). 20 frames a second, blows land at frame 12
K6 = ('fist', 'fist', 'claw', 'fist', 'claw', 'fist')
REST = dict(back0=(118.0, 176.0), back1=(77.0, 140.0), back2=(-122.0, -52.0), back3=(-81.0, -23.0))


def B(a, b, c, d):
    return dict(back0=a, back1=b, back2=c, back3=d)


def rear(a, e=0.0):
    """The four arms behind, always slowly moving, each at its own time. e: spreads them."""
    s = lambda k: math.sin(a + k)
    return dict(
        back0=(118 + 7 * s(0) + e * 12, 178 + 10 * s(-0.7) + e * 4),
        back1=(72 + 6 * s(1.2) + e * 10, 136 + 9 * s(0.5) + e * 10),
        back2=(-128 + 7 * s(2.1) - e * 10, -62 + 10 * s(1.4) - e * 20),
        back3=(-80 + 6 * s(3.3) - e * 10, -18 + 9 * s(2.6) - e * 14),
    )


STYLE.update(
    spirit=dict(fly=1, lean=6.0, armN=(-20.0, 2.0), armF=(16.0, 44.0), attack='throw'),
    churel=dict(fly=1, lean=7.0, armN=(-22.0, 8.0), armF=(20.0, 58.0), attack='swipe'),
    naga=dict(coil=1, lean=0.0, armN=(-16.0, 14.0), armF=(18.0, 48.0), attack='throw'),
    nagini=dict(coil=1, lean=0.0, armN=(-18.0, 20.0), armF=(20.0, 60.0), attack='throw'),
    archivist=dict(boss=1, fly=1, lean=4.0, armN=(-20.0, 6.0), armF=(22.0, 58.0)),
    asura=dict(boss=1, fly=1, lean=4.0, armN=(-22.0, 10.0), armF=(24.0, 52.0)),
    vritra=dict(boss=1, coil=1, lean=0.0, armN=(-20.0, 14.0), armF=(22.0, 52.0)),
    yaksha=dict(boss=1, six=1, lean=0.0, armN=(-16.0, 12.0), armF=(20.0, 46.0), gait=(24, 22, 0, 1.0, 1.0)),
    warden=dict(boss=1, hold='mace', mg=0.30, lean=0.0, armF=(16.0, 44.0), gait=(24, 20, 0, 1.0, 0.8)),
    vetala=dict(boss=1, hold='wings', fly=1, lean=6.0, armN=(-22.0, 30.0), armF=(24.0, 70.0)),
    brahma=dict(boss=1, lean=0.0, armN=(-14.0, 20.0), armF=(18.0, 52.0), gait=(26, 20, 0, 0.95, 0.9)),
    kaban=dict(boss=1, lean=2.0, armN=(-16.0, 14.0), armF=(20.0, 46.0), gait=(24, 20, 2, 1.0, 1.1)),
    maya=dict(boss=1, lean=0.0, armN=(-16.0, 14.0), armF=(20.0, 50.0), gait=(26, 20, 0, 0.95, 0.9)),
)


def bu(F):
    return F.hipUp / 288.06


def bs(F, p):
    u = bu(F)
    o = dict(p)
    for k in DIST:
        if k in o:
            o[k] = o[k] * u
    for k in ('footN', 'footF'):
        if k in o:
            x, h, t = o[k]
            o[k] = (x * u, h * u, t)
    for k in ('handN', 'handF'):
        if k in o:
            o[k] = (o[k][0] * u, o[k][1] * u)
    return o


def bbase(n):
    st = STYLE[n]
    b = dict(
        footN=(-62.0, 0.0, 0.0),
        footF=(62.0, 0.0, 0.0),
        x=0.0,
        drop=12.0,
        lean=-3.0 + st['lean'],
        spine=0.0,
        head=3.0,
        armN=st.get('armN', (-16.0, 12.0)),
        armF=st['armF'],
        swing=0.0,
        breath=0.0,
        mane=0.0,
    )
    if st.get('hold') == 'mace':
        F = cast.fig(n)
        b.pop('armN')
        b.update(handN=(72.0, F.P['mace'].y.max() * 0.925 / bu(F) + 1), mace=3.0, grip=0.075)
    if st.get('fly'):
        b.update(wings=0.0, wlag=0.0, drop=-52.0, footN=(-80.0, 34.0, -34.0), footF=(6.0, 58.0, -20.0))
    if st.get('six'):
        b.update(REST)
    return b


def bshot(n, p, legs=None, kinds=None, **k):
    F = cast.fig(n)
    st = STYLE[n]
    p = dict(p, wave=13.0)
    for q in ('mace', 'wings', 'wlag', 'tilt', 'grip'):
        if q in p and not isinstance(p[q], tuple):
            p[q] = (p[q],)
    K = list(K6) if st.get('six') else [st.get('kind', 'fist'), st.get('kindF', 'fist')]
    for j, v in enumerate(kinds or ()):
        K[j] = v or K[j]
    return F.draw(p, legs=legs, after=prop(F, n), kinds=K).finish()


def bidle(n, i, N):
    F = cast.fig(n)
    st = STYLE[n]
    a = pi2 * i / N
    b = 0.5 - 0.5 * math.cos(a)
    p = bbase(n)
    if st.get('fly'):
        p = T(
            add(
                p,
                drop=14 * math.sin(a + 0.5),
                lean=1.5 * math.sin(a),
                armN=(4 * math.sin(a), 6 * math.sin(a + 0.6)),
                armF=(4 * math.sin(a + 1), 6 * math.sin(a + 1.6)),
            ),
            **flap(a)
        )
        p['footN'] = (-80 + 7 * math.sin(a), 34 - 12 * math.sin(a + 0.3), -34.0 + 5 * math.sin(a))
        p['footF'] = (6 + 7 * math.sin(a + 0.6), 58 - 12 * math.sin(a + 0.8), -20.0 + 5 * math.sin(a + 0.6))
    else:
        p = add(p, breath=1.4 * b, drop=3 * b, x=3.5 * math.sin(a), head=-2.5 * b, armF=(3 * b, 5 * b), swing=2 * math.sin(a - 0.8))
        if 'armN' in p:
            p = add(p, armN=(-3 * b, 4 * b))
        else:
            p = add(p, handN=(0.0, -2.0 * b))
        if st.get('six'):
            p.update(rear(a))
    return bshot(n, T(bs(F, p), ph=a))


def bwalk(n, i, N):
    F = cast.fig(n)
    st = STYLE[n]
    p, q = steps(n, N)[0][i]
    u = bu(F)
    a = pi2 * i / N
    b = math.sin(2 * a + 0.5)
    p = dict(p, x=0.0)
    s, f = p['armN'], p['armF']
    if st.get('hold') == 'mace':
        p.update(handN=(14 * u + 2 * b, F.hipUp - p['drop'] + 118 * u + 2.4 * b * u), mace=-113 + 2.0 * b, grip=st['mg'])
    elif 'walkN' in st:
        w = st['walkN']
        p['armN'] = (w[0] + s[0] * 0.3, w[1] + s[0] * 0.3 + 2 * b)
        w = st['walkF']
        p['armF'] = (w[0] + s[0] * 0.3, w[1] + s[0] * 0.3 - 2 * b)
    else:
        p['armN'] = (s[0] - 6, s[1] + 4)
        p['armF'] = (f[0] + 6, f[1] + 16)
    if st.get('six'):
        p.update(rear(a), mane=-5 * math.sin(2 * a + 0.9))
    return bshot(n, p, legs=q)


def six(n, **k):
    return k if STYLE[n].get('six') else {}


def bmove(n, m, i):
    F = cast.fig(n)
    st = STYLE[n]
    b = bbase(n)
    mace = st.get('hold') == 'mace'
    fly = st.get('fly')
    w = flap(0) if fly else {}
    b.update(w)
    k = None
    if m == 'Strike' and mace:
        L = [
            (0, b),
            (
                5,
                dict(
                    x=-20.0,
                    drop=24.0,
                    lean=-11.0,
                    spine=-7.0,
                    head=10.0,
                    handN=(44.0, 392.0),
                    mace=108.0,
                    armF=(48.0, 96.0),
                    swing=-8.0,
                    breath=1.0,
                    grip=0.2,
                ),
            ),
            (
                9.4,
                dict(
                    x=-26.0,
                    drop=20.0,
                    lean=-16.0,
                    spine=-10.0,
                    head=14.0,
                    handN=(-66.0, 470.0),
                    mace=236.0,
                    armF=(116.0, 184.0),
                    footF=(88.0, 22.0, 14.0),
                    swing=-10.0,
                ),
            ),
            (
                11.4,
                dict(
                    x=30.0,
                    drop=34.0,
                    lean=11.0,
                    spine=8.0,
                    head=-8.0,
                    handN=(150.0, 330.0),
                    mace=112.0,
                    armF=(80.0, 108.0),
                    footF=(132.0, 2.0, 4.0),
                    swing=12.0,
                ),
            ),
            (
                12.4,
                dict(
                    x=44.0,
                    drop=58.0,
                    lean=24.0,
                    spine=14.0,
                    head=-20.0,
                    handN=(158.0, 176.0),
                    mace=68.0,
                    armF=(46.0, 72.0),
                    footF=(136.0, 0.0, 0.0),
                    footN=(-66.0, 6.0, -20.0),
                ),
            ),
            (14.5, dict(x=46.0, drop=62.0, lean=26.0, spine=15.0, head=-22.0, handN=(156.0, 164.0), mace=60.0, swing=6.0)),
            (18, b),
        ]
    elif m == 'Slam' and mace:
        L = [
            (0, b),
            (4, dict(drop=42.0, lean=7.0, spine=5.0, head=-5.0, handN=(90.0, 250.0), mace=24.0, armF=(20.0, 60.0), grip=0.2)),
            (
                8,
                dict(
                    x=-10.0,
                    drop=2.0,
                    lean=-13.0,
                    spine=-11.0,
                    head=13.0,
                    handN=(-34.0, 512.0),
                    mace=196.0,
                    armF=(148.0, 204.0),
                    breath=1.4,
                    swing=-8.0,
                ),
            ),
            (
                10,
                dict(
                    x=-14.0,
                    drop=0.0,
                    lean=-16.0,
                    spine=-12.0,
                    head=15.0,
                    handN=(-52.0, 516.0),
                    mace=214.0,
                    armF=(152.0, 214.0),
                    footF=(74.0, 14.0, 10.0),
                ),
            ),
            (
                12.2,
                dict(
                    x=36.0,
                    drop=104.0,
                    lean=38.0,
                    spine=24.0,
                    head=-34.0,
                    handN=(148.0, 92.0),
                    mace=74.0,
                    armF=(40.0, 56.0),
                    footF=(104.0, 0.0, 0.0),
                    footN=(-78.0, 8.0, -24.0),
                    swing=12.0,
                    breath=0.0,
                ),
            ),
            (14, dict(x=38.0, drop=110.0, lean=40.0, spine=25.0, head=-36.0, handN=(148.0, 84.0), mace=80.0)),
            (18, b),
        ]
    elif m == 'Strike':
        k = ('claw' if t0(n) else None, None)
        L = [
            (0, b),
            (
                6,
                dict(
                    x=-26.0,
                    drop=b['drop'] + 14,
                    lean=-13.0,
                    spine=-8.0,
                    head=12.0,
                    armN=(-92.0, -22.0),
                    armF=(52.0, 120.0),
                    swing=-8.0,
                    mane=-6.0,
                    breath=1.0,
                    **six(n, **B((60.0, 140.0), (30.0, 104.0), (-168.0, -96.0), (-120.0, -42.0)))
                ),
            ),
            (8.6, dict(x=-30.0, drop=b['drop'] + 16, lean=-15.0, spine=-10.0, head=14.0, armN=(-104.0, -28.0), swing=-10.0)),
            (
                11.8,
                dict(
                    x=44.0,
                    drop=b['drop'] + 22,
                    lean=13.0,
                    spine=9.0,
                    head=-9.0,
                    armN=(74.0, 92.0),
                    armF=(14.0, 72.0),
                    swing=14.0,
                    mane=16.0,
                    breath=0.0,
                    **six(n, **B((96.0, 120.0), (74.0, 96.0), (-60.0, 30.0), (-40.0, 20.0)))
                ),
            ),
            (
                13.6,
                dict(
                    x=52.0,
                    drop=b['drop'] + 26,
                    lean=16.0,
                    spine=11.0,
                    head=-12.0,
                    armN=(92.0, 110.0),
                    armF=(4.0, 60.0),
                    swing=8.0,
                    mane=8.0,
                    **six(n, **B((84.0, 104.0), (60.0, 80.0), (-20.0, 60.0), (-20.0, 44.0)))
                ),
            ),
            (16.2, dict(x=22.0, drop=b['drop'] + 10, lean=3.0, spine=2.0, head=0.0, armN=(24.0, 56.0), armF=(18.0, 50.0), swing=-6.0, mane=-4.0)),
            (18, b),
        ]
        if not fly:
            L[1][1].update(footF=(66.0, 4.0, 10.0))
            L[2][1].update(footF=(90.0, 26.0, 16.0))
            L[3][1].update(footF=(136.0, 0.0, 0.0), footN=(-66.0, 8.0, -22.0))
            L[5][1].update(footF=(98.0, 8.0, 6.0), footN=(-62.0, 0.0, 0.0))
        else:
            L[1][1].update(wings=22.0, wlag=-10.0)
            L[3][1].update(wings=-46.0, wlag=24.0, footN=(-120.0, 40.0, -54.0), footF=(-30.0, 64.0, -40.0))
            L[5][1].update(wings=-10.0, wlag=-10.0)
    elif m == 'Slam':
        L = [
            (0, b),
            (
                4,
                dict(
                    drop=b['drop'] + 28,
                    lean=6.0,
                    spine=4.0,
                    head=-4.0,
                    armN=(-40.0, -6.0),
                    armF=(-6.0, 30.0),
                    swing=4.0,
                    mane=-4.0,
                    **six(n, **B((70.0, 130.0), (40.0, 100.0), (-90.0, -20.0), (-60.0, 0.0)))
                ),
            ),
            (
                8,
                dict(
                    x=-10.0,
                    drop=b['drop'] - 8,
                    lean=-12.0,
                    spine=-10.0,
                    head=12.0,
                    armN=(150.0, 204.0),
                    armF=(140.0, 196.0),
                    swing=-8.0,
                    mane=8.0,
                    breath=1.4,
                    **six(n, **B((128.0, 176.0), (104.0, 152.0), (-178.0, -120.0), (-150.0, -92.0)))
                ),
            ),
            (9.8, dict(x=-12.0, lean=-14.0, spine=-12.0, head=14.0, armN=(156.0, 214.0), armF=(146.0, 206.0))),
            (
                12.1,
                dict(
                    x=34.0,
                    drop=122.0,
                    lean=42.0,
                    spine=26.0,
                    head=-40.0,
                    armN=(24.0, 36.0),
                    armF=(34.0, 46.0),
                    footF=(96.0, 0.0, 0.0),
                    footN=(-78.0, 8.0, -24.0),
                    swing=10.0,
                    mane=-26.0,
                    breath=0.0,
                    **six(n, **B((74.0, 92.0), (60.0, 78.0), (-110.0, -60.0), (-80.0, -30.0)))
                ),
            ),
            (13.6, dict(x=36.0, drop=128.0, lean=44.0, spine=27.0, head=-42.0, armN=(20.0, 34.0), armF=(31.0, 45.0), mane=-12.0)),
            (18, b),
        ]
        k = ('fist', 'fist')
        if fly:
            L[2][1].update(wings=24.0, drop=-90.0)
            L[4][1].update(wings=-50.0, wlag=20.0)
    elif m == 'Cast':  # gathers it low, then throws both hands forward
        A = dict(armN=(-46.0, 40.0), armF=(-20.0, 66.0))
        C = dict(armN=(60.0, 84.0), armF=(84.0, 104.0))
        if mace:
            A = dict(handN=(40.0, 300.0), mace=112.0, grip=0.3, armF=(-24.0, 56.0))
            C = dict(handN=(130.0, 340.0), mace=158.0, armF=(84.0, 106.0))
        L = [
            (0, b),
            (
                5,
                dict(
                    x=-14.0,
                    drop=b['drop'] + 14,
                    lean=-8.0,
                    spine=-7.0,
                    head=8.0,
                    swing=-6.0,
                    breath=1.4,
                    **A,
                    **six(n, **B((120.0, 196.0), (84.0, 160.0), (-150.0, -60.0), (-104.0, -20.0)))
                ),
            ),
            (
                9.5,
                dict(
                    x=-20.0,
                    drop=b['drop'] + 18,
                    lean=-11.0,
                    spine=-9.0,
                    head=11.0,
                    breath=2.2,
                    **six(n, **B((130.0, 210.0), (94.0, 170.0), (-160.0, -70.0), (-114.0, -30.0)))
                ),
            ),
            (
                12,
                dict(
                    x=26.0,
                    drop=b['drop'] + 16,
                    lean=9.0,
                    spine=7.0,
                    head=-7.0,
                    swing=10.0,
                    breath=0.0,
                    **C,
                    **six(n, **B((100.0, 112.0), (72.0, 88.0), (-196.0, -150.0), (-150.0, -110.0)))
                ),
            ),
            (14.6, dict(x=28.0, lean=10.0, spine=7.0, head=-8.0)),
            (18, b),
        ]
        if not fly:
            L[2][1].update(footF=(80.0, 14.0, 10.0))
            L[3][1].update(footF=(108.0, 0.0, 0.0), footN=(-64.0, 4.0, -12.0))
        else:
            L[1][1].update(wings=20.0, wlag=-10.0)
            L[3][1].update(wings=-36.0, wlag=20.0)
        if not mace and i > 9:
            k = ('claw' if t0(n) else None, 'claw' if t0(n) else None)
    p = keys(L, i)
    return bshot(n, T(bs(F, p), ph=i * 0.6), kinds=k)


def t0(n):
    return 'claw' in cast.fig(n).P


def brage(n, i, N):
    F = cast.fig(n)
    a = pi2 * i / N
    s = math.sin(a)
    s2 = math.sin(2 * a + 0.4)
    b = bbase(n)
    fly = STYLE[n].get('fly')
    b.update(
        drop=b['drop'] + 16 + 3 * s,
        lean=-9.0 + 1.5 * s2,
        spine=-9.0,
        head=13.0 + 2.5 * s2,
        breath=2.5 + s,
        armF=(74.0 + 4 * s, 140.0 + 7 * s2),
        mane=6 * s2,
        swing=5 * s2,
    )
    if 'armN' in b:
        b['armN'] = (-72.0 - 4 * s, -6.0 - 7 * s2)
    else:
        b.update(handN=(-40.0, 330.0 + 5 * s), mace=-140.0 + 4 * s2, grip=0.3)
    b.update(
        six(
            n,
            **B((124.0 + 5 * s, 190.0 + 8 * s2), (88.0 + 5 * s2, 158.0 + 6 * s), (-146.0 - 5 * s, -66.0 - 8 * s2), (-106.0 - 5 * s2, -30.0 - 6 * s))
        )
    )
    if fly:
        b.update(flap(a))
        b['drop'] = b['drop'] - 20
    else:
        b['footN'] = (-78.0, 0.0, 0.0)
        b['footF'] = (82.0, 0.0, 0.0)
    return bshot(n, T(bs(F, b), ph=a * 2))


def bfall(n, t):
    if STYLE[n].get('fly') and STYLE[n].get('hold') != 'wings' or STYLE[n].get('coil'):
        return fade(n, t)
    F = cast.fig(n)
    b = bbase(n)
    H = F.hipUp / bu(F)
    low = H - 44.0 - F.lift / bu(F)
    if 'handN' in b:
        b.pop('handN')
        b['armN'] = (34.0, 70.0)
    L = [
        (0, add(b, x=-8.0, lean=-6.0, head=-8.0)),
        (
            0.12,
            dict(
                x=-26.0,
                drop=34.0,
                lean=-16.0,
                spine=-12.0,
                head=-18.0,
                armN=(-50.0, -24.0),
                armF=(72.0, 104.0),
                swing=8.0,
                **six(n, **B((100.0, 150.0), (70.0, 130.0), (-100.0, -40.0), (-60.0, -10.0)))
            ),
        ),
        (
            0.30,
            dict(
                x=-10.0,
                drop=H * 0.42,
                lean=16.0,
                spine=12.0,
                head=-22.0,
                armN=(14.0, 24.0),
                armF=(30.0, 48.0),
                footN=(-84.0, 14.0, -46.0),
                footF=(84.0, 0.0, 0.0),
                **six(n, **B((60.0, 90.0), (46.0, 70.0), (-50.0, -10.0), (-30.0, 0.0)))
            ),
        ),
        (0.42, dict(x=-14.0, drop=H * 0.45, lean=8.0, spine=6.0, head=-14.0)),
        (
            0.62,
            dict(
                x=-96.0,
                drop=low,
                lean=-76.0,
                spine=-8.0,
                head=4.0,
                armN=(-96.0, -104.0),
                armF=(-150.0, -128.0),
                footN=(70.0, 4.0, 24.0),
                footF=(140.0, 14.0, 44.0),
                swing=40.0,
                **six(n, **B((150.0, 190.0), (120.0, 160.0), (-120.0, -100.0), (-90.0, -80.0)))
            ),
        ),
        (
            0.72,
            dict(
                x=-100.0,
                drop=low - 4.0,
                lean=-82.0,
                spine=-2.0,
                head=14.0,
                armN=(-104.0, -96.0),
                armF=(-158.0, -150.0),
                footN=(112.0, 6.0, 58.0),
                footF=(150.0, 10.0, 66.0),
                swing=70.0,
            ),
        ),
        (1.0, dict(drop=low, lean=-85.0, spine=0.0, head=8.0)),
    ]
    if 'wings' in b:
        L[2][1].update(wings=-20.0, wlag=-10.0)
        L[4][1].update(wings=-40.0)
        L[5][1].update(wings=-34.0)
    if 'mace' in b:
        L[2][1]['mace'] = 40.0
        L[4][1]['mace'] = 88.0
    im = bshot(
        n,
        T(bs(F, keys(L, t)), ph=t * 8, flap=0.0),
        kinds=('fist', 'fist', 'fist', 'fist', 'fist', 'fist') if STYLE[n].get('six') else ('fist', 'fist'),
    )
    return dissolve(im, (t - 0.7) / 0.3, F, rise=150) if t > 0.7 else im


_table = table


def table(n):
    st = STYLE[n]
    if not st.get('boss'):
        return _table(n)
    N = 20
    o = dict(Idle=(N, 12, True, lambda i: bidle(n, i, N)))
    if 'gait' in st:
        G, f = st['gait'][:2]
        o['Move'] = (G, f, True, lambda i: bwalk(n, i, G))
    if st.get('coil'):
        o['Move'] = (20, 16, True, lambda i: slither(n, i, 20))
    for m in ('Strike', 'Slam', 'Cast'):
        o[m] = (18, 20, False, lambda i, m=m: bmove(n, m, i))
    o['Rage'] = (10, 15, True, lambda i: brage(n, i, 10))
    o['Defeat'] = (26, 16, False, lambda i: bfall(n, i / 25))
    return o


_table2 = table


def table(n):
    if n in ('yali', 'mahayali', 'nakra', 'makara', 'ganda'):
        import beastmoves

        return beastmoves.table(n)
    return _table2(n)
