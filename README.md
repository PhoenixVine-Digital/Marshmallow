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
| W A S D, mouse drag | fly the camera (left button looks, right zooms, middle pans) |
| Esc | quit |

## The world

`assets/scene.json` lists what is in it. Each entry names a prefab and its settings: `player`, `orbiter` (a ring of orbiting cubes), `wall` (a box obstacle: `x`, `y`, `z`, `half_x`, `half_y`, `half_z`) and `crate` (a grid of falling, bouncing boxes). Edit the file and run again.

## Test hooks (environment variables)

| Variable | |
| --- | --- |
| `MARSHMALLOW_ENTITIES=n` | replace the first orbiter entry's count (rings of 64) to see what a heavier scene costs |
| `MARSHMALLOW_AUTOCLOSE=s` | close the window by itself after s seconds |
| `MARSHMALLOW_SNAPSHOT=file.png` | write the rendered frame as a PNG (from above the scene), at frame 90 or `MARSHMALLOW_SNAPSHOT_FRAME` |
| `MARSHMALLOW_AUTOWALK=left\|right\|up\|down`, `MARSHMALLOW_AUTOJUMP=1` | hold an arrow key / Space for the whole run |
| `MARSHMALLOW_FRAME_SLEEP_MS=ms` | pause every frame, to see the simulation keep its pace at a low frame rate |
| `MARSHMALLOW_DEBUG_PLAYER=1` | print the player's position twice a second of simulation |

`./gradlew run -PjvmArgsExtra="-Xlog:gc:file=gc.log:time,uptime"` passes extra JVM flags to the game.
