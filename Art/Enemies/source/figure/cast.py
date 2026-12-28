"""The other characters. Limb landmarks are found in the pictures; the bodies' are measured by eye, in the torso picture's own pixels."""

import json, os
from functools import lru_cache
import numpy as np
import cut
import joints
from puppet import Figure

GUARD = dict(
    name='g',
    G=0.274,
    R=3,
    torso=0.626,
    leg=0.80,
    arm=0.72,
    mace=0.80,
    sash=0.62,
    pics=['leg', 'arm', 'armB', 'mace'],
    cell=(560, 520),
    pivot=(270, 486),
    at=dict(hip=(330, 940), neck=(330, 430), near=(82, 560), far=(520, 565), sash=(400, 1002)),
    cap=58,
    buckle=(412, 922, 80, 108),
    tuck=(165, 560, 0, 0.24),
    neckband=28,
    neckx=250,
    mane=None,
    legAt=dict(hip=(95, 60), knee=(85, 392), ankle=(75, 705), sole=(75, 786), toe=(200, 786), heel=(28, 780)),
    legWide=(1.5, 1.38, 1.2, 1.12),
    kneesoft=70,
    anklesoft=28,
    hips={'N': -85, 'F': 85},
    hipIn=80,
    armAt=dict(arm=((58, 58), (55, 245), (62, 500)), armB=((58, 58), (58, 248), (270, 248))),
    armFat=1.42,
    sashTop=(100, 8),
    sashWide=1.1,
    grip=(142, 235),
    head=(142, 770),
)
YAK = dict(
    name='y',
    G=0.463,
    R=2,
    torso=0.616,
    leg=0.84,
    arm=0.735,
    sash=0.66,
    pics=['leg', 'arm', 'armB', 'claw'],
    arms=6,
    cell=(860, 800),
    pivot=(400, 748),
    at=dict(hip=(430, 960), neck=(470, 480), near=(224, 602), far=(630, 605), sash=(505, 1020)),
    cap=64,
    buckle=(512, 948, 95, 98),
    tuck=(300, 602, 0, 0.12),
    neckband=30,
    neckx=400,
    mane=dict(x=330, y=330, flames=((435, 70, 75), (338, 115, 45), (185, 265, 80), (565, 140, 60))),
    legAt=dict(hip=(95, 50), knee=(88, 392), ankle=(60, 655), sole=(60, 732), toe=(170, 745), heel=(15, 725)),
    legWide=(1.75, 1.55, 1.3, 1.12),
    kneesoft=70,
    anklesoft=28,
    hips={'N': -85, 'F': 85},
    hipIn=80,
    armAt=dict(arm=((66, 62), (60, 250), (68, 490)), armB=((62, 62), (62, 295), (240, 300)), claw=((56, 62), (56, 290), (240, 300))),
    armFat=1.42,
    sashTop=(112, 8),
    sashWide=1.25,
    back=(('BF', -20, -40), ('BF', -20, 10), ('B', 40, -45), ('B', 40, 20)),
)

HERE = os.path.dirname(os.path.abspath(__file__))
FULL = dict(
    imp=(139, 1182),
    cultist=(26, 1223),
    jala=(41, 1224),
    mahisha=(27, 1228),
    bhuta=(23, 1227),
    kutti=(39, 1223),
    nisha=(40, 1224),
    maricha=(22, 1233),
    rakta=(16, 1227),
    warden=(20, 1227),
    vetala=(100, 1235),
    brahma=(13, 1232),
)
C = dict(  # torso scale and top in the full drawing; near shoulder and its radius, far shoulder, neck, belt; arm scale
    imp=dict(px=110, t=(0.62, 196), near=(66, 505), r=68, far=(368, 505), neck=(265, 425), hip=(270, 765), arm=0.90, tall=1.12, neckx=210),
    cultist=dict(px=195, t=(0.58, 36), near=(90, 530), r=88, far=(480, 525), neck=(270, 410), hip=(330, 905), arm=0.70),
    jala=dict(px=118, t=(0.62, 68), near=(130, 380), r=55, far=(480, 420), neck=(390, 270), hip=(360, 740), arm=0.84, neckx=330),
    mahisha=dict(
        px=202,
        t=(0.62, 48),
        near=(92, 450),
        r=88,
        far=(530, 440),
        neck=(390, 330),
        hip=(370, 815),
        arm=0.72,
        sash=(420, 930),
        buckle=(425, 850, 85, 100),
    ),
    bhuta=dict(px=198, t=(0.82, 23), near=(172, 410), r=46, far=(425, 405), neck=(355, 310), hip=(350, 605), arm=0.86, neckx=250),
    kutti=dict(px=110, t=(0.78, 60), near=(112, 640), r=58, far=(380, 635), neck=(300, 550), hip=(300, 815), arm=0.97, neckx=260),
    nisha=dict(
        px=150,
        t=(0.62, 80),
        near=(82, 450),
        r=86,
        far=(455, 445),
        neck=(330, 330),
        hip=(365, 800),
        arm=0.74,
        wing=0.80,
        sash=(365, 905),
        buckle=(365, 830, 75, 100),
    ),
    maricha=dict(
        px=222,
        t=(0.64, 36),
        near=(80, 590),
        r=80,
        far=(440, 580),
        neck=(290, 470),
        hip=(340, 900),
        arm=0.72,
        sash=(345, 1005),
        buckle=(350, 940, 65, 85),
    ),
    rakta=dict(
        px=213,
        t=(0.58, 36),
        near=(112, 565),
        r=98,
        far=(555, 585),
        neck=(400, 440),
        hip=(400, 930),
        arm=0.70,
        sash=(450, 1045),
        buckle=(455, 950, 95, 105),
    ),
    warden=dict(
        px=333,
        t=(0.80, 24),
        near=(95, 440),
        r=78,
        far=(490, 450),
        neck=(330, 345),
        hip=(340, 715),
        arm=0.72,
        sash=(385, 700),
        sashTop=(215, 70),
        cap=0,
        neckx=200,
    ),
    vetala=dict(
        px=297,
        cell=(1180, 960),
        pivot=(600, 900),
        t=(0.90, 100),
        near=(165, 290),
        r=50,
        far=(425, 280),
        neck=(345, 185),
        hip=(345, 495),
        arm=0.86,
        cap=0,
        neckx=300,
        wing=1.15,
        spread=55,
    ),
    brahma=dict(px=396, t=(0.94, 16), near=(150, 435), r=68, far=(545, 440), neck=(430, 275), hip=(400, 640), arm=0.84, cap=0, neckx=330),
)
HU = 172.9


