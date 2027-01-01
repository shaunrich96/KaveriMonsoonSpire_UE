# Weather art

One sheet, `Weather_Sheet.png` + `.paper2dsprites`, imported by `../import_to_unreal.py` into `/Game/Weather`. `python3 source/draw_weather.py` makes it in a few seconds and needs numpy and pillow.

`source/clouds.png` is a painting from Canva's image tool: two thunderclouds, two banks of mist and two of dust, in greys. The game gives them the colour of each place. Everything else is drawn by the script: rain, splashes, lightning, lines of wind, sand, ash, sparks, fireflies, bubbles, and leaves, petals, jasmine, palm-leaf pages and burnt scraps, each in the eight steps of a turn.

Which weather a level has, how many sprites it uses and how fast they move is in `Source/KaveriMonsoonSpire/Level/Private/WeatherKinds.cpp`. How it builds up and passes is in `LevelWeather.cpp`.

To add a kind of weather: add it to `EWeather` in `LevelWeather.h`, describe its layers in `Make` in `WeatherKinds.cpp`, and name it in the list of places below that.
