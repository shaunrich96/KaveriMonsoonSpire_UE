# Boss sprites

All face left; the game turns them around. The pivot is on the floor under the body, also for the ones that float. One pixel is 0.9 units in the game.

| Boss | Level | Made from |
|---|---|---|
| Yaksha Gatekeeper, six arms and a crown of fire | 3 | cut out of `../Level/source/reference.png` |
| The Archivist, hidden behind palm leaves, with a stylus | 6 | drawn in code, with the Spirit's hair and arms |
| Eclipse Warden, a cracked stone guard with a black sun | 9 | the Guard, with two more arms |
| Drought Asura, horned, cracked clay on a pillar of dust | 10 | the Yaksha, repainted and rebuilt |
| Nakra, the river's crocodile | 15 | drawn in code, with `../Enemies/source/scales.py` and `beast_parts.py` |
| Makara, the river beast with a trunk | 20 | drawn in code the same way |
| Vetala, a spirit that hangs from burial trees | 25 | the Imp, repainted, with drawn wings and hair |
| Brahmarakshasa, a scholar's ghost, bound to his banyan | 30 | the Yaksha, repainted, and a drawn tree |
| Kabandha, headless, with his face in his belly | 35 | the Yaksha, repainted and rebuilt |
| The Great Yali, a lion with an elephant's trunk | 40 | the Yaksha's face on a drawn body |
| Mayasura, the builder of illusions, with three faces | 45 | the Yaksha, repainted, and a drawn wheel |
| Vritra, the serpent who swallowed the rivers | 50 | the Yaksha, repainted, with a snake's body and a hood of seven cobras |

None of them is a god. They all have the same six moves, at 15 frames a second:

| Move | Used for |
|---|---|
| Idle | standing, floating and walking |
| Strike | MeleeCombo, TeleportStrike, Charge, Sweep |
| Slam | GroundSlam, GroundWave, MeteorRain, Leap, Eruption |
| Cast | Wheel, Shockwave, Lanes, Summon and any other shots |
| Rage | a new phase begins |
| Defeat | plays once and stays on its last frame |

Strike, Slam and Cast land on frame 9, which is 0.6 seconds in. `AttackWindupTime` in `AKaveriBoss` is that long; a boss with a shorter one plays them faster.

- `<Boss>_Sheet.png` + `.paper2dsprites`: all frames, for Unreal's Paper2D importer
- `Boss_Animations.json`: frames, speed and looping of each move, read by `../import_to_unreal.py`
- `source/cut_yaksha.py`: cuts the Yaksha into parts, `source/yaksha_layers.png`
- `source/build_bosses.py`: bends the parts into moves and rebuilds the sheets (needs numpy, scipy, pillow). Name one or more bosses to rebuild only those
- `source/folklore_bosses.py`: rebuilds the bosses of levels 15 to 50. Name one or more to rebuild only those

`../pixels/match_pixels.py` comes last: it gives the bosses the levels' flat tones and violet outline. After a rebuild with the scripts above, run it with `FINE=folder`, see `../pixels/README.md`.
