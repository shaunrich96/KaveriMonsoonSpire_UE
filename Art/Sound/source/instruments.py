"""The instruments of the game's sound. Everything here returns mono or stereo numpy arrays at 44100 Hz.

Struck and plucked sounds are calculated (veena, tanpura, bells, ghatam, conch), hand drums are real recorded
tabla strokes from Sonic Pi's samples (public domain), and winds, strings and guitar come from the FluidR3
sound bank (MIT licence), played with continuously moving pitch so that notes can slide and shake.
"""
import glob
import os
import subprocess
import tempfile

import mido
import numpy as np
import soundfile as sf
from numba import njit
from scipy import signal

SR = 44100
SA = 277.18                       # C sharp, which is also what the recorded tabla is tuned to
BANK = os.environ.get('KAVERI_BANK', '/usr/share/sounds/sf2/FluidR3_GM.sf2')
STROKES = os.environ.get('KAVERI_STROKES', '/usr/share/sonic-pi/samples')

rng = np.random.default_rng(7)


def seconds(n):
    return np.arange(int(n * SR)) / SR


def fade(x, start=0.002, end=0.02):
    x = np.array(x, dtype=float)
    a, b = max(1, int(start * SR)), max(1, int(end * SR))
    ramp = np.linspace(0, 1, a)
    tail = np.linspace(1, 0, b)
    if x.ndim == 2:
        ramp, tail = ramp[:, None], tail[:, None]
    x[:a] *= ramp
    x[-b:] *= tail
    return x


def band(x, low=None, high=None, order=2):
    if low and high:
        sos = signal.butter(order, [low, high], 'band', fs=SR, output='sos')
    elif low:
        sos = signal.butter(order, low, 'high', fs=SR, output='sos')
    else:
        sos = signal.butter(order, high, 'low', fs=SR, output='sos')
    return signal.sosfilt(sos, x, axis=0)


def noise(length):
    return rng.standard_normal(int(length * SR))


def peak(x, level=1.0):
    return x * (level / max(1e-9, np.abs(x).max()))


# ---------------------------------------------------------------- pitch of a melody

class Note:
    def __init__(self, start, length, pitch, loud=1.0, ornament='', previous=None, above=None):
        self.start, self.length, self.pitch, self.loud = start, length, pitch, loud
        self.ornament, self.previous = ornament, previous
        self.above = above if above is not None else pitch + 1

    def bend(self, t):
        """Pitch in semitones from Sa at each time t, counted from the start of the note."""
        p = np.full(len(t), float(self.pitch))
        slide = min(0.09, self.length * 0.35)
        if self.previous is not None and abs(self.previous - self.pitch) <= 5:
            u = np.clip(t / slide, 0, 1)
            p += (self.previous - self.pitch) * (1 - u * u * (3 - 2 * u)) * 0.85
        if self.ornament == '^':                    # sphurita: a touch of the note above
            p += (self.above - self.pitch) * np.exp(-((t - 0.05) / 0.03) ** 2)
        if self.ornament == '~':                    # kampita: a slow, wide shake towards the note above
            depth = min(1.0, (self.above - self.pitch) * 0.45)
            grow = np.clip((t - 0.12) / 0.35, 0, 1) * np.clip((self.length - t) / 0.12, 0, 1)
            p += depth * grow * 0.5 * (1 - np.cos(2 * np.pi * 5.2 * (t - 0.12)))
        elif self.length > 0.45:
            grow = np.clip((t - 0.25) / 0.4, 0, 1)
            p += 0.14 * grow * np.sin(2 * np.pi * 5.4 * t)
        return p


# ---------------------------------------------------------------- plucked string

@njit(cache=True)
def _string(freq, excite, loss, damp, buzz, rate):
    size = 8192
    line = np.zeros(size)
    out = np.zeros(len(freq))
    low = 0.0
    last = 0.0
    dc = 0.0
    for i in range(len(freq)):
        # The string wraps over a curved bridge: the further it swings, the shorter it gets. That is the buzz
        length = rate / freq[i] - (1 - damp) / damp * 0.5 - 0.5
        length -= buzz * length * max(0.0, last)
        pos = i - length
        k = int(np.floor(pos))
        f = pos - k
        v = line[k % size] * (1 - f) + line[(k + 1) % size] * f
        low += damp * (v - low)
        y = low * loss[i]
        dc += 0.0005 * (y - dc)
        y -= dc
        if i < len(excite):
            y += excite[i]
        line[i % size] = y
        last = y
        out[i] = y
    return out


