# Level art

A block is 100 x 100 units, and a pixel of a picture is one unit. Each of the fifty places, the courtyard and the five Sanctums has a sheet, `<Place>_Sheet.png` + `.paper2dsprites`, imported by `../import_to_unreal.py`. The places and their order are in `Level/Private/LevelRegions*.cpp`. A sheet has the same pictures for each place, named `<Place>_<Picture>`:

| Picture | Use |
|---|---|
| Far | Sky and what stands furthest away. Moves with the camera, a little slower |
| Mid | The middle row. Moves at half the speed of the level, and repeats |
| Near | What stands right behind the walkway. Repeats along the level |
| Floor1-5 | Floor and platforms, with their upper side showing. The five make one strip of 500 units, and the game lays them in that order |
| Ground1-5, Wall1-5 | What is under the floor, and the end walls |
| Relic1-5 | One ground block in seven, with a carved lotus or a lamp niche |
| Story1-3 | Three pieces of the story that stand behind the walkway, such as a sealed urn or a chained cloud |
| OpenGate | The gate she came through, at the start of the level after a gate |
| Mass | Dark ground beyond both ends |
| Ledge1-5 | Platforms in the air |
| Pit, Spikes | The back wall of a pit, and spikes in pits and on the floor |
| Blade, Chain | The swinging blade and a link of its chain |
| Crusher | The weight that falls: a studded block. Its top is flat, because she can stand on it |
| Jet, Flame1-4 | The nozzle of a fire jet and its flame |
| Raft, Crumble | Moving platforms and crumbling ledges |
| Mote | The speck that drifts through the air: rain, petals, dust, sparks |
| Spring, SpringOpen, RainBowl, RainBowlEmpty | The hidden lotus and the bowl of a Sanctum. Only on the temple's sheet |
| GateLamp, GateLampLit, DanceStone | Only on the courtyard's sheet |
| PillarTop, PillarMid1, PillarFoot, Post..., TrunkMid1-4, Rope | What holds the platforms up. Each place takes the kind that suits it, in the colour of its own stone: see `Looks` in `LevelSupports.cpp`. Only on the temple's sheet |
| Swing, Bell, Gate, Lamp | A swinging platform, a bell, the gate the bells open, and a hanging lamp. Only on the temple's sheet |
| BreakableWall, Pot, Chest, Door | Only on the temple's sheet; every place uses them. The places with one of the nine gates have a Door of their own, the sealed gate |

Blade, Chain, Crusher, Jet, Flame, Raft and Crumble are only on the temple's sheet too. A picture that a sheet lacks is taken from the temple.

## How they are made

Every place is cut from paintings, so that it matches Kaveri's detail and colours. The paintings were made with Canva's image tool, from the first temple as a reference. `python3 source/draw_level.py [Place ...]` makes the sheets, in about 20 seconds a place. It needs numpy and pillow.

`source/painted/<place>/` holds the paintings of a place. Things stand on plain magenta, which is cut away.

| Painting | What is on it |
|---|---|
| `far.jpg` | The whole background |
| `near.jpg` | Six separate things in a row: the tallest first (a pillar, a tree), then the greatest (a shrine, a house), then four small ones |
| `mid.jpg` | One strip for the middle row. Few places have it: without it the row is built from `near.jpg` (`made_up`) |
| `../tiles/<place>_<place>.jpg` | Six strips: walkway, wall and platform of two places |
| `supports.jpg` | Only the temple has it: pillar, post, trunk, rope, swing, bell, gate and lamp |
| `../lore/*.jpg` | The pieces of the story and the sealed gate, which every place uses in the colour of its own stone |

| File in `source/` | What is in it |
|---|---|
| `places.py` | The order of the levels, the nine gates, the story pieces of each place, and `MOODS`: 17 levels that are another place at night, in a storm, on fire or under the eclipse. These have no paintings of their own |
| `paint_place.py` | Builds any place. `PLACES` says how light, how hazy and how tall each one is; `OTHERS` has the light of the courtyard and the five Sanctums |
| `paint_temple.py` | The temple, the traps, and the things every place uses (pot, chest, door) |
| `paint_kit.py` | Cutting out, sizing, and making strips that repeat without a seam |
| `draw_level.py` | Puts the pictures of a place on its sheet |
| `prompts.py` | The words each painting was asked for with. `python3 prompts.py` lists the paintings that are missing |
| `draw_parts.py`, `pixel_kit.py` | Drawing with large pixels. Only the title screen still uses them |

The maps of the levels are made here too, apart from levels 1, 3 and 4:

| File in `source/` | What is in it |
|---|---|
| `level_routes.py` | The route through each level as a small drawing: halls, climbs, bells, the sealed gate and the door |
| `level_rooms.txt` | Stretches of each place. They become its halls and say which traps it has |
| `draw_maps.py` | Fills each route with climbs, swings, lifts and traps. `python3 draw_maps.py 12` shows level 12, and `--write` writes all maps into the game |

To add a place, put its paintings into `source/painted/`, add a line to `PLACES`, and add its name to `LEVELS`.

Rules:

- What is behind the walkway is darker and bluer (`shade`), so that the floor and Kaveri stand out. The middle row fades into the air.
- The game's camera adds light and saturation, so the pictures look calmer here than in the game.
- No gods in the scenery: a small seated figure in a painting is covered with a lotus (`COVERED`).
- Fire in the scenery is duller than the fire jets, so that nobody takes it for a trap.
- The Spire stands in every open sky, is higher the closer she has come, and the gates she has opened shine blue on it.
- Edges are hard, without half-transparent pixels. The importer relies on that (`tight`).

`reference.png` is the scene that was chosen for the look of the first temple. The bosses and the display still use pieces of it.
