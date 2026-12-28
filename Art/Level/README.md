# Level art

A block is 100 x 100 units. In the places drawn in code that is 25 x 25 drawn pixels, each a square of 4 x 4 units. Each of the fifty places, the courtyard and the five Sanctums has a sheet, `<Place>_Sheet.png` + `.paper2dsprites`, imported by `../import_to_unreal.py`. The places and their order are in `Level/Private/LevelRegions*.cpp`. A sheet has the same pictures for each place, named `<Place>_<Picture>`:

| Picture | Use |
|---|---|
| Far | Sky and what stands furthest away. Moves with the camera, a little slower |
| Mid | The middle row. Moves at half the speed of the level, and repeats |
| Near | What stands right behind the walkway. Repeats along the level |
| Floor1-3 | Floor and platforms, with their upper side showing. Which one shows depends on where the block stands |
| Ground1-3, Wall1-3 | What is under the floor, and the end walls |
| Relic1-3 | One ground block in seven: a carving, a lamp niche, roots, a buried pot, bones or crystals |
| Story1-3 | Three pieces of the story that stand behind the walkway, such as a sealed urn or a chained cloud |
| OpenGate | The gate she came through, at the start of the level after a gate |
| Mass | Dark ground beyond both ends |
| Ledge1-2 | Platforms in the air |
| Pit, Spikes | The back wall of a pit, and spikes in pits and on the floor |
| Blade, Chain | The swinging blade and a link of its chain |
| Crusher | The weight that falls: a crate of coconuts in the grove, a studded block elsewhere. Its top is flat, because she can stand on it |
| Jet, Flame1-4 | The nozzle of a fire jet and its flame |
| Raft, Crumble | Moving platforms and crumbling ledges |
| Mote | The speck that drifts through the air: rain, petals, dust, sparks |
| Spring, SpringOpen, RainBowl, RainBowlEmpty | The hidden lotus and the bowl of a Sanctum. Only on the temple's sheet |
| GateLamp, GateLampLit, DanceStone | Only on the courtyard's sheet |
| BreakableWall, Pot, Chest, Door | Only on the temple's sheet; every place uses them. The places with one of the nine gates have a Door of their own, the sealed gate |

A picture that a sheet lacks is taken from the temple.

## Painted places

The temple is cut from paintings instead, so that it matches Kaveri's detail. The other places still are as described below.

- `source/painted/<place>/` holds the paintings, made with Canva's image tool from `reference.png`: things stand on plain magenta, which `paint_kit.py` cuts away.
- `source/paint_<place>.py` cuts them up, sizes them (one unit a pixel) and puts the rows together. The numbers in it are places on the paintings. `draw_level.py` uses it for the places in its list `PAINTED`.
- Floor, Ground, Relic, Wall and Ledge have five pictures that make one strip of 500 units, and the game lays them in that order. Rows and strips repeat without a seam (`looped`).
- No gods: a small seated figure in a painting is covered with a lotus (`covered`).
- What is behind the walkway is darker and bluer (`shade`), so the floor and Kaveri stand out.

## How they are made

Every other place is drawn in code, pixel by pixel, at its real pixel size, and enlarged at the very end. `python3 source/draw_level.py [Place ...]` does it in a few seconds for a place. It needs numpy and pillow.

The style is a South Indian take on the bright pixel art of games like Iconoclasts. Its rules:

- All pixels have the same size, PIXEL in `pixel_kit.py`. No blending, no blur, no noise: wear is drawn as single chips, cracks and bricks (`draw_detail.py`).
- A material is a ramp of four or five flat tones. Shadows lean to violet, lights to yellow.
- Light comes from the upper left. Things in the near row have a dark violet outline, never black.
- What she can stand on has the brightest edge on the screen, and what hurts is pale and sharp. The near row is a little greyer (`behind`), the middle row fades into the air (`hazy`), the far row has the fewest tones.
- The game's camera adds light and saturation, so the pictures look calmer here than in the game.

| File in `source/` | What is in it |
|---|---|
| `draw_<place>.py` | A place: its ramps, `near`, `mid` and `far`, and `STYLE`: what its blocks and traps are made of |
| `draw_courtyard.py` | The temple courtyard, with its lamps and the dance stone |
| `draw_sanctum.py` | The five Monsoon Sanctums: one scene of rock, falls and a shrine, with the colours, plants and shrine of each in `SANCTUMS` |
| `draw_moods.py` | The same place at another hour. `MOODS` turns 17 places into levels of their own at night, in a storm, on fire or under the eclipse: other colours, another sky, and lamps, lanterns, fires or water added |
| `draw_lore.py` | The story: the order of the levels, the Spire in the sky, the nine gates and the pieces that stand in each place |
| `draw_detail.py` | Chips, cracks, worn bricks and small leaves on flat faces |
| `draw_blocks.py` | The blocks and the traps. `kind` in a `STYLE` is brick, earth or rock; `grass` gives a floor of grass |
| `draw_props.py` | The pot, the chest, the door, the weak wall, the hidden spring and the rain bowl |
| `draw_parts.py` | Things that more than one place uses: roofs, pillars, shrines, trees, lamps, water, rocks, clouds |
| `pixel_kit.py` | Drawing with whole pixels, ramps, outlines |
| `draw_level.py` | Puts the pictures of a place on its sheet |

`reference.png` is the scene that was chosen for the look of the first temple. The bosses and the display still use pieces of it.

`near` and `mid` repeat, so things at their edge are put with `wrap=True`.
