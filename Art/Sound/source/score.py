"""Reads melodies written as sargam, the note names of South Indian music, and lays parts over each other.

A melody is a row of notes: "S:4 G:2 M~:8 -:2 .N:4 S':4". The number is the length in quarter beats. A dot before the
name is the octave below, a mark after it the octave above, "-" is a rest, "~" a slow shake and "^" a quick touch of
the note above. Each raga says which seven (or five) pitches the names stand for.
"""
import re

import numpy as np

import instruments as I

RAGAS = {
    # In the old stories, singing Amritavarshini brings the rain
    'amritavarshini': dict(S=0, G=4, M=6, P=7, N=11),
    'hindolam': dict(S=0, G=3, M=5, D=8, N=10),
    'suddha_dhanyasi': dict(S=0, G=3, M=5, P=7, N=10),
    'malayamarutham': dict(S=0, R=1, G=4, P=7, D=9, N=10),
    'hamsadhwani': dict(S=0, R=2, G=4, P=7, N=11),
    'shubhapantuvarali': dict(S=0, R=1, G=3, M=6, P=7, D=8, N=11),
    'nattai': dict(S=0, R=3, G=4, M=5, P=7, N=11),
    'revati': dict(S=0, R=1, M=5, P=7, N=10),
}
TOKEN = re.compile(r"^(\.*)([SRGMPDN-])('*)([~^]?):(\d+(?:\.\d+)?)$")


def melody(text, raga, unit, bar=32, start=0.0, loud=.8, octave=0):
    """Returns the notes and the length in seconds. Each line has to fill whole bars."""
    scale = RAGAS[raga]
    ladder = sorted(set(scale.values()))
    notes, at, previous = [], 0.0, None
    for line in text.strip().splitlines():
        total = 0.0
        for token in line.split():
            if token == '|':
                continue
            m = TOKEN.match(token)
            if not m:
                raise ValueError('cannot read %r' % token)
            low, name, high, ornament, count = m.groups()
            count = float(count)
            total += count
            if name == '-':
                previous = None
            else:
                p = scale[name] + 12 * (len(high) - len(low) + octave)
                step = scale[name]
                above = next((s for s in ladder if s > step), 12) - step
                weight = loud * (1.08 if at % 8 == 0 else 1.0 if at % 4 == 0 else .9)
                notes.append(I.Note(start + at * unit, count * unit, p, weight, ornament, previous, p + above))
                previous = p
            at += count
        if total % bar:
            raise ValueError('%g quarter beats instead of %d: %s' % (total, bar, line))
    return notes, at * unit


def shifted(notes, seconds=0.0, semis=0, loud=1.0):
    return [I.Note(n.start + seconds, n.length, n.pitch + semis, n.loud * loud, n.ornament,
                   None if n.previous is None else n.previous + semis, n.above + semis) for n in notes]


class Mix:
    """Adds up parts. What still rings after the end is added to the start, so that the piece repeats without a seam."""

    def __init__(self, length):
        self.n = int(round(length * I.SR))
        self.length = length
        self.parts = []

    def add(self, x, loud=1.0, where=0.0, wet=.15, size=1.6, at=0.0):
        x = I.pan(np.asarray(x), where) if where or x.ndim == 1 else x
        if at:
            x = np.vstack([np.zeros((int(at * I.SR), 2)), x])
        x = np.vstack([x, np.zeros((int(size * I.SR), 2))])
        self.parts.append(I.room(x, size, wet) * loud)

    def loop(self):
        out = np.zeros((self.n, 2))
        for x in self.parts:
            for i in range(0, len(x), self.n):
                piece = x[i:i + self.n]
                out[:len(piece)] += piece
        return out

    def once(self):
        out = np.zeros((max(len(x) for x in self.parts), 2))
        for x in self.parts:
            out[:len(x)] += x
        return out


def rms(x):
    return np.sqrt((x ** 2).mean())


def level(x, target):
    """Sets a part to the same loudness whatever instrument it is: target is the root mean square in decibels, of the loud parts."""
    frames = x[:len(x) // 4410 * 4410].reshape(-1, 4410 * (x.shape[1] if x.ndim == 2 else 1))
    e = np.sqrt((frames ** 2).mean(1))
    loud = e[e > e.max() * .1]
    return x * (10 ** (target / 20) / max(1e-9, np.sqrt((loud ** 2).mean())))


def master(x, target=-16.0, ceiling=.89):
    x = I.band(x, 32)
    x = x * (10 ** (target / 20) / rms(x))
    over = np.abs(x) > .6
    return np.where(over, np.sign(x) * (.6 + (ceiling - .6) * np.tanh((np.abs(x) - .6) / (ceiling - .6))), x)
