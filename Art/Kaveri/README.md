# Kaveri sprites

160x144 cells, transparent, facing right (flip horizontally for left). Pivot: x 84, y 138 (between the feet).

| Animation | Frames | FPS | Loops |
|---|---|---|---|
| Idle | 36 | 18 | yes |
| Sprint | 16 | 24 | yes |
| Jump | 36 | 36 | no |
| Attack | 26 | 30 | no |
| Dash | 8 | 30 | no |
| Hurt (played on defeat) | 22 | 20 | no, holds the last frame |
| JumpSummersaultForward, JumpSummersaultBackward | 26 | 30 | no, holds the last frame |
| Walk, Crouch, CrouchWalk, CrouchAttack, Combo, Hit | 20, 24, 20, 26, 44, 10 | 20, 12, 18, 30, 30, 24 | art only: the game has no such moves yet |

She wears one outfit in every move: loose magenta hair, blue top, trousers, embroidered drape and scarf, gold belt and bangles, bare feet. The bow hangs on her back until she shoots.
Attack frames: 0-6 bow off her back and into the front hand, 7-15 draw and shoot (the arrow leaves on 12), 16-25 bow away. Quick repeat shots in the game jump back to frame 8.
Both flips open with a half crouch and push-off (0-6).

Jump frames by phase: start 0-5, rise 6-13, apex 14-19, fall 20-25, land 26-35. Hold rise and fall for as long as she is in the air.
The jump is drawn in place; the character's movement supplies the height (the preview GIF adds an arc to show it).

- `Kaveri_Sheet.png` + `Kaveri_Sheet.paper2dsprites`: all frames, for Unreal's Paper2D sprite sheet importer
- `Kaveri_<Animation>.png`: one strip per animation
- `Frames/`: single frames
- `Preview_*.gif`: previews
- `source/moves_dark.png`, `source/moves_light.png`: the two move sheets her look and poses follow
- `source/figure.png`: the standing figure her head, body and clothes are cut from; `source/reference_full.png` and its `_parts.npz` hold her bow
- `import_to_unreal.py`: imports the sprites and builds the flipbooks (run inside the editor)
- `source/build_kaveri.py`: poses one jointed figure for every frame and rebuilds everything (needs numpy, scipy, pillow). Each move is a function of key poses; `ELBOW` limits how far her elbows bend.

## Getting her into Unreal

1. Build and open the project.
2. **Tools > Execute Python Script**, pick `Art/Kaveri/import_to_unreal.py`. It imports the sheet and makes 17 flipbooks in `Content/Kaveri/Flipbooks`, which `AKaveriCharacter` loads by name.
3. Open a level with a floor and a Player Start, then press Play.

Run the script again whenever the art changes. If you import by hand instead, set the texture's filter to Nearest and compression to UserInterface2D so the pixels stay sharp.
