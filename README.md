# Kaveri: Monsoon Spire — Unreal Engine 5 Project

A 2D pixel-art Metroidvania bullet-rain game rebuilt in Unreal Engine 5.

## Story

The Drought Asura choked the celestial monsoon behind nine gates atop the Spire of Nine Skies. **Kaveri** — a temple dancer from the Chola coast with brown skin, pink hair, and blue Jasmine-like silks with a gold belt — wields her ancestral Veena-Blade and monsoon chants to climb the spire, restore the rain, and face a major boss every few levels.

## Features

| Feature | Description |
|---------|-------------|
| **Title screen and story** | The game opens on Kaveri before the Spire, with a menu for keys, controller and mouse. Before the first climb the story scrolls away into an eclipse. Jump skips it, and the menu shows it again. |
| **Temple Courtyard** | Every game starts in the courtyard where Kaveri learned to dance. Nothing can hurt her there. A round stone reminds the player of the skill tree, nine lamps show which gates of the Spire she has ever been past, and the door at the end leads to level 1, or to her last checkpoint. After a defeat, jump goes on at once and the skill tree key wakes her in the courtyard. |
| **Checkpoints and lives** | Kaveri has three lives for a climb. A death costs one, and her unspent raindrops, and sends her back to the last checkpoint: level 1, 11, 21, 31 or 41. Losing the last one starts the game anew at level 1. Quitting keeps the checkpoint and the lives. The numbers are `StartingLives` and `LevelsPerCheckpoint` in `Public/KaveriGameMode.h`. |
| **50 levels** | Five groups of ten: the way up the spire, the water country, the hills, the festival town and the lands under the eclipse. Every level is a place with its own look and its own map, which goes up, down and back as well as along. Bells open the sealed gate to its door, and some chambers differ from climb to climb. |
| **Levels in all directions** | Levels 1, 3 and 4 are mazes of chambers on several storeys, from the temple roofs down to flooded halls. A sealed gate opens only when Kaveri has found and rung every bell, and the way there leads over swings, lifts and carts. Some chambers differ from climb to climb, and dead ends hold chests. |
| **Nothing floats** | Every platform in every level stands on pillars, posts or tree trunks, or hangs from a ceiling by chains or ropes. |
| **A story in the scenery** | The Spire stands in the sky of every open level, grows as she comes closer, and lights up gate by gate. The nine gates are at the ends of level 10 and of every fifth level after it. Along the way stand sealed urns of stolen water, chained rain clouds, dry wells, eclipse altars and carvings of the dancers before her, and each level opens with its name and a line of its story. |
| **Weather** | Every level has weather that suits it. It builds up, rages for a while and passes, then the next kind comes: storms with lightning in the jungle, dust over the dry lands, mist in the hills, petals over the festival town, embers in the foundry, thunder without rain under the eclipse. It is only to look at: it never touches or slows Kaveri. See [Art/Weather](Art/Weather/README.md). |
| **Rising difficulty** | Each level is a step harder than the last: more and tougher enemies, quicker shots and traps, stronger bosses, and more raindrops to spend. The numbers are in `Level/Private/LevelDifficulty.cpp`. |
| **Pits and traps** | Spiked pits, spikes that come and go, swinging blades, fire jets, falling weights she can stand on, rafts, lifts and crumbling ledges. A pit kills her outright. |
| **Bosses** | On levels 3, 6, 9 and 10, then on every fifth level. The door stays shut until the boss is beaten. Yaksha Gatekeeper, The Archivist, Eclipse Warden and Drought Asura guard the first ten, and eight beings of Indian myth the rest: Nakra, Makara, Vetala, Brahmarakshasa, Kabandha, the Great Yali, Mayasura and Vritra. Each has its own attacks in four phases. |
| **Enemies** | Imps and Guards patrol and stop to shoot, Spirits float and shoot in all directions, Cultists stand still and shoot in bursts. Touching one hurts. After level 10 every ten levels have three kinds of their own from Indian folklore, listed in [Art/Enemies](Art/Enemies/README.md). |
| **Weapon arsenal (3)** | Veena Blade, Thunder Bow, Lotus Shuriken. Each has its own ground, air and held attack, see [Art/Weapons](Art/Weapons/README.md). Skills unlock all but the first. |
| **Switch strike** | The first attack within a second of switching weapons is faster and does 1 more damage. Switching also cuts the old attack short. |
| **Power-ups** | From chests and sometimes from beaten enemies: heal, rapid fire, spread shot, damage, shield, speed. Pots drop raindrops. |
| **Hidden Monsoon Sanctums** | Every stretch of five levels hides a stone lotus behind a weak wall high up, in another level after each death and in each new game. Touching it opens a Sanctum once the level is won: a short, peaceful place where it still rains, with raindrops to collect, a chest and a bowl that gives back all her health. There are five, one for each ten levels. |
| **Persistent skill tree** | 12 skills, bought with raindrops and kept for good. Every death costs the raindrops she hasn't spent, but no skills. |
| **Sound and music** | South Indian music written for the game: veena, flute, nadaswaram, violin and hand drums, each piece in a raga of its own. Every group of ten levels has its music, and the drums join in when enemies are near. Bosses, the title, the story and the end screens have theirs, and each move, weapon, enemy shot and trap has a sound. See [Art/Sound](Art/Sound/README.md). |
| **Controller support** | Xbox and PlayStation controllers. |


