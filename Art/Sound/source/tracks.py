"""The game's music. All melodies were written for the game, each in a raga of South Indian music.

Every piece returns two layers of the same length: `calm`, which always plays, and `fight`, which the game fades in
while enemies are near. Pieces without a fight return None for it.
"""
import numpy as np

import instruments as I
import score as S

FLUTE, NADASWARAM, VIOLIN, GUITAR, BASS, STRINGS, TAIKO, LOWDRUM = 73, 111, 40, 30, 33, 48, 116, 117


def bars(*patterns):
    return ' '.join(patterns)


def soft_lead(notes, length, sa):
    """Bamboo flute: the bank's flute with some air around it."""
    x = I.bank(FLUTE, notes, length, sa)
    air = I.band(I.noise(length + 3), 1800, 7000)[:len(x)]
    env = np.convolve(np.abs(x.mean(1)), np.ones(800) / 800, 'same')
    return x + (air * env * .35)[:, None]


def reed(notes, length, sa):
    """Nadaswaram, the long temple oboe: two reeds a hair apart, pushed hard."""
    a = I.bank(NADASWARAM, notes, length, sa)
    b = I.bank(NADASWARAM, S.shifted(notes, .012, .07), length, sa)
    x = np.tanh((a + b * .7) * 3) * .4
    return x + I.band(x, 900, 3200) * .15


def drone(length, sa, fifth=7):
    # A whole number of rounds, so the repeat is not heard
    cycle = length / max(1, round(length / 4.4))
    return I.tanpura(length - .01, sa, cycle, fifth)


def cymbals(length, beat, pattern):
    """Talam: 'o' rings, 'x' is closed, '.' is silent; one letter per beat."""
    x = np.zeros(int((length + 2) * I.SR))
    ring, shut = I.talam(), I.talam(closed=True)
    pattern = pattern.replace(' ', '')
    for i in range(int(round(length / beat))):
        c = pattern[i % len(pattern)]
        if c != '.':
            y = ring if c == 'o' else shut * .8
            at = int(i * beat * I.SR)
            y = y[:len(x) - at]
            x[at:at + len(y)] += y
    return x


def guitars(mix, low, length, sa):
    """Two driven guitars, one on each side, playing the riff in fifths."""
    for side, off in ((-.8, 0), (.8, .011)):
        root = I.bank(GUITAR, S.shifted(low, off), length, sa, hold=.7)
        fifth = I.bank(GUITAR, S.shifted(low, off, 7), length, sa, hold=.7)
        mix.add(S.level(I.band(root + fifth * .8, 110, 5200), -25), where=side, wet=.06)
    mix.add(S.level(I.band(I.bank(34, low, length, sa, hold=.8), 48), -26), wet=.03)


def kicks(length, unit, low, high):
    """A drum kit, for sixteen steps at a time: kick on `low`, snare on `high`, a crash now and then."""
    hits = []
    for bar in range(int(round(length / unit / 16))):
        t0 = bar * 16 * unit
        hits += [(t0 + k * unit, 36, 1) for k in low] + [(t0 + k * unit, 40, .95) for k in high]
        if bar % 8 == 0:
            hits.append((t0, 49, .8))
    return hits


def steady_rain(samples, heavy):
    """Rain that repeats without a seam."""
    k = I.SR
    x = I.rain(samples / I.SR + 1.1, heavy)
    ramp = np.sqrt(np.linspace(0, 1, k))[:, None]
    out = x[:samples].copy()
    out[:k] = out[:k] * ramp + x[samples:samples + k] * ramp[::-1]
    return out


# ---------------------------------------------------------------- title

def title():
    """Title screen. Raga Amritavarshini, the one that is said to call the rain."""
    unit = 60 / 76 / 4
    sa = I.SA
    a = """G:4 M:2 P:6 N:4 S'~:12 -:4
           N:4 P:4 M:2 G:2 M:4 P~:12 -:4
           P:4 N:2 S':6 G':4 S':4 N:4 P:8
           M:4 G:4 M:2 G:2 S:4 .N:4 S~:12"""
    b = """S':6 N:2 S':8 G':4 M':4 G':4 S':4
           N:4 S':2 N:2 P:8 M:4 P:4 N:4 P:4
           P:3 M:1 G:4 M:3 P:1 N:4 S':8 N:4 P:4
           M:4 G:4 S:4 .N:4 S~:14 -:2"""
    answer = """S:2 P:2 S':2 P:2 N:2 P:2 M:2 P:2 G:2 M:2 P:2 M:2 G:2 M:2 S:2 G:2
                P:2 M:2 G:2 M:2 P:2 N:2 P:2 M:2 P:2 N:2 S':2 N:2 P:4 -:4
                S:2 P:2 S':2 P:2 G':2 S':2 N:2 S':2 P:2 N:2 S':2 N:2 P:2 M:2 G:2 M:2
                G:2 M:2 P:2 M:2 G:2 S:2 .N:2 G:2 S:4 .P:4 S:4 -:4"""
    m, quarter = S.melody(a, 'amritavarshini', unit)
    n, _ = S.melody(b, 'amritavarshini', unit)
    low, _ = S.melody(answer, 'amritavarshini', unit, loud=.6, octave=-1)
    length = quarter * 4
    mix = S.Mix(length)
    mix.add(S.level(drone(length, sa), -25), wet=.3)
    flute = m + S.shifted(n, quarter) + S.shifted(m, 2 * quarter)
    mix.add(S.level(soft_lead(flute, length, sa), -19), where=-.15, wet=.45, size=2.6)
    strings = sum((S.shifted(low, k * quarter) for k in range(1, 4)), [])
    mix.add(S.level(I.veena(strings, length, sa), -23), where=.3, wet=.3, size=2.2)
    last = S.shifted(n, 3 * quarter)
    mix.add(S.level(I.veena(last, length, sa, ring=3.2), -18), where=-.1, wet=.3, size=2.2)
    mix.add(S.level(soft_lead(S.shifted(n, 3 * quarter, 0, .7), length, sa), -23), where=.1, wet=.5, size=2.6)
    beat = 'D..k..n. t.k.m... D..k..n. c.k.m.g.'
    turn = 'D..k..n. t.k.m... T.k.m.T. k.m.T.k.'
    skins = I.drum(I.MRIDANGAM, bars(beat, beat, beat, turn), length, unit, start=quarter)
    mix.add(S.level(skins, -21), where=.05, wet=.2)
    mix.add(S.level(cymbals(length, unit * 4, 'o......x'), -33), where=.4, wet=.4, size=2.4)
    x = mix.loop()
    x += S.level(steady_rain(len(x), .35), -36)
    return x, None


