# Enemy sprites

All face left; the game turns them around. The pivot is between the feet, or at the lowest wisp for the Spirit. Shown at 0.6 scale, like Kaveri.

| Enemy | Height in the game | Moves |
|---|---|---|
| Imp, clay with a fireball | 105 | Idle, Move, Attack, Hit, Defeat |
| Guard, stone with a mace | 198 | Idle, Move, Attack, Hit, Defeat |
| Spirit, dust and smoke | 200 | Idle (also when it floats along), Attack, Hit, Defeat |
| Cultist, with an eclipse mask and a brass lamp staff | 195 | Idle, Attack, Hit, Defeat |

Attack is 0.7 seconds long and the shot leaves halfway, at 0.35 seconds. `AttackLeadTime` and `AttackTime` in `AEnemyAI` must match.

- `<Enemy>_Sheet.png` + `.paper2dsprites`: all frames, for Unreal's Paper2D importer
- `Enemy_Animations.json`: frames, speed and looping of each move, read by `../import_to_unreal.py`
- `source/concept_sheet.png`: the picture the Imp, Guard and Spirit are cut from. It was made with Canva's image generator
- `source/draw_cultist.py`: draws the Cultist
- `source/build_enemies.py`: bends the pictures into moves and rebuilds everything here (needs numpy, scipy, pillow). Name one or more enemies to rebuild only those
