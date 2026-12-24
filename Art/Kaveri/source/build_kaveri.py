#!/usr/bin/env python3
"""Builds Kaveri's sprites from the two move sheets. Needs numpy, scipy and pillow.
Usage: python build_kaveri.py   (writes to the folder above this one)"""
import json, math, os
import numpy as np
from PIL import Image, ImageDraw
from scipy import ndimage as ndi
from cut_sheets import poses

HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.dirname(HERE)
W, H, GROUND, CX = 160, 144, 138, 84
YY, XX = np.mgrid[0:H, 0:W].astype(float)
# fps, loops
ANIMS = {'Idle': (12, True), 'Sprint': (14, True), 'Jump': (18, False), 'Attack': (18, False), 'Dash': (20, False), 'Hurt': (10, False),
         'JumpSummersaultForward': (20, False), 'JumpSummersaultBackward': (20, False),
         'Walk': (12, True), 'Crouch': (8, True), 'CrouchWalk': (10, True), 'CrouchAttack': (14, False), 'Combo': (16, False), 'Hit': (12, False)}      # Walk onward: art only, the game has no such moves yet
JUMP_PARTS = {'JumpStart': [0,1], 'JumpRise': [2,2], 'JumpApex': [3,3], 'JumpFall': [4,4], 'JumpLand': [5,8]}   # first, last
COLS = 12
# the sheets draw her at different sizes from row to row: this brings every head to the same height
SIZE = dict(Idle=.96, CrouchIdle=1., Walk=1.045, CrouchWalk=1., Jump=1.18, Attack=1.24, Combo=1.28, CrouchAttack=1.28, Hit=1.35, Run=.9, CrouchReady=.9, Sprint=.94, Death=1.)

# ---------- raster helpers ----------
def blank(): return np.zeros((H, W, 4))

def edge(mask):
    return mask & ~ndi.binary_erosion(mask, structure=ndi.generate_binary_structure(2, 1), border_value=1)

def epx(a):
    p = np.pad(a, ((1,1),(1,1),(0,0)), mode='edge'); P = a
    A, B, C, D = p[:-2,1:-1], p[1:-1,2:], p[1:-1,:-2], p[2:,1:-1]
    eq = lambda x, y: (abs(x-y).sum(-1) < 24)[..., None]
    o = np.zeros((a.shape[0]*2, a.shape[1]*2, a.shape[2]))
    o[::2, ::2] = np.where(eq(C,A)&~eq(C,D)&~eq(A,B), A, P); o[::2, 1::2] = np.where(eq(A,B)&~eq(A,C)&~eq(B,D), B, P)
    o[1::2, ::2] = np.where(eq(D,C)&~eq(D,B)&~eq(C,A), C, P); o[1::2, 1::2] = np.where(eq(B,D)&~eq(B,A)&~eq(D,C), D, P)
    return o
def big(a):
    for _ in range(3): a = epx(a)
    return a

def stamp(src8, pivot, at, deg):
    """Rotate an 8x-enlarged piece about pivot and drop it at `at` (clean pixel rotation)."""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    ax, ay = round(at[0]), round(at[1]); dx, dy = XX-ax, YY-ay
    sx, sy = c*dx+s*dy+pivot[0]+.5, -s*dx+c*dy+pivot[1]+.5
    ix, iy = (sx*8).astype(int), (sy*8).astype(int)
    ok = (ix >= 0)&(iy >= 0)&(ix < src8.shape[1])&(iy < src8.shape[0])
    o = blank(); o[ok] = src8[iy[ok], ix[ok]]; return o


# ---------- colour: both sheets are brought to the portrait's magenta, royal blue, brown skin and gold ----------
KINDS = ('hair', 'silk', 'skin', 'gold')
def kinds(c):
    r, g, b = np.moveaxis(c, -1, 0); lit = c.max(-1) > 60
    hair = lit & (r > g*1.3) & (b > g*.98); silk = lit & (b > r*1.25) & (b > g*1.02) & ~((g > b*.86) & (g > r*1.5)); warm = lit & (r > b*1.35) & (r >= g) & ~hair
    gold = warm & (g > r*.715) & (g > b*1.72); return dict(hair=hair, silk=silk, skin=warm & ~gold, gold=gold)
