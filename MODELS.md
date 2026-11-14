# Making models for the engine: Blockbench (low poly) and Blender (higher poly)

The stdlib `model` topic loads `.bbmodel` (Blockbench), `.glb` and `.gltf` (Blender, Blockbench and most other tools) and `.obj`:

```
use model;
let robot = model_load("assets/models/robot.bbmodel");     // or .glb, .gltf, .obj
if !robot.ok { print("could not load it"); }
...
eng.draw_model(&robot, x, y, z, 2.0f, yaw, 1.0f, 1.0f, 1.0f);      // 2 units tall, standing on y, turned by yaw
```

To look at a model before using it in a game, use the viewer in the starter:

```
MODEL=assets/models/robot.bbmodel MODEL_HEIGHT=3 MARSHMALLOW_STARTER=1 ./gradlew run
```

It shows the model turning in the middle of the arena (playing its first animation, if it has one) and prints what the loader found: triangles, parts, nodes,
animations, skins, size, and how long loading took.

Models face **+z**: draw them with `yaw` 0 and they look toward a camera that is on the +z side.

## Blockbench (low poly, pixel art)

Two ways:

* **Save the project (`.bbmodel`) and load that.** Cubes with their face pictures, groups (each group is a node that turns about its pivot) and the textures stored
  inside the file are read. The pictures are drawn with crisp pixels. A cube is 16 pixels to a unit, so a 16-pixel-tall model is one unit tall (the engine
  scales a model to the height you give `draw_model`, so only the proportions matter). Blockbench's front (north, -z) is turned to +z.
  Not read: *mesh* elements (only cubes), animation, and pictures that are not stored in the file (a texture that is only a path on your disk).
  Use the "Edit, Texture, Save internally" / embedded texture option so the picture travels with the file.
* **Export glTF (File, Export, glTF) and load that.** Do this for **animated** models: the animation, the nodes and the textures come across. Nearest-neighbour
  texture sampling (what Blockbench sets for pixel art) is honoured.

Transparent pixels in a texture are cut out (anything more than half see-through is not drawn): leaves, glass panes and fences work; soft transparency does not.

## Blender (higher poly)

File, Export, **glTF 2.0** (`.glb` is easiest: one file with the textures inside). Suggested settings:

* Format: glTF Binary (.glb).
* Include: Selected Objects if you only want part of the scene. Transform: **+Y Up** (the default).
* Mesh: Apply Modifiers on; Normals on; UVs on. (Tangents and vertex colours are not used.)
* Material: export images (Automatic). The **Base Color** of the Principled shader, with its texture if it has one, is what is read; roughness, metal, normal maps, emission
  and the rest are not used.
* Animation: on if the model is animated (Actions as separate tracks keeps every action as its own animation). Skinning: on for characters (up to 96 joints per mesh).
* Compression (Draco): **off** (not read).

Models of hundreds of thousands of triangles are fine: a 640,000-triangle textured sphere loads in half a second and draws at over 300 frames a second here (with
shadows). The cost of a model is its parts (one draw call each), so merge meshes that share a material before exporting if you have many small ones.

## What is read from a glTF / glb

Every mesh of the default scene; nodes inside nodes (matrix or translation / rotation / scale); each primitive's base colour and base colour picture; cut-out
transparency; animation (translation, rotation, scale; linear, step, cubic-spline); skins (up to 96 joints). A model's `anims` and `skins` say what was found;
see the `model` section of `HotChocolate/stdlib/README.md` for posing, blending, layers, foot sync and inverse kinematics.

Not read: morph targets (blend shapes), cameras, lights, vertex colours, normal / roughness / emissive maps, KHR extensions (texture transform, clearcoat...), sparse
accessors, triangle strips and fans, and several UV sets (the first is used).

## Honest notes

The `.bbmodel` loader and the glTF loader were checked on files made by the scripts in `tools/` (`make_bbmodel.py`, `make_gltf.py`, `make_gltf_anim.py`,
`make_puppet.py`) and on a generated high-poly model, **not on files exported from Blockbench or Blender themselves**, which I did not have. Things most likely to
need adjusting once you try a real file: the face picture orientation / quarter turns on Blockbench cubes with rotated faces, Euler rotation order on rotated
Blockbench groups, and any glTF extension a particular exporter version adds. If a model loads wrong, `MODEL=... ` prints what was found, and the file is
welcome as a test.
