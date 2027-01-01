"""Puts the pictures of a level on its sheet: python3 draw_level.py [Bazaar ...]. Takes about 20 seconds a level, needs numpy and pillow."""
import json, os, sys
import numpy as np
from PIL import Image
import paint_place, paint_temple
from places import BESIDE, LEVELS

FAR_W, FAR_H = 2400, 1400
def pictures(place): return paint_temple.pictures() if place == 'Temple' else paint_place.pictures(place)

def thrifty(sheet, file):
    """Saves a painted sheet with 255 colours and see-through: it looks the same and takes a quarter of the space. The colours are chosen from the solid parts only"""
    solid = sheet[..., 3] > 0; seen = sheet[solid][:, :3]; seen = seen[:len(seen) // 1024 * 1024][None].reshape(-1, 1024, 3)[:, ::2]; best = Image.fromarray(seen).quantize(255, method=Image.MEDIANCUT, kmeans=1)
    im = np.asarray(Image.fromarray(sheet[..., :3]).quantize(palette=best, dither=0)).copy(); im[~solid] = 255; colours = (best.getpalette() + [0] * 768)[:765] + [0, 0, 0]
    o = Image.fromarray(im, 'P'); o.putpalette(colours); o.save(file, compress_level=9, transparency=255)

def pack(name, pics, folder):
    """Places the pictures on one sheet, each with its edge repeated round it so that no seams show"""
    M = 2; frames = {}; left = FAR_W + 4; W = left + pics['Near'][0].shape[1] + 8; places = {'Far': (0, 0), 'Near': (left, 0), 'Mass': (0, FAR_H + 4)}; x, y, row = left, pics['Near'][0].shape[0] + 8, 0
    for n, (a, _) in sorted(pics.items(), key=lambda p: -p[1][0].shape[0]):
        if n in places: continue
        h, w = a.shape[0] + 2 * M, a.shape[1] + 2 * M
        if x + w > W: x, y, row = left, y + row, 0
        places[n] = (x, y); x += w; row = max(row, h)
    H = max(places[n][1] + pics[n][0].shape[0] + 2 * M for n in places); sheet = np.zeros((H, W, 4), np.uint8)
    for n, (a, piv) in pics.items():
        h, w = a.shape[:2]; px, py = places[n]; sheet[py:py + h + 2 * M, px:px + w + 2 * M] = np.pad(np.clip(a, 0, 255).astype(np.uint8), ((M, M), (M, M), (0, 0)), 'edge'); size = {'w': w, 'h': h}
        frames[name + '_' + n] = {'frame': {'x': px + M, 'y': py + M, **size}, 'rotated': False, 'trimmed': False, 'spriteSourceSize': {'x': 0, 'y': 0, **size}, 'sourceSize': size, 'pivot': {'x': piv[0], 'y': piv[1]}}
    file = name + '_Sheet.png'; file_ = os.path.join(folder, file); thrifty(sheet, file_)
    json.dump({'frames': frames, 'meta': {'app': 'draw_level.py', 'image': file, 'format': 'RGBA8888', 'size': {'w': W, 'h': H}, 'scale': '1', 'target': 'paper2d', 'tight': True}}, open(os.path.join(folder, name + '_Sheet.paper2dsprites'), 'w'), indent=1)
    print('%s: %d pictures, %d x %d' % (name, len(frames), W, H))

if __name__ == '__main__':
    for place in sys.argv[1:] or LEVELS + BESIDE: pack(place, pictures(place), os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
