# {{NAME}}

A game made with Marshmallow. The first game is a flat, top-down 2D view of the level (an entity's x across, its z down).

- Open this folder in the Marshmallow editor to make levels, models and animations (`assets/`).
- `./gradlew run` plays it. `./gradlew packageExe` makes a Windows program (`build/package/exe`).
- The code is in `src/main/hc/`: `Main.hotc` shows the first level; the rules of the game go there and in files beside it.
- `assets/components.json` defines the components entities can carry (see the editor's README); `./gradlew` builds against the HotChocolate checkout named in `settings.gradle.kts`.
- The ground is a **tilemap**: `assets/map1.txt` (one character a tile: `#` wall, `1` to `9` other tiles, anything else empty) placed by the `tilemap` entity of the level, whose `map` field names the file. The player slides along walls and water (tiles 1 and 2); colours and which tiles are solid are in `Main.hotc`. Edit the text file in any editor and play again.
- The camera eases after the player (`Follow` from the `camera` module), stays inside the map and shakes a little when something is picked up (`Shake`). Touching a **pickup** puts its `item` in the bag (`Container` from `inventory`) and it grows back after its `respawn` seconds (`Timers` from `timer`; 0 never). A **sign** shows its `text` when you walk close: `text` is a key in `assets/text.json`, so the words live outside the code and can be translated (`Locale` from `locale`).
