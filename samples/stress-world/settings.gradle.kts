// Builds against the HotChocolate checkout next door (`../../../HotChocolate`, with its compiler installed by `./gradlew installDist` there): the
// `hc` plugin comes from that checkout via `includeBuild`, so there is no wait for a JitPack tag. The JitPack repository below is still listed
// for the dependencies the plugin itself needs. See HotChocolate's README.md ("Using it in a real project") for the published setup.
pluginManagement {
    includeBuild("../../../HotChocolate")
    repositories {
        maven { url = uri("https://jitpack.io") }
        gradlePluginPortal()
    }
    resolutionStrategy {
        eachPlugin {
            if (requested.id.id == "hc") {
                useModule("com.github.PhoenixVine-Digital.HotChocolate:hc-gradle-plugin:${requested.version}")
            }
        }
    }
}

rootProject.name = "stress-world"
