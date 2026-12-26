"""Finds Kaveri's head in a drawing by comparing it with the one in her standing pose, turned every way.

Run by itself, it looks through all her frames and writes head.json.
"""
import glob
import json
import os
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image
from skimage.feature import match_template

from common import ART, HERE

FRAMES = os.path.join(ART, 'Kaveri', 'Frames')
FACE = (196, 60, 250, 124)
MIDDLE = ((FACE[0] + FACE[2]) / 2, (FACE[1] + FACE[3]) / 2)


def flat(im):
    b = Image.new('RGBA', im.size, (120, 120, 120, 255))
    b.alpha_composite(im)
    return np.asarray(b.convert('RGB')).astype(np.float32)[..., 1]


def half(im, size):
    return np.asarray(Image.fromarray(flat(im).astype(np.uint8)).resize(size, Image.BOX)).astype(np.float32)


def _turned():
    stand = Image.open(os.path.join(FRAMES, 'Idle', 'Kaveri_Idle_00.png')).convert('RGBA')
    x, y = MIDDLE
    return {d: half(stand.rotate(-d, Image.BICUBIC, center=MIDDLE).crop((int(x - 22), int(y - 26), int(x + 22), int(y + 26))), (22, 26)) for d in range(-180, 180, 12)}


TURNED = _turned()


def find(im, angles=TURNED):
    """How sure it is, the angle, and x and y."""
    s = np.pad(half(im, (im.width // 2, im.height // 2)), 14, constant_values=120)
    best = (-1,)
    for d in angles:
        r = match_template(s, TURNED[d])
        i = np.unravel_index(r.argmax(), r.shape)
        if r[i] > best[0]:
            best = (float(r[i]), d, int(i[1] - 3) * 2, int(i[0] - 1) * 2)
    return best


def _file(path):
    return os.path.basename(path)[7:-4], find(Image.open(path).convert('RGBA'))


if __name__ == '__main__':
    with ProcessPoolExecutor() as pool:
        found = dict(pool.map(_file, sorted(glob.glob(FRAMES + '/*/*.png')), chunksize=8))
    json.dump(found, open(os.path.join(HERE, 'head.json'), 'w'))