# ---------------------------------------------------------------- levels

def dry_lands():
    """Levels 1 to 10. Raga Hindolam, five notes: brave, with dust in it."""
    unit = 60 / 104 / 4
    sa = I.SA
    theme = """S':3 N:1 D:2 N:2 S'~:6 -:2 D:2 N:2 D:2 M:2 G^:4 M:4
               M:3 G:1 M:2 D:2 N:4 D:4 M:2 D:2 M:2 G:2 S~:6 -:2
               S:2 G:2 M:2 D:2 N:3 S':1 N:2 D:2 S':2 G':2 S':2 N:2 D:4 N:4
               S':2 N:2 D:2 M:2 D:2 M:2 G:2 S:2 .N:2 S:2 G:2 M:2 S~:6 -:2"""
    answer = """M~:8 D:4 N:4 S'~:12 N:4
                D:4 N:2 D:2 M:8 G:4 M:4 D~:8
                N:4 S':4 G':6 S':2 M':4 G':4 S'~:8
                N:4 D:4 M:4 G:4 M:2 G:2 S:4 S~:6 -:2"""
    second = """S:2 S:1 G:1 M:2 G:2 S:2 S:1 G:1 M:2 D:2 N:2 D:2 M:2 G:2 M:2 G:2 S:2 -:2
                M:2 M:1 D:1 N:2 D:2 M:2 M:1 D:1 N:2 S':2 G':2 S':2 N:2 D:2 N:2 D:2 M:2 -:2
                S':1 N:1 D:1 M:1 N:1 D:1 M:1 G:1 D:1 M:1 G:1 S:1 M:2 G:2 S':4 N:4 D:4 M:4
                S:1 G:1 M:1 D:1 N:4 -:1 S:1 G:1 M:1 D:1 N:4 -:1 S:1 G:1 M:1 D:1 N:2 S'~:8"""
    riff = """.S:3 .S:1 -:2 .S:2 .G:2 .S:2 .N:2 .S:2 .S:3 .S:1 -:2 .M:2 .G:2 .S:2 .N:2 .N:2
              .M:3 .M:1 -:2 .M:2 .D:2 .M:2 .G:2 .M:2 .S:3 .S:1 -:2 .G:2 .S:2 .N:2 .D:2 .N:2"""
    t, q = S.melody(theme, 'hindolam', unit)
    f, _ = S.melody(answer, 'hindolam', unit)
    s, _ = S.melody(second, 'hindolam', unit)
    r, half = S.melody(riff, 'hindolam', unit, octave=0)
    length = 4 * q
    calm = S.Mix(length)
    calm.add(S.level(drone(length, sa, 5), -28), wet=.25)          # Hindolam has no fifth: tuned to sa and ma
    v = t + S.shifted(s, 2 * q) + S.shifted(t, 3 * q)
    calm.add(S.level(I.veena(v, length, sa), -18), where=-.12, wet=.16)
    w = S.shifted(f, q) + S.shifted(f, 3 * q, 0, .7)
    calm.add(S.level(soft_lead(w, length, sa), -20), where=.25, wet=.35, size=2)
    bass = sum((S.shifted(r, k * half) for k in range(8)), [])
    calm.add(S.level(I.bank(BASS, bass, length, sa, hold=.8), -21), wet=.05)
    main = 'D.k.n.kt D.k.m.k.'
    more = 'D.kkn.kt m.k.D.kt'
    fill = 'D.k.n.kt Tkt.Tkt.'
    skins = bars(main, more, main, fill)
    calm.add(S.level(I.drum(I.MRIDANGAM, skins, length, unit, swing=.06), -18), where=.08, wet=.12)
    calm.add(S.level(I.ghatam('g.tkt.k. t.g.tktk', length, unit), -28), where=-.4, wet=.15)
    calm.add(S.level(cymbals(length, unit * 4, 'o.x.x.x.'), -36), where=.45, wet=.3)

    fight = S.Mix(length)
    low = I.drum(I.THAVIL, bars('D.kTk.D. m.kTD.kT', 'D.kTk.D. TkTkD.D.'), length, unit)
    fight.add(S.level(low, -19), where=-.1, wet=.18)
    hits = [(b * unit * 4, 45 if b % 4 else 36, .9 if b % 4 == 0 else .6) for b in range(int(length / unit / 4))]
    fight.add(S.level(I.bank_drums(hits, length, 48), -21), wet=.2)
    amp = I.electric(I.veena(S.shifted(bass, 0, 12), length, sa, bright=.75, ring=1.2), 6)
    fight.add(S.level(amp, -23), where=.2, wet=.1)
    return calm.loop(), fight.loop()


