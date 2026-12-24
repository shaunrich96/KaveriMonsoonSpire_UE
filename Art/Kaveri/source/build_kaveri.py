#!/usr/bin/env python3
"""Builds Kaveri's sprites. One jointed figure, cut from figure.png, is posed for every frame, so she never changes shape. Needs numpy, scipy and pillow.
Usage: python build_kaveri.py   (writes to the folder above this one; name moves to build only those into a test folder: python build_kaveri.py /tmp/out Sprint Jump)"""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator, CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
W, H, GROUND, CX = 160, 144, 138, 84
YY, XX = np.mgrid[0:H, 0:W].astype(float)
R = lambda *c: np.array(c, float)
# matched to figure.png, dark to light
BLUE = R((18,24,52),(28,52,106),(36,74,144),(46,100,184),(60,126,216),(100,160,234))
SKIN = R((56,28,22),(112,66,42),(156,94,60),(192,118,74),(210,138,88),(230,160,112))
GOLD = R((78,44,20),(150,92,40),(206,134,56),(248,184,76),(255,214,100),(255,238,172))
PINK = R((50,12,30),(98,26,54),(142,40,76),(194,52,98),(230,76,124),(250,112,142))
LEATHER = R((36,20,18),(70,42,32),(98,62,44),(124,80,56),(146,98,68),(164,114,82))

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
    pad = float(np.max(rad))+2; x0, x1 = np.clip([path[:, 0].min()-pad, path[:, 0].max()+pad+1], 0, W).astype(int); y0, y1 = np.clip([path[:, 1].min()-pad, path[:, 1].max()+pad+1], 0, H).astype(int)
    full = [np.zeros((H, W), bool)]+[np.zeros((H, W)) for _ in range(4)]
    if x1 <= x0 or y1 <= y0: return full
    box = np.s_[y0:y1, x0:x1]; dx = XX[box][..., None]-path[:, 0]; dy = YY[box][..., None]-path[:, 1]
    q = np.hypot(dx, dy)/np.maximum(rad, .01)
    k = q.argmin(-1); t = k/(len(path)-1)
    take = lambda v: np.take_along_axis(v, k[..., None], -1)[..., 0]
    ddx, ddy, r = take(dx), take(dy), np.maximum(rad[k], .01)
    s = (ddx*tan[k, 1]-ddy*tan[k, 0])/r
    for a, v in zip(full, (take(q) <= 1, t, s, ddx/r, ddy/r)): a[box] = v
    return full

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

# ---------- her bow, from the bow-shot art ----------
ART = np.asarray(Image.open(os.path.join(HERE, 'reference_full.png')).convert('RGB')).astype(float); AX, AY = 3, 14
CUT = np.load(os.path.join(HERE, 'reference_full_parts.npz'))

# ---------- pieces of the standing figure. Its pixel (x, y) is (x-39, y-37) in rig coordinates ----------
FIGURE = np.asarray(Image.open(os.path.join(HERE, 'figure.png'))).astype(float)
def piece(pts):
    m = Image.new('1', (W, H)); ImageDraw.Draw(m).polygon(pts, fill=1); a = FIGURE.copy(); a[~np.asarray(m)] = 0; return a[37:, 39:]
HEAD = piece([(72,48),(76,41),(80,38),(88,38),(93,40),(96,45),(96,52),(93,54),(92,59),(90,61),(82,61),(80,60),(78,58),(76,55),(71,53)])
TORSO = piece([(80,62),(90,62),(93,65),(94,69),(94,74),(91,77),(91,83),(92,86),(90,89),(85,88),(77,85),(80,82),(80,77),(77,74),(77,71),(80,69),(80,65)])
HIPS = piece([(76,85),(92,85),(94,90),(95,97),(84,97),(74,96),(75,90)])
DRAPE = piece([(76,87),(84,87),(85,93),(79,101),(74,107),(69,107),(69,103),(73,96)])
SASH = piece([(86,89),(91,89),(91,105),(89,108),(87,107),(86,103)])
for i in range(24):                                                    # strap that carries the bow
    x, y = round(39+i*.62), round(27+i*.74)
    if TORSO[y, x, 3] and y < 47: TORSO[y, x, :3] = LEATHER[2]; TORSO[y, x+1, :3] = LEATHER[1]
for y, x in zip(*np.nonzero(edge(TORSO[..., 3] > 0))):                 # her arm used to cover this side
    if x < 41 and y > 32: TORSO[y, x, :3] = BLUE[0] if y < 41 else SKIN[1]
BLINK = HEAD.copy()
for x in range(45, 50): BLINK[14:16, x, :3] = SKIN[3]; BLINK[16, x, :3] = SKIN[0]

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

HAIR_L, SCARF_L, HANG = 46., 45., 22.
def stampraw(src, pel, chain=None):
    """Stamp a piece at the hips. chain: lets it hang and swing, row by row."""
    o = blank(); ys, xs = np.nonzero(src[..., 3]); dx = 0
    if chain is not None: c = chain-chain[0]; dx = np.interp(ys-50, np.linspace(0, HANG, len(c)), c[:, 0]).round().astype(int)
    y, x = ys+round(pel[1])-54, xs+round(pel[0])-47+dx; ok = (y >= 0)&(y < H)&(x >= 0)&(x < W); o[y[ok], x[ok]] = src[ys[ok], xs[ok]]; return o

