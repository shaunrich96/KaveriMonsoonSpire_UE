#!/usr/bin/env python3
"""Builds Kaveri's sprites: a temple dancer with a bow. Needs numpy, scipy and pillow.
Usage: python build_kaveri.py   (writes to the folder above this one)"""
import json, math, os
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator, CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
W, H, GROUND, CX = 160, 144, 138, 84
YY, XX = np.mgrid[0:H, 0:W].astype(float)
R = lambda *c: np.array(c, float)
BLUE = R((12,18,42),(24,36,80),(27,50,100),(32,78,132),(42,114,168),(66,158,204))
SKIN = R((52,20,14),(104,50,36),(146,80,52),(184,110,72),(208,134,90),(222,154,108))
GOLD = R((66,34,12),(134,80,24),(190,126,38),(228,172,66),(248,216,112),(255,240,170))
PINK = R((58,14,34),(98,26,62),(142,34,80),(188,50,98),(224,78,118),(246,118,138))

# her dance costume: crimson pleats and jasmine
RED = R((48,8,16),(98,16,28),(146,26,36),(192,44,44),(226,82,62),(244,132,92))
IVORY = R((110,92,70),(214,200,170),(250,246,228))

# ---------- raster helpers ----------
def over(dst, src):
    m = src[..., 3] > 0; dst[m] = src[m]

def blank(): return np.zeros((H, W, 4))

def edge(mask):
    return mask & ~ndi.binary_erosion(mask, structure=ndi.generate_binary_structure(2, 1), border_value=1)

def spline(pts, n):
    """Catmull-Rom through pts, n samples."""
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]])
    u = np.linspace(0, len(p)-3-1e-6, n); i = u.astype(int); f = (u-i)[:, None]
    a, b, c, d = p[i], p[i+1], p[i+2], p[i+3]
    return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)

def tube(path, rad):
    """mask, t (0..1 along), s (-1..1 across; + is left of travel), for a variable-width tube."""
    path = np.asarray(path); rad = np.asarray(rad)
    tan = np.gradient(path, axis=0); tan /= np.linalg.norm(tan, axis=1)[:, None]+1e-9
    dx = XX[..., None]-path[:, 0]; dy = YY[..., None]-path[:, 1]
    q = np.hypot(dx, dy)/np.maximum(rad, .01)
    k = q.argmin(-1); t = k/(len(path)-1)
    take = lambda v: np.take_along_axis(v, k[..., None], -1)[..., 0]
    ddx, ddy, r = take(dx), take(dy), np.maximum(rad[k], .01)
    s = (ddx*tan[k, 1]-ddy*tan[k, 0])/r
    return take(q) <= 1, t, s, ddx/r, ddy/r

def ink(mask, shade, ramp, outline=True, dim=0):
    """shade 0..1 -> ramp colour, dark 1px rim."""
    o = blank(); n = len(ramp)
    i = np.clip((shade*(n-1)).round().astype(int)+1-dim, 1, n-1)
    o[..., :3] = ramp[i]; o[..., 3] = 255*mask
    if outline: o[edge(mask), :3] = ramp[0]
    return o

def light(nx, ny):
    nz = np.sqrt(np.clip(1-nx**2-ny**2, 0, 1))
    return np.clip(.38*nx-.55*ny+.48*nz, -.4, 1)*.62+.24

# ---------- pieces lifted from the reference still ----------
REF = np.asarray(Image.open(os.path.join(HERE, 'reference_native.png')).convert('RGB')).astype(float)
Z = dict(np.load(os.path.join(HERE, 'reference_parts.npz')))
# the uncropped still (whole bow, whole scarf). Its pixel [0, 0] is at (-3, -14) in reference_native coordinates
ART = np.asarray(Image.open(os.path.join(HERE, 'reference_full.png')).convert('RGB')).astype(float); AX, AY = 3, 14
CUT = dict(np.load(os.path.join(HERE, 'reference_full_parts.npz')))
def grade():
    """Colour map that takes the old, more saturated still to the current one, fitted on her own pixels."""
    m = np.any([Z[k] > 0 for k in ('wrap','tail','drape','legN','legF','wrapF')], axis=0); m[32:56, 41:55] = True; m[5:14, 38:48] = True; m = m[:ART.shape[0]-AY]
    new = ART[AY:, AX:AX+REF.shape[1]][:len(m)]; m = m[:len(new)]; a = np.c_[REF[:len(m)][m], np.ones(m.sum())]
    return np.linalg.lstsq(a, new[m], rcond=None)[0]