# ---------------------------------------------------------------- bosses

def boss():
    """Boss fights. Raga Nattai, which opens temple processions: nadaswaram and thavil over a driven guitar."""
    unit = 60 / 140 / 4
    sa = I.SA
    lead = """S':4 P:2 M:2 G:2 M:2 P:4 N:2 S':2 R'^:2 S':2 N:2 P:6
              M:2 P:2 N:2 S':2 G':4 R':2 S':2 N:2 S':2 N:2 P:2 M:2 G:2 M:4
              P:6 M:2 P:2 N:2 S':4 G':2 M':2 G':2 R':2 S'~:8
              S':2 N:2 P:2 M:2 P:2 M:2 G:2 R:2 S:2 G:2 M:2 P:2 S'~:6 -:2"""
    chant = """S'~:12 N:2 S':2 P~:12 M:2 P:2
               N~:12 P:2 N:2 S'~:16
               G'~:8 R':4 S':4 N:4 S':4 P:8
               M:4 P:4 N:4 P:4 S'~:14 -:2"""
    run = """S:1 R:1 G:1 M:1 P:2 M:2 G:1 M:1 P:1 N:1 S':2 N:2 P:1 N:1 S':1 R':1 G':2 R':2 S':2 N:2 P:2 M:2
             S':1 N:1 P:1 M:1 P:2 N:2 S':1 N:1 P:1 M:1 G:2 M:2 P:1 M:1 G:1 R:1 S:2 G:2 M:2 P:2 N:2 S':2
             G':2 R':1 S':1 R':2 S':1 N:1 S':2 N:1 P:1 N:2 P:1 M:1 P:2 M:1 G:1 M:2 G:1 R:1 G:2 M:2 P:2 N:2
             S:1 G:1 M:1 P:1 N:1 S':4 -:1 S:1 G:1 M:1 P:1 N:1 S':4 -:1 S:1 G:1 M:1 P:1 N:1 S':5 -:2"""
    riff = """S:1 S:1 S:2 R:1 G:1 S:2 S:1 S:1 .P:2 .N:2 S:2 S:1 S:1 S:2 R:1 G:1 S:2 M:2 G:1 R:1 S:2 .N:2
              S:1 S:1 S:2 R:1 G:1 S:2 S:1 S:1 .P:2 .N:2 S:2 P:2 M:2 G:2 M:2 G:2 R:2 S:2 .N:2"""
    a, q = S.melody(lead, 'nattai', unit)
    b, _ = S.melody(chant, 'nattai', unit)
    c, _ = S.melody(run, 'nattai', unit)
    r, half = S.melody(riff, 'nattai', unit, octave=-1)
    length = 4 * q
    mix = S.Mix(length)
    reeds = a + S.shifted(b, q) + S.shifted(a, 3 * q)
    mix.add(S.level(reed(reeds, length, sa), -19), where=-.1, wet=.25, size=2)
    solo = S.shifted(c, 2 * q)
    mix.add(S.level(I.electric(I.veena(solo, length, sa, bright=.8), 9), -18), where=.15, wet=.2, size=1.8)
    mix.add(S.level(I.veena(S.shifted(c, 3 * q, 0, .8), length, sa), -25), where=.35, wet=.2)
    low = sum((S.shifted(r, k * half) for k in range(8)), [])
    guitars(mix, low, length, sa)
    x, y = 'D.kTk.D. T.kTD.kT', 'D.kTk.kT D.D.TkTk'
    mix.add(S.level(I.drum(I.THAVIL, (bars(x, y, x, x) * 3 + bars(x, y) + ' ' + 'TkTkD.TkTkD.TkTkD.D.D.D.D.TkTkTk'), length, unit), -19), where=-.05, wet=.15)
    mix.add(S.level(I.bank_drums(kicks(length, unit, (0, 2, 3, 6, 8, 10, 11, 14), (4, 12)), length, 16), -23), wet=.1)
    booms = [I.Note(bar * 32 * unit, .9, -12, 1) for bar in range(int(round(length / unit / 32)))]
    mix.add(S.level(I.bank(TAIKO, booms, length, sa), -22), wet=.3)
    mix.add(S.level(cymbals(length, unit * 4, 'x'), -34), where=.5, wet=.2)
    return mix.loop(), None


