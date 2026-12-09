# {{NAME}}

A game made with Marshmallow. The first game is an empty window and an empty level: draw and play it yourself.

- Open this folder in the Marshmallow editor to make levels, models and animations (`assets/`).
- `./gradlew run` plays it. `./gradlew packageExe` makes a Windows program (`build/package/exe`).
- The code is in `src/main/hc/`: `Main.hotc` shows the first level; the rules of the game go there and in files beside it.
- `assets/components.json` defines the components entities can carry (see the editor's README); `./gradlew` builds against the HotChocolate checkout named in `settings.gradle.kts`.
