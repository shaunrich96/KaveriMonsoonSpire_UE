# Bigger pixels (work in progress, a sample)

Redraws the characters at the levels' pixel size, 4 x 4 units. `build.py Kaveri Cultist Blade Bow` reads the fine drawings from `origin/main` and writes the sheets. Paths still point at /tmp/t; `film_test.txt` is the test that filmed the sample.

- `px2.py`: Kaveri. Each cell picks a material (hair, skin, silk, gold, light) and a flat tone; her face is put on by hand (`FACE`), where `head.py` found it
- `cu2.py`, `mat.py`: the cultist, with a hand-made mask and lamp. Its Hit frames are not right yet
- `en.py`: a palette from the picture itself, used for the weapons' effects
- Sheets carry `pixels_per_unit` 0.6, so the game's own scale of 0.6 needs no change
- A first import can misplace frames of a new sheet; importing a second time puts them right

Second sample, after "looks too pixellated": 2 x 2 units a pixel, four to each level pixel. `build2.py`, `px3.py` (Kaveri) and `cu3.py` (the cultist, whose Hit frames are right here). It is one commit back.

Third sample, after "still too pixellated": 1 x 1 unit a pixel, sixteen to each level pixel. `build3.py`, `px4.py` (Kaveri), `cu4.py` (the cultist). The sheets in this branch are this one.
