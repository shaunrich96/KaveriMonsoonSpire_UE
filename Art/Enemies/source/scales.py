"""Snake bodies, hoods and small ornaments for the folklore characters, shaded like the drawings they are joined to."""
import os
import sys
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path += [HERE, os.path.join(HERE, '..', '..', 'Bosses', 'source')]
import build_enemies as be
from build_enemies import TAU, about, ease

FINE = 1.                               # how closely bodies are filled; the bosses, whose pixels are smaller, need less than 1
INK = np.array([22., 13, 24])
BELLY = [(58, 34, 26), (128, 84, 44), (196, 146, 78), (238, 204, 134), (255, 240, 196)]

def ramp(l, cols):
    c = np.array(cols, float); t = np.clip(l, 0, 1) * (len(c) - 1); i = np.minimum(t.astype(int), len(c) - 2)
    return c[i] * (1 - (t - i))[..., None] + c[i + 1] * (t - i)[..., None]
def is_gold(c): return (c[:, 0] - c[:, 2] > 52) & (c[:, 1] - c[:, 2] > 20) & (c[:, 1] > c[:, 2] * 1.75)

def spline(pts, n=60):
    """A smooth line through points of any width (x, y, radius)."""
    p = np.array(pts, float); p = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for a, b, c, d in zip(p, p[1:], p[2:], p[3:]):
        t = np.linspace(0, 1, n, endpoint=False)[:, None]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return np.vstack(out + [p[-2][None]])

def scale_shade(s, v, size):
    """Overlapping rounded scales. s runs along the body and v across it. Returns light from -1 to 1 and a number for each scale."""
    a, b = s / size, v / (size * .62); best = np.full(a.shape, 9.); lx = np.zeros(a.shape); idn = np.zeros(a.shape)
    for dj in (0, 1):
        j = np.floor(b) + dj; off = (j % 2) * .5; i = np.round(a - off); dx, dy = a - off - i, (b - j) * .62
        d = np.hypot(dx * .92, dy * 1.12); m = d < best; best = np.where(m, d, best); lx = np.where(m, dx, lx); idn = np.where(m, i * 37.7 + j * 91.3, idn)
    rim = np.clip((best - .34) / .16, 0, 1); light = .38 * np.clip(.35 - best, -.2, .35) / .35 - lx * .5 - rim * .75
    return np.clip(light, -1, 1), np.modf(np.abs(np.sin(idn) * 4375.5))[0]

