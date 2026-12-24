# Kaveri: Monsoon Spire — Unreal Engine 5 Project

A 2D pixel-art Metroidvania bullet-rain game rebuilt in Unreal Engine 5.

## Story

The Drought Asura choked the celestial monsoon behind nine gates atop the Spire of Nine Skies. **Kaveri** — a temple dancer from the Chola coast with brown skin, pink hair, and blue Jasmine-like silks with a gold belt — wields her ancestral Veena-Blade and monsoon chants to climb the spire, restore the rain, and face a major boss every 3 levels.

## Features

| Feature | Description |
|---------|-------------|
| **10 levels** | Extensible level generation — bosses auto every 3rd level, final boss on level 10. |
| **Procedural rooms** | Floor, pits, platforms, breakable walls, secret alcoves with chests, pots, exit doors. |
| **Boss every 3 levels** | Levels 3, 6, 9 + final boss on level 10. Distinct phases and attack patterns. |
| **Bullet-rain combat** | Object-pooled bullets, enemy aimed/radial/burst patterns, player melee + ranged weapons, knockback, invuln frames. |
| **Roguelike replay** | Per-run power-ups, raindrop currency, randomized layouts, hidden sanctum bonus levels. |
| **Hidden treasures** | Breakable walls hide chests; hidden Monsoon Sanctum bonus levels after clears. |
| **Weapon arsenal (5)** | Veena Blade (melee), Thunder Bow (piercing), Monsoon Gourd (spread), Temple Bell (knockback), Lotus Shuriken (dual throws). |
| **Persistent skill tree** | 12 nodes persisted via SaveGame system between runs. |
| **Controller support** | Xbox & PlayStation controllers with Enhanced Input, rumble feedback. |

## Controls

### Keyboard
| Key | Action |
|-----|--------|
| A/D or Left/Right | Move |
| Space / W | Jump |
| Z | Shoot |
| X | Dash |
| 1–5 | Switch weapon |
| S | Open skill tree |
| Esc | Pause |

### Xbox / PlayStation Controller
| Controller Button | Action |
|-------------------|--------|
| Left Stick | Move |
| A (Xbox) / Cross (PS) | Jump |
| B (Xbox) / Circle (PS) | Dash |
| X (Xbox) / Square (PS) | Shoot |
| Right Trigger | Shoot (alt) |
| Right Stick | Aim direction |
| Y (Xbox) / Triangle (PS) | Skill tree |
| Start / Options | Pause |
| D-pad Left/Right | Switch weapon |

## Project Structure

```
KaveriMonsoonSpire_UE/
├── KaveriMonsoonSpire.uproject    # Unreal project file
├── Source/
│   ├── KaveriMonsoonSpire.Build.cs
│   ├── KaveriMonsoonSpire.Target.cs
│   ├── KaveriMonsoonSpireEditor.Target.cs
│   └── KaveriMonsoonSpire/
│       ├── Public/
│       │   ├── KaveriGameMode.h
│       │   ├── KaveriSaveGame.h
│       │   ├── PlayerStats.h
│       │   ├── Player/KaveriCharacter.h
│       │   ├── Player/PowerUp.h
│       │   ├── Combat/WeaponSystem.h
│       │   ├── Combat/Bullet.h
│       │   ├── Enemies/EnemyBase.h
│       │   ├── Enemies/EnemyAI.h
│       │   ├── Enemies/BossBase.h
│       │   ├── Level/LevelGenerator.h
│       │   ├── Level/ItemSpawner.h
│       │   ├── Level/LevelLoader.h
│       │   ├── UI/UIManager.h
│       │   └── UI/SkillTreeUI.h
│       │   └── Audio/AudioManager.h
│       └── Private/
│           ├── (corresponding .cpp files)
│       ├── Player/
│       ├── Combat/
│       ├── Enemies/
│       ├── Level/
│       ├── UI/
│       ├── Save/
│       └── Audio/
├── Config/
│   ├── DefaultInput.ini       # Keyboard + controller bindings
│   └── DefaultGame.ini        # Project settings
├── Content/                   # Import assets here (Paper2D sprites, sounds)
└── README.md
```

## Setup Instructions

### 1. Create the Unreal Project
1. Install **Unreal Engine 5.9+** (or whatever latest version you have access to — adjust `EngineAssociation` in `KaveriMonsoonSpire.uproject` and `Config/DefaultGame.ini` to match your installed version) via the Epic Games Launcher.
2. Copy this entire folder into your Unreal Projects directory (or open directly).
3. Right-click `KaveriMonsoonSpire.uproject` → **Generate Visual Studio project files** (or run `./Setup.sh` on macOS/Linux).
4. Open `KaveriMonsoonSpire.sln` in **Visual Studio 2022** (latest), Rider, or Xcode and build.
5. Launch the project from the Unreal Editor.

