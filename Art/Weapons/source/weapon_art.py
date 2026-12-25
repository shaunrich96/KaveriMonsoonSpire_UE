"""Draws Kaveri's weapons. The Thunder Bow is not here: it comes from the bow shot picture, see Art/Kaveri/source.

Each weapon points right with her grip at (0, 0), in sprite pixels, and is drawn T times larger so it can be turned without turning ragged.
"""
import math
import numpy as np
import scipy.ndimage as ni

T = 4
TAU = 2*math.pi
# Four tones of light for each weapon, brightest first. Weapons form and fade in their own light
LIGHT = {'Blade': [(255,253,232), (255,226,128), (242,168,50), (150,84,22)],
         'Bow':   [(236,255,255), (150,236,244), (74,184,212), (34,104,140)],
         'Gourd': [(232,255,250), (128,240,224), (36,186,180), (14,100,118)],
         'Bell':  [(255,247,222), (255,200,110), (238,128,44), (142,56,22)],
         'Lotus': [(255,240,250), (255,170,222), (226,80,170), (126,30,108)]}
# Ramps from shadow to shine
GOLD  = [(74,36,14), (132,74,20), (190,120,30), (232,170,52), (252,214,104), (255,246,190)]
STEEL = [(38,48,84), (70,92,140), (112,144,188), (160,194,224), (208,232,246), (250,255,255)]
INDIGO = [(20,20,52), (28,34,82), (38,52,116), (52,76,150), (76,108,184), (120,156,214)]
WOOD  = [(52,22,18), (88,40,26), (128,62,34), (166,90,46), (200,124,68), (234,172,110)]
BRONZE = [(58,28,18), (102,54,24), (150,86,32), (196,124,46), (230,170,78), (255,226,150)]
TEAL  = [(10,34,48), (14,58,74), (20,88,100), (30,122,128), (62,162,158), (150,222,208)]
PETAL = [(92,20,72), (150,34,98), (204,58,128), (238,102,160), (252,160,196), (255,222,236)]
CORD  = [(96,20,40), (150,32,54), (204,58,76), (238,110,112)]

class Sheet:
    def __init__(s, x0, x1, y):
        s.x0, s.y0 = x0, -y; h, w = 2*y*T, (x1-x0)*T; s.im = np.zeros((h, w, 4), np.float32)
        yy, xx = np.mgrid[0:h, 0:w]; s.u, s.v = (xx+.5)/T+x0, (yy+.5)/T-y
    def put(s, m, ramp, shade):
        """Flat bands of colour, light to dark, with a little weave where two bands meet."""
        r = np.array(ramp, np.float32); weave = (((np.floor(s.u)+np.floor(s.v)) % 2)-.5)*.35
        i = np.clip(np.floor(np.broadcast_to(shade, s.u.shape)*len(r)+weave), 0, len(r)-1).astype(int); s.im[m, :3] = r[i[m]]; s.im[m, 3] = 255
    def ball(s, u, v, r, ramp, squash=1.):
        a, b = (s.u-u)/(r*squash), (s.v-v)/r; d = a*a+b*b; z = np.sqrt(np.clip(1-d, 0, 1)); s.put(d < 1, ramp, .12+.86*np.clip(-.45*a-.6*b+.62*z, 0, 1))
    def lathe(s, us, rs, ramp, mid=0, lift=0.):
        """A turned shape: rs gives its radius along us."""
        r = np.interp(s.u, us, rs, left=0, right=0); q = np.clip((s.v-mid)/np.maximum(r, .01), -1, 1); m = (np.abs(s.v-mid) < r) & (s.u >= us[0]) & (s.u <= us[-1])
        slope = np.interp(s.u, us, np.gradient(np.array(rs, float), np.array(us, float))); s.put(m, ramp, np.clip(.60-.52*q-.30*q*q-.12*slope+.35*np.exp(-((q+.45)/.13)**2)+lift, 0, .999)); return m, q
    def ink(s, m, col=(40,20,30)): s.im[m & (s.im[..., 3] > 0), :3] = col

