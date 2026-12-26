"""The game's sound effects, one function each. Notes come from raga Amritavarshini (sa ga ma pa ni), so they agree with the music."""
import numpy as np

import instruments as I
from instruments import SA, SR, Note, band, clay, fade, noise, peak, pluck, seconds, stroke, struck

EFFECTS = {}


def effect(level=-3.0, wet=.12, size=1.0, takes=1):
    """Level is the peak in decibels. `takes` makes several versions, so that repeats don't sound like a machine."""
    def keep(f):
        EFFECTS[f.__name__] = (f, level, wet, size, takes)
        return f
    return keep


def tone(semis, length=.5, **how):
    return I.veena_body(pluck(Note(0, length, semis), SA, **how))


def lay(*parts):
    """parts: (sound, loudness, seconds from the start)."""
    n = max(int(at * SR) + len(x) for x, _, at in parts)
    y = np.zeros(n)
    for x, loud, at in parts:
        i = int(at * SR)
        y[i:i + len(x)] += x * loud
    return y


def whoosh(length=.25, low=500, high=3500, top=.45):
    """Air moving past: noise through a filter that opens and shuts."""
    t = seconds(length)
    u = t / length
    shape = np.where(u < top, u / top, (1 - u) / (1 - top)) ** 1.6
    slow, fast = band(noise(length), low * .5, low * 1.6)[:len(t)], band(noise(length), low * 1.5, high)[:len(t)]
    return peak((slow * .8 + fast * shape) * shape)


def sweep(length, f0, f1, curve=1.0, harmonics=(1.,)):
    t = seconds(length)
    f = f0 * (f1 / f0) ** ((t / length) ** curve)
    ph = 2 * np.pi * np.cumsum(f) / SR
    return sum(a * np.sin((k + 1) * ph) for k, a in enumerate(harmonics)) * np.exp(-3 * t / length)


def bubbles(length=.4, count=9, low=320, high=1100):
    """Water: each bubble is a short note that rises as it closes."""
    y = np.zeros(int((length + .2) * SR))
    for at in np.sort(I.rng.uniform(0, length, count)):
        f = I.rng.uniform(low, high)
        u = seconds(I.rng.uniform(.04, .1))
        b = np.sin(2 * np.pi * f * (u + 4 * u * u)) * np.exp(-u / .022) * (1 - np.exp(-u / .002))
        i = int(at * SR)
        y[i:i + len(b)] += b[:len(y) - i] * I.rng.uniform(.4, 1)
    return peak(y)


def crash(length=.4, low=200, high=5000, pieces=12, tone_=(500, 2600)):
    """Something breaks: a burst, then pieces that land one by one."""
    t = seconds(length)
    y = band(noise(length), low, high)[:len(t)] * np.exp(-t / .035)
    for at in I.rng.exponential(length * .25, pieces):
        if at < length - .06:
            f = I.rng.uniform(*tone_)
            p = struck(((f, 1, .06), (f * 1.71, .6, .04), (f * 2.6, .3, .03)), .06) * I.rng.uniform(.1, .5)
            i = int(at * SR)
            y[i:i + len(p)] += p
    return peak(y)


def thud(length=.35, f0=150, f1=48, knock=.3):
    t = seconds(length)
    f = f1 + (f0 - f1) * np.exp(-t / .03)
    y = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / (length * .3))
    return peak(y + band(noise(length), 300, 2500)[:len(t)] * np.exp(-t / .008) * knock)


# ---------------------------------------------------------------- weapons

def _blade(*notes, length=.45, air=.45):
    parts = [(whoosh(.2, 700, 6000, .3), air, 0)]
    parts += [(I.electric(tone(n, length, ring=1.4, bright=.8), 4), 1., .02 + k * .035) for k, n in enumerate(notes)]
    return lay(*parts)


@effect(-4, .1)
def BladeA(): return _blade(12)


@effect(-4, .1)
def BladeB(): return _blade(16)


@effect(-3, .16)
def BladeC(): return lay((_blade(12, 19, length=.7), 1, 0), (stroke('tabla_ghe4'), .5, .03))


@effect(-4, .1)
def BladeAir(): return _blade(19)


