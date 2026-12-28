# Sound and music

Everything here is made by code from free sources, in the style of South Indian music. `source/build.py` writes the files, `import_to_unreal.py` brings them into Unreal, which happens by itself when the project opens.

## Music

Each piece has its own melody, written for this game, in a raga (a South Indian scale with its own mood). All of them share the same base note, C sharp, so one piece can fade into another.

| File | Plays | Raga | Leads |
|---|---|---|---|
| Title | On the title screen, in the temple courtyard and in the Monsoon Sanctums | Amritavarshini, which is said to bring rain | Veena and flute |
| Story | While the story scrolls | Amritavarshini | Veena and flute, slowly |
| DryLands | Levels 1 to 10 | Hindolam | Veena, mridangam |
| WaterCountry | Levels 11 to 20 | Suddha Dhanyasi | Veena and flute |
| Hills | Levels 21 to 30 | Malayamarutham | Veena and violin |
| FestivalTown | Levels 31 to 40 | Hamsadhwani | Nadaswaram (temple oboe) and veena |
| Eclipse | Levels 41 to 50 | Shubhapantuvarali | Electric veena and flute |
| Boss | Boss fights | Nattai | Nadaswaram and electric veena |
| LastBoss | Mayasura and Vritra | Shubhapantuvarali | Nadaswaram and electric veena |
| LevelClear | Once, at the end of a level | Amritavarshini | Veena |
| GameOver, Victory | The end screens | Shubhapantuvarali, Amritavarshini | Violin; everyone |

The five level pieces come in two files of the same length. The one ending in `_Fight` has the drums, and the game fades it in while enemies are near. Both start in the same moment and repeat without a gap.

`AKaveriMusicManager` decides what plays, and `AAudioManager` plays the effects by name. The effects use the notes of Amritavarshini. Files ending in `_1`, `_2` and so on are versions of one effect that take turns.

## Changing or adding something

1. Melodies are in `source/tracks.py`, written in sargam (S R G M P D N), and effects in `source/effects.py`.
2. Install what the code needs: `apt install fluidsynth fluid-soundfont-gm sonic-pi-samples` and `pip install numpy scipy numba mido soundfile`.
3. Run `python3 build.py` in `source` for everything, or name what to make again: `python3 build.py Title LotusRing`.
4. A new effect also needs a line in the list at the top of `Source/KaveriMonsoonSpire/Audio/Private/AudioManager.cpp`. Then `AAudioManager::Play(this, TEXT("Name"))` plays it.

To use a recording instead, replace the file here with one of the same name.

## Sources

- Hand drums: recordings of a tabla from Sonic Pi's samples, in the public domain (CC0).
- Winds, violin, bass, guitar and large drums: the FluidR3 sound bank, MIT licence, by Frank Wen.
- Veena, tanpura, bells, ankle bells, ghatam, conch, rain and thunder: calculated, no recordings.
