# Level art

One pixel is one Unreal unit, and a block is 100 x 100. `source/build_level.py` rebuilds the sheet (needs numpy, scipy, pillow). The pillars, gopuram, lamps, vines, parapets, floor edge and door are cut from `source/reference.png`, the scene chosen for the look; the rest is drawn in the same colours. This is level 1; the other nine places are below.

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

## The other nine places, and the traps

`source/build_regions.py [name ...]` paints a sheet for each of `Bazaar`, `Jungle`, `Aqueduct`, `Grove`, `Library`, `Mine`, `Palace`, `Spire` and `Core`, and `TempleTraps_Sheet` with the traps of the temple. A sheet has the same pictures for each place, named `<Place>_<Picture>`:

| Picture | Use |
|---|---|
| Far, Near, Mass, Floor1-3, Ground1-3, Wall1-3 | As above. Near and Far repeat along the level |
| Ledge1-2 | Platforms in the air |
| Pit, Spikes | The back wall of a pit, and spikes in pits and on the floor |
| Blade, Chain | The swinging blade and a link of its chain |
| Crusher | The weight that falls: coconuts in the grove, a book press in the library, a studded block elsewhere |
| Jet, Flame1-4 | The nozzle of a fire jet and its flame |
| Raft, Crumble | Moving platforms and crumbling ledges |
| Mote | The speck that drifts through the air: rain, petals, dust, sparks |

A picture that a sheet lacks is taken from the temple. Colours and materials are in `REGIONS` at the top of the script, the scenery in the function named after each place.
