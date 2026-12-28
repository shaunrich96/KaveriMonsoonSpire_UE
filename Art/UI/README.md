# On-screen display and pickups

The look is South Indian temple jewellery: red kemp stones set in gold, brass finials, lotuses and carved borders. Kaveri's portrait is cut from `../Kaveri/source/figure/stand.png`, the picture her moves are drawn from; the rest is drawn in code.

| Picture | Use |
|---|---|
| HpSocket, HpStone, HpLost, HpShield, HpLeft, HpRight | Kaveri's health: a jewelled band with one stone for each hit point. Lost stones flash white, and a shield puts blue light around the band |
| BossMid, BossFill, BossLost, BossRest, BossMark, BossEnd | A boss's health. Marks show where its phases begin; the bar is grey while it can't be hurt |
| Portrait, Panel, Plaque, Divider, Button... | Frames for her face, the pause and skill tree screens and the titles |
| Raindrop | The currency: a drop of water worn as a pendant |
| Heal | A tender coconut with a hibiscus. Gives back 2 health |
| RapidFire, SpreadShot, DamageUp, Shield, SpeedUp | Temple coins with arrows, peacock feathers, a flame, a shield and ankle bells. The same coins count down at the upper right while they work |
| Collect | The flash when something is picked up |
| Back, Ledge, Story, Logo | The title screen and the night behind the story. Drawn like the levels, with big flat pixels; the Spire has nine storeys with a shut gate in each. Kaveri, the rain, the dust and the words are added by `KaveriHUDTitle.cpp` |

Pickups are one pixel to an Unreal unit. Screen pieces are made for a window 720 pixels high and stored at twice that size.

`source/build_ui.py` rebuilds the display and pickup sheets (needs numpy, scipy, pillow), `source/draw_title.py` the title sheet (numpy, pillow), and `source/build_font.py` the lettering, `Content/Slate/Fonts/KaveriPixel.ttf` (needs fonttools). `../import_to_unreal.py` imports the sheets; the font is read as it is.

`../pixels/match_pixels.py` comes last: it gives the pickups the levels' flat tones and violet outline. After a rebuild with the scripts above, run it with `FINE=folder`, see `../pixels/README.md`.
