"""Draws Kaveri, her weapons, their shots and effects, and rebuilds every picture of them in Art/Kaveri and Art/Weapons.

python3 build.py [moves...], for example: build.py Sprint BladeA. Without names everything, in about 15 minutes; with names
only the strips and previews of those moves, not the sheets the game reads. Needs numpy, scipy, pillow and opencv-python.
"""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

os.environ.setdefault('OMP_NUM_THREADS', '1')
import numpy as np
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
HER = os.path.join(HERE, '..', '..')
ARSENAL = os.path.join(HER, '..', 'Weapons')
W, H, PIVOT = 400, 426, (210, 411)      # her own moves
WIDE = 4000                             # of a sheet
SKY, GROUND = (44, 56, 64, 255), (96, 84, 66, 255)


def her(job):
    """One frame of a move of her own."""
    name, i = job
    if name == 'Idle':
        import idle
        import kfig
        return kfig.headroom(np.asarray(idle.idle(i / 36)))
    import moves
    return moves.job(job)


def armed(job):
    """One frame of a weapon move, shot or effect, or an icon. weapons.py makes the canvas larger, so its workers can't draw the others."""
    import weapons
    name, i = job
    if name == 'Icon':
        return weapons.w.icon(i)
    if name in weapons.MOVES:
        return weapons.job(job)
    return weapons.w.EFFECTS[name][0](i).clip(0, 255).astype(np.uint8)


def moves_of(kind):
    if kind == 'her':
        import moves
        return {'Idle': (36, 18, True), **{n: v[1:] for n, v in moves.MOVES.items()}}, moves.k.JUMP_PARTS
    import weapons
    w = weapons.w
    places = {**{n: w.PIVOT for n in weapons.MOVES}, **{n: w.C for n in w.EFFECTS}}
    return {n: v[1:] for n, v in {**weapons.MOVES, **w.EFFECTS}.items()}, {n: (at, w.owner(n)) for n, at in places.items()}, list(w.LIGHT), [round(w.rise(i / w.RUN_N) * w.k.K) for i in range(w.RUN_N)]


def save_sheet(path, pictures):
    """Packs pictures (name: image, pivot) without their empty edges, tallest first in rows. A drawing held for several frames is there once."""
    cut = {}
    for name, (im, (px, py)) in pictures.items():
        ys, xs = np.where(im[..., 3] > 0)
        x0, y0, x1, y1 = (xs.min(), ys.min(), xs.max() + 1, ys.max() + 1) if len(ys) else (int(px), int(py), int(px) + 1, int(py) + 1)
        cut[name] = im[y0:y1, x0:x1], px - x0, py - y0
    keys = {n: (im.shape, im.tobytes()) for n, (im, _, _) in cut.items()}
    drawings = {keys[n]: im for n, (im, _, _) in cut.items()}
    x, y, row, at = 0, 0, 0, {}
    for key, im in sorted(drawings.items(), key=lambda d: -d[1].shape[0]):
        h, w = im.shape[:2]
        if x + w > WIDE:
            x, y, row = 0, y + row + 2, 0
        at[key] = (x, y)
        x, row = x + w + 2, max(row, h)
    sheet = np.zeros((y + row, WIDE, 4), np.uint8)
    for key, im in drawings.items():
        (x, y), (h, w) = at[key], im.shape[:2]
        sheet[y:y + h, x:x + w] = im
    frames = {}
    for name, (im, px, py) in cut.items():
        (x, y), (h, w) = at[keys[name]], im.shape[:2]
        frames[name] = dict(frame=dict(x=x, y=y, w=w, h=h), rotated=False, trimmed=False, spriteSourceSize=dict(x=0, y=0, w=w, h=h), sourceSize=dict(w=w, h=h), pivot=dict(x=float(px / w), y=float(py / h)))
    Image.fromarray(sheet).save(path + '.png')
    with open(path + '.paper2dsprites', 'w') as f:
        json.dump({'frames': frames, 'meta': {'app': 'build.py', 'image': os.path.basename(path) + '.png', 'format': 'RGBA8888', 'scale': '1', 'size': {'w': WIDE, 'h': sheet.shape[0]}, 'pixels_per_unit': 1.0}}, f, indent=1)
    print(os.path.basename(path), sheet.shape[1::-1], len(cut), 'frames,', len(drawings), 'drawings', flush=True)


def save_gif(path, frames, fps, loop, hold):
    t = [round(1000 / fps)] * len(frames)
    if not loop:
        t[-1] = hold
    frames[0].save(path, save_all=True, append_images=frames[1:], duration=t, loop=0, disposal=1)


