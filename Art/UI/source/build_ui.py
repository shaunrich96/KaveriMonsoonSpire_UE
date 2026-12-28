"""Draws the on-screen display and the pickups: ../UI_Sheet, ../Pickup_Sheet and ../UI_Animations.json.

Needs numpy, scipy and pillow. The look is South Indian temple jewellery: red kemp stones set in gold,
brass lamps and lotuses. Run: python3 build_ui.py [folder for a preview]
"""
import json
import math
import os
import sys
import numpy as np
from PIL import Image
from pixels import *

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
ZOOM = 2        # screen pieces are stored enlarged, so they stay sharp in windows of any size
FRAMES = 12
TAU = 2*math.pi


# ---------- the display ----------
def gem_corner(a, cx, cy, colors, r=6):
    a.ink(a.diamond(cx, cy, r+2))
    a.put(a.diamond(cx, cy, r+1), GOLD, 0.75-(a.y-cy)/r*0.25)
    a.put(a.diamond(cx, cy, r-1.5), colors, 0.62-(a.x-cx+a.y-cy)/r*0.3)


def frame(size, colors, corner=6, fill=NAVY, alpha=255, light=0.75):
    """A dark panel in a gold frame with a stone in each corner. Its middle can be stretched."""
    a = Art(size)
    m = corner//2+1
    e = size-m
    a.ink(a.box(m, m, e, e))
    rim = a.box(m+1, m+1, e-1, e-1)
    edge = np.minimum(np.minimum(a.x-m, e-a.x), np.minimum(a.y-m, e-a.y))
    a.put(rim, GOLD, np.where(edge < 2, light+0.15, np.where(edge < 3, light, light-0.3)))
    a.ink(a.box(m+4, m+4, e-4, e-4))
    inside = a.box(m+5, m+5, e-5, e-5)
    a.put(inside, fill, 0.2)
    a.im[inside, 3] = alpha
    for cx in (corner+2, size-corner-2):
        for cy in (corner+2, size-corner-2):
            gem_corner(a, cx, cy, colors, corner)
    return a


def portrait():
    """Her face from the picture that all of her moves are drawn from."""
    im = np.array(Image.open(os.path.join(HERE, '..', '..', 'Kaveri', 'source', 'figure', 'stand.png')).convert('RGB'))
    grey, _ = ni.label(np.abs(im.astype(int)-im[0, 0]).max(-1) < 40)
    im[grey == grey[0, 0]] = (38, 104, 112)
    face = Image.fromarray(im).crop((466, 24, 754, 312)).resize((72, 72), Image.BOX).quantize(48, dither=Image.Dither.NONE).convert('RGB')
    a = frame(92, RUBY, 7)
    a.im[10:82, 10:82, :3] = np.array(face)
    a.im[10:82, 10:82, 3] = 255
    shade = np.zeros((92, 92), bool)
    shade[10:12, 10:82] = shade[10:82, 10:12] = True
    a.im[shade, :3] = (a.im[shade, :3]*0.55).astype(np.uint8)
    for cx in (9, 83):
        for cy in (9, 83):
            gem_corner(a, cx, cy, RUBY, 7)
    return a


def cushion(a, x0, y0, x1, y1, colors, shine=1.0):
    """A polished stone."""
    m = a.box(x0, y0, x1, y1, 5)
    cx, cy, rx, ry = (x0+x1)/2, (y0+y1)/2, (x1-x0)/2, (y1-y0)/2
    v = (a.y-cy)/ry
    light = 0.5-0.28*v-0.12*np.abs((a.x-cx)/rx)**3
    light = np.where(a.box(x0+4, y0+4, x1-4, y1-4, 3), light+0.12, light)
    a.put(m, colors, light)
    if shine:
        a.put(a.box(x0+5, y0+2.5, x0+(x1-x0)*0.45, y0+5), colors, 0.99)
        a.put(a.box(x1-9, y1-5, x1-5, y1-3), colors, 0.8)


