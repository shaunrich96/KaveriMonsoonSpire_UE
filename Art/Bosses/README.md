# Boss sprites

All face left; the game turns them around. The pivot is on the floor under the body, also for the ones that float. One pixel is 0.9 units in the game.

| Boss | Level | Made from |
|---|---|---|
| Yaksha Gatekeeper, six arms and a crown of fire | 3 | cut out of `../Level/source/reference.png` |
| The Archivist, hidden behind palm leaves, with a stylus | 6 | drawn in code, with the Spirit's hair and arms |
| Eclipse Warden, a cracked stone guard with a black sun | 9 | the Guard, with two more arms |
| Drought Asura, horned, cracked clay on a pillar of dust | 10 | the Yaksha, repainted and rebuilt |

Every boss has the same six moves, at 15 frames a second:

| Move | Used for |
|---|---|
| Idle | standing, floating and walking |
| Strike | MeleeCombo, TeleportStrike |
| Slam | GroundSlam, GroundWave, MeteorRain |
| Cast | Wheel, Shockwave, Lanes and any other shots |
| Rage | a new phase begins |
| Defeat | plays once and stays on its last frame |

Strike, Slam and Cast land on frame 9, which is 0.6 seconds in. `AttackWindupTime` in `AKaveriBoss` must match.

- `<Boss>_Sheet.png` + `.paper2dsprites`: all frames, for Unreal's Paper2D importer
- `Boss_Animations.json`: frames, speed and looping of each move, read by `../import_to_unreal.py`
- `source/cut_yaksha.py`: cuts the Yaksha into parts, `source/yaksha_layers.png`
- `source/build_bosses.py`: bends the parts into moves and rebuilds the sheets (needs numpy, scipy, pillow). Name one or more bosses to rebuild only those
