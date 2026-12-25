"""Cuts the Yaksha Gatekeeper out of the temple picture and paints out the shots that cross it.

Reads ../../Level/source/reference.png and writes yaksha_layers.png, one layer beside the other, which build_bosses.py
animates. Each part is traced by hand. Where a shot covers skin, its shading is carried on across the hole. Covered cloth
and gold is drawn again.
Needs numpy, scipy and Pillow. Run: python3 cut_yaksha.py
"""
import os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__))
BOX = (1560, 340, 2300, 1160)
ref = Image.open(os.path.join(HERE, '..', '..', 'Level', 'source', 'reference.png')).convert('RGB').crop(BOX)
A = np.asarray(ref).astype(np.float32); A = nd.gaussian_filter(A, (1.1, .6, 0)); H, W = A.shape[:2]     # softens the scanlines

PARTS = {   # back to front, in pixels of the crop
    'arm_lu': [(186, 100), (205, 101), (212, 120), (214, 135), (222, 127), (230, 125), (236, 130), (234, 148), (227, 160), (232, 180), (236, 187), (249, 200), (256, 217), (270, 222), (290, 226), (320, 232), (330, 262), (318, 285), (295, 285), (272, 278), (262, 270), (240, 255), (224, 250), (214, 235), (206, 215), (200, 200), (195, 185), (194, 174), (188, 165), (178, 155), (168, 140), (170, 128), (178, 118), (188, 112)],
    'arm_ru': [(440, 235), (460, 222), (480, 215), (500, 208), (512, 203), (538, 200), (540, 185), (548, 170), (556, 163), (553, 155), (560, 140), (555, 120), (553, 103), (519, 82), (519, 64), (530, 62), (562, 92), (575, 85), (595, 92), (608, 105), (610, 121), (646, 152), (647, 166), (636, 166), (598, 141), (598, 170), (592, 178), (590, 200), (580, 225), (560, 235), (540, 248), (534, 252), (530, 260), (505, 262), (480, 275), (440, 270)],
    'arm_lm': [(112, 285), (135, 278), (150, 284), (158, 293), (175, 290), (195, 291), (240, 288), (250, 281), (262, 276), (290, 270), (310, 290), (300, 325), (265, 330), (240, 338), (200, 338), (190, 326), (160, 326), (145, 325), (120, 324), (106, 314), (100, 300)],
    'arm_rm': [(470, 262), (508, 260), (530, 258), (560, 264), (580, 259), (600, 256), (620, 250), (628, 245), (627, 226), (640, 213), (655, 208), (670, 210), (683, 218), (685, 262), (676, 270), (650, 276), (640, 285), (615, 293), (600, 305), (580, 310), (555, 308), (540, 300), (528, 291), (500, 300), (470, 300)],
    'leg_r': [(405, 480), (520, 500), (533, 540), (533, 560), (536, 585), (549, 605), (561, 625), (563, 665), (572, 685), (576, 700), (581, 720), (591, 730), (601, 742), (601, 756), (591, 772), (579, 783), (565, 786), (552, 778), (545, 760), (541, 738), (539, 720), (527, 709), (528, 696), (520, 680), (513, 660), (500, 637), (485, 619), (465, 601), (445, 581), (430, 571), (405, 560)],
    'leg_l': [(262, 490), (365, 490), (365, 540), (346, 554), (326, 562), (334, 572), (340, 592), (342, 612), (351, 621), (357, 635), (361, 645), (369, 656), (367, 675), (356, 690), (351, 702), (343, 720), (333, 738), (318, 746), (304, 740), (297, 730), (299, 715), (312, 700), (318, 680), (315, 664), (307, 658), (307, 643), (285, 621), (257, 596), (239, 576), (234, 560), (241, 540), (245, 515)],
    'torso': [(330, 255), (420, 235), (460, 232), (480, 240), (500, 256), (510, 275), (500, 295), (485, 308), (484, 335), (480, 352), (480, 440), (440, 455), (330, 455), (326, 400), (337, 385), (330, 368), (322, 350), (312, 335), (290, 330), (277, 312), (276, 298), (284, 280), (300, 262)],
    'arm_rl': [(484, 312), (498, 290), (520, 277), (532, 285), (551, 305), (571, 320), (580, 341), (591, 345), (598, 360), (602, 380), (612, 385), (615, 398), (626, 417), (641, 421), (651, 445), (653, 461), (646, 466), (628, 463), (618, 450), (611, 461), (598, 464), (591, 458), (601, 442), (600, 432), (585, 429), (572, 434), (579, 445), (566, 451), (561, 459), (552, 456), (555, 435), (561, 418), (570, 402), (560, 388), (552, 370), (536, 360), (527, 350), (524, 341), (505, 336), (489, 334), (482, 325)],
    'arm_ll': [(265, 312), (285, 312), (312, 335), (324, 352), (300, 372), (276, 392), (258, 404), (246, 413), (222, 413), (215, 419), (192, 429), (186, 440), (180, 448), (204, 474), (205, 483), (194, 479), (172, 453), (160, 456), (143, 450), (133, 446), (118, 462), (106, 463), (108, 455), (126, 434), (136, 424), (128, 420), (128, 408), (136, 411), (145, 398), (165, 393), (180, 396), (184, 387), (195, 379), (208, 377), (225, 356), (244, 345), (260, 328)],
    'skirt': [(330, 395), (337, 405), (355, 425), (380, 412), (400, 422), (440, 412), (468, 395), (480, 388), (485, 418), (498, 430), (509, 455), (517, 482), (532, 515), (538, 530), (538, 560), (529, 546), (500, 538), (470, 531), (440, 511), (424, 500), (420, 470), (350, 460), (346, 500), (262, 500), (254, 512), (246, 521), (246, 504), (258, 489), (275, 471), (300, 447), (322, 428), (326, 400)],
    'panel': [(328, 402), (350, 422), (366, 418), (382, 412), (396, 420), (426, 424), (438, 440), (442, 452), (420, 468), (416, 500), (424, 540), (430, 556), (431, 609), (413, 609), (406, 622), (393, 640), (380, 634), (367, 620), (360, 609), (343, 609), (343, 556), (350, 500), (349, 462), (335, 448), (328, 430)],
    'head': [(352, 47), (360, 60), (373, 76), (375, 92), (382, 76), (386, 68), (391, 70), (393, 88), (400, 86), (405, 78), (415, 88), (426, 105), (427, 122), (433, 112), (438, 120), (444, 126), (447, 148), (452, 148), (456, 160), (460, 172), (459, 183), (465, 190), (465, 206), (460, 216), (462, 228), (455, 240), (436, 246), (430, 262), (395, 272), (372, 278), (348, 276), (330, 268), (320, 262), (303, 258), (301, 243), (295, 236), (300, 229), (300, 212), (293, 206), (297, 197), (291, 179), (293, 166), (288, 152), (291, 130), (300, 110), (306, 117), (311, 124), (316, 100), (322, 94), (331, 97), (331, 77), (343, 64)],
}
SHOTS = [   # (path, radius) of what is painted over the figure
    ([(234, 414), (250, 408), (268, 394)], 9),     ([(285, 385), (290, 365), (318, 343)], 19), ([(303, 385), (306, 425), (314, 452), (334, 495), (345, 512), (357, 540), (372, 560), (391, 580), (408, 592)], 17),
    ([(412, 585), (436, 618), (470, 628), (487, 652), (512, 645), (540, 672), (558, 672)], 20), ([(402, 386), (416, 402), (440, 428), (456, 440), (482, 460), (510, 470)], 17),
    ([(409, 306), (398, 332), (412, 346), (432, 360), (468, 372), (486, 374)], 14), ([(520, 374), (560, 376), (612, 374)], 17), ([(344, 322), (350, 336)], 8), ([(316, 336), (325, 333)], 7),
    ([(98, 285), (118, 280)], 7), ([(135, 318), (142, 340)], 5), ([(192, 322), (208, 318)], 5), ([(485, 208), (512, 196), (532, 170), (546, 140), (549, 118)], 13), ([(570, 78), (576, 82)], 9),
    ([(622, 222), (644, 215)], 8), ([(684, 232), (690, 256)], 5), ([(462, 160), (456, 180)], 6), ([(180, 158), (186, 172)], 8)]

