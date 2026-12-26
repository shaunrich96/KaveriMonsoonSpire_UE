# Kaveri sprites

Drawn in 400x360 cells, transparent, facing right (flip horizontally for left). She is about 293 pixels tall. Pivot: x 210, y 345 (between the feet).

| Animation | Frames | FPS | Loops |
|---|---|---|---|
| Idle | 36 | 18 | yes |
| Sprint | 24 | 30 | yes |
| Jump | 36 | 36 | no |
| Attack | 26 | 30 | no |
| Dash | 8 | 30 | no |
| Hurt (played on defeat) | 73 | 24 | no, holds the last frame |
| JumpSummersaultForward, JumpSummersaultBackward | 26 | 30 | no, holds the last frame |
| Walk, Crouch, CrouchWalk, CrouchAttack, Combo, Hit | 24, 24, 20, 26, 44, 10 | 24, 12, 18, 30, 30, 24 | art only: the game has no such moves yet |
| Impaled (played when she falls into a pit) | 26 | 24 | no, holds the last frame |

She wears one outfit in every move: magenta hair, sleeveless blue and gold top, harem trousers with a gold belt, bangles, scarf, bare feet. No quiver: the bow is magic.
Attack frames: 0-2 step in and reach out, 3-6 the bow forms in her hand in cyan light, 7-15 draw and shoot (the arrow leaves on 12), 16-25 the bow dissolves. The game fires on frame 12 too, and quick repeat shots go back to frame 7.
Both flips open with a half crouch and push-off (0-6), then one turn (6-20) in which she breaks into a swirl of pink, blue and gold pixels and gathers again. The somersault dives forward; the backflip throws her arms up and leans back first.

Jump frames by phase: start 0-5, rise 6-13, apex 14-19, fall 20-25, land 26-35. Hold rise and fall for as long as she is in the air.
The jump is drawn in place; the character's movement supplies the height (the preview GIF adds an arc to show it).

- `Kaveri_Sheet.png` + `Kaveri_Sheet.paper2dsprites`: all frames, for Unreal's Paper2D sprite sheet importer
- `Kaveri_<Animation>.png`: one strip per animation
- `Frames/`: single frames
- `Preview_*.gif`: previews
- `source/moves_light.png`: the hand-drawn move sheet; most poses are its drawings, and the walk, dash, both flips and the crouch shot use its limbs on a jointed figure
- `source/bow_shot.png`: the bow shot picture, for the bow and the two arms that hold and draw it
- `import_to_unreal.py`: imports the sprites and builds the flipbooks (run inside the editor)
- `source/build_kaveri.py`: cuts out the drawings, recolours and enlarges them 1.5 times, bends each one towards the next for the in-between frames, and rebuilds everything here (needs numpy, scipy, pillow; about a minute). `K` is the scale; the source drawings are 195 pixels tall, so a larger original sheet would add more real detail than a larger `K`. `figure()` poses the jointed figure from a few angles.

## Getting her into Unreal

1. Build and open the project.
2. Unreal runs `Art/Kaveri/import_to_unreal.py` by itself when the project opens. It imports the sheet and makes 18 flipbooks in `Content/Kaveri/Flipbooks`, which `AKaveriCharacter` loads by name.
3. Press Play. The game builds its first level by itself.

When the art changes, it is imported again the next time the project opens. To do it right away, use **Tools > Execute Python Script**. If you import by hand instead, set the texture's filter to Bilinear and compression to UserInterface2D so she stays sharp.

`../pixels/match_pixels.py` comes last: it gives her the levels' flat tones and violet outline. After a rebuild with the scripts above, run it with `FINE=folder`, see `../pixels/README.md`.