def hp_socket():
    """One hit point's worth of the band. Pieces join side by side."""
    a = Art(42, 34)
    a.ink(a.box(-9, 3, 99, 31))
    v = np.abs(a.y-17)
    a.put(a.box(-9, 4, 99, 30), GOLD, np.where(v > 11, 0.86-(a.y-17)/40, 0.45-(a.y-17)/60))
    a.ink((v > 10) & (v < 11))
    for x in (0, 42):       # a gold bead between two stones
        a.ink(a.disc(x, 17, 4.5))
        a.put(a.disc(x, 17, 3.5), GOLD, a.ball(x, 17, 3.5))
    for x in range(3, 42, 6):   # beaded edge
        for y in (5.5, 28.5):
            a.ink(a.box(x+2, y-1, x+3, y+1), (120, 66, 24))
    a.ink(a.box(4, 7, 38, 27, 5))
    cushion(a, 5, 8, 37, 26, ramp('12060e', '1a0a14', '24101b', '301622', '3c1d2a', '4a2734'), 0)
    return a


def hp_stone(colors):
    a = Art(42, 34)
    cushion(a, 5, 8, 37, 26, colors)
    return a


def hp_shield():
    """Rain-blue light around a stone while a shield is up."""
    a = Art(42, 34)
    m = a.box(-9, 1, 99, 33) & ~a.box(-9, 5, 99, 29)
    a.put(m, WATER, np.where((a.x+a.y*2) % 14 < 5, 0.95, 0.65))
    a.im[m, 3] = 235
    return a


def flower(a, cx, cy, r, colors, petals=8, middle=RUBY):
    for i in range(petals):
        shape = a.poly(petal(cx, cy, i*360/petals, r*0.15, r, r*0.36))
        a.ink(ni.binary_dilation(shape) & a.disc(cx, cy, r+1.5))
    for i in range(petals):
        shape = a.poly(petal(cx, cy, i*360/petals, r*0.15, r, r*0.31))
        a.put(shape, colors, 0.72-(a.x-cx+a.y-cy)/r*0.2)
    a.ink(a.disc(cx, cy, r*0.42))
    a.put(a.disc(cx, cy, r*0.42-1), middle, a.ball(cx, cy, r*0.42)+0.1)


def hp_left():
    """The clasp the band starts from: a flower of gold."""
    a = Art(34, 34)
    a.ink(a.box(17, 3, 99, 31))
    a.put(a.box(17, 4, 99, 30), GOLD, 0.6)
    flower(a, 17, 17, 15.5, PINK, 8, GOLD)
    return a


def hp_right():
    """And the point it ends in."""
    a = Art(34, 34)
    a.ink(a.poly([(0, 3), (12, 3), (33, 17), (12, 31), (0, 31)]))
    shape = a.poly([(0, 4), (11, 4), (31, 17), (11, 30), (0, 30)])
    a.put(shape, GOLD, 0.75-(a.y-17)/34)
    a.ink(a.diamond(13, 17, 10, 8.5))
    a.put(a.diamond(13, 17, 8.5, 7), LEAF, 0.6-(a.x-13+a.y-17)/26)
    a.ink(a.disc(0, 17, 4.5))
    a.put(a.disc(0, 17, 3.5), GOLD, a.ball(0, 17, 3.5))
    return a


def boss_mid():
    a = Art(16, 34)
    a.ink(a.box(-9, 5, 99, 29))
    v = np.abs(a.y-17)
    a.put(a.box(-9, 6, 99, 28), BRASS, np.where(v > 9.5, 0.9-(a.y-17)/40, 0.45))
    a.ink(a.box(-9, 9, 99, 25))
    a.put(a.box(-9, 10, 99, 24), ramp('150a10', '1d0e16', '26131c'), 0.5-(a.y-17)/20)
    return a


def boss_fill(colors):
    a = Art(16, 34)
    a.put(a.box(-9, 10, 99, 24), colors, 0.55-(a.y-17)/16)
    a.put(a.box(-9, 11, 99, 13), colors, 0.99)
    return a