# ---------- body parts ----------
def ik(a, b, l1, l2):
    d = b-a; L = np.linalg.norm(d); m = min(L, l1+l2-.2); d = d/max(L, .01)
    x = (l1*l1-l2*l2+m*m)/(2*m); h = math.sqrt(max(l1*l1-x*x, 0))
    return a+d*x+h*np.array([d[1], -d[0]]), a+d*m      # knee toward +x

def leg(hip, ankle, foot, dim, soft=(0,0)):
    knee, ankle = ik(hip, ankle, 21.6, 21.6); o = blank()
    # foot
    a = math.radians(foot); f = np.array([math.cos(a), math.sin(a)]); dn = np.array([-f[1], f[0]])
    heel = ankle+dn*2.6-f*1.4; toe = ankle+dn*3.3+f*8.6
    m, t, s, nx, ny = tube(spline([ankle-(ankle-knee)*-.12, heel, (heel+toe)/2-dn*.8, toe], 24), np.interp(np.linspace(0,1,24), [0,.35,.7,1], [2.9,2.9,2.7,2.0]))
    over(o, ink(m, light(nx, ny)*.85, SKIN, dim=dim))
    sh = (ankle-knee)/22; m, t, s, nx, ny = tube(np.linspace(ankle-sh*9, ankle+sh, 12), np.linspace(4.2, 2.9, 12))
    over(o, ink(m, light(nx, ny)*.9, SKIN, dim=dim))
    al = (XX-ankle[0])*sh[0]+(YY-ankle[1])*sh[1]; m, t, s, nx, ny = tube(np.linspace(ankle-sh*2.6, ankle-sh*1.2, 4), [3.6]*4); m &= (al > -3.4) & (al < -.6)
    over(o, ink(m, light(nx, ny)+.2, GOLD, dim=dim))
    # trouser: baggy, gathered at the ankle
    end = ankle-sh*8.6; sh_ = sh
    sag = np.array([.8*soft[0], .7*soft[1]])
    path = spline([hip, (hip+knee)/2, knee-(knee-(hip+end)/2)*.10, (knee+end)/2-(sh[[1,0]]*[1,-1])*-.6+sag, end], 46)
    m, t, s, nx, ny = tube(path, np.interp(np.linspace(0,1,46), [0,.22,.5,.76,.91,1], [6.6,8.4,8.9+.5*soft[1],9.2+.9*soft[1],7.4+.6*soft[1],3.9]))
    low = np.clip((t-.38)/.4, 0, 1)                                     # folds gather toward the ankle
    sh = .40+.44*light(nx, ny)-.20*low+.13*np.sin(5.2*s-6*t+1.2)*(1-low*.4)+low*.17*np.sin(9*s*(1.25-.5*t)+7*t)
    over(o, ink(m, sh-.06*dim, BLUE, dim=dim))
    past = np.roll(m, (-round(sh_[1]*3.4), -round(sh_[0]*3.4)), (0, 1)); hem = m & ~edge(m) & ~past & (t > .8) & (np.hypot(XX-end[0], YY-end[1]) < 7.5); o[hem, :3] = GOLD[np.clip((3.2+1.2*nx-dim).round().astype(int), 1, 4)][hem]      # gold hem
    return o

def arm(sh, up, bend, wrist, dim, short=1):
    v = lambda d: np.array([math.sin(math.radians(d)), math.cos(math.radians(d))])
    el = sh+v(up)*13.5*short; wr = el+v(up+bend)*12; o = blank()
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
    seg((sh, el), (3.5, 2.7), SKIN); seg((el, wr+v(up+bend)*.8), (2.7, 2.1), SKIN)
    d = v(up+bend); band(sh+v(up)*7, v(up), .9, 3.1)                   # armlet, two bangles
    band(wr-d*.8, d, .9, 2.9); band(wr-d*3.2, d, .9, 2.9)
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
def hand_at(sh, up, bend, wrist, short=1):
    v = lambda d: np.array([math.sin(math.radians(d)), math.cos(math.radians(d))]); return sh+v(up)*13.5*short+v(up+bend)*12+v(up+bend+wrist)*3.4

def cloth(chain, w0, w1, dim=0, side=1, tip=.80):
    n = 60; p = spline(chain, n); u = np.linspace(0, 1, n)
    m, t, s, nx, ny = tube(p, np.interp(u, [0,.3,.8,1], [w0,(w0+w1)/2,w1,w1*1.3]))
    d = p[-1]-p[-5]; d /= np.linalg.norm(d); al = (XX-p[-1, 0])*d[0]+(YY-p[-1, 1])*d[1]
    m &= (t < .97) | (al <= 2.4*abs(s)-1+1.2*s*side)                  # swallowtail
    o = ink(m, .50+.20*np.sin(8*t+1.2*s)-.16*s*side+.14*np.sin(5.5*s+5*t), BLUE, dim=dim); rim = edge(m)
    g = m & ~rim & (s*side > .50); o[g, :3] = GOLD[3-dim]; o[g & (np.sin(26*t) > .75), :3] = GOLD[4-dim]
    b = m & ~rim & (t > tip-.09) & (t < tip-.04); o[b, :3] = GOLD[2]
    e = m & ~rim & (t > tip); o[e, :3] = GOLD[2]
    o[e & ((XX+2*YY).astype(int) % 5 == 0), :3] = BLUE[2]; o[e & ((XX+2*YY).astype(int) % 5 == 2), :3] = GOLD[3]
    return o

