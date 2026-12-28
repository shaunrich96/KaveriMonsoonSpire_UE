# Characters that go with the levels

Redraws the enemies, the bosses, their shots and the pickups in the levels' style: flat tones, clean areas and a dark violet outline, `(44, 18, 58)`. The pictures of all of them in this repository are made by it, as the last step after the scripts in their own `source` folders.

One pixel is one Unreal unit (0.9 for bosses and shots). A level's pixel is four. Coarser characters, of 4 and of 2 units a pixel, were tried first and looked too pixellated.

`python3 match_pixels.py` redraws everything in a few minutes; name one or more to redraw only those, as in `match_pixels.py Imp Yaksha Shot Pickup` (needs numpy, scipy, pillow, scikit-image). It starts from the fine drawings, which git keeps: commit `888d095` is the last with them.

**After changing a character with its own `source` script**, run it on the new drawing, once: `FINE=folder python3 match_pixels.py Imp`.

- `match_pixels.py`: goes through the sheets and packs them again. A sheet's `pixels_per_unit` of 0.6 makes up for the game showing the enemies at 0.6
- `creature.py`: enemies, bosses and shots, in tones chosen from each one's drawings
- `cultist.py`, `materials.py`: the cultist, whose pixels are each cloth, gold or skin in a tone of that material

Kaveri and her weapons are finer than the rest on purpose: `../Kaveri/source/figure` draws them, and they must not go through this.
