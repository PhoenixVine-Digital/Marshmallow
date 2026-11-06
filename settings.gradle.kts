// Resolves the `hc` Gradle plugin straight from JitPack -- no local HotChocolate checkout, no
// `includeBuild`. See HotChocolate's own README.md ("Using it in a real project") and
// ARCHITECTURE.md ("Gradle plugin" / "Zero-clone setup") for the full design behind this.
pluginManagement {
    // LOCAL: the `hc` plugin straight from the HotChocolate checkout next door (current compiler), instead of the v0.1.82 JitPack tag
    includeBuild("../HotChocolate")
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

rootProject.name = "Marshmallow"