# hair locks: root on the head (reference coords), length, width, brightness
# (root, length, width, brightness, phase, fan)
LOCKS = [((38,20),34,4.4,-.30,.0,-11),((37,18),45,5.0,-.20,.35,-6),((36,16),54,5.2,-.06,.6,-1),((37,8),37,4.0,.04,1.7,12),((36,13),47,5.2,.05,.9,4),((37,10),55,5.0,.15,1.2,8)]
def hair(c):
    """Loose locks that share one physics chain, fanned out and curling at the tips like the still."""
    c = spline(c, 40); chains = []
    for root, L, w, b, ph, fan in LOCKS:
        k = c[:max(8, int(40*L/58))]-c[0]; d = np.gradient(k, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]+1e-9; u = np.linspace(0, 1, len(k))
        chains.append((k+c[0]+(np.array(root)-[39,14])*.8+np.stack([d[:, 1], -d[:, 0]], 1)*(-.95*fan*u**1.2+u**.8*(3.6*np.sin(6.8*u-1.1+.5*ph)+2.2*u*np.sin(10*u+2.4*ph)))[:, None])[::3])
    o = blank(); un = np.zeros((H, W), bool)
    for (root, L, w, b, ph, fan), c in zip(LOCKS, chains):
        n = 70; u = np.linspace(0, 1, n); p = spline(c, n)
        m, t, s, nx, ny = tube(p, np.interp(u, [0,.2,.55,.8,.93,1], [w,w*1.1,w*.95,w*.62,w*.34,.9]))
        sh = .45+b-.26*s-.10*t+.10*np.sin(3.4*s+3*t+ph)+.12*np.sin(8*t+ph)*(1-abs(s))
        k = ink(m, sh, PINK, outline=False); under = edge(m) & un & (t > .30) & (s < 0); k[under, :3] = PINK[1]
        over(o, k); un |= m
    un = ndi.binary_closing(un, iterations=1) & (o[..., 3] > 0); o[edge(un), :3] = PINK[0]; return o

def dot(o, at_, c):
    x, y = round(float(at_[0])), round(float(at_[1]))
    if 0 <= x < W and 0 <= y < H: o[y, x] = [*c, 255]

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
            s.p[0] = root
            for j in range(s.n-1):
                e = s.p[j+1]-s.p[j]; k = np.linalg.norm(e)+1e-9; e *= (k-s.l)/k
                if j: s.p[j] += e*.5; s.p[j+1] -= e*.5
                else: s.p[1] -= e
        return s.p.copy()

# ---------- poses
# hip: x,y offset (y down) | lean: whole torso, degrees | bend: chest ahead(+)/behind(-) of the hips, px | ext: torso stretch px
# twist: near shoulder forward px | hipt: near hip forward px | tilt: head | hx,hy: head offset
# back: how far the bow has moved from her back (0) to the hand that holds it (1) | hold: which hand, 'near' or 'far'
# short: near upper arm drawn shorter, for when it points away from us
# spin: whole body, degrees forward | shot: string, arrow, spark (see shot())
# near/far: ankle from hip x,y + foot angle | na/fa: upper-arm angle, elbow bend, wrist | wind x,y
KEYS = ('hip','lean','bend','ext','twist','hipt','tilt','head','near','far','na','fa','wind','soft','bow','spin','back','short')
ELBOW = (6, 150)                                                       # an elbow never locks straight or bends backwards
def pose(blink=0, shot=None, hold='far', floor=True, **k):
    d = dict(hip=(0,0), lean=0, bend=0, ext=0, twist=0, hipt=0, tilt=0, head=(0,0), near=(-7,42,0), far=(10,42,0),
             na=(-40,76,8), fa=(11,30,8), wind=(-270,-10), soft=(0,0), bow=0, spin=0, back=0, short=1); d.update(k)
    d = {a: np.array(v, float) for a, v in d.items()}
    for a in ('na', 'fa'): d[a][1] = np.clip(d[a][1], *ELBOW)
    d['blink'] = blink; d['shot'] = shot; d['hold'] = hold; d['floor'] = floor; return d
BASE = np.array([CX, GROUND-6-42.])

def standing(): return idle()[0]

def grounded(**k):
    """A pose whose feet are given from the standing hip (y 42 is the floor), however low her hips are."""
    p = pose(**k)
    for f in ('near', 'far'): p[f] = p[f]-np.append(p['hip'], 0)
    return p

def keyed(K, n, lag=dict(na=.5, fa=.5, tilt=.7, head=.6, bend=.4)):      # lag: follow-through
    """n in-between frames eased through the key poses K = [(frame, pose)]."""
    K = [(k, {**q, 'near': q['near']+np.append(q['hip'], 0), 'far': q['far']+np.append(q['hip'], 0)}) for k, q in K]
    t = np.array([k for k, _ in K]); C = {a: PchipInterpolator(t, np.array([q[a] for _, q in K])) for a in KEYS}
    return [grounded(**{a: C[a](np.clip(i-lag.get(a, 0), t[0], t[-1])) for a in KEYS}) for i in range(n)]

