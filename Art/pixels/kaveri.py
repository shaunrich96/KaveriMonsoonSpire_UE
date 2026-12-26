"""Kaveri: each pixel is hair, skin, blue silk, gold, ink, white or steel, in a flat tone of that material"""
import json
import os

import numpy as np
import scipy.ndimage as ni

from common import HERE, LINE, cells, hsv, lum, ramp

# Where her head is in every frame of her own sheet: how sure, its angle, x, y. Made by find_head.py
HEAD = json.load(open(os.path.join(HERE, 'head.json')))
# The colours of the weapons' light, brightest first, as in Art/Weapons/source/weapon_art.py
LIGHT = {'Blade': [(255, 253, 232), (255, 226, 128), (242, 168, 50), (150, 84, 22)], 'Bow': [(236, 255, 255), (150, 236, 244), (74, 184, 212), (34, 104, 140)],
         'Gourd': [(232, 255, 250), (128, 240, 224), (36, 186, 180), (14, 100, 118)], 'Bell': [(255, 247, 222), (255, 200, 110), (238, 128, 44), (142, 56, 22)],
         'Lotus': [(255, 240, 250), (255, 170, 222), (226, 80, 170), (126, 30, 108)]}


def fine(tones, limits, n):
    """A ramp with n tones instead of fewer, and the brightness where each begins."""
    x = np.linspace(0, len(tones) - 1, n)
    more = np.stack([np.interp(x, range(len(tones)), tones[:, i]) for i in range(3)], -1).round()
    return more, np.interp(np.linspace(-.5, len(tones) - .5, n + 1)[1:-1], np.arange(len(limits)) + .5, limits)


MATERIALS = [
    fine(ramp('4a0838 7a0f58 a81a70 d62a86 f04a9e fc7cb8 ffb4d8'), (48, 72, 98, 130, 162, 196), 9),     # hair
    fine(ramp('5e2834 8e4a40 b86c4c d88e5c eeae78 f8cc98'), (78, 106, 134, 160, 184), 8),               # skin
    fine(ramp('1c1c4c 24387c 2a5aa4 2f7ccc 50a0e4 8cccf8'), (40, 62, 84, 106, 136), 8),                 # silk
    fine(ramp('6e3820 a8641e dc9028 ffc040 ffe27c fff6c4'), (88, 116, 146, 176, 206), 7),               # gold
    (ramp('2c123a 3e1a44'), (26,)),                                                                     # ink
    (ramp('d8c8d0 fffaf0'), (215,)),                                                                    # white
    (ramp('34305a 565c84 8494b4 b4c4d8 e8f2fa'), (70, 110, 150, 195))]                                  # steel


def paint(classes, count, L, body, W, H, ox, oy, materials, cover=.5):
    """classes: where each material is in the drawing. count: how much each one counts for. Returns the picture and where it is."""
    m = np.stack(classes, -1) & body[..., None]
    mean = lambda x: cells(x * 1., ox, oy, W, H)
    w = mean(m)
    light = mean(m * L[..., None]) / (w + 1e-6)
    on = mean(body)[..., 0] > cover
    k = (w * np.array(count)).argmax(-1)
    # a lone pixel of one material joins those around it
    c = np.stack([ni.convolve(((k == j) & on) * 1, np.ones((3, 3), int), mode='constant') for j in range(len(materials))], -1)
    k = np.where(on & (np.take_along_axis(c, k[..., None], -1)[..., 0] < 2) & (k < 3), c.argmax(-1), k)
    t = np.take_along_axis(light, k[..., None], -1)[..., 0]
    t = np.where(t < 1, (light * w).sum(-1) / (w.sum(-1) + 1e-6), t)
    o = np.zeros((H, W, 4))
    for j, (tones, limits) in enumerate(materials):
        here = (k == j) & on
        smooth = ni.gaussian_filter(t * here, .8) / (ni.gaussian_filter(here * 1., .8) + 1e-6)
        o[here, :3] = np.asarray(tones)[np.digitize(t if j > 2 else t * .45 + smooth * .55, limits)][here]
    o[on, 3] = 255
    return o, on


