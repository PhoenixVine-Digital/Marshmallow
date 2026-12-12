# Stress World

A throwaway 3D open world that pushes Marshmallow's engine: a streamed block world, a day and night cycle with an aurora shader, sun shadows,
lantern lights, ambient occlusion, bloom, thousands of instanced trees, a crowd of animated puppets and tens of thousands of particles.
Not a real game. Run it with `./gradlew run` (the HotChocolate compiler next door must be installed). The keys are at the top of
`src/main/hc/Main.hotc` and on screen. `STRESS_PUPPETS=600 STRESS_TREES=4000 ENGINE_VSYNC=0 ./gradlew run` for a heavier load.