def pluck(note, sa=SA, bright=0.62, ring=2.2, buzz=0.012, over=2):
    """One plucked note whose pitch follows the note's ornament."""
    rate = SR * over
    n = int((note.length + 0.25) * rate)
    t = np.arange(n) / rate
    freq = sa * 2 ** (note.bend(np.minimum(t, note.length)) / 12)
    period = int(rate / freq[0])
    burst = rng.standard_normal(period)
    burst = np.convolve(burst, np.ones(5) / 5, 'same')
    place = max(1, int(period * 0.13))              # plucked near the bridge
    burst = burst - np.roll(burst, place)
    burst *= 0.6 / np.abs(burst).max()
    loss = np.full(n, 10 ** (-3 / (ring * freq[0])))
    release = int(note.length * rate)
    loss[release:] = 10 ** (-3 / (0.12 * freq[0]))
    y = _string(freq, burst, loss, bright, buzz, rate)
    y = signal.resample_poly(y, 1, over)
    return fade(y, 0.0005, 0.02) * note.loud


def veena_body(x):
    out = x * 0.55
    for f, q, g in ((190, 3, .5), (420, 4, .45), (900, 3, .35), (2300, 2, .3)):
        b, a = signal.iirpeak(f, q, fs=SR)
        out = out + g * signal.lfilter(b, a, x)
    return out


def veena(notes, length, sa=SA, **how):
    x = np.zeros(int((length + 3) * SR))
    for n in notes:
        y = pluck(n, sa, **how)
        i = int(n.start * SR)
        x[i:i + len(y)] += y[:len(x) - i]
    return veena_body(x)


def electric(x, drive=5.0):
    """The veena through a small, warm amplifier."""
    y = np.tanh(band(x, 120) * drive)
    y = band(y, high=4200, order=3)
    return y * 0.5


def tanpura(length, sa=SA, cycle=4.4, fifth=7):
    """Four strings plucked in turn: pa, sa, sa, low sa. Overtones light up one after another, from high to low."""
    x = np.zeros((int((length + 8) * SR), 2))
    ring = 6.0
    t = seconds(ring)
    plucks = []
    for semis, where in ((fifth - 12, .35), (0, .6), (.03, .45), (-12, .5)):
        f0 = sa * 2 ** (semis / 12)
        y = np.zeros(len(t))
        for h in range(1, 34):
            f = f0 * h * (1 + 0.00004 * h * h)
            if f > 9000:
                break
            centre = 3 + 24 * np.exp(-t / 1.1)
            glow = np.exp(-((np.log(h) - np.log(centre)) / 0.45) ** 2)
            env = (0.25 / h ** 0.7 + 0.5 * glow / h ** 0.35) * np.exp(-t / (2.6 / (1 + 0.02 * h)))
            y += env * np.sin(2 * np.pi * f * t + h * 1.7)
        y *= 1 - np.exp(-t / 0.012)
        plucks.append((fade(y, .002, .5), where))
    step = cycle / 4.5
    at = 0.0
    k = 0
    while at < length:
        y, where = plucks[k % 4]
        i = int(at * SR)
        x[i:i + len(y), 0] += y[:len(x) - i] * np.cos(where * np.pi / 2)
        x[i:i + len(y), 1] += y[:len(x) - i] * np.sin(where * np.pi / 2)
        at += step * (1.5 if k % 4 == 3 else 1.0)
        k += 1
    return x * 0.12


# ---------------------------------------------------------------- sound bank

