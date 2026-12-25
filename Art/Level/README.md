# Level art

One pixel is one Unreal unit, and a block is 100 x 100. Each of the ten places has a sheet, `<Place>_Sheet.png` + `.paper2dsprites`, imported by `../import_to_unreal.py`: `Temple`, `Bazaar`, `Jungle`, `Aqueduct`, `Grove`, `Library`, `Mine`, `Palace`, `Spire` and `Core`. A sheet has the same pictures for each place, named `<Place>_<Picture>`:

| Picture | Use |
|---|---|
| Far | Sky and what stands furthest away. Moves with the camera, a little slower |
| Mid | The middle row. Moves at half the speed of the level, and repeats |
| Near | What stands right behind the walkway. Repeats along the level |
| Floor1-3 | Floor and platforms, with their upper side showing. Which one shows depends on where the block stands |
| Ground1-3, Wall1-3 | What is under the floor, and the end walls |
| Mass | Dark ground beyond both ends |
| Ledge1-2 | Platforms in the air |
| Pit, Spikes | The back wall of a pit, and spikes in pits and on the floor |
| Blade, Chain | The swinging blade and a link of its chain |
| Crusher | The weight that falls: a crate of coconuts in the grove, a book press in the library, a studded block elsewhere. Its top is flat, because she can stand on it |
| Jet, Flame1-4 | The nozzle of a fire jet and its flame |
| Raft, Crumble | Moving platforms and crumbling ledges |
| Mote | The speck that drifts through the air: rain, petals, dust, sparks |
| BreakableWall, Pot, Chest, Door | Only on the temple's sheet; every place uses them |

A picture that a sheet lacks is taken from the temple.

## How they are made

The scenery is modelled in 3D with Blender's Python module, rendered with light and shadow from slightly above, and then turned into pixel art: few colours, hard clusters, and dark outlines where one thing stands in front of another. `source/build_level.py [place ...]` does all of it and takes about three minutes for a place. It needs `pip install bpy numpy scipy pillow` and nothing else; Blender itself doesn't have to be installed.

| File in `source/` | What is in it |
|---|---|
| `model_<place>.py` | The scenes `near`, `mid` and `far` of a place, its materials, and `STYLE`: what its blocks and traps are made of |
| `model_blocks.py` | The blocks and the traps, in the kinds that a `STYLE` can choose |
| `model_parts.py` | Things that more than one place uses: houses, pillars, trees, water, rocks, lamps |
| `model_kit.py` | Materials, simple shapes, lights and the camera |
| `pixel_art.py` | From a rendered picture to pixel art |
| `build_level.py` | Puts the layers together. `PLACES` has the sky and the colour of the air of each place |
| `props.py` | The few pictures that are drawn or cut from `reference.png`: weak wall, pot, chest, door, flames, specks |

Things at the edge of `near` and `mid` go through `around()`, so that both edges show the same and the picture can repeat.