def mask(poly): im = Image.new('L', (W, H)); ImageDraw.Draw(im).polygon(poly, fill=255); return np.asarray(im) > 0
shots = Image.new('L', (W, H)); d = ImageDraw.Draw(shots)
for path, r in SHOTS:
    d.line(path, fill=255, width=2 * r)
    for x, y in path: d.ellipse((x - r, y - r, x + r, y + r), fill=255)
shots = np.asarray(shots) > 0

def smooth(rgb, hole, source):
    """Carries the colours of source on across hole, as evenly as possible."""
    ix = nd.distance_transform_edt(~source, return_distances=False, return_indices=True); c = rgb[ix[0], ix[1]]
    for sigma in (14, 8, 5, 3, 2, 2, 2, 2):
        m = (source | hole).astype(np.float32); soft = nd.gaussian_filter(c * m[..., None], (sigma, sigma, 0)) / np.maximum(nd.gaussian_filter(m, sigma), 1e-3)[..., None]
        c = np.where(source[..., None], rgb, soft)
    return np.where(hole[..., None], c, rgb)

def ramp(l, cols):
    c = np.array(cols, float); t = np.clip(l, 0, 1) * (len(c) - 1); i = np.minimum(t.astype(int), len(c) - 2)
    return c[i] * (1 - (t - i))[..., None] + c[i + 1] * (t - i)[..., None]
