#!/usr/bin/env python3
"""Builds Kaveri's sprites. She is a jointed puppet cut from portrait.png: each limb is bent along a curve and sampled
straight from the portrait for every frame, so she keeps its detail and never changes shape. Needs numpy, scipy and pillow.
Usage: python build_kaveri.py              (writes to the folder above this one)
       python build_kaveri.py /tmp/out Sprint Jump   (only those moves, somewhere else)"""
import json, math, os, sys
from concurrent.futures import ProcessPoolExecutor
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from scipy.interpolate import PchipInterpolator, CubicSpline

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
# Poses are in rig units (cell 160x144, floor at y 138). SCALE is sprite pixels per rig unit; the game's SpriteScale is 1.75/SCALE.
SCALE, RW, RH, GROUND, CX = 2.5, 160, 144, 138, 84
W, H = int(RW*SCALE), int(RH*SCALE)
R = lambda *c: np.array(c, np.float32)
# sampled from the portrait, dark to light
BLUE = R((30,40,84),(38,58,108),(42,78,136),(50,98,164),(62,120,190),(84,150,208))
GOLD = R((84,46,20),(140,88,34),(196,140,52),(226,176,78),(246,212,120),(255,238,176))
PINK = R((74,20,46),(108,32,62),(148,44,80),(180,60,94),(208,84,114),(230,114,142))
LEATHER = R((40,24,20),(64,42,34),(88,58,46),(108,74,58),(128,90,70),(146,106,84))
CYAN = R((120,190,206),(196,236,240),(70,136,158),(244,255,255))
SKIN_EDGE = R(74,34,26)

# ---------- the sheet of paper: which rig point each sprite pixel shows ----------
class Paper:
    def turn(s, deg=0, about=(0,0), to=None):
        """Turn everything drawn from now on deg clockwise about a rig point, which lands on `to`."""
        s.a = math.radians(deg); s.c = np.array(about, float); s.to = s.c if to is None else np.array(to, float)
        x, y = (np.arange(W)+.5)/SCALE-.5-s.to[0], (np.arange(H)[:, None]+.5)/SCALE-.5-s.to[1]; c, q = math.cos(s.a), math.sin(s.a)
        s.x = (c*x+q*y+s.c[0]).astype(np.float32); s.y = (-q*x+c*y+s.c[1]).astype(np.float32)
        s.right, s.down = np.array([c, -q])/SCALE, np.array([q, c])/SCALE            # one sprite pixel, in rig units
    def px(s, p):
        """Rig points -> sprite pixels."""
        d = np.atleast_2d(np.asarray(p, float))-s.c; c, q = math.cos(s.a), math.sin(s.a)
        return (np.stack([c*d[:, 0]-q*d[:, 1], q*d[:, 0]+c*d[:, 1]], 1)+s.to+.5)*SCALE-.5
    def box(s, p, pad):
        q = s.px(p); lo = np.floor(q.min(0)-pad*SCALE-1).astype(int); hi = np.ceil(q.max(0)+pad*SCALE+2).astype(int)
        return np.s_[max(lo[1],0):max(min(hi[1],H),0), max(lo[0],0):max(min(hi[0],W),0)]
PAGE = Paper(); PAGE.turn()

def over(dst, src):
    m = src[..., 3] > 0; dst[m] = src[m]
def blank(): return np.zeros((H, W, 4), np.float32)
def edge(mask): return mask & ~ndi.binary_erosion(mask, border_value=1)

def spline(pts, n):
    """Catmull-Rom through pts, n samples."""
    p = np.array(pts, float); p = np.vstack([2*p[0]-p[1], p, 2*p[-1]-p[-2]])
    u = np.linspace(0, len(p)-3-1e-6, n); i = u.astype(int); f = (u-i)[:, None]
    a, b, c, d = p[i], p[i+1], p[i+2], p[i+3]
    return .5*(2*b+(c-a)*f+(2*a-5*b+4*c-d)*f**2+(3*b-a-3*c+d)*f**3)
def frame(path):
    """Unit tangents and right-hand normals along a path."""
    t = np.gradient(np.asarray(path, float), axis=0); t /= np.linalg.norm(t, axis=1)[:, None]+1e-9; return t, np.stack([t[:, 1], -t[:, 0]], 1)

def tube(path, rad):
    """mask, t (0..1 along), s (-1..1 across; + is left of travel), for a variable-width tube."""
    path = np.asarray(path, np.float32); rad = np.maximum(np.asarray(rad, np.float32), .01); tan, _ = frame(path)
    full = [np.zeros((H, W), bool)]+[np.zeros((H, W), np.float32) for _ in range(4)]; box = PAGE.box(path, float(rad.max())); x, y = PAGE.x[box], PAGE.y[box]
    if not x.size: return full
    dx = x[..., None]-path[:, 0]; dy = y[..., None]-path[:, 1]; q = (dx*dx+dy*dy)/rad**2; k = q.argmin(-1)
    take = lambda v: np.take_along_axis(v, k[..., None], -1)[..., 0]; ddx, ddy, r = take(dx), take(dy), rad[k]
    for a, v in zip(full, (take(q) <= 1, k/(len(path)-1), (ddx*tan[k, 1]-ddy*tan[k, 0])/r, ddx/r, ddy/r)): a[box] = v
    return full
def ink(mask, shade, ramp, outline=True):
    """shade 0..1 -> ramp colour, dark rim."""
    o = blank(); n = len(ramp); o[..., :3] = ramp[np.clip((shade*(n-1)).round().astype(int)+1, 1, n-1)]; o[..., 3] = 255*mask
    if outline: o[edge(mask), :3] = ramp[0]
    return o
def line(o, a, b, col, dots=None, wide=1):
    a, b = PAGE.px(a)[0], PAGE.px(b)[0]; n = int(max(abs(b-a)))+1
    for i, (x, y) in enumerate(zip(np.linspace(a[0], b[0], n).round().astype(int), np.linspace(a[1], b[1], n).round().astype(int))):
        if 0 <= x < W and 0 <= y < H-wide: o[y:y+wide, x] = [*(dots if dots is not None and i % 5 > 2 else col), 255]