## Controls

### Keyboard
| Key | Action |
|-----|--------|
| A/D or Left/Right | Move |
| Space / W | Jump. Again in the air for a higher second jump |
| S / Left Ctrl | Crouch |
| Left click (or Z) | Attack; hold and let go for the weapon's special |
| Left Shift (or X) | Dash, once until she touches the ground again. It breaks walls and pots. Hold to sprint |
| 1–5 | Pick a weapon |
| Q / E | Previous / next weapon |
| T | Open skill tree |
| Esc | Pause |

### Xbox / PlayStation Controller
| Controller Button | Action |
|-------------------|--------|
| Left Stick | Move. Down to crouch |
| A (Xbox) / Cross (PS) | Jump |
| B (Xbox) / Circle (PS) | Dash. Hold to sprint |
| X (Xbox) / Square (PS) | Attack; hold and let go for the special |
| Right Trigger | Attack (alt) |
| Right Stick | Aim direction |
| Y (Xbox) / Triangle (PS) | Skill tree |
| Start / Options | Pause |
| LB / RB (Xbox), L1 / R1 (PS), or D-pad Left/Right | Previous / next weapon |

## Project Structure

```
KaveriMonsoonSpire_UE/
├── KaveriMonsoonSpire.uproject
├── Source/KaveriMonsoonSpire/     # One folder per area, each with Public/ and Private/
│   ├── Public/, Private/          # Game mode, saving, player stats, placeholder shapes
│   ├── Private/Tests/             # Tests that play the game with real key presses
│   ├── Player/                    # Kaveri and power-ups
│   ├── Combat/                    # Weapons and bullets
│   ├── Enemies/                   # Enemies and bosses
│   ├── Level/                     # Level generator, tiles, level loader, item drops
│   ├── UI/                        # On-screen health and messages, skill tree
│   └── Audio/                     # Plays the sound effects and the music
├── Config/                        # Start map, key bindings, project settings
├── Art/                           # Sprites, sounds and music, and the scripts that make and import them
├── Content/Python/                # Imports the art and the sounds when the project opens
└── .github/workflows/             # Online Unreal build and play tests
```

## Setup Instructions

