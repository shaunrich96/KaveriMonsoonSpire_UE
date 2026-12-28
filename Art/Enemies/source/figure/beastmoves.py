"""How the beasts and the two-headed bird move. Same names, lengths and hit frames as the others in moves.py."""

import math, numpy as np
from puppet import keys, ss
import beast as BB

pi2 = 2 * math.pi
PHASE = dict(HN=0.0, FN=0.25, HF=0.5, FF=0.75)
DUTY = 0.64
KIND = dict(
    yali=dict(walk=(20, 22), stride=0.62, lift=0.17),
    mahayali=dict(boss=1, walk=(24, 20), stride=0.56, lift=0.15),
    nakra=dict(boss=1, walk=(22, 20), stride=0.95, lift=0.22, low=1),
    makara=dict(boss=1, walk=(22, 20), stride=0.55, lift=0.16, drag=1),
    ganda=dict(fly=1),
)


def leglen(b):
    return (b.g['floor'] - b.legs['FN']['P'][0].imag) * b.G


def fin(b, p):
    return b.draw(
        {k: (v if k[:4] == 'foot' else float(np.atleast_1d(v)[0]) if not isinstance(v, (int, float)) else v) for k, v in p.items()}
    ).finish()


def stand(b):
    o = dict(
        x=0.0, y=0.0, pitch=0.0, head=0.0, tail=0.0, jaw=0.0, trunk=0.0, fan=0.0, breath=0.0, headwave=0.0, tailwave=3.0, fanwave=3.0, trunkwave=4.0
    )
    o.update({'foot' + k: (0.0, 0.0, 0.0) for k in b.legs})
    return o


def walkfeet(n, t):
    b = BB.beast(n)
    K = KIND[n]
    S = K['stride'] * leglen(b)
    o = {}
    for k in b.legs:
        q = (t + PHASE[k] * (1 if not K.get('drag') else 2)) % 1
        if q < DUTY:
            o['foot' + k] = (S * (0.5 - q / DUTY), 0.0, 0.0)
        else:
            r = (q - DUTY) / (1 - DUTY)
            e = float(ss(r))
            o['foot' + k] = (
                S * (-0.5 + e),
                K['lift'] * leglen(b) * math.sin(math.pi * r) ** 1.1,
                -26 * math.sin(math.pi * r) * (1 - r) - 6 * math.sin(math.pi * r) * r,
            )
    return o


def speed(n):
    b = BB.beast(n)
    return KIND[n]['stride'] * leglen(b) / DUTY * 0.6  # units a cycle


def flap(a):
    return dict(wing=-34.0 + 46 * math.cos(a), lag=-20 * math.sin(a), far=8 + 4 * math.sin(a), fold=1 - 0.18 * max(0, -math.sin(a)))


def idle(n, i, N):
    b = BB.beast(n)
    a = pi2 * i / N
    q = 0.5 - 0.5 * math.cos(a)
    if KIND[n].get('fly'):
        L = b.g['px'] / 195
        return fin(
            b,
            dict(
                flap(2 * a),
                y=-9 * math.sin(2 * a + 0.9) * L,
                pitch=2 * math.sin(2 * a),
                headL=4 * math.sin(a),
                headR=4 * math.sin(a + 1.4),
                tail=5 * math.sin(2 * a - 1.0),
                legN=6 * math.sin(2 * a),
                legF=6 * math.sin(2 * a + 0.8),
                ph=a,
            ),
        )
    k = leglen(b) / 140
    p = stand(b)
    p.update(
        breath=q * 1.1,
        y=2.2 * q * k,
        head=1.6 * math.sin(a - 0.6),
        jaw=3 * q if n == 'nakra' else 1.5 * q,
        ph=a,
        tailwave=5.0 if n != 'nakra' else 3.0,
        tail=2 * math.sin(a),
        fan=5 * math.sin(a + 1),
        trunk=5 * math.sin(a - 0.8),
    )
    return fin(b, p)


def walk(n, i, N):
    b = BB.beast(n)
    t = i / N
    a = pi2 * t
    k = leglen(b) / 140
    p = stand(b)
    p.update(walkfeet(n, t))
    m = 1 if not KIND[n].get('low') else 0.5
    p.update(
        y=(2.5 + 3.0 * math.cos(2 * a + 0.6)) * k * m,
        pitch=1.6 * math.sin(2 * a + 0.4) * m,
        head=(-2.5 * math.sin(2 * a - 0.4) + 1.0) * m,
        ph=a,
        tailwave=7.0 if n != 'nakra' else 5.0,
        fan=6 * math.sin(a),
        trunk=6 * math.sin(2 * a - 1),
        jaw=2.0,
    )
    return fin(b, p)


def K(b, L, t, ph):
    p = keys(L, t)
    p['ph'] = ph
    return p


