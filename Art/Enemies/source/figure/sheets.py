"""Packs the drawn frames into the game's sheets."""

import json, os
from concurrent.futures import ProcessPoolExecutor as E
import numpy as np
from PIL import Image
from frames import OUT

HERE = os.path.dirname(os.path.abspath(__file__))
NAME = dict(
    imp='Imp',
    guard='Guard',
    cultist='Cultist',
    spirit='Spirit',
    jala='JalaPishacha',
    naga='Naga',
    mahisha='Mahisha',
    ganda='Gandabherunda',
    nagini='Nagini',
    churel='Churel',
    bhuta='Bhuta',
    yali='Yali',
    kutti='Kuttichathan',
    nisha='Nishachara',
    maricha='Maricha',
    rakta='Raktabija',
    bindu='Raktabindu',
    yaksha='Yaksha',
    warden='Warden',
    archivist='Archivist',
    asura='Asura',
    nakra='Nakra',
    makara='Makara',
    vetala='Vetala',
    brahma='Brahmarakshasa',
    kaban='Kabandha',
    mahayali='MahaYali',
    maya='Mayasura',
    vritra='Vritra',
)
DOWN = dict(spirit=23, churel=23, nisha=23, ganda=66)  # those that float hang around the middle of their body
FPS = json.load(open(f'{HERE}/parts/walkfps.json'))
SKIP = dict(nagini=('Move',))


def pack(n, art):
    o = json.load(open(f'{OUT}/{n}/frames.json'))
    at = o['at']
    mv = o['moves']
    if 'Move' in mv:
        mv['Move'][1] = FPS[n]
    keys = [k for k in at if k.split('_')[0] not in SKIP.get(n, ())]
    N = NAME[n]
    boss = 'Strike' in mv
    dn = DOWN.get(n, 0)
    l = min(at[k][0] for k in keys)
    t = min(at[k][1] for k in keys) + dn
    r = max(at[k][2] for k in keys)
    b = max(at[k][3] for k in keys) + dn
    l, t = l - 1, t - 1
    SW, SH = r - l + 1, b - t + 1
    im = {k: Image.open(f'{OUT}/{n}/{k}.png').convert('RGBA').transpose(0) for k in keys}
    area = sum((i.width + 2) * (i.height + 2) for i in im.values())
    W = min(8192, max(1024, int((area * 1.12) ** 0.5 / 64 + 1) * 64, max(i.width for i in im.values()) + 2))
    W = W if W < 8192 else 8192
    x = y = h = 0
    pos = {}
    for k in sorted(keys, key=lambda k: -im[k].height):
        i = im[k]
        if x + i.width + 2 > W:
            x = 0
            y += h
            h = 0
        pos[k] = (x + 1, y + 1)
        x += i.width + 2
        h = max(h, i.height + 2)
    H = (y + h + 3) // 4 * 4
    assert H <= 8192, (n, W, H)
    S = Image.new('RGBA', (W, H))
    for k in keys:
        S.paste(im[k], pos[k])
    a = np.asarray(S)
    m = a[..., 3] > 0
    px = a[m][:, :3]
    u, ct = np.unique((px[:, 0].astype(np.uint32) >> 2 << 12) | (px[:, 1].astype(np.uint32) >> 2 << 6) | (px[:, 2] >> 2), return_counts=True)
    u = np.repeat(u, np.maximum(1, (ct**0.4)).astype(int))  # small jewels and teeth count too
    q = Image.fromarray((np.stack([u >> 12, (u >> 6) & 63, u & 63], -1) * 4 + 2).astype(np.uint8)[None]).quantize(
        255, method=Image.Quantize.MEDIANCUT, kmeans=2
    )
    ix = np.concatenate([np.asarray(Image.fromarray(px[j : j + 1000000][None]).quantize(palette=q, dither=0))[0] for j in range(0, len(px), 1000000)])
    p = np.zeros(m.shape, np.uint8)
    p[m] = ix + 1
    d = f'{art}/{"Bosses" if boss else "Enemies"}'
    out = Image.fromarray(p, 'P')
    out.putpalette([0, 0, 0] + (q.getpalette() + [0] * 768)[:765])
    out.save(f'{d}/{N}_Sheet.png', transparency=0, compress_level=9)  # 255 colours: a third of the size, and nobody sees the difference
    fr = {}
    for k in keys:
        L, T, R_, B = at[k]
        w, hh = R_ - L, B - T
        px_ = r - R_ + 0
        m_, i = k.rsplit('_', 1)  # turned round: they face left in the game
        fr[f'{N}_{k}'] = dict(
            frame=dict(x=pos[k][0], y=pos[k][1], w=w, h=hh),
            rotated=False,
            trimmed=True,
            spriteSourceSize=dict(x=px_, y=T + dn - t, w=w, h=hh),
            sourceSize=dict(w=SW, h=SH),
            pivot=dict(x=r / SW, y=-t / SH),
        )
    json.dump(
        dict(
            frames=fr,
            meta=dict(app='sheets.py', image=f'{N}_Sheet.png', format='RGBA8888', size=dict(w=W, h=H), scale='1', pixels_per_unit=1, tight=True),
        ),
        open(f'{d}/{N}_Sheet.paper2dsprites', 'w'),
        indent=1,
    )
    print(N, W, H, os.path.getsize(f'{d}/{N}_Sheet.png') >> 10, 'KB')
    return (
        N,
        boss,
        dict(
            cell=[SW, SH], pivot_px=[r, -t], animations={m: dict(frames=v[0], fps=v[1], loop=v[2]) for m, v in mv.items() if m not in SKIP.get(n, ())}
        ),
    )


def main(names):
    art = os.path.abspath(f'{HERE}/../../..')
    J = {b: json.load(open(f'{art}/{f}')) for b, f in ((False, 'Enemies/Enemy_Animations.json'), (True, 'Bosses/Boss_Animations.json'))}
    with E(3) as e:
        for N, b, i in e.map(pack, names, [art] * len(names)):
            if b:
                i = {**{k: v for k, v in J[b].get(N, {}).items() if k in ('height', 'hover')}, **i}
                i['hover'] = dict(Archivist=15, Asura=10).get(N, 0)
            J[b][N] = i
    for b, f in ((False, 'Enemies/Enemy_Animations.json'), (True, 'Bosses/Boss_Animations.json')):
        json.dump(J[b], open(f'{art}/{f}', 'w'), indent=1)
