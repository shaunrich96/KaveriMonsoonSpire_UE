"""Turns a rendered picture into pixel art: few colours, clusters instead of gradients, dark outlines where something stands in front of something."""
import numpy as np, scipy.ndimage as ni
from PIL import Image
from scipy.spatial import cKDTree
BAYER = np.array([[0,8,2,10],[12,4,14,6],[3,11,1,9],[15,7,13,5]])/16.-.47
def load(path):
    a = np.asarray(Image.open(path).convert('RGBA')).astype(float); z = np.asarray(Image.open(path[:-4]+'_z.png')).astype(float); z = z[..., 0] if z.ndim > 2 else z; return a, z/(65535. if z.max() > 255 else 255.)*16
def lab(c): c = c/255.; return np.stack([c @ [.30, .59, .11]*1.5, (c[..., 0]-c[..., 1])*.9, (c[..., 2]-c[..., 1])*.7], -1)
def palette(pictures, n=72):
    from scipy.cluster.vq import kmeans2
    px = np.concatenate([p[p[..., 3] > 127][:, :3][::17] for p in pictures]); L = lab(px); c, k = kmeans2(L, n, minit='++', seed=3, iter=25); return np.array([px[k == i].mean(0) for i in range(n) if (k == i).any()])
def pixel(a, z, pal, line=.10, dither=9., rim=.4):
    on = a[..., 3] > 127; c = a[..., :3].copy(); lum = c.mean(-1); soft = ni.gaussian_filter(lum, 1.2); c = c+((lum-soft)*.7)[..., None]                     # crisper
    zz = np.where(on, z, 99.); near = ni.minimum_filter(zz, footprint=[[0,1,0],[1,1,1],[0,1,0]]); jump = zz-near; shade = np.where(on & (jump > line), np.where(jump > .5, .38, .58), 1.); c = c*shade[..., None]
    c[on & ~ni.binary_erosion(on, border_value=1)] *= rim
    H, W = on.shape; c = c+np.tile(BAYER, (H//4+1, W//4+1))[:H, :W, None]*dither; _, k = cKDTree(lab(pal)).query(lab(np.clip(c, 0, 255))); o = np.zeros_like(a); o[..., :3] = pal[k]; o[..., 3] = on*255.; return o
def big(a, k=2): return np.repeat(np.repeat(a, k, 0), k, 1)
def dull(a, much): o = a.copy(); o[..., :3] = a[..., :3]*(1-much)+a[..., :3].mean(-1, keepdims=True)*much; return o
def fade(a, air, much): """Mixes in the colour of the air"""; o = a.copy(); t = np.asarray(much)[..., None] if np.ndim(much) else much; o[..., :3] = a[..., :3]*(1-t)+np.array(air, float)*t; return o
def over(under, top, x, y):
    h, w = top.shape[:2]; a, b = max(0, -y), min(h, under.shape[0]-y); m = top[a:b, :, 3:]/255.; r = under[y+a:y+b, x:x+w]; r[..., :3] = r[..., :3]*(1-m)+top[a:b, :, :3]*m; r[..., 3:] = np.maximum(r[..., 3:], top[a:b, :, 3:])