# ---------- cutting up the portrait. Its pixel (x, y) is rig (47+(x-445)/10, 54+(y-580)/10) ----------
ART = np.asarray(Image.open(os.path.join(HERE, 'portrait.png')).convert('RGB')).astype(np.float32); PH, PW = ART.shape[:2]; UNIT = 10.
PAPER_COL = R(232,225,207); BARE = np.abs(ART-PAPER_COL).max(-1) < 40
for x0, y0, x1, y1 in ((434,184,472,210),(486,184,514,210)): BARE[y0:y1, x0:x1] = False       # the whites of her eyes
rig = lambda x, y: np.array([47+(x-445)/UNIT, 54+(y-580)/UNIT])
def region(*pts, wide=0):
    m = Image.new('1', (PW, PH)); d = ImageDraw.Draw(m); d.line(pts, fill=1, width=wide) if wide else d.polygon(pts, fill=1); return np.asarray(m).copy()
def fill(rgb, bad, within, upright=1.):
    """Paint over bad pixels with the nearest good ones. upright < 1 prefers those above and below."""
    i = ndi.distance_transform_edt(~(within & ~bad), sampling=(upright, 1), return_distances=False, return_indices=True); rgb = rgb.copy(); q = bad & within; rgb[q] = rgb[i[0][q], i[1][q]]; return rgb
def piece(mask, rgb=ART, keep=False): return dict(rgb=rgb, a=mask & (keep | ~BARE))

BOW_AREA = region((116,418),(122,410),(142,412),(158,426),(170,448),(186,490),(200,540),(216,576),(240,598),(262,609),(276,607),(282,622),(300,636),(340,658),(354,668),(366,675),(374,686),(396,712),(418,722),(426,730),(470,734),(555,729),(590,736),(606,750),(619,770),(610,780),(600,770),(580,754),(555,746),(500,754),(440,758),(400,747),(370,732),(340,720),(337,704),(343,692),(322,682),(284,660),(268,646),(250,653),(243,640),(214,622),(199,600),(181,564),(174,520),(164,470),(149,440),(135,426),(116,426))
STRINGS = region((160,434),(590,737), wide=16)
r_, g_, b_ = ART[..., 0], ART[..., 1], ART[..., 2]; TROUSER = b_ > r_*1.25
YS, XS = np.mgrid[0:PH, 0:PW]
DYE = R((36,44,92),(40,66,122),(46,84,146),(52,100,166),(62,120,190))
def cloth_part(poly):
    """A trouser leg or the hips, with the bow, its string and her hand painted out."""
    chain = (r_ > 120) & (r_-b_ > 45) & (YS < 628); bow = ndi.binary_dilation(BOW_AREA, iterations=5) & (YS > 640); hand = ~TROUSER & (YS > 628) & (YS < 770)
    big = ndi.binary_closing(bow | ndi.binary_dilation(hand & (BOW_AREA | (XS < 345)), iterations=3), iterations=4) & poly; thin = (STRINGS & (YS > 545) | ~TROUSER & (YS > 556)) & ~chain & (YS < 770)
    q = poly & (~BARE | big | thin & ndi.binary_erosion(poly, iterations=6)) & (TROUSER | (YS < 770) | (r_ < 90)); rgb = fill(ART, thin & ~big, q & ~big)
    good = np.where(big | ~q, np.nan, 1.)
    for x in np.nonzero(big.any(0))[0]:                                # carry the folds straight through, in the portrait's flat tones
        ys = np.nonzero(big[:, x])[0]; ok = np.nonzero(good[:, x] == 1)[0]
        if len(ok): ok = ok[(ok > ys[0]-30) & (ok < ys[-1]+30)]
        if len(ok): v = np.stack([np.interp(ys, ok, ndi.uniform_filter1d(rgb[ok, x, c], 5)) for c in range(3)], 1); rgb[ys, x] = v
        else: rgb[ys, x] = DYE[1]
    v = np.stack([ndi.uniform_filter(rgb[..., c], 5) for c in range(3)], -1)[big]; rgb[big] = DYE[((v[:, None]-DYE)**2).sum(-1).argmin(1)]
    return dict(rgb=rgb, a=q)