LOOK = dict(hair=((160,50,86), 34), silk=((42,84,150), 30), skin=((172,108,70), 30), gold=((218,164,58), 40))      # mean colour, spread of brightness
def grade(frames):
    """Per material: shift the average to LOOK and match the contrast."""
    px = np.concatenate([f[f[..., 3] > 0][:, :3] for f in frames]); k = kinds(px); lum = lambda c: c@[.3,.55,.15]
    fit = {n: (px[k[n]].mean(0), min(LOOK[n][1]/lum(px[k[n]]).std(), 1.25)) for n in KINDS}
    for f in frames:
        c = f[..., :3]; k2 = kinds(c); new = c.copy()
        for n in KINDS:
            q = k2[n] & (f[..., 3] > 0); mean, gain = fit[n]; to = np.array(LOOK[n][0], float); d = ((lum(c[q])-lum(mean))/lum(mean))[:, None]
            new[q] = to*(1+gain*d*lum(mean)/lum(to))+.5*(c[q]-mean*(1+d))      # follow the light and shade, keep half of the hue shifts
        f[..., :3] = new.clip(0, 255)
def resize(a, k):
    if k == 1: return a
    size = (max(1, round(a.shape[1]*k)), max(1, round(a.shape[0]*k))); al = a[..., 3]/255; f = lambda z: np.asarray(Image.fromarray(z.astype(np.float32)).resize(size, Image.BICUBIC if k > 1 else Image.BOX))
    m = f(al); c = np.stack([f(a[..., i]*al) for i in range(3)], -1)/np.maximum(m, .05)[..., None]
    if k > 1: c = c+.7*(c-np.stack([ndi.gaussian_filter(c[..., i], .9) for i in range(3)], -1))      # crisp again after enlarging
    return np.dstack([c.clip(0, 255), 255.*(m > .5)])
def outline(a):
    """The same dark one-pixel rim on every pose."""
    m = a[..., 3] > 0; c = a[..., :3]; a[m & ndi.binary_dilation(edge(m) | ~m) & (np.ptp(c, axis=-1) < 45) & (c.sum(-1) > 260), :3] = (40,16,28)      # specks of backdrop
    e = edge(m); c = a[e, :3]; glow = (c[:, 1] > 150) & (c[:, 1] > c[:, 0]*1.3); a[e, :3] = np.where(glow[:, None], c, np.minimum(c*.45, 70)+[8,2,8]); return a

# ---------- placing poses in the cell ----------
def face_x(a):
    """Middle of her face: the highest patch of skin."""
    k = kinds(a[..., :3])['skin'] & (a[..., 3] > 0); hair = kinds(a[..., :3])['hair'] & (a[..., 3] > 0); t = np.nonzero(hair.sum(1) > 4)[0][0]; return np.nonzero(k[t+8:t+22])[1].mean()
def feet_x(a):
    q = np.nonzero(a[-6:, :, 3].any(0))[0]; return (q.min()+q.max())/2
def put(a, x, down=0):
    """Drop pose a with its column x on the pivot, `down` rows below the floor line."""
    o = blank(); h, w = a.shape[:2]; x0, y0 = round(CX-x), GROUND+1+round(down)-h; ys, xs = np.nonzero(a[..., 3]); y, x = ys+y0, xs+x0
    ok = (y >= 0) & (y < H) & (x >= 0) & (x < W); o[y[ok], x[ok]] = a[ys[ok], xs[ok]]; return o

def head_of(a):
    """Top row and right-hand column of her hair."""
    k = kinds(a[..., :3])['hair'] & (a[..., 3] > 0); lab, n = ndi.label(k); k = lab == 1+np.argmax(ndi.sum(k, lab, range(1, n+1))); t = np.nonzero(k.sum(1) > 4)[0][0]; return t, np.nonzero(k[t:t+13].sum(0) > 1)[0].max()
def redraw_head(a, model):
    """The small poses lose her face, so they borrow the crown and face of the standing one."""
    (t, r), (t0, r0) = head_of(a), head_of(model); y, x = np.mgrid[0:29, 0:29].astype(int); x = x-26; y = y-2      # relative to top row, right column
    m = Image.new('1', (29, 29)); ImageDraw.Draw(m).polygon([(3,11),(8,4),(14,0),(28,0),(28,20),(24,26),(14,26),(12,24),(10,21),(9,17),(3,18)], fill=1); m = np.asarray(m)
    pad = 4; a = np.pad(a, ((pad,pad),(pad,pad),(0,0))); b = np.pad(model, ((pad,pad),(pad,pad),(0,0))); src = b[(y+t0+pad).clip(0, b.shape[0]-1), (x+r0+pad).clip(0, b.shape[1]-1)]
    yy, xx = y+t+pad, x+r+pad; q = m & (src[..., 3] > 0) & ~((src[..., :3].sum(-1) < 110) & (x < -11) & (a[yy, xx, 3] > 0))      # no seam where her hair carries on
    old = m & (x > -17) & (y < 21) & (q | (x > -10)); a[yy[old], xx[old]] = 0; a[yy[q], xx[q]] = src[q]
    a = a[:, pad:]; a = a[pad if not a[:pad, :, 3].any() else 0:]; return a[:-pad]

