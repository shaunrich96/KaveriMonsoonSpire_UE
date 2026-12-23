# Kaveri sprites

160x144 cells, transparent, facing right (flip horizontally for left). Pivot: x 84, y 138 (between the feet).

| Animation | Frames | FPS | Loops |
|---|---|---|---|
| Idle | 24 | 12 | yes |
| Sprint | 12 | 20 | yes |
| Jump | 18 | 18 | no |
| Attack | 8 | 20 | no |

Jump frames by phase: start 0-2, rise 3-6, apex 7-9, fall 10-12, land 13-17. Hold or loop rise and fall for as long as she is in the air.
The jump is drawn in place; the character's movement supplies the height (the preview GIF adds an arc to show it).

- `Kaveri_Sheet.png` + `Kaveri_Sheet.paper2dsprites`: all frames, for Unreal's Paper2D sprite sheet importer
- `Kaveri_<Animation>.png`: one strip per animation
- `Frames/`: single frames
- `Preview_*.gif`: previews
- `source/idle_native.png`: the standing portrait at sprite size; idle is animated straight from it
- `source/reference_full.png` + `reference_full_parts.npz`: the bow-shot art and its cut-outs; the attack is animated straight from it
- `source/reference_parts.npz`: outlines and hair cut from the reference art, used by the build script
- `import_to_unreal.py`: imports the sprites and builds the flipbooks (run inside the editor)
- `source/build_kaveri.py`: redraws everything (needs numpy, scipy, pillow). Edit `stand()` (idle), `sprint()`, `jump()` or `SHOTS` (attack) to change poses.

## Getting her into Unreal

1. Build and open the project.
2. **Tools > Execute Python Script**, pick `Art/Kaveri/import_to_unreal.py`. It imports the sheet and makes seven flipbooks in `Content/Kaveri/Flipbooks`, which `AKaveriCharacter` loads by name.
3. Open a level with a floor and a Player Start, then press Play.

Run the script again whenever the art changes. If you import by hand instead, set the texture's filter to Nearest and compression to UserInterface2D so the pixels stay sharp.