def boss_mark():
    """Where the boss changes its way of fighting."""
    a = Art(16, 34)
    a.ink(a.box(6, 9, 10, 25))
    a.put(a.box(7, 6, 9, 28), GOLD, 0.7)
    a.ink(a.diamond(8, 6, 7))
    a.put(a.diamond(8, 6, 5.5), GOLD, 0.8-(a.y-6)/14)
    return a


def boss_end():
    """The left end: a temple finial lying on its side, around an ember stone."""
    a = Art(56, 46)
    cy = 23
    a.ink(a.box(40, cy-12, 99, cy+12))
    a.put(a.box(40, cy-11, 99, cy+11), BRASS, 0.7-(a.y-cy)/40)
    # Rings and the point, from the outside in
    for x0, x1, r0, r1 in ((1, 11, 0.5, 4), (11, 14, 7, 7), (14, 20, 4, 9)):
        a.ink(a.poly([(x0-1, cy-r0-1), (x1+1, cy-r1-1), (x1+1, cy+r1+1), (x0-1, cy+r0+1)]))
        a.put(a.poly([(x0, cy-r0), (x1, cy-r1), (x1, cy+r1), (x0, cy+r0)]), BRASS, 0.7-(a.y-cy)/20)
    flower(a, 32, cy, 20, EMBER, 10, EMBER)
    a.ink(a.disc(32, cy, 10.5))
    a.put(a.disc(32, cy, 9.5), BRASS, 0.8-(a.y-cy)/22)
    a.ink(a.disc(32, cy, 7.5))
    a.put(a.disc(32, cy, 6.5), EMBER, a.ball(32, cy, 6.5)+0.12)
    return a


def divider():
    """A lotus between two tapering stems, for under a title."""
    a = Art(320, 44)
    cx, cy = 160, 30
    for s in (-1, 1):
        a.ink(a.poly([(cx, cy-2.6), (cx+s*150, cy), (cx, cy+2.6)]))
        a.put(a.poly([(cx, cy-1.6), (cx+s*146, cy), (cx, cy+1.6)]), GOLD, 0.75-(a.y-cy)/8)
        for i, r in enumerate((4.5, 3.5, 3)):
            x = cx+s*(46+i*26)
            a.ink(a.diamond(x, cy, r+3))
            a.put(a.diamond(x, cy, r+1.5), GOLD, 0.8-(a.y-cy)/12)
            a.put(a.diamond(x, cy, r-1), RUBY, 0.7)
    for turn, length, wide in ((-78, 30, 6), (78, 30, 6), (-52, 30, 7), (52, 30, 7), (-26, 29, 7), (26, 29, 7), (0, 28, 7)):
        shape = petal(cx, cy+4, turn, 2, length, wide)
        a.ink(ni.binary_dilation(a.poly(shape)))
        out = np.hypot(a.x-cx, a.y-cy-4)/length
        a.put(a.poly(shape), PINK, 0.95-out*0.55)
    a.ink(a.disc(cx, cy+4, 11, 6))
    a.put(a.disc(cx, cy+4, 10, 5), GOLD, a.ball(cx, cy+4, 10, 5))
    return a


def panel():
    a = frame(64, RUBY, 6, alpha=225)
    return a


def plaque():
    a = Art(48, 34)
    a.ink(a.box(0, 2, 48, 32, 8))
    a.put(a.box(1, 3, 47, 31, 8), GOLD, 0.75-(a.y-17)/50)
    a.ink(a.box(3, 5, 45, 29, 8))
    inside = a.box(4, 6, 44, 28, 8)
    a.put(inside, NAVY, 0.2)
    a.im[inside, 3] = 230
    return a


def button(kind):
    fills = {'Ready': (GOLD, ramp('16234f', '1d2f68', '28408a'), 0.6), 'Hover': (GOLD, ramp('28408a', '3557ad', '4a72d0'), 0.9),
             'Off': (ramp('2a2430', '3a3340', '4c4452', '5e5563'), ramp('0f1226', '141830', '1a1f3a'), 0.6)}
    rim, fill, light = fills[kind]
    a = Art(40)
    a.ink(a.box(0, 0, 40, 40, 4))
    a.put(a.box(1, 1, 39, 39, 4), rim, light-(a.y-20)/60)
    a.ink(a.box(3, 3, 37, 37, 4))
    a.put(a.box(4, 4, 36, 36, 4), fill, 0.6-(a.y-20)/40)
    return a