def idle(n=36):
    """Slow breath: shoulders and chest rise together, arms follow, hair and scarf drift."""
    P = []
    for i in range(n):
        a = 2*math.pi*i/n; br = .5-.5*math.cos(a)
        P.append(grounded(hip=(.6*math.sin(a),1-.6*br), ext=1.2*br, near=(-10,42,0), far=(12,42,0), head=(.5*math.sin(a-.6),0), tilt=2*math.sin(a-.8),
            na=(-10-3*br,24+5*br,6), fa=(8+3*br,24+5*br,6), wind=(-330-110*math.sin(a),40+50*math.cos(a)), blink=int(i in (22,23,24))))
    return P

def sprint(n=16):
    foot = np.array([(24,34.5,-18),(11,33.6,0),(-7,37,5),(-26,34,46),(-33,19,84),(-20,9,100),(6,12,50),(23,23,2)], float)
    bob = np.array([5,7.5,4,-1]*2, float)
    cyc = lambda k: CubicSpline(np.arange(9), np.vstack([k, k[:1]]) if k.ndim > 1 else np.append(k, k[0]), bc_type='periodic')
    F, B = cyc(foot), cyc(bob); P = []
    for i in range(n):
        u = 8*i/n; a = 2*math.pi*i/n; c = lambda lag=0: math.cos(a-.25-lag); d = lambda lag=0: math.cos(2*(a-2*math.pi*3/8)-lag)   # d peaks in flight
        P.append(pose(hip=(3+1.2*d(1.2),float(B(u%8))), lean=17-3*d(.3), bend=2.5+2*d(.9), ext=1.2*d(.2), twist=-3*c(.15), hipt=2.4*c(),
            tilt=-2-5*d(1.3), head=(.6*d(1.6),-.7*d(1.1)), near=F(u%8), far=F((u+4)%8),
            na=(-10-44*c(.2),88-20*c(.6),6-8*c(.9)), fa=(-4+44*c(.2),88+20*c(.6),6+8*c(.9)), wind=(-950,-60+260*d(2.4))))
    return P

def stride(u, reach, lift):
    """Ankle for a walking step, u 0..1: heel down in front, planted while it slides back, lifted through."""
    u %= 1
    if u < .58: q = u/.58; return np.array([reach*(1-2*q), 42-3.5*max(0, q-.72)/.28, 14*max(0, 1-q*6)*-1+34*max(0, (q-.72)/.28)])
    q = (u-.58)/.42; e = q*q*(3-2*q); return np.array([reach*(2*e-1), 42-3.5*(1-q)-lift*math.sin(math.pi*q), 34+(22*math.sin(math.pi*min(q*2, 1)))-48*e if q < 1 else -14])
def walk(n=20, low=0, reach=14, lift=7, lean=3):
    P = []
    for i in range(n):
        a = 2*math.pi*i/n; c = math.cos(a); d = math.cos(2*a-.5); k = 1 if low < 6 else .55
        P.append(grounded(hip=(1,2+low+1.1*d), lean=lean-.8*d, twist=-2.2*c*k, hipt=1.8*c, tilt=1.5*d-(low*.4), near=stride(i/n, reach, lift), far=stride(i/n+.5, reach, lift),
            na=(-6-26*k*math.cos(a-.25),(26 if low < 6 else 62)-12*math.cos(a-.6),6), fa=(4+26*k*math.cos(a-.25),(26 if low < 6 else 62)+12*math.cos(a-.6),6), wind=(-480-40*d,20+90*math.cos(2*a-1.5))))
    return P
def crouch_walk(): return walk(20, 13, 12, 5, 17)

LOW = dict(hip=(-1,15), near=(-13,42,0), far=(15,42,0), lean=17, bend=2, tilt=-6)
CROUCHED = {**LOW, 'lean': 9}
STANCE = dict(hip=(0,5), near=(-15,42,0), far=(16,42,0))
def crouch(n=24):
    P = []
    for i in range(n):
        a = 2*math.pi*i/n; br = .5-.5*math.cos(a)
        P.append(grounded(**{**LOW, 'hip': (-1,15.4-.8*br), 'lean': 17-br}, ext=br, head=(.4*math.sin(a-.6),0), na=(-14-2*br,78+4*br,4), fa=(16+2*br,72+4*br,4), wind=(-330-110*math.sin(a),40+50*math.cos(a)), blink=int(i in (15,16))))
    return P

