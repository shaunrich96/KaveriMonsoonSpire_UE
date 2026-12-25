# Temple level art

One pixel is one Unreal unit, and a block is 100 x 100. `source/build_level.py` rebuilds the sheet (needs numpy, scipy, pillow). The pillars, gopuram, lamps, vines, parapets, floor edge and door are cut from `source/reference.png`, the scene chosen for the look; the rest is drawn in the same colours.

| Sprite | Use |
|---|---|
| Floor1-3 | Floor and platforms. Which one shows depends on where the block stands |
| Ground1-3 | The stone under the floor |
| Wall1-3, BreakableWall | End walls, and walls to break |
| Pot, Chest, Door | Held at the foot |
| Mass | Dark stone beyond both ends |
| Far | Sky, gopurams, palms and a pillared hall across the temple tank. Moves with the camera, a little slower |
| Near | Pillars with a carved roof, brass lamps and vines, and the water that pits open into. Repeats along the level |

`Temple_Sheet.png` + `.paper2dsprites` are imported by `../import_to_unreal.py`.
