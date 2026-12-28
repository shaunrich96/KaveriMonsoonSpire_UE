"""Draws a character by materials: each pixel is one of them, in a flat tone of its own"""
import numpy as np
import scipy.ndimage as ni

from common import cells


def fine(tones, limits, n):
    """A ramp with n tones instead of fewer, and the brightness where each begins."""
    x = np.linspace(0, len(tones) - 1, n)
    more = np.stack([np.interp(x, range(len(tones)), tones[:, i]) for i in range(3)], -1).round()
    return more, np.interp(np.linspace(-.5, len(tones) - .5, n + 1)[1:-1], np.arange(len(limits)) + .5, limits)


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