def last_boss():
    """Mayasura and Vritra, who holds back the water. The boss drums, in the scale of the eclipse."""
    unit = 60 / 152 / 4
    sa = I.SA
    lead = """S'~:8 R'^:4 S':4 N:4 D:4 P~:8
              M:2 P:2 D:2 N:2 S':4 N:2 D:2 P:4 M:4 P~:8
              G'~:8 R':4 S':4 M':4 G':4 R':4 S':4
              N:2 S':2 R':2 S':2 N:2 D:2 P:2 M:2 G:2 M:2 P:2 N:2 S'~:8"""
    run = """S:1 R:1 G:1 M:1 P:1 M:1 G:1 R:1 S:1 R:1 G:1 M:1 P:2 D:2 M:1 P:1 D:1 N:1 S':1 N:1 D:1 P:1 M:1 P:1 D:1 N:1 S':2 R':2
             G':2 R':1 S':1 R':2 S':1 N:1 S':2 N:1 D:1 N:2 D:1 P:1 D:2 P:1 M:1 P:2 M:1 G:1 M:2 G:1 R:1 G:2 M:2
             P:1 D:1 P:1 M:1 P:2 N:2 S':1 R':1 S':1 N:1 S':2 G':2 M':2 G':2 R':2 S':2 N:2 S':2 N:2 D:2
             P:1 M:1 G:1 R:1 S:4 P:1 M:1 G:1 R:1 S:4 P:1 M:1 G:1 R:1 S:2 R:2 G:2 M:2 P:2 N:2"""
    riff = """S:2 S:1 S:1 R:2 S:1 S:1 G:2 R:2 S:2 .N:2 S:2 S:1 S:1 M:2 G:1 R:1 S:2 R:2 S:2 .N:2
              S:2 S:1 S:1 R:2 S:1 S:1 G:2 R:2 S:2 .N:2 P:2 M:1 P:1 D:2 P:2 M:2 G:2 R:2 .N:2"""
    a, q = S.melody(lead, 'shubhapantuvarali', unit)
    c, _ = S.melody(run, 'shubhapantuvarali', unit)
    r, half = S.melody(riff, 'shubhapantuvarali', unit, octave=-1)
    length = 5 * q
    mix = S.Mix(length)
    mix.add(S.level(reed(a + S.shifted(a, 2 * q) + S.shifted(a, 4 * q), length, sa), -19), where=-.1, wet=.3, size=2.4)
    fast = S.shifted(c, q) + S.shifted(c, 3 * q)
    mix.add(S.level(I.electric(I.veena(fast, length, sa, bright=.8), 9), -18), where=.15, wet=.2, size=1.8)
    mix.add(S.level(soft_lead(S.shifted(a, 3 * q, 0, .8), length, sa), -24), where=.3, wet=.4, size=2.4)
    low = sum((S.shifted(r, k * half) for k in range(10)), [])
    guitars(mix, low, length, sa)
    skins = 'D.kTD.kT m.kTD.D. D.kTkTkT D.TkTkTk'
    mix.add(S.level(I.drum(I.THAVIL, bars(skins, skins, skins, 'TkTkD.TkTkD.TkTkD.D.D.D.D.TkTkTk'), length, unit), -19), wet=.15)
    mix.add(S.level(I.bank_drums(kicks(length, unit, (0, 2, 4, 6, 7, 8, 10, 12, 14, 15), (4, 12)), length, 16), -23), wet=.1)
    choir = S.melody("S:32\nG:16 R:16\nP:32\nD:16 P:16", 'shubhapantuvarali', unit, loud=.7)[0]
    mix.add(S.level(I.bank(52, sum((S.shifted(choir, k * q) for k in range(5)), []), length, sa), -26), wet=.5, size=3)
    booms = [I.Note(b * 32 * unit, .9, -12, 1) for b in range(int(round(length / unit / 32)))]
    mix.add(S.level(I.bank(TAIKO, booms, length, sa), -21), wet=.3)
    return mix.loop(), None


def groove(raga, bpm, theme, answer, second, riff, lead, reply, skins, extra, fight, sa=I.SA, fifth=7, swing=.05, dark=0.0, order='ABCA'):
    """The shape shared by the level pieces: a theme, an answer, a faster part, over bass, hand drums and a drone."""
    unit = 60 / bpm / 4
    parts, q = {}, 0
    for name, text in (('A', theme), ('B', answer), ('C', second)):
        parts[name], q = S.melody(text, raga, unit)
    r, half = S.melody(riff, raga, unit)
    length = len(order) * q
    calm = S.Mix(length)
    calm.add(S.level(drone(length, sa, fifth), -27), wet=.25)

    def gather(names, loud=1.0):
        return sum((S.shifted(parts[p], k * q, 0, loud) for k, p in enumerate(order) if p in names), [])
    calm.add(S.level(lead(gather('AC'), length, sa), -18), where=-.12, wet=.18 + dark * .2, size=1.6 + dark)
    calm.add(S.level(reply(gather('B'), length, sa), -19), where=.2, wet=.35, size=2 + dark)
    last = S.shifted(parts['B'], (len(order) - 1) * q, 0, .7)
    calm.add(S.level(reply(last, length, sa), -25), where=.35, wet=.4, size=2 + dark)
    bass = sum((S.shifted(r, k * half, -12) for k in range(int(round(length / half)))), [])
    calm.add(S.level(I.bank(BASS, bass, length, sa, hold=.8), -21), wet=.05)
    calm.add(S.level(I.drum(I.MRIDANGAM, skins, length, unit, swing=swing), -18), where=.08, wet=.12 + dark * .1)
    extra(calm, length, unit, sa)

    loud = S.Mix(length)
    loud.add(S.level(I.drum(I.THAVIL, fight, length, unit), -19), where=-.1, wet=.18)
    hits = [(b * unit * 4, 45 if b % 4 else 36, .9 if b % 4 == 0 else .6) for b in range(int(round(length / unit / 4)))]
    loud.add(S.level(I.bank_drums(hits, length, 48), -21), wet=.2)
    amp = I.electric(I.veena(S.shifted(bass, 0, 12), length, sa, bright=.75, ring=1.2), 6)
    loud.add(S.level(amp, -23), where=.2, wet=.1)
    return calm.loop(), loud.loop()


