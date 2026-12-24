# Kaveri sprites

160x144 cells, transparent, facing right (flip horizontally for left). Pivot: x 84, y 138 (between the feet).

| Animation | Frames | FPS | Loops |
|---|---|---|---|
| Idle | 24 | 12 | yes |
| Sprint | 7 | 14 | yes |
| Jump | 9 | 18 | no |
| Attack | 6 | 18 | no |
| Dash | 5 | 20 | no |
| Hurt (played on defeat) | 8 | 10 | no, holds the last frame |
| JumpSummersaultForward, JumpSummersaultBackward | 10 | 20 | no, holds the last frame |
| Walk, Crouch, CrouchWalk, CrouchAttack, Combo, Hit | 8, 6, 6, 5, 12, 3 | | art only: the game has no such moves yet |

She wears one outfit in every move: loose magenta hair, blue top, trousers, embroidered drape and scarf, gold belt and bangles, bare feet. The bow is only out when she shoots.

Jump frames by phase: start 0-1, rise 2, apex 3, fall 4, land 5-8. Hold rise and fall for as long as she is in the air.
The jump is drawn in place; the character's movement supplies the height (the preview GIF adds an arc to show it).

- `Kaveri_Sheet.png` + `Kaveri_Sheet.paper2dsprites`: all frames, for Unreal's Paper2D sprite sheet importer
- `Kaveri_<Animation>.png`: one strip per animation
- `Frames/`: single frames
- `Preview_*.gif`: previews
- `source/moves_dark.png`, `source/moves_light.png`: the two move sheets the poses are lifted from; `source/cut_sheets.py` says where each row is
- `import_to_unreal.py`: imports the sprites and builds the flipbooks (run inside the editor)
- `source/build_kaveri.py`: rebuilds everything (needs numpy, scipy, pillow). `LOOK` sets her colours, `SIZE` evens out the rows, `animations()` picks the frames for each move.

## Getting her into Unreal

1. Build and open the project.
2. **Tools > Execute Python Script**, pick `Art/Kaveri/import_to_unreal.py`. It imports the sheet and makes 17 flipbooks in `Content/Kaveri/Flipbooks`, which `AKaveriCharacter` loads by name.
3. Open a level with a floor and a Player Start, then press Play.

Run the script again whenever the art changes. If you import by hand instead, set the texture's filter to Nearest and compression to UserInterface2D so the pixels stay sharp.
