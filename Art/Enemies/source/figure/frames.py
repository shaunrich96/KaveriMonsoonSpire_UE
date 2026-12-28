"""Draws every frame of the named characters into <FRAMES>/<name>/, cropped, with its place. render.py [names]"""

import json, os, sys, tempfile
from concurrent.futures import ProcessPoolExecutor as E
import numpy as np
from PIL import Image
import beast, cast, moves as M

OUT = os.environ.get('FRAMES') or os.path.join(tempfile.gettempdir(), 'enemy-frames')
BE = ('yali', 'mahayali', 'nakra', 'makara', 'ganda')


def pivot(n):
    if n in BE:
        b = beast.beast(n)
        return b.X, b.Y, b.W, b.H
    F = cast.fig(n)
    return F.X, F.Y, F.W, F.H


def flash(im, w):
    a = np.asarray(im).astype(float).copy()
    k = a[..., 3] > 0
    a[k, :3] = a[k, :3] * (1 - w) + np.array([255, 240, 214]) * w
    return Image.fromarray(a.astype(np.uint8))  # lights up when it is hit


def f(a):
    n, m, i = a
    im = M.table(n)[m][3](i)
    im = flash(im, 0.6 if i == 0 else 0.32) if m == 'Hit' and i < 2 else im
    b = im.getbbox()
    X, Y, W, H = pivot(n)
    if not b:
        b = (X, Y - 4, X + 4, Y)
    im.crop(b).save(f'{OUT}/{n}/{m}_{i:02d}.png', compress_level=1)
    return a, (b[0] - X, b[1] - Y, b[2] - X, b[3] - Y), (b[0] <= 2 or b[1] <= 2 or b[2] >= W - 2 or b[3] >= H - 2 and b[3] > Y + 6)


def main(N):
    J = []
    for n in N:
        os.makedirs(f'{OUT}/{n}', exist_ok=True)
        t = M.table(n)
        J += [(n, m, i) for m in t for i in range(t[m][0])]
    o = {n: dict(moves={m: v[:3] for m, v in M.table(n).items()}, at={}) for n in N}
    cut = {}
    with E(4) as e:
        for (n, m, i), b, c in e.map(f, J, chunksize=5):
            o[n]['at'][f'{m}_{i:02d}'] = b
            if c:
                cut.setdefault((n, m), []).append(i)
    for n in N:
        json.dump(o[n], open(f'{OUT}/{n}/frames.json', 'w'))
    print('touching the edge:', cut)


if __name__ == '__main__':
    main(sys.argv[1:])