### 1. Open and play
1. Install **Unreal Engine 5.9** from the Epic Games Launcher, and Xcode (Mac) or Visual Studio 2022 (Windows).
2. Open `KaveriMonsoonSpire.uproject` and let Unreal build the missing modules.
3. The first time, wait while Unreal imports the art and the sounds by itself, which takes several minutes. It happens again only when the art changes, see `Content/Python/init_unreal.py`. If characters are invisible or plain shapes, it didn't finish: **Window > Output Log** says why, and opening the project again retries. To run it by hand, use **Tools > Execute Python Script** with `Art/Kaveri/import_to_unreal.py`, then `Art/import_to_unreal.py` and `Art/Sound/import_to_unreal.py`.
4. Press Play. The project opens Unreal's empty `Entry` map, and `AKaveriGameMode` shows the title screen and builds level 1 in it. No maps or Blueprints are needed. With `-SkipTitle` on the command line the game goes straight to level 1 or the last checkpoint.

### 2. Automatic build and tests
Each pull request is compiled, and its play tests run, by `.github/workflows/unreal-build.yml`. It needs the repository secret `EPIC_GHCR_TOKEN`, as explained at the top of that file. To run the tests yourself:

```
UnrealEditor KaveriMonsoonSpire.uproject /Engine/Maps/Entry -game -nullrhi -ExecCmds="Automation RunTests Kaveri.Play;Quit"
```

### 3. Replace the plain shapes, or the built-in art
Make a Blueprint from the C++ class, give it a sprite, flipbook or mesh, and set it in the place named here. The plain shape of an enemy, boss or pickup disappears once the Blueprint has a picture of its own.

| Blueprint based on | Set it in |
|---|---|
| `AEnemyAI` (pick its Enemy Type) | **Enemy Classes** on the level generator |
| `AKaveriBoss`, or a boss in `KaveriBosses.h` | **Boss Classes** on the level generator, one for each of levels 3, 6, 9 and 10 |
| `ALevelTile`, or any actor with a solid 100 x 100 unit tile centred on its pivot | **Tile Floor Prefab** and **Tile Wall Prefab** on the level generator |
| `ALevelLedge`, or any tile as above | **Ledge Prefab** on the level generator, for platforms in the air |
| `ABreakableWall`, `APot`, `AChest`, `AExitDoor` | the prefab of the same name on the level generator |
| `APowerUp` (pick its Power Up Type) | the prefabs on an `ItemSpawner` |
| `ABullet` | **Bullet Class** of a weapon, or **Enemy Bullet Class** of an enemy |

To use them you need a map of your own, because the empty map always gets the built-in ones: see Level Flow below.

### 4. Input
No input assets are needed. The keys are action and axis mappings in `Config/DefaultInput.ini`, and `AKaveriCharacter::SetupPlayerInputComponent` binds them. When playing inside the editor, Esc stops the session unless you change that editor shortcut.

### 5. Audio
Nothing has to be set up. `AKaveriGameMode` places an `AAudioManager` for the effects and an `AKaveriMusicManager` for the music in every map. To set how loud either is, place your own in a map and change **Sound Volume** or **Music Volume**. How the sounds are made, and how to change or add one, is in [Art/Sound](Art/Sound/README.md).

### 6. Save System
The save system uses `UKaveriSaveGame` with slot name `"KaveriSave"`. `AKaveriGameMode` loads it when a map starts and creates it on the first run. It saves after each skill purchase, when a level is won, and when the map closes or the game quits. Owned skills, raindrops, max level, the checkpoint and the lives left persist between sessions. To start over, delete `Saved/SaveGames/KaveriSave.sav`.

### 7. Level Flow
To make a map of your own instead of using the empty one:
1. Place a Player Start, a light, one `LevelGenerator` and one `LevelLoader`. Leave the map's GameMode Override empty or set it to `KaveriGameMode`.
2. Set the Blueprints from step 3 on the generator. **Exit Door Prefab** is only the picture of a door: the generator detects the player itself, so it needs no collision. With **Boss Classes** empty, the door ends boss levels too.
3. Start a run by calling `LoadLevel(0)` on the level loader, for example from the map's Level Blueprint one tick after BeginPlay.
4. Set the map as **Game Default Map** in Project Settings > Maps & Modes.