def tube(pts, cols, size, side=1, belly=BELLY, bands=None, step=1.6, ink=1., light=(-.45, -.8), shade=0., phase=0., cuts=()):
    """A snake's body along points (x, y, radius), as a layer of points. side: which side of the line shows the pale belly, or 0.
    cuts: numbers of points at which to divide it, so that a coil can pass in front of itself; then a list of layers comes back."""
    step *= FINE; c = spline(pts); d = np.hypot(*np.diff(c[:, :2], axis=0).T); L = np.concatenate([[0], np.cumsum(d)]); n = max(4, int(L[-1] / step)); s = np.linspace(0, L[-1], n)
    x, y, r = (np.interp(s, L, c[:, i]) for i in range(3)); tx, ty = (nd.gaussian_filter1d(np.gradient(q), 14 / step, mode='nearest') for q in (x, y)); k = np.maximum(np.hypot(tx, ty), 1e-6); tx, ty = tx / k, ty / k
    w = int(max(r) * 2 / step) + 3; u = np.linspace(-1, 1, w); S, U = np.meshgrid(s, u, indexing='ij'); R = r[:, None] * np.ones(w)
    X, Y = x[:, None] - ty[:, None] * U * R, y[:, None] + tx[:, None] * U * R; z = np.sqrt(np.clip(1 - U * U, 0, 1)); nx, ny = -ty[:, None] * U, tx[:, None] * U
    lam = nx * light[0] + ny * light[1] + z * .52; th = np.arcsin(U) * R; sh, rid = scale_shade(S + phase, th, size)
    l = .34 + .44 * lam + .17 * sh * (.5 + z * .5) + .07 * (rid - .5) - shade
    if bands is not None:                                   # darker saddles along the back
        saddle = np.sin((S + phase) / bands) + .9 * np.cos(np.clip(U * 1.6 * (1 if side >= 0 else -1) + .5, -np.pi, np.pi)) - .5; l = l - .16 * ease((saddle - .2) * 3)
    col = ramp(l, cols)
    if side:
        q = U * side; at = .42; b = ease((q - at) / .06); plate = ((S + phase) / (size * .8)) % 1; bl = .42 + .42 * lam - .34 * ease((plate - .72) * 4) + .12 * (1 - plate) - shade * .8; col = col * (1 - b[..., None]) + ramp(bl, belly) * b[..., None]
        col = np.where((np.abs(q - at) < .05)[..., None], col * .45, col)
    edge = np.clip((np.abs(U) * R - (R - 5.5 * ink)) / 2., 0, 1) if ink else 0 * U; col = col * (1 - edge[..., None]) + INK * edge[..., None]
    rimlight = np.exp(-((np.abs(U) - .8) / .09) ** 2) * (nx * .8 + ny * -.2 > .3) * .35; col = col + (np.array([150, 200, 220.]) - col) * rimlight[..., None] * .55
    ax, ay = np.gradient(X, axis=0), np.gradient(Y, axis=0); bx, by = np.gradient(X, axis=1), np.gradient(Y, axis=1); area = np.abs(ax * by - ay * bx) + .05; m = R > .8; q = np.stack([X, Y], 2); area = area * 2.2
    if not cuts: return q[m], col[m], area[m]
    ends = [-1.] + [L[int(k * 60)] for k in cuts] + [L[-1] + 1]; return [(q[k], col[k], area[k]) for k in (m & (S >= a) & (S < b + 3) for a, b in zip(ends, ends[1:]))]

class Paint:
    """Shapes drawn at the size of the large drawings and shaded as if they bulged."""
    def __init__(self, x0, y0, w, h): self.x0, self.y0 = x0, y0; self.h, self.w = h, w; self.yy, self.xx = np.mgrid[y0:y0 + h, x0:x0 + w].astype(np.float32); self.c = np.zeros((h, w, 3)); self.a = np.zeros((h, w))
    def mask(self, pts, smooth=True):
        if smooth: pts = spline([(x, y, 0) for x, y in list(pts) + [pts[0]]], 12)[:, :2]
        m = Image.new('L', (self.w, self.h)); ImageDraw.Draw(m).polygon([(x - self.x0, y - self.y0) for x, y in pts], fill=255); return np.asarray(m) > 0
    def fill(self, m, cols, depth=26, line=5, base=.45, tex=0., round_=4, light=(-.5, -.8), gain=5.):
        d = nd.distance_transform_edt(m); h = np.sqrt(np.clip(1 - (1 - np.clip(d / depth, 0, 1)) ** 2, 0, 1)) * depth; h = nd.gaussian_filter(h, round_); gy, gx = np.gradient(h); l = base - (gx * -light[0] + gy * -light[1]) * -.42 * 1. + tex
        if line: e = nd.distance_transform_edt(~m) < line; self.c[e] = INK; self.a[e] = 1
        self.c[m] = ramp(l, cols)[m]; self.a[m] = 1
    def rod(self, pts, cols, **k):
        m = np.zeros((self.h, self.w), bool)
        p = spline(pts, 14)
        for (x0, y0, r0), (x1, y1, r1) in zip(p, p[1:]):
            d = np.array([x1 - x0, y1 - y0]); t = np.clip(((self.xx - x0) * d[0] + (self.yy - y0) * d[1]) / max(d @ d, 1e-6), 0, 1); m |= np.hypot(self.xx - x0 - d[0] * t, self.yy - y0 - d[1] * t) < r0 + (r1 - r0) * t
        self.fill(m, cols, **k); return m
    def layer(self): L = be.Layer(self.c, self.a); L.p += (self.x0, self.y0); return L