def plucked(notes, length, sa):
    return I.veena(notes, length, sa)


def driven(notes, length, sa):
    return I.electric(I.veena(notes, length, sa, bright=.75), 5)


def fiddle(notes, length, sa):
    x = I.bank(VIOLIN, notes, length, sa)
    return x + I.bank(VIOLIN, S.shifted(notes, .008, -.06), length, sa) * .6


def water_country():
    """Levels 11 to 20. Raga Suddha Dhanyasi, sung on the river: rolling, a little sad."""
    def extra(mix, length, unit, sa):
        mix.add(S.level(I.ghatam('g..tk.t.g.t.k.tk', length, unit), -28), where=-.4, wet=.2)
        drops = np.zeros(int((length + 2) * I.SR))
        for k in range(int(length / (unit * 8))):       # water dripping in time, high up
            p = (12, 19, 24, 15, 22, 17)[k * 5 % 6]
            y = I.struck(((sa * 2 ** (p / 12 + 1), 1, .5), (sa * 2 ** (p / 12 + 2), .25, .2)), .6)
            at = int((k * 8 + 6) * unit * I.SR)
            drops[at:at + len(y)] += y[:len(drops) - at]
        mix.add(S.level(drops, -32), where=.5, wet=.7, size=3)
    return groove(
        'suddha_dhanyasi', 96,
        """S':4 N:2 P:2 M:2 P:2 N^:4 P:4 M:2 G:2 S:2 G:2 M:4
           G:2 M:2 P:4 N:4 P:2 M:2 G^:4 S:4 .N:2 S:2 G:4
           M:3 G:1 M:2 P:2 N:4 S':4 G':4 S':2 N:2 P:4 N:4
           S':2 N:2 P:2 M:2 P:2 M:2 G:2 S:2 G:2 M:2 G:2 .N:2 S~:6 -:2""",
        """P~:12 N:4 S'~:12 G':4
           S':4 N:4 P~:8 M:4 P:4 G~:8
           G:4 M:4 P:4 N:4 S':8 N:4 P:4
           M:6 P:2 M:4 G:4 S~:14 -:2""",
        """S:2 G:1 M:1 P:2 M:1 G:1 M:2 P:1 N:1 S':2 N:1 P:1 N:2 P:1 M:1 P:2 M:1 G:1 M:2 G:1 S:1 G:2 -:2
           P:2 N:1 S':1 G':2 S':1 N:1 S':2 N:1 P:1 N:2 P:1 M:1 P:4 N:4 S':4 N:2 P:2
           G':1 S':1 N:1 P:1 S':1 N:1 P:1 M:1 N:1 P:1 M:1 G:1 P:1 M:1 G:1 S:1 G:2 M:2 P:2 N:2 S':4 N:2 P:2
           M:1 P:1 N:1 P:1 S':4 -:2 M:1 P:1 N:1 P:1 S':4 -:2 M:1 P:1 N:1 P:1 S':8""",
        """S:4 -:2 S:2 G:2 M:2 P:4 N:4 P:2 M:2 G:4 .N:4
           S:4 -:2 S:2 P:2 M:2 G:4 M:4 G:2 S:2 .N:2 .P:2 .N:4""",
        plucked, soft_lead,
        bars('D..kn.k. m.t.D.k.', 'D..kn.k. T.k.m.kt', 'D..kn.k. m.t.D.k.', 'D.k.m.g. TktkD.m.'),
        extra, bars('D..TD.k. m.kTD...', 'D..TD.kT D.kTm.kT'), swing=.1)