def jump(n=36):
    """Coil, drive off the back leg, tuck a little over the top, reach for the floor, sink and stand."""
    K = [(-1, standing()),
      (3,  grounded(hip=(-1,14), near=(-12,42,4),  far=(13,42,0),   lean=24, bend=5,  ext=-1, tilt=-9, na=(-48,34,8), fa=(-34,40,8), wind=(-300,-250))),
      (6,  grounded(hip=(6,-1),  near=(-13,39,44), far=(14,30,24),  lean=12, bend=-3, ext=2,  tilt=3,  twist=1, na=(24,62,4), fa=(44,66,4), wind=(-420,420))),
      (9,  grounded(hip=(7,-6),  near=(-15,34,72), far=(20,17,30),  lean=6,  bend=-5, ext=2.4,tilt=7,  twist=1, hipt=-2, na=(44,58,0), fa=(66,54,0), wind=(-460,560))),
      (14, grounded(hip=(6,-7),  near=(-17,27,80), far=(21,12,28),  lean=12, bend=0,  ext=1,  tilt=1,  hipt=-2, na=(12,64,4), fa=(52,60,4), wind=(-560,200))),
      (17, grounded(hip=(5,-7),  near=(-15,24,78), far=(21,14,22),  lean=18, bend=4,  ext=-.5,tilt=-5, hipt=-1, na=(-26,56,8), fa=(46,54,6), wind=(-680,-120))),
      (21, grounded(hip=(4,-6),  near=(-12,32,52), far=(20,24,10),  lean=11, bend=0,  ext=1,  tilt=-7, na=(-46,38,10), fa=(66,40,6), wind=(-760,-260))),
      (25, grounded(hip=(4,-3),  near=(-10,39,34), far=(18,35,-4),  lean=9,  bend=-2, ext=2,  tilt=-8, na=(-52,34,10), fa=(70,36,6), wind=(-740,-300))),
      (28.5, grounded(hip=(3,15), near=(-14,41,16), far=(16,42,0),  lean=25, bend=5,  ext=-1.5, tilt=-9, head=(1,1), na=(-40,48,-8), fa=(24,60,-8), wind=(-460,60))),
      (32, grounded(hip=(1,6),   near=(-12,42,2),  far=(14,42,0),   lean=9,  bend=1,  ext=.4, tilt=0,  na=(-22,36,4), fa=(12,36,4), wind=(-340,60))),
      (36, standing())]
    return keyed(K, n)

def reach(hand, short):
    """Upper-arm angle and elbow bend that put her near hand (from the shoulder) at hand, elbow behind."""
    a, b = 13.5*short, 15.4; L = min(max(math.hypot(*hand), abs(a-b)+.05), a+b-.6); at_ = math.degrees(math.atan2(*hand))
    return at_-math.degrees(math.acos((a*a+L*L-b*b)/(2*a*L))), 180-math.degrees(math.acos((a*a+b*b-L*L)/(2*a*b)))

def attack(stand=None, shots=1):
    """Near hand over the shoulder, bow off her back, passed to the front hand, draw, loose, back over the shoulder.
    Frames: 0-6 bow out, 7-15 one shot (repeated for shots > 1), then 10 to put it away."""
    A = stand or STANCE; lean = A.get('lean', 3); rest = crouch()[0] if stand else standing(); wind = (-430,40)
    g = lambda dl=0, **k: grounded(**{**A, 'lean': lean+dl, 'wind': wind, **k})
    over_ = dict(na=(180,126,14), fa=(18,50,4)); lift = dict(na=(150,50,0), fa=(22,84,0)); meet = dict(na=(76,14,0), fa=(20,108,0), back=1)
    S = 9; e = 7+S*shots
    K = [(-1, rest), (2, g(-3, ext=1, **over_, bow=-190)), (4, g(0, ext=1, **lift, bow=-100, back=.8)), (6, g(2, **meet, bow=-14))]
    for j in range(shots):
        s = 7+S*j; K += [(s+1, g(1, na=(60,40,0), fa=(80,12,0), back=1)), (s+4, g(-1, ext=1, na=(-80,150,0), fa=(88,8,0), back=1)), (s+5, g(-3, na=(-80,140,0), fa=(90,8,0), bow=5, back=1)), (s+8, g(0, na=(-30,90,0), fa=(84,14,0), bow=2, back=1))]
    K += [(e+1, g(1, **meet, bow=-14)), (e+3, g(0, ext=1, **lift, bow=-100, back=.8)), (e+5, g(-2, ext=1, **over_, bow=-190)), (e+7.5, g(0, na=(70,72,0), fa=(14,38,4), bow=-190)), (e+10, rest)]
    P = keyed(K, e+10, {})
    for i, p in enumerate(P): p['hold'] = 'far' if 6 < i < e+1 else 'near'
    for j in range(shots):                                             # her hand runs straight back along the arrow, elbow rising behind it
        s = 7+S*j
        for i, (h, q, sh) in enumerate(zip([(27,3),(27,2),(18,2),(8,3),(4.5,3.6),(2.5,6),(1,7.5),(4,12),(14,11)], [1,1,.95,.85,.8,.8,.85,.95,1], [None,(1,1,0),(1,1,0),(1,1,1),(1,1,3),(-2,0,4),(2,0,2),(-1,0,0),(0,0,0)])):
            p = P[s+i]; p['short'] = np.array(q); u, b = reach(np.array(h, float), q); p['na'] = np.array([u, b, 0.]); p['shot'] = sh
    return P