# ---------- idle: one standing pose, breathing ----------
def stand(a, n=24):
    out = []; still = put(a, feet_x(a)); r, g, b, al = np.moveaxis(still, -1, 0); on = al > 0; x, y = XX, YY; top = np.nonzero(on.any(1))[0][0]; back = face_x(a)+round(CX-feet_x(a))
    k = kinds(still[..., :3]); hair = on & (x < back-14) & (y > top+18) & (y < top+56) & (k['hair'] | edge(on) | (still[..., :3].sum(-1) < 170)) & (x < CX-6)
    lab, m = ndi.label(hair, np.ones((3,3))); hair = lab == 1+np.argmax(ndi.sum(hair, lab, range(1, m+1))); scarf = on & (x < CX-17) & (y > top+56) & (y < GROUND-16)
    chest, neck = top+46, top+24
    for i in range(n):
        t = 2*math.pi*i/n; f = still.copy(); lift = lambda lag: int(.5-.5*math.cos(t-lag) > .5); body, head = lift(0), lift(.55)
        if i in (15, 16): shut(f)
        for part, dx, dy in ((hair, 0*x, np.round(1.6*np.clip((back-14-x)/22, 0, 1)*np.sin(t+(x-back)*.13))), (scarf, np.round(1.2*np.clip((y-top-56)/20, 0, 1)*np.sin(t-1-(y-top)*.12)), np.round(1.3*np.clip((CX-17-x)/14, 0, 1)*np.sin(t-1+x*.15)))):
            core = ndi.binary_erosion(part | (on & ~part), iterations=2); f[part & ~core] = 0
            sx, sy = np.clip(x-dx, 0, W-1).astype(int), np.clip(y-dy, 0, H-1).astype(int); hit = part[sy, sx] & (part | ~on); f[hit] = still[sy[hit], sx[hit]]
        o = f.copy()
        if body: o[:chest] = f[1:chest+1]                                # breath: the midriff stretches one pixel
        if head != body: o[:neck] = f[1:neck+1] if head else f[:neck]; 
        if head > body: o[neck] = f[neck]
        out.append(o)
    return out
EYES = [(85,52,4)]
def shut(f):
    """Blink: lids over the whites and pupils."""
    skin, lash = np.array(LOOK['skin'][0])*.95, (70,32,28)
    for (x, y, w) in EYES: f[y-1:y+1, x:x+w, :3] = skin; f[y+1, x:x+w, :3] = lash

# ---------- the moves ----------
def animations():
    P = poses(); dark = [a for k in P for a, _, _ in P[k] if k not in ('Run','CrouchReady','Sprint','Death')]; light = [a for k in ('Run','CrouchReady','Sprint','Death') for a, _, _ in P[k]]
    grade(dark); grade(light); S = {k: [(outline(resize(a, SIZE[k])), d*SIZE[k]) for a, _, d in v] for k, v in P.items()}
    still = S['Death'][0][0]
    for k in ('Walk','CrouchWalk','Jump','Attack','CrouchAttack','Combo','Hit'): S[k] = [(redraw_head(a, still), d) for a, d in S[k]]
    lead = face_x(still)-feet_x(still)         # how far her face is ahead of her feet
    by_face = lambda k, ids, ahead=0: [put(S[k][i][0], face_x(S[k][i][0])-lead-ahead, S[k][i][1]) for i in ids]
    by_feet = lambda k, ids, dx=0: [put(S[k][i][0], feet_x(S[k][i][0])+dx, S[k][i][1]) for i in ids]
    out = {'Idle': stand(still), 'Sprint': by_face('Run', range(7), 6), 'Attack': by_feet('Attack', (4,5,6,7,8,0)), 'Dash': by_face('Sprint', (1,2,3,4,5), 10)}
    out['Jump'] = by_face('Jump', (0,1,2,3,4,5,7,6,5), 4); out['Hurt'] = []
    for i, (a, d) in enumerate(S['Death']):                             # ends lying down, centred in the cell
        q = np.nonzero(a[-6:, :, 3].any(0))[0].min()+(feet_x(still)-np.nonzero(still[-6:, :, 3].any(0))[0].min()); t = min(max(i-2, 0)/4, 1); out['Hurt'].append(put(a, q*(1-t)+a.shape[1]/2*t, d))
    tuck, end = out['Jump'][3], out['Jump'][4]; ys, xs = np.nonzero(tuck[..., 3]); mid = np.array([np.median(xs)+4, (ys.min()+ys.max())/2]); roll = big(tuck)
    for name, way in (('Forward', 1), ('Backward', -1)):
        out['JumpSummersault'+name] = [out['Jump'][1]]+[stamp(roll, mid, mid, way*q) for q in (20,65,112,160,208,255,300,340)]+[end]      # one roll, then hold the fall
    out.update(Walk=by_face('Walk', range(8), 3), Crouch=by_face('CrouchReady', range(6), 6), CrouchWalk=by_face('CrouchWalk', range(6), 6), CrouchAttack=by_feet('CrouchAttack', range(5)),
               Combo=by_feet('Combo', range(12)), Hit=by_feet('Hit', range(3)))
    return {k: out[k] for k in ANIMS}