def hills():
    """Levels 21 to 30. Raga Malayamarutham, named for the wind off the hills. Forest at night."""
    def extra(mix, length, unit, sa):
        jaw = '1..1.11. 1.1..11.'.replace(' ', '')
        x = np.zeros(int((length + 1) * I.SR))
        t = I.seconds(.22)
        for k in range(int(length / unit)):             # morsing, the jaw harp
            if jaw[k % 16] == '1':
                sweep = 700 + 1500 * np.abs(np.sin(np.pi * (t / .22 + (k % 3) * .3)))
                buzz = sum(np.sin(2 * np.pi * sa / 2 * h * t) * np.exp(-((sa / 2 * h - sweep) / 320) ** 2) for h in range(1, 26))
                y = buzz * np.exp(-t / .07)
                at = int(k * unit * I.SR)
                x[at:at + len(y)] += y * (1 if k % 4 == 0 else .6)
        mix.add(S.level(x, -27), where=-.35, wet=.12)
        mix.add(S.level(cymbals(length, unit * 4, 'o...x...'), -37), where=.45, wet=.4)
    return groove(
        'malayamarutham', 108,
        """S:2 R:2 G:4 P:4 D:2 N:2 D:4 P:2 G:2 P~:6 -:2
           G:2 P:2 D:2 N:2 S'^:4 N:2 D:2 P:4 D:2 P:2 G:2 R:2 S:4
           S':3 N:1 D:2 P:2 D:2 N:2 S':4 R':4 S':2 N:2 D:4 P:4
           G:2 P:2 D:2 P:2 G:2 R:2 G:2 P:2 G:2 R:2 S:2 .N:2 S~:6 -:2""",
        """P~:8 D:4 N:4 S'~:16
           N:4 D:4 P~:8 G:4 P:4 D~:8
           S':6 R':2 G'~:8 R':4 S':4 N:4 D:4
           P:4 D:2 P:2 G:4 R:4 S~:14 -:2""",
        """S:1 R:1 G:1 P:1 D:2 P:2 G:1 P:1 D:1 N:1 S':2 N:2 D:1 N:1 S':1 R':1 G':2 R':2 S':2 N:2 D:2 P:2
           S':1 N:1 D:1 P:1 D:2 N:2 S':1 N:1 D:1 P:1 G:2 P:2 D:1 P:1 G:1 R:1 S:2 R:2 G:2 P:2 D:2 N:2
           S':2 -:1 D:1 N:2 -:1 P:1 D:2 -:1 G:1 P:2 -:1 R:1 G:2 P:2 D:2 N:2 S':4 N:2 D:2
           G:1 P:1 D:1 N:1 S':3 -:1 G:1 P:1 D:1 N:1 S':3 -:1 G:1 P:1 D:1 N:1 S':8 -:4""",
        """S:3 S:1 -:2 G:2 P:2 G:2 R:2 S:2 S:3 S:1 -:2 .N:2 .D:2 .P:2 .D:2 .N:2
           S:3 S:1 -:2 G:2 P:2 D:2 P:2 G:2 R:3 R:1 -:2 G:2 R:2 S:2 .N:2 .D:2""",
        plucked, fiddle,
        bars('D.ktn.D. k.m.n.kt', 'D.ktn.D. m.k.D.k.', 'D.ktn.D. k.m.n.kt', 'T.kTk.T. kTk.D.m.'),
        extra, bars('D.k.TkD. m.k.TkTk', 'D.k.TkD. TkD.TkD.'), dark=.4)


def festival_town():
    """Levels 31 to 40. Raga Hamsadhwani, bright and quick: a town dressed for a festival. The temple oboe leads."""
    def extra(mix, length, unit, sa):
        mix.add(S.level(I.ghatam('g.tkt.tkg.tkt.kt', length, unit), -28), where=-.4, wet=.15)
        mix.add(S.level(cymbals(length, unit * 4, 'o.x.o.xx'), -34), where=.45, wet=.3)
        bells = np.zeros(int((length + 1) * I.SR))
        for k in range(int(length / unit / 4)):
            y = I.ghungroo(.06, 7, .03) * (1 if k % 2 else .5)
            at = int((k * 4 + 2) * unit * I.SR)
            bells[at:at + len(y)] += y[:len(bells) - at]
        mix.add(S.level(bells, -36), where=.3, wet=.1)
        mix.add(S.level(I.drum(I.THAVIL, 'D.k.T.k. D.kTk.T.', length, unit), -25), where=-.2, wet=.2)
    return groove(
        'hamsadhwani', 120,
        """S':4 N:2 P:2 G:2 P:2 N:4 S':2 R':2 S':2 N:2 P:4 N:4
           P:2 N:2 S':2 R':2 G'^:4 R':2 S':2 N:2 S':2 R':2 S':2 N:2 P:2 G:4
           G:2 P:2 N:4 P:2 N:2 S':4 N:2 S':2 R':4 S':4 G':4
           R':2 S':2 N:2 P:2 N:2 P:2 G:2 R:2 G:2 P:2 N:2 R':2 S'~:6 -:2""",
        """G~:8 P:4 N:4 S'~:12 R':4
           G':6 R':2 S':4 N:4 P~:16
           N:4 S':4 R':4 G':4 P':8 G':4 R':4
           S':4 N:4 P:4 G:2 R:2 S~:14 -:2""",
        """S:1 R:1 G:1 P:1 N:2 P:2 G:1 P:1 N:1 S':1 R':2 S':2 N:1 S':1 R':1 G':1 P':2 G':2 R':2 S':2 N:2 P:2
           G':1 R':1 S':1 N:1 R':1 S':1 N:1 P:1 S':1 N:1 P:1 G:1 N:1 P:1 G:1 R:1 S:2 G:2 P:2 N:2 S':4 N:2 P:2
           N:2 S':1 N:1 P:2 N:1 P:1 G:2 P:1 G:1 R:2 G:1 R:1 S:2 R:2 G:2 P:2 N:2 S':2 R':2 G':2
           S:1 G:1 P:1 N:1 S':4 -:1 S:1 G:1 P:1 N:1 S':4 -:1 S:1 G:1 P:1 N:1 S':8 -:2""",
        """S:2 S:2 G:2 P:2 N:2 P:2 G:2 R:2 S:2 S:2 G:2 P:2 G:2 R:2 .N:2 .P:2
           S:2 S:2 G:2 P:2 N:2 P:2 G:2 R:2 P:2 P:2 G:2 R:2 G:2 R:2 S:2 .N:2""",
        reed, plucked,
        bars('D.ktn.kt D.k.m.kt', 'D.ktD.kt m.k.D.kt', 'D.ktn.kt D.k.m.kt', 'TktTktD. TktTktD.'),
        extra, bars('D.kTD.kT D.D.TkTk', 'D.kTD.kT TkTkD.D.'), swing=.04)


