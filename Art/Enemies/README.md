# Enemy sprites

All face left; the game turns them around. The pivot is between the feet, or at the lowest wisp for the Spirit. Shown at 0.6 scale, like Kaveri.

| Enemy | Height in the game | Moves |
|---|---|---|
| Imp, clay with a fireball | 105 | Idle, Move, Attack, Hit, Defeat |
| Guard, stone with a mace | 198 | Idle, Move, Attack, Hit, Defeat |
| Spirit, dust and smoke | 200 | Idle (also when it floats along), Attack, Hit, Defeat |
| Cultist, with an eclipse mask and a brass lamp staff | 195 | Idle, Attack, Hit, Defeat |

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

Any shot of Kaveri's that touches one destroys it and flies on. All but the wisp also break on walls. Sizes and movements are in `Combat/Private/EnemyShot.cpp`; anything else that throws them calls `FEnemyShot::Dress` on its `ABullet`. The bosses do, and make them fly straight; `ShotKinds` in `KaveriBosses.cpp` says who throws which.

Shots end just past the edge of the screen, and an ordinary enemy holds its attack until it is on the screen.

- `<Enemy>_Sheet.png` + `.paper2dsprites`: all frames, for Unreal's Paper2D importer
- `Enemy_Animations.json`: frames, speed and looping of each move, read by `../import_to_unreal.py`
- `source/concept_sheet.png`: the picture the Imp, Guard and Spirit are cut from. It was made with Canva's image generator
- `source/draw_cultist.py`: draws the Cultist
- `source/build_enemies.py`: bends the pictures into moves and rebuilds everything here (needs numpy, scipy, pillow). Name one or more enemies to rebuild only those
- `source/draw_shots.py`: draws the shots and how they break, as `Shot_Sheet`
