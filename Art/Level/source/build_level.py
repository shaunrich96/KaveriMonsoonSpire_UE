"""Builds the pictures of the ten levels: renders the scenes of model_<place>.py, turns them into pixel art and packs a sheet for each place.

    python3 build_level.py [Bazaar ...]

Needs Blender's Python module (pip install bpy, about 1 GB) besides numpy, scipy and pillow. About three minutes for a place. The rendered pictures
stay in the temporary folder, so changes to the colours below don't need them again: --keep uses the ones that are there, --only=near,blocks renders
those again and keeps the others. One rendered pixel covers 2 x 2 units in the game.
"""
import json, os, subprocess, sys, tempfile
import numpy as np
from pixel_art import load, palette, pixel, big, dull, fade, over
from props import flame, mote, pack, props, FOOT, MIDDLE

HERE = os.path.dirname(os.path.abspath(__file__))
FAR_BASE, MID_BASE = 60, 90                                            # heights in the game where the far town and the middle row stand
SCENES = {'near': 50, 'mid': 24, 'far': 15, 'clouds': 15, 'blocks': 50}      # pixels to one block

def bands(y, stops): return np.stack([np.interp(y, [s[0] for s in stops], [s[1][k] for s in stops]) for k in range(3)], -1)

# How the layers of each place are put together. sky: colours from the top (0) to the bottom (1); sun: across, down, reach, colour, how round.
# paint: a function that draws the sun or an eclipse instead. far, mid, near: the colour of the air, how much of it (far: next to the camera, for
# each step back, at most), and a tint. leafy: how big a step in depth must be to get an outline in the far picture; leaves need a big one.
PLACES = {
    'Bazaar': dict(sky=[(0, (44, 30, 84)), (.28, (92, 46, 118)), (.46, (176, 74, 118)), (.58, (240, 130, 92)), (.66, (255, 190, 120)), (1, (214, 110, 110))], sun=(560, 395, 300, (70, 60, 20)), clouds=((148, 74, 124), .80, .45),
                   far=((176, 102, 124), .34, .06, .78, (1, 1, 1)), ground=(74, 40, 66), mid=((112, 62, 104), .34, (.82, .78, .84)), near=((58, 32, 74), .16, (.80, .76, .82))),
    'Jungle': dict(sky=[(0, (120, 176, 170)), (.3, (160, 208, 188)), (.6, (206, 232, 200)), (1, (150, 196, 170))], sun=(520, 60, 520, (60, 60, 30)), leafy=9, far=((170, 218, 192), .10, .05, .80, (.95, 1, .92)), ground=(40, 92, 66),
                   mid=((104, 172, 136), .33, (.88, .96, .84)), near=((22, 56, 46), .09, (.96, .96, .86))),
}

def disc(at, r, core, halo, reach):
    """A sun or an eclipse in the sky"""
    def paint(c, x, y): d = np.hypot(x - at[0], y - at[1]); c = c + np.clip(1 - (d - r) / reach, 0, 1)[..., None] ** 2 * np.array(halo, float); c[d < r] = core; return c
    return paint

PLACES['Aqueduct'] = dict(sky=[(0, (96, 150, 186)), (.35, (142, 192, 206)), (.62, (208, 232, 224)), (1, (150, 190, 196))], clouds=((196, 220, 224), .55, .55), far=((178, 212, 214), .16, .05, .78, (.95, 1, 1.02)), ground=(52, 104, 118),
                          mid=((128, 180, 186), .32, (.92, .96, .94)), near=((26, 58, 74), .10, (.92, .92, .88)))
PLACES['Grove'] = dict(sky=[(0, (112, 186, 196)), (.3, (178, 218, 190)), (.52, (250, 226, 158)), (.66, (255, 206, 128)), (1, (240, 196, 140))], paint=disc((640, 330), 44, (255, 250, 220), (70, 50, 20), 300), clouds=((255, 236, 200), .5, .7),
                       leafy=9, far=((250, 214, 150), .20, .055, .80, (1.05, 1, .86)), ground=(92, 140, 128), mid=((214, 190, 136), .24, (.94, .94, .84)), near=((66, 58, 44), .10, (.88, .88, .80)))