def eclipse():
    """Levels 41 to 50. Raga Shubhapantuvarali, the raga of grief, with the light going out."""
    def extra(mix, length, unit, sa):
        pad = S.melody("S:64\nR:32 S:32\nP:64\nD:32 P:32", 'shubhapantuvarali', unit, bar=64, loud=.6, octave=-1)[0]
        whole = 256 * unit
        pads = sum((S.shifted(pad, k * whole) for k in range(int(round(length / whole)))), [])
        mix.add(S.level(I.bank(STRINGS, pads, length, sa), -25), wet=.6, size=3.5)
        tolls = np.zeros(int((length + 6) * I.SR))
        bell = I.temple_bell(sa / 2, 6)
        for k in range(int(round(length / unit / 128))):
            at = int(k * 128 * unit * I.SR)
            tolls[at:at + len(bell)] += bell[:len(tolls) - at]
        mix.add(S.level(tolls, -28), where=-.2, wet=.6, size=3.5)
    return groove(
        'shubhapantuvarali', 100,
        """S:4 R^:2 S:2 .N:2 S:2 G:4 M:4 P:2 M:2 G:4 R:4
           G:2 M:2 P:4 D^:4 P:2 M:2 P~:8 M:4 G:4
           P:3 M:1 P:2 D:2 N:4 S':4 R':4 S':2 N:2 D:4 P:4
           M:2 P:2 D:2 P:2 M:2 G:2 R:2 G:2 R:2 S:2 .N:2 R:2 S~:6 -:2""",
        """P~:16 D:8 P:8
           M~:12 P:4 G~:16
           S'~:12 R':4 S':8 N:4 D:4
           P:4 M:4 G:4 R:4 S~:14 -:2""",
        """S:1 R:1 G:1 M:1 P:2 M:2 G:1 M:1 P:1 D:1 N:2 D:2 P:1 D:1 N:1 S':1 R':2 S':2 N:2 D:2 P:2 M:2
           S':1 N:1 D:1 P:1 N:1 D:1 P:1 M:1 D:1 P:1 M:1 G:1 P:1 M:1 G:1 R:1 S:2 G:2 M:2 P:2 D:2 N:2 S':4
           R':2 S':1 N:1 S':2 N:1 D:1 N:2 D:1 P:1 D:2 P:1 M:1 P:4 M:4 G:4 R:4
           S:1 G:1 M:1 P:1 N:4 -:1 S:1 G:1 M:1 P:1 N:4 -:1 S:1 G:1 M:1 P:1 N:2 S'~:8""",
        """S:4 -:2 S:2 R:2 S:2 .N:4 S:4 -:2 G:2 R:2 S:2 .N:4
           S:4 -:2 S:2 M:2 G:2 R:4 P:4 -:2 M:2 G:2 R:2 .N:4""",
        driven, soft_lead,
        bars('M...k.t. ..k.M.k.', 'M...k.t. T.k.m.k.', 'M...k.t. ..k.M.k.', 'M.k.T.k. TkTkM.m.'),
        extra, bars('M..TkTD. M.kTkTD.', 'M..TkTD. TkTkD.D.'), dark=.9, swing=0)


# ---------------------------------------------------------------- story and endings

def story():
    """The scrolling story: the title's melody told slowly, over a drone and distant thunder."""
    unit = 60 / 60 / 4
    sa = I.SA
    tune = """S:8 G:4 M:4 P~:12 -:4
              N:6 P:2 M:4 G:4 M~:12 -:4
              G:4 M:4 P:4 N:4 S'~:12 -:4
              N:4 S':2 N:2 P:8 M:4 G:4 M:4 G:4
              S':6 N:2 S':4 G':4 S'~:12 -:4
              N:4 P:4 M:4 P:4 G:6 M:2 G:2 S:2 S:4"""
    a, length = S.melody(tune, 'amritavarshini', unit, loud=.7)
    mix = S.Mix(length)
    mix.add(S.level(drone(length, sa), -24), wet=.4, size=3)
    mix.add(S.level(I.veena(a, length, sa, ring=4), -19), where=-.1, wet=.4, size=3)
    high = [n for n in a if n.start >= length / 3]
    mix.add(S.level(soft_lead(high, length, sa), -23), where=.2, wet=.6, size=3.2)
    pad = S.melody("S:64\nP:64\nS:32 P:32", 'amritavarshini', unit, bar=64, loud=.6, octave=-1)[0]
    mix.add(S.level(I.bank(STRINGS, pad, length, sa), -26), wet=.6, size=3.5)
    slow = 'M.......t.....k. m...k...t.m.....'
    mix.add(S.level(I.drum(I.MRIDANGAM, slow, length, unit, start=length / 3), -23), wet=.4, size=2.4)
    mix.add(S.level(I.thunder(6), -30), wet=.4, size=3, at=length * .62)
    return mix.loop(), None


