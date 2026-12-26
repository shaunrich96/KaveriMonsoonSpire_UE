# Characters that go with the levels

Redraws Kaveri, her weapons, the enemies, the bosses, their shots and the pickups in the levels' style: flat tones, clean areas and a dark violet outline, `(44, 18, 58)`. The pictures of all of them in this repository are made by it, as the last step after the scripts in their own `source` folders.

One pixel is one Unreal unit (0.9 for bosses and shots). A level's pixel is four. Coarser characters, of 4 and of 2 units a pixel, were tried first and looked too pixellated.

`python3 match_pixels.py` redraws everything in about 8 minutes; name one or more to redraw only those, as in `match_pixels.py Kaveri Bell Imp Yaksha Shot Pickup` (needs numpy, scipy, pillow, scikit-image). It starts from the fine drawings, which git keeps: commit `888d095` is the last with them.

**After changing a character with its own `source` script**, run it on the new drawing, once: `FINE=folder python3 match_pixels.py Imp`. For Kaveri, run `find_head.py` before it.

- `match_pixels.py`: goes through the sheets and packs them again. A sheet's `pixels_per_unit` of 0.6 makes up for the game showing Kaveri and the enemies at 0.6
- `kaveri.py`: Kaveri. Each pixel is hair, skin, silk, gold, ink, white or steel, in a tone of that material. `head.json` says where her head is, and `find_head.py` finds it
- `find_weapon.py`: tells the gourd, bell and lotus from her, so that they keep their own colours
- `creature.py`: enemies, bosses and shots, in tones chosen from each one's drawings
- `cultist.py`, `effects.py`: the cultist by materials, and the light of the blade and bow
