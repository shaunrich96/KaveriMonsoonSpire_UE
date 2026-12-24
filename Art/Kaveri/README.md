# Kaveri sprites

160x144 cells, transparent, facing right (flip horizontally for left). Pivot: x 84, y 138 (between the feet).

| Animation | Frames | FPS | Loops |
|---|---|---|---|
| Idle | 24 | 12 | yes |
| Sprint | 12 | 20 | yes |
| Jump | 18 | 18 | no |
| Attack | 8 | 20 | no |
| Dash | 5 | 20 | no |
| Turn | 3 | 20 | no |
| Hurt | 10 | 14 | no, holds the last frame |
| JumpSummersaultForward | 10 | 20 | no, holds the last frame |
| JumpSummersaultBackward | 10 | 20 | no, holds the last frame |

She is dressed as a temple dancer: blue silks, a crimson pleated fan that opens as her knees part, a jasmine braid, ankle bells and red-tinted toes. Every animation is drawn from the same parts, so the costume always matches.

Jump frames by phase: start 0-2, rise 3-6, apex 7-9, fall 10-12, land 13-17. Hold or loop rise and fall for as long as she is in the air.
The jump is drawn in place; the character's movement supplies the height (the preview GIF adds an arc to show it).

- `Kaveri_Sheet.png` + `Kaveri_Sheet.paper2dsprites`: all frames, for Unreal's Paper2D sprite sheet importer
- `Kaveri_<Animation>.png`: one strip per animation
- `Frames/`: single frames
- `Preview_*.gif`: previews
- `source/`: the reference art and cut-outs that her head, torso, belt, sleeves, quiver and bow come from
- `import_to_unreal.py`: imports the sprites and builds the flipbooks (run inside the editor)
- `source/build_kaveri.py`: redraws everything (needs numpy, scipy, pillow). Edit `idle()`, `sprint()`, `jump()`, `shoot()`, `dash()`, `turn()`, `hurt()` or `summersault()` to change poses; `fan()` and `braid()` draw the costume.

## Getting her into Unreal

1. Build and open the project.
2. **Tools > Execute Python Script**, pick `Art/Kaveri/import_to_unreal.py`. It imports the sheet and makes twelve flipbooks in `Content/Kaveri/Flipbooks`, which `AKaveriCharacter` loads by name.
3. Open a level with a floor and a Player Start, then press Play.

Run the script again whenever the art changes. If you import by hand instead, set the texture's filter to Nearest and compression to UserInterface2D so the pixels stay sharp.