def paw(k, x=0.0, h=0.0, t=0.0):
    return (x * k, h * k, t)


def bite(n, t, N, hitf):
    """Draws back on its haunches, springs forward and snaps."""
    b = BB.beast(n)
    k = leglen(b) / 140
    s = stand(b)
    m = hitf / 7.0
    low = 0.55 if KIND[n].get('low') else 1.0
    fwd = 1 if not KIND[n].get('drag') else 0.7
    back = -44 * fwd
    go = 62 * fwd
    X = lambda d, h=0.0, tl=0.0: paw(k, d, h, tl)
    L = [
        (0, s),
        (3 * m, dict(x=back * 0.8 * k, y=15 * k * low, pitch=-5.0 * low, head=-9.0 * low, jaw=2.0, tail=8.0, breath=1.0, trunk=-12.0)),
        (5.2 * m, dict(x=back * k, y=20 * k * low, pitch=-9.0 * low, head=-15.0 * low, jaw=5.0, tail=12.0, trunk=-18.0, footFN=X(-6, 7, -10.0))),
        (
            6.4 * m,
            dict(
                x=go * 0.55 * k,
                y=4 * k,
                pitch=-7.0 * low,
                head=-4.0,
                jaw=13.0,
                tail=-4.0,
                trunk=10.0,
                footFN=X(66, 22, -14.0),
                footFF=X(48, 12, -10.0),
                footHN=X(-10, 0, 0.0),
                footHF=X(-12, 0, 0.0),
            ),
        ),
        (
            7 * m,
            dict(
                x=go * k,
                y=9 * k,
                pitch=3.0 * low,
                head=9.0 * low,
                jaw=-1.0,
                tail=-10.0,
                breath=0.0,
                trunk=18.0,
                footFN=X(86, 0, 0.0),
                footFF=X(64, 0, 0.0),
                footHN=X(2, 3, -14.0),
                footHF=X(-2, 4, -14.0),
            ),
        ),
        (hitf + (N - hitf) * 0.30, dict(x=(go + 4) * k, y=12 * k, pitch=4.0 * low, head=11.0 * low, jaw=0.0, tail=-6.0, trunk=10.0)),
        (
            hitf + (N - hitf) * 0.66,
            dict(x=26 * k, y=6 * k, pitch=1.0, head=3.0, footFN=X(40, 9, -8.0), footFF=X(56, 0, 0.0), footHN=X(10, 0, 0.0), footHF=X(0, 0, 0.0)),
        ),
        (N, s),
    ]
    return fin(b, K(b, L, t, t * 0.5))


def stomp(n, t):
    """Rears up on the hind legs and comes down with both front paws at frame 12."""
    b = BB.beast(n)
    k = leglen(b) / 140
    s = stand(b)
    q = KIND[n]
    up = -30.0 if not q.get('low') else -19.0
    up = up if not q.get('drag') else -20.0
    r = 1.0 if not q.get('drag') else 0.0
    lift = lambda d, h, t: paw(k, d, h, t)
    H = {'n': 64, 'l': 44}['l' if q.get('low') else 'n']
    H = H * (1.5 if q.get('low') else 1.6)
    L = [
        (0, s),
        (4, dict(x=-14 * k, y=16 * k, pitch=4.0, head=8.0, tail=-8.0, trunk=8.0)),
        (
            8.4,
            dict(
                x=-26 * k,
                y=10 * k * r,
                pitch=up,
                head=-10.0,
                jaw=10.0,
                tail=16.0,
                trunk=-20.0,
                fan=14.0,
                breath=1.4,
                footFN=lift(4, H, -34.0),
                footFF=lift(26, H * 0.88, -28.0),
            ),
        ),
        (10, dict(x=-24 * k, y=8 * k * r, pitch=up * 1.08, head=-14.0, jaw=12.0, footFN=lift(10, H * 1.1, -38.0), footFF=lift(34, H, -32.0))),
        (
            12,
            dict(
                x=22 * k,
                y=20 * k,
                pitch=6.0,
                head=15.0,
                jaw=4.0,
                tail=-14.0,
                fan=-14.0,
                trunk=16.0,
                breath=0.0,
                footFN=lift(30, 0, 0.0),
                footFF=lift(34, 0, 0.0),
            ),
        ),
        (13.6, dict(x=22 * k, y=25 * k, pitch=7.0, head=17.0, jaw=2.0)),
        (18, s),
    ]
    return fin(b, K(b, L, t, t * 0.5))