def dash(n=8):
    """Low lunge, everything streaming behind her. Covers the quarter second the dash lasts."""
    A = dict(lean=27, bend=2, ext=1, tilt=-16, far=(25,42,0), na=(-52,30,0), fa=(58,52,0))
    return keyed([(-1, grounded(hip=(3,5), lean=18, near=(-14,41,20), far=(20,38,-6), na=(-30,70,0), fa=(30,80,0), wind=(-1000,0))), (2, grounded(**A, hip=(1,13), near=(-33,37,50), wind=(-1800,-150))),
        (5, grounded(**A, hip=(2,14), near=(-32,37,52), wind=(-1800,-60))), (8, grounded(hip=(4,8), lean=20, tilt=-8, near=(-26,38,40), far=(20,42,0), na=(-30,66,0), fa=(36,70,0), wind=(-1200,-100)))], n, {})

def hit(n=10):
    return keyed([(-1, standing()), (2, grounded(hip=(-4,5), lean=-13, bend=-4, tilt=-20, near=(-15,42,0), far=(14,41,-10), na=(28,66,10), fa=(52,60,10), wind=(500,-300), blink=1)),
        (5, grounded(hip=(-3,6), lean=5, bend=2, tilt=6, near=(-14,42,0), far=(13,42,0), na=(4,58,6), fa=(26,58,6), wind=(-420,0))), (10, standing())], n)

def hurt(n=22):
    """Knocked back, down to her knees, then forward onto the floor. The last frame is held."""
    K = [(-1, standing()), (2.5, grounded(hip=(-4,5), lean=-15, bend=-5, tilt=-24, near=(-16,42,0), far=(15,41,-12), na=(30,50,10), fa=(60,44,10), wind=(500,-300))),
         (6, grounded(hip=(-4,11), lean=2, tilt=10, near=(-20,41,14), far=(11,42,0), na=(4,44,4), fa=(24,44,4), wind=(100,0))),
         (10, grounded(hip=(-6,19), lean=12, bend=4, tilt=24, near=(-29,40,82), far=(-19,41,84), na=(10,34,4), fa=(26,36,4), wind=(-300,0))),
         (13, grounded(hip=(-10,20), lean=20, bend=5, tilt=30, near=(-35,40,86), far=(-26,40,86), na=(50,30,-10), fa=(66,30,-10), spin=22, wind=(-300,0))),
         (17, grounded(hip=(-10,24), lean=5, bend=1, tilt=10, near=(-22,63,78), far=(-14,64,78), na=(120,60,0), fa=(130,62,0), spin=80, wind=(-250,0))),
         (19, grounded(hip=(-10,24), lean=2, tilt=6, near=(-15,67,80), far=(-8,67,80), na=(126,84,0), fa=(136,84,0), spin=87, wind=(-200,0))),
         (22, grounded(hip=(-10,24), lean=2, tilt=6, near=(-15,67,80), far=(-8,67,80), na=(126,84,0), fa=(136,84,0), spin=87, wind=(-200,0)))]
    P = keyed(K, n)
    for p in P[9:]: p['blink'] = 1
    return P

def flip(way, n=26):
    """Half crouch, push off the floor, tuck and roll once in the air, open out. way: 1 forward, -1 back. The last pose is held until she lands."""
    f = way > 0; w = (-700,-330) if f else (-480,-480)
    tuck = dict(hip=((-3,-6) if f else (-9,2)), lean=38, bend=8, tilt=20, near=(6,20,34), far=(13,18,26), na=(-22,64,0), fa=(-14,60,0), wind=w)
    end = {**jump()[24], 'wind': np.array([-620.,-120.])}
    K = [(-1, standing()), (3, grounded(hip=(-1,14), near=(-12,42,2), far=(13,42,0), lean=22 if f else 14, bend=4, ext=-1, tilt=-8, na=(-46,34,8), fa=(-32,40,8), wind=(-260,-200))),
         (4, grounded(hip=(-1,14.6), near=(-12,42,2), far=(13,42,0), lean=23 if f else 14, bend=4, ext=-1, tilt=-8, na=(-48,34,8), fa=(-34,40,8), wind=(-260,-200))),
         (7, grounded(hip=(3,-3), near=(-8,41,46), far=(4,40,40), lean=8 if f else -6, bend=-2, ext=2, tilt=2, na=(64,34,0), fa=(92,32,0), spin=8*way, wind=(-300,500))),
         (11, grounded(**tuck, spin=80*way)), (17, grounded(**tuck, spin=265*way)), (21, {**end, 'spin': np.array(345.*way)}), (24, {**end, 'spin': np.array(360.*way)}), (26, {**end, 'spin': np.array(360.*way)})]
    P = keyed(K, n)
    for p in P[6:]: p['floor'] = False
    return P

def skeleton(p):
    pel = BASE+p['hip']; L, B, E = float(p['lean']), .3*float(p['bend']), float(p['ext'])
    def at(r): x, y = spine(r[1], L, B, E); return pel+[r[0]-47+x, y]
    neck = at(NECK)+p['head']*[.25,1]; k = math.tan(math.radians(.3*float(p['tilt'])))
    hd = lambda r: neck+[r[0]-47+k*(17-r[1]), r[1]-24-LIFT]
    return pel, at, neck, hd

def lowest(p, pel, at, hd, c):
    """How far down her body reaches once it is turned about c."""
    pts = [(hd((44,12)), 10), (at((47,36)), 8), (pel, 8)]; r = math.radians(float(p['spin']))
    for h, k in ((-3.5,'near'), (3.5,'far')): kn, an = ik(pel+[h,1], pel+p[k][:2], 21.6, 21.6); pts += [(kn, 9), (an, 5)]
    return max(c[1]+math.sin(r)*(q[0]-c[0])+math.cos(r)*(q[1]-c[1])+w for q, w in pts)