def main():
    out = animations()
    # one shared palette, so colours never flicker between frames
    px = np.concatenate([f[f[..., 3] > 0][:, :3] for v in out.values() for f in v]).astype(np.uint8)
    pal = Image.fromarray(px[::5].reshape(1, -1, 3)).quantize(110, method=Image.Quantize.MEDIANCUT, dither=0)
    raw = np.vstack([np.array(pal.getpalette()[:330], np.uint8).reshape(-1, 3), np.uint8([(70,176,206),(120,222,238),(188,248,250),(240,255,255),(250,242,232)])])      # arrow glow, whites of her eyes
    pal = Image.new('P', (1, 1)); pal.putpalette(np.vstack([raw, np.repeat(raw[-1:], 256-len(raw), 0)]).tobytes())
    rows = sum(math.ceil(len(v)/COLS) for v in out.values()); sheet = Image.new('RGBA', (W*COLS, H*rows)); row = 0
    meta = {'frames': {}, 'meta': {'app': 'build_kaveri.py', 'image': 'Kaveri_Sheet.png', 'format': 'RGBA8888', 'scale': '1', 'size': {'w': W*COLS, 'h': H*rows}}}
    for name, fr in out.items():
        d = f'{OUT}/Frames/{name}'; os.makedirs(d, exist_ok=True); prev = []; strip = Image.new('RGBA', (W*len(fr), H))
        for old in os.listdir(d):
            if old.startswith(f'Kaveri_{name}_') and old.endswith('.png'): os.remove(f'{d}/{old}')
        for i, f in enumerate(fr):
            rgb = Image.fromarray(f[..., :3].astype(np.uint8)).quantize(palette=pal, dither=0).convert('RGB')
            im = np.dstack([np.asarray(rgb), f[..., 3].astype(np.uint8)]); im[im[..., 3] == 0] = 0; im = Image.fromarray(im)
            im.save(f'{d}/Kaveri_{name}_{i:02d}.png'); x, y = (i % COLS)*W, (row+i//COLS)*H
            sheet.paste(im, (x, y)); strip.paste(im, (i*W, 0))
            meta['frames'][f'Kaveri_{name}_{i:02d}'] = dict(frame=dict(x=x,y=y,w=W,h=H), rotated=False, trimmed=False, spriteSourceSize=dict(x=0,y=0,w=W,h=H),
                sourceSize=dict(w=W,h=H), pivot=dict(x=CX/W, y=GROUND/H))
            lift = 0
            if name == 'Jump' and 0 < i < 5: lift = (0,8,30,40,24)[i]      # preview only: show the arc
            if 'Summersault' in name: q = (i+1)/(len(fr)+1); lift = round(150*q*(1-q))
            bg = Image.new('RGBA', (W, H+40), (44,56,64,255)); bg.paste((96,84,66,255), (0,GROUND+40,W,H+40)); bg.alpha_composite(im, (0, 40-lift)); prev.append(bg.convert('RGB').resize((W*3, (H+40)*3), 0))
        row += math.ceil(len(fr)/COLS); strip.save(f'{OUT}/Kaveri_{name}.png'); t = [round(1000/ANIMS[name][0])]*len(prev)
        if not ANIMS[name][1]: t[-1] = 500
        prev[0].save(f'{OUT}/Preview_{name}.gif', save_all=True, append_images=prev[1:], duration=t, loop=0, disposal=1)
    sheet.save(f'{OUT}/Kaveri_Sheet.png'); json.dump(meta, open(f'{OUT}/Kaveri_Sheet.paper2dsprites', 'w'), indent=1)
    json.dump({'cell': [W, H], 'pivot_px': [CX, GROUND], 'animations': {k: dict(frames=len(out[k]), fps=f, loop=l) for k, (f, l) in ANIMS.items()}, 'jump_parts_first_last': JUMP_PARTS}, open(f'{OUT}/Kaveri_Animations.json', 'w'), indent=1)

if __name__ == '__main__': main()