def roar(n, t):
    """Lowers its head to breathe in, then throws it up and calls: the shot leaves at frame 12."""
    b = BB.beast(n)
    k = leglen(b) / 140
    s = stand(b)
    low = KIND[n].get('low')
    L = [
        (0, s),
        (5, dict(x=-20 * k, y=20 * k * (0.6 if low else 1), pitch=3.0, head=13.0, jaw=0.0, tail=12.0, breath=2.2, trunk=14.0, fan=10.0)),
        (9.5, dict(x=-26 * k, y=24 * k * (0.6 if low else 1), pitch=4.0, head=17.0, jaw=0.0, tail=17.0, breath=3.4, trunk=20.0, fan=16.0)),
        (
            12,
            dict(
                x=20 * k,
                y=0.0,
                pitch=-5.0,
                head=-13.0 if not low else -8.0,
                jaw=15.0 if low else 12.0,
                tail=-14.0,
                breath=-0.5,
                trunk=-22.0,
                fan=-16.0,
                footFN=paw(k, 26, 0, 0.0),
            ),
        ),
        (14.8, dict(x=18 * k, y=2 * k, pitch=-5.0, head=-14.0 if not low else -9.0, jaw=16.0 if low else 13.0, tail=-10.0)),
        (18, s),
    ]
    return fin(b, K(b, L, t, t * 0.6))


def rage(n, i, N):
    b = BB.beast(n)
    a = pi2 * i / N
    k = leglen(b) / 140
    p = stand(b)
    low = KIND[n].get('low')
    p.update(
        x=3 * math.sin(2 * a) * k,
        y=(8 + 2 * math.sin(a)) * k * (0.6 if low else 1),
        pitch=-5 + 1.2 * math.sin(a),
        head=(-14 if not low else -8) + 3 * math.sin(2 * a),
        jaw=12 + 3 * math.sin(2 * a + 1),
        tail=10 * math.sin(a),
        tailwave=9.0,
        fan=10 * math.sin(2 * a),
        trunk=-18 + 7 * math.sin(2 * a - 0.6),
        breath=1.5 + math.sin(a),
        ph=a,
        footFN=paw(k, 14, 0, 0.0),
        footFF=paw(k, 8, 0, 0.0),
        footHN=paw(k, -10, 0, 0.0),
    )
    return fin(b, p)


def hit(n, t):
    b = BB.beast(n)
    if n == 'ganda':
        k = b.g['px'] / 195
        f = flap(0.6)
        s = dict(f, x=0.0, y=0.0, pitch=0.0, headL=0.0, headR=0.0, tail=0.0, legN=0.0, legF=0.0)
        return fin(
            b,
            K(
                b,
                [
                    (0, dict(s, x=-5 * k, pitch=-6.0)),
                    (1.2, dict(x=-24 * k, y=-6 * k, pitch=-17.0, headL=14.0, headR=-16.0, tail=12.0, legN=-22.0, legF=-16.0, wing=22.0)),
                    (2.6, dict(x=-20 * k, pitch=-9.0, headL=8.0, headR=-6.0, wing=-20.0)),
                    (5, s),
                ],
                t,
                t,
            ),
        )
    k = leglen(b) / 140
    s = stand(b)
    return fin(
        b,
        K(
            b,
            [
                (0, dict(s, x=-4 * k, pitch=-3.0, head=-6.0)),
                (1.2, dict(x=-22 * k, y=14 * k, pitch=-6.0, head=-15.0, jaw=6.0, tail=14.0, footFN=paw(k, -8, 12, -14.0))),
                (2.6, dict(x=-18 * k, y=12 * k, pitch=-2.0, head=5.0)),
                (5, s),
            ],
            t,
            t,
        ),
    )


def swoop(t):
    b = BB.beast('ganda')
    k = b.g['px'] / 195
    s = dict(
        flap(0),
        x=0.0,
        y=-9 * math.sin(0.9) * k,
        pitch=0.0,
        headL=0.0,
        headR=4 * math.sin(1.4),
        tail=5 * math.sin(-1.0),
        legN=0.0,
        legF=6 * math.sin(0.8),
    )
    return fin(
        b,
        K(
            b,
            [
                (0, s),
                (3, dict(x=-14 * k, y=-20 * k, pitch=-14.0, wing=26.0, headL=9.0, headR=-9.0, tail=12.0, legN=14.0, legF=12.0)),
                (5.3, dict(x=-20 * k, y=-26 * k, pitch=-19.0, wing=32.0, lag=-10.0, headL=13.0, headR=-13.0, legN=24.0, legF=20.0)),
                (7, dict(x=24 * k, y=10 * k, pitch=15.0, wing=-62.0, lag=22.0, headL=-9.0, headR=12.0, tail=-14.0, legN=-38.0, legF=-34.0)),
                (9.2, dict(x=30 * k, y=12 * k, pitch=13.0, wing=-70.0, lag=6.0, headR=9.0, headL=-5.0, legN=-34.0, legF=-30.0)),
                (11.6, dict(x=10 * k, y=-4 * k, pitch=2.0, wing=-10.0, lag=-16.0, headL=0.0, headR=0.0)),
                (14, s),
            ],
            t,
            t * 0.5,
        ),
    )