def draw(p, ch):
    pel, at, neck, hd = skeleton(p); o = blank(); tw, ht = float(p['twist']), float(p['hipt']); sh = p['shot']
    hc = spline(ch['hair'], 40); rt = np.vstack([hd((41,12)), hd((38,15)), hc[9], hc[15]])       # full at the root, behind the head
    sy = .25*abs(tw)+.45*p['soft'][1]; fs, ns = at((53,31))+[-tw,sy], at((38.5,31))+[tw,sy]; fh, nh = hand_at(fs, *p['fa']), hand_at(ns, *p['na'], float(p['short']))
    over(o, cloth(ch['scarf'], 2.4, 3.8, 0, -1)); b = float(p['back']); away = b*b*(3-2*b); far = p['hold'] == 'far'
    grip = at((25,46))*(1-away)+(fh if far else nh)*away; turn = (float(p['lean'])*.8-162)*(1-away)+float(p['bow'])*away; held = bow(grip, turn, sh is None and b > .3)      # slung: string side out, tilted
    if b < .5: over(o, held)
    m, t, s, nx, ny = tube(spline(rt, 24), np.interp(np.linspace(0,1,24), [0,.35,1], [8.5,8.2,5.5])); over(o, ink(m, .24+.22*light(nx, ny)+.08*np.sin(s*9+t*3), PINK, outline=False))
    lk = hair(ch['hair']); over(o, lk); hm = m | (lk[..., 3] > 0); o[edge(hm), :3] = PINK[0]
    if b >= .5 and far: over(o, held)
    over(o, arm(fs, *p['fa'], 1))
    over(o, leg(pel+[3.5-ht,1], pel+p['far'][:2], p['far'][2], 1, p['soft'])); over(o, stampraw(SASH, pel, ch['sash']))
    over(o, leg(pel+[-3.5+ht,1], pel+p['near'][:2], p['near'][2], 0, p['soft'])); over(o, stampraw(HIPS, pel)); over(o, stampraw(DRAPE, pel, ch['drape']))
    chest = bend_stamp(TORSO, pel, float(p['lean']), .3*float(p['bend']), float(p['ext']))
    top = tilt_stamp(BLINK if p['blink'] else HEAD, neck, .3*float(p['tilt']))
    m, t, s, nx, ny = tube(spline([at((45,29)), at((44.6,26)), (at((44.6,26))+hd((44.2,20)))/2, hd((44.2,19))], 24), np.interp(np.linspace(0,1,24), [0,.35,1], [4.0,3.4,3.3]))
    n = ink(m, .62+.30*nx, SKIN); jaw = top[..., 3] > 0
    shade = m & ~edge(m) & (np.roll(jaw, 1, 0) | np.roll(jaw, 2, 0) | (np.roll(jaw, 3, 0) & (nx < 0))); n[shade, :3] = SKIN[1]      # shadow under the jaw
    over(o, n); over(o, chest); over(o, top)
    q = np.clip((ch['sash'][-1]-ch['sash'][0])[0]/HANG, -1, 1); x, y = np.round(hd((41.5,23)))     # earring swings
    for i, g in enumerate((3,4)): dot(o, (x+round(q*i*1.6), y+i), GOLD[g])
    if b >= .5 and not far: over(o, held)
    if sh: shot(o, fh, nh, float(p['bow']), *sh)
    over(o, arm(ns, *p['na'], 0, float(p['short'])))
    a = o[..., 3] > 0; lab, n = ndi.label(a, np.ones((3,3)))
    if n > 1 and not sh:
        sz = ndi.sum(a, lab, range(1, n+1)); o[a & (lab != 1+int(np.argmax(sz)))] = 0
    if p['spin'] % 360:
        c = pel+[5,-10]; to = c
        if p['floor'] and p['spin'] > 0: to = c+[0, GROUND-lowest(p, pel, at, hd, c)]          # toppling: rest whatever is lowest on the floor
        o = stamp(big(o), c, to, float(p['spin']))
    if p['floor']: o[GROUND+2:] = 0                                     # nothing sinks into the floor
    return o