@effect(-3, .3, 1.8)
def BladeHeld():
    strum = [(I.electric(tone(n, 1.1, ring=2.4, bright=.85), 6), .8, k * .03) for k, n in enumerate((0, 7, 12, 16, 19, 24))]
    return lay((whoosh(.5, 400, 5000, .2), .4, 0), (stroke('tabla_ghe2'), .6, .02), *strum)


def _arrow():
    snap = band(noise(.03), 1500, 9000) * np.exp(-seconds(.03) / .005)
    return lay((tone(7, .16, bright=.5, ring=.35), .7, 0), (peak(snap), .3, 0), (whoosh(.22, 1200, 8000, .15), .5, .01))


@effect(-6, .08, takes=3)
def BowShot(): return lay(*[(_arrow(), .8, .012 * k) for k in range(3)])


@effect(-2, .3, 2)
def BowHeld():
    t = seconds(.5)
    zap = band(noise(.5), 900, 9000) * np.exp(-t / .07) * (np.sign(np.sin(2 * np.pi * 61 * t + 9 * np.sin(2 * np.pi * 17 * t))) * .5 + .6)
    return lay((_arrow(), .5, 0), (peak(zap), .8, .01), (I.thunder(1.8), .8, .02), (sweep(.25, 2400, 300, .5, (1, .4)), .3, 0))


@effect(-7, .1, takes=3)
def GourdPour(): return lay((bubbles(.16, 7, 420, 1300), 1, 0), (whoosh(.16, 800, 4000), .25, 0))


@effect(-5, .2, 1.4)
def GourdHeld():
    n = seconds(1.5)
    shower = band(noise(1.5), 1200, 8000)[:len(n)] * np.clip(n / .25, 0, 1) * np.clip((1.5 - n) / .6, 0, 1)
    return lay((peak(shower), .35, .15), (bubbles(1.3, 45, 500, 2000), .8, .1), (I.thunder(1.6), .4, 0))


@effect(-2, .2, 1.6)
def BellSlam(): return lay((I.temple_bell(SA, 1.6), .7, 0), (thud(.4), .9, 0), (crash(.35, 150, 2500, 8), .25, .01))


@effect(-3, .3, 2.4)
def BellHeld(): return lay(*[(I.temple_bell(SA * r, 2.6), .8, k * 4 / 30) for k, r in enumerate((1, 1, 1))], (thud(.3), .3, 0))


@effect(-5, .1, takes=3)
def LotusFling():
    t = seconds(.26)
    spin = band(noise(.26), 2000, 9000)[:len(t)] * (.5 + .5 * np.sin(2 * np.pi * 34 * t)) * np.exp(-t / .1)
    return lay((peak(spin), .8, 0), (struck(((2794 * I.rng.uniform(.98, 1.02), 1, .12), (4200, .5, .08)), .2), .35, 0))


def _petals(length, rate):
    t = seconds(length)
    spin = band(noise(length), 1500, 8000)[:len(t)] * (.5 + .5 * np.sin(2 * np.pi * rate * t)) ** 2 * np.clip(t / .05, 0, 1) * np.exp(-t / (length * .5))
    return peak(spin)


@effect(-5, .15)
def LotusRing(): return lay((_petals(.5, 26), .9, 0), *[(struck(((SA * 4 * 2 ** (n / 12), 1, .25),), .3), .3, k * .025) for k, n in enumerate((0, 4, 7, 11, 12))])


@effect(-4, .2, 1.6)
def LotusHeld(): return lay((_petals(1.2, 14), 1, 0), *[(struck(((SA * 4 * 2 ** (n / 12), 1, .6), (SA * 8 * 2 ** (n / 12), .3, .3)), .7), .35, k * .05) for k, n in enumerate((0, 4, 6, 7, 11, 12))])


@effect(-9, .25, 1.4)
def ChargeReady(): return lay(*[(struck(((SA * 4 * 2 ** (n / 12), 1, .5), (SA * 8.02 * 2 ** (n / 12), .4, .3)), .55), .7, k * .05) for k, n in enumerate((7, 12))])


