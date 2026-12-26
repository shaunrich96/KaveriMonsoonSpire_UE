# Kaveri's weapons

Each weapon takes shape in light in her hand when she attacks and dissolves afterwards. Each has a light of its own, so that it can be told apart at a glance.

| Weapon | Looks like | Light | Tap | In the air | Hold and let go |
|---|---|---|---|---|---|
| Veena Blade | a blade growing out of a veena's neck: gourd, frets, strings | gold | three strokes, sa ri ga; the third is a thrust with double damage | one wide slash | a sound wave that passes through enemies |
| Thunder Bow | her carved bow | cyan | three arrows | three arrows, knees tucked | the Vajra, a lightning arrow |
| Monsoon Gourd | a glazed water pot with a tassel | teal | three drops that fall and splash | the same | a cloudburst ahead of her |
| Temple Bell | a cast bronze bell on a chain | copper | a slam that throws enemies back and stuns | she drops with the bell and slams | three rings of sound that wipe out enemy shots |
| Lotus Shuriken | a steel-tipped lotus | pink | a throw from each hand in turn; they fly back | the same; in the middle of a somersault, eight in all directions | six lotuses circle her |

All face right; the game turns them around. The pivot of a move is between her feet, and of an effect its middle. Shown at 0.6 scale, like Kaveri.

On the run, the bow, gourd and lotus attacks come in two halves: `BowRun`, `GourdRun`, `LotusRunA` and `LotusRunB` are Kaveri without her legs, and `RunLegs` is her legs alone, so that she keeps her stride while she shoots. `AKaveriCharacter::ShowRunningLegs()` puts them together. The blade and the bell slow her down and are still drawn whole.

Her shots have a short range (`FWeaponData::Range`), fade at the end of it, and never pass the edge of the screen (`ABullet::HasLeftScreen()`). They break pots and breakable walls.

The moment an attack lands and the place the shot leaves from are in `Source/KaveriMonsoonSpire/Combat/Private/WeaponMoves.cpp`, counted in frames of the flipbooks here. If a move gets a different number of frames before it lands, change them there too.

- `<Weapon>_Sheet.png` + `.paper2dsprites`: all frames of a weapon and its icon, for Unreal's Paper2D importer
- `Arsenal_Animations.json`: frames, speed and looping of each move and effect, read by `../import_to_unreal.py`
- `Previews/`: every move as a GIF
- `source/weapon_art.py`: draws the blade, gourd, bell and lotus. The bow comes from Kaveri's own art
- `source/build_weapons.py`: poses Kaveri with them and rebuilds everything here in about 4 minutes (needs numpy, scipy, pillow). Name one or more moves to make only their previews

`../pixels/match_pixels.py` comes last: it gives these pictures the levels' flat tones and violet outline. After a rebuild with the scripts above, run it with `FINE=folder`, see `../pixels/README.md`.
