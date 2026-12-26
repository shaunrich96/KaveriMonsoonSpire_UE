"""Draws what the enemies and bosses of levels 11 to 50 throw, and how it breaks, as Bolt_Sheet. The older shots are in draw_shots.py.

Needs numpy, scipy and pillow. Run: python3 draw_bolts.py
"""
from figure_kit import *
OUT = os.path.dirname(HERE)
def cell(w, h): return Fig(w, h, w // 2, h // 2)

# Shots that point ahead are drawn flying to the right
def bubble(i, n): t = TAU * i / n; f = cell(17, 17); r = 5.4; f.put(f.oval((0, 0), r + .5 * sin(t), r - .5 * sin(t)), [COLD[3]], .5, flat=True); f.over(f.oval((0, 0), r - 1.4 + .5 * sin(t), r - 1.4 - .5 * sin(t)), COLD[1]); f.over(f.oval((1, 1.4), 2.6, 2.2), BLUE[2]); f.dot((-3, -3), WHITE[4], 2, 2); f.dot((2, 3), COLD[3], 1, 1); return f
def harpoon(i, n): f = cell(47, 15); f.limb([(-20, 0, .9), (14, 0, .9)], WOOD, base=.65); f.put(f.poly([(12, -3), (22, 0), (12, 3), (14, 0)]), COLD, .85); f.put(f.poly([(9, -1.4), (5, -4.4), (7, 0), (5, 4.4), (9, 1.4)]), COLD, .6); f.line([(-20 + k, 2 * sin(k * .5 + TAU * i / n) + 1) for k in range(12)], BONE[3]); return f
def venom(i, n): t = TAU * i / n; f = cell(25, 17); f.limb([(-9, sin(t), .7), (-3, .5 * sin(t + 1), 2.4), (3, 0, 4)], GREEN, base=.62); f.dot((2, -2), WHITE[4], 2, 1); f.dot((-10 - i % 2, 1), GREEN[3], 2, 1); return f
def flame(i, n): t = TAU * i / n; f = cell(25, 17); [f.over(f.rods([(-9 + j * 3, sin(t + j) * 1.6, .8), (-2, .5 * sin(t), 3.6 - j), (4, 0, 4.6 - j * 1.2)]), FIRE[j + 1]) for j in range(4)]; return f
def beat(i, n):
    t = TAU * i / n; f = cell(25, 27)
    for j, (x, h, R) in enumerate(((-6, 12, GOLD), (0, 17, FIRE), (6, 21, GOLD))): f.put(f.poly(curve([(x - 3, 11), (x - 1, 11 - h * .6), (x + 4, 11 - h - sin(t + j)), (x + 3, 11 - h * .4), (x + 4, 11)])), R, .7)
    return f
def knife(i, n): a = 360 * i / n; f = cell(25, 25); A = At(0, 0, a); f.put(f.poly(A.pts([(-1, -1.6), (4, -3), (10, 0), (4, 3), (-1, 1.6)])), COLD, .8); f.put(f.poly(A.pts([(-9, -1.4), (-1, -1.4), (-1, 1.4), (-9, 1.4)])), RED, .6); f.put(f.poly(A.pts([(-2, -3.4), (0, -3.4), (0, 3.4), (-2, 3.4)])), GOLD, .7); return f
def dust(i, n): t = TAU * i / n; f = cell(17, 21); f.over(f.oval((sin(t), -5), 2, 2.4), VIOLET[1]); f.over(f.oval((.6 * sin(t + 1), -1), 3, 3), VIOLET[2]); f.put(f.oval((0, 3), 3.6, 3.6), FIRE, .7); f.dot((-1, 2), WHITE[4], 2, 2); return f
def fig(i, n): f = cell(19, 19); A = At(0, 0, 360 * i / n); f.put(f.oval((0, 0), 5.4, 5.4), RED, .55); f.mark(f.oval(A(-2, -2), 1.3, 1.3), RED[4]); f.put(f.poly(A.pts([(0, -5), (5, -9), (3, -4)])), GREEN, .6); return f
def root(i, n):                # comes up out of the floor, point first
    t = TAU * i / n; f = cell(53, 25); B = WOOD
    for y, l in ((-6, 8), (6, 11), (0, 23)): f.limb([(-24, y * .8, 4), (-8, y * .9 + sin(t), 3.4), (l * .5, y * .8, 2.4), (l, y * .6, .6)], B, base=.5, shade=-.12 * (np.sin(f.x * .9) > .5))
    f.put(f.poly([(-6, -5), (-1, -10), (0, -5)]), GREEN, .6); return f
def pillar(i, n): t = TAU * i / n; f = cell(53, 27); [f.over(f.poly(curve([(-25, -9 + j * 2.4), (-8, -8 + j * 2.4 + sin(t)), (8 - j * 5, -5 + j * 1.4 + sin(t + 2)), (25 - j * 7, sin(t)), (8 - j * 5, 5 - j * 1.4 + sin(t + 3)), (-8, 8 - j * 2.4), (-25, 9 - j * 2.4)])), FIRE[j + 1]) for j in range(4)]; return f
def warn(i, n):                # the floor breaks open here
    t = (i + 1) / n; f = cell(37, 25); f.over(f.oval((0, 7), 15 * min(1, t * 2), 2.4), INK); f.over(f.oval((0, 7), 13 * min(1, t * 2), 1.4), FIRE[1 + i % 3])
    for k in range(7): x = (k - 3) * 4.4; h = 12 * abs(sin(t * 7 + k * 1.9)) * min(1, t * 2); f.over(f.oval((x, 6 - h), 1.5, 1.5), BONE[1 + k % 3])
    return f
def burst(R, r=15, dots=10, seed=1):
    def draw(i, n):
        t = (i + 1) / n; f = cell(2 * r + 11, 2 * r + 11); q = np.random.default_rng(seed).random((dots, 3)); e = 1 - (1 - t) ** 2
        if i < 2: f.over(f.oval((0, 0), r * .5 + i * 2, r * .5 + i * 2), R[4]); f.over(f.oval((0, 0), r * .25 + i * 2.6, r * .25 + i * 2.6), R[3])
        for k in range(dots): a = TAU * (k + q[k, 0] * .6) / dots; d = r * e * (.5 + .5 * q[k, 1]); s = (1.2 + 2.2 * q[k, 2]) * (1 - t ** 2); f.over(f.oval((d * cos(a), d * sin(a) + 5 * t * t), s, s), R[1 + k % 4]) if s > .5 else None
        return f
    return draw
BOLTS = {'Bubble': (bubble, 6, 12, True), 'Harpoon': (harpoon, 4, 12, True), 'Venom': (venom, 4, 14, True), 'Flame': (flame, 6, 18, True), 'Beat': (beat, 4, 14, True), 'Knife': (knife, 8, 24, True), 'Dust': (dust, 6, 14, True), 'Fig': (fig, 8, 14, True), 'Root': (root, 4, 12, True), 'Pillar': (pillar, 4, 16, True), 'Warn': (warn, 12, 16, False),
         'BubbleBreak': (burst(COLD), 7, 24, False), 'WoodBreak': (burst(WOOD, 17, 12, 2), 7, 24, False), 'VenomBreak': (burst(GREEN, 16, 12, 3), 7, 24, False), 'FlameBreak': (burst(FIRE, 13, 9, 4), 7, 24, False), 'GoldBreak': (burst(GOLD, 16, 12, 5), 7, 24, False), 'DustBreak': (burst(VIOLET, 17, 12, 6), 7, 24, False), 'FigBreak': (burst(RED, 15, 11, 7), 7, 24, False), 'BigBurst': (burst(FIRE, 44, 34, 8), 10, 24, False)}
def main():
    wide, x, y, row, frames, cells = 1024, 0, 0, 0, {}, []
    for name, (draw, n, _, _) in BOLTS.items():
        for i in range(n):
            im = draw(i, n).image(); im = im.resize((im.width * PIXEL, im.height * PIXEL), Image.NEAREST); w, h = im.size
            if x + w > wide: x, y, row = 0, y + row, 0
            cells.append((im, x, y)); size = {'w': w, 'h': h}; row = max(row, h)
            frames['Bolt_%s_%02d' % (name, i)] = {'frame': {'x': x, 'y': y, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': {'x': .5, 'y': .5}}; x += w
    sheet = Image.new('RGBA', (wide, y + row)); [sheet.paste(im, (a, b)) for im, a, b in cells]; sheet.save(os.path.join(OUT, 'Bolt_Sheet.png'), optimize=True)
    json.dump({'frames': frames, 'meta': {'app': 'draw_bolts.py', 'image': 'Bolt_Sheet.png', 'format': 'RGBA8888', 'size': {'w': sheet.width, 'h': sheet.height}, 'scale': '1', 'target': 'paper2d'}}, open(os.path.join(OUT, 'Bolt_Sheet.paper2dsprites'), 'w'), indent=1)
    path = os.path.join(OUT, 'Enemy_Animations.json'); info = json.load(open(path)); info['Bolt'] = {'animations': {name: {'frames': n, 'fps': fps, 'loop': loops} for name, (_, n, fps, loops) in BOLTS.items()}}; json.dump(info, open(path, 'w'), indent=1); print('Bolt', sheet.size, len(cells), 'pictures')
if __name__ == '__main__': main()