def _summon(semis):
    return lay((tone(semis, .5, bright=.7), .8, .02), (I.ghungroo(.12, 6, .05), .35, 0), (whoosh(.18, 900, 6000), .3, 0))


@effect(-7, .2)
def SwitchBlade(): return _summon(12)


@effect(-7, .2)
def SwitchBow(): return _summon(16)


@effect(-7, .2)
def SwitchGourd(): return _summon(18)


@effect(-7, .2)
def SwitchBell(): return _summon(19)


@effect(-7, .2)
def SwitchLotus(): return _summon(23)


# ---------------------------------------------------------------- Kaveri

@effect(-17, .05, .6, takes=4)
def Step(): return lay((I.ghungroo(.05, 4, .03), .5, 0), (thud(.09, 180, 90, .5), .8, 0))


@effect(-9, .1)
def Jump(): return lay((whoosh(.22, 500, 3000, .3), .6, 0), (I.ghungroo(.14, 10, .05), .6, 0), (stroke('tabla_tun1', 5)[:int(.2 * SR)], .35, 0))


@effect(-8, .15)
def DoubleJump(): return lay((whoosh(.4, 600, 5000, .4), .7, 0), (I.ghungroo(.3, 20, .12), .7, 0), (tone(19, .3), .35, 0), (tone(24, .3), .35, .06))


@effect(-13, .08, takes=2)
def Land(): return lay((thud(.14, 150, 70, .4), 1, 0), (I.ghungroo(.08, 8, .03), .5, .01))


@effect(-7, .12)
def Dash(): return lay((whoosh(.34, 450, 6500, .2), 1, 0), (I.ghungroo(.2, 12, .08), .4, 0), (stroke('tabla_ghe7', 3)[:int(.3 * SR)], .5, 0))


@effect(-4, .12)
def Hurt(): return lay((stroke('tabla_dhec', -3), 1, 0), (stroke('tabla_ghe5', -2)[:int(.5 * SR)], .7, 0), (tone(13, .35, buzz=.03), .5, .01), (tone(12, .35, buzz=.03), .5, .015))


@effect(-3, .35, 2.4)
def Die():
    fall = [(tone(n, .7, ring=2.6), .7, .12 + k * .17) for k, n in enumerate((12, 8, 6, 3, 1, 0))]
    return lay((stroke('tabla_ghe5', -3), 1, 0), (I.ghungroo(.5, 24, .2), .35, .05), *fall, (stroke('tabla_ghe6', -4), .9, 1.2))


@effect(-2, .2, 1.6)
def Impaled(): return lay((struck(((1870, 1, .3), (3310, .7, .2), (5230, .5, .15)), .4), .5, 0), (thud(.35, 190, 45, .8), 1, 0), (stroke('tabla_dhec', -6), .8, .01))


# ---------------------------------------------------------------- things to find and break

@effect(-10, .2, takes=3)
def Raindrop():
    u = seconds(.16)
    drop = np.sin(2 * np.pi * (900 * u + 5200 * u * u)) * np.exp(-u / .03)
    n = (12, 16, 19)[int(I.rng.integers(0, 3))]
    return lay((drop, .7, 0), (struck(((SA * 4 * 2 ** ((n - 12) / 12), 1, .3), (SA * 8 * 2 ** ((n - 12) / 12), .3, .15)), .35), .5, .03))


@effect(-6, .3, 1.8)
def Heal(): return lay(*[(tone(n, .9, ring=2.5, buzz=.004), .7, k * .08) for k, n in enumerate((12, 16, 18, 19, 23, 24))], (bubbles(.6, 14, 700, 1900), .25, 0))


@effect(-5, .25, 1.6)
def PowerUp(): return lay(*[(tone(n, .6, bright=.75), .7, k * .055) for k, n in enumerate((0, 4, 7, 11, 12, 16))], (I.talam(1.4), .35, .32), (stroke('tabla_na_o'), .6, .32), (stroke('tabla_ghe4'), .6, .32))