SCREEN = {
    'Portrait': portrait, 'HpSocket': hp_socket, 'HpStone': lambda: hp_stone(RUBY), 'HpLost': lambda: hp_stone(ramp('ffd9a0', 'ffe9c4', 'fff6e0', 'ffffff')),
    'HpShield': hp_shield, 'HpLeft': hp_left, 'HpRight': hp_right,
    'BossMid': boss_mid, 'BossFill': lambda: boss_fill(EMBER), 'BossLost': lambda: boss_fill(ramp('ffd9a0', 'fff0d0', 'ffffff')), 'BossRest': lambda: boss_fill(ramp('4c4452', '6b6272', '8d8494', 'b5aebb')),
    'BossMark': boss_mark, 'BossEnd': boss_end,
    'Divider': divider, 'Panel': panel, 'Plaque': plaque,
    'ButtonReady': lambda: button('Ready'), 'ButtonHover': lambda: button('Hover'), 'ButtonOff': lambda: button('Off'),
}


# ---------- pickups ----------
SIZE, MID = 80, 40


def sparkle(a, x, y, r):
    if r > 0.4:
        for m in (a.line([(x-r, y), (x+r, y)], 1), a.line([(x, y-r), (x, y+r)], 1), a.disc(x, y, max(r*0.35, 0.8))):
            a.im[m] = (255, 255, 255, 255)


def bob(i):
    return round(2.5*math.sin(i*TAU/FRAMES))


def raindrop(i):
    """A drop of the monsoon worn as a pendant: water in a gold cap."""
    a = Art(SIZE)
    y = MID+6+bob(i)
    ry, tip = 17, y-27
    curve = []
    for k in range(25):
        t = k/24*math.pi
        w = 21.5*math.sin(t)*math.sin(t/2)**1.3
        curve.append((w, tip+(y+ry-tip)*(1-math.cos(t))/2))
    body = a.poly([(MID+w, v) for w, v in curve]+[(MID-w, v) for w, v in curve[::-1]])
    light = 0.62-0.02*(a.x-MID)-0.008*(a.y-y)
    light = np.where(a.disc(MID+1, y+2, 12, 11), light-0.16, light)
    light = np.where(a.disc(MID+2, y+7, 9, 6), light+0.22, light)     # light gathers low in the drop
    wave = y+2+1.6*np.sin(a.x/3.2+i*TAU/FRAMES)
    light = np.where(np.abs(a.y-wave) < 0.8, light+0.2, light)
    a.put(body, WATER, light)
    a.put(a.disc(MID-7, y-1, 2.6, 5.5) & body, WATER, 0.99)
    a.put(a.disc(MID-9, y+7.5, 1.5, 1.8) & body, WATER, 0.99)
    # Gold cap, in petals, and the ring it hangs by
    cap = a.poly([(MID-2, tip+2), (MID+2, tip+2), (MID+6, tip+11), (MID+3, tip+9), (MID, tip+14), (MID-3, tip+9), (MID-6, tip+11)])
    a.ink(ni.binary_dilation(cap))
    a.put(cap, GOLD, 0.75-(a.x-MID)/18)
    ring = a.disc(MID, tip-1, 4) & ~a.disc(MID, tip-1, 1.8)
    a.ink(ni.binary_dilation(ring) & ~a.disc(MID, tip-1, 1.5))
    a.put(ring, GOLD, 0.7-(a.x-MID+a.y-tip)/14)
    a.outline()
    a.glow((90, 200, 255), 11, 0.55+0.2*math.sin(i*TAU/FRAMES))
    sparkle(a, MID+9, y-12, 4.5*max(0, math.sin(i*TAU/FRAMES))**2)
    sparkle(a, MID-10, y+10, 3.5*max(0, -math.sin(i*TAU/FRAMES))**2)
    return a


