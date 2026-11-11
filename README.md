# Marshmallow

A small game scene written entirely in Hot Chocolate: a window, 3D graphics, an ECS, fixed-timestep physics, collisions, a scene file and an on-screen HUD. It is the testbed for the engine side of the language (`window`, `graphics`, `ecs`, `gameloop`, `collision`, `physics`, `scene`, `text`, `frametime`).

It builds against the HotChocolate checkout next to it (`../HotChocolate`, compiler installed with `./gradlew installDist` there).

```
./gradlew run
```

## Controls

| Key | |
| --- | --- |
| arrow keys or W A S D | walk, relative to the follow camera (Up goes away from it, Right to its right, however you have turned it) |
| Space | jump (only while standing on something). All of these keys can be changed: Esc, Controls |
| R | back to the spawn point |
| P (hold) | pause the orbiting ring |
| Enter | after a win: the next level (the first again after the last). Otherwise: start this level over |
| C | switch the camera between following the player and free-fly |
| mouse drag | follow camera: left turns around the player, right zooms. Free-fly: the move keys fly the camera (the player stands still), left looks, right zooms, middle pans |
| Esc | pause menu: Resume, Restart level, Controls, Quit. Choose with Up/Down (or W/S) and Enter, or with the mouse (hover, click). Esc again resumes. The simulation stops while paused |

### Controls screen

Each of Up, Down, Left, Right, Jump and Respawn has two key slots (a primary and a secondary; the defaults are the arrows and W A S D). Select a row, pick the slot with Left/Right (or by clicking on it), then press Enter (or click) and press the new key; Esc cancels, Backspace clears the slot. "Look sensitivity" scales the mouse look. The choices are saved in `controls.json` when you leave the screen.

## The game

Collect every coin, then stand on the green pad to finish the level. The pad is dim until the last coin is taken. Red boxes are hazards: they patrol back and forth, and touching one knocks you back (and off an edge, if there is one) with a short moment of no control; the hit counter is on the HUD. There are two levels (`assets/level1.json`, `assets/level2.json`, listed in `assets/levels.json`). The score and timer are at the top left; the timer stops when you win.

## The world

Each level is a scene file (`assets/level1.json`, ...) listing what is in it; `assets/levels.json` lists the files in play order. Starting a level empties the world (`world.clear()`) and loads its file. Each entry names a prefab and its settings: `player`, `orbiter` (a ring of orbiting cubes), `wall` (a box obstacle: `x`, `y`, `z`, `half_x`, `half_y`, `half_z`), `crate` (a grid of falling, bouncing boxes), `coin` (`x`, `y`, `z`: a pickup) `goal` (`x`, `z`, `half_x`, `half_z`: the finish pad) and `hazard` (`x1`, `z1` to `x2`, `z2`: the two ends it swings between, `y`, `half_x`, `half_y`, `half_z`, `speed`, `phase`: a moving obstacle that knocks the player back). Edit the file and run again.

## Test hooks (environment variables)

| Variable | |
| --- | --- |
| `MARSHMALLOW_ENTITIES=n` | replace the first orbiter entry's count (rings of 64) to see what a heavier scene costs |
| `MARSHMALLOW_AUTOCLOSE=s` | close the window by itself after s seconds |
| `MARSHMALLOW_SNAPSHOT=file.png` | write the rendered frame as a PNG (from above the scene), at frame 90 or `MARSHMALLOW_SNAPSHOT_FRAME` |
| `MARSHMALLOW_AUTOWALK=left\|right\|up\|down`, `MARSHMALLOW_AUTOJUMP=1` | hold an arrow key / Space for the whole run |
| `MARSHMALLOW_FRAME_SLEEP_MS=ms` | pause every frame, to see the simulation keep its pace at a low frame rate |
| `MARSHMALLOW_DEBUG_PLAYER=1` | print the player's position twice a second of simulation |
| `MARSHMALLOW_SCENE=file.json` | play just that scene file |
| `MARSHMALLOW_LEVELS=file.json` | read the level list from another file; `MARSHMALLOW_LEVEL=n` starts at level n |
| `MARSHMALLOW_FOLLOW=1` | use the follow camera in a snapshot run (snapshots default to a fixed view from above) |
| `MARSHMALLOW_AUTOPAUSE_FRAME=n` | press Esc at frame n |
| `MARSHMALLOW_FAKE_MOUSE=x,y`, `MARSHMALLOW_FAKE_CLICK_FRAME=n` | put the menu cursor at x,y (window pixels) and click at frame n |
| `MARSHMALLOW_AUTORESTART_FRAME=n` | press Enter at frame n (next level if the level is won) |

`./gradlew run -PjvmArgsExtra="-Xlog:gc:file=gc.log:time,uptime"` passes extra JVM flags to the game.
