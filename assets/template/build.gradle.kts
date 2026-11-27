plugins {
    application
    id("hc")
}

repositories {
    mavenCentral()
}

hotChocolate {
    compilerHome = file("{{HC_HOME}}/build/install/hotchocolate")
    sourceDir("src/main/hc")
}

// LWJGL (windowing, input, OpenGL, pictures): the natives for the machine building the game.
val lwjglVersion = "3.4.3"
val osName = System.getProperty("os.name").lowercase()
val osArch = System.getProperty("os.arch").lowercase()
val lwjglNatives = when {
    osName.contains("win") -> "natives-windows"
    osName.contains("mac") -> if (osArch.contains("aarch64") || osArch.contains("arm")) "natives-macos-arm64" else "natives-macos"
    else -> "natives-linux"
}

dependencies {
    implementation(platform("org.lwjgl:lwjgl-bom:$lwjglVersion"))
    implementation("org.lwjgl", "lwjgl")
    implementation("org.lwjgl", "lwjgl-glfw")
    implementation("org.lwjgl", "lwjgl-opengl")
    implementation("org.lwjgl", "lwjgl-stb")
    runtimeOnly("org.lwjgl", "lwjgl", classifier = lwjglNatives)
    runtimeOnly("org.lwjgl", "lwjgl-glfw", classifier = lwjglNatives)
    runtimeOnly("org.lwjgl", "lwjgl-opengl", classifier = lwjglNatives)
    runtimeOnly("org.lwjgl", "lwjgl-stb", classifier = lwjglNatives)
    // MP3 and MP4/M4A sound files
    runtimeOnly("com.googlecode.soundlibs:mp3spi:1.9.5.4")
    runtimeOnly("com.tianscar.javasound:javasound-aac:0.9.8")
}

application {
    // (a directory of sources names its entry class after the directory: `hc`)
    mainClass.set("hc")
    applicationDefaultJvmArgs = listOf("-XX:-DontCompileHugeMethods") + (if (osName.contains("mac")) listOf("-XstartOnFirstThread") else listOf())
}

// `./gradlew packageExe` (Windows) makes build/package/exe/<Title>/<Title>.exe with its own Java; `./gradlew dist` a zip of the folder for any system.
extra["gameTitle"] = "{{NAME}}"
extra["gameVersion"] = (findProperty("gameVersion") as String?) ?: "0.1.0"
apply(from = "{{HC_HOME}}/gradle/package.gradle.kts")
