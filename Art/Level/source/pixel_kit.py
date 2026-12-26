"""Tools for drawing pixel art by rule: whole pixels, few flat tones for each material, hard edges, no blending and no noise.

A picture is drawn at its real pixel size and enlarged at the very end, so every pixel is the same size: PIXEL x PIXEL units in the game.
A material is a ramp: a list of colours from the darkest to the lightest. Shadows lean to violet and lights to yellow, instead of only going darker.
"""
import math, random
import numpy as np
from PIL import Image, ImageDraw

PIXEL = 4
def rgb(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))
def ramp(text): return [rgb(h) for h in text.split()]

class Art:
    def __init__(self, w, h, fill=None): self.w, self.h = w, h; self.im = Image.new('RGBA', (w, h), (*fill, 255) if fill else (0, 0, 0, 0)); self.d = ImageDraw.Draw(self.im)
    def rect(self, x, y, w, h, c):
        if w > 0 and h > 0: self.d.rectangle([x, y, x + w - 1, y + h - 1], fill=(*c, 255))
    def poly(self, pts, c): self.d.polygon([(round(a), round(b)) for a, b in pts], fill=(*c, 255))
    def oval(self, x, y, w, h, c): self.d.ellipse([x, y, x + w - 1, y + h - 1], fill=(*c, 255))
    def disc(self, x, y, r, c): self.oval(round(x - r), round(y - r), round(2 * r) + 1, round(2 * r) + 1, c)
    def line(self, pts, c, w=1): self.d.line([(round(a), round(b)) for a, b in pts], fill=(*c, 255), width=w)
    def dot(self, x, y, c):
        if 0 <= x < self.w and 0 <= y < self.h: self.im.putpixel((int(x), int(y)), (*c, 255))
    def put(self, other, x, y, wrap=False):
        """Lays another picture on this one. wrap: what sticks out on one side comes back on the other"""
        for dx in ((-self.w, 0, self.w) if wrap else (0,)):
            X, Y = round(x) + dx, round(y); cx, cy = max(0, -X), max(0, -Y)
            if cx < other.w and cy < other.h and X < self.w and Y < self.h: self.im.alpha_composite(other.im, (max(0, X), max(0, Y)), (cx, cy, other.w, other.h))
    def stamp(self, x, y, rows, colours):
        """Rows of text, one character for a pixel: a digit is a tone of the ramp, a dot is left alone"""
        for j, row in enumerate(rows):
            for i, ch in enumerate(row):
                if ch != '.': self.dot(x + i, y + j, colours[int(ch, 16)])
    def mask(self): return np.asarray(self.im)[..., 3] > 0
    def tint(self, where, c): a = np.array(self.im); a[where] = (*c, 255); self._set(a)
    def swap(self, where, table):
        """Exchanges colours inside a region: how a shadow falls on something without blending"""
        a = np.array(self.im); b = a.copy()
        for old, new in table.items(): b[where & (a[..., :3] == old).all(-1), :3] = new
        self._set(b)
    def _set(self, a): self.im = Image.fromarray(a, 'RGBA'); self.d = ImageDraw.Draw(self.im)
    def outlined(self, c, corners=False):
        """The same picture with a line of one pixel round it"""
        o = Art(self.w + 2, self.h + 2); o.im.paste(self.im, (1, 1)); a = np.array(o.im); m = a[..., 3] > 0; p = np.pad(m, 1)
        near = p[:-2, 1:-1] | p[2:, 1:-1] | p[1:-1, :-2] | p[1:-1, 2:]
        if corners: near |= p[:-2, :-2] | p[2:, 2:] | p[:-2, 2:] | p[2:, :-2]
        a[near & ~m] = (*c, 255); o._set(a); return o
    def flipped(self): o = Art(self.w, self.h); o.im = self.im.transpose(Image.FLIP_LEFT_RIGHT); o.d = ImageDraw.Draw(o.im); return o
    def recoloured(self, f):
        """Every colour through f, for a row that stands further away"""
        a = np.array(self.im); m = a[..., 3] > 0; cs, k = np.unique(a[m][:, :3], axis=0, return_inverse=True); a[m, :3] = np.array([f(tuple(int(v) for v in c)) for c in cs], np.uint8)[k.reshape(-1)]; o = Art(self.w, self.h); o._set(a); return o
    def big(self): a = np.asarray(self.im).astype(float); return np.repeat(np.repeat(a, PIXEL, 0), PIXEL, 1)

def turned(profile, R, light=-.35, tones=(.93, .62, -.05, -.55)):
    """Something made on a wheel: half-widths from top to bottom, in flat bands of light"""
    w = max(profile) * 2; a = Art(w, len(profile))
    for y, half in enumerate(profile):
        for x in range(w):
            u = (x - w / 2 + .5) / half
            if abs(u) < 1:
                s = 1 - abs(u - light) * 1.25 - .28 * (y / len(profile)); t = sum(s > k for k in (-.32, .12, .62)); a.dot(x, y, R[min(t, len(R) - 1)])
    return a

def lumps(circles, w, h, R, lean=(-.22, -.30)):
    """Round masses, such as clouds, heaps and bushes: each tone is the same circles, smaller and pushed towards the light"""
    a = Art(w, h)
    for t, c in enumerate(R):
        k = 1 - t * .26
        for x, y, r in circles: a.disc(x + lean[0] * r * t, y + lean[1] * r * t, r * k, c)
    return a