To check it:
- Fall into a pit. She should be impaled on the spikes and GAME OVER should appear, however much health she had.
- Let a falling weight drop, then jump on it. It should be solid and lift her as it goes back up.
- Ring every bell in a level. The sealed gate should open.
- Walk into the door. LEVEL CLEAR should appear, and jump should load the next level after a second.
- On level 3 the last stretch should be flat, without pits or traps, and the door should do nothing until the boss is dead.
- Win level 50. VICTORY should appear, and jump should lead to the temple courtyard with full health.


## Making setup.exe

On a Windows PC with Unreal Engine 5.9 and Visual Studio's **Desktop development with C++**, and 20 GB free:

1. Put the project in a folder with a short path, such as `C:\Kaveri`, and close Unreal.
2. Double-click `Make setup.bat` and press Enter. It builds the game, imports the art and the sounds if they are missing, packages the game and makes `setup.exe` in the project folder. If [Inno Setup](https://jrsoftware.org/isinfo.php), a free program that makes installers, is missing, it installs that first.

If it stops, it says why, and its logs are in `Saved/MakeSetup`. Players only need `setup.exe`. It isn't signed, so Windows warns about an unknown publisher: **More info > Run anyway**.

## Extending the Game

### Change the Story
The text is at the top of `Source/KaveriMonsoonSpire/UI/Private/KaveriHUDTitle.cpp`. Lines are broken by themselves, and the scrolling takes as long as the text needs. The letters are capitals only.

### Change a Level's Layout
Each level has a map: a plan of chambers, 20 blocks long and 10 high, each with one or more drawings in text. `FLevelMap` in `LevelRegions.h` lists the marks. One jump rises three blocks and two rise six. What holds the platforms up is worked out from the drawing in `LevelSupports.cpp`.

- Levels 1, 3 and 4 are drawn by hand in `Source/KaveriMonsoonSpire/Level/Private/LevelMaps.cpp`.
- The others are in `LevelMapsDry.cpp` to `LevelMapsEclipse.cpp`. `Art/Level/source/draw_maps.py` draws them from the routes in `level_routes.py`, see `Art/Level/README.md`.

Three tests find their own way through the maps with the real keys. `Kaveri.Play.MapsCanBeClimbed` fails if there is a place she could never get out of or a way around the gate. `Kaveri.Play.EveryLevelCanBeCrossed` and `Kaveri.Play.LaterLevelsCanBeCrossed` play every level from start to door.

### Change the Courtyard or a Sanctum
Their rooms and lines are in `Source/KaveriMonsoonSpire/Level/Private/LevelRegionsBeside.cpp`, drawn with the same marks. What the stone, the lamps, the spring and the bowl do is in `LevelShrines.cpp`. How many levels share one spring is `LevelsPerSanctum` in `KaveriGameMode.h`.

### Change a Level's Story
The line under each level's name is in `Source/KaveriMonsoonSpire/Level/Private/LevelStories.cpp`, at most 76 letters. Which three story pieces stand in a level is in `STORIES` in `Art/Level/source/places.py`.

### Add More Levels
Raise **Total Levels** on `AKaveriGameMode`. Every 3rd level and the last one are boss levels, see `ALevelGenerator::IsBossLevel()`.

### Add New Weapons
1. Add a new entry to the `EWeaponType` enum.
2. Add a new `FWeaponData` in `UWeaponSystem::BeginPlay()`.
3. Add a skill node to unlock it at the end of the list in `USkillTreeUI::GetDefaultSkills()`, and check that skill in `UWeaponSystem::CanUnlockWeapon()`.
4. Give it moves in `FWeaponMove::Pick()`. A new kind of attack is a new `EMoveEffect`, handled in `UWeaponSystem::Strike()`.
5. Draw it in `Art/Weapons/source` and add its name to `UWeaponSystem::GetArtName()`.

### Add New Enemy Types
1. Add to `EEnemyType` enum.
2. Add a behavior case in `AEnemyAI::UpdateAI()`.
3. Give it a colour in `AEnemyAI::GetPlaceholderColor()`, or make a Blueprint with art and add it to **Enemy Classes**. For moves like the others have, name its flipbooks in the `AEnemyAI` constructor.

## License

MIT
