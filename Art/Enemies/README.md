# Enemy sprites

All face left; the game turns them around. The pivot is between the feet, or at the lowest wisp for the Spirit. All are shown at 0.6 scale, like Kaveri. The characters of levels 11 to 50 come from Indian folklore and myth, and are rebuilt from the first four's drawings and the Yaksha's. None of them is a god.

| Enemy | Height in the game | Moves |
|---|---|---|
| Imp, clay with a fireball | 105 | Idle, Move, Attack, Hit, Defeat |
| Guard, stone with a mace | 198 | Idle, Move, Attack, Hit, Defeat |
| Spirit, dust and smoke | 200 | Idle (also when it floats along), Attack, Hit, Defeat |
| Cultist, with an eclipse mask and a brass lamp staff | 195 | Idle, Attack, Hit, Defeat |

Levels 11 to 50, three kinds for every ten levels (`Enemies/Private/EnemyRoster.cpp` says who lives where):

| Levels | Enemy | What it does |
|---|---|---|
| 11 to 20 | Jala Pishacha, a hungry ghost of the river | walks about and blows three slow bubbles that spread |
| | Naga, a spearman with a serpent's tail and a cobra's hood | slides about and throws a fast, straight spear |
| | Gandabherunda, the bird with two heads | hovers, then dives at her and comes up on the other side |
| 21 to 30 | Nagini, a serpent queen | stands and spits two arcs of venom, one at her and one behind her |
| | Mahisha, a buffalo-headed demon | charges along its floor. Is dizzy if it hits a wall, and stops at ledges |
| | Churel, a restless woman's ghost | drifts after her through walls and breathes a short cone of fire |
| 31 to 40 | Bhuta, a spirit with a drum | each beat runs along the floor to both sides |
| | Yali, the lion of the temple pillars | leaps at her |
| | Kuttichathan, the fire-throwing spirit of Kerala's stories | runs up to her, flares for 0.65 seconds and bursts |
| 41 to 50 | Nishachara, a winged thing of the night | flies over her head and drops burning dust |
| | Maricha, the shape-changer | folds up, comes back on her other side and throws two knives |
| | Raktabija, the demon whose blood grows into more of him | slow. Strikes when near, throws rocks when not, and leaves two Raktabindus, which leap |

Their health, speed, size and shots are in the `Kinds` table in `EnemyAI.cpp`. Call `BecomeType` on one that is spawned in code, and change its numbers after that.

Attack is 0.7 seconds long and the shot leaves halfway, at 0.35 seconds. `AttackLeadTime` and `AttackTime` in `AEnemyAI` must match.

## Shots

| Shot | From | How it flies |
|---|---|---|
| Ember, a lump of burning clay | Imp | in an arc, and bursts where it lands |
| Wheel, a stone chariot wheel | Guard, when she is on the same floor | rolls along the floor and down steps. In a pit, or on raised spikes, it bursts into its rim pieces, spokes and hub (`WheelBreak`) |
| Boulder, a broken temple carving | Guard, when she is higher or lower | in an arc |
| Wisp, a flame of spirit light | Spirit | takes turns: a ring of eight, then three that follow her for two seconds. Passes through walls |
| Eclipse, a black sun with brass rays | Cultist | three in a fan, weaving up and down |
| Leaf, a page of a palm-leaf book | The Archivist | straight |
| Bubble | Jala Pishacha, Nakra, Makara | slow, bobs up and down |
| Harpoon, a spear | Naga, Makara | fast and straight |
| Venom | Nagini | in an arc |
| Flame | Churel and three bosses | straight, for a moment |
| Beat | Bhuta, the Great Yali, Vritra | rolls along the floor like the wheel |
| Knife | Maricha, Mayasura | straight, spinning |
| Dust | Nishachara | falls |
| Fig | Brahmarakshasa | bosses' shots fly straight |
| Root, Pillar | bosses, in an Eruption | breaks out of the floor where `Warn` showed it, passes through walls |

Any shot of Kaveri's that touches one destroys it and flies on. All but the wisp, root and pillar also break on walls. Sizes and movements are in `Combat/Private/EnemyShot.cpp`; anything else that throws them calls `FEnemyShot::Dress` on its `ABullet`. The bosses do, and make them fly straight; `ShotKinds` in `KaveriBosses.cpp` says who throws which.

Shots end just past the edge of the screen, and an ordinary enemy holds its attack until it is on the screen.

- `<Enemy>_Sheet.png` + `.paper2dsprites`: all frames, for Unreal's Paper2D importer
- `Enemy_Animations.json`: frames, speed and looping of each move, read by `../import_to_unreal.py`
- `source/concept_sheet.png`: the picture the Imp, Guard and Spirit are cut from. It was made with Canva's image generator
- `source/draw_cultist.py`: draws the Cultist
- `source/build_enemies.py`: bends the pictures into moves and rebuilds everything here (needs numpy, scipy, pillow). Name one or more enemies to rebuild only those
- `source/draw_shots.py`: draws the shots and how they break, as `Shot_Sheet`
- `source/folklore.py`: rebuilds the characters of levels 11 to 50. Name one or more to rebuild only those
- `source/scales.py`: draws snake bodies, cobra hoods and ornaments, shaded like the drawings they join
- `source/beast_parts.py`: heads, wings, manes, feathers, paws and the drum, drawn the same way
- `source/quads.py`: the four-legged Yali, for the enemy and the boss
- `source/draw_bolts.py`: draws their shots, as `Bolt_Sheet`

`../pixels/match_pixels.py` comes last: it gives the enemies and their shots the levels' flat tones and violet outline. After a rebuild with the scripts above, run it with `FINE=folder`, see `../pixels/README.md`.
