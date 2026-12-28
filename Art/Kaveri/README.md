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

She wears one outfit in every move: long rose hair, sleeveless blue and gold top, blue trousers with a gold belt and sash, bangles, blue scarf, bare feet. No bindi, no flowers, no quiver: the bow is magic.
Attack frames: 0-2 step in and reach out, 3-6 the bow forms in her hand in cyan light, 7-15 draw and shoot (the arrow leaves on 12), 16-25 the bow dissolves. The game fires on frame 12 too, and quick repeat shots go back to frame 7.
Both flips are one real turn: she crouches (0-2), jumps off with her arms up (3-6), curls up and holds her shins (9-16), opens out and lands on open legs (18-25). The somersault goes forward, the backflip backward.
Her walk and run follow recorded people: `source/figure/motion.json` holds the joint angles of clips 09_01 (run) and 07_01, 35_01 and 08_01 (walk, averaged) of the CMU Graphics Lab Motion Capture Database, mocap.cs.cmu.edu, which is free for any use. The run's stride is 1.22 times longer, so that her feet match `DrawnRunSpeed` in the game.

Jump frames by phase: start 0-5, rise 6-13, apex 14-19, fall 20-25, land 26-35. Hold rise and fall for as long as she is in the air.
The jump is drawn in place; the character's movement supplies the height (the preview GIF adds an arc to show it).

- `Kaveri_Sheet.png` + `Kaveri_Sheet.paper2dsprites`: all frames, for Unreal's Paper2D sprite sheet importer
- `Kaveri_<Animation>.png`: one strip per animation
- `Frames/`: single frames, 400 x 426 with her feet at (210, 411)
- `Preview_*.gif`: previews
- `import_to_unreal.py`: imports the sprites and builds the flipbooks (run inside the editor)
- `source/figure/`: draws her. `build.py` there rebuilds everything here and in `../Weapons`; name one or more moves to make only their strips and previews (needs numpy, scipy, pillow, opencv-python)
  - `parts/`: her head, body, limbs, sash, scarf and bow as large pictures, `stand.png`: the whole of her
  - `rig.py`, `kfig.py`: bend the parts softly and put them together. `kfig.figure()` poses her from a few angles. Each arm turns about one fixed point in the shoulder, each foot about the ankle bone; the parts ending in `i_t` are her far arm, which shows its palm
  - `human.py`, `motion.json`: her walk, run, jump and flips
  - `moves.py`, `idle.py`, `weapons.py`: her own moves, standing, and the weapon moves
- `source/build_kaveri.py`: the older figure, from `source/moves_light.png` and `source/bow_shot.png`. The new one uses its poses and timing and the string and arrow of the bow

## Getting her into Unreal

1. Build and open the project.
2. Unreal runs `Art/Kaveri/import_to_unreal.py` by itself when the project opens. It imports the sheet and makes 18 flipbooks in `Content/Kaveri/Flipbooks`, which `AKaveriCharacter` loads by name.
3. Press Play. The game builds its first level by itself.

When the art changes, it is imported again the next time the project opens. To do it right away, use **Tools > Execute Python Script**. If you import by hand instead, set the texture's filter to Bilinear and compression to UserInterface2D so she stays sharp.
