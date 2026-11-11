# Marshmallow

A small game scene written entirely in Hot Chocolate: a window, 3D graphics, an ECS, fixed-timestep physics, collisions, a scene file and an on-screen HUD. It is the testbed for the engine side of the language (`window`, `graphics`, `ecs`, `gameloop`, `collision`, `physics`, `scene`, `text`, `frametime`).

It builds against the HotChocolate checkout next to it (`../HotChocolate`, compiler installed with `./gradlew installDist` there).

```
./gradlew run
```

## Controls

| Key | |
| --- | --- |
| arrow keys | walk |
| Space | jump (only while standing on something) |
| R | back to the spawn point |
| P (hold) | pause the orbiting ring |
| Enter | start over (player and coins back, timer to zero) |
| C | switch the camera between following the player and free-fly |
| mouse drag | follow camera: left turns around the player, right zooms. Free-fly: W A S D move, left looks, right zooms, middle pans |
| Esc | quit |

## The game

Collect every coin, then stand on the green pad to win. The pad is dim until the last coin is taken. The score and timer are at the top left; the timer stops when you win.

## The world

`assets/scene.json` lists what is in it. Each entry names a prefab and its settings: `player`, `orbiter` (a ring of orbiting cubes), `wall` (a box obstacle: `x`, `y`, `z`, `half_x`, `half_y`, `half_z`), `crate` (a grid of falling, bouncing boxes), `coin` (`x`, `y`, `z`: a pickup) and `goal` (`x`, `z`, `half_x`, `half_z`: the finish pad). Edit the file and run again.

## Test hooks (environment variables)

| Variable | |
| --- | --- |
| `MARSHMALLOW_ENTITIES=n` | replace the first orbiter entry's count (rings of 64) to see what a heavier scene costs |
| `MARSHMALLOW_AUTOCLOSE=s` | close the window by itself after s seconds |
| `MARSHMALLOW_SNAPSHOT=file.png` | write the rendered frame as a PNG (from above the scene), at frame 90 or `MARSHMALLOW_SNAPSHOT_FRAME` |
| `MARSHMALLOW_AUTOWALK=left\|right\|up\|down`, `MARSHMALLOW_AUTOJUMP=1` | hold an arrow key / Space for the whole run |
| `MARSHMALLOW_FRAME_SLEEP_MS=ms` | pause every frame, to see the simulation keep its pace at a low frame rate |
| `MARSHMALLOW_DEBUG_PLAYER=1` | print the player's position twice a second of simulation |
| `MARSHMALLOW_SCENE=file.json` | load another scene file instead of `assets/scene.json` |
| `MARSHMALLOW_FOLLOW=1` | use the follow camera in a snapshot run (snapshots default to a fixed view from above) |
| `MARSHMALLOW_AUTORESTART_FRAME=n` | press Enter at frame n |

`./gradlew run -PjvmArgsExtra="-Xlog:gc:file=gc.log:time,uptime"` passes extra JVM flags to the game.