def bank(program, notes, length, sa=SA, volume=100, hold=0.98, bank_number=0, chorus=False):
    """Plays notes with an instrument of the sound bank. Pitch moves freely, in steps of 8 milliseconds."""
    ref = 69 + 12 * np.log2(sa / 440.0)
    events = [(0.0, 0, mido.Message('control_change', control=c, value=v)) for c, v in
              ((0, bank_number), (101, 0), (100, 0), (6, 12), (38, 0), (7, volume), (91, 0), (93, 0))]
    events.append((0.0, 1, mido.Message('program_change', program=program)))
    for n in notes:
        key = int(round(ref + n.pitch))
        start = n.start + 0.02
        steps = np.arange(0, n.length, 0.008)
        for s, p in zip(steps, n.bend(steps) + ref - key):
            events.append((start + s, 3, mido.Message('pitchwheel', pitch=int(np.clip(p / 12 * 8192, -8192, 8191)))))
        events.append((start, 4, mido.Message('note_on', note=key, velocity=int(np.clip(n.loud * 100, 1, 127)))))
        events.append((start + n.length * hold, 2, mido.Message('note_off', note=key)))
    return _render(events, length + 3)


def bank_drums(hits, length, kit=0):
    """hits: (time, key, loudness)."""
    events = [(0.0, 0, mido.Message('program_change', channel=9, program=kit))]
    for t, key, loud in hits:
        events.append((t + 0.02, 1, mido.Message('note_on', channel=9, note=key, velocity=int(np.clip(loud * 100, 1, 127)))))
        events.append((t + 0.3, 1, mido.Message('note_off', channel=9, note=key)))
    return _render(events, length + 3)


def _render(events, length):
    events.sort(key=lambda e: (e[0], e[1]))
    midi = mido.MidiFile(ticks_per_beat=1000)
    track = mido.MidiTrack()
    midi.tracks.append(track)
    track.append(mido.MetaMessage('set_tempo', tempo=1000000))
    now = 0
    for t, _, m in events:
        tick = int(round(t * 1000))
        track.append(m.copy(time=max(0, tick - now)))
        now = max(now, tick)
    with tempfile.TemporaryDirectory() as d:
        midi.save(d + '/a.mid')
        subprocess.run(['fluidsynth', '-ni', '-q', '-R', '0', '-C', '0', '-g', '0.6', '-r', str(SR), '-O', 'float',
                        '-T', 'wav', '-F', d + '/a.wav', BANK, d + '/a.mid'], check=True, capture_output=True)
        x, _ = sf.read(d + '/a.wav', always_2d=True)
    n = int(length * SR)
    x = x[int(0.02 * SR):]
    return np.vstack([x, np.zeros((max(0, n - len(x)), 2))])[:n]


# ---------------------------------------------------------------- hand drums

_strokes = {}


def stroke(name, semis=0.0):
    key = (name, round(semis, 2))
    if key not in _strokes:
        x, _ = sf.read(os.path.join(STROKES, name + '.flac'), always_2d=True)
        x = x.mean(1)
        if semis:
            ratio = 2 ** (semis / 12)
            at = np.arange(0, len(x) - 1, ratio)
            x = np.interp(at, np.arange(len(x)), x)
        _strokes[key] = fade(peak(x), 0.0003, 0.02)
    return _strokes[key]


# letter: strokes that sound together, as (recording, loudness, semitones)
MRIDANGAM = {
    'D': (('tabla_na_o', .8, 0), ('tabla_ghe4', .9, 0)),            # dhin
    'n': (('tabla_tas2', .6, 0),),                                 # nam
    'N': (('tabla_tas3', .8, 0),),
    'u': (('tabla_tun1', .75, 0),),                                # dheem
    'm': (('tabla_ghe1', .95, 0),),                                # thom
    'M': (('tabla_ghe3', 1., 0), ('tabla_te2', .4, 0)),             # deep thom
    'g': (('tabla_ghe7', .85, 3),),                                # gumki, a rising bass
    'T': (('tabla_dhec', .7, 0), ('tabla_ke3', .5, 0)),             # tha
    'k': (('tabla_ke3', .5, 0),),                                  # ki
    't': (('tabla_te1', .55, 0),),                                 # ta
    'r': (('tabla_re', .6, 0),),
    'c': (('tabla_na_s', .75, 0), ('tabla_te_ne', .5, 0)),          # chapu
}
# The temple drum played with a stick and thimbles: the same skins pulled lower and driven hard
THAVIL = {
    'D': (('tabla_dhec', 1., -4), ('tabla_ghe4', 1., -3), ('tabla_na_s', .6, -5)),
    'm': (('tabla_ghe2', 1., -2),),
    'M': (('tabla_ghe5', 1., -2), ('tabla_dhec', .8, -7)),
    'T': (('tabla_na_s', .9, -4), ('tabla_te2', .8, -3)),
    'k': (('tabla_te_m', .7, 2),),
    't': (('tabla_te2', .7, 0),),
    'n': (('tabla_na_s', .8, -2),),
    'c': (('tabla_te_ne', 1., -3),),
}


