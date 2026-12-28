"""Cuts whole figures into body, arms and legs: the limb is everything near a line down its middle, (x,y,half width) in the drawing's own pixels."""

import os, sys, json, numpy as np, cv2
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
A = dict(
    spirit=dict(
        near=[(545, 312, 48), (522, 379, 42), (484, 485, 38), (416, 607, 48), (393, 716, 64), (382, 803, 55)],
        far=[(758, 310, 34), (775, 386, 34), (815, 491, 38), (885, 607, 48), (920, 702, 62), (944, 800, 50)],
    ),
    churel=dict(
        near=[(579, 316, 50), (531, 379, 52), (484, 470, 42), (418, 569, 52), (400, 674, 78), (393, 790, 78)],
        far=[(780, 350, 30), (793, 428, 36), (822, 513, 38), (868, 597, 48), (899, 688, 66), (906, 790, 60)],
    ),
    naga=dict(
        near=[(492, 386, 60), (470, 456, 64), (433, 541, 58), (404, 639, 58), (410, 709, 64), (407, 755, 64)],
        far=[(770, 386, 42), (798, 463, 42), (829, 541, 52), (864, 646, 55), (881, 716, 56), (882, 760, 54)],
    ),
    nagini=dict(
        near=[(551, 348, 45), (527, 433, 46), (492, 527, 36), (440, 646, 46), (435, 723, 58), (433, 762, 54)],
        far=[(765, 351, 34), (789, 438, 35), (822, 527, 40), (860, 646, 48), (885, 723, 54), (885, 762, 52)],
    ),
    archivist=dict(
        near=[(569, 288, 40), (541, 354, 36), (506, 463, 29), (442, 583, 38), (428, 674, 50), (428, 750, 46)],
        far=[(756, 323, 32), (761, 407, 30), (794, 485, 32), (843, 587, 40), (864, 674, 50), (874, 750, 48)],
    ),
    asura=dict(
        near=[(499, 386, 62), (463, 442, 78), (407, 541, 68), (354, 649, 66), (354, 737, 72), (354, 792, 70)],
        far=[(794, 400, 44), (822, 456, 48), (864, 548, 58), (906, 653, 62), (927, 744, 66), (927, 792, 64)],
    ),
    vritra=dict(
        near=[(541, 414, 60), (492, 470, 72), (442, 548, 62), (404, 660, 64), (407, 751, 70), (407, 790, 68)],
        far=[(779, 421, 40), (810, 494, 42), (843, 569, 52), (882, 674, 58), (899, 758, 60), (902, 798, 56)],
    ),
    maya=dict(
        near=[(499, 386, 60), (470, 442, 64), (421, 527, 58), (372, 639, 58), (372, 730, 64), (368, 775, 60)],
        far=[(758, 393, 40), (784, 466, 40), (822, 541, 50), (857, 646, 55), (885, 730, 60), (888, 775, 58)],
        legN=[
            (530, 600),
            (640, 620),
            (618, 870),
            (597, 969),
            (520, 1032),
            (463, 1110),
            (450, 1225),
            (300, 1225),
            (300, 1160),
            (350, 1070),
            (360, 830),
            (435, 700),
        ],
        legF=[
            (700, 610),
            (800, 620),
            (880, 880),
            (852, 1025),
            (830, 1120),
            (960, 1190),
            (960, 1230),
            (735, 1220),
            (735, 1090),
            (728, 1010),
            (724, 840),
        ],
    ),
    kaban=dict(
        near=[(470, 190, 72), (428, 260, 88), (351, 407, 78), (288, 639, 76), (295, 772, 95), (295, 840, 88)],
        far=[(808, 211, 46), (831, 302, 48), (878, 435, 64), (962, 653, 78), (983, 772, 84), (983, 845, 76)],
        legN=[
            (500, 500),
            (640, 530),
            (618, 870),
            (534, 945),
            (463, 1080),
            (457, 1232),
            (290, 1232),
            (290, 1150),
            (345, 1040),
            (365, 840),
            (400, 700),
        ],
        legF=[
            (730, 520),
            (800, 530),
            (900, 890),
            (882, 985),
            (852, 1110),
            (1000, 1190),
            (1000, 1240),
            (740, 1225),
            (740, 1080),
            (745, 985),
            (738, 840),
        ],
    ),
)
LOOSE = dict(spirit=6, archivist=6)
WIDE = dict(naga=20, nagini=20, asura=26, vritra=24, maya=24, kaban=34, churel=4, spirit=6, archivist=6)
EDGE = dict(
    naga=[(400, 777), (470, 770), (530, 754), (640, 770)],
    nagini=[(330, 760), (400, 776), (463, 775), (505, 774), (600, 784)],
    asura=[(400, 800), (463, 794), (491, 777), (548, 767), (620, 775)],
    vritra=[(420, 782), (463, 780), (520, 773), (562, 780), (640, 790)],
    maya=[(400, 760), (463, 755), (512, 745), (562, 745), (620, 760)],
    kaban=[(230, 806), (302, 808), (400, 794), (449, 793), (491, 781), (560, 790)],
)


