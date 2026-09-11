plugins {
    application
    id("hc") version "v0.1.14"
}

repositories {
    mavenCentral()
}

hotChocolate {
    version = "v0.1.14"
    sourceDir("src/main/hc")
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