### 2. Import Pixel Art Assets
For every sprite imported into `Content/Sprites/`:
- **Texture Type:** Sprite (2D and UI)
- **Sprite Mode:** Single
- **Pixels Per Unit:** 100 (Unreal default) or 16 for true pixel-art scale
- **Filter Mode:** Point (no filter) — critical for crisp pixel art
- **Compression:** None
- **Generate Mip Maps:** Off

Create `Paper2D` Sprite assets from imported textures.

### 3. Create Blueprints
Create Blueprint classes based on these C++ classes:
- `BP_KaveriCharacter` → based on `AKaveriCharacter`
- `BP_Bullet` → based on `ABullet`
- `BP_Enemy_Imp`, `BP_Enemy_Guard`, etc. → based on `AEnemyAI`
- `BP_Boss_Yaksha`, `BP_Boss_Archivist`, etc. → based on `ABossBase`
- `BP_LevelGenerator` → based on `ALevelGenerator`
- `BP_UIManager` → based on `UUIManager` (UMG Widget Blueprint)
- `BP_SkillTreeUI` (optional) → based on `USkillTreeUI` (UMG Widget Blueprint). Without it, the skill tree uses a plain built-in layout
- `BP_PowerUp` → based on `APowerUp`
- `BP_AudioManager` → based on `AAudioManager`

### 4. Input
No input assets are needed. The keys are action and axis mappings in `Config/DefaultInput.ini`, and `AKaveriCharacter::SetupPlayerInputComponent` binds them. When playing inside the editor, Esc stops the session unless you change that editor shortcut.

### 5. Paper2D Setup
- Set the project to **2D** mode (Project Settings → → Enable 2D).
- Use `Paper2D` components for sprites.
- Set up `Paper2D` flipbooks for animations (idle, walk, dash, hurt).

### 6. Audio
Import `.wav` or `.ogg` files into `Content/Audio/` and assign them to `AAudioManager` fields:
- Shoot, Shoot2, Jump, Dash, Hit, EnemyHit, Die, Coin, PowerUp, ChestOpen, BossAlert
- Music: HubMusic, BossMusic, FinalMusic

### 7. Save System
The save system uses `UKaveriSaveGame` with slot name `"KaveriSave"`. `AKaveriGameMode` loads it when a map starts and creates it on the first run. It saves after each skill purchase, when a level is won, and when the map closes or the game quits. Owned skills, raindrops, and max level persist between sessions. To start over, delete `Saved/SaveGames/KaveriSave.sav`.

### 8. Level Flow
In the game map:
1. Place one level generator (`BP_LevelGenerator`) and one `LevelLoader`. Set the map's GameMode Override to `KaveriGameMode` or leave it empty.
2. On the generator, set **Tile Floor Prefab** to a Blueprint with a solid 100 x 100 unit tile, centred on its pivot. Set the breakable wall, pot and chest prefabs the same way.
3. Set **Exit Door Prefab** to a Blueprint with no blocking collision. It is only the picture of a door: the generator detects the player itself.
4. Add up to four bosses to **Boss Classes**, for levels 3, 6, 9 and 10. Give each `AKaveriBoss` Blueprint an idle flipbook, or it is invisible. While the list is empty, the door ends boss levels too.
5. Start a run by calling `LoadLevel(0)` on the level loader, for example from the map's Level Blueprint one tick after BeginPlay.

To check it:
- Raise **Pit Chance** to 1 on the generator. Levels 1 and 2 should have two pits each, two tiles wide. Falling in should show GAME OVER.
- Walk into the door. LEVEL CLEAR should appear, and jump should load the next level after a second.
- On level 3 with a boss set, there should be no pits and the door should do nothing until the boss is dead.
- Win level 10. VICTORY should appear, and jump should start again from level 1 with full health.

## Extending the Game

### Add More Levels
Modify `ALevelGenerator` to add more level definitions, or add new level scenes to the project. Bosses auto-trigger every 3rd level via `(LevelIndex + 1) % 3 == 0`.

### Add New Weapons
1. Add a new entry to the `EWeaponType` enum.
2. Add a new `FWeaponData` in `UWeaponSystem::BeginPlay()`.
3. Add a skill node to unlock it at the end of the list in `USkillTreeUI::GetDefaultSkills()`, and check that skill in `UWeaponSystem::CanUnlockWeapon()`.
4. Handle firing in `UWeaponSystem::TryShoot()`.

### Add New Enemy Types
1. Add to `EEnemyType` enum.
2. Add a behavior case in `AEnemyAI::UpdateAI()`.
3. Create a Blueprint based on `AEnemyAI` with the appropriate settings.

## License

MIT