def fall(n, t, big):
    from moves import dissolve

    b = BB.beast(n)
    if n == 'ganda':
        k = b.g['px'] / 195
        s = dict(flap(0), x=0.0, y=0.0, pitch=0.0, headL=0.0, headR=0.0, tail=0.0, legN=0.0, legF=0.0)
        p = K(
            b,
            [
                (0, s),
                (0.18, dict(x=-20 * k, y=-10 * k, pitch=-20.0, wing=26.0, headL=16.0, headR=-16.0, legN=-24.0, legF=-18.0)),
                (0.5, dict(x=-16 * k, y=24 * k, pitch=16.0, wing=8.0, lag=-26.0, headL=-18.0, headR=16.0, tail=22.0, legN=26.0, legF=22.0)),
                (1.0, dict(x=-10 * k, y=74 * k, pitch=34.0, wing=18.0, lag=-34.0, headL=-28.0, headR=22.0, tail=30.0, legN=34.0, legF=28.0)),
            ],
            t,
            t * 3,
        )
        im = fin(b, p)
        c = 0.42
    else:
        k = leglen(b) / 140
        low = KIND[n].get('low')
        f = (b.g['floor'] - b.g['hips'][1]) * b.G
        dn = f * (0.40 if not low else 0.26)
        s = stand(b)
        F = lambda x, t: paw(k, x, 0, t)
        if KIND[n].get('drag'):
            dn = f * 0.02
        L = [
            (0, s),
            (0.13, dict(x=-22 * k, y=10 * k, pitch=-8.0, head=-17.0, jaw=12.0, tail=14.0, trunk=-20.0, footFN=paw(k, -6, 14, -16.0))),
            (
                0.32,
                dict(
                    x=-10 * k,
                    y=dn * 0.35,
                    pitch=9.0 if not KIND[n].get('drag') else 7.0,
                    head=10.0,
                    jaw=6.0,
                    tail=0.0,
                    footFN=F(34, 0.0),
                    footFF=F(26, 0.0),
                    footHN=F(-14, 0.0),
                    footHF=F(-10, 0.0),
                ),
            ),
            (
                0.5,
                dict(
                    x=-4 * k,
                    y=dn,
                    pitch=5.0 if not KIND[n].get('drag') else 13.0,
                    head=17.0,
                    jaw=2.0,
                    tail=-12.0,
                    trunk=16.0,
                    fan=-20.0,
                    footFN=F(74, 0.0),
                    footFF=F(60, 0.0),
                    footHN=F(-44, 0.0),
                    footHF=F(-36, 0.0),
                ),
            ),
            (0.6, dict(y=dn * 0.97, pitch=4.0 if not KIND[n].get('drag') else 12.0, head=14.0)),
            (
                1.0,
                dict(
                    y=dn * 1.02,
                    pitch=5.0 if not KIND[n].get('drag') else 13.5,
                    head=20.0,
                    tail=-18.0,
                    fan=-28.0,
                    tailwave=0.0,
                    fanwave=0.0,
                    trunkwave=0.0,
                ),
            ),
        ]
        im = fin(b, K(b, L, t, t * 3))
        c = 0.64
    return dissolve(im, (t - c) / (1 - c), None, rise=150 if big else 70) if t > c else im


def table(n):
    q = KIND[n]
    o = {}
    if q.get('boss'):
        o['Idle'] = (20, 12, True, lambda i: idle(n, i, 20))
        N, f = q['walk']
        o['Move'] = (N, f, True, lambda i: walk(n, i, N))
        o['Strike'] = (18, 20, False, lambda i: bite(n, i, 18, 12))
        o['Slam'] = (18, 20, False, lambda i: stomp(n, i))
        o['Cast'] = (18, 20, False, lambda i: roar(n, i))
        o['Rage'] = (10, 15, True, lambda i: rage(n, i, 10))
        o['Defeat'] = (26, 16, False, lambda i: fall(n, i / 25, 1))
    else:
        o['Idle'] = (20, 16, True, lambda i: idle(n, i, 20)) if q.get('fly') else (16, 11, True, lambda i: idle(n, i, 16))
        if 'walk' in q:
            N, f = q['walk']
            o['Move'] = (N, f, True, lambda i: walk(n, i, N))
        o['Attack'] = (14, 20, False, lambda i: bite(n, i, 14, 7) if n != 'ganda' else swoop(i))
        o['Hit'] = (5, 16, False, lambda i: hit(n, i))
        o['Defeat'] = (18, 18, False, lambda i: fall(n, i / 17, 0))
    return o