def config(n, G=None):
    c = C[n]
    y0, y1 = FULL[n]
    T, ty = c['t']
    G = G or c['px'] / 0.6 / (y1 - y0)
    have = lambda p: os.path.exists(f'{HERE}/parts/{n}_{p}.png')
    hx, hy = c['hip']
    L = joints.leg(joints.mask(n + '_leg'))
    L['knee'] = (L['knee'][0], joints.mask(n + '_leg').shape[0] * c.get('knee', 0.465))
    hipIn = c.get('hipIn', 75)
    leg = c.get('leg') or (y1 - ty - (hy + hipIn) * T) * c.get('tall', 1.06) / (L['sole'][1] - L['hip'][1])
    a, b = joints.arm(joints.mask(n + '_arm')), joints.bent(joints.mask(n + '_armB'))
    at = dict(arm=a[:3], armB=b[:3])
    if have('claw'):
        at['claw'] = joints.bent(joints.mask(n + '_claw'))[:3]
    fat = c.get('fat') or float(np.clip(2 * c['r'] * T * 1.06 / (2 * a[3] * c['arm']), 1.0, 1.45))
    H = y1 - y0
    s = H * G / 323
    f = dict(
        name=n,
        G=G,
        R=c.get('R', 3 if H * G < 260 else 2),
        torso=T,
        leg=leg,
        arm=c['arm'],
        sash=c.get('sashk', T) if 'sash' in c else None,
        mace=c.get('mace', T * 1.18),
        pics=['leg', 'arm', 'armB'] + [p for p in ('claw', 'mace', 'staff', 'blade', 'drum', 'wing') if have(p)],
        at=dict(hip=c['hip'], neck=c['neck'], near=c['near'], far=c['far'], sash=c.get('sash', (0, 0))),
        cap=c.get('cap', c['r'] * 0.72),
        buckle=c.get('buckle'),
        tuck=(c['near'][0] + c['r'], c['near'][1], 0, c.get('tuck', 0.12)),
        neckband=c.get('neckband', 28),
        neckx=c.get('neckx', 230),
        mane=c.get('mane'),
        legAt=L,
        legWide=c.get('legWide', (1.14, 1.14, 1.08, 1.04)),
        kneesoft=70,
        anklesoft=28,
        hips={'N': -c.get('spread', 72), 'F': c.get('spread', 72)},
        hipIn=hipIn,
        armAt=at,
        armFat=fat,
        sashTop=c.get('sashTop') or (joints.mask(n + '_sash').shape[1] / 2, 8) if have('sash') and 'sash' in c else (0, 0),
        sashWide=1.1,
        grip=c.get('grip', (0, 0)),
        head=c.get('head', (0, 0)),
        cell=c.get('cell', (round(640 * s), round(560 * s))),
        pivot=c.get('pivot', (round(330 * s), round(520 * s))),
    )
    for k in ('staff', 'blade', 'drum', 'wing'):
        if k in c:
            f[k] = c[k]
    return f