def coconut(i):
    """A tender coconut, cut open to drink, with a hibiscus."""
    a = Art(SIZE)
    y = MID+8+bob(i)
    husk = a.disc(MID, y, 21, 19) | a.poly([(MID-14, y+12), (MID+14, y+12), (MID+8, y+21), (MID-8, y+21)])
    husk &= a.y > y-15
    light = a.ball(MID, y, 23, 22)*0.95+0.06
    rib = np.sin((a.x-MID)/np.sqrt(np.clip(1-((a.y-y)/24)**2, 0.08, 1))/2.7)
    a.put(husk, LEAF, light+0.07*rib)
    # Shaved white where the knife went, and the water inside
    a.ink(a.disc(MID, y-14, 17.5, 7.5))
    a.put(a.disc(MID, y-14, 16.5, 6.5), CREAM, 0.72-(a.x-MID)/60)
    a.put(a.disc(MID, y-14, 11, 4), ramp('8a7a5c', 'b8a884'), 0.3)
    a.put(a.disc(MID, y-13.4, 9.6, 3), WATER, 0.62+0.25*np.sin(a.x/2.5+i*TAU/FRAMES))
    straw = [(MID+2, y-13), (MID+8, y-31), (MID+15, y-33)]
    a.ink(a.line(straw, 6))
    a.put(a.line(straw, 4), CREAM, 0.75)
    a.put(a.line(straw, 4) & ((a.x+a.y*1.0).astype(int) % 6 < 3), RUBY, 0.65)
    # Hibiscus
    fx, fy = MID-14, y-13
    for k in range(5):
        shape = a.poly(petal(fx, fy, k*72+10, 0, 12, 5.4))
        a.ink(ni.binary_dilation(shape))
    for k in range(5):
        shape = a.poly(petal(fx, fy, k*72+10, 0, 12, 5))
        a.put(shape, RUBY, 0.42+np.hypot(a.x-fx, a.y-fy)/26)
    stem = a.line([(fx, fy), (fx-5, fy-7)], 1.6)
    a.put(stem, GOLD, 0.9)
    a.put(a.disc(fx-5.5, fy-8, 2), GOLD, 0.85)
    a.outline()
    a.glow((255, 130, 120), 12, 0.6+0.25*math.sin(i*TAU/FRAMES))
    sparkle(a, MID+15, y-4, 4*max(0, math.sin(i*TAU/FRAMES))**2)
    return a


def arrows(a, cy):
    for k, dy in enumerate((-9, 0, 9)):
        x = MID+(3 if k == 1 else -1)
        yield a.line([(x-13, cy+dy), (x+8, cy+dy)], 2) | a.poly([(x+6, cy+dy-5), (x+15, cy+dy), (x+6, cy+dy+5)]) | a.poly([(x-15, cy+dy-3.5), (x-9, cy+dy), (x-15, cy+dy+3.5)])


def feathers(a, cy):
    """Three peacock feathers in a fan."""
    for turn in (-42, 42, 0):
        r = math.radians(turn)
        out = (math.sin(r), -math.cos(r))
        tip = (MID+out[0]*17, cy+11+out[1]*17)
        yield a.line([(MID, cy+13), tip], 2) | a.disc(tip[0], tip[1], 6.5)


def flame(a, cy):
    yield a.poly([(MID, cy-17), (MID+4, cy-9), (MID+9, cy-6), (MID+8, cy-1), (MID+12, cy+4), (MID+9, cy+12), (MID, cy+15), (MID-9, cy+12), (MID-12, cy+4), (MID-7, cy-1), (MID-6, cy-8), (MID-2, cy-10)])


def shield(a, cy):
    yield a.poly([(MID, cy-15), (MID+13, cy-11), (MID+13, cy+1), (MID+8, cy+10), (MID, cy+16), (MID-8, cy+10), (MID-13, cy+1), (MID-13, cy-11)])


