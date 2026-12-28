# Enemy sprites

All face left; the game turns them around. The pivot is between the feet, or under the body for those that float. Drawn like Kaveri, with fine pixels at 0.6 units each and moving limbs. The characters come from South Indian folklore and myth. None of them is a god.

| Enemy | Height in the game |
|---|---|
| Imp, horned, in glowing clay | 110 |
| Guard, a gatekeeper of a Chola temple in dark granite, with a mace | 195 |
| Spirit, a figure of dust and wind | 200 |
| Cultist, with an eclipse mask and a brass lamp staff | 195 |

Their moves are Idle, Move, Attack, Hit and Defeat. Cultist, Spirit, Nagini, Churel, Nishachara, Maricha and Gandabherunda have no Move: they stand still or float along in Idle.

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

Move is drawn for 200 units a second and plays faster or slower with the enemy, so that its feet don't slide: `DrawnMoveSpeed` in `AEnemyAI` and `SPEED` in `source/figure/speeds.py` must match. Attack is 0.7 seconds long and the shot leaves halfway, at 0.35 seconds. `AttackLeadTime` and `AttackTime` in `AEnemyAI` must match.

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
- `source/figure`: draws all enemies, and the bosses in `../Bosses`, in all their moves
- `source/draw_shots.py`: draws the shots and how they break, as `Shot_Sheet`
- `source/draw_bolts.py`: draws the shots of the characters from level 11 on, as `Bolt_Sheet`

After `draw_shots.py` or `draw_bolts.py`, run `../pixels/match_pixels.py`. It gives the shots the levels' flat tones and violet outline, see `../pixels/README.md`.

## How they are drawn

Canva's image generator drew each character once, with Kaveri's picture as the guide for the look. The scripts take the drawing apart at the joints, bend the limbs softly around their bones and put them together again for every frame. Walks use the same recorded human steps as Kaveri's.

`cd source/figure; python3 build.py` draws everything in about ten minutes on four cores. Name one or more to redraw only those: `python3 build.py imp yaksha` (needs numpy, scipy, pillow, opencv).

| File | What it does |
|---|---|
| `parts/` | bodies, arms, legs and weapons, cut out |
| `drawings/` | whole drawings, of the beasts and of those that `cut.py` takes apart |
| `cut.py` | cuts whole drawings into `parts/` |
| `joints.py` | finds the joints of a leg or an arm |
| `cast.py` | each character's measurements: size, shoulders, hips, neck, weapon |
| `puppet.py` | puts a figure together in a pose |
| `moves.py` | the poses of every move |
| `beast.py`, `beastmoves.py` | the same for the Yalis, Nakra, Makara and the two-headed bird, whose drawing bends in one piece |
| `speeds.py` | works out how fast each walk has to play. Run it after changing a walk |
| `frames.py`, `sheets.py` | draw the frames, and pack them into sheets of 255 colours |
