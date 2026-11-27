# Marshmallow demo game

(This is the sample project of the [Marshmallow editor](../../README.md), which used to be this folder's whole repository: the editor is now at the top. Open this folder in the editor to see its levels.)

A small game scene written entirely in Hot Chocolate: a window, 3D graphics, an ECS, fixed-timestep physics, collisions, a scene file and an on-screen HUD. It is the testbed for the engine side of the language (`window`, `graphics`, `ecs`, `gameloop`, `collision`, `physics`, `scene`, `text`, `frametime`).

It builds against the HotChocolate checkout next to it (`../../../HotChocolate`, compiler installed with `./gradlew installDist` there).

```
./gradlew run
```

## Tests

`python tests/run.py` runs everything and exits 1 if anything fails:

* **Unit tests** (`MARSHMALLOW_TESTS=1 ./gradlew run`, `src/main/hc/Tests.hotc`): about a hundred checks of the animation maths (poses, blending, masks, layers, the animator, foot sync), inverse kinematics, cameras, the voxel world, sound zones and every model loader against the files in `assets/models`. A small window opens for a moment (the loaders need a graphics context).
* **Golden pictures** (`python tests/run.py golden`): nine demos run with fixed time and compared to `tests/golden/*.png` (the starter, the model viewer, the showcase, the original game's level, block islands, UI demo and pause menu, Harmonic Foundry's factory and its walking character). A failure writes `tests/out/<name>.png` and `tests/out/<name>_diff.png` (differences in red). After a change you meant to make, `python tests/run.py golden --update` takes new pictures. The pictures are from this machine's graphics card: another card may need its own.
* **Timings of the background loading**: `MARSHMALLOW_BENCH=1 ./gradlew run` (and `BENCH_MODEL=file.glb`, for example from `python tools/make_highpoly.py 400 build/big.glb`, for a big model loaded directly and in the background) prints how long the starting world takes with and without workers and what streaming costs the frame loop. The unit tests check that a world made with workers is the same as one made without (at the start, after moving, after an edit).
* **Frame times** (`python tests/run.py perf`): the starter, showcase and Foundry with vsync off against `tests/perf_baseline.json` (a run may be up to 1.5 times the baseline); `perf --update` takes a new baseline.

Every run of a game by the tests uses a fresh, empty save folder (`MARSHMALLOW_SAVES`, `HF_SAVES`), so a test never reads or changes a real save. Snapshot runs (`ENGINE_SNAPSHOT`) step time evenly (and make the block world without workers) (the engine, the original game's simulation, Foundry's factory clock), so the same picture comes out every run.

## Models

Blockbench (`.bbmodel`, or its glTF export) for low poly and Blender (glTF / glb) for higher poly: see [MODELS.md](MODELS.md). `MODEL=path MARSHMALLOW_STARTER=1 ./gradlew run` is a viewer for a model file (it turns in the middle of the starter and prints what was loaded).

## The engine shell

New games start from `use engine;` (the stdlib `engine` topic): one `Engine` object owns the window, input, frame timing, a 3D camera with lit drawing and post effects, a 2D sprite batch and text, sound (a mixer kept fed for you, sounds placed in the world) and the paper and ink panels, and gives every game the same test hooks (`ENGINE_MUTE=1`, `ENGINE_VSYNC=0`, `ENGINE_AUTOCLOSE=s`, `ENGINE_SNAPSHOT=file.png`, `ENGINE_POST=off`, `ENGINE_STATS=1`).

- **Starter** (`MARSHMALLOW_STARTER=1 ./gradlew run`, `src/main/hc/Starter.hotc`): the smallest whole game on the shell, about 90 lines: walk a box, collect coins, sparks and a ping on pickup, an options panel, shadows from the sun, a glow round each coin, and OBJ and glTF models, textured ones too (trees, a crystal, a painted vase, crates, a lantern in both `.gltf` and `.glb`, an animated windmill, a skinned, swaying tentacle, and a rigged puppet (`puppet.glb`: seven joints, idle, walk, run, jump, dig, place and wave animations) that is the starter's player: it turns to face where it walks (Shift runs) fades smoothly between its animations (with its steps matched to its speed, so the feet do not slide), and its legs bend (knees and ankles) so its feet land on the ground under them: a staircase at the +x side of the arena shows it (`NOIK=1` turns the feet off to compare), and Space waves its right arm over whatever its legs are doing (a masked layer); `python tools/make_models.py` and `python tools/make_gltf.py` and `python tools/make_gltf_anim.py` and `python tools/make_puppet.py` write them) that cast shadows too. Copy it to begin a game.
- **Showcase** (`MARSHMALLOW_SHOWCASE=1 ./gradlew run`, `src/main/hc/Showcase.hotc`): the block world drawn only where the camera looks, 3D particles, post effects (fog, ink outlines, vignette, grain, big pixels: keys 1 to 5), an instanced 2D sprite layer (`MARSHMALLOW_SPRITES=n`, Up / Down) and a 2D particle trail, each part timed on screen.

The original game below (levels, block islands) runs on the shell too: the engine owns its window, input, frame timing, text, panels and sound (the music and the effects are two buses on the engine mixer, set from the Controls screen); the game keeps its own fixed-step simulation, ECS, scene loading and terrain. The picture and auto-close test hooks are the engine's: `ENGINE_SNAPSHOT=file.png` (with `ENGINE_SNAPSHOT_FRAME`), `ENGINE_AUTOCLOSE=s`, `ENGINE_MUTE=1`; the other `MARSHMALLOW_*` hooks below still work.

## Controls

| Key | |
| --- | --- |
| arrow keys or W A S D | walk, relative to the follow camera (Up goes away from it, Right to its right, however you have turned it) |
| Space | jump while standing on something; press it once more in the air for a double jump (one per trip through the air). All of these keys can be changed: Esc, Controls |
| Shift or E | dash: a short fast burst, level, in the direction you last walked (half a second to recharge; one dash per trip through the air). A hit cancels it |
| R | back to the spawn point |
| F / G | floating islands only: dig / build (hold) |
| P (hold) | pause the orbiting ring |
| Enter | after a win: the next level (the first again after the last). Otherwise: start this level over |
| C | switch the camera between following the player and free-fly |
| mouse drag | follow camera: left turns around the player, right zooms. Free-fly: the move keys fly the camera (the player stands still), left looks, right zooms, middle pans |
| Esc | pause menu: Resume, Restart level, Controls, Reset terrain (floating islands), Quit. Choose with Up/Down (or W/S) and Enter, or with the mouse (hover, click). Esc again resumes. The simulation stops while paused |

### Controls screen

Each of Up, Down, Left, Right, Jump, Respawn, Dash, Dig and Build has two key slots (a primary and a secondary; the defaults are the arrows and W A S D). Select a row, pick the slot with Left/Right (or by clicking on it), then press Enter (or click) and press the new key; Esc cancels, Backspace clears the slot. "Look sensitivity" scales the mouse look. "Music volume" and "Effects volume" go from 0 to 10 in steps of one (Left/Right, or click the left or right half of the row; moving the effects volume plays a sample). The choices are saved in `controls.json` when you leave the screen.

## The game

Collect every coin, then stand on the green pad to finish the level. The pad is dim until the last coin is taken. Red boxes are hazards: they patrol back and forth, and touching one knocks you back (and off an edge, if there is one) with a short moment of no control; the hit counter is on the HUD. There are two levels (`assets/level1.json`, `assets/level2.json`, listed in `assets/levels.json`). The score and timer are at the top left; the timer stops when you win.

## Sound

A looping background tune (`assets/music.wav`, restarted with each level, turned down while paused and after a win) and effects: jump (and double jump), dash, landing after a fall, a hit by a hazard, a coin pickup (`beep.wav`) and a win jingle. All of it is placeholder audio generated by `python tools/make_audio.py`; replace any file in `assets/` with a real recording (WAV only) and it is used as is. Volumes are set on the Controls screen.

## Floating islands (work in progress)

`MARSHMALLOW_ISLANDS=1 ./gradlew run` shows an **endless sky of smooth floating islands** instead of the level, with the player starting on the island in the first square of the layout and the usual follow camera: walk, jump, double jump and dash across the smooth ground (a ball around the player is pushed out of the terrain along its surface; walking down slopes keeps you grounded) and between islands, as far as you like. Each 37 by 37 square of the sky has one large island at a slowly drifting height, with a small stepping-stone rock halfway to its neighbours to the east and south, so the next island is always a few jumps away. Only the part around you is kept (`MARSHMALLOW_ISLANDS_RADIUS=n` columns of 16 units, 6 by default): the rest is made from the seed as you come to it, a few columns and meshes a frame, nearest first, and columns left behind are reused. There is a small quest at the start: collect the eight coins on the islands around the first one, then stand on the green pad two islands out to the south-east. **Dig (F) and Build (G)** reshape the ground: hold the key and the golden marker where your view ray meets the ground (from the player along the camera direction; from the camera in free-fly) is dug out or built up as a soft ball, and only the pieces that changed are rebuilt. Dig through an island to make a gap, build to bridge one; the player is pushed out of ground that grows around them. **Your edits are saved**: the game writes `saves/endless_<seed>.json` (only the changed points of the columns you carved, so a few KB) when the pause menu opens, every 15 seconds while you carve, and when the game closes, and the edits are put back as their columns come into range (one file per seed). Pause menu, **Reset terrain** undoes every edit everywhere, saves that, and restarts the level (Restart level and Enter leave the terrain alone). Falling into the void puts you back at the start. `C` switches to the free-fly camera (the move keys fly, fast; left mouse looks, right zooms, middle pans). `MARSHMALLOW_ISLANDS_SEED=n` picks another sky. The default seed and radius come from the `terrain` entity of `assets/islands.json` (the Whisk editor shows and edits that file; the environment variables override it). The ground is a density field (positive inside the rock, negative in the air) worked out from the seed at any point, turned into a smooth mesh by surface nets, and coloured from `assets/palette.png` by the way each bit of surface faces and how high it is: mint frosting on top, a pink tint on the highest islands, peach and cream sides, lavender rock underneath (`python tools/make_palette.py` regenerates it; paint your own to change the look of the whole world). It is built on the stdlib `noise` and `terrain` topics.

## Block islands (the same sky, made of blocks)

`MARSHMALLOW_VOXELS=1 ./gradlew run` is the endless sky of floating islands again, this time **made of blocks** (the stdlib `voxel` topic; same seed and radius
source as the smooth islands). Walk, jump, double jump and dash on the blocks (the player is pushed out of every solid block). **Dig (F)** breaks the block your
view ray (8 units, from the player along the camera direction) points at, outlined in purple, and it goes into your pockets; **Build (G)** puts the chosen block on
the face you are looking at (keys **1 to 6** choose it: grass, dirt, stone, and the ores brassite, resonite and chimeite, found in the stone under the islands),
unless that is where you stand. You start with 20 dirt and 20 stone; the pockets are shown at the bottom. Edits and pockets are saved (`saves/blocks_<seed>.json`:
only the changed blocks per column) when the pause menu opens, every 15 seconds and on exit; **Reset terrain** in the pause menu undoes everything. The corners of the blocks are shaded (ambient occlusion baked into the mesh: creases and steps get soft shadows). The blocks come
from the atlas `assets/blocks.png` (paper and ink: pastel fills with an ink outline, generated by `python tools/make_blocks.py`; replace it with your own art of
the same layout).

## The world

Each level is a scene file (`assets/level1.json`, ...) listing what is in it; `assets/levels.json` lists the files in play order. Starting a level empties the world (`world.clear()`) and loads its file. Each entry names a prefab and its settings: `player`, `orbiter` (a ring of orbiting cubes), `wall` (a box obstacle: `x`, `y`, `z`, `half_x`, `half_y`, `half_z`), `crate` (a grid of falling, bouncing boxes), `coin` (`x`, `y`, `z`: a pickup) `goal` (`x`, `z`, `half_x`, `half_z`, and `y`, the ground height it sits on, -0.5 by default: the finish pad) and `hazard` (`x1`, `z1` to `x2`, `z2`: the two ends it swings between, `y`, `half_x`, `half_y`, `half_z`, `speed`, `phase`: a moving obstacle that knocks the player back). Edit the file and run again.

## Test hooks (environment variables)

| Variable | |
| --- | --- |
| `MARSHMALLOW_ENTITIES=n` | replace the first orbiter entry's count (rings of 64) to see what a heavier scene costs |
| `ENGINE_AUTOCLOSE=s` | close the window by itself after s seconds |
| `ENGINE_SNAPSHOT=file.png` | write the rendered frame as a PNG (from above the scene), at frame 90 or `ENGINE_SNAPSHOT_FRAME` |
| `MARSHMALLOW_AUTOWALK=left\|right\|up\|down`, `MARSHMALLOW_AUTOJUMP=1` | hold an arrow key / Space for the whole run |
| `MARSHMALLOW_FRAME_SLEEP_MS=ms` | pause every frame, to see the simulation keep its pace at a low frame rate |
| `MARSHMALLOW_DEBUG_PLAYER=1` | print the player's position twice a second of simulation |
| `MARSHMALLOW_SCENE=file.json` | play just that scene file |
| `MARSHMALLOW_LEVELS=file.json` | read the level list from another file; `MARSHMALLOW_LEVEL=n` starts at level n |
| `MARSHMALLOW_FOLLOW=1` | use the follow camera in a snapshot run (snapshots default to a fixed view from above) |
| `MARSHMALLOW_AUTOTAPS=1` | tap Space twice (jump, double jump) and then Shift (dash), over and over |
| `MARSHMALLOW_VOXELS=1` | the block version of the islands (see above); `MARSHMALLOW_AUTOCARVE=dig\|build` works there too |
| `MARSHMALLOW_ISLANDS=1`, `MARSHMALLOW_ISLANDS_SEED=n`, `MARSHMALLOW_ISLANDS_RADIUS=n` | show the endless floating islands (see above) |
| `MARSHMALLOW_AUTOFLY=1` | fly the free-fly camera steadily east (to watch the sky stream in) |
| `MARSHMALLOW_AUTOCARVE=dig\|build` | hold the dig / build key for the whole run |
| `MARSHMALLOW_UI=1` | draw the UI toolkit's demo panels over the game (tabs, sliders, buttons; the Audio tab edits the real volumes; PageUp / PageDown scroll a panel) |
| `MARSHMALLOW_MUTE=1` | silence all sound |
| `MARSHMALLOW_AUTOPAUSE_FRAME=n` | press Esc at frame n |
| `MARSHMALLOW_FAKE_MOUSE=x,y`, `MARSHMALLOW_FAKE_CLICK_FRAME=n` | put the menu cursor at x,y (window pixels) and click at frame n |
| `MARSHMALLOW_AUTORESTART_FRAME=n` | press Enter at frame n (next level if the level is won) |

`./gradlew run -PjvmArgsExtra="-Xlog:gc:file=gc.log:time,uptime"` passes extra JVM flags to the game.