def alpha(n):
    a = np.asarray(Image.open(f'{HERE}/drawings/{n}.png').convert('RGB')).astype(np.int16)
    h, w = a.shape[:2]
    bg = np.median(np.r_[a[:8].reshape(-1, 3), a[-8:].reshape(-1, 3)], 0)
    d = np.abs(a - bg).max(-1)
    m = (d < 26).astype(np.uint8)
    c, l, s, _ = cv2.connectedComponentsWithStats(m, connectivity=4)
    ok = np.zeros(c, bool)
    e = np.unique(np.r_[l[0], l[-1], l[:, 0], l[:, -1]])
    ok[e] = 1
    grey = a.max(-1) - a.min(-1)
    big = []
    for i in range(1, c):  # gaps in the hair and between flames; a pale thing of the character's own is never this grey, but for Vritra's skin
        at = l == i if s[i, 4] > 9 else None
        if at is not None and d[at].mean() < (LOOSE.get(n, 9) if s[i, 4] > 260 else 14) and (s[i, 4] > 260 or grey[at].mean() < 6 and n != 'vritra'):
            big.append(i)
    ok[big] = 1
    ok[0] = 0
    fg = ~(ok[l])
    fg = cv2.erode(fg.astype(np.uint8), np.ones((3, 3), np.uint8))
    c, l, s, _ = cv2.connectedComponentsWithStats(fg, connectivity=8)
    fg = fg & (s[l, 4] > 25) & (l > 0)
    return a.astype(np.uint8), fg.astype(bool)


def capsule(P, shape, start=0.0):
    y, x = np.mgrid[: shape[0], : shape[1]].astype(np.float32)
    m = np.zeros(shape, bool)
    for (a, b, r), (c, d, s) in zip(P, P[1:]):
        L = (c - a) ** 2 + (d - b) ** 2
        t = np.clip(((x - a) * (c - a) + (y - b) * (d - b)) / L, 0, 1)
        m |= np.hypot(x - a - t * (c - a), y - b - t * (d - b)) < r + (s - r) * t
    return m


def save(n, k, a, m, ang=0.0, c=(0, 0), pts=()):
    if k != 'torso':
        _, l, q, _ = cv2.connectedComponentsWithStats(m.astype(np.uint8), connectivity=8)
        m = l == 1 + np.argmax(q[1:, 4])
    im = np.dstack([a * m[..., None], m * 255]).astype(np.uint8)
    if ang:
        M = cv2.getRotationMatrix2D(c, ang, 1.0)
        M[:, 2] += 300
        pre = cv2.warpAffine(im.astype(np.float32), M, (1900, 1900), flags=cv2.INTER_LINEAR)
        al = pre[..., 3:]
        im = np.dstack([np.where(al > 0, pre[..., :3] / np.maximum(al / 255, 1e-3), 0).clip(0, 255), (al[..., 0] > 127) * 255]).astype(np.uint8)
        pts = [tuple(M @ np.array([x, y, 1.0])) for x, y in pts]
    y, x = np.where(im[..., 3] > 0)
    x0, y0 = x.min(), y.min()
    Image.fromarray(im[y0 : y.max() + 1, x0 : x.max() + 1]).save(f'{HERE}/parts/{n}_{k}.png')
    return [(float(p - x0), float(q - y0)) for p, q in pts]


if __name__ == '__main__':
    try:
        G = json.load(open(f'{HERE}/parts/whole.json'))
    except Exception:
        G = {}
    for n in sys.argv[1:] or A:
        g = A[n]
        a, fg = alpha(n)
        body = fg.copy()
        o = {}
        for side, k in (('near', 'arm'), ('far', 'armF')):
            P = g[side]
            P = P if side == 'near' else [(x - WIDE[n] * w, y, r + WIDE[n] * w) for (x, y, r), w in zip(P, (0, 0.75, 1.0, 0.35, 0, 0))]
            m = capsule(P, fg.shape) & fg
            s = P[0]
            y, x = np.mgrid[: fg.shape[0], : fg.shape[1]]
            if side == 'far' and n in EDGE:
                ey, ex = zip(*EDGE[n])
                m &= (x > np.interp(y, ey, ex)) | (np.hypot(x - s[0], y - s[1]) < s[2] * 0.9)
            q = 0.80 if side == 'near' else 0.9
            body &= ~(m & (np.hypot(x - s[0] - s[2] * 0.12 * (side == 'near'), y - s[1] + s[2] * 0.15) > s[2] * q))
            e = P[4]
            ang = np.degrees(np.arctan2(e[0] - s[0], e[1] - s[1]))
            o[k] = save(n, k, a, m, -ang, s[:2], [p[:2] for p in P])
        for k in ('legN', 'legF'):
            if k in g:
                q = np.zeros(fg.shape, np.uint8)
                cv2.fillPoly(q, [np.array(g[k])], 1)
                m = (q > 0) & fg
                y = np.mgrid[: fg.shape[0], :1][0]
                keep = g[k][0][1] + 45
                body &= ~(m & (y > keep))
                x0 = np.where(m)[1].min()
                y0 = np.where(m)[0].min()
                o[k] = (int(x0), int(y0))
                save(n, 'leg' if k == 'legN' else 'legF', a, m)
        c, l, s, _ = cv2.connectedComponentsWithStats(body.astype(np.uint8), connectivity=8)
        y, x = np.where(body)
        if 'legN' in g:
            body &= s[l, 4] > 3000
        o['body'] = (int(np.where(body)[1].min()), int(np.where(body)[0].min()))
        save(n, 'torso', a, body)
        o['bottom'] = int(np.where(fg)[0].max())
        o['top'] = int(np.where(fg)[0].min())
        G[n] = o
    json.dump(G, open(f'{HERE}/parts/whole.json', 'w'))