def filled(steps, length, step, start):
    """Repeats a pattern of letters, one per step, from the time `start` to the end. Spaces are only for reading."""
    steps = steps.replace(' ', '')
    first, count = int(round(start / step)), int(round(length / step))
    return '.' * first + ''.join(steps[i % len(steps)] for i in range(count - first))


def drum(kit, steps, length, step, semis=0.0, swing=0.0, human=0.004, start=0.0):
    x = np.zeros(int((length + 4) * SR))
    i = 0
    for letter in filled(steps, length, step, start):
        if letter != '.':
            t = i * step + (swing * step if i % 2 else 0) + abs(rng.normal(0, human))
            weight = (1.0 if i % 8 == 0 else 0.86 if i % 4 == 0 else 0.7) * rng.uniform(.9, 1.05)
            for name, loud, tune in kit[letter]:
                y = stroke(name, tune + semis)
                at = int(t * SR)
                if at < len(x):
                    y = y[:len(x) - at]
                    x[at:at + len(y)] += y * loud * weight
        i += 1
    if kit is THAVIL:
        x = np.tanh(band(x, 55) * 1.6)
        x = x + band(x, 900, 5000) * .9     # the crack of the stick
    return x


# ---------------------------------------------------------------- struck metal and clay

def struck(partials, length, attack=0.0008):
    """partials: (frequency, loudness, seconds to fade by 60 dB)."""
    t = seconds(length)
    y = np.zeros(len(t))
    for f, a, d in partials:
        if f < SR * 0.45:
            y += a * np.exp(-6.9 * t / d) * np.sin(2 * np.pi * f * t + rng.uniform(0, 6.28))
    y *= 1 - np.exp(-t / attack)
    return fade(y, .0003, min(.2, length / 4))


def temple_bell(f0=277.18, length=5.0):
    """A cast bronze bell. Each overtone is split in two, which makes it beat slowly."""
    p = []
    for ratio, a, d in ((.5, .5, 1.), (1, .9, .85), (1.19, .55, .7), (1.5, .4, .6), (2., .8, .5), (2.52, .35, .35), (2.66, .3, .3),
                        (3.01, .35, .28), (4.1, .28, .2), (5.4, .2, .14), (6.8, .14, .1)):
        for detune in (-.0011, .0013):
            p.append((f0 * ratio * (1 + detune), a / 2, d * length))
    y = struck(p, length)
    knock = band(noise(.05), 900, 5000) * np.exp(-seconds(.05) / .008)
    y[:len(knock)] += knock * .25
    return peak(y)


def talam(length=1.6, closed=False):
    """A pair of small hand cymbals."""
    p = []
    for f in (2093., 3420., 4710., 5630., 7480., 9120.):
        for detune in (-.0016, .0019):
            p.append((f * (1 + detune), rng.uniform(.4, 1) * (2500 / (f + 1500)), (.12 if closed else length)))
    return peak(struck(p, .25 if closed else length))


def ghungroo(length=.35, bells=14, spread=.12):
    """Ankle bells: many tiny jingles, not quite together."""
    x = np.zeros(int((length + .3) * SR))
    for _ in range(bells):
        f = rng.uniform(3300, 7800)
        y = struck(((f, 1, rng.uniform(.05, .16)), (f * 1.47, .5, .06)), .18)
        i = int(min(length, abs(rng.normal(0, spread))) * SR)
        x[i:i + len(y)] += y * rng.uniform(.3, 1)
    return peak(x)


def clay(kind='ta'):
    """Strokes of the ghatam, a clay pot."""
    if kind == 'gum':
        t = seconds(.3)
        f = 118 + 34 * np.exp(-t / .02)
        return peak(np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .07))
    if kind == 'ta':
        return peak(struck(((640, .6, .16), (1210, 1, .12), (1890, .7, .09), (2950, .5, .06), (4300, .3, .04)), .2))
    return peak(struck(((880, .5, .07), (1700, 1, .05), (3100, .6, .03)), .1))