@effect(-5, .25, 1.6)
def ChestOpen():
    creak = I.electric(sweep(.35, 160, 330, .7, (1, .8, .6, .5, .4)) * (.6 + .4 * np.sin(2 * np.pi * 43 * seconds(.35))), 2)
    return lay((creak, .35, 0), (thud(.25, 170, 80, .7), .6, .02), (I.ghungroo(.7, 40, .3), .5, .3), *[(tone(n, .8), .6, .3 + k * .07) for k, n in enumerate((7, 11, 12, 16, 19))])


@effect(-6, .1, takes=3)
def PotBreak(): return lay((clay('gum'), .8, 0), (crash(.4, 500, 7000, 16, (900, 3800)), .9, .005))


@effect(-3, .2, 1.4)
def WallBreak(): return lay((thud(.5, 130, 38, .6), 1, 0), (crash(.8, 90, 2600, 26, (220, 1200)), .9, .01))


@effect(-5, .3, 2.2)
def DoorOpen(): return lay((crash(.9, 60, 500, 0), .5, 0), (thud(.5, 90, 40), .6, .5), (I.temple_bell(SA, 2.6), .6, .55), (I.temple_bell(SA * 1.5, 2.2), .4, .8))


# ---------------------------------------------------------------- enemies

@effect(-7, .06, takes=3)
def EnemyHit(): return lay((stroke('tabla_te2', -2), .8, 0), (thud(.14, 260, 90, .8), .8, 0), (band(noise(.05), 1500, 7000) * np.exp(-seconds(.05) / .01), .12, 0))


@effect(-6, .2, 1.4, takes=2)
def EnemyDie():
    t = seconds(.6)
    ash = band(noise(.6), 900, 6000)[:len(t)] * np.exp(-t / .2) * np.clip(t / .05, 0, 1)
    return lay((stroke('tabla_ghe5', -1)[:int(.6 * SR)], .8, 0), (stroke('tabla_dhec', -4), .7, 0), (peak(ash), .4, .04), (sweep(.5, 420, 90, .7, (1, .5, .3)), .4, .02))


@effect(-9, .15, takes=2)
def EnemySwing(): return lay((whoosh(.26, 260, 2200, .5), 1, 0), (stroke('tabla_te1', -5), .3, .1))


@effect(-9, .2, takes=2)
def ShotMagic():
    t = seconds(.35)
    hum = np.sin(2 * np.pi * (520 * t - 380 * t * t) + 3 * np.sin(2 * np.pi * 38 * t)) * np.exp(-t / .12)
    return lay((hum, .7, 0), (whoosh(.3, 500, 3000, .2), .4, 0))


@effect(-8, .15, takes=2)
def ShotFire():
    t = seconds(.45)
    roar = band(noise(.45), 180, 2400)[:len(t)] * np.exp(-t / .14) * np.clip(t / .02, 0, 1) * (1 + .5 * np.sin(2 * np.pi * 27 * t))
    return lay((peak(roar), 1, 0), (thud(.2, 200, 80, 0), .4, 0))


@effect(-9, .15, takes=2)
def ShotWater(): return lay((bubbles(.22, 9, 260, 800), 1, 0), (whoosh(.25, 500, 2600, .25), .5, 0))


@effect(-8, .15, takes=2)
def ShotStone(): return lay((whoosh(.3, 200, 1600, .3), .8, 0), (stroke('tabla_ke3', -6), .6, 0), (thud(.16, 140, 70, .5), .6, 0))


@effect(-9, .2, 1.2, takes=2)
def ShotBlocked(): return lay((I.talam(.4), .8, 0), (stroke('tabla_na_s', 4), .4, 0))


# ---------------------------------------------------------------- bosses

@effect(-2, .4, 3)
def BossAlert(): return lay((I.conch(2.8, SA * .75), .8, 0), (stroke('tabla_ghe5', -5), 1, .0), (stroke('tabla_ghe6', -5), 1, .5), *[(stroke('tabla_dhec', -5), .8, 1 + k * .11) for k in range(8)], (stroke('tabla_ghe5', -6), 1, 1.95), (I.temple_bell(SA / 2, 3), .4, 1.95))


