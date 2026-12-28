# Shots and pickups that go with the levels

Redraws the enemies' shots and the pickups in the levels' style: flat tones, clean areas and a dark violet outline, `(44, 18, 58)`. It is the last step after the scripts that draw them, `../Enemies/source/draw_shots.py`, `../Enemies/source/draw_bolts.py` and the one in `../UI`.

`python3 match_pixels.py` redraws everything; name `Bolt`, `Shot` or `Pickup` to redraw only that (needs numpy, scipy, pillow, scikit-image). It starts from the fine drawings, which git keeps: commit `888d095` is the last with them.

**After changing one with its own `source` script**, run it on the new drawing, once: `FINE=folder python3 match_pixels.py Shot`.

- `match_pixels.py`: goes through the sheets
- `creature.py`: draws in tones chosen from each one's drawings

Kaveri, her weapons, the enemies and the bosses are finer on purpose: the scripts in their `source/figure` folders draw them, and they must not go through this.