yy, xx = np.mgrid[:H, :W].astype(np.float32)
CLOTH = [(44, 14, 24), (98, 28, 34), (142, 44, 42), (186, 72, 54)]; GOLD = [(74, 40, 18), (148, 92, 34), (206, 150, 58), (246, 212, 112)]
def put(rgb, m, colour): rgb[m] = colour[m] if np.ndim(colour) == 3 else colour
def hem(poly_line, width):
    im = Image.new('L', (W, H)); ImageDraw.Draw(im).line(poly_line, fill=255, width=width, joint='curve'); return np.asarray(im) > 0
def dots(rgb, points, r):
    for x, y in points:
        d = np.hypot(xx - x, yy - y); put(rgb, d < r + 2, np.array((40, 24, 26))); put(rgb, d < r, ramp(.75 - d / r * .35 - (yy - y) / r * .2, GOLD))

def part(n, m, over):
    hole = m & (shots | over); r, g, b = A[..., 0], A[..., 1], A[..., 2]
    if n.startswith(('arm', 'leg')) or n == 'torso':        # the glow around the shots, which is far from the skin's grey
        gold = (r - b > 38) & (g - b > 14); glow = ((r - g > 34) & ~gold) | (b - g > 14) | (b > r + 12); glow &= nd.binary_dilation(shots, iterations=16)
        hole |= m & nd.binary_dilation(glow, iterations=2)
    if n in ('skirt', 'panel', 'head'): hole |= m & (b - g > 26) & (b > 84)
    source = m & ~hole
    if n in ('arm_ll', 'arm_rl', 'leg_r', 'torso'): source &= ~nd.binary_dilation((r - b > 60) & (g - b > 25), iterations=2) | ~nd.binary_dilation(hole, iterations=7)
    rgb = smooth(A, hole, source)
    skin = hole & (n.startswith(('arm', 'leg')) or n == 'torso')
    edge = nd.distance_transform_edt(m)                     # round off the painted skin towards its outline
    bare = A[source & ~((r - b > 45) & (g - b > 14))]; light = bare.mean(1); steps = np.linspace(20, 158, 8)      # the skin's own colours, dark to light
    tones = [np.median(bare[np.abs(light - v) < 12], 0) if (np.abs(light - v) < 12).sum() > 20 else (v, v * .9, v * .92) for v in steps]
    bump = nd.gaussian_filter(np.sqrt(np.clip(edge / 22, 0, 1)), 3); gy, gx = np.gradient(bump)
    l = rgb.mean(2) / 158 + 2.2 * (gx + 1.2 * gy) - .06 * (1 - bump) + .09 * np.sin(xx / 9 + yy / 14) * np.sin(yy / 11 - xx / 17); l = np.round(l * 9) / 9
    rgb = np.where(skin[..., None], ramp(l, tones), rgb)
    if n == 'torso': dots(rgb, [(396, 337), (404, 328), (412, 319), (419, 309)], 3.6)
    if n == 'arm_rl':                                       # its bracelet, half hidden
        band = m & (yy > 384 + (xx - 585) * .04) & (yy < 398 + (xx - 585) * .04); put(rgb, band, ramp(.55 - (xx - 575) / 90 + .3 * np.sin(yy * 1.3), GOLD))
    if n == 'skirt':
        fold = ramp(.52 + .2 * np.sin((yy - (xx - 420) * .55) / 4.2) + .1 * np.sin((yy - (xx - 420) * .4) / 9) - np.clip((xx - 480) / 160, 0, .3), CLOTH); left = xx < 380
        fold = np.where(left[..., None], ramp(.5 + .2 * np.sin((yy + (xx - 300) * .25) / 4.) - (yy < 452) * .12, CLOTH), fold); put(rgb, hole & (yy > 424), fold)
        put(rgb, m & hem([(306, 494), (356, 493)], 10), np.array((206, 152, 66)))
        side = m & ~left & (yy < 424 - (xx - 440) * .55 + 16) & (hole | (yy < 424 - (xx - 440) * .55)); put(rgb, side & hole, ramp(.42 + .3 * np.sin((yy + xx * .6) / 3.), GOLD))
    if n == 'panel':
        clasp = mask([(328, 402), (350, 422), (366, 418), (382, 412), (396, 418), (430, 424), (440, 440), (442, 452), (420, 466), (408, 478), (394, 498), (380, 511), (366, 496), (352, 478), (335, 448), (328, 430)])
        flip = np.clip(760 - xx.astype(int), 0, W - 1); other = A[yy.astype(int), flip]; put(rgb, hole & clasp, other)      # the clasp is even on both sides
        cloth = m & ~clasp; put(rgb, cloth, ramp(.5 + .3 * np.sin(xx / 4.6) - .25 * np.exp(-(yy - 500) / 30) + .08 * np.sin(xx / 2. + yy / 40), CLOTH))
        side = nd.distance_transform_edt(m | (yy < 520)); put(rgb, cloth & (side < 9), np.array((200, 142, 58))); put(rgb, cloth & (side < 3), np.array((60, 30, 26)))
    return rgb

if __name__ == '__main__':
    sheet = Image.new('RGBA', (W * len(PARTS), H)); masks = {n: mask(p) for n, p in PARTS.items()}; names = list(PARTS)
    body = np.any(list(masks.values()), 0)
    for i, n in enumerate(names):
        m = masks[n]; over = np.zeros_like(m)
        for o in names[i + 1:]: over |= masks[o]            # parts in front hide this one
        if n == 'head': over = np.zeros_like(m)
        rgb = part(n, m, over)
        rim = m & (nd.distance_transform_edt(body) < 3.4); rgb = np.where(rim[..., None], rgb * .3 + (7, 4, 8), rgb)
        sheet.paste(Image.fromarray(np.dstack([rgb, m * 255.]).clip(0, 255).astype(np.uint8), 'RGBA'), (W * i, 0))
    sheet.save(os.path.join(HERE, 'yaksha_layers.png'))
    flat = Image.new('RGBA', (W, H), (122, 110, 140, 255))
    for i in range(len(names)): flat.alpha_composite(sheet.crop((W * i, 0, W * i + W, H)))
    if 'KAVERI_PREVIEW' in os.environ: flat.save(os.environ['KAVERI_PREVIEW'])