def _roar(length, f0):
    t = seconds(length)
    f = f0 * (1 + .35 * np.sin(np.pi * t / length)) * (1 + .03 * np.sin(2 * np.pi * 29 * t))
    ph = 2 * np.pi * np.cumsum(f) / SR
    voice = np.tanh(3 * sum(np.sin(h * ph + h * h) / h for h in range(1, 18))) + band(noise(length), 200, 2500)[:len(t)] * .8
    out = band(voice, 280, 900) * 1.1 + band(voice, 60, 260) + band(voice, 1700, 2900) * .4
    return peak(out * np.clip(t / .08, 0, 1) * np.clip((length - t) / .5, 0, 1))


@effect(-2, .35, 2.4)
def BossRoar(): return lay((_roar(1.5, 68), 1, 0), (stroke('tabla_ghe5', -6), .8, 0))


@effect(-2, .2, 1.6, takes=2)
def BossSlam(): return lay((thud(.7, 120, 32, .5), 1, 0), (crash(.6, 60, 1500, 14, (180, 900)), .6, .01), (fade(stroke('tabla_ghe6', -7)[:SR], end=.5), .7, 0))


@effect(-2, .1, takes=3)
def BossHit(): return lay((stroke('tabla_dhec', -5), 1, 0), (struck(((610, 1, .16), (1420, .6, .1), (2330, .4, .06)), .2), .4, 0))


@effect(-1, .4, 3)
def BossDie():
    booms = [(thud(.7, 130 - 12 * k, 36, .6), .8, .28 * k) for k in range(5)]
    return lay((_roar(2.2, 58), .8, 0), *booms, (crash(2.2, 60, 2400, 60, (160, 1400)), .6, .2), (I.temple_bell(SA / 2, 4.5), .7, 1.7), (I.thunder(4), .7, 1.6))


# ---------------------------------------------------------------- traps

@effect(-8, .15)
def TrapWarn(): return lay((crash(.5, 100, 1800, 14, (300, 1500)), .8, 0), (stroke('tabla_ke3', -4), .5, .1), (stroke('tabla_ke3', -4), .5, .25))


@effect(-5, .15)
def TrapSpikes(): return lay(*[(struck(((f, 1, .22), (f * 1.6, .6, .14), (f * 2.4, .4, .1)), .3), .4, k * .012) for k, f in enumerate((1650, 1980, 1790, 2240))], (whoosh(.16, 1000, 7000, .3), .6, 0))


@effect(-6, .15)
def TrapFire(): return ShotFire()


# ---------------------------------------------------------------- menus

@effect(-8, .1)
def MenuMove(): return lay((clay('ki'), .6, 0), (struck(((SA * 4, 1, .1),), .12), .4, 0))


@effect(-7, .25, 1.6)
def MenuChoose(): return lay((stroke('tabla_na_o'), .6, 0), (tone(12, .6), .8, 0), (tone(19, .7), .7, .07), (I.talam(1.2), .25, .07))


@effect(-8, .1)
def MenuRefuse(): return lay((stroke('tabla_te_m', -4), .8, 0), (stroke('tabla_te_m', -6), .8, .11))


@effect(-5, .3, 2)
def SkillBought(): return lay((I.temple_bell(SA * 2, 2), .5, 0), *[(tone(n, .9, ring=2.4), .7, .05 + k * .06) for k, n in enumerate((12, 16, 18, 19, 23, 24, 28))])


@effect(-10, .2)
def Pause(): return lay((stroke('tabla_tun2')[:int(.7 * SR)], .8, 0), (stroke('tabla_ke3'), .4, 0))


def make(name):
    """All versions of one effect, in stereo."""
    I.rng = np.random.default_rng(sum(ord(c) * (i + 3) for i, c in enumerate(name)))
    f, level, wet, size, takes = EFFECTS[name]
    out = []
    for _ in range(takes):
        x = f()
        x = np.concatenate([x, np.zeros(int(min(size, .15 + wet * size * 2) * SR))])
        x = band(I.room(x, size, wet * .8), 35)
        end = np.nonzero(np.abs(x).max(1) > np.abs(x).max() * .002)[0][-1] + 1
        out.append(peak(fade(x[:end], .0005, min(.08, end / SR / 4)), 10 ** (level / 20)))
    return out