def save_move(name, frames, fps, loop):
    """Single frames, a strip and a preview of one of her own moves."""
    folder = os.path.join(HER, 'Frames', name)
    os.makedirs(folder, exist_ok=True)
    strip, shown, up = Image.new('RGBA', (W * len(frames), H)), [], 60
    for i, f in enumerate(frames):
        im = Image.fromarray(f)
        im.save(os.path.join(folder, 'Kaveri_%s_%02d.png' % (name, i)))
        strip.paste(im, (i * W, 0))
        q = (i - 5) / 21 if name == 'Jump' else (i - 5) / (len(frames) - 5) if 'Summersault' in name else 0
        lift = round(225 * q * (1 - q)) if 0 < q < 1 else 0     # the game lifts her; here the preview does
        bg = Image.new('RGBA', (W, H + up), SKY)
        bg.paste(GROUND, (0, PIVOT[1] + up - 2, W, H + up))
        bg.alpha_composite(im, (0, max(0, up - lift)), (0, max(0, lift - up)))
        shown.append(bg.convert('RGB'))
    strip.save(os.path.join(HER, 'Kaveri_%s.png' % name))
    save_gif(os.path.join(HER, 'Preview_%s.gif' % name), shown, fps, loop, 500)


def save_attack(name, frames, fps, pivot, legs, rise):
    """The preview of a weapon move, with the running legs under it where the game puts them."""
    shown = []
    for i, f in enumerate(frames):
        h, w = f.shape[:2]
        bg = Image.new('RGBA', (w, h), SKY)
        bg.paste(GROUND, (0, int(pivot[1]) - 2, w, h))
        up = 0
        if 'Run' in name:
            bg.alpha_composite(Image.fromarray(legs[i % len(legs)]))
            up = rise[i % len(legs)]
        bg.alpha_composite(Image.fromarray(np.roll(f, -up, 0)))
        shown.append(bg.crop((0, 40, w, h)).convert('RGB'))
    os.makedirs(os.path.join(ARSENAL, 'Previews'), exist_ok=True)
    save_gif(os.path.join(ARSENAL, 'Previews', name + '.gif'), shown, fps, False, 400)


def draw(pool, make, moves):
    jobs = [(n, i) for n, (count, _, _) in moves.items() for i in range(count)]
    drawn = iter(pool.map(make, jobs, chunksize=4))
    return {n: [next(drawn) for _ in range(count)] for n, (count, _, _) in moves.items()}


def main(only):
    # One process looks the moves up, because this one would otherwise have to load all of her
    with ProcessPoolExecutor(1) as pool:
        own, parts = pool.submit(moves_of, 'her').result()
    with ProcessPoolExecutor(1) as pool:
        others, places, weapons, rise = pool.submit(moves_of, 'armed').result()
    unknown = set(only) - set(own) - set(others)
    if unknown:
        sys.exit('Not known: %s. There are: %s' % (', '.join(sorted(unknown)), ', '.join([*own, *others])))

    want = {n: m for n, m in own.items() if not only or n in only}
    with ProcessPoolExecutor(4) as pool:
        frames = draw(pool, her, want)
        list(pool.map(save_move, want, frames.values(), [m[1] for m in want.values()], [m[2] for m in want.values()]))
    if not only:
        save_sheet(os.path.join(HER, 'Kaveri_Sheet'), {'Kaveri_%s_%02d' % (n, i): (f, PIVOT) for n, fs in frames.items() for i, f in enumerate(fs)})
        with open(os.path.join(HER, 'Kaveri_Animations.json'), 'w') as f:
            json.dump({'cell': [W, H], 'pivot_px': list(PIVOT), 'animations': {n: dict(frames=c, fps=s, loop=l) for n, (c, s, l) in own.items()}, 'jump_parts_first_last': parts}, f, indent=1)

    want = {n: m for n, m in others.items() if not only or n in only or n == 'RunLegs'}
    with ProcessPoolExecutor(4) as pool:
        frames = draw(pool, armed, want)
        icons = {} if only else dict(zip(weapons, pool.map(armed, [('Icon', w) for w in weapons])))
        attacks = [n for n in want if places[n][0] == places['RunLegs'][0] and n != 'RunLegs']
        for done in [pool.submit(save_attack, n, frames[n], want[n][1], places[n][0], frames['RunLegs'], rise) for n in attacks]:
            done.result()
    if only:
        return
    for weapon in weapons:
        pictures = {'Arsenal_%s_%02d' % (n, i): (f, places[n][0]) for n, fs in frames.items() if places[n][1] == weapon for i, f in enumerate(fs)}
        pictures['Arsenal_Icon_' + weapon] = icons[weapon], (48, 48)
        save_sheet(os.path.join(ARSENAL, weapon + '_Sheet'), pictures)
    with open(os.path.join(ARSENAL, 'Arsenal_Animations.json'), 'w') as f:
        json.dump({w: {n: dict(frames=c, fps=s, loop=l) for n, (c, s, l) in others.items() if places[n][1] == w} for w in weapons}, f, indent=1)


if __name__ == '__main__':
    main(sys.argv[1:])