PLACES['Library'] = dict(sky=[(0, (40, 28, 44)), (1, (70, 44, 50))], far=((86, 66, 104), .22, .05, .62, (.9, .85, .95)), ground=(44, 28, 38), mid=((58, 40, 66), .30, (.86, .80, .84)), near=((34, 20, 34), .06, (.94, .90, .86)))
PLACES['Mine'] = dict(sky=[(0, (10, 16, 34)), (.5, (20, 52, 74)), (1, (18, 36, 58))], far=((26, 84, 108), .20, .05, .70, (.95, 1, 1.1)), ground=(14, 26, 40), mid=((22, 62, 86), .30, (.86, .92, 1)), near=((14, 20, 40), .08, (.94, .92, .94)))
PLACES['Palace'] = dict(sky=[(0, (56, 128, 206)), (.4, (128, 190, 228)), (.65, (250, 226, 176)), (1, (240, 200, 150))], clouds=((255, 244, 226), .55, .6), far=((226, 210, 190), .14, .05, .72, (1.02, 1, .94)), ground=(150, 126, 90), mid=((196, 176, 170), .22, (.96, .92, .90)), near=((86, 44, 56), .07, (.94, .90, .86)))

def stars(paint, n, colour, until):
    def night(c, x, y):
        r = np.random.default_rng(4); h, w = x.shape
        for _ in range(n): a, b = r.integers(0, w - 2), int(r.random() ** 1.5 * until); c[b, a] = colour; c[b:b + 1 + (r.random() < .2), a:a + 1 + (r.random() < .2)] = colour
        return paint(c, x, y)
    return night
def corona(at, r):
    """The eclipse, with flames all round"""
    def paint(c, x, y):
        a = np.arctan2(y - at[1], x - at[0]); d = np.hypot(x - at[0], y - at[1]); k = r * (1.16 + .10 * np.sin(a * 9) * np.sin(a * 4 + 1) + .07 * np.sin(a * 23 + 2)); c = c + np.clip(1 - (d - r) / 330, 0, 1)[..., None] ** 2 * np.array([150, 70, 10.])
        c[d < k] = (255, 150, 40); c[d < (k + r) / 2] = (255, 236, 150); c[d < r] = (16, 8, 14); return c
    return paint
PLACES['Temple'] = dict(sky=[(0, (78, 164, 206)), (.35, (142, 204, 218)), (.65, (226, 236, 206)), (1, (190, 200, 160))], clouds=((250, 250, 236), .62, .62), leafy=9, far=((206, 218, 196), .08, .024, .66, (1, .98, .88)), ground=(70, 96, 84), mid=((128, 142, 122), .20, (.94, .92, .84)), near=((40, 38, 40), .07, (.94, .90, .80)))
PLACES['Spire'] = dict(sky=[(0, (26, 22, 72)), (.3, (58, 50, 130)), (.55, (120, 98, 178)), (.75, (190, 160, 206)), (1, (214, 196, 224))], paint=stars(disc((850, 150), 74, (18, 14, 46), (120, 110, 60), 210), 170, (236, 240, 255), 330), far=((150, 132, 196), .16, .05, .74, (.92, .94, 1.06)), ground=(170, 160, 210), leafy=9, mid=((150, 136, 200), .28, (.92, .94, 1.04)), near=((44, 40, 92), .10, (.92, .94, 1.02)))
PLACES['Core'] = dict(dull=.34, sky=[(0, (34, 10, 20)), (.35, (96, 20, 24)), (.6, (190, 52, 24)), (.75, (246, 120, 36)), (1, (200, 60, 24))], paint=corona((620, 190), 92), far=((166, 44, 26), .10, .055, .74, (1, .92, .9)), ground=(120, 30, 20), mid=((120, 34, 28), .20, (.98, .92, .92)), near=((40, 12, 18), .06, (.98, .94, .94)))