def draw(f, head, W, H, ox, oy, light='Bow', echo=False):
    """head: how sure, angle, x, y. light: whose light is around her. echo: the see-through figures of a dash."""
    f = np.asarray(f).astype(float)
    a, c = f[..., 3] > 127, f[..., :3]
    h, s, v = hsv(c)
    L = lum(c)
    mean = lambda x: cells(x * 1., ox, oy, W, H)[..., 0]
    _, _, hx, hy = head
    upright = head[0] > .45 and abs(head[1]) <= 30
    y, x = np.mgrid[0:a.shape[0], 0:a.shape[1]]
    d = np.hypot(x - hx, y - hy)

    # light: the exact colours, and white sparks beside them, but not the white of her eye
    glow = a & np.any([np.abs(c - q).max(-1) < 2 for q in LIGHT[light]], 0)
    glow |= a & (c.min(-1) > 244) & (d > 16) & ni.binary_dilation(glow, iterations=6)
    if upright:
        glow &= ~((np.abs(x - hx + 3) < 8) & (np.abs(y - hy + 2) < 6) & (c.min(-1) > 225))
    body = a & ~glow

    ink = v < .27
    white = (d < 26) & (c.min(-1) > 150) & (s < .25) & (head[0] > .38)
    hair = ((h > 300) | (h < 4)) & (s > .35)
    blue = (h > 185) & (h < 260) & (s > .3)
    warm = ~hair & ~blue
    gold = warm & (((s > .69) & (h > 24) & (h < 62) & (v > .42)) | ((h > 40) & (h < 62) & (s > .5) & (v > .75)))
    # peach glints inside her hair are shine; warm bits deep inside the cloth are trim
    bright = (a & ~ink) * 1.
    around = ni.uniform_filter(bright, 25) + 1e-6
    in_hair, in_blue = (ni.uniform_filter(bright * q, 25) / around for q in (hair, blue))
    if upright:
        face = (y > hy - 24) & (np.abs(x - hx + 2) < 22) & (y < hy + 40)
        shine = warm & (in_hair > .62) & ~face
        shine |= warm & face & (((y < hy - 20) & (in_hair > .4)) | ((y < hy - 14) & (x < hx - 1)))
        over = warm & a & ~ink & (y < hy - 19) & (y > hy - 50) & (x < hx + 3)
        parts, _ = ni.label(over)       # small glints on her hair, but not a raised arm or what it holds
        shine |= over & (np.bincount(parts.ravel())[parts] < 160)
        gold &= ~((d < 17) & (x > hx - 13)) & ~((y > hy + 16) & (y < hy + 32) & (x > hx - 13) & (x < hx + 4) & (v < .95))
    else:                   # falling or lying down, a hand or a foot can be anywhere, so only small glints are shine
        parts, _ = ni.label(warm & a & ~ink)
        shine = warm & (in_hair > .62) & (np.bincount(parts.ravel())[parts] < 60)
    hair |= shine
    gold = gold & ~shine | (warm & ~gold & ~shine & (in_blue > .5))
    # her sword: grey, and in one piece bigger than the glints of her eyes and jewels
    steel = body & (s < .3) & (v > .3) & ~white & (light == 'Blade')
    parts, _ = ni.label(ni.binary_closing(steel, np.ones((3, 3))))
    steel &= np.bincount(parts.ravel())[parts] > 90
    hair, blue, gold, ink = (q & ~steel for q in (hair, blue, gold, ink))
    skin = warm & ~shine & ~gold & ~steel
    ink &= ~white
    lit = ~ink & ~white
    o, on = paint([hair & lit, skin & lit, blue & lit, gold & lit, ink, white, steel], [1, 1.05, 1, 1.25, .85, 1.5, 1.2], L, body, W, H, ox, oy, MATERIALS)

    if upright:             # the red of her lips
        lips = body & (v > .18) & ((h > 300) | (h < 8)) & (y > hy + 8) & (y < hy + 18) & (x > hx) & (x < hx + 11)
        o[(mean(lips) > .4) & on, :3] = (150, 44, 72)
    edge = on & ~ni.binary_erosion(on)
    if not upright:         # the sparks of a somersault keep their colour
        edge &= ni.convolve(on * 1, np.ones((3, 3), int), mode='constant') > 4
    o[edge, :3] = LINE

    much = mean(glow)
    bright = mean(np.where(glow, L, 0)) / (much + 1e-6)
    Y, X = np.mgrid[0:H, 0:W]
    here = (much > .35) & (~on | (much > .5))
    if echo:
        here &= ((Y + X) % 2 == 0) | (much > .95)
    tones = np.array(LIGHT[light][::-1], float)
    level = lum(tones)
    o[here, :3] = tones[np.digitize(bright, (level[1:] + level[:-1]) / 2)][here]
    o[here, 3] = 255
    return o
