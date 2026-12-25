"""Draws the cultist in South Indian dress: silk veshti, shoulder cloth, topknot, eclipse mask, brass lamp staff.

Uses parts of concept_sheet.png and writes two layers that build_enemies.py animates: cultist_body.png, and
cultist_staff.png with the staff and the arm that holds it. Run: python3 draw_cultist.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
sheet = Image.open(os.path.join(HERE, 'concept_sheet.png')).convert('RGB')
A = np.asarray(sheet).astype(np.float32); BG = np.median(A[:40].reshape(-1, 3), 0)
part = lambda x, y, w, h: A[y:y + h, x:x + w].copy()
W, H = 720, 1490                                        # canvas: the old cultist's place, 640 px right and 40 px down of the crop below
INK = (22, 13, 22)
canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))
P = lambda *p: [(x - 640, y) for x, y in p]             # points are given in the crop that starts at (1360, 40)

def ramp(l, cols):
    c = np.array(cols, float); t = np.clip(l, 0, 1) * (len(c) - 1); i = np.minimum(t.astype(int), len(c) - 2)
    return c[i] * (1 - (t - i))[..., None] + c[i + 1] * (t - i)[..., None]
SKIN = [(34, 16, 20), (92, 50, 36), (150, 90, 54), (196, 130, 80), (234, 178, 120)]
SILK = [(24, 12, 40), (58, 28, 92), (92, 46, 138), (132, 76, 180), (176, 122, 214)]
GOLD = [(70, 34, 14), (146, 84, 20), (214, 146, 36), (248, 200, 80), (255, 238, 170)]
HAIR = [(18, 12, 12), (42, 30, 28), (78, 58, 50), (140, 112, 92)]

def shape(poly, cols, light=(-.55, -.8), folds=None, depth=26, line=9, base=.5, smooth=True):
    """A filled shape, shaded as if it bulged, with an ink line round it."""
    m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(curve(poly) if smooth else poly, fill=255)
    return blob(np.asarray(m) > 0, cols, light, folds, depth, line, base)
def blob(m, cols, light=(-.55, -.8), folds=None, depth=26, line=9, base=.5):
    if line:
        full = nd.distance_transform_edt(~m) < line; canvas.alpha_composite(flat(full, INK))
    h = np.sqrt(np.clip(nd.distance_transform_edt(m) / depth, 0, 1)); h = nd.gaussian_filter(h, 5)
    gy, gx = np.gradient(h); l = base + 9 * (gx * -light[0] * -1 + gy * -light[1] * -1) * -1
    if folds is not None: l = l + folds
    o = np.dstack([ramp(l, cols), m * 255.]).astype(np.uint8); canvas.alpha_composite(Image.fromarray(o, 'RGBA'))
def flat(m, c): return Image.fromarray(np.dstack([np.full(m.shape, v) for v in c] + [m * 255]).astype(np.uint8), 'RGBA')
def curve(p, n=10):
    p = np.array(p, float); q = []
    for i in range(len(p)):
        a, b, c, d = p[i - 1], p[i], p[(i + 1) % len(p)], p[(i + 2) % len(p)]
        for t in np.linspace(0, 1, n, endpoint=False):
            q.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)))
    return q
def limb(pts, cols, **k):
    """A limb from circles (x, y, radius) joined up."""
    im = Image.new('L', (W, H), 0); d = ImageDraw.Draw(im)
    for (x0, y0, r0), (x1, y1, r1) in zip(pts, pts[1:]):
        for t in np.linspace(0, 1, int(np.hypot(x1 - x0, y1 - y0)) + 2):
            x, y, r = x0 + (x1 - x0) * t - 640, y0 + (y1 - y0) * t, r0 + (r1 - r0) * t
            d.ellipse((x - r, y - r, x + r, y + r), fill=255)
    blob(np.asarray(im) > 0, cols, **k)
def ell(x, y, rx, ry, cols, **k):
    yy, xx = np.mgrid[:H, :W]; blob(((xx - x + 640) / rx) ** 2 + ((yy - y) / ry) ** 2 < 1, cols, **k)
def paste(rgb, a, box, size=None):
    im = Image.fromarray(np.dstack([rgb, a * 255]).clip(0, 255).astype(np.uint8), 'RGBA')
    if size: im = im.resize(size, Image.LANCZOS)
    canvas.alpha_composite(im, (round(box[0] - 640), round(box[1])))
def inked(rgb, m, w=7):
    """The same piece with its outer edge in ink."""
    rgb = rgb.copy(); rgb[nd.distance_transform_edt(np.pad(m, 1))[1:-1, 1:-1] < w] = INK; return rgb
def paper(c): return nd.binary_opening(np.abs(c - BG).max(2) > 34)
def poly_mask(shape_, p):
    m = Image.new('L', (shape_[1], shape_[0]), 0); ImageDraw.Draw(m).polygon(p, fill=255); return np.asarray(m) > 0
def silk_folds(k, slant=0., amp=.16):
    yy, xx = np.mgrid[:H, :W]; return amp * np.sin((xx + yy * slant) / k) + amp * .5 * np.sin((xx + yy * slant) / k * 2.3 + 1)

# shoulder cloth falling behind the back
shape(P((1010, 392), (1070, 400), (1112, 520), (1128, 720), (1140, 900), (1060, 915), (1040, 700), (1000, 520)), SILK, folds=silk_folds(11, .1), base=.36)
shape(P((1058, 872), (1138, 858), (1141, 902), (1060, 917)), GOLD, line=0, smooth=False)

# feet, from the guard, in skin colour with gold anklets
g = part(680, 20, 620, 1440)
m = poly_mask(g.shape, [(280, 1225), (520, 1225), (520, 1420), (280, 1420)]) & paper(g); ys, xs = np.where(m)
y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1
f = g[y0:y1, x0:x1]; m = m[y0:y1, x0:x1]; gold = f[..., 0] - f[..., 2] > 95; l = nd.median_filter(f.mean(2), 5) / 165
for at, dim in (((808, 1240), .14), ((900, 1256), 0)):  # far foot, near foot
    paste(inked(np.where(gold[..., None], f * (1.15 - dim * 2), ramp(l - dim, SKIN)), m), m, at, (round((x1 - x0) * .74), round((y1 - y0) * .74)))

# a fold of silk behind the veshti, filling the gap up to the staff
shape(P((1020, 860), (1064, 960), (1098, 1080), (1140, 1190), (1158, 1262), (1000, 1262), (1000, 900)), SILK, folds=silk_folds(12, -.3), base=.3, smooth=False)
# the veshti, from the old robe's skirt: staff painted out, narrower and shorter
c = part(1360, 40, 1360, 1420); src = c.copy()
for y in range(680, 1420):
    x = int(1168 - (y - 555) * 63 / 835); t = np.linspace(0, 1, 72)[:, None]
    c[y, x - 36:x + 36] = BG if y < 1225 else src[y, x - 38] * (1 - t) + src[y, x + 38] * t
m = paper(c) & poly_mask(c.shape, [(822, 690), (1022, 690), (1075, 850), (1110, 1100), (1262, 1400), (670, 1400), (735, 1050), (792, 760)])
rgb = c.copy(); purple = rgb[..., 2] > rgb[..., 1] * 1.25
l = rgb.mean(2) / 100; rgb = np.where((purple & (rgb[..., 0] < 130))[..., None], ramp(l + .05, SILK), rgb * 1.12)
out = np.zeros((610, 720, 4), np.float32)
for i in range(610):
    y = 690 + i * 700 / 610; k = .98 - .24 * (i / 610) ** 1.3
    xx = 940 + (np.arange(720) + 640 - 935) / k; j = np.clip(np.round(xx).astype(int), 0, 1359); yy = min(int(y), 1419)
    out[i, :, :3] = rgb[yy, j]; out[i, :, 3] = m[yy, j]
m = nd.binary_erosion(nd.binary_opening(out[..., 3] > 0, iterations=6), iterations=3); paste(inked(out[..., :3], m), m, (640, 680))

# far arm, hanging, with an open hand
limb([(838, 442, 34), (816, 530, 29), (800, 606, 25)], SKIN, depth=26, base=.4)
limb([(800, 606, 25), (778, 690, 22), (758, 752, 17)], SKIN, depth=22, base=.42)
for x, y in ((772, 846), (756, 856), (740, 848), (728, 826)): limb([(754, 790, 14), ((x + 750) / 2 - 2, 818, 9), (x, y, 6)], SKIN, depth=10, line=5, base=.42)
limb([(757, 765, 18), (752, 796, 21)], SKIN, depth=16, line=0, base=.45)
# bare chest, from the spirit, in skin colour
s = part(1360, 40, 700, 900); m = paper(s)
keep = poly_mask(s.shape, [(150, 372), (262, 372), (345, 395), (352, 440), (322, 520), (292, 590), (318, 665), (138, 665), (142, 590), (134, 545), (106, 500), (118, 440), (136, 400)])
m = nd.binary_fill_holes(nd.binary_closing(m, iterations=6)) & keep; l = nd.median_filter(s.mean(2), 5) / 172 - .06
warm = (s[..., 0] > s[..., 2] + 25); l = np.where(warm & (np.arange(900)[:, None] > 560), .5, l)
sk = ramp(l, SKIN); neck = warm & (np.arange(900)[:, None] < 560); sk[neck] = np.clip(s[neck] * 1.1, 0, 255)
m = nd.binary_erosion(m, iterations=4); paste(inked(sk, m), m, (920 - 217 * 1.15, 665 - 640 * 1.15), (round(700 * 1.15), round(900 * 1.15)))
for y in (0, 17): limb([(743 - y * .3, 722 + y, 8), (787 - y * .3, 734 + y, 8)], GOLD, depth=8, line=5)            # far bangles
for y in (0, 19): limb([(789 - y * .2, 516 + y, 8), (842 - y * .2, 528 + y, 8)], GOLD, depth=8, line=5)           # far armlets

# waist sash and belt
shape(P((812, 640), (1024, 640), (1030, 692), (806, 692)), GOLD, smooth=False, depth=20)
for x in range(832, 1016, 26): ell(x, 667, 8, 8, [(90, 14, 40), (190, 36, 70), (250, 130, 140)], line=3, depth=8)
ell(862, 672, 34, 40, GOLD, depth=16); ell(862, 672, 16, 20, HAIR, line=3)

# shoulder cloth, front fall
shape(P((960, 372), (1062, 384), (1078, 430), (1010, 480), (960, 560), (925, 650), (858, 650), (880, 540), (930, 450)), SILK, folds=silk_folds(10, .55), depth=30, base=.5)
for a, b in (((948, 380), 0), ((1062, 408), 1)):
    pts = P(*(((956, 380), (924, 452), (876, 540), (855, 650)) if b == 0 else ((1072, 428), (1010, 476), (958, 560), (926, 650))))
    ImageDraw.Draw(canvas).line(curve(pts)[:30], fill=(92, 50, 16), width=20, joint='curve'); ImageDraw.Draw(canvas).line(curve(pts)[:30], fill=(236, 176, 58), width=12, joint='curve')

# neck, hair, topknot, mask, earring
limb([(925, 340, 40), (930, 392, 46)], SKIN, base=.32)
shape(P((905, 195), (985, 205), (1022, 270), (1020, 350), (1046, 430), (1036, 500), (992, 470), (962, 400), (930, 340), (890, 230)), HAIR, folds=silk_folds(8, -.2, .2), base=.4)
shape(P((912, 200), (902, 160), (926, 118), (968, 84), (1000, 104), (1006, 150), (988, 200)), HAIR, folds=silk_folds(9, .8, .2), base=.5); limb([(914, 200, 12), (986, 200, 12)], GOLD, depth=10)
D = ImageDraw.Draw(canvas); cx, cy = 893 - 640, 290
for i in range(13):                                     # rays over the brow
    a = np.radians(172 + i * 16.5); rr = 142 if i % 2 == 0 else 116
    q = lambda r, t: (cx + r * .82 * np.cos(t), cy + r * np.sin(t))
    D.polygon([q(70, a - .2), q(rr + 14, a), q(70, a + .2)], fill=INK); D.polygon([q(70, a - .12), q(rr, a), q(70, a + .12)], fill=(240, 184, 62))
ell(893, 290, 66, 82, GOLD, depth=14); ell(889, 291, 50, 66, [(8, 5, 12), (16, 10, 24), (40, 28, 56)], line=4, depth=30, base=.3)
D = ImageDraw.Draw(canvas)
for x, w in ((862, 15), (898, 19)):
    D.polygon([(x - 640 - w, 274), (x - 640 + w, 284), (x - 640 + w * .5, 299), (x - 640 - w * .6, 293)], fill=(255, 120, 30)); D.ellipse((x - 646, 281, x - 634, 293), fill=(255, 190, 90))
ell(968, 352, 15, 15, GOLD, line=5, depth=8); shape(P((950, 374), (986, 374), (994, 402), (942, 402)), GOLD, smooth=False, line=5, depth=10)
limb([(850, 398, 9), (858, 420, 10), (876, 438, 12), (900, 449, 13), (926, 452, 14), (952, 446, 13), (976, 432, 12), (994, 412, 10), (1000, 396, 9)], GOLD, depth=10, line=6)     # collar

canvas.save(os.path.join(HERE, 'cultist_body.png')); canvas = Image.new('RGBA', (W, H), (0, 0, 0, 0))

# brass lamp staff with the eclipse disc
sx = lambda y: 1168 - (y - 555) * 63 / 835
limb([(sx(330), 330, 13), (sx(1392), 1392, 13)], GOLD, depth=12, base=.42)
for y, r in ((400, 23), (426, 18), (480, 20), (660, 21), (690, 27), (720, 21), (960, 20), (985, 25), (1010, 20), (1330, 20), (1360, 26), (1384, 20)): ell(sx(y), y, r, 13, GOLD, line=5, depth=9)
d = part(1360, 40, 1360, 1420)[50:312, 1070:1320]; m = paper(d) | (d.max(2) < 60); paste(np.clip(d * 1.12, 0, 255), nd.binary_fill_holes(m), (1070, 50))
x = sx(330)
shape(P((x - 92, 318), (x + 92, 318), (x + 58, 352), (x + 20, 372), (x - 20, 372), (x - 58, 352)), GOLD, depth=20)
for dx, s_ in ((-76, 1.45), (76, 1.45)):
    f = lambda k: P((x + dx - 17 * k * s_, 312), (x + dx - 9 * k * s_, 312 - 34 * k * s_), (x + dx, 312 - 66 * k * s_), (x + dx + 11 * k * s_, 312 - 32 * k * s_), (x + dx + 17 * k * s_, 312))
    D = ImageDraw.Draw(canvas); D.polygon(curve(f(1)), fill=(122, 44, 190)); D.polygon(curve(f(.7)), fill=(206, 110, 250)); D.polygon(curve(f(.38)), fill=(248, 200, 255))

# near arm, bent, holding the staff
limb([(1048, 428, 44), (1072, 500, 38), (1092, 588, 32)], SKIN, depth=34, base=.5)
limb([(1092, 590, 32), (1130, 578, 29), (sx(556) - 16, 558, 22)], SKIN, depth=28, base=.55, line=7)
for y in (0, 22): limb([(1030, 494 + y, 10), (1106, 482 + y, 10)], GOLD, depth=8, line=5)
ell(1068, 499, 15, 17, [(90, 14, 40), (190, 36, 70), (250, 130, 140)], line=4)
for x_ in (0, 17): limb([(1110 + x_, 552, 7), (1118 + x_, 602 - x_ * .3, 7)], GOLD, depth=7, line=5)
for i in range(4): limb([(sx(540) - 26, 530 + i * 17, 11), (sx(540) + 20, 526 + i * 17, 11)], SKIN, depth=10, line=5, base=.55)
shape(P((1002, 380), (1052, 380), (1092, 412), (1096, 446), (1060, 458), (1016, 440)), SILK, folds=silk_folds(9, .4), depth=24)      # cloth over the shoulder
ImageDraw.Draw(canvas).line(curve(P((1016, 442), (1058, 460), (1098, 448)))[:20], fill=(236, 176, 58), width=12)

canvas.save(os.path.join(HERE, 'cultist_staff.png'))
