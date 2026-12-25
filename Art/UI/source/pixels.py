"""Small pixel-art toolkit: shapes are masks on a grid, and light is a number from 0 to 1 that picks a colour from a ramp."""
import math
import numpy as np
import scipy.ndimage as ni
from PIL import Image, ImageDraw

INK = (30, 16, 26)


def ramp(*colors):
    return np.array([tuple(int(c[i:i+2], 16) for i in (0, 2, 4)) for c in colors], np.uint8)


# Dark to light
GOLD = ramp('4a2412', '7d4318', 'b56a1c', 'e09a2e', 'f7c84e', 'fff0a0')
BRASS = ramp('38200f', '5e3817', '8a5a22', 'b98336', 'dcb25a', 'f6e09a')
RUBY = ramp('3a0716', '6d0b22', 'a8142f', 'd92a3f', 'f55b5b', 'ffb3a0')
WATER = ramp('0d2a66', '17489c', '2277cf', '3fa9ef', '86dcfb', 'e6fdff')
LEAF = ramp('16331c', '245528', '3b7b2f', '62a33a', '98c94f', 'd4ee86')
CREAM = ramp('6e5846', 'a48c70', 'd0bb98', 'ecdfc0', 'fbf6e2', 'ffffff')
PINK = ramp('5c1238', '972056', 'd13f7f', 'f0709f', 'ffa9c2', 'ffe3ea')
NAVY = ramp('0a0e24', '10183a', '172350', '20306a', '2f4588', '4a66ac')
EMBER = ramp('3d0a12', '7a1518', 'b82a1c', 'e2521f', 'f98f35', 'ffd77a')


class Art:
    def __init__(self, w, h=None):
        self.w, self.h = w, h or w
        self.y, self.x = np.mgrid[0:self.h, 0:self.w] + 0.5
        self.im = np.zeros((self.h, self.w, 4), np.uint8)

    def disc(self, cx, cy, rx, ry=None):
        return ((self.x-cx)/rx)**2 + ((self.y-cy)/(ry or rx))**2 < 1

    def box(self, x0, y0, x1, y1, cut=0):
        """A rectangle, with its corners cut at 45 degrees."""
        inside = (self.x > x0) & (self.x < x1) & (self.y > y0) & (self.y < y1)
        dx = np.minimum(self.x-x0, x1-self.x)
        dy = np.minimum(self.y-y0, y1-self.y)
        return inside & (dx+dy > cut)

    def diamond(self, cx, cy, rx, ry=None):
        return np.abs(self.x-cx)/rx + np.abs(self.y-cy)/(ry or rx) < 1

    def poly(self, points):
        big = Image.new('L', (self.w*4, self.h*4))
        ImageDraw.Draw(big).polygon([(px*4, py*4) for px, py in points], fill=255)
        return np.array(big.resize((self.w, self.h), Image.BOX)) > 127

    def line(self, points, wide):
        big = Image.new('L', (self.w*4, self.h*4))
        d = ImageDraw.Draw(big)
        d.line([(px*4, py*4) for px, py in points], fill=255, width=round(wide*4), joint='curve')
        for px, py in points:
            d.ellipse([px*4-wide*2, py*4-wide*2, px*4+wide*2, py*4+wide*2], fill=255)
        return np.array(big.resize((self.w, self.h), Image.BOX)) > 127

    def put(self, mask, colors, light=0.5):
        level = np.clip(np.broadcast_to(np.asarray(light, float), mask.shape)*len(colors), 0, len(colors)-1).astype(int)
        self.im[mask, :3] = colors[level][mask]
        self.im[mask, 3] = 255

    def ink(self, mask, color=INK):
        self.im[mask] = (*color, 255)

    def ball(self, cx, cy, rx, ry=None):
        """Light on a round thing, from the upper left."""
        ry = ry or rx
        u, v = (self.x-cx)/rx, (self.y-cy)/ry
        z = np.sqrt(np.clip(1-u*u-v*v, 0, 1))
        return np.clip(0.18 + 0.78*(-0.45*u - 0.6*v + 0.66*z), 0, 0.99)

    def outline(self, color=INK):
        solid = self.im[..., 3] > 0
        edge = ni.binary_dilation(solid) & ~solid
        self.im[edge] = (*color, 255)
        return self

    def glow(self, color, reach, strength):
        """Soft light behind the picture."""
        solid = self.im[..., 3] == 255
        far = ni.distance_transform_edt(~solid)
        alpha = np.clip(1-far/reach, 0, 1)**2*strength*255
        alpha = (alpha/24).astype(int)*24    # in steps, like the rest
        m = ~solid & (alpha > 0)
        self.im[m, :3] = color
        self.im[m, 3] = alpha[m]
        return self

    def picture(self, zoom=1):
        im = Image.fromarray(self.im)
        return im.resize((self.w*zoom, self.h*zoom), Image.NEAREST)


def petal(cx, cy, turn, start, end, wide):
    """The outline of a pointed petal. turn: degrees clockwise from up."""
    a = math.radians(turn)
    out, side = (math.sin(a), -math.cos(a)), (math.cos(a), math.sin(a))
    left, right = [], []
    for i in range(13):
        t = i/12
        w = wide*math.sin(math.pi*t**0.8)
        d = start+(end-start)*t
        left.append((cx+out[0]*d+side[0]*w, cy+out[1]*d+side[1]*w))
        right.append((cx+out[0]*d-side[0]*w, cy+out[1]*d-side[1]*w))
    return left+right[::-1]
