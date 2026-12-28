"""Redraws the enemies' shots and the pickups to go with the levels.

python3 match_pixels.py [names...]: Bolt, Shot or Pickup. Without names, all of them. Kaveri, the enemies and the bosses are not
among them: the scripts in their own source/figure folders draw them as they are. See README.md here for how it is done.
"""
import os

os.environ.setdefault('OMP_NUM_THREADS', '1')
import multiprocessing
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np
from PIL import Image

import creature
from common import ART, LINE, cut, lum, source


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
    jobs = [(redraw_shots, 'Bolt'), (redraw_shots, 'Shot'), (redraw_pickups, 'Pickup')]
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