CLAY = {'g': 'gum', 't': 'ta', 'k': 'ki'}


def ghatam(steps, length, step, human=.004, start=0.0):
    x = np.zeros(int((length + 2) * SR))
    sounds = {k: clay(v) for k, v in CLAY.items()}
    i = 0
    for letter in filled(steps, length, step, start):
        if letter != '.':
            y = sounds[letter] * (.9 if i % 4 == 0 else .6) * rng.uniform(.8, 1.05)
            at = int((i * step + abs(rng.normal(0, human))) * SR)
            x[at:at + len(y)] += y[:max(0, len(x) - at)]
        i += 1
    return x


def conch(length=2.6, f0=220.0):
    """A blown shankh: swells, wavers and is full of breath."""
    t = seconds(length)
    rise = np.clip(t / .35, 0, 1)
    f = f0 * (.94 + .06 * rise ** .5) * (1 + .004 * np.sin(2 * np.pi * 4.7 * t) * rise)
    ph = 2 * np.pi * np.cumsum(f) / SR
    y = np.zeros(len(t))
    open_ = np.clip(t / .5, 0, 1) * np.clip((length - t) / .5, 0, 1)
    for h in range(1, 14):
        y += np.sin(h * ph + h) * np.exp(-h / (1.2 + 3.0 * open_)) / (1 if h > 1 else 1.4)
    air = band(noise(length), 500, 2600)[:len(t)] * .10
    env = np.clip(t / .18, 0, 1) * np.clip((length - t) / .45, 0, 1)
    return peak((y + air) * env)


# ---------------------------------------------------------------- weather and rooms

def rain(length, heavy=.5):
    """Steady rain, in stereo: a soft hiss and thousands of separate drops."""
    out = []
    for _ in range(2):
        n = int(length * SR)
        hiss = band(rng.standard_normal(n), 900, 9000) * .10 + band(rng.standard_normal(n), 150, 900) * .05
        drops = np.zeros(n)
        count = int(length * (60 + 300 * heavy))
        shapes = []
        for f in np.geomspace(1100, 5200, 24):
            u = seconds(.03)
            shapes.append(np.sin(2 * np.pi * (f + 12000 * u) * u) * np.exp(-u / .004))
        for i, k in zip(rng.integers(0, n - 2000, count), rng.integers(0, 24, count)):
            drops[i:i + len(shapes[k])] += shapes[k] * rng.exponential(.12)
        out.append(hiss + drops * .6)
    return np.stack(out, 1)


def thunder(length=6.0):
    t = seconds(length)
    y = np.zeros(len(t))
    for at, loud in ((0, 1), (.25, .7), (.7, .8), (1.4, .5), (2.3, .3)):
        env = np.where(t > at, (1 - np.exp(-(t - at) / .03)) * np.exp(-(t - at) / 1.1), 0)
        y += band(noise(length), 28, 170) * env * loud
    crack = band(noise(length), 300, 3500) * np.exp(-t / .12) * .15
    return peak(fade(y + crack, .003, 1.2))


def room(x, size=1.6, wet=.2, dark=4200, early=.018):
    """Adds the echo of a stone hall. Takes mono or stereo, returns stereo."""
    if x.ndim == 1:
        x = np.stack([x, x], 1)
    r = np.random.default_rng(3)
    n = int(size * 1.2 * SR)
    t = np.arange(n) / SR
    out = np.zeros((len(x), 2))
    for c in range(2):
        ir = r.standard_normal(n) * np.exp(-6.9 * t / size)
        ir = signal.sosfilt(signal.butter(1, [180, dark], 'band', fs=SR, output='sos'), ir)
        ir[:int(early * SR)] = 0
        ir /= np.sqrt((ir ** 2).sum())
        out[:, c] = signal.fftconvolve(x[:, c], ir)[:len(x)]
    return x + wet * out


def pan(x, where=0.0):
    a = (where + 1) * np.pi / 4
    if x.ndim == 2:
        return x * np.array([np.cos(a), np.sin(a)]) * 1.414
    return np.stack([x * np.cos(a), x * np.sin(a)], 1)
