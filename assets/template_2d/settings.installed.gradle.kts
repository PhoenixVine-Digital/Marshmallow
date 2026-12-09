// Builds against the HotChocolate installed at {{HC_HOME}} (its compiler in lib, the `hc` Gradle plugin in its repo folder): no checkout of HotChocolate is needed.
pluginManagement {
    repositories {
        maven { url = uri("{{HC_HOME}}/repo") }
        gradlePluginPortal()
    }
    resolutionStrategy {
        eachPlugin {
            if (requested.id.id == "hc") {
                useModule("hc:hc-gradle-plugin:{{HC_PLUGIN_VERSION}}")
            }
        }
    }
}

rootProject.name = "{{NAME}}"