LEG_N = cloth_part(region((346,556),(334,620),(324,690),(317,730),(299,800),(274,850),(260,885),(260,915),(271,945),(290,966),(318,976),(346,974),(382,956),(406,926),(414,860),(427,800),(440,768),(455,700),(486,640),(498,585),(440,556)))
LEG_F = cloth_part(region((450,560),(448,700),(440,768),(438,820),(424,890),(424,920),(440,946),(470,966),(495,968),(520,964),(545,946),(562,915),(558,870),(549,800),(552,700),(553,600),(545,556)))
HIPS = cloth_part(region((380,508),(420,520),(470,538),(510,532),(526,514),(537,540),(550,580),(554,622),(520,612),(500,640),(450,652),(400,636),(334,626),(340,586),(352,556),(366,540)))
FOOT = piece(region((466,962),(495,966),(521,962),(521,984),(526,1000),(548,1020),(580,1033),(584,1052),(566,1061),(540,1058),(505,1046),(472,1046),(465,1034),(467,1012),(464,1000),(466,984)))
FOOT['a'] &= ~((ART.max(-1)-ART.min(-1) < 45) & (ART.min(-1) > 130))                       # the shadow on the floor
ARM = piece(region((330,362),(331,340),(337,322),(350,307),(366,304),(388,328),(404,350),(398,370),(374,394),(370,408),(362,440),(354,480),(344,530),(332,575),(335,600),(332,624),(339,650),(338,660),(322,664),(322,685),(326,694),(312,697),(290,681),(279,655),(284,630),(284,580),(292,572),(292,510),(304,470),(312,432),(312,414),(317,406),(310,396),(312,374),(318,352)))
TORSO = piece(region((412,235),(465,262),(467,290),(486,300),(510,303),(530,328),(533,350),(541,350),(546,386),(541,408),(521,432),(520,470),(517,495),(526,520),(536,545),(480,592),(370,545),(380,512),(392,502),(362,442),(368,408),(394,378),(400,355),(394,366),(376,372),(356,366),(341,352),(334,338),(338,322),(350,306),(364,299),(398,298),(398,284),(411,270)))
HEAD = region((349,200),(354,170),(362,146),(376,122),(400,97),(420,89),(472,90),(512,112),(532,135),(541,165),(541,196),(530,214),(518,218),(512,206),(509,222),(504,242),(492,260),(480,273),(464,273),(440,263),(420,246),(412,232),(400,226),(388,216),(385,200),(366,206))
BACK = piece(region((440,150),(520,150),(541,190),(527,216),(526,236),(536,268),(532,290),(516,307),(490,307),(466,298),(440,260),(415,300),(372,297),(346,272),(336,240),(350,200)))
JHUMKA = piece(region((399,221),(411,221),(412,238),(418,250),(417,268),(391,268),(391,250),(398,238)))     # her near earring
JHUMKA['a'] &= (r_ > b_*1.5) & (r_ > 90)
BACK = {**BACK, 'rgb': fill(ART, region((386,206),(420,206),(420,272),(386,272)), region((340,200),(425,200),(425,300),(340,300)) & (r_ > g_*1.7))}
TORSO['rgb'] = fill(ART, region((330,330),(399,330),(399,376),(330,376)) & (b_ > r_*.8), region((330,300),(399,300),(399,376),(330,376)) & ~BARE & (r_ > b_*1.3))      # shoulder, under the sleeve
ARM_F = {**ARM, 'a': ARM['a'] & ~region((374,290),(420,290),(420,400),(368,400),(372,350)) & ~region((325,290),(420,290),(420,322),(325,322))}
def lids():
    im = Image.fromarray(ART.astype(np.uint8)); d = ImageDraw.Draw(im)
    for x0, y0, x1, y1 in ((437,188,468,208),(490,188,511,208)): d.rectangle((x0,y0,x1,y1), fill=(186,116,78)); d.line([(x0-2,y0+8),(x0+6,y0+14),((x0+x1)//2,y0+17),(x1-4,y0+15),(x1+1,y0+11)], fill=(48,22,24), width=4)
    return np.asarray(im).astype(np.float32)
FACE, BLINK = piece(HEAD), piece(HEAD, lids())
QUIVER = piece(region((224,212),(238,180),(262,166),(302,170),(317,215),(314,240),(338,270),(352,268),(363,300),(345,310),(333,335),(322,356),(312,346),(288,306),(280,290),(255,262)))
QUIVER['a'] &= ~((r_ > g_*1.45) & (b_ > g_*1.02))                                          # her hair between the arrows
def bow_piece():
    im = Image.fromarray(ART.astype(np.uint8)); d = ImageDraw.Draw(im)                      # the grip, where her hand hid it
    for w, c in ((22,1),(17,2),(8,3)): d.line([(272,634),(344,682)], fill=tuple(LEATHER[c].astype(int).tolist()), width=w)
    for i in range(6): x, y = 278+11*i, 638+7.4*i; d.line([(x+6,y-9),(x-6,y+9)], fill=tuple(LEATHER[0].astype(int).tolist()), width=2)
    return piece(BOW_AREA | region((272,634),(344,682), wide=22), np.asarray(im).astype(np.float32), keep=BOW_AREA & False)
BOW = bow_piece(); BOW['a'] |= region((272,634),(344,682), wide=22)

SUB = [(-.25,-.25),(.25,-.25),(-.25,.25),(.25,.25)]
def sample(part, box, where, dim):
    """Average four samples a pixel, so edges stay clean at any angle."""
    o = blank(); shape = PAGE.x[box].shape
    if not PAGE.x[box].size: return o
    rgb = np.zeros((*shape, 3), np.float32); n = np.zeros(shape, np.float32)
    for a, b in SUB:
        d = PAGE.right*a+PAGE.down*b; u, v = where(PAGE.x[box]+d[0], PAGE.y[box]+d[1]); u, v = u.round().astype(int), v.round().astype(int)
        ok = (u >= 0) & (v >= 0) & (u < PW) & (v < PH); u, v = np.where(ok, u, 0), np.where(ok, v, 0); ok &= part['a'][v, u]; rgb += part['rgb'][v, u]*ok[..., None]; n += ok
    k = o[box]; k[..., :3] = rgb/np.maximum(n, 1)[..., None]*dim; k[..., 3] = 255*(n >= 2); return o
def rigid(part, pivot, at_, deg=0, dim=1.):
    """Turn a piece deg clockwise about its portrait pixel `pivot` and pin that to a rig point."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); ys, xs = np.nonzero(part['a']); q = np.array([(x, y) for x in (xs.min(), xs.max()) for y in (ys.min(), ys.max())])-pivot
    box = PAGE.box(np.stack([c*q[:, 0]-s*q[:, 1], s*q[:, 0]+c*q[:, 1]], 1)/UNIT+at_, 0)
    def where(x, y): x, y = x-at_[0], y-at_[1]; return (c*x+s*y)*UNIT+pivot[0], (-s*x+c*y)*UNIT+pivot[1]
    return sample(part, box, where, dim)
def bent(part, curve, axis, pad, dim=1.):
    """Bend a piece so that its axis, in portrait pixels, follows a curve, point for point."""
    curve, axis = np.asarray(curve, np.float32), np.asarray(axis, np.float32); (t, n), (tt, tn) = map(frame, (curve, axis)); t, n, tt, tn = (q.astype(np.float32) for q in (t, n, tt, tn))
    k_ = np.linalg.norm(np.gradient(axis, axis=0), axis=1)/np.maximum(np.linalg.norm(np.gradient(curve, axis=0), axis=1), 1e-3); k_[[0, -1]] = UNIT; k_ = k_.astype(np.float32)
    def where(x, y):
        dx, dy = x[..., None]-curve[:, 0], y[..., None]-curve[:, 1]; k = (dx*dx+dy*dy).argmin(-1); x, y = x-curve[k, 0], y-curve[k, 1]
        a, u = (x*t[k, 0]+y*t[k, 1])*k_[k], (x*n[k, 0]+y*n[k, 1])*UNIT; return axis[k, 0]+tt[k, 0]*a+tn[k, 0]*u, axis[k, 1]+tt[k, 1]*a+tn[k, 1]*u
    return sample(part, PAGE.box(curve, pad), where, dim)
def elbowed(a, b, c, soft, n=26):
    """a to b to c with the corner at b rounded off; half the samples on each side."""
    a, b, c = (np.asarray(q, float) for q in (a, b, c)); u = np.linspace(0, 1, n)[:, None]; p, q = a+(b-a)*(1-soft), b+(c-b)*soft; k = max(4, int(n*soft))
    v = np.linspace(0, 1, 2*k+1)[:, None]; mid = (1-v)**2*p+2*v*(1-v)*b+v*v*q; m = n-k; u = np.linspace(0, 1, m)[:, None]
    return np.vstack([(a+(p-a)*u)[:-1], mid, (q+(c-q)*u)[1:]])

# ---------- body parts ----------
def ik(a, b, l1, l2):
    d = b-a; L = np.linalg.norm(d); m = min(L, l1+l2-.2); d = d/max(L, .01)
    x = (l1*l1-l2*l2+m*m)/(2*m); h = math.sqrt(max(l1*l1-x*x, 0))
    return a+d*x+h*np.array([d[1], -d[0]]), a+d*m      # knee toward +x
SHIN = 21.6
AXIS_N = [(395,590),(364,794),(318,998)]; AXIS_F = [(498,590),(494,794),(495,998)]
def leg(hip, ankle, foot, far):
    knee, ankle = ik(hip, ankle, SHIN, SHIN); o = rigid(FOOT, (495,998), ankle, foot, .84 if far else 1)
    over(o, bent(LEG_F if far else LEG_N, elbowed(hip, knee, ankle, .42), elbowed(*(AXIS_F if far else AXIS_N), .42), 11, .84 if far else 1)); return o

UPPER, FORE, HAND = 14.6, 12.8, 3.4                                    # arm lengths
def arm_at(sh, up, bend, wrist, short=1):
    v = lambda d: np.array([math.sin(math.radians(d)), math.cos(math.radians(d))]); el = sh+v(up)*UPPER*short; wr = el+v(up+bend)*FORE; return el, wr, wr+v(up+bend+wrist)*HAND
def hand_at(*a): return arm_at(*a)[2]
def arm(sh, up, bend, wrist, far, short=1):
    el, wr, hd = arm_at(sh, up, bend, wrist, short); c = elbowed(sh, el, wr, .22); axis = elbowed((358,335),(331,488),(312,622), .22)
    return bent(ARM_F if far else ARM, np.vstack([c[:-1], elbowed(wr, (wr+hd)/2, hd, .5, 6)]), np.vstack([axis[:-1], elbowed((312,622),(311,640),(310,658), .5, 6)]), 7, .8 if far else 1)

GRIP = np.array([310.,657.]); NOCKS = np.array([[578.,733.],[168.,441.]])  # her hand on the bow, and where the string ties on
def bow(hand, deg, string=True):
    """The bow in her hand, turned deg clockwise from upright. string: draw it straight."""
    o = blank(); n = nocks(hand, deg)
    if string: line(o, n[0], n[1], CYAN[0], CYAN[1])
    over(o, rigid(BOW, GRIP, hand, deg-125)); return o
def nocks(hand, deg):
    k = math.radians(deg-125); return (NOCKS-GRIP)/UNIT@np.array([[math.cos(k), -math.sin(k)], [math.sin(k), math.cos(k)]]).T+hand
def shot(o, fore, back, deg, string, arrow, spark):
    """String, arrow and flash. string: 1 = pulled to her hand, else sideways wobble of the straight string."""
    N = nocks(fore, deg); tip = fore+[14,-.5]; d = (tip-back)/np.linalg.norm(tip-back); n = np.array([-d[1], d[0]])
    if arrow:
        for q in N: line(o, q, back, CYAN[0], CYAN[1])
        line(o, back-n*.4, tip-n*.4, CYAN[1], wide=2); line(o, back, tip, CYAN[3], wide=2); line(o, back+n*.6, tip+n*.6, CYAN[2])
        for k in np.linspace(0, 1, 9): line(o, tip-d*4*k+n*2.2*k, tip-d*4*k-n*2.2*k, CYAN[3 if k < .6 else 1])
        for k in (1, 2.2, 3.4): line(o, back+d*k, back+d*(k-1.6)+n*1.8, CYAN[1]); line(o, back+d*k, back+d*(k-1.6)-n*1.8, CYAN[1])
    else: mid = N.mean(0)+[string,0]; line(o, N[0], mid, CYAN[0], CYAN[1]); line(o, mid, N[1], CYAN[0], CYAN[1])
    r = [0,3,6,8,5][spark]
    for j in range(12 if spark else 0):
        g = math.pi*j/6+.12; e = tip+r*(1 if j % 3 == 0 else .55)*np.array([math.cos(g), math.sin(g)]); line(o, tip+(e-tip)*(.2 if arrow else .5), e, CYAN[1] if j % 2 else CYAN[3], wide=2 if j % 3 == 0 else 1)

def cloth(chain, w0, w1, side=-1, tip=.80):
    """Her scarf: folds along its length, gold hem, embroidered end."""
    n = 60; p = spline(chain, n); u = np.linspace(0, 1, n); m, t, s, nx, ny = tube(p, np.interp(u, [0,.3,.8,1], [w0,(w0+w1)/2,w1,w1*1.3]))
    d = p[-1]-p[-5]; d /= np.linalg.norm(d); al = (PAGE.x-p[-1, 0])*d[0]+(PAGE.y-p[-1, 1])*d[1]; m &= (t < .97) | (al <= 2.4*abs(s)-1+1.2*s*side)
    fold = np.sin(7*s+5*t+2*np.sin(6*t)); o = ink(m, .46+.16*np.sin(8*t+1.2*s)-.14*s*side+.17*fold, BLUE); o[m & (abs(fold+.93) < .05), :3] = BLUE[0]; rim = edge(m)
    hem = m & ~rim & (abs(s) > .76); o[hem, :3] = GOLD[np.where(np.sin(60*t) > .6, 4, 3)][hem]; o[m & ~rim & (abs(abs(s)-.66) < .06), :3] = GOLD[0]
    for a, b in ((tip-.07, tip-.045), (tip-.02, tip+.01), (.965, 1.1)): q = m & ~rim & (t > a) & (t < b); o[q, :3] = GOLD[3]
    e = m & ~rim & (t > tip+.02) & (t < .955); v = (abs(((t-tip)/.06) % 1-.5)*2+abs((s*2.2) % 1-.5)*2); o[e & (v < .55), :3] = GOLD[4]; o[e & (v >= .55) & (v < .95), :3] = GOLD[2]
    return o

# hair locks, back to front: root on her head (rig), length, width, brightness, phase, fan (degrees off the chain), curl at the tip (degrees)
LOCKS = [((38,21.5),35,5.4,-.26,.0,-13,-35),((37.5,19),45,5.6,-.22,1.1,-8,60),((37,12),46,5.2,-.18,2.1,7,-30),((37,16),55,6.0,-.12,.6,-1,55),
         ((37,20),44,4.0,-.05,2.7,-12,95),((37,10.5),53,4.6,.00,1.6,8,45),((36.5,17.5),52,4.6,.03,3.3,-5,-40),((37,14),61,4.8,.07,.3,2,75),
         ((37.5,9.5),45,2.6,.07,2.9,8,-45),((37,19),48,2.2,.10,1.9,-10,110),((37,12.5),58,2.4,.13,.9,4,-50)]
def hair(c, floor=None):
    """Soft locks that follow one physics chain, each waving on its own and rolling into a curl at the tip."""
    c = spline(c, 50); d = np.gradient(c, axis=0); way = np.unwrap(np.arctan2(d[:, 1], d[:, 0])); o = blank(); un = np.zeros((H, W), bool); top = np.array([39.,14.]); n = 64; u = np.linspace(0, 1, n)
    for root, L, w, b, ph, fan, curl in LOCKS:
        e = np.clip((u-.66)/.34, 0, 1); g = np.interp(u*min(L/60, 1), np.linspace(0, 1, 50), way)+np.radians(fan)*np.clip(u*2.2, 0, 1)+.34*np.sin(7.4*u-.6+ph*.6)*np.clip(u*4, 0, 1)+np.radians(curl)*e**1.7
        step = L/(n-1)*(1-.35*e); p = c[0]+(np.array(root)-top)*.85+np.vstack([[0,0], np.cumsum(np.stack([np.cos(g), np.sin(g)], 1)[:-1]*step[:-1, None], 0)])
        if floor is not None: k = np.maximum(p[:, 1]-(floor-w*(.5+.5*np.sin(ph)**2)), 0); p[:, 1] -= k+np.minimum(k, 1)*(1+np.sin(13*u+ph*3)); p[:, 0] += .3*k*np.sign(np.cos(g))      # what reaches the floor spreads along it
        m, t, s, nx, ny = tube(p, np.interp(u, [0,.12,.4,.65,.85,1], [w*.8,w,w,w*.8,w*.5,1.05]))
        lane = s*w*.62+.25*np.sin(6*t+ph); strand = np.sin(lane*2.1+ph*4)                    # two or three broad strands a lock
        shine = np.exp(-((t-.24-.03*np.sin(lane*5+ph))/.075)**2)+.8*np.exp(-((t-.58-.03*np.sin(lane*5+2+ph))/.07)**2)
        k = ink(m, .42+b-.18*s-.10*t+.12*strand+.24*shine*(abs(s) < .72), PINK, outline=False); q = m & (strand < -.97) & (abs(s) < .8) & (t > .1) & (t < .85); k[q, :3] = PINK[1]
        rim = edge(m); k[rim, :3] = PINK[1]; k[rim & (w > 4), :3] = PINK[0]; over(o, k); un |= m
    o[edge(un), :3] = PINK[0]; return o

def ripple(c, amp, ph, k=1.25, fan=0):
    n = 16; c = spline(c, n); u = np.linspace(0, 1, n); _, nn = frame(c); return c+nn*(amp*u**.9*np.sin(2*math.pi*k*u-ph)-fan*u**1.7)[:, None]

HAIR_L, SCARF_L, HANG = 46., 45., 22.
# ---------- cloth / hair physics ----------
class Chain:
    def __init__(s, L, n, lift=0): s.n, s.l, s.p, s.lift = n, L/(n-1), None, lift
    def step(s, root, wind, ph, dt=1/60, floor=None):
        if s.p is None: s.p = np.array([root+np.array([-.8, .6])*s.l*i for i in range(s.n)], float); s.q = s.p.copy()
        v = (s.p-s.q)*.90; s.q = s.p.copy(); i = np.arange(s.n)
        f = np.zeros_like(s.p); f[:, 0] = wind[0]; f[:, 1] = 260+wind[1]-s.lift
        a = np.hypot(*wind)*.42+25; f[:, 1] += a*np.sin(ph-i*.95); f[:, 0] += .3*a*np.cos(ph-i*.7)
        s.p = s.p+v+f*dt*dt*2.2
        if floor is not None: q = s.p[:, 1] > floor; s.p[q, 1] = floor; s.p[q, 0] = s.p[q, 0]*.3+s.q[q, 0]*.7      # lies down and drags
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
# back: 1 once the bow is in the hand that holds it, 0 while she has no bow | hold: which hand, 'near' or 'far'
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
            na=(-10-3*br,24+5*br,6), fa=(8+3*br,24+5*br,6), wind=(-210-90*math.sin(a),20+50*math.cos(a)), blink=int(i in (22,23,24))))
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
    a, b = UPPER*short, FORE+HAND; L = min(max(math.hypot(*hand), abs(a-b)+.05), a+b-.6); at_ = math.degrees(math.atan2(*hand))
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

def lean_on(p, who, spot, w):
    """Move a hand onto a spot on the floor; w fades it in and out."""
    up, bend = reach(np.array(spot, float)-shoulders(p, skeleton(p)[1])[who == 'na'], 1); p[who] = np.array([p[who][0]+(up-p[who][0])*w, np.clip(p[who][1]+(bend-p[who][1])*w, *ELBOW), p[who][2]*(1-w)+(82-up-bend)*w*.45])
def hurt(n=62):
    """Recoils, staggers, her knees give way, she catches herself on her hands, then her arms fold, her head sinks onto them and her hair falls forward over it. The last frame is held."""
    F = dict(near=(-29,41,80), far=(-21,41,82)); S = dict(near=(-47,42,82), far=(-39,42,84))
    K = [(-1, standing()),
         (3,  grounded(hip=(-5,3),  lean=-19, bend=-8, tilt=-44, near=(-11,42,0),  far=(13,40,-16), na=(34,44,10), fa=(66,38,10), wind=(230,-260))),
         (8,  grounded(hip=(-8,6),  lean=-3,  bend=2,  tilt=18,  near=(-21,42,0),  far=(3,42,0),   na=(18,84,6),  fa=(26,78,6),  wind=(-160,-40))),
         (13, grounded(hip=(-8,12), lean=13,  bend=7,  tilt=44,  near=(-23,41,18), far=(0,42,4),   na=(2,40,4),   fa=(12,40,4),  wind=(-260,-160))),
         (18, grounded(hip=(-6,20), lean=9,   bend=4,  tilt=16,  **F, na=(-14,26,4), fa=(2,26,4), wind=(-260,-360))),
         (20.5, grounded(hip=(-6,18.6), lean=17, bend=7, tilt=46, **F, na=(4,34,4),  fa=(16,34,4), wind=(-220,0))),
         (25, grounded(hip=(-7,18.5), lean=68, bend=14, tilt=0,  **F, na=(20,30,0),  fa=(28,30,0),  wind=(-420,-160))),
         (28, grounded(hip=(-9,21),  lean=94, bend=12, tilt=66,  **F, na=(10,30,0),  fa=(18,30,0),  wind=(-300,60))),
         (32, grounded(hip=(-9,19.5), lean=88, bend=16, tilt=30, **F, na=(10,30,0),  fa=(18,30,0),  wind=(-300,-60))),
         (37, grounded(hip=(-10,20.5), lean=91, bend=18, tilt=60, **F, na=(10,40,0), fa=(18,40,0),  wind=(-260,-160))),
         (42, grounded(hip=(-13,21.5), lean=101, bend=20, tilt=150, **F, na=(8,78,0), fa=(60,26,0), wind=(500,-700))),
         (44, grounded(hip=(-13,22.5), lean=107, bend=20, tilt=186, **F, na=(2,86,0), fa=(66,22,0), wind=(1000,-200))),
         (47, grounded(hip=(-14,23), lean=104, bend=20, tilt=176, **F, na=(3,85,0),  fa=(66,22,0),  wind=(700,60))),
         (52, grounded(hip=(-16,29.6), lean=95, bend=20, tilt=184, **S, na=(4,85,0),  fa=(66,22,0),  wind=(420,60))),
         (56, grounded(hip=(-16,29), lean=96, bend=19, tilt=181, **S, na=(4,85,0),  fa=(66,22,0),  wind=(360,70))),
         (62, grounded(hip=(-16,29.6), lean=95, bend=20, tilt=184, **S, na=(4,85,0), fa=(66,22,0), wind=(330,80)))]
    P = keyed(K, n, dict(na=1, fa=1.4, tilt=1.2, head=1, bend=.8))
    for i, p in enumerate(P):
        w = float(np.interp(i, [21,27,37,42], [0,1,1,0])); w = w*w*(3-2*w)
        if w: lean_on(p, 'na', (104,134.5), w); lean_on(p, 'fa', (118,132.5), w)
        if i in (2,3,4,5,6) or i > 40: p['blink'] = 1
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
    """Her spine is a curve from the pelvis up: `lean` turns all of it, `bend` curls it, `ext` stretches it."""
    pel = BASE+p['hip']; h = np.linspace(0, 1, 31); a = np.radians(float(p['lean'])+1.5*float(p['bend'])*(h-.3)); step = (30+float(p['ext']))/30
    s = pel+np.vstack([[0,0], np.cumsum(np.stack([np.sin(a), -np.cos(a)], 1)[1:]*step, 0)])
    def at(r):
        k = np.clip(54-r[1], 0, 30); i = min(int(k), 29); f = k-i; g = a[i]+(a[i+1]-a[i])*f; o = 54-r[1]-k; c, q = math.cos(g), math.sin(g)
        return s[i]*(1-f)+s[i+1]*f+(r[0]-47)*np.array([c, q])+o*np.array([q, -c])
    neck = s[30]+p['head']*[.25,1]; t = math.radians(.35*float(p['tilt'])+.12*float(p['lean']))
    hd = lambda r: neck+np.array([[math.cos(t), -math.sin(t)], [math.sin(t), math.cos(t)]])@(np.asarray(r, float)-[47,24])
    return pel, at, neck, hd, s, math.degrees(t), math.degrees(a[24])
SPINE = np.stack([np.full(31, 445.), np.linspace(580, 280, 31)], 1)

def shoulders(p, at):
    """Far and near shoulder. They draw together when she folds right over, because we then see her from the side."""
    f = float(np.clip((float(p['lean'])-40)/45, 0, 1)); return at((54.3-5*f, 30)), at((38.4+4.5*f, 29.5))

def lowest(p, pel, at, hd, c):
    """How far down her body reaches once it is turned about c."""
    pts = [(hd((44,12)), 9), (at((47,36)), 8), (pel, 7)]; r = math.radians(float(p['spin']))
    for h, k in ((-4.5,'near'), (4.8,'far')): kn, an = ik(pel+[h,1], pel+p[k][:2], SHIN, SHIN); pts += [(kn, 7), (an, 5)]
    return max(c[1]+math.sin(r)*(q[0]-c[0])+math.cos(r)*(q[1]-c[1])+w for q, w in pts)

def draw(p, ch):
    pel, at, neck, hd, back, nod, chest = skeleton(p); tw, ht = float(p['twist']), float(p['hipt']); sh = p['shot']; spin = float(p['spin']) % 360
    PAGE.turn()
    if spin:
        c = pel+[5,-10]; to = c+[0, GROUND-lowest(p, pel, at, hd, c)] if p['floor'] and p['spin'] > 0 else c      # toppling: rest whatever is lowest on the floor
        PAGE.turn(spin, c, to)
    o = blank(); fs, ns = shoulders(p, at); fs, ns = fs+[-tw,.25*abs(tw)], ns+[tw,.25*abs(tw)]; short = float(p['short']); fh, nh = hand_at(fs, *p['fa']), hand_at(ns, *p['na'], short)
    out, far = float(p['back']) >= .35, p['hold'] == 'far'; held = bow(fh if far else nh, float(p['bow']), sh is None) if out else None      # she only has the bow while she attacks
    over(o, cloth(ch['scarf'], 2.4, 3.8)); over(o, hair(ch['hair'], GROUND if p['floor'] and not spin else None))
    q0, q1 = at((36.5,31)), at((42.5,45)); m, t, s, nx, ny = tube(np.linspace(q0, q1, 12), np.full(12, 3.1)); over(o, ink(m, .45+.35*nx, LEATHER)); over(o, rigid(QUIVER, (330,310), at((35.5,27)), chest))
    if out and far: over(o, held)
    tip = .3*float(p['lean'])+.38*max(0, float(p['lean'])-40)-.3*max(0, float(p['bend'])-9); g = math.radians(tip); side = np.array([math.cos(g), math.sin(g)]); low = np.array([-math.sin(g), math.cos(g)])      # her hips follow once she folds forward
    over(o, arm(fs, *p['fa'], True)); over(o, leg(pel+side*(4.8-ht)+low, pel+p['far'][:2], p['far'][2], True)); over(o, leg(pel-side*(4.8-ht)+low, pel+p['near'][:2], p['near'][2], False))
    over(o, rigid(BACK, (445,280), neck, nod)); over(o, bent(TORSO, back, SPINE, 14)); over(o, rigid(HIPS, (445,580), pel, tip))
    over(o, rigid(BLINK if p['blink'] else FACE, (445,280), neck, nod)); d = ch['sash'][-1]-ch['sash'][0]
    over(o, rigid(JHUMKA, (404,222), hd(rig(404,222)), float(np.clip(-math.degrees(math.atan2(d[0], max(d[1], 1))), -35, 35))))      # her earring swings
    if out and not far: over(o, held)
    if sh: shot(o, fh, nh, float(p['bow']), *sh)
    over(o, arm(ns, *p['na'], False, short)); rim = edge(o[..., 3] > 0) & (o[..., :3].sum(-1) > 210); rim &= ~((o[..., 2] > o[..., 0]) & (o[..., 1] > 180)); o[rim, :3] *= .45
    if p['floor']: o[int((GROUND+2)*SCALE):] = 0                       # nothing sinks into the floor
    return o.clip(0, 255).round().astype(np.uint8)

def render(poses, fps, loop, lead=None, settle=None):
    first = None; ch = {'hair': Chain(HAIR_L*1.2, 7), 'scarf': Chain(SCARF_L, 9), 'sash': Chain(HANG, 5)}
    sub = max(1, round(60/fps)); n = len(poses); frames = []; warm = lead or poses
    seq = warm*(math.ceil(150/(len(warm)*sub))+1 if loop else 2)+poses; start = len(seq)-n
    for k, p in enumerate(seq):
        q = seq[k-1] if k else p
        for j in range(sub):
            f = (j+1)/sub; mix = {a: q[a]*(1-f)+p[a]*f for a in KEYS}; pel, at, neck, hd = skeleton(mix)[:4]; fl = GROUND-1.5 if p['floor'] and not mix['spin'] else None; r = math.radians(float(mix['spin'])) if p['floor'] else 0; x, y = mix['wind']+[0,260]
            w = np.array([math.cos(r)*x+math.sin(r)*y, math.cos(r)*y-math.sin(r)*x-260])      # wind and gravity as she feels them mid-roll
            cyc = 2*math.pi*((k-start)*sub+j+1)/(n*sub) if loop else 2*math.pi*((k-start)*sub+j+1-(n+1)*sub)/60
            got = {'hair': ch['hair'].step(hd((40,13)), w, cyc, floor=fl), 'scarf': ch['scarf'].step(pel+[-9,-3], (w if mix['lean'] < 40 else np.minimum(w, [-60, 60]))*[1.1,1], cyc+2, floor=fl),
                   'sash': ch['sash'].step(pel+[2,-2], w*[.2,.3], cyc+1)}
        if k < start: continue
        left = n-(k-start)
        if settle is not None and left <= 10:                # ease the cloth into idle's first frame
            f = (11-left)/10; f = f*f*(3-2*f); mv = lambda g, q0: g[0]+(g-g[0])*(1-f)+(q0-q0[0])*f
            got = {a: mv(v, settle[a]) for a, v in got.items()}
        if first is None: first = got
        k2 = 1. if loop else .7
        frames.append(draw(p, {'hair': ripple(got['hair'], 4*k2, cyc, 1.1), 'scarf': ripple(got['scarf'], 3*k2, cyc+1), 'sash': got['sash']}))
    return frames, first

ANIMS = {'Idle': (idle(), 18, True), 'Sprint': (sprint(), 24, True), 'Jump': (jump(), 36, False), 'Attack': (attack(), 30, False), 'Dash': (dash(), 30, False), 'Hurt': (hurt(), 24, False),
         'JumpSummersaultForward': (flip(1), 30, False), 'JumpSummersaultBackward': (flip(-1), 30, False),
         'Walk': (walk(), 20, True), 'Crouch': (crouch(), 12, True), 'CrouchWalk': (crouch_walk(), 18, True), 'CrouchAttack': (attack(CROUCHED), 30, False), 'Combo': (attack(shots=3), 30, False), 'Hit': (hit(), 24, False)}      # Walk onward: art only, the game has no such moves yet
SETTLE = ('Jump', 'Attack', 'Combo', 'Hit')                             # moves that end back in idle
JUMP_PARTS = {'JumpStart': [0,5], 'JumpRise': [6,13], 'JumpApex': [14,19], 'JumpFall': [20,25], 'JumpLand': [26,35]}   # first, last
COLS = 20

def main(only=None):
    moves = {k: v for k, v in ANIMS.items() if not only or k in only}
    with ProcessPoolExecutor() as pool:
        rest = pool.submit(render, *ANIMS['Idle']).result()             # cloth at rest, for the others to settle into
        jobs = {k: pool.submit(render, p, fps, loop, None if loop else sprint() if k == 'Dash' else idle(), rest[1] if k in SETTLE else None) for k, (p, fps, loop) in sorted(moves.items(), key=lambda m: -len(m[1][0])) if k != 'Idle'}
        out = {k: rest[0] if k == 'Idle' else jobs[k].result()[0] for k in moves}
        # one shared palette, so colours never flicker between frames
        px = np.concatenate([f[f[..., 3] > 0][::23, :3] for v in out.values() for f in v])
        pal = Image.fromarray(px.reshape(1, -1, 3)).quantize(224, method=Image.Quantize.MEDIANCUT, dither=0).getpalette()[:672]
        pal = np.vstack([np.array(pal, np.uint8).reshape(-1, 3), GOLD, CYAN, PINK, [(250,246,238)]*3]).astype(np.uint8); pal = np.vstack([pal, np.repeat(pal[-1:], 256-len(pal), 0)]).tobytes()
        total = sum(map(len, out.values())); size = (W*COLS, H*math.ceil(total/COLS)); sheet = Image.new('RGBA', size); n = 0
        meta = {'frames': {}, 'meta': {'app': 'build_kaveri.py', 'image': 'Kaveri_Sheet.png', 'format': 'RGBA8888', 'scale': '1', 'size': {'w': size[0], 'h': size[1]}}}
        for name, ims in zip(out, pool.map(save, out, out.values(), [pal]*len(out), [moves[k][1:] for k in out])):
            for i, im in enumerate(ims):
                x, y = n % COLS*W, n//COLS*H; n += 1; sheet.paste(im, (x, y))
                meta['frames'][f'Kaveri_{name}_{i:02d}'] = dict(frame=dict(x=x,y=y,w=W,h=H), rotated=False, trimmed=False, spriteSourceSize=dict(x=0,y=0,w=W,h=H), sourceSize=dict(w=W,h=H), pivot=dict(x=CX/RW, y=GROUND/RH))
    sheet.save(f'{OUT}/Kaveri_Sheet.png'); json.dump(meta, open(f'{OUT}/Kaveri_Sheet.paper2dsprites', 'w'), indent=1)
    json.dump({'cell': [W, H], 'pivot_px': [CX*SCALE, GROUND*SCALE], 'animations': {k: dict(frames=len(p), fps=f, loop=l) for k, (p, f, l) in moves.items()}, 'jump_parts_first_last': JUMP_PARTS}, open(f'{OUT}/Kaveri_Animations.json', 'w'), indent=1)

def save(name, frames, pal, timing):
    """Single frames, a strip and a preview for one move."""
    d = f'{OUT}/Frames/{name}'; os.makedirs(d, exist_ok=True); ims, prev = [], []; strip = Image.new('RGBA', (W*len(frames), H)); up = int(40*SCALE); table = Image.new('P', (1, 1)); table.putpalette(pal)
    for old in os.listdir(d):
        if old.startswith(f'Kaveri_{name}_') and old.endswith('.png'): os.remove(f'{d}/{old}')
    for i, f in enumerate(frames):
        im = np.dstack([np.asarray(Image.fromarray(f[..., :3]).quantize(palette=table, dither=0).convert('RGB')), f[..., 3]]); im[im[..., 3] == 0] = 0; im = Image.fromarray(im); ims.append(im)
        im.save(f'{d}/Kaveri_{name}_{i:02d}.png'); strip.paste(im, (i*W, 0)); lift = 0
        if name == 'Jump' and 5 < i < 26: q = (i-5)/21; lift = round(150*SCALE*q*(1-q))      # preview only: show the arc
        if 'Summersault' in name and i > 5: q = (i-5)/(len(frames)-5); lift = round(150*SCALE*q*(1-q))
        bg = Image.new('RGBA', (W, H+up), (44,56,64,255)); bg.paste((96,84,66,255), (0,int(GROUND*SCALE)+up+3,W,H+up)); bg.alpha_composite(im, (0, max(0, up-lift)), (0, max(0, lift-up))); prev.append(bg.convert('RGB'))
    fps, loop = timing; strip.save(f'{OUT}/Kaveri_{name}.png'); t = [round(1000/fps)]*len(prev)
    if not loop: t[-1] = 500
    prev[0].save(f'{OUT}/Preview_{name}.gif', save_all=True, append_images=prev[1:], duration=t, loop=0, disposal=1); return ims

if __name__ == '__main__':
    if len(sys.argv) > 1: OUT = sys.argv[1]
    main(sys.argv[2:])