def anklet(a, cy):
    """A dancer's ankle bells, and the wind of her steps."""
    yield (a.disc(MID+4, cy-3, 13, 11) & ~a.disc(MID+4, cy-5, 9.5, 8)) | a.line([(MID-17, cy-8), (MID-11, cy-8)], 2) | a.line([(MID-19, cy-2), (MID-12, cy-2)], 2) | a.line([(MID-17, cy+4), (MID-11, cy+4)], 2)
    for k in range(5):
        t = math.radians(-66+33*k)
        yield a.disc(MID+4+13*math.sin(t), cy-2+12*math.cos(t), 3.6)


BADGES = {
    'RapidFire': (arrows, ramp('4a1606', '7c2a0a', 'b54710', 'd96a1c')),
    'SpreadShot': (feathers, ramp('24104a', '3c1c74', '5a2d9f', '7a48c4')),
    'DamageUp': (flame, ramp('4a0830', '7a0f48', 'a81c62', 'cf3a80')),
    'Shield': (shield, ramp('0c2358', '14398a', '1f57b8', '3b7fdc')),
    'SpeedUp': (anklet, ramp('0a3a2a', '0f5a3c', '188052', '34a86c')),
}


def badge(name, i, still=False):
    """A temple coin: beaded gold around coloured enamel."""
    a = Art(SIZE)
    symbol, enamel = BADGES[name]
    cy = MID if still else MID+bob(i)
    a.ink(a.disc(MID, cy, 29))
    a.put(a.disc(MID, cy, 28), GOLD, 0.72-(a.x-MID+a.y-cy)/95)
    for k in range(24):
        t = k*TAU/24
        x, y = MID+25*math.cos(t), cy+25*math.sin(t)
        a.put(a.disc(x, y, 2.4), GOLD, a.ball(x, y, 2.4)+0.15)
        a.ink(a.disc(MID+25*math.cos(t+TAU/48), cy+25*math.sin(t+TAU/48), 1), (100, 52, 20))
    a.ink(a.disc(MID, cy, 22.5))
    d = np.hypot(a.x-MID, a.y-cy)
    a.put(a.disc(MID, cy, 21.5), enamel, 0.78-d/36-(a.y-cy)/80)
    for part in symbol(a, cy):
        a.ink(ni.binary_dilation(part) & a.disc(MID, cy, 22.5))
        a.put(part, GOLD, 0.92-(a.y-cy)/60)
    if name == 'SpreadShot':
        for turn in (-42, 42, 0):
            r = math.radians(turn)
            x, y = MID+math.sin(r)*17, cy+11-math.cos(r)*17
            a.put(a.disc(x, y, 5), LEAF, 0.6)
            a.put(a.disc(x, y+0.5, 3.4), WATER, 0.6)
            a.put(a.disc(x, y+1, 1.8), NAVY, 0.3)
    if name == 'DamageUp':
        a.put(a.poly([(MID, cy-7), (MID+5, cy+3), (MID+5, cy+9), (MID, cy+12), (MID-5, cy+9), (MID-5, cy+3)]), RUBY, 0.75)
        a.put(a.poly([(MID, cy), (MID+2.5, cy+6), (MID, cy+10), (MID-2.5, cy+6)]), CREAM, 0.8)
    if name == 'Shield':
        a.put(a.poly([(MID, cy-11), (MID+9, cy-8), (MID+9, cy), (MID+5, cy+7), (MID, cy+11), (MID-5, cy+7), (MID-9, cy), (MID-9, cy-8)]), WATER, 0.65-(a.x-MID)/40)
        a.put(a.disc(MID, cy-1, 4), GOLD, a.ball(MID, cy-1, 4)+0.1)
    if not still:
        # Light sweeps across it once in each round
        sweep = -40+i*(80/FRAMES)*1.4
        band = np.abs((a.x-MID)+(a.y-cy)*0.6-sweep) < 3
        m = band & a.disc(MID, cy, 28)
        a.im[m, :3] = (a.im[m, :3]*0.5+127).astype(np.uint8)
        a.glow(tuple(int(v) for v in enamel[-1]), 10, 0.7+0.2*math.sin(i*TAU/FRAMES))
    return a


