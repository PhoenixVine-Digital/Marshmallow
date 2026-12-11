plugins {
    application
    id("hc")
}

repositories {
    mavenCentral()
}

hotChocolate {
    compilerHome = file("../HotChocolate/build/install/hotchocolate")
    sourceDir("src/main/hc")
}

// LWJGL (GLFW for windowing/input, OpenGL for rendering) -- real Maven Central artifacts, no
// JitPack involved (unlike the compiler/plugin themselves). Single platform for now (Windows,
// this machine's own) -- a real, disclosed scope cut, not an oversight: cross-platform natives
// would mean picking the right classifier at build/run time instead of hardcoding one, worth
// doing the moment this actually needs to run somewhere else.
val lwjglVersion = "3.4.3"
// the natives for the machine building the game: Windows, Linux or macOS (Intel or Apple silicon). Only Windows is tested.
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
    runtimeOnly("org.lwjgl", "lwjgl", classifier = lwjglNatives)
    runtimeOnly("org.lwjgl", "lwjgl-glfw", classifier = lwjglNatives)
    runtimeOnly("org.lwjgl", "lwjgl-opengl", classifier = lwjglNatives)
}

// `./gradlew run -PjvmArgsExtra="-Xlog:gc:file=gc.log:time,uptime"` -- extra JVM flags for the game, for profiling runs
tasks.named<JavaExec>("run") {
    (project.findProperty("jvmArgsExtra") as String?)?.let { jvmArgs(it.split(" ")) }
}

application {
    // Directory-mode compiles (`sourceDir`, above) name their entry class after the SOURCE
    // DIRECTORY'S OWN basename ("src/main/hc" -> "hc"), not after any individual file inside it
    // -- confirmed the hard way scaffolding this project (`mainClass.set("Main")` failed with
    // ClassNotFoundException: Main; the compiler itself printed "wrote hc.class"). A real,
    // easy-to-trip-on naming quirk of directory-mode specifically -- single-file `source(...)`
    // compiles name the entry class after the FILE instead, which is the more intuitive
    // convention most examples show.
    mainClass.set("hc")
}

// `./gradlew packageExe` makes build/package/exe/Marshmallow/Marshmallow.exe (Windows, with its own Java); see ../HotChocolate/gradle/package.gradle.kts.
extra["gameTitle"] = "Marshmallow"
extra["gameVersion"] = (findProperty("gameVersion") as String?) ?: "0.1.0"
// The installed editor carries HotChocolate (compiler, standard library, Gradle plugin) in its `hc` folder, so a project it makes builds with nothing else installed.
extra["bundleHotChocolate"] = true
// the picture on Marshmallow.exe and its shortcuts (the running window sets its own from `assets/icon_window.png`)
extra["gameIcon"] = "assets/icon.ico"
extra["gameVendor"] = "PhoenixVine Digital"
extra["gameCopyright"] = "Copyright (c) 2026 Connor Smith"
extra["gameDescription"] = "Marshmallow: the editor for games written in Hot Chocolate"
extra["gameAboutUrl"] = "https://github.com/PhoenixVine-Digital/Marshmallow"
apply(from = "../HotChocolate/gradle/package.gradle.kts")
