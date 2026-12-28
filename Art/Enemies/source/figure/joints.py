"""Finds the joints in the pictures of a leg, a straight arm and a bent arm."""

import os
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))


def mask(n):
    return np.asarray(Image.open(f'{HERE}/parts/{n}.png'))[..., 3] > 127


def row(m, y):
    x = np.where(m[int(min(max(y, 0), m.shape[0] - 1))])[0]
    return (x[0], x[-1]) if len(x) else (0, 0)


def arm(m):
    h, w = m.shape
    W = max(row(m, y)[1] - row(m, y)[0] for y in range(5, int(h * 0.25)))
    r = W / 2
    a, b = row(m, r)
    s = ((a + b) / 2, r)
    e = 0.485 * h
    a, b = row(m, e)
    H = h - 0.42 * W
    c, d = row(m, H)
    return s, ((a + b) / 2, e), ((c + d) / 2, H), r


def bent(m):
    h, w = m.shape
    W = max(row(m, y)[1] - row(m, y)[0] for y in range(5, int(h * 0.3)))
    r = W / 2
    a, b = row(m, r)
    s = ((a + b) / 2, r)
    c = np.where(m[:, int(w * 0.6)])[0]
    mid = (c[0] + c[-1]) / 2
    hx = w - 0.42 * W
    c = np.where(m[:, int(hx)])[0]
    return s, (s[0], mid), (hx, (c[0] + c[-1]) / 2), r


def leg(m):
    h, w = m.shape
    ys = range(int(h * 0.72), int(h * 0.92))
    wd = [row(m, y)[1] - row(m, y)[0] for y in ys]
    ya = ys[int(np.argmin(wd))]
    ya = min(ya, h * 0.90)
    a, b = row(m, ya)
    an = ((a + b) / 2, ya + h * 0.0)
    c = np.where(m[int(h * 0.95) :].any(0))[0]
    kn = h * 0.50
    k0, k1 = row(m, kn)
    return dict(
        hip=(np.mean(row(m, h * 0.08)), h * 0.075),
        knee=((k0 + k1) / 2, kn),
        ankle=an,
        sole=(an[0], h - 3),
        toe=(c[-1] - 8, h - 6),
        heel=(c[0] + 6, h - 6),
    )
