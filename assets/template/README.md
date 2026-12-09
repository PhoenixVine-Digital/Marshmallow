# {{NAME}}

A game made with Marshmallow.

- Open this folder in the Marshmallow editor to make levels, models and animations (`assets/`).
- `./gradlew run` plays it. `./gradlew packageExe` makes a Windows program (`build/package/exe`).
- The code is in `src/main/hc/`: `Main.hotc` shows the first level; the rules of the game go there and in files beside it.
- `assets/components.json` defines the components entities can carry (see the editor's README); `./gradlew` builds against the HotChocolate checkout named in `settings.gradle.kts`.
- The level has a **patroller** (Add menu, "things that move"): a guard that walks between where it stands and its `x2`/`z2` going round any wall, and chases the player (the green box: arrows / WASD) when it sees them within `sight`, then catches them (back to the start). What it decides is a **behaviour tree** in `Guards.hotc` (attack when next to the player, chase when it sees them, else patrol: the stdlib `behavior` module); the way round walls is the stdlib `nav` module, built in `Main.hotc` from the level's walls. Change the tree, `speed` or `sight` there.
- The camera circles a point that eases after the player (`Follow` and `Orbit` from the `camera` module): hold the right mouse button and drag to turn it, the wheel zooms, and being caught by a guard shakes it (`Shake`).