def game_over():
    """She has fallen: a lone fiddle over the drone."""
    unit = 60 / 56 / 4
    sa = I.SA
    a, length = S.melody("""P~:8 M:2 P:2 G:4 R~:8 S:8
                            .N:4 S:4 R:4 G:4 R:2 S:2 .N:4 S~:8
                            D~:8 P:4 M:4 P:4 G:4 R~:8
                            G:4 R:4 S:4 .N:4 S~:12 -:4""", 'shubhapantuvarali', unit, loud=.7)
    mix = S.Mix(length)
    mix.add(S.level(drone(length, sa), -24), wet=.4, size=3)
    mix.add(S.level(fiddle(S.shifted(a, 0, -12), length, sa), -20), where=-.05, wet=.5, size=3.2)
    mix.add(S.level(I.drum(I.MRIDANGAM, 'M...............g.......t.......', length, unit), -26), wet=.5, size=3)
    return mix.loop(), None


def level_clear():
    """A level is won: one flourish, played once."""
    unit = 60 / 112 / 4
    sa = I.SA
    a, length = S.melody("G:1 M:1 P:1 N:1 S':2 G':2 S':1 N:1 P:1 M:1 P:2 N:2 S'~:16", 'amritavarshini', unit)
    mix = S.Mix(length)
    mix.add(S.level(I.veena(a, length, sa, ring=3.5), -17), where=-.15, wet=.3, size=2.4)
    mix.add(S.level(reed(a, length, sa), -21), where=.15, wet=.35, size=2.4)
    mix.add(S.level(I.drum(I.MRIDANGAM, 'TktTktD.TktTktD.M...............', length, unit), -18), wet=.2)
    mix.add(S.level(I.talam(2.5), -28), wet=.4, size=2.4, at=16 * unit)
    mix.add(S.level(drone(length, sa), -28), wet=.3)
    x = mix.once()
    end = int((length + 1.6) * I.SR)
    return I.fade(x[:end], .001, 1.4), None


def victory():
    """The rain is back: the title's melody, quick and with everyone playing."""
    unit = 60 / 100 / 4
    sa = I.SA
    a = """G:2 M:2 P:4 N:4 S'~:8 N:2 S':2 G':4 S':4
           N:4 P:2 M:2 P:4 N:4 P~:8 M:4 G:4
           P:2 N:2 S':4 G':6 S':2 N:2 S':2 N:2 P:2 M:4 P:4
           M:2 P:2 M:2 G:2 M:2 G:2 S:4 .N:2 G:2 S~:12"""
    b = """S':4 -:2 N:2 S':2 G':2 M':4 G':4 S':2 N:2 S':4 P:4
           N:2 S':2 N:2 P:2 M:2 P:2 N:4 P:4 N:4 S':4 G':4
           P':6 M':2 G':4 S':4 M':4 G':2 S':2 N:4 S':4
           G':2 S':2 N:2 P:2 N:2 P:2 M:2 G:2 M:2 P:2 N:2 G':2 S'~:8"""
    m, q = S.melody(a, 'amritavarshini', unit)
    n, _ = S.melody(b, 'amritavarshini', unit)
    length = 4 * q
    mix = S.Mix(length)
    mix.add(S.level(drone(length, sa), -26), wet=.3)
    mix.add(S.level(I.veena(m + S.shifted(m, 2 * q), length, sa), -19), where=-.2, wet=.2)
    mix.add(S.level(reed(S.shifted(n, q) + S.shifted(n, 3 * q), length, sa), -20), where=.05, wet=.3, size=2.2)
    mix.add(S.level(soft_lead(S.shifted(m, 0) + S.shifted(n, 3 * q), length, sa), -22), where=.25, wet=.4, size=2.4)
    r, half = S.melody("""S:3 S:1 -:2 G:2 P:4 M:2 G:2 S:3 S:1 -:2 .N:2 .P:4 .N:4
                          S:3 S:1 -:2 G:2 P:4 N:2 P:2 M:4 G:4 S:4 .N:4""", 'amritavarshini', unit, octave=-1)
    bass = sum((S.shifted(r, k * half) for k in range(8)), [])
    mix.add(S.level(I.bank(BASS, bass, length, sa, hold=.8), -21), wet=.05)
    mix.add(S.level(I.drum(I.MRIDANGAM, 'D.ktn.ktm.k.D.ktD.ktn.ktTktTktD.', length, unit, swing=.05), -18), where=.1, wet=.15)
    mix.add(S.level(I.drum(I.THAVIL, 'D...T.k.D.k.T...', length, unit), -24), where=-.2, wet=.2)
    mix.add(S.level(cymbals(length, unit * 4, 'o.x.'), -34), where=.4, wet=.3)
    x = mix.loop()
    return x + S.level(steady_rain(len(x), .5), -34), None


# Name in the game: piece, loudness. The quiet ones are meant to be quiet
PIECES = {
    'Title': (title, -18), 'Story': (story, -20), 'DryLands': (dry_lands, -17), 'WaterCountry': (water_country, -17),
    'Hills': (hills, -17), 'FestivalTown': (festival_town, -17), 'Eclipse': (eclipse, -17.5), 'Boss': (boss, -16),
    'LastBoss': (last_boss, -16), 'LevelClear': (level_clear, -17), 'GameOver': (game_over, -20), 'Victory': (victory, -17),
}