def layers(place, get):
    from scipy.cluster.vq import kmeans2
    P = PLACES[place]; h, w = 700, 1200; y, x = np.mgrid[:h, :w]; c = bands(y / (h - 1), P['sky'])
    if 'sun' in P: a, b, reach, col = P['sun']; c += np.clip(1 - np.hypot(x - a, (y - b) * 1.15) / reach, 0, 1)[..., None] ** 1.6 * np.array(col)
    if 'paint' in P: c = P['paint'](c, x, y)
    c = np.clip(c, 0, 255); few, _ = kmeans2(c[::9, ::9].reshape(-1, 3), 26, minit='++', seed=2); far = pixel(np.dstack([c, np.full((h, w), 255.)]), np.zeros((h, w)), few, dither=P.get('dither', 26)); far[..., 3] = 255
    if 'clouds' in P: a, z = get('clouds'); air, m0, m1 = P['clouds']; a = fade(a, air, np.linspace(m0, m1, a.shape[0])[:, None] * np.ones(a.shape[1])); over(far, pixel(a, z, palette([a], 12), 99, dither=14, rim=1), 0, h - a.shape[0] - 60)
    air, m0, step, most, t = P['far']; a, z = get('far'); foot = (1040 - FAR_BASE) // 2; a = fade(dull(a, P.get('dull', .2)) * [*t, 1], air, np.clip(m0 + (z - 3.5) * step, m0 - .04, most)); far[foot - 60:, :, :3] = P['ground']; over(far, pixel(a, z, palette([a], 48), P.get('leafy', .25)), 0, foot - a.shape[0] + 60)
    far[foot - 2:, :, :3] = P['ground']; out = [far]
    for row, line, n in (('mid', .12, 48), ('near', .10, 88)): air, much, t = P[row]; a, z = get(row); a = fade(dull(a, .13) * [*t, 1], air, much); out.append(pixel(a, z, palette([a], n), line))
    return out

def light(name, down):
    """How bright a block is, by its distance below the floor's edge: the ground sinks into darkness and a pit is a dark shaft"""
    if name.startswith('Ground'): return np.interp(down, [0, .4, 2.2, 4], [.80, .62, .36, .22])
    if name.startswith('Wall'): return np.full(len(down), .82)
    if name.startswith('Floor'): return np.interp(down, [0, .3, .34, 1], [1.08, 1.02, .92, .80])
    if name == 'Mass': return np.full(len(down), .30)
    if name == 'Pit': return np.interp(down, [-.24, -.19, -.17, .6, 1.95, 2.02, 2.4, 4, 6], [.75, .75, .42, .30, .13, .62, .46, .26, .2])
    return np.ones(len(down))

def pieces(place, get):
    a, z = get('blocks'); plan = json.load(open(os.path.join(temp(place), 'blocks.json'))); u, top = SCENES['blocks'], plan['top']; a[..., :3] *= 1.12; down = -(top - (np.arange(a.shape[0]) + .5) / u)
    cut = {n: (slice(round((top - z1) * u), round((top - z0) * u)), slice(round(x0 * u), round(x1 * u))) for n, (x0, x1, z0, z1, _, _) in plan['at'].items()}
    for n, (_, cols) in cut.items(): a[:, cols, :3] *= light(n, down)[:, None, None]
    a = pixel(a, z, palette([a], 96), .08); return {n: (big(a[rows, cols]), tuple(plan['at'][n][4:])) for n, (rows, cols) in cut.items()}

def temp(place): d = os.path.join(tempfile.gettempdir(), 'kaveri_modelled', place); os.makedirs(d, exist_ok=True); return d

def render(place, scenes):
    for scene in scenes: subprocess.run([sys.executable, os.path.join(HERE, 'model_%s.py' % place.lower()), scene, os.path.join(temp(place), scene + '.png'), '32', str(SCENES[scene])], check=True, stdout=subprocess.DEVNULL)

def pictures(place):
    get = lambda scene: load(os.path.join(temp(place), scene + '.png')); far, mid, near = layers(place, get)
    out = {'Far': (big(far), MIDDLE), 'Mid': (big(mid), (.5, 1 + (MID_BASE - SCENES['mid']) / (2 * mid.shape[0]))), 'Near': (big(near), (.5, 1))}      # held where the floor blocks have their middle
    out.update({'Flame%d' % (k + 1): (flame(k), FOOT) for k in range(4)}, Mote=(mote(place), MIDDLE)); out.update(pieces(place, get))
    if place == 'Temple': out.update(props())                              # the pots, the chest, the door and the weak wall, which all places share
    return out

if __name__ == '__main__':
    only = [a[7:].split(',') for a in sys.argv[1:] if a.startswith('--only=')]
    for place in [a for a in sys.argv[1:] if not a.startswith('--')] or list(PLACES):
        if '--keep' not in sys.argv: render(place, only[0] if only else [s for s in SCENES if s != 'clouds' or 'clouds' in PLACES[place]])
        pack(place, pictures(place), os.path.dirname(HERE))
