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
FINE = '888d095'            # the last commit with the fine drawings


def lum(c):
    return c @ np.array([.35, .5, .15], c.dtype)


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