def veena_blade():
    s = Sheet(-56, 164, 44); u, v = s.u, s.v
    bow = lambda x: -17*np.clip((x-20)/134, 0, 1.2)**1.9                                # the blade curves up towards its point
    # blade: narrow at the guard, broad in the last third like a temple guardian's sword
    top = bow(u)-np.interp(u, [18, 40, 100, 124, 156], [6.5, 6, 8.5, 9, 0]); low = bow(u)+np.interp(u, [18, 40, 96, 126, 156], [6.5, 7.5, 12, 11, 0]); m = (u > 18) & (u < 156) & (v > top) & (v < low)
    t = (v-top)/np.maximum(low-top, .1); s.put(m, STEEL, np.where(t > .66, .62+.9*(t-.66), .40)+.10*np.sin(u/9)*(t > .66))
    s.put(m & (v < top+2.2), GOLD, .72)                                                 # gilded back
    board = m & (t > .20) & (t < .62) & (u < 126); s.put(board, INDIGO, .30+.5*(t-.2))   # the finger board of a veena, frets and all
    fret = np.zeros_like(m)
    for k in range(15): p = 26+101*(1-2**(-k/11))/(1-2**(-14/11)); fret |= np.abs(u-p) < .75
    s.put(board & fret, GOLD, .80)
    for k, q in enumerate((.32, .50)): s.put(m & (np.abs(t-q)*(low-top) < .55) & (u < 132-5*k), [LIGHT['Blade'][1], LIGHT['Blade'][0]], .5+.5*np.sin(u/5+k))
    # grip and guard
    s.lathe([-13, -6, 4, 14], [4.6, 4.0, 4.4, 4.8], WOOD)
    for p in (-10, -5, 0, 5, 10): s.put((np.abs(u-p-.25*v) < .9) & (np.abs(v) < 4.4), GOLD, .55-.05*v)
    for k in range(5):                                                                 # lotus guard
        a = math.radians(-64+32*k); c, d = math.cos(a), math.sin(a); p, q = (u-12)*c+v*d, -(u-12)*d+v*c; r = 4.0*np.sin(np.clip(p/15, 0, 1)*math.pi)**.7; s.put((p > 0) & (p < 15) & (np.abs(q) < r), GOLD, .42+.03*p-.08*q)
    s.ball(13, 0, 5, GOLD)
    # the veena's gourd is the pommel, with its rosette; a carved scroll curls behind it
    for a in np.linspace(0, 1, 60):
        w = a*7.5; r = 8.5*(1-a)+1; s.ball(-43-r*math.sin(w), -1-r*math.cos(w), 3.0-1.4*a, GOLD)
    s.ball(-26, 0, 14, WOOD); d = np.hypot(u+26, v); s.put((d > 9.4) & (d < 10.6), GOLD, .62-.03*v); s.put((d < 6), GOLD, .55-.05*v)
    for k in range(8): a = k*TAU/8+.2; s.put(np.hypot(u+26-3.6*math.cos(a), v-3.6*math.sin(a)) < 1.1, WOOD, .1)
    s.ball(-26, 0, 1.8, GOLD); s.lathe([-14, -12, -10], [6, 6.6, 5], GOLD); return s

def gourd():
    s = Sheet(-66, 48, 50); u, v = s.u, s.v
    m, q = s.lathe([-58, -56, -50, -42, -32, -22, -14, -8, -2, 4, 10, 16, 20], [2, 9, 18, 23.5, 25.5, 22, 14, 8, 6.5, 7.6, 9.5, 8.6, 6], TEAL)
    bend = u+4*q*q                                                                      # bands follow the round of the shape
    for a, b in ((-50, -46.5), (-19, -15.5)): s.put(m & (bend > a) & (bend < b), GOLD, .66-.42*q)
    wave = np.abs(bend+32-4.0*np.sin(q*8.5)); s.put(m & (wave < 1.25) & (np.abs(q) < .95), GOLD, .70-.4*q); wave = np.abs(bend+39-3.0*np.sin(q*8.5+1)); s.put(m & (wave < .8) & (np.abs(q) < .9), TEAL, .93)
    s.lathe([17, 20, 24, 28, 30], [6.5, 6, 6.5, 10, 10.5], GOLD); s.put(((u-30)/3)**2+(v/9)**2 < 1, LIGHT['Gourd'][::-1], .55+.5*np.exp(-(v/5)**2))      # the mouth glows
    s.lathe([-4, -2, 0, 2], [7.6, 8.4, 8.4, 7.6], CORD)                                  # red cord and tassel
    for k in range(26): p = k/25; s.ball(-2-7*p-3*math.sin(p*5), 7+20*p, 1.7, CORD)
    s.ball(-10, 29, 3.2, GOLD); s.put((v > 31) & (v < 41) & (np.abs(u+10) < 1.5+.32*(v-31)), CORD, .75-.45*((np.floor(u*1.0)) % 2)); return s

