# Boss sprites

All face left; the game turns them around. The pivot is on the floor under the body, also for the ones that float. One pixel is 0.6 units in the game, like Kaveri's.

| Boss | Level | Looks like |
|---|---|---|
| Yaksha Gatekeeper | 3 | a blue gatekeeper with six arms, in the crown of a Theyyam dancer |
| The Archivist | 6 | a floating scholar in a white and blue sari, her face bound in palm-leaf pages |
| Eclipse Warden | 9 | dark stone with violet cracks, a black sun behind his head, and a mace |
| Drought Asura | 10 | horned, cracked clay with fire inside, on a whirl of dust |
| Nakra | 15 | the river's crocodile, with lotus growing on its back |
| Makara | 20 | the river beast of the temple gates, with a trunk and a peacock's tail |
| Vetala | 25 | the spirit of the burial grounds, with torn wings |
| Brahmarakshasa | 30 | a scholar's ghost, grown together with his banyan |
| Kabandha | 35 | headless, with his face in his belly |
| The Great Yali | 40 | a lion with an elephant's trunk |
| Mayasura | 45 | the builder of illusions, in a tall crown |
| Vritra | 50 | the serpent who swallowed the rivers, under a hood of cobras |

None of them is a god. They all have the same moves, at 20 frames a second for the attacks:

| Move | Used for |
|---|---|
| Idle | standing and floating |
| Move | walking. The Archivist, the Asura and the Vetala float and have none |
| Strike | MeleeCombo, TeleportStrike, Charge, Sweep |
| Slam | GroundSlam, GroundWave, MeteorRain, Leap, Eruption |
| Cast | Wheel, Shockwave, Lanes, Summon and any other shots |
| Rage | a new phase begins |
| Defeat | plays once and stays on its last frame |

Strike, Slam and Cast land on frame 12, which is 0.6 seconds in. `AttackWindupTime` in `AKaveriBoss` is that long; a boss with a shorter one plays them faster. Move is drawn for 200 units a second and plays faster or slower with the boss.

- `<Boss>_Sheet.png` + `.paper2dsprites`: all frames, for Unreal's Paper2D importer
- `Boss_Animations.json`: frames, speed and looping of each move, read by `../import_to_unreal.py`
- `../Enemies/source/figure`: draws them, together with the enemies. How is in `../Enemies/README.md`
