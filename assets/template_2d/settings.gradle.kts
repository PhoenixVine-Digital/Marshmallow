// Builds against the HotChocolate checkout at {{HC_HOME}} (its compiler installed there with `./gradlew installDist`): the `hc` plugin comes from that checkout via `includeBuild`.
pluginManagement {
    includeBuild("{{HC_HOME}}")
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

rootProject.name = "{{NAME}}"