def bell():
    s = Sheet(-34, 104, 48); u, v = s.u, s.v
    s.ball(84, 0, 7, BRONZE); s.lathe([70, 84], [2.4, 2.4], BRONZE, lift=-.2)            # clapper
    m, q = s.lathe([16, 18, 22, 28, 38, 50, 62, 70, 75, 79, 80], [6, 13, 18.5, 21.5, 23.5, 25, 28, 32, 36, 37.5, 36], BRONZE); bend = u+3.5*q*q
    s.put(m & (bend > 80.2), BRONZE, .08)
    for p in (30, 34, 60, 64): s.ink(m & (np.abs(bend-p) < .6), BRONZE[0]); s.put(m & (np.abs(bend-p-1.2) < .6), BRONZE, .86-.35*q)
    a = np.arcsin(np.clip(q, -1, 1)); k = (a/(math.pi/7)+.5) % 1-.5                       # lotus petals engraved round the waist
    leaf = np.abs(k)-.46*np.sqrt(np.clip(1-((bend-46)/10.5)**2, 0, 1)); s.ink(m & (np.abs(leaf) < .055) & (np.abs(bend-46) < 11), BRONZE[0]); s.put(m & (leaf < -.10) & (np.abs(bend-46) < 9), BRONZE, .78-.45*q); s.put(m & (np.abs(k) < .06) & (np.abs(bend-46) < 6), BRONZE, .2)
    for j in range(-3, 4): r = 33*math.sin(j*.42); s.ball(72.5-2.5*math.sin(j*.42)**2, r, 1.7, GOLD)
    s.lathe([-16, -10, 0, 10, 16], [4.2, 3.8, 4.4, 3.8, 5], WOOD)
    for p in (-13, -4, 4, 12): s.lathe([p-1.4, p, p+1.4], [5, 5.8, 5], GOLD)
    s.lathe([13, 16, 19], [7, 9.5, 7], GOLD); s.ball(-21, 0, 7, GOLD); s.put(np.hypot(u+21, v) < 3, BRONZE, .1); s.ball(-29, 0, 2.6, GOLD); return s

def lotus():
    s = Sheet(-36, 36, 36); u, v = s.u, s.v
    for ring, (n, far, wide, off) in enumerate(((8, 31, 8.2, 0), (8, 21, 6.4, .5))):
        for k in range(n):
            a = (k+off)*TAU/n; c, d = math.cos(a), math.sin(a); p, q = u*c+v*d, -u*d+v*c; t = np.clip(p/far, 0, 1); r = wide*np.sin(np.clip(t**.8, 0, 1)*math.pi)**.62; m = (p > 2) & (p < far) & (np.abs(q) < r)
            s.put(m, PETAL, .20+.62*t+.10*ring-.10*np.abs(q)/wide-.10*d); s.put(m & (np.abs(q) > r-1.25), GOLD if ring == 0 else PETAL, .74-.2*d if ring == 0 else .95); s.put(m & (np.abs(q) < .5) & (t < .8), PETAL, .25)
            if ring == 0: s.put((p > far-7) & (p < far+3.5) & (np.abs(q) < (far+3.5-p)*.36), STEEL, .72-.15*q)
    s.ball(0, 0, 7.5, GOLD)
    for k in range(7): a = k*TAU/6; r = 0 if k == 6 else 3.9; s.put(np.hypot(u-r*math.cos(a), v-r*math.sin(a)) < 1.1, BRONZE, .15)
    return s

def all_weapons(): return {'Blade': veena_blade(), 'Gourd': gourd(), 'Bell': bell(), 'Lotus': lotus()}

def turned(s, shape, at, deg, scale=1., flip=1):
    """The weapon on an empty picture, its grip at `at` and pointing `deg` (0 down, 90 forward, 180 up). Returns colours and how far each pixel is from the grip along it."""
    h, w = shape; y, x = np.mgrid[0:h, 0:w].astype(np.float32); r = math.radians(deg); c, d = math.sin(r), math.cos(r); o = np.zeros((h, w, 4), np.float32); votes = np.zeros((h, w), np.float32); col = np.zeros((h, w, 3), np.float32)
    for dx, dy in ((-.25,-.25), (.25,-.25), (-.25,.25), (.25,.25)):
        a, b = (x+dx-at[0])/scale, (y+dy-at[1])/scale; i = np.floor(((a*c+b*d)-s.x0)*T).astype(int); j = np.floor(((-a*d+b*c)*flip-s.y0)*T).astype(int)
        ok = (i >= 0) & (i < s.im.shape[1]) & (j >= 0) & (j < s.im.shape[0]); i[~ok] = 0; j[~ok] = 0; q = s.im[j, i]; m = ok & (q[..., 3] > 0); col[m] += q[m][:, :3]; votes += m
    m = votes >= 2; o[m, :3] = col[m]/votes[m][:, None]; o[m, 3] = 255; return o
