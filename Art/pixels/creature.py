"""Enemies, bosses and shots: flat tones from a palette of their own, dark parts and outline in the levels' violet"""
import numpy as np
import scipy.ndimage as ni
from scipy.cluster.vq import kmeans2
from skimage.color import rgb2lab

from common import LINE, lum


def weights(n, S, o, size):
    """How much of each source pixel is in each of n cells of S pixels."""
    q = 16
    m = np.zeros((n, size), np.float32)
    i = np.floor((np.arange(n * q) + .5) / q * S + o).astype(int)
    ok = (i >= 0) & (i < size)
    np.add.at(m, (np.arange(n * q)[ok] // q, i[ok]), 1 / q)
    return m


def palette(frames, n, seed=2):
    """Up to n tones for these drawings. Returns them as found, as shown, and a table from colour to tone."""
    px = []
    for f in frames:
        m = f[..., 3] > 127
        if m.any():
            c = f[..., :3].astype(np.float32)
            px.append((ni.uniform_filter(c * m[..., None], (3, 3, 1)) / (ni.uniform_filter(m * 1., 3)[..., None] + 1e-6))[m][::11])
    px = np.concatenate(px)
    lab = rgb2lab(px / 255.)
    # vivid colours count for more: they are the small bright things (eyes, jewels, fire)
    p = .35 + np.hypot(lab[:, 1], lab[:, 2]) / 35 + np.clip(lab[:, 0] - 70, 0, 30) / 30
    i = np.random.default_rng(seed).choice(len(px), 30000, replace=False, p=p / p.sum()) if len(px) > 30000 else np.arange(len(px))
    _, label = kmeans2(lab[i] * [1, 1.25, 1.25], n, minit='++', seed=seed, iter=40)
    found = np.array([px[i][label == j].mean(0) for j in range(n) if (label == j).any()], np.float32)

    # shown a little clearer than they are, and the darkest turn violet
    g = lum(found)[:, None]
    shown = ((found - g) * 1.03 + (found - 120) * .08 + g).clip(6, 253)
    dark = np.clip((62 - g) / 44, 0, 1) * .85
    shown = shown * (1 - dark) + np.where(g < 26, LINE, np.add(LINE, (14, 4, 12))) * dark

    grid = np.stack(np.meshgrid(*[np.arange(32) * 8 + 4.] * 3, indexing='ij'), -1).reshape(-1, 3)
    table = ((rgb2lab(grid / 255.)[:, None] - rgb2lab(found / 255.)) ** 2).sum(-1).argmin(-1).reshape(32, 32, 32)
    return found, shown.astype(np.float32), table


def draw(f, tones, S=1., W=None, H=None, ox=0., oy=0., cover=.5, rim=True, pale=True):
    """rim: draws the outline. pale: also over pale edges, which are leftovers of a cut-out in most drawings."""
    found, shown, table = tones
    near = S == 1
    a = f[..., 3].astype(np.float32) / 255
    m = (a > .03).astype(np.float32)
    c = f[..., :3].astype(np.float32)
    soft = .6 if near else .45
    s = ni.gaussian_filter(c * m[..., None], (soft, soft, 0)) / (ni.gaussian_filter(m, soft)[..., None] + 1e-6)
    s = (s + (.35 if near else .5) * (s - ni.gaussian_filter(s, (3, 3, 0)))).clip(0, 255)
    k = table[tuple((s[..., i] // 8).astype(int) for i in range(3))]
    if near:
        H, W = m.shape
        down = lambda x: x
    else:
        My, Mx = weights(H, S, oy, m.shape[0]), weights(W, S, ox, m.shape[1])
        down = lambda x: My @ x @ Mx.T
    full = down(m)
    on = full > cover
    alpha = down(a * m) / (full + 1e-6)

    # each pixel takes the tone with most of it; lines, vivid and bright tones count for more
    L, lab = lum(found), rgb2lab(found / 255.)
    count = np.where(L < 40, .7 if near else 1.12, 1) * (1 + np.clip(np.hypot(lab[:, 1], lab[:, 2]) - 35, 0, 40) / 110) * (1 + np.clip(L - 185, 0, 60) / 130)
    best, tone = np.full((H, W), -1., np.float32), np.zeros((H, W), int)
    for j in range(len(found)):
        x = (k == j) * m
        if x.any():
            x = ni.gaussian_filter(down(x), .75 if near else .3) * count[j]
            more = x > best
            best[more], tone[more] = x[more], j

    for _ in range(2):      # no lonely pixels, unless they shine
        P = np.pad(np.where(on, tone, -1), 1, constant_values=-1)
        beside = np.stack([P[:-2, 1:-1], P[2:, 1:-1], P[1:-1, :-2], P[1:-1, 2:]], -1)
        y, x = np.where(on & ~(beside == tone[..., None]).any(-1) & (L[tone] < 200) & (beside >= 0).any(-1))
        n = beside[y, x]
        away = np.where(n >= 0, ((lab[n.clip(0)] - lab[tone[y, x]][:, None]) ** 2).sum(-1), 1e9)
        tone[y, x] = n[np.arange(len(y)), away.argmin(-1)]

    o = np.zeros((H, W, 4), np.uint8)
    o[on, :3] = shown[tone][on].round()
    o[..., 3] = np.where(on, np.array([0, 51, 102, 153, 204, 255])[np.digitize(alpha, [.02, .3, .5, .7, .92])], 0)
    if rim:                 # thin strands stay without one
        core = ni.binary_erosion(on)
        edge = on & (alpha > .92) & ~core & ni.binary_dilation(core, np.ones((3, 3)))
        q = o[..., :3].astype(np.float32)
        o[edge & ((lum(q) < 150) | ((q.max(-1) - q.min(-1) < 70) & pale)), :3] = LINE
    return o
