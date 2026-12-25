# Temple level art

One pixel is one Unreal unit, and a block is 100 x 100. `source/build_level.py` draws it all and rebuilds the sheet (needs numpy, scipy, pillow).

| Sprite | Use |
|---|---|
| Floor1-3 | Floor and platforms. Which one shows depends on where the block stands |
| Ground1-3 | The stone under the floor |
| Wall1-3, BreakableWall | End walls, and walls to break |
| Pot, Chest, Door | Held at the foot |
| Mass | Dark stone beyond both ends |
| Far | Sky, eclipse and temple towers. Moves with the camera, a little slower |
| Near | Pillars and lamps. Repeats along the level |

`Temple_Sheet.png` + `.paper2dsprites` are imported by `../import_to_unreal.py`.
