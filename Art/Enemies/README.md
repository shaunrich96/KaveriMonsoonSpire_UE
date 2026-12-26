# Enemy sprites

All face left; the game turns them around. The pivot is between the feet, or at the lowest wisp for the Spirit. The first four are shown at 0.6 scale, like Kaveri. The later ones are drawn in flat colours with big pixels, like the levels: one pixel is 4 units, and the sheets are already at their real size.

| Enemy | Height in the game | Moves |
|---|---|---|
| Imp, clay with a fireball | 105 | Idle, Move, Attack, Hit, Defeat |
| Guard, stone with a mace | 198 | Idle, Move, Attack, Hit, Defeat |
| Spirit, dust and smoke | 200 | Idle (also when it floats along), Attack, Hit, Defeat |
| Cultist, with an eclipse mask and a brass lamp staff | 195 | Idle, Attack, Hit, Defeat |

Levels 11 to 50, three kinds for every ten levels (`Enemies/Private/EnemyRoster.cpp` says who lives where):

| Levels | Enemy | What it does |
|---|---|---|
| 11 to 20 | Crab, with a temple lamp for a shell | walks about and blows three slow bubbles that spread |
| | Harpooner, a drowned fisherman | walks about and throws a fast, straight harpoon |
| | Kingfisher, of brass and lacquer | hovers, then dives at her and comes up on the other side |
| 21 to 30 | Cobra | stands and spits two arcs of venom, one at her and one behind her |
| | Boar, overgrown with moss | charges along its floor. Runs dizzy if it hits a wall, and stops at ledges |
| | Ghost | drifts after her through walls and breathes a short cone of fire |
| 31 to 40 | Drummer | each beat runs along the floor to both sides |
| | Yali, of bronze | leaps at her |
| | Lampling, a walking oil lamp | runs up to her, flares for 0.65 seconds and bursts |
| 41 to 50 | Moth | flies over her head and drops burning dust |
| | Puppet, of painted leather | folds up, comes back on her other side and throws two knives |
| | Husk, of dried mud | slow. Punches when near, throws rocks when not, and breaks into two Shards, which leap |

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
| Bubble | Crab, Old Mudjaw, Makara | slow, bobs up and down |
| Harpoon | Harpooner, Makara | fast and straight |
| Venom | Cobra | in an arc |
| Flame | Ghost and three bosses | straight, for a moment |
| Beat | Drummer, the Bronze Yali, the Eclipse Serpent | rolls along the floor like the wheel |
| Knife | Puppet, the Puppet Master | straight, spinning |
| Dust | Moth | falls |
| Fig | Banyan Mother | bosses' shots fly straight |
| Root, Pillar | bosses, in an Eruption | breaks out of the floor where `Warn` showed it, passes through walls |

Any shot of Kaveri's that touches one destroys it and flies on. All but the wisp, root and pillar also break on walls. Sizes and movements are in `Combat/Private/EnemyShot.cpp`; anything else that throws them calls `FEnemyShot::Dress` on its `ABullet`. The bosses do, and make them fly straight; `ShotKinds` in `KaveriBosses.cpp` says who throws which.

Shots end just past the edge of the screen, and an ordinary enemy holds its attack until it is on the screen.

- `<Enemy>_Sheet.png` + `.paper2dsprites`: all frames, for Unreal's Paper2D importer
- `Enemy_Animations.json`: frames, speed and looping of each move, read by `../import_to_unreal.py`
- `source/concept_sheet.png`: the picture the Imp, Guard and Spirit are cut from. It was made with Canva's image generator
- `source/draw_cultist.py`: draws the Cultist
- `source/build_enemies.py`: bends the pictures into moves and rebuilds everything here (needs numpy, scipy, pillow). Name one or more enemies to rebuild only those
- `source/draw_shots.py`: draws the shots and how they break, as `Shot_Sheet`
- `source/figure_kit.py`: what the later drawings are made with: big pixels, few tones, dark outlines, limbs that bend
- `source/draw_beasts.py`: draws the enemies of levels 11 to 50. Name one or more to redraw only those
- `source/draw_bolts.py`: draws their shots, as `Bolt_Sheet`
