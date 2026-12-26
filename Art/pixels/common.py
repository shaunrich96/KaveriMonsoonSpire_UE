"""Shared by the scripts here: colours, cells and the fine drawings"""
import io
import json
import os
import subprocess

import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
HERE = os.path.dirname(os.path.abspath(__file__))
ART = os.path.dirname(HERE)
LINE = (44, 18, 58)         # the levels' violet outline
SCALE = 0.6                 # the game shows Kaveri and the enemies at this size
CELL = 1 / SCALE            # pixels of a fine drawing in one new pixel, which is one Unreal unit
FINE = '888d095'            # the last commit with the fine drawings


def ramp(text):
    return np.array([[int(h[i:i + 2], 16) for i in (0, 2, 4)] for h in text.split()], float)


def lum(c):
    return c @ np.array([.35, .5, .15], c.dtype)


def hsv(c):
    mx, mn = c.max(-1), c.min(-1)
    d = mx - mn + 1e-6
    r, g, b = c[..., 0], c[..., 1], c[..., 2]
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    return h, d / (mx + 1e-6), mx / 255


def cells(a, ox, oy, W, H, S=CELL):
    """The mean of a in each of W x H cells of S pixels. The first cell's corner is at ox, oy."""
    q = 8
    y, x = (np.floor((np.arange(n * q) + .5) / q * S + o).astype(int) for n, o in ((H, oy), (W, ox)))
    inside = ((y >= 0) & (y < a.shape[0]))[:, None] & ((x >= 0) & (x < a.shape[1]))
    a = a.reshape(*a.shape[:2], -1)
    b = a[y.clip(0, a.shape[0] - 1)][:, x.clip(0, a.shape[1] - 1)] * inside[..., None]
    return b.reshape(H, q, W, q, -1).mean((1, 3))


def source(name):
    """A sheet as it was drawn: from git, or from the folder if FINE=folder is set (after a build script has redrawn it)."""
    def read(end):
        if os.environ.get('FINE') == 'folder':
            return open(os.path.join(ART, name + end), 'rb').read()
        return subprocess.run(['git', '-C', ART, 'show', '%s:Art/%s%s' % (os.environ.get('FINE', FINE), name, end)], capture_output=True, check=True).stdout
    return np.asarray(Image.open(io.BytesIO(read('.png'))).convert('RGBA')), json.loads(read('.paper2dsprites'))['frames']


def cut(sheet, frame):
    r = frame['frame']
    return sheet[r['y']:r['y'] + r['h'], r['x']:r['x'] + r['w']]


def pivot(frame):
    return frame['pivot']['x'] * frame['sourceSize']['w'], frame['pivot']['y'] * frame['sourceSize']['h']