def collect(i):
    """The flash a pickup leaves behind."""
    a = Art(SIZE)
    t = i/(COLLECT_FRAMES-1)
    r = 8+26*t**0.6
    wide = 5*(1-t)+0.8
    d = np.hypot(a.x-MID, a.y-MID)
    a.put(np.abs(d-r) < wide/2, GOLD, 0.99-0.3*t)
    for k in range(8):
        turn = k*TAU/8+0.2
        reach = r+3 if k % 2 else r*0.6
        sparkle(a, MID+reach*math.cos(turn), MID+reach*math.sin(turn), 5*(1-t))
    return a


COLLECT_FRAMES = 7
PICKUPS = {'Raindrop': raindrop, 'Heal': coconut, **{n: (lambda i, n=n: badge(n, i)) for n in BADGES}}


# ---------- sheets ----------
def pack(name, cells):
    """Puts the pictures on one sheet in rows, and describes it for Unreal's sprite sheet importer."""
    gap, wide = 4, 1024
    x = y = gap
    tall = 0
    places = {}
    for n, im in sorted(cells.items(), key=lambda c: (-c[1].height, c[0])):
        if x+im.width+gap > wide:
            x, y, tall = gap, y+tall+gap, 0
        places[n] = (x, y)
        x += im.width+gap
        tall = max(tall, im.height)
    high = y+tall+gap
    high += -high % 4
    sheet = Image.new('RGBA', (wide, high))
    frames = {}
    for n in cells:
        im, (x, y) = cells[n], places[n]
        sheet.paste(im, (x, y))
        size = {'w': im.width, 'h': im.height}
        frames[n] = {'frame': {'x': x, 'y': y, **size}, 'rotated': False, 'trimmed': False,
                     'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': {'x': 0.5, 'y': 0.5}}
    sheet.save(os.path.join(OUT, name+'_Sheet.png'))
    meta = {'app': 'build_ui.py', 'image': name+'_Sheet.png', 'format': 'RGBA8888', 'size': {'w': wide, 'h': high}, 'scale': '1', 'target': 'paper2d'}
    with open(os.path.join(OUT, name+'_Sheet.paper2dsprites'), 'w') as f:
        json.dump({'frames': frames, 'meta': meta}, f, indent=1)


def main():
    screen = {'UI_'+n: draw().picture(ZOOM) for n, draw in SCREEN.items()}
    screen['UI_BossEndRight'] = screen['UI_BossEnd'].transpose(Image.FLIP_LEFT_RIGHT)
    pickups = {'Pickup_%s_%02d' % (n, i): draw(i).picture() for n, draw in PICKUPS.items() for i in range(FRAMES)}
    pickups.update({'Pickup_Collect_%02d' % i: collect(i).picture() for i in range(COLLECT_FRAMES)})
    icons = {'Pickup_Icon_'+n: badge(n, 0, True).picture() for n in BADGES}
    pack('UI', screen)
    pack('Pickup', {**pickups, **icons})
    with open(os.path.join(OUT, 'UI_Animations.json'), 'w') as f:
        json.dump({**{n: {'frames': FRAMES, 'fps': 12} for n in PICKUPS}, 'Collect': {'frames': COLLECT_FRAMES, 'fps': 20}}, f, indent=1)

    if len(sys.argv) > 1:
        view = Image.new('RGBA', (1300, 1040), (96, 88, 74, 255))
        x = y = 10
        for n, im in screen.items():
            if x+im.width > 1290:
                x, y = 10, y+190
            view.alpha_composite(im, (x, y)); x += im.width+12
        for k, n in enumerate(PICKUPS):
            for j, i in enumerate((0, 3)):
                im = pickups['Pickup_%s_%02d' % (n, i)].resize((180, 180), 0)
                view.alpha_composite(im, (10+k*183, 660+j*185))
        view.save(os.path.join(sys.argv[1], 'preview.png'))


main()
