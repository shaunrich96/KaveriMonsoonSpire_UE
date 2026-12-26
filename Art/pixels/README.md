# Bigger pixels (work in progress, a sample)

Redraws the characters at the levels' pixel size, 4 x 4 units. `build.py Kaveri Cultist Blade Bow` reads the fine drawings from `origin/main` and writes the sheets. Paths still point at /tmp/t; `film_test.txt` is the test that filmed the sample.

- `px2.py`: Kaveri. Each cell picks a material (hair, skin, silk, gold, light) and a flat tone; her face is put on by hand (`FACE`), where `head.py` found it
- `cu2.py`, `mat.py`: the cultist, with a hand-made mask and lamp. Its Hit frames are not right yet
- `en.py`: a palette from the picture itself, used for the weapons' effects
- Sheets carry `pixels_per_unit` 0.6, so the game's own scale of 0.6 needs no change
- A first import can misplace frames of a new sheet; importing a second time puts them right
