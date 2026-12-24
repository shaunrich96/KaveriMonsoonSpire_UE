"""Finds Kaveri's poses on the two move sheets and lifts them off the background. Used by build_kaveri.py."""
import os
import numpy as np
from PIL import Image
from scipy import ndimage as ndi

HERE = os.path.dirname(os.path.abspath(__file__))
EIGHT = np.ones((3,3))
# move: (sheet, x0, y0, x1, y1, floor line, number of poses)
ROWS = dict(
    Idle=('dark', 415,11,1450,119, 116, 8), Walk=('dark', 415,124,1460,216, 213, 8), CrouchIdle=('dark', 415,328,815,410, 404, 4), CrouchWalk=('dark', 992,330,1520,410, 404, 6),
    Jump=('dark', 495,413,1320,508, 504, 8), Attack=('dark', 325,512,1405,605, 601, 9), Combo=('dark', 310,609,1505,698, 693, 12), CrouchAttack=('dark', 178,712,612,796, 790, 5),
    Hit=('dark', 742,706,946,796, 790, 3), Run=('light', 146,40,1425,276, 270, 7), CrouchReady=('light', 150,325,1430,490, 484, 6), Sprint=('light', 146,540,1530,755, 747, 8), Death=('light', 140,788,1512,1000, 991, 8))

def dark():
    a = np.asarray(Image.open(os.path.join(HERE, 'moves_dark.png'))).astype(float); c, al = a[..., :3], a[..., 3]
    body = (al > 150) & ((c.max(-1) > 92) | ((c.max(-1)-c.min(-1) > 34) & (al > 215)))     # the sheet's own transparency separates her from the glow
    m = ndi.binary_closing(body, EIGHT) | (ndi.binary_dilation(body) & (al > 120)); return c, m
def light():
    c = np.asarray(Image.open(os.path.join(HERE, 'moves_light.png')).convert('RGB'))[...].astype(float)
    c[100:118, 838:854] = c[103:113, 653:663] = 255                       # stray strokes beside her hand
    sat = c.max(-1)-c.min(-1)
    pale = (c.min(-1) > 150) & (sat < 26); lab, n = ndi.label(pale); size = ndi.sum(pale, lab, range(n+1))
    m = ~(pale & (size[lab] > 12))                                       # small pale spots are her eyes
    for _ in range(2): m &= ~(ndi.binary_dilation(~m, EIGHT) & (c.min(-1) > 105) & (sat < 90))      # blended rim
    return c, m

def shrink(c, m, k):
    """Whole-number box shrink that ignores the background."""
    h, w = (m.shape[0]+k-1)//k*k, (m.shape[1]+k-1)//k*k; c = np.pad(c, ((h-m.shape[0],0),(0,w-m.shape[1]),(0,0))); m = np.pad(m, ((h-m.shape[0],0),(0,w-m.shape[1])))
    f = lambda a: a.reshape(h//k, k, w//k, k).sum((1,3)); n = f(m*1.); return np.stack([f(c[..., i]*m) for i in range(3)], -1)/np.maximum(n, 1)[..., None], n >= k*k/2

def poses():
    """{move: [(rgba, x of its left edge on the sheet, rows below the floor line)]}, about 98 px tall when standing."""
    sheets = dict(dark=(*dark(), 1), light=(*light(), 2)); out = {}
    for name, (sheet, x0, y0, x1, y1, floor, count) in ROWS.items():
        c, m, k = sheets[sheet]; c, m = c[y0:y1, x0:x1], m[y0:y1, x0:x1]; lab, n = ndi.label(m, EIGHT); size = ndi.sum(m, lab, range(1, n+1))
        big = np.sort(1+np.argsort(size)[::-1][:count]); boxes = ndi.find_objects(lab); mid = {b: (boxes[b-1][1].start+boxes[b-1][1].stop)/2 for b in big}; owner = np.zeros(n+1, int)
        for i in range(1, n+1):                                          # loose locks and arrow tips belong to the nearest pose
            if i in big: owner[i] = i
            elif size[i-1] >= 5*k*k:
                s = boxes[i-1][1]; gap = {b: max(boxes[b-1][1].start-s.stop, s.start-boxes[b-1][1].stop) for b in big}; b = min(gap, key=gap.get); owner[i] = b if gap[b] < 14*k else 0
        out[name] = []
        for b in sorted(big, key=mid.get):
            q = owner[lab] == b; ys, xs = np.nonzero(q); l, r = xs.min(), xs.max()+1; t = ys.min(); bot = min(floor+1-y0, m.shape[0])
            bot = max(bot, ys.max()+1); bot += (bot-(floor+1-y0)) % k; q = q[t:bot, l:r]; rgb = c[t:bot, l:r]
            if sheet == 'light': q = q & ~((rgb.min(-1) > 150) & (np.ptp(rgb, axis=-1) < 26) & (np.arange(q.shape[0])[:, None] > 54))      # gaps between arm and body
            if q.shape[0] < bot-t: q = np.pad(q, ((0,bot-t-q.shape[0]),(0,0))); rgb = np.pad(rgb, ((0,bot-t-rgb.shape[0]),(0,0),(0,0)))
            rgb, q = shrink(rgb, q, k); out[name].append((np.dstack([rgb, q*255.]), (x0+l)//k, (bot-(floor+1-y0))//k))
    return out
