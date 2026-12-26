"""The light effects of the Veena Blade and the Thunder Bow, in tones chosen from them"""
import numpy as np
import scipy.ndimage as ni
from scipy.cluster.vq import kmeans2
from skimage.color import rgb2lab

from common import CELL, cells, lum


def palette(frames, n, seed=2):
    px = []
    for f in frames:
        m, c = f[..., 3] > 127, f[..., :3].astype(float)
        px.append((ni.uniform_filter(c * m[..., None], (5, 5, 1)) / (ni.uniform_filter(m * 1., 5)[..., None] + 1e-6))[m][::7])
    px = np.concatenate(px)
    lab = rgb2lab(px / 255.)
    p = .3 + np.hypot(lab[:, 1], lab[:, 2]) / 40
    i = np.random.default_rng(seed).choice(len(px), 40000, p=p / p.sum())
    seen = lab[i] * [1, 1.2, 1.2]
    middle, _ = kmeans2(seen, n, minit='++', seed=seed, iter=30)
    _, label = kmeans2(seen, middle, minit='matrix', iter=1)
    found = np.array([px[i][label == j].mean(0) for j in range(n) if (label == j).any()])
    g = found.mean(-1, keepdims=True)
    return ((found - g) * 1.18 + (found - 128) * .12 + g).clip(8, 252), found


def draw(f, tones, W, H, ox, oy, cover=.34):
    shown, found = tones
    near = lambda c: ((rgb2lab(c / 255.)[..., None, :] - rgb2lab(found / 255.)) ** 2).sum(-1)
    m, c = (f[..., 3] > 127) * 1., f[..., :3].astype(float)
    s = ni.uniform_filter(c * m[..., None], (3, 3, 1)) / (ni.uniform_filter(m, 3)[..., None] + 1e-6)
    s += .5 * (s - ni.gaussian_filter(s, (4, 4, 0)))
    w = cells(np.eye(len(found))[near(s.clip(0, 255)).argmin(-1)] * m[..., None], ox, oy, W, H, CELL)
    full = w.sum(-1)
    L, lab = lum(found), rgb2lab(found / 255.)
    vivid = np.hypot(lab[:, 1], lab[:, 2])
    count = np.where(L < 45, .55, 1) * (1 + np.clip(vivid - 35, 0, 40) / 80) * (1 + np.clip(L - 190, 0, 60) / 120)
    mean = cells(s * m[..., None], ox, oy, W, H, CELL) / (full[..., None] + 1e-6)
    tone = (w * count + .35 * np.exp(-near(mean.clip(0, 255)) / 220)).argmax(-1)
    on = full > cover
    for _ in range(2):      # no lonely pixels, unless they shine
        P = np.pad(np.where(on, tone, -1), 1, constant_values=-1)
        beside = np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]], -1)
        alone = on & ~(beside == tone[..., None]).any(-1) & (vivid[tone] < 45) & (L[tone] < 200)
        for y, x in zip(*np.where(alone)):
            v, n = np.unique(beside[y, x][beside[y, x] >= 0], return_counts=True)
            if len(v):
                tone[y, x] = v[np.argmin(((found[v] - found[tone[y, x]]) ** 2).sum(-1) - n * 400)]
    o = np.zeros((H, W, 4))
    o[on, :3], o[on, 3] = shown[tone][on], 255
    return o
