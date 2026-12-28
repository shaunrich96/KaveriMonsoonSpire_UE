"""Redraws the enemies, the bosses, their shots and the pickups to go with the levels.

python3 match_pixels.py [names...], for example: match_pixels.py Imp Yaksha Shot Pickup. Without names, all of them:
a few minutes. Kaveri and her weapons are not among them: Art/Kaveri/source/figure draws them as they are. See README.md here for how it is done.
"""
import os

os.environ.setdefault('OMP_NUM_THREADS', '1')
import glob
import json
import math
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

import creature
from common import ART, CELL, LINE, SCALE, cut, lum, pivot, source


def place(f, at):
    """The new picture's pivot, size and corner, so that the pivot falls between two pixels."""
    h, w = f.shape[:2]
    px, py = math.ceil(at[0] / CELL) + 2, math.ceil(at[1] / CELL) + 2
    return px, py, px + math.ceil((w - at[0]) / CELL) + 2, py + math.ceil((h - at[1]) / CELL) + 2, at[0] - px * CELL, at[1] - py * CELL


def trim(o, px, py):
    ys, xs = np.where(o[..., 3] > 0)
    if not len(ys):
        return o[:2, :2], px, py
    top, left = max(ys.min() - 1, 0), max(xs.min() - 1, 0)
    return o[top:ys.max() + 2, left:xs.max() + 2], px - left, py - top


def save(path, names, pictures):
    """Writes a sheet: without empty edges, tallest first in rows. A drawing that is held for several frames is there once."""
    pictures = [(o.astype(np.uint8), px, py) for o, px, py in (trim(*p) for p in pictures)]
    keys = [(o.tobytes(), o.shape) for o, _, _ in pictures]
    drawings = {k: o for k, (o, _, _) in reversed(list(zip(keys, pictures)))}
    drawings = {k: drawings[k] for k in dict.fromkeys(keys)}
    wide, x, y, row, at = 2000, 0, 0, 0, {}
    for k in sorted(drawings, key=lambda k: -k[1][0]):
        h, w = k[1][:2]
        if x + w > wide:
            x, y, row = 0, y + row + 4, 0
        at[k] = (x, y)
        x, row = x + w + 4, max(row, h)
    y += row + 4
    sheet = np.zeros((y, wide, 4), np.uint8)
    frames = {}

    def add(name, picture, x, y, pivot_x, pivot_y):
        h, w = picture.shape[:2]
        sheet[y:y + h, x:x + w] = picture
        frames[name] = dict(frame=dict(x=x, y=y, w=w, h=h), rotated=False, trimmed=False, spriteSourceSize=dict(x=0, y=0, w=w, h=h), sourceSize=dict(w=w, h=h), pivot=dict(x=pivot_x, y=pivot_y))
    for name, k, (o, px, py) in zip(names, keys, pictures):
        add(name, o, *at[k], px / o.shape[1], (py + 1) / o.shape[0])
    Image.fromarray(sheet).save(os.path.join(ART, path + '.png'))
    json.dump({'frames': frames, 'meta': {'app': 'match_pixels.py', 'image': os.path.basename(path) + '.png', 'format': 'RGBA8888', 'scale': '1', 'size': {'w': wide, 'h': sheet.shape[0]},
               'pixels_per_unit': SCALE}}, open(os.path.join(ART, path + '.paper2dsprites'), 'w'), indent=1)      # with it, one pixel is one unit in the game
    print(path, sheet.shape[:2], len(drawings), 'drawings', flush=True)


def redraw_enemy(name):
    path = 'Enemies/%s_Sheet' % name
    sheet, frames = source(path)
    if name == 'Cultist':
        import cultist
        made = cultist.make(sheet, frames)
        return save(path, list(made), [(o, 121.5, 232.2) for o in made.values()])

    def light(n):
        f = cut(sheet, frames[n])
        return lum(f[..., :3].astype(np.float32))[f[..., 3] > 127].mean()
    usual = light(name + '_Idle_00') + 45
    white = [n for n in frames if '_Hit_' in n and light(n) > usual]     # the flash of a hit has tones of its own
    tones = creature.palette([cut(sheet, v) for v in [v for n, v in frames.items() if n not in white][::5]], 30)
    flash = creature.palette([cut(sheet, frames[n]) for n in white], 10) if white else None
    made = []
    for n, v in frames.items():
        f = cut(sheet, v)
        px, py, W, H, ox, oy = place(f, pivot(v))
        made.append((creature.draw(f, flash if n in white else tones, CELL, W, H, ox, oy, pale=name not in ('Spirit', 'Churel')), px, py))
    save(path, list(frames), made)


def redraw_boss(name):
    """They show at 0.9, so their own pixels are kept, and with them their places on the sheet."""
    path = 'Bosses/%s_Sheet' % name
    sheet, frames = source(path)
    tones = creature.palette([cut(sheet, v) for v in list(frames.values())[::9]], 32)
    o = sheet.copy()
    for v in {(v['frame']['x'], v['frame']['y']): v for v in frames.values()}.values():
        cut(o, v)[:] = creature.draw(cut(sheet, v), tones)
    Image.fromarray(o).save(os.path.join(ART, path + '.png'))
    print(path, flush=True)


def redraw_shots(name):
    """Drawn at twice their size, with pixels of 0.9 units: only the tones and lines change."""
    path = 'Enemies/%s_Sheet' % name
    sheet, frames = source(path)
    o, moves = sheet.copy(), {}
    for n, v in frames.items():
        moves.setdefault(n.rsplit('_', 1)[0], []).append(v)
    for move in moves.values():
        tones = creature.palette([cut(sheet, v)[::2, ::2] for v in move], 16)
        for v in move:
            cut(o, v)[:] = creature.draw(cut(sheet, v)[::2, ::2], tones, cover=.01, rim=False).repeat(2, 0).repeat(2, 1)
    Image.fromarray(o).save(os.path.join(ART, path + '.png'))
    print(path, flush=True)


def redraw_pickups(_):
    """One unit a pixel and flat already: only the black lines turn violet."""
    sheet, _ = source('UI/Pickup_Sheet')
    o = sheet.astype(float)
    dark = np.clip((34 - lum(o[..., :3])) / 20, 0, 1)[..., None] * (sheet[..., 3:] > 200)
    o[..., :3] = o[..., :3] * (1 - dark) + np.array(LINE) * dark
    Image.fromarray(o.round().astype(np.uint8)).save(os.path.join(ART, 'UI', 'Pickup_Sheet.png'))
    print('UI/Pickup_Sheet', flush=True)


def main(only):
    names = lambda folder: [os.path.basename(p)[:-10] for p in sorted(glob.glob(os.path.join(ART, folder, '*_Sheet.png')))]
    shots = ('Bolt', 'Shot')
    jobs = [(redraw_boss, n) for n in names('Bosses')] + [(redraw_shots if n in shots else redraw_enemy, n) for n in names('Enemies')] + [(redraw_pickups, 'Pickup')]
    known = {n for _, n in jobs}
    if set(only) - known:
        sys.exit('Not known: %s. There are: %s' % (', '.join(sorted(set(only) - known)), ', '.join(sorted(known))))
    want = set(only) or known

    fresh = multiprocessing.get_context('spawn')        # and after each sheet, so that their memory is given back
    with ProcessPoolExecutor(4, mp_context=fresh, max_tasks_per_child=1) as pool:
        for done in [pool.submit(redraw, n) for redraw, n in jobs if n in want]:
            done.result()


if __name__ == '__main__':
    main(sys.argv[1:])
