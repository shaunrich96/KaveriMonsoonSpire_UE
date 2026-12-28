"""Tools for turning painted pictures into level art: cutting things off their magenta background, bringing them to the game's size, and making strips that repeat without a seam."""
import os
import numpy as np
from PIL import Image

PAINTED = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'painted')
_open = {}

def painting(place, name, all_over=False):
    """A painted picture as an array with see-through where it was magenta. Each is read once. all_over: magenta has also stained the inside, as on the floor"""
    key = place, name
    if key not in _open: _open[key] = cut_out(np.asarray(Image.open(os.path.join(PAINTED, place, name + '.jpg')).convert('RGB')), all_over)
    return _open[key]

def grown(m, n=1):
    for _ in range(n): p = np.pad(m, 1); m = p[1:-1, 1:-1] | p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
    return m

def cut_out(rgb, all_over=False):
    """Magenta becomes see-through, and what it has tinted along the edges loses the tint"""
    a = rgb.astype(np.int16); r, g, b = a[..., 0], a[..., 1], a[..., 2]; magenta = np.minimum(r, b) - g
    gone = magenta > 105
    if gone.mean() < .01: return np.dstack([rgb, np.full(rgb.shape[:2], 255, np.uint8)])
    tinted = (magenta > 0) & (all_over | grown(gone, 4)); extra = np.where(tinted, magenta, 0)
    r, b = np.clip(r - extra, 0, 255), np.clip(b - extra, 0, 255); flame = tinted & (r > 190) & (g > 110); b = np.where(flame, np.minimum(b, g * 6 // 10), b)
    if all_over:                                                           # stained stone gets the colour of stone back, at the same brightness
        stain = (b > g * .84) & ~gone; light = .3 * r + .6 * g + .1 * b; r, g, b = (np.where(stain, np.clip(light * k, 0, 255), c) for k, c in ((1.17, r), (.99, g), (.62, b)))
    return np.dstack([r, g, b, np.where(gone, 0, 255)]).astype(np.uint8)

def leaves(a):
    """Only what is green"""
    o = a.copy(); r, g, b = (a[..., i].astype(int) for i in range(3)); m = (g > r * 1.06) & (g > b * 1.2); m = grown(m) & (g * 1.12 > r); o[..., 3] = np.where(m, o[..., 3], 0); return o

def piece(a, x0, y0, x1, y1, tight=True):
    """A part of a picture, without the empty border"""
    c = a[y0:y1, x0:x1]
    if not tight: return c.copy()
    ys, xs = np.where(c[..., 3] > 0); return c[ys.min():ys.max() + 1, xs.min():xs.max() + 1].copy()

def sized(a, w=None, h=None, crisp=True):
    """Another size. The colours are averaged, and the edge stays hard, like Kaveri's"""
    H, W = a.shape[:2]; w, h = w or round(W * h / H), h or round(H * w / W)
    p = Image.fromarray(a).convert('RGBa').resize((w, h), Image.LANCZOS if crisp else Image.BICUBIC).convert('RGBA'); o = np.array(p); o[..., 3] = np.where(o[..., 3] > 127, 255, 0); return o

def put(on, a, x, y, wrap=False):
    """Lays a picture on another. wrap: what sticks out on one side comes back on the other"""
    H, W = on.shape[:2]; h, w = a.shape[:2]
    for dx in ((-W, 0, W) if wrap else (0,)):
        X, Y = int(round(x)) + dx, int(round(y)); x0, y0, x1, y1 = max(0, X), max(0, Y), min(W, X + w), min(H, Y + h)
        if x0 < x1 and y0 < y1: s = a[y0 - Y:y1 - Y, x0 - X:x1 - X]; m = s[..., 3] > 0; on[y0:y1, x0:x1][m] = s[m]

def looped(a, period, overlap):
    """A strip that repeats after `period`: its end is laid over its start along the line where the two differ least"""
    start, end = a[:, :overlap].astype(int), a[:, period:period + overlap].astype(int); cost = np.abs(start - end).sum(2).astype(float); H = len(cost)
    best = cost.copy()
    for y in range(1, H): p = np.pad(best[y - 1], 1, constant_values=1e12); best[y] += np.minimum(np.minimum(p[:-2], p[1:-1]), p[2:])
    x = int(best[-1].argmin()); o = a[:, :period].copy()
    for y in range(H - 1, -1, -1):
        o[y, :x] = a[y, period:period + x]
        if y: lo = max(0, x - 1); x = lo + int(best[y - 1, lo:x + 2].argmin())
    return o

def fit_loop(a, x0, guess, overlap, give=10):
    """Finds the length near `guess` after which the strip from x0 repeats best, and makes it repeat there"""
    a = a[:, x0:]; fits = [(np.abs(a[:, :overlap].astype(int) - a[:, p:p + overlap].astype(int)).mean(), p) for p in range(guess - give, guess + give + 1) if p + overlap <= a.shape[1]]
    return looped(a, min(fits)[1], overlap)

def shade(a, light=1., towards=None, much=0., colour=1.):
    """Darker or lighter, greyer, or mixed with the colour of the air"""
    o = a.copy(); f = a[..., :3].astype(np.float32); grey = f @ np.array([.3, .59, .11], np.float32); f = (grey[..., None] + (f - grey[..., None]) * colour) * light
    if towards: f += (np.array([int(towards[i:i + 2], 16) for i in (0, 2, 4)], np.float32) - f) * much
    o[..., :3] = np.clip(f, 0, 255); return o

def sink(a, dark, start, end, floor=0.):
    """Fades downwards into one dark colour between two heights"""
    y = np.arange(a.shape[0], dtype=np.float32); k = np.clip((y - start) / (end - start), 0, 1)[:, None, None] * (1 - floor); o = a.copy(); c = np.array([int(dark[i:i + 2], 16) for i in (0, 2, 4)], np.float32)
    o[..., :3] = a[..., :3] * (1 - k) + c * k; return o

def empty(w, h, fill=None):
    a = np.zeros((h, w, 4), np.uint8)
    if fill: a[:] = [int(fill[i:i + 2], 16) for i in (0, 2, 4)] + [255]
    return a