GRADE = grade(); regrade = lambda c: np.clip(np.c_[c.reshape(-1, 3), np.ones(c.size//3)]@GRADE, 0, 255).reshape(c.shape)
REF, BLUE, SKIN, GOLD, PINK = map(regrade, (REF, BLUE, SKIN, GOLD, PINK)); Z['hair_rgb'] = regrade(Z['hair_rgb'].astype(float))
def royal(c):
    """Push silks to the royal blue, and hair to the warmer pink, of the standing portrait."""
    c = c.copy(); r, g, b = c[..., 0], c[..., 1], c[..., 2]; q = (b > r*1.3) & (b > g*1.15); c[q] *= [.84,.97,1.17]
    q = (r > g*1.5) & (b > g*1.08); c[q] *= [1.10,.95,.99]; return np.clip(c, 0, 255)
REF, ART, BLUE, PINK = map(royal, (REF, ART, BLUE, PINK)); Z['hair_rgb'] = royal(Z['hair_rgb'])
PINK[5] = PINK[4]*.55+PINK[5]*.45; BLUE[5] = BLUE[4]*.55+BLUE[5]*.45
q = CUT['armF'] & (ART[..., 0] > 95) & (ART[..., 2] > ART[..., 0]); ART[q] = BLUE[3]      # bow string across her sleeve
STILL = np.asarray(Image.open(os.path.join(HERE, 'idle_native.png'))).astype(float)      # the standing portrait, at sprite size
def cut(rows, fixes=()):
    m = np.zeros(REF.shape[:2], bool)
    for y, (a, b) in rows.items(): m[y, a:b+1] = True
    bad = np.zeros_like(m)
    for (x0, y0, x1, y1, w) in fixes:      # bow string / arrow drawn over her
        gy, gx = np.mgrid[0:m.shape[0], 0:m.shape[1]]
        L = math.hypot(x1-x0, y1-y0); u = ((gx-x0)*(x1-x0)+(gy-y0)*(y1-y0))/L
        d = abs((gx-x0)*(y1-y0)-(gy-y0)*(x1-x0))/L
        bad |= (d <= w) & (u > -1) & (u < L+1)
    ok = m & ~bad
    ind = ndi.distance_transform_edt(~ok, return_distances=False, return_indices=True)
    rgb = REF[ind[0], ind[1]]
    return np.dstack([rgb, m*255.])

def lerp_rows(keys):
    ys = sorted(keys); r = range(ys[0], ys[-1]+1)
    return {y: (int(round(np.interp(y, ys, [keys[k][0] for k in ys]))),
                int(round(np.interp(y, ys, [keys[k][1] for k in ys])))) for y in r}

HEAD = cut(lerp_rows({3:(40,47),4:(38,49),5:(36,51),7:(34,52),10:(34,53),14:(34,53),16:(34,52),18:(35,51),20:(37,50),22:(42,50),23:(44,49)}),
           [(54,14,50,24,.9)])
TORSO = cut(lerp_rows({24:(44,50),25:(43,51),26:(42,53),27:(40,55),28:(39,57),30:(38,58),33:(38,58),36:(38,57),39:(39,56),42:(39,54),45:(38,54),47:(36,55),49:(37,56),50:(38,56),51:(40,54),53:(43,53),55:(45,52),57:(48,51)}),
            [(49,22,59,35,1.5), (47,23,60,20,1.6)])
# the drawing forearm hid her near shoulder: repaint skin there
for y in range(24, 31):
    for x in range(36, 44):
        if TORSO[y, x, 3]: TORSO[y, x, :3] = BLUE[0] if not TORSO[y, x-1, 3] else BLUE[4 if y < 27 else 3 if x > 38 else 2]
# bow glow tinted the far shoulder: repaint the sleeve
for y in range(24, 31):
    xs = [x for x in range(52, 60) if TORSO[y, x, 3]]
    for x in xs: TORSO[y, x, :3] = BLUE[0] if x == xs[-1] else BLUE[4 if y < 27 and x < 56 else 3 if x < 57 else 2]
for y in range(24, 30):                    # any cyan left in the necklace area becomes skin
    for x in range(42, 52):
        c = TORSO[y, x]
        if c[3] and c[2] > c[0]+4: TORSO[y, x, :3] = SKIN[3]
def clean(a, box=None):
    """Replace arrow/background tint with the nearest untouched pixel."""
    c = a[..., :3]; m = a[..., 3] > 0; x = np.arange(a.shape[1])[None]*np.ones((a.shape[0], 1)); y = np.arange(a.shape[0])[:, None]*np.ones((1, a.shape[1]))
    bad = m & (c[..., 1] > c[..., 0]*.98) & (c[..., 2] > c[..., 0]) & box(x, y)
    ind = ndi.distance_transform_edt(~(m & ~bad), return_distances=False, return_indices=True); a[bad, :3] = c[ind[0], ind[1]][bad]
clean(HEAD, lambda x, y: ~((x > 41) & (x < 47) & (y > 12) & (y < 17)))
m = HEAD[..., 3] > 0
for y, x in zip(*np.nonzero(edge(m))):
    if y <= 6 or x >= 46 or y >= 22: HEAD[y, x, :3] = PINK[0] if y < 19 else SKIN[0]
for y in range(7, 21):                     # no hard line where her hair leaves the head
    for x in range(33, 40):
        if HEAD[y, x, 3] and HEAD[y, x, :3].sum() < 190 and HEAD[y, x, 0] < 110: HEAD[y, x, :3] = PINK[2]
EYE = R((232,234,238),(62,104,150),(40,20,24))
HEAD[15, 44, :3], HEAD[15, 45, :3], HEAD[15, 43, :3] = EYE; HEAD[15, 50, :3] = EYE[1]; HEAD[16:21, 38:41, :3][HEAD[16:21, 38:41, 3] > 0] = PINK[1]
HEAD[8, 48, :3], HEAD[9, 48, :3] = GOLD[4], GOLD[2]                    # forehead jewel, from her portrait
clean(TORSO, lambda x, y: (y > 41) | ((x < 53) & (y < 28)))
for y, x in zip(*np.nonzero(edge(TORSO[..., 3] > 0))):
    if y < 30: TORSO[y, x, :3] = BLUE[0] if x >= 52 or x < 42 else SKIN[1] if x < 44 else SKIN[3]
    else: TORSO[y, x, :3] = BLUE[0] if y < 42 else SKIN[0] if y < 47 else GOLD[0]
# necklace, drawn clean: two gold strands and a pendant
for x, y in [(43,25),(44,26),(45,27),(46,28),(47,28),(48,28),(49,27),(50,26),(51,25)]:
    TORSO[y-1, x, :3] = SKIN[3]; TORSO[y, x, :3] = GOLD[4 if x % 2 else 3]; TORSO[y+1, x, :3] = GOLD[1]; TORSO[y+2, x, :3] = GOLD[3 if x % 2 else 2]
TORSO[31, 47, :3] = GOLD[4]; TORSO[32, 47, :3] = GOLD[3]; TORSO[31, 46, :3] = TORSO[31, 48, :3] = GOLD[1]
for x, y, g in ((36,13,3),(38,13,2),(40,12,4),(42,11,2),(44,9,3),(46,7,2),(48,10,3)): HEAD[y, x, :3] = GOLD[g]      # hair chain and forehead jewel
HEAD[12, 48, :3] = (168,40,44)                                         # bindi
BLINK = HEAD.copy(); BLINK[14:16, 42:47, :3] = SKIN[3]; BLINK[15, 42:47, :3] = SKIN[0]; BLINK[14, 49:51, :3] = SKIN[2]; BLINK[15, 49:51, :3] = SKIN[0]

def epx(a):
    p = np.pad(a, ((1,1),(1,1),(0,0)), mode='edge'); P = a
    A, B, C, D = p[:-2,1:-1], p[1:-1,2:], p[1:-1,:-2], p[2:,1:-1]
    eq = lambda x, y: (abs(x-y).sum(-1) < 24)[..., None]
    o = np.zeros((a.shape[0]*2, a.shape[1]*2, a.shape[2]))
    o[::2, ::2] = np.where(eq(C,A)&~eq(C,D)&~eq(A,B), A, P); o[::2, 1::2] = np.where(eq(A,B)&~eq(A,C)&~eq(B,D), B, P)
    o[1::2, ::2] = np.where(eq(D,C)&~eq(D,B)&~eq(C,A), C, P); o[1::2, 1::2] = np.where(eq(B,D)&~eq(B,A)&~eq(D,C), D, P)
    return o
def big(a):
    for _ in range(3): a = epx(a)
    return a

def stamp(src8, pivot, at, deg):
    """Rotate an 8x-enlarged piece about pivot and drop it at `at` (clean pixel rotation)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    ax, ay = round(at[0]), round(at[1]); dx, dy = XX-ax, YY-ay
    sx, sy = c*dx+s*dy+pivot[0]+.5, -s*dx+c*dy+pivot[1]+.5
    ix, iy = (sx*8).astype(int), (sy*8).astype(int)
    ok = (ix >= 0)&(iy >= 0)&(ix < src8.shape[1])&(iy < src8.shape[0])
    o = blank(); o[ok] = src8[iy[ok], ix[ok]]; return o

HEAD8, BLINK8 = big(HEAD), big(BLINK)
T2 = TORSO.copy(); T2[23:43] = TORSO[24:44]; TORSO_IN = T2     # chest lifted 1px: inhale
PELVIS, NECK = np.array([47., 54.]), np.array([47., 24.])
LIFT = 0      # visible neck, px

def spine(y, lean, bend, ext):
    """x offset and new y (both from the pelvis) of torso row y: lean + curve, stretched at the midriff."""
    h = 54.-y; v = np.clip(h/30, 0, 1.3)
    return math.tan(math.radians(lean))*h+bend*v*v-.6*bend*np.sin(np.pi*np.clip(v, 0, 1)), -h-(ext if y < 44 else 0)
def bend_stamp(src, at, lean, bend, ext):
    """Whole-pixel row shifts, so the art flexes but stays crisp."""
    o = blank(); ax, ay = round(at[0]), round(at[1]); e = round(ext)
    rows = [(y, -(54-y)-(e if y < 44 else 0)) for y in range(src.shape[0]) if not (e < 0 and 44 <= y < 44-e)]
    if e > 0: rows += [(44, -10-i) for i in range(1, e+1)]
    for y, dy in rows:
        xs = np.nonzero(src[y, :, 3])[0]
        if len(xs): o[ay+dy, xs+ax-47+round(float(spine(y, lean, bend, 0)[0]))] = src[y, xs]
    return o
def tilt_stamp(src, at, deg):
    o = blank(); k = math.tan(math.radians(deg)); ax, ay = round(at[0]), round(at[1])
    for y in range(src.shape[0]):
        xs = np.nonzero(src[y, :, 3])[0]
        if len(xs): o[ay+y-24-LIFT, xs+ax-47+round(k*(17-y))] = src[y, xs]
    return o

# ---------- her sleeve and arm, unrolled from the artwork ----------
Q = 4       # Q texture samples per pixel
def unroll(name, axis, half, fill=None):
    ax = np.array(axis, float)
    if name in CUT: m = CUT[name].copy(); src = ART.copy(); ax = ax+[AX, AY]
    else: m = Z[name]; src = REF.copy()
    L = np.hypot(*np.diff(spline(ax, 200), axis=0).T).sum(); n = int(L*Q)
    p = spline(ax, n); t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1)[:, None]; v = np.arange(-half*Q, half*Q+1)/Q
    x = p[:, :1]+t[:, 1:]*v; y = p[:, 1:]-t[:, :1]*v; ix, iy = np.clip(x.round().astype(int), 0, m.shape[1]-1), np.clip(y.round().astype(int), 0, m.shape[0]-1)
    ok = m.copy(); c = src
    bg = ok & edge(ok) & (src.sum(-1) > 95) & (src.max(-1)-src.min(-1) < 62); ok &= ~bg      # scenery tint on the rim
    if fill:
        core = ok & ~edge(ok); ind = ndi.distance_transform_edt(~core, return_distances=False, return_indices=True); c = src[ind[0], ind[1]]
    return dict(rgb=c[iy, ix], a=ok[iy, ix], L=L, half=half)
def wrap(tex, curve, rad=None, rim=None, dim=1., tmap=None):
    """Draw an unrolled part along a new curve. rad: force a width profile (for limbs whose edges were hidden)."""
    n = 90; p = spline(curve, n); half = tex['half']; m, t, s, nx, ny = tube(p, np.full(n, float(half)) if rad is None else np.interp(np.linspace(0, 1, n), rad[0], rad[1]))
    d0, d1 = p[1]-p[0], p[-1]-p[-2]; cap = ((XX-p[0,0])*d0[0]+(YY-p[0,1])*d0[1] >= -.5*np.hypot(*d0)) | (t > .02)
    lat = s*(half if rad is None else 1)
    if rad is None: m &= cap & (((XX-p[-1,0])*d1[0]+(YY-p[-1,1])*d1[1] <= .5*np.hypot(*d1)) | (t < .98)); w = lat
    else: w = lat*np.interp(t, *(rad[0], rad[2] if len(rad) > 2 else rad[1]))
    tt = np.clip(t if tmap is None else np.interp(t, *tmap), 0, 1); N, V = tex['a'].shape
    i = (tt*(N-1)).round().astype(int); j = np.clip((w*Q+half*Q).round().astype(int), 0, V-1)
    o = blank(); o[..., :3] = tex['rgb'][i, j]*dim; a = m & (tex['a'][i, j] if rad is None else True)
    if rad is None: a = ndi.binary_opening(a, np.ones((2, 1))) | (a & ndi.binary_dilation(ndi.binary_erosion(a), iterations=2))
    o[..., 3] = 255*a
    if rim is not None: o[edge(a), :3] = rim
    return o
BRAID_L, FAN_L = 66., 30.
ARM = unroll('armF', [(54,28),(62,26.4),(73,24.8),(80,22.8),(88,21.6)], 5, fill=True)
def stampraw(name, pel):
    o = blank(); ys, xs = np.nonzero(Z[name]); o[ys+round(pel[1])-54, xs+round(pel[0])-47, :3] = REF[ys, xs]; o[ys+round(pel[1])-54, xs+round(pel[0])-47, 3] = 255; return o

# ---------- body parts ----------
def ik(a, b, l1, l2):
    d = b-a; L = np.linalg.norm(d); m = min(L, l1+l2-.2); d = d/max(L, .01)
    x = (l1*l1-l2*l2+m*m)/(2*m); h = math.sqrt(max(l1*l1-x*x, 0))
    return a+d*x+h*np.array([d[1], -d[0]]), a+d*m      # knee toward +x

def leg(hip, ankle, foot, dim, soft=(0,0)):
    knee, ankle = ik(hip, ankle, 22, 22); o = blank()
    # foot
    a = math.radians(foot); f = np.array([math.cos(a), math.sin(a)]); dn = np.array([-f[1], f[0]])
    heel = ankle+dn*2.6-f*1.4; toe = ankle+dn*3.3+f*8.6
    m, t, s, nx, ny = tube(spline([ankle-(ankle-knee)*-.12, heel, (heel+toe)/2-dn*.8, toe], 24), np.interp(np.linspace(0,1,24), [0,.35,.7,1], [2.9,2.9,2.7,2.0]))
    over(o, ink(m, light(nx, ny)*.85, SKIN, dim=dim))
    o[m & ~edge(m) & (t > .84), :3] = RED[3-dim]                         # alta on her toes
    sh = (ankle-knee)/22; m, t, s, nx, ny = tube(np.linspace(ankle-sh*9, ankle+sh, 12), np.linspace(4.2, 2.9, 12))
    over(o, ink(m, light(nx, ny)*.9, SKIN, dim=dim))
    al = (XX-ankle[0])*sh[0]+(YY-ankle[1])*sh[1]; m, t, s, nx, ny = tube(np.linspace(ankle-sh*2.6, ankle-sh*1.2, 4), [3.6]*4); m &= (al > -3.4) & (al < -.6)
    over(o, ink(m, light(nx, ny)+.2, GOLD, dim=dim))
    la = (XX-ankle[0])*sh[1]-(YY-ankle[1])*sh[0]                          # ankle bells: two strings of beads
    for q in (1.4, 4.4): b = (abs(al+q) < .55) & (abs(la) < 4.2); o[b] = [*GOLD[1], 255]; o[b & ((la+q).round().astype(int) % 2 == 0)] = [*GOLD[5-dim], 255]
    # dhoti trouser: baggy volume gathered at the ankle
    end = ankle-sh*8.6; sh_ = sh
    sag = np.array([.8*soft[0], .7*soft[1]])
    path = spline([hip, (hip+knee)/2, knee-(knee-(hip+end)/2)*.10, (knee+end)/2-(sh[[1,0]]*[1,-1])*-.6+sag, end], 46)
    r = np.interp(np.linspace(0,1,46), [0,.22,.5,.76,.91,1], [7.0,8.8,9.3,9.4,7.6,4.2])
    m, t, s, nx, ny = tube(path, np.interp(np.linspace(0,1,46), [0,.22,.5,.76,.91,1], [6.6,8.4,8.9+.5*soft[1],9.2+.9*soft[1],7.4+.6*soft[1],3.9]))
    low = np.clip((t-.38)/.4, 0, 1)                                     # folds gather toward the ankle
    sh = .40+.44*light(nx, ny)-.20*low+.13*np.sin(5.2*s-6*t+1.2)*(1-low*.4)+low*.17*np.sin(9*s*(1.25-.5*t)+7*t)
    over(o, ink(m, sh-.06*dim, BLUE, dim=dim))
    past = np.roll(m, (-round(sh_[1]*3.4), -round(sh_[0]*3.4)), (0, 1)); hem = m & ~edge(m) & ~past & (t > .8) & (np.hypot(XX-end[0], YY-end[1]) < 7.5); o[hem, :3] = GOLD[np.clip((3.2+1.2*nx-dim).round().astype(int), 1, 4)][hem]      # gold hem
    return o

def arm(sh, up, bend, wrist, dim, sleeve):
    v = lambda d: np.array([math.sin(math.radians(d)), math.cos(math.radians(d))])
    el = sh+v(up)*13.5; wr = el+v(up+bend)*12; hd = wr+v(up+bend+wrist)*3.4; o = blank()
    def seg(p, r, ramp, k=1., b=0.):
        n = 16; m, t, s, nx, ny = tube(np.linspace(p[0], p[1], n), np.linspace(*r, n)); over(o, ink(m, light(nx, ny)*k+b, ramp, dim=dim))
    def band(c, d, hw, r):
        al = (XX-c[0])*d[0]+(YY-c[1])*d[1]; la = (XX-c[0])*d[1]-(YY-c[1])*d[0]; m = (abs(al) <= hw)&(abs(la) <= r+.3)
        q = np.clip((light(la/r*d[1], -la/r*d[0])*5).round().astype(int)+1-dim, 1, 5); k = blank()
        k[..., :3] = GOLD[q]; k[..., 3] = 255*m; k[m & (abs(la) > r-.7), :3] = GOLD[0]; k[m & (al > hw-.9) & (abs(la) <= r-.7), :3] = GOLD[1]; over(o, k)
    fo = up+bend+wrist; pm = wr+v(fo)*2.2                              # palm, curled fingers, thumb
    parts = [((wr, pm+v(fo)*.8), (2.4, 2.8)), ((pm+v(fo)*.8, pm+v(fo+30)*3.7), (2.5, 1.9)), ((pm+v(fo+80)*1.0, pm+v(fo+48)*3.4), (1.4, 1.1))]
    mm = np.zeros((H, W), bool); sh_ = np.zeros((H, W))
    for q, rr in parts: m, t, s_, nx, ny = tube(np.linspace(*q, 12), np.linspace(*rr, 12)); sh_[m] = light(nx, ny)[m]; mm |= m
    over(o, ink(mm, sh_*.6+.42, SKIN, dim=dim))
    path = [sh, (sh+el)/2, el, (el+wr)/2, wr+v(up+bend)*.8]
    tm = ([0,.20,.25,.33,.72,.77,1],[0,.13,.17,.245,.545,.57,.74]) if sleeve else ([0,.28,.30,.38,.72,.77,1],[.27,.42,.175,.245,.50,.57,.74])
    over(o, wrap(ARM, path, ([0,.28,.5,.65,1],[4.4 if sleeve else 3.9,3.5,3.0,3.0,2.3],[3.4,3.2,3.0,2.8,2.4]), SKIN[0], 1-.10*dim, tm))
    d = v(up+bend); band(wr-d*1.0, d, 1.0, 3.0); band(wr-d*3.6, d, 1.0, 3.2); band(sh+v(up)*(5.4 if sleeve else 6.0), v(up), 1.1, 3.9)
    if sleeve: q = (o[..., 2] > o[..., 0]*1.1) & (o[..., 3] > 0); o[edge(o[..., 3] > 0) & ndi.binary_dilation(q), :3] = BLUE[0]
    return o

GRIP, NOCKS = np.array([87., 21.]), np.array([[67.,-9.5],[75.,53.5]])     # her hand on the bow, and where the string ties on
def bow_cut():
    a = np.dstack([ART, CUT['bow']*255.]); yy, xx = np.mgrid[0:a.shape[0], 0:a.shape[1]].astype(float); xx -= AX; yy -= AY
    for y in range(13, 29):                                            # the grip was hidden by her hand
        c = round(np.interp(y, [13, 28], [85.6, 87]))
        for dx, g in ((-2,0),(-1,2),(0,4),(1,3),(2,0)):
            if not a[y+AY, c+dx+AX, 3]: a[y+AY, c+dx+AX] = [*GOLD[g], 255]
    return a
BOW = bow_cut(); BOW8 = None
def line(o, a, b, col, dots=None):
    n = int(max(abs(b[0]-a[0]), abs(b[1]-a[1])))+1
    for i, (x, y) in enumerate(zip(np.linspace(a[0], b[0], n).round().astype(int), np.linspace(a[1], b[1], n).round().astype(int))):
        if 0 <= x < W and 0 <= y < H: o[y, x] = [*(dots if dots is not None and i % 3 == 2 else col), 255]
STRING = R((120,190,206),(196,236,240),(70,136,158),(244,255,255))
def bow(hand, deg, string=True):
    """The bow in her hand, turned deg clockwise, string slack-straight unless she is shooting."""
    global BOW8
    if BOW8 is None: BOW8 = big(BOW)
    o = blank(); n = nocks(hand, deg)
    if string: line(o, n[0], n[1], STRING[0], STRING[1])
    over(o, stamp(BOW8, GRIP+[AX, AY], hand, deg)); return o
def nocks(hand, deg):
    k = math.radians(deg); return (NOCKS-GRIP)@np.array([[math.cos(k), -math.sin(k)], [math.sin(k), math.cos(k)]]).T+hand
def shot(o, fore, back, deg, string, arrow, spark):
    """String, arrow and flash. string: 1 = pulled to her hand, else sideways wobble of the straight string."""
    N = nocks(fore, deg); tip = fore+[14,-.5]
    if arrow:
        for q in N: line(o, q, back, STRING[0], STRING[1])
        line(o, back+[0,1], tip+[0,1], STRING[2]); line(o, back, tip, STRING[3])
        for d in (-3, 3): line(o, tip-[4,d], tip, STRING[1])
    else: mid = N.mean(0)+[string,0]; line(o, N[0], mid, STRING[0], STRING[1]); line(o, mid, N[1], STRING[0], STRING[1])
    r = [0,3,6,8,5][spark]
    for j in range(8 if spark else 0):
        g = math.pi*j/4+.12; e = tip+r*(1 if j % 2 == 0 else .62)*np.array([math.cos(g), math.sin(g)]); line(o, tip+(e-tip)*(.25 if arrow else .5), e, STRING[1] if j % 2 else STRING[3])
def hand_at(sh, up, bend, wrist):
    v = lambda d: np.array([math.sin(math.radians(d)), math.cos(math.radians(d))]); return sh+v(up)*13.5+v(up+bend)*12+v(up+bend+wrist)*3.4

def quiver_cut():
    """Arrows and quiver mouth from the portrait; the rest of the quiver is hidden by her back."""
    a = STILL.copy(); y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]; r, g, b = a[..., 0], a[..., 1], a[..., 2]
    ok = (a[..., 3] > 0) & (((x > 23) & (x < 35) & (y > 18) & (y < 30)) | ((x > 27) & (x < 37) & (y > 27) & (y < 38)))
    ok &= ~((r > g*1.55) & (b > g*1.0)) & ~(b > r*1.15); a[..., 3] = 255*ndi.binary_opening(ok, np.ones((2,2))); return a
QUIVER = quiver_cut()
def quiver(at_):
    """at_: her near shoulder."""
    o = blank(); at_ = np.round(at_); m, t, s_, nx, ny = tube(np.linspace(at_+[-3,1], at_+[6,19], 20), np.full(20, 3.2)); over(o, ink(m, .35+.3*nx, SKIN))
    ys, xs = np.nonzero(QUIVER[..., 3]); y, x = (ys+at_[1]-35).astype(int), (xs+at_[0]-36).astype(int); ok = (x >= 0)&(x < W)&(y >= 0)&(y < H); o[y[ok], x[ok]] = QUIVER[ys[ok], xs[ok]]; return o

def fan(p, pel, chain):
    """The pleated front of her costume: opens as her knees part, swings with the chain."""
    ap = pel+[1.5,3]; ks = []
    for h, k in ((-3.5,'near'), (3.5,'far')): ks.append(ik(pel+[h,1], pel+p[k][:2], 22, 22)[0]-ap)
    an = sorted(math.degrees(math.atan2(v[0], v[1])) for v in ks); d = chain[-1]-chain[0]; swing = np.clip(.3*math.degrees(math.atan2(d[0], d[1])), -16, 12)
    a0 = np.clip(an[0]*.8, -60, -13)+swing; a1 = np.clip(an[1]*.8, 13, 60)+swing; n = 7 if a1-a0 < 55 else 9
    dx, dy = XX-ap[0], YY-ap[1]; u = (np.degrees(np.arctan2(dx, dy))-a0)/(a1-a0); r = np.hypot(dx, dy); ph = (u*n) % 1
    R1 = FAN_L-2.2*abs(ph-.5); m = (u >= 0) & (u <= 1) & (r < R1) & (dy > 0) & (YY < GROUND-1); o = ink(m, .72-.62*ph+.10*np.sin(u*3.1), RED)
    for lo, hi, b in ((0,5.5,4.4), (7.6,9,3.6)):                       # gold borders
        g = m & ~edge(m) & (r > R1-hi) & (r <= R1-lo); o[g, :3] = GOLD[np.clip((b-2.4*ph[g]).round().astype(int), 1, 4)]
    return o

def braid(c):
    """One long plait with jasmine pinned along it and a gold and crimson tassel."""
    n = 60; c = spline(c, n); m, t, s, nx, ny = tube(c, np.interp(np.linspace(0,1,n), [0,.1,.75,.86,.9,1], [4.6,4.6,3.3,2.2,2.6,3.6]))
    k = (t*11+.55*abs(s)) % 1; o = ink(m, .78-.6*k-.15*s, PINK); o[m & ~edge(m) & (k > .86), :3] = PINK[0]
    q = m & (t > .86); o[q, :3] = GOLD[np.clip((3+1.6*nx).round().astype(int), 1, 4)][q]
    q = m & (t > .92); o[q, :3] = RED[np.clip((2.5+2*np.sin(s*7)).round().astype(int), 1, 4)][q]; o[edge(m) & (t > .86), :3] = GOLD[0]
    for f in np.arange(.06, .84, .13): flower(o, c[int(f*(n-1))])
    return o
def dot(o, at_, c, dx=0, dy=0):
    x, y = round(float(at_[0]))+dx, round(float(at_[1]))+dy
    if 0 <= x < W and 0 <= y < H: o[y, x] = [*c, 255]
def flower(o, at_):
    for a, b, g in ((0,0,2),(1,0,2),(0,1,1),(1,1,1),(-1,0,0),(2,1,0)): dot(o, at_, IVORY[g], a, b)

def ripple(c, amp, ph, k=1.25, fan=0):
    n = 16; c = spline(c, n); u = np.linspace(0, 1, n); d = np.gradient(c, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9
    return c+np.stack([d[:, 1], -d[:, 0]], 1)*(amp*u**.9*np.sin(2*math.pi*k*u-ph)-fan*u**1.7)[:, None]

# ---------- cloth / hair physics ----------
class Chain:
    def __init__(s, L, n, lift=0): s.n, s.l, s.p, s.lift = n, L/(n-1), None, lift
    def step(s, root, wind, ph, dt=1/60):
        if s.p is None: s.p = np.array([root+np.array([-.8, .6])*s.l*i for i in range(s.n)], float); s.q = s.p.copy()
        v = (s.p-s.q)*.90; s.q = s.p.copy(); i = np.arange(s.n)
        f = np.zeros_like(s.p); f[:, 0] = wind[0]; f[:, 1] = 260+wind[1]-s.lift
        a = np.hypot(*wind)*.42+25; f[:, 1] += a*np.sin(ph-i*.95); f[:, 0] += .3*a*np.cos(ph-i*.7)
        s.p = s.p+v+f*dt*dt*2.2
        for _ in range(8):
            s.p[0] = root; d = s.p[1:]-s.p[:-1]; L = np.linalg.norm(d, axis=1)[:, None]+1e-9
            for j in range(s.n-1):
                e = s.p[j+1]-s.p[j]; k = np.linalg.norm(e)+1e-9; e *= (k-s.l)/k
                if j: s.p[j] += e*.5; s.p[j+1] -= e*.5
                else: s.p[1] -= e
        return s.p.copy()

# ---------- poses
# hip: x,y offset (y down) | lean: whole torso, degrees | bend: chest ahead(+)/behind(-) of the hips, px | ext: torso stretch px
# twist: near shoulder forward px | hipt: near hip forward px | tilt: head | hx,hy: head offset
# spin: whole body, degrees forward | shot: string, arrow, spark (see shot())
# near/far: ankle from hip x,y + foot angle | na/fa: upper-arm angle, elbow bend, wrist | wind x,y
KEYS = ('hip','lean','bend','ext','twist','hipt','tilt','head','near','far','na','fa','wind','soft','bow','spin')
def pose(blink=0, shot=None, **k):
    d = dict(hip=(0,0), lean=0, bend=0, ext=0, twist=0, hipt=0, tilt=0, head=(0,0), near=(-7,42,0), far=(10,42,0),
             na=(-40,76,8), fa=(11,30,8), wind=(-270,-10), soft=(0,0), bow=16, spin=0); d.update(k)
    d = {a: np.array(v, float) for a, v in d.items()}; d['blink'] = blink; d['shot'] = shot; return d
BASE = np.array([CX, GROUND-6-42.])

def idle(n=24):
    """A dancer's half-sit, knees turned out and one hand at her waist. Slow breath, head sliding gently side to side."""
    P = []
    for i in range(n):
        a = 2*math.pi*i/n; br = .5-.5*math.cos(a); hx, hy = .7*math.sin(a), 8.6-1.2*br
        P.append(pose(hip=(hx,hy), lean=1.5, ext=.9*br, near=(-14-hx,42-hy,0), far=(15-hx,42-hy,0), head=(1.1*math.sin(a-.5),0),
            na=(-46-2*br,118+3*br,20), fa=(48+2*br,38-3*br,8), bow=10+1.5*math.sin(a), wind=(-115-45*math.sin(a),60), blink=int(i in (15,16))))
    return P

def sprint(n=12):
    foot = np.array([(24,34.5,-18),(11,33.6,0),(-7,37,5),(-26,34,46),(-33,19,84),(-20,9,100),(6,12,50),(23,23,2)], float)
    bob = np.array([5,7.5,4,-1]*2, float)
    cyc = lambda k: CubicSpline(np.arange(9), np.vstack([k, k[:1]]) if k.ndim > 1 else np.append(k, k[0]), bc_type='periodic')
    F, B = cyc(foot), cyc(bob); P = []
    for i in range(n):
        u = 8*i/n; a = 2*math.pi*i/n; c = lambda lag=0: math.cos(a-.25-lag); d = lambda lag=0: math.cos(2*(a-2*math.pi*3/8)-lag)   # d peaks in flight
        P.append(pose(hip=(3+1.2*d(1.2),float(B(u%8))), lean=19-4*d(.3), bend=2.5+3*d(.9), ext=1.7*d(.2), twist=-3.2*c(.15), hipt=2.6*c(),
            tilt=-2-6*d(1.3), head=(.8*d(1.6),-.9*d(1.1)), near=F(u%8), far=F((u+4)%8),
            na=(-10-62*c(.2),84-30*c(.75),8+26*math.sin(a-.9)), fa=(16+40*c(.2),62+16*c(.75),6-12*math.sin(a-.9)), bow=30-8*c(.3), wind=(-1000,-60+260*d(2.4))))
    return P

def jump(n=18):
    """A running leap: coil, drive off the back leg with the front knee high, curl over the top, reach, land in a lunge.
    Feet are given from the standing hip (x, y, foot angle); y 42 is the ground."""
    stand = standing()
    K = [(-1, stand),
      (.9,  pose(hip=(0,10),  near=(-11,41,8),  far=(12,42,0),  lean=20, bend=5,  ext=-1.5, tilt=-7, twist=-2, na=(-62,48,14), fa=(-34,62,14), wind=(-330,-200))),
      (2.3, pose(hip=(7,-1),  near=(-14,38,48), far=(18,26,24), lean=15, bend=-4, ext=2.5,tilt=4,  twist=-1, na=(-52,22,-16), fa=(44,52,-10), wind=(-450,300))),
      (4,   pose(hip=(7,-7),  near=(-16,34,78), far=(21,12,32), lean=4,  bend=-8, ext=3,  tilt=9,  twist=-3, hipt=-2, na=(-40,10,-16), fa=(62,38,-6), wind=(-480,520))),
      (6,   pose(hip=(6,-8),  near=(-20,28,86), far=(23,7,30),  lean=10, bend=-5, ext=2,  tilt=5,  twist=-3, hipt=-2, na=(-52,18,-4), fa=(64,36,0), wind=(-600,260))),
      (8,   pose(hip=(4,-9),  near=(-17,11,98), far=(22,8,20),  lean=33, bend=8,  ext=-2, tilt=-9, twist=-1, hipt=-1, head=(1,1), na=(-78,34,16), fa=(44,52,14), wind=(-760,-60))),
      (10,  pose(hip=(4,-8),  near=(-15,26,66), far=(23,14,14), lean=17, bend=1,  ext=0,  tilt=-7, twist=0,  hipt=-1, na=(-104,18,28), fa=(66,30,10), wind=(-1000,-330))),
      (12,  pose(hip=(4,-5),  near=(-11,37,48), far=(22,27,2),  lean=9,  bend=-4, ext=2.5,tilt=-6, twist=1,  na=(-116,16,30), fa=(76,22,10), wind=(-1050,-480))),
      (13,  pose(hip=(4,1),   near=(-13,38,36), far=(21,37,-8), lean=13, bend=-2, ext=1.5,tilt=-7, twist=1,  na=(-102,24,24), fa=(66,30,10), wind=(-900,-380))),
      (14.2,pose(hip=(6,16),  near=(-19,37,40), far=(20,42,0),  lean=27, bend=6,  ext=-2, tilt=-11, twist=2, head=(1,2), na=(-66,46,-16), fa=(24,72,-20), wind=(-420,160))),
      (15.6,pose(hip=(4,9),   near=(-15,40,16), far=(16,42,0),  lean=16, bend=2,  ext=-.5,tilt=-2, twist=1,  na=(-50,58,-8), fa=(10,56,-8), wind=(-260,60))),
      (17,  pose(hip=(0,6), near=(-14,42,0),   far=(15,42,0),  lean=3,  bend=-2, ext=1.4,tilt=3,  na=(-46,104,16), fa=(38,38,8), bow=12, wind=(-200,10))),
      (18,  stand)]
    return keyed(K, n)

def standing(i=0):
    """An idle pose with its feet given from the standing hip, for keyed()."""
    I = idle()[i]; return {**I, 'near': I['near']+np.append(I['hip'], 0), 'far': I['far']+np.append(I['hip'], 0)}

def keyed(K, n, lag=dict(na=.35, fa=.35, tilt=.5, head=.4, bend=.25)):     # lag: follow-through
    t = np.array([k for k, _ in K]); C = {a: PchipInterpolator(t, np.array([q[a] for _, q in K])) for a in KEYS}; P = []
    for i in range(n):
        q = {a: C[a](np.clip(i-lag.get(a, 0), t[0], t[-1])) for a in KEYS}
        q['near'] = q['near']-np.append(q['hip'], 0); q['far'] = q['far']-np.append(q['hip'], 0); P.append(pose(**q))
    return P

# string, arrow, spark per frame
SHOTS = [(1,1,1), (1,1,3), (-2,0,4), (2,0,2), (-1,0,0), (1,0,0), (0,0,0), (0,0,0)]
def shoot():
    """Feet planted wide, draw, loose, and settle back to idle."""
    A = dict(hip=(0,6), near=(-16,42,0), far=(17,42,0), bow=0, wind=(-420,-20))
    K = [(0, pose(**A, lean=3, na=(-98,186,0), fa=(93,-3,0))), (1, pose(**A, lean=1, ext=1, na=(-104,197,0), fa=(94,-3,0))),
         (2, pose(**A, lean=-3, na=(-112,160,-10), fa=(97,-5,0))), (4, pose(**A, lean=0, na=(-104,140,0), fa=(93,-2,0))), (8, standing())]
    P = keyed(K, len(SHOTS), {})
    for p, q in zip(P, SHOTS): p['shot'] = q
    return P

def dash(n=5):
    """Low lunge, everything streaming behind her. Covers the quarter second the dash lasts."""
    A = dict(hip=(1,13), lean=26, bend=2, ext=1, tilt=-18, far=(26,42,0), na=(-84,14,0), fa=(66,26,0), bow=44)
    return keyed([(-1, pose(hip=(3,5), lean=19, near=(-16,41,20), far=(20,38,-6), wind=(-1000,0))), (.6, pose(**A, near=(-34,37,50), wind=(-1900,-150))),
        (3, pose(**{**A, 'hip': (2,14)}, near=(-33,37,52), wind=(-1900,-60))), (5, pose(hip=(4,8), lean=24, tilt=-8, near=(-28,38,40), far=(20,42,0), wind=(-1200,-100)))], n, {})

def turn(n=3):
    """Heel dug in, weight thrown back, braid carrying on without her."""
    A = dict(hip=(-3,9), lean=-15, bend=-2, tilt=12, near=(-13,42,0), far=(22,41,-16), fa=(62,30,0), bow=20)
    return keyed([(0, pose(**{**A, 'lean': -8, 'hip': (0,7)}, na=(-60,50,0), wind=(-200,-200))), (1, pose(**A, na=(-74,40,0), wind=(700,-200))), (2, pose(**A, na=(-60,60,0), wind=(900,-100)))], n, {})

def hurt(n=10):
    """Knocked back, then down to one knee with her head bowed. The last frame is held."""
    K = [(-1, standing()), (.6, pose(hip=(-4,5), lean=-17, bend=-5, tilt=-34, near=(-17,42,0), far=(17,40,-14), na=(-96,-20,0), fa=(98,20,0), bow=-14, wind=(500,-300))),
         (2.6, pose(hip=(-5,9), lean=-6, tilt=10, near=(-22,41,14), far=(15,42,0), na=(-60,50,0), fa=(62,30,0), bow=8, wind=(200,0))),
         (5.5, pose(hip=(-3,14), lean=18, bend=4, tilt=40, head=(3,2), near=(-27,39,78), far=(15,42,0), na=(6,20,0), fa=(36,30,0), bow=44, wind=(-420,0))),
         (7, pose(hip=(-3,16), lean=30, bend=6, tilt=66, head=(5,4), near=(-27,39,80), far=(15,42,0), na=(10,14,0), fa=(26,26,0), bow=74, wind=(-420,0))),
         (9, pose(hip=(-3,15), lean=28, bend=6, tilt=62, head=(5,4), near=(-27,39,80), far=(15,42,0), na=(8,16,0), fa=(26,26,0), bow=72, wind=(-420,0)))]
    P = keyed(K, n)
    for p in P[6:]: p['blink'] = 1
    return P

def summersault(way, n=10):
    """Tuck and roll once in the air. way: 1 forward, -1 back. Ends in the falling pose, which is held until she lands."""
    fly = dict(far=(18,36,14), near=(-12,38,40)); fwd = way > 0; w = (-650*way,-100)
    tuck = dict(hip=(0,0), lean=34 if fwd else 14, bend=7 if fwd else 2, tilt=30 if fwd else -20, near=(6,21,30), far=(12,19,20), na=(26,62,0), fa=(46,56,0), bow=24, wind=w)
    end = pose(hip=(4,-5), near=(-11,37,48), far=(22,27,2), lean=9, bend=-4, ext=2, tilt=-6, na=(-100,16,20), fa=(76,22,10), spin=360*way, wind=(-600,-420))
    return keyed([(-1, pose(hip=(4,0), **fly, lean=12 if fwd else -10, bend=-3, ext=2, na=(-70,20,0), fa=(80,20,0), wind=w)),
        (1.6, pose(**tuck, spin=80*way)), (5.6, pose(**tuck, spin=265*way)), (8, end), (9, end)], n, {})

def skeleton(p):
    pel = BASE+p['hip']; L, B, E = float(p['lean']), .3*float(p['bend']), float(p['ext'])
    def at(r): x, y = spine(r[1], L, B, E); return pel+[r[0]-47+x, y]
    neck = at(NECK)+p['head']*[.25,1]; k = math.tan(math.radians(.3*float(p['tilt'])))
    hd = lambda r: neck+[r[0]-47+k*(17-r[1]), r[1]-24-LIFT]
    return pel, at, neck, hd

def draw(p, ch):
    pel, at, neck, hd = skeleton(p); o = blank(); tw, ht = float(p['twist']), float(p['hipt']); sh = p['shot']
    over(o, braid(ch['hair'])); over(o, quiver(at((38.5,28))))
    sy = .25*abs(tw)+.45*p['soft'][1]; fs, ns = at((55,30.5))+[-tw,sy], at((41,30))+[tw,sy]
    over(o, bow(hand_at(fs, *p['fa']), float(p['bow']), sh is None)); over(o, arm(fs, *p['fa'], 1, True))
    over(o, leg(pel+[3.5-ht,1], pel+p['far'][:2], p['far'][2], 1, p['soft']))
    over(o, leg(pel+[-3.5+ht,1], pel+p['near'][:2], p['near'][2], 0, p['soft']))
    over(o, fan(p, pel, ch['fan'])); over(o, stampraw('wrapF', pel)); over(o, stampraw('wrap', pel))
    chest = bend_stamp(TORSO, pel, float(p['lean']), .3*float(p['bend']), float(p['ext']))
    top = tilt_stamp(BLINK if p['blink'] else HEAD, neck, .3*float(p['tilt']))
    m, t, s, nx, ny = tube(spline([at((46.5,29)), at((46.3,26)), (at((46.3,26))+hd((44.6,20)))/2, hd((44.6,19))], 24), np.interp(np.linspace(0,1,24), [0,.35,1], [4.8,3.9,3.5]))
    n = ink(m, .62+.30*nx, SKIN); jaw = top[..., 3] > 0
    shade = m & ~edge(m) & (np.roll(jaw, 1, 0) | np.roll(jaw, 2, 0) | (np.roll(jaw, 3, 0) & (nx < 0))); n[shade, :3] = SKIN[1]      # shadow under the jaw
    over(o, n); over(o, chest); over(o, top)
    sx, sy = p['soft']                                                    # earring and necklace pendant
    for r, g in enumerate((3,4,3,4,2)):
        x, y = hd((39.5, 16.4+r)); a, b = round(y), round(x+.45*sx*r/2)
        o[a, b] = [*GOLD[g], 255]; o[a, b+1] = [*GOLD[max(g-2, 0)], 255]
    for r in ((35,6),(33.5,8.5),(33,11),(33.5,13.5),(34.5,16),(36,18.5)): flower(o, hd(r))      # jasmine behind the crown
    for x, y, g in ((41,3,3),(42,2,4),(43,3,3),(44,3,2),(45,4,4),(46,5,3),(47,6,4)): dot(o, hd((x,y)), GOLD[1], 0, 1); dot(o, hd((x,y)), GOLD[g])
    for y in (33, 35, 37): dot(o, at((47,y)), GOLD[4 if y % 4 == 1 else 3])                # long necklace, ruby at the end
    dot(o, at((46,38)), GOLD[3]); dot(o, at((48,38)), GOLD[3]); dot(o, at((47,39)), RED[4])
    if sh: shot(o, hand_at(fs, *p['fa']), hand_at(ns, *p['na']), float(p['bow']), *sh)
    over(o, arm(ns, *p['na'], 0, True))
    a = o[..., 3] > 0; lab, n = ndi.label(a, np.ones((3,3)))
    if n > 1 and not sh:
        sz = ndi.sum(a, lab, range(1, n+1)); o[a & (lab != 1+int(np.argmax(sz)))] = 0
    if not p['spin']: o[GROUND+2:] = 0                                    # nothing sinks into the floor
    if p['spin'] % 360: c = pel+[5,-10]; o = stamp(big(o), c, c, float(p['spin']))
    return o

def render(poses, fps, loop, lead=None, settle=None):
    first = None; ch = {'hair': Chain(BRAID_L, 8), 'fan': Chain(FAN_L, 5)}
    sub = max(1, round(60/fps)); n = len(poses); frames = []; warm = lead or poses
    seq = warm*(math.ceil(150/(len(warm)*sub))+1 if loop else 2)+poses; start = len(seq)-n
    for k, p in enumerate(seq):
        q = seq[k-1] if k else p
        for j in range(sub):
            f = (j+1)/sub; mix = {a: q[a]*(1-f)+p[a]*f for a in KEYS}; pel, at, neck, hd = skeleton(mix); r = math.radians(float(mix['spin'])); x, y = mix['wind']+[0,260]
            w = np.array([math.cos(r)*x+math.sin(r)*y, math.cos(r)*y-math.sin(r)*x-260])      # wind and gravity as she feels them mid-roll
            cyc = 2*math.pi*((k-start)*sub+j+1)/(n*sub) if loop else 2*math.pi*((k-start)*sub+j+1-(n+1)*sub)/60
            got = {'hair': ch['hair'].step(hd((35,17)), w*[.55,1], cyc), 'fan': ch['fan'].step(pel+[1.5,3], w*[.32,.5], cyc+1)}
        if k < start: continue
        left = n-(k-start)
        if settle is not None and left <= 4:                 # ease the cloth into idle's first frame
            f = (.3, .6, .85, 1)[4-left]; mv = lambda g, q0: g[0]+(g-g[0])*(1-f)+(q0-q0[0])*f
            got = {a: mv(v, settle[a]) for a, v in got.items()}
        if first is None: first = got
        frames.append(draw(p, {'hair': ripple(got['hair'], 1. if loop else .7, cyc, .9), 'fan': got['fan']}))
    return frames, first

ANIMS = {'Idle': (idle(), 12, True), 'Sprint': (sprint(), 20, True), 'Jump': (jump(), 18, False), 'Attack': (shoot(), 20, False), 'Dash': (dash(), 20, False), 'Turn': (turn(), 20, False),
         'Hurt': (hurt(), 14, False), 'JumpSummersaultForward': (summersault(1), 20, False), 'JumpSummersaultBackward': (summersault(-1), 20, False)}
JUMP_PARTS = {'JumpStart': [0,2], 'JumpRise': [3,6], 'JumpApex': [7,9], 'JumpFall': [10,12], 'JumpLand': [13,17]}   # first, last
COLS = 12

def main():
    import shutil
    with ProcessPoolExecutor() as pool:
        rest = pool.submit(render, *ANIMS['Idle']).result()             # cloth at rest, for jump and attack to settle into
        jobs = {k: pool.submit(render, p, fps, loop, None if loop else sprint() if k in ('Dash', 'Turn') else idle(), rest[1] if k in ('Jump', 'Attack') else None)
                for k, (p, fps, loop) in ANIMS.items() if k != 'Idle'}
        out = {k: rest[0] if k == 'Idle' else jobs[k].result()[0] for k in ANIMS}
    # one shared palette, so colours never flicker between frames
    px = np.concatenate([f[f[..., 3] > 0][:, :3] for v in out.values() for f in v]).astype(np.uint8)
    pal = Image.fromarray(px[::7].reshape(1, -1, 3)).quantize(160, method=Image.Quantize.MEDIANCUT, dither=0)
    keep = np.vstack([SKIN, GOLD, PINK, BLUE, RED, IVORY, EYE, STRING]).astype(np.uint8); raw = np.array(pal.getpalette()[:480], np.uint8).reshape(-1, 3)
    raw = np.vstack([raw, keep]); pal = Image.new('P', (1, 1)); pal.putpalette(np.vstack([raw, np.repeat(raw[-1:], 256-len(raw), 0)]).tobytes())
    rows = sum(math.ceil(len(v)/COLS) for v in out.values()); sheet = Image.new('RGBA', (W*COLS, H*rows)); row = 0
    meta = {'frames': {}, 'meta': {'app': 'build_kaveri.py', 'image': 'Kaveri_Sheet.png', 'format': 'RGBA8888', 'scale': '1', 'size': {'w': W*COLS, 'h': H*rows}}}
    for name, fr in out.items():
        d = f'{OUT}/Frames/{name}'; os.makedirs(d, exist_ok=True); prev = []; strip = Image.new('RGBA', (W*len(fr), H))
        for old in os.listdir(d):
            if old.startswith(f'Kaveri_{name}_') and old.endswith('.png'): os.remove(f'{d}/{old}')
        for i, f in enumerate(fr):
            rgb = Image.fromarray(f[..., :3].astype(np.uint8)).quantize(palette=pal, dither=0).convert('RGB')
            im = np.dstack([np.asarray(rgb), f[..., 3].astype(np.uint8)]); im[im[..., 3] == 0] = 0; im = Image.fromarray(im)
            im.save(f'{d}/Kaveri_{name}_{i:02d}.png'); x, y = (i % COLS)*W, (row+i//COLS)*H
            sheet.paste(im, (x, y)); strip.paste(im, (i*W, 0))
            meta['frames'][f'Kaveri_{name}_{i:02d}'] = dict(frame=dict(x=x,y=y,w=W,h=H), rotated=False, trimmed=False, spriteSourceSize=dict(x=0,y=0,w=W,h=H),
                sourceSize=dict(w=W,h=H), pivot=dict(x=CX/W, y=GROUND/H))
            lift = 0
            if name == 'Jump' and 2 < i < 13: q = (i-2)/11; lift = round(150*q*(1-q))      # preview only: show the arc
            if 'Summersault' in name: q = (i+1)/(len(fr)+1); lift = round(150*q*(1-q))
            bg = Image.new('RGBA', (W, H+40), (44,56,64,255)); bg.paste((96,84,66,255), (0,GROUND+40,W,H+40)); bg.alpha_composite(im, (0, 40-lift)); prev.append(bg.convert('RGB').resize((W*3, (H+40)*3), 0))
        row += math.ceil(len(fr)/COLS); strip.save(f'{OUT}/Kaveri_{name}.png'); t = [round(1000/ANIMS[name][1])]*len(prev)
        if not ANIMS[name][2]: t[-1] = 500
        prev[0].save(f'{OUT}/Preview_{name}.gif', save_all=True, append_images=prev[1:], duration=t, loop=0, disposal=1)
    sheet.save(f'{OUT}/Kaveri_Sheet.png'); json.dump(meta, open(f'{OUT}/Kaveri_Sheet.paper2dsprites', 'w'), indent=1)
    json.dump({'cell': [W, H], 'pivot_px': [CX, GROUND], 'animations': {k: dict(frames=len(p), fps=f, loop=l) for k, (p, f, l) in ANIMS.items()}, 'jump_parts_first_last': JUMP_PARTS}, open(f'{OUT}/Kaveri_Animations.json', 'w'), indent=1)

if __name__ == '__main__': main()