# whole drawings taken apart (cutf.py): everything in the drawing's own pixels
WH = json.load(open(f'{HERE}/parts/whole.json'))
D = dict(
    spirit=dict(px=207, below='tail', neck=(655, 235), hip=(650, 560), hair=(600, 0.0)),
    churel=dict(px=207, below='tail', neck=(675, 250), hip=(650, 560), hair=(560, 0.0)),
    naga=dict(
        px=247,
        below='coil',
        neck=(660, 315),
        hip=(665, 600),
        root=1010,
        tail=dict(root=(500, 1010), len=330, poly=[(200, 700), (420, 700), (440, 930), (612, 930), (612, 1010), (465, 1060), (200, 1060)]),
    ),
    nagini=dict(
        px=207,
        below='coil',
        neck=(665, 275),
        hip=(690, 590),
        root=1000,
        tail=dict(
            root=(400, 1040), len=330, poly=[(150, 700), (420, 700), (430, 925), (638, 925), (638, 1000), (400, 1010), (385, 1090), (150, 1120)]
        ),
    ),
    archivist=dict(px=306, below='tail', neck=(660, 210), hip=(665, 455), hair=(560, 0.0)),
    asura=dict(px=387, below='tail', neck=(650, 330), hip=(690, 600)),
    vritra=dict(
        px=423,
        below='coil',
        neck=(660, 370),
        hip=(700, 600),
        root=1010,
        tail=dict(root=(420, 1060), len=430, poly=[(60, 650), (400, 650), (400, 945), (592, 945), (592, 1010), (440, 1010), (380, 1100), (60, 1150)]),
    ),
    maya=dict(
        px=360,
        neck=(660, 310),
        hip=(670, 585),
        legN=[(585, 640), (480, 899), (407, 1109), (400, 1205), (330, 1205), (425, 1205)],
        legF=[(745, 640), (787, 899), (787, 1124), (780, 1195), (930, 1195), (750, 1195)],
    ),
    kaban=dict(
        px=360,
        cell=(1560, 1320),
        pivot=(800, 1220),
        neck=(650, 120),
        hip=(680, 520),
        legN=[(585, 590), (440, 850), (400, 1105), (390, 1205), (320, 1205), (430, 1205)],
        legF=[(745, 590), (815, 850), (805, 1115), (800, 1195), (950, 1195), (765, 1195)],
    ),
)


def whole(n, G=None):
    c = D[n]
    w = WH[n]
    H = w['bottom'] - w['top']
    G = G or c['px'] / 0.6 / H
    bx, by = w['body']
    o = lambda p: (p[0] - bx, p[1] - by)
    near, far = [p[:3] for p in cut.A[n]['near']][0], cut.A[n]['far'][0]
    s = H * G / 323
    r = near[2]
    up = lambda L: [L[0], L[2], ((L[4][0] + L[3][0] * 0.3) / 1.3, (L[4][1] + L[3][1] * 0.3) / 1.3)]
    f = dict(
        name=n,
        G=G,
        R=3 if H * G < 260 else 2,
        torso=1.0,
        arm=1.0,
        sash=None,
        mace=1.0,
        pics=['arm'] + (['leg'] if 'legN' in c else []),
        own=('armF', 'legF'),
        one=1,
        below=c.get('below'),
        bottom=w['bottom'] - by,
        at=dict(hip=o(c['hip']), neck=o(c['neck']), near=o(near), far=o(far), sash=(0, 0)),
        cap=r * 0.95,
        buckle=None,
        tuck=(0, 0, 0, 0.0),
        neckband=c.get('neckband', 34),
        neckx=c['neck'][0] - bx,
        mane=dict(x=c['hair'][0] - bx, y=-90, flames=[]) if 'hair' in c else None,
        hips={'N': -60, 'F': 60},
        hipIn=75,
        armAt=dict(arm=up(w['arm']), armF=up(w['armF'])),
        armFat=1.0,
        armW=c.get('armW'),
        cell=c.get('cell', (round(680 * s), round(600 * s))),
        pivot=c.get('pivot', (round(340 * s), round(555 * s))),
    )
    if 'root' in c:
        f['root'] = c['root'] - by
        t = c['tail']
        f['tail'] = dict(root=o(t['root']), len=t['len'], poly=[o(p) for p in t['poly']])
    if 'legN' in c:
        for k, g, l in (('legN', 'legAt', 'legN'), ('legF', 'legAtF', 'legF')):
            x0, y0 = w[k]
            f[g] = {a: (p[0] - x0, p[1] - y0) for a, p in zip(('hip', 'knee', 'ankle', 'sole', 'toe', 'heel'), c[l])}
        f.update(
            leg=1.0,
            legWide=(1.0, 1.0, 1.0, 1.0),
            kneesoft=90,
            anklesoft=30,
            hipIn=c['legN'][0][1] - c['hip'][1],
            hips={'N': c['legN'][0][0] - c['hip'][0], 'F': c['legF'][0][0] - c['hip'][0]},
        )
    return f


@lru_cache(None)
def fig(n, G=None):
    if n == 'bindu':
        g = Figure(config('rakta', 114 / 0.6 / (FULL['rakta'][1] - FULL['rakta'][0])))
        g.u = g.hipUp / HU
        return g
    if n in D:
        g = Figure(whole(n, G))
        g.u = g.hipUp / HU
        return g
    g = Figure(
        config(n, G)
        if n not in ('guard', 'yaksha')
        else {**YAK, 'cell': (980, 860), 'pivot': (500, 808)} if n == 'yaksha' else {**GUARD, 'cell': (640, 560), 'pivot': (330, 520)}
    )
    g.u = g.hipUp / HU
    return g