def render(poses, fps, loop, lead=None, settle=None):
    first = None; ch = {'hair': Chain(HAIR_L*1.2, 7), 'scarf': Chain(SCARF_L, 9), 'drape': Chain(HANG, 5), 'sash': Chain(HANG, 5)}
    sub = max(1, round(60/fps)); n = len(poses); frames = []; warm = lead or poses
    seq = warm*(math.ceil(150/(len(warm)*sub))+1 if loop else 2)+poses; start = len(seq)-n
    for k, p in enumerate(seq):
        q = seq[k-1] if k else p
        for j in range(sub):
            f = (j+1)/sub; mix = {a: q[a]*(1-f)+p[a]*f for a in KEYS}; pel, at, neck, hd = skeleton(mix); r = math.radians(float(mix['spin'])) if p['floor'] else 0; x, y = mix['wind']+[0,260]
            w = np.array([math.cos(r)*x+math.sin(r)*y, math.cos(r)*y-math.sin(r)*x-260])      # wind and gravity as she feels them mid-roll
            cyc = 2*math.pi*((k-start)*sub+j+1)/(n*sub) if loop else 2*math.pi*((k-start)*sub+j+1-(n+1)*sub)/60
            got = {'hair': ch['hair'].step(hd((40,13)), w, cyc), 'scarf': ch['scarf'].step(pel+[-9,-3], w*[1.1,1], cyc+2),
                   'drape': ch['drape'].step(pel+[-6,-4], w*[.16,.3], cyc+3), 'sash': ch['sash'].step(pel+[2,-2], w*[.2,.3], cyc+1)}
        if k < start: continue
        left = n-(k-start)
        if settle is not None and left <= 10:                # ease the cloth into idle's first frame
            f = (11-left)/10; f = f*f*(3-2*f); mv = lambda g, q0: g[0]+(g-g[0])*(1-f)+(q0-q0[0])*f
            got = {a: mv(v, settle[a]) for a, v in got.items()}
        if first is None: first = got
        k2 = 1. if loop else .7
        frames.append(draw(p, {'hair': ripple(got['hair'], 4*k2, cyc, 1.1), 'scarf': ripple(got['scarf'], 3*k2, cyc+1), 'drape': got['drape'], 'sash': got['sash']}))
    return frames, first

ANIMS = {'Idle': (idle(), 18, True), 'Sprint': (sprint(), 24, True), 'Jump': (jump(), 36, False), 'Attack': (attack(), 30, False), 'Dash': (dash(), 30, False), 'Hurt': (hurt(), 20, False),
         'JumpSummersaultForward': (flip(1), 30, False), 'JumpSummersaultBackward': (flip(-1), 30, False),
         'Walk': (walk(), 20, True), 'Crouch': (crouch(), 12, True), 'CrouchWalk': (crouch_walk(), 18, True), 'CrouchAttack': (attack(CROUCHED), 30, False), 'Combo': (attack(shots=3), 30, False), 'Hit': (hit(), 24, False)}      # Walk onward: art only, the game has no such moves yet
SETTLE = ('Jump', 'Attack', 'Combo', 'Hit')                             # moves that end back in idle
JUMP_PARTS = {'JumpStart': [0,5], 'JumpRise': [6,13], 'JumpApex': [14,19], 'JumpFall': [20,25], 'JumpLand': [26,35]}   # first, last
COLS = 12

def main(only=None):
    moves = {k: v for k, v in ANIMS.items() if not only or k in only}
    with ProcessPoolExecutor() as pool:
        rest = pool.submit(render, *ANIMS['Idle']).result()             # cloth at rest, for the others to settle into
        jobs = {k: pool.submit(render, p, fps, loop, None if loop else sprint() if k == 'Dash' else idle(), rest[1] if k in SETTLE else None) for k, (p, fps, loop) in moves.items() if k != 'Idle'}
        out = {k: rest[0] if k == 'Idle' else jobs[k].result()[0] for k in moves}
    # one shared palette, so colours never flicker between frames
    px = np.concatenate([f[f[..., 3] > 0][:, :3] for v in out.values() for f in v]).astype(np.uint8)
    pal = Image.fromarray(px[::7].reshape(1, -1, 3)).quantize(160, method=Image.Quantize.MEDIANCUT, dither=0)
    keep = np.vstack([SKIN, GOLD, PINK, BLUE, LEATHER, STRING, [(250,242,232)]]).astype(np.uint8); raw = np.array(pal.getpalette()[:480], np.uint8).reshape(-1, 3)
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
            if name == 'Jump' and 5 < i < 26: q = (i-5)/21; lift = round(150*q*(1-q))      # preview only: show the arc
            if 'Summersault' in name and i > 5: q = (i-5)/(len(fr)-5); lift = round(150*q*(1-q))
            bg = Image.new('RGBA', (W, H+40), (44,56,64,255)); bg.paste((96,84,66,255), (0,GROUND+40,W,H+40)); bg.alpha_composite(im, (0, 40-lift)); prev.append(bg.convert('RGB').resize((W*3, (H+40)*3), 0))
        row += math.ceil(len(fr)/COLS); strip.save(f'{OUT}/Kaveri_{name}.png'); t = [round(1000/ANIMS[name][1])]*len(prev)
        if not ANIMS[name][2]: t[-1] = 500
        prev[0].save(f'{OUT}/Preview_{name}.gif', save_all=True, append_images=prev[1:], duration=t, loop=0, disposal=1)
    sheet.save(f'{OUT}/Kaveri_Sheet.png'); json.dump(meta, open(f'{OUT}/Kaveri_Sheet.paper2dsprites', 'w'), indent=1)
    json.dump({'cell': [W, H], 'pivot_px': [CX, GROUND], 'animations': {k: dict(frames=len(p), fps=f, loop=l) for k, (p, f, l) in moves.items()}, 'jump_parts_first_last': JUMP_PARTS}, open(f'{OUT}/Kaveri_Animations.json', 'w'), indent=1)

if __name__ == '__main__':
    if len(sys.argv) > 1: OUT = sys.argv[1]
    main(sys.argv[2:])