def cobra(size, cols, belly=BELLY, eye=(255, 190, 40), hood=1.):
    """A cobra's hood and head, facing left, with its neck at 0, 0. size: height of the hood."""
    k = size / 300; P = Paint(-int(190 * k), -int(330 * k), int(380 * k), int(350 * k)); X, Y = P.xx / k, P.yy / k; q = lambda pts: [(x * k, y * k) for x, y in pts]
    w = hood; m = P.mask(q([(-26, 10), (-52 * w, -50), (-104 * w, -120), (-112 * w, -190), (-70 * w, -250), (0, -272), (74 * w, -246), (112 * w, -186), (100 * w, -116), (52 * w, -48), (30, 10)]))
    sh, rid = scale_shade(Y + 400, X * (1 + .001 * Y) + 800, 17); P.fill(m, cols, depth=46 * k, line=5 * k ** .5, base=.36, tex=.2 * sh + .12 * (rid - .5) - .13 * (np.sin(Y / 13 + np.abs(X) / 30) > .45), round_=4 * k)
    mid = P.mask(q([(-24, 10), (-34, -60), (-46, -130), (-42, -200), (0, -238), (40, -200), (44, -130), (32, -60), (26, 10)])); plate = (Y / 21) % 1
    P.fill(mid, belly, depth=40 * k, line=3 * k ** .5, base=.5, tex=-.3 * ease((plate - .7) * 4) + .1 * (1 - plate), round_=4 * k)
    for sx in (-1, 1):                                      # the mark on each half of the hood
        e = ((X - sx * 72 * w) / 19) ** 2 + ((Y + 172) / 27) ** 2; P.fill(e < 1, [(120, 60, 20), (220, 150, 50), (255, 226, 130)], depth=8 * k, line=3 * k ** .5, base=.6, round_=2); P.fill(e < .3, [(12, 6, 12), (40, 16, 30)], line=0, depth=6)
    head = P.mask(q([(44, -254), (22, -288), (-26, -296), (-70, -286), (-108, -262), (-140, -246), (-147, -230), (-120, -222), (-64, -218), (-14, -206), (32, -214)])); hs, hr = scale_shade(X + 500 + Y * .25, Y + 700 - X * .12, 14)
    brow = np.exp(-((Y + 268 + (X + 66) * -.3) / 5.) ** 2) * (np.abs(X + 62) < 26); lip = np.exp(-((Y + 230 + (X + 60) * -.12) / 4.) ** 2) * (X < 10)
    P.fill(head, cols, depth=36 * k, line=5 * k ** .5, base=.4, tex=.2 * hs + .12 * (hr - .5) + .3 * brow - .22 * lip, round_=4 * k); P.fill(((X + 133) / 6) ** 2 + ((Y + 238) / 3.5) ** 2 < 1, [(10, 4, 12), (10, 4, 12)], line=0)
    jaw = P.mask(q([(-126, -218), (-70, -214), (-14, -204), (20, -196), (-6, -178), (-60, -180), (-104, -192)])); P.fill(jaw, belly, depth=16 * k, line=4 * k ** .5, base=.5, round_=3 * k)
    P.fill(P.mask(q([(-120, -224), (-60, -219), (-16, -207), (-40, -200), (-90, -206)])), [(60, 6, 16), (150, 24, 34)], line=0, depth=8, base=.4)
    for x in (-112, -86): P.fill(P.mask(q([(x - 6, -224), (x + 7, -222), (x - 1, -194)]), False), [(190, 170, 130), (255, 250, 226)], line=2 * k ** .5, depth=5, base=.8, round_=1)
    e = ((X + 66) / 13) ** 2 + ((Y + 257 + (X + 66) * -.3) / 7.5) ** 2; P.fill(e < 1, [tuple(np.array(eye) * .5), eye, (255, 250, 200)], depth=6, line=5 * k ** .5, base=.75, round_=1); P.fill((np.abs(X + 67) < 3) & (e < .9), [(10, 4, 10), (10, 4, 10)], line=0); L = P.layer()
    L.p = np.concatenate([L.p + (dx, dy) for dx in (-.25, .25) for dy in (-.25, .25)]); L.c = np.tile(L.c, (4, 1)); L.a = np.tile(L.a, 4) * .3; return L
