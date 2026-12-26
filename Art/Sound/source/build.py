"""Makes every sound file of the game: python3 build.py [name ...]. See Art/Sound/README.md for what has to be installed.

Music goes to Art/Sound/Music as .ogg, effects to Art/Sound/Effects as .wav.
"""
import os
import sys
import zlib
from concurrent.futures import ProcessPoolExecutor

import numpy as np
import soundfile as sf

import effects
import instruments as I
import score
import tracks

OUT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def ogg(name, x):
    path = os.path.join(OUT, 'Music', name + '.ogg')
    # In blocks: the encoder crashes when it gets a whole piece at once
    with sf.SoundFile(path, 'w', I.SR, 2, format='OGG', subtype='VORBIS', compression_level=.4) as f:
        for i in range(0, len(x), 20000):
            f.write(x[i:i + 20000])


def music(name):
    I.rng = np.random.default_rng(zlib.crc32(name.encode()))
    piece, loudness = tracks.PIECES[name]
    calm, fight = piece()
    ogg(name, score.master(calm, loudness))
    if fight is not None:
        ogg(name + '_Fight', score.master(fight, loudness - 4))
    return '%s: %.1f s' % (name, len(calm) / I.SR)


def sound(name):
    takes = effects.make(name)
    for i, x in enumerate(takes):
        path = os.path.join(OUT, 'Effects', '%s%s.wav' % (name, '_%d' % (i + 1) if len(takes) > 1 else ''))
        sf.write(path, x, I.SR, subtype='PCM_16')
    return '%s: %d' % (name, len(takes))


def main():
    for folder in ('Music', 'Effects'):
        os.makedirs(os.path.join(OUT, folder), exist_ok=True)
    wanted = sys.argv[1:] or list(tracks.PIECES) + list(effects.EFFECTS)
    with ProcessPoolExecutor(3) as pool:
        jobs = [pool.submit(music if n in tracks.PIECES else sound, n) for n in wanted]
        for job in jobs:
            print(job.result(), flush=True)


if __name__ == '__main__':
    main()
