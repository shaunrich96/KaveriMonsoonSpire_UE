"""Finds the gourd, bell and lotus in the drawings of Kaveri's moves, so that they keep tones of their own.

Her moves are drawn once more by Art/Weapons/source/build_weapons.py with the weapon in pure green. Takes about a minute.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

from common import ART

sys.path.insert(0, os.path.join(ART, 'Weapons', 'source'))
import build_weapons as w


def _where(job):
    a = np.asarray(w.cut_out(job)[0]).astype(int)
    return (a[..., 1] > 200) & (a[..., 0] < 40) & (a[..., 2] < 40)


def find(weapons=('Gourd', 'Bell', 'Lotus')):
    """For each frame, where the weapon is."""
    w.prepare()
    for tool in w.TOOLS.values():
        tool.im[tool.im[..., 3] > 0, :3] = (0, 255, 0)
    jobs = [(n, i) for n in w.MOVES if w.owner(n) in weapons for i in range(w.MOVES[n][1])]
    with ProcessPoolExecutor(4) as pool:
        return {'Arsenal_%s_%02d' % job: m for job, m in zip(jobs, pool.map(_where, jobs, chunksize=8))}
