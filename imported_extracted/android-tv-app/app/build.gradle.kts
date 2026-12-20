plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.atlasflame.tv"
    compileSdk = 35

    defaultConfig {
        applicationId = "com.atlasflame.tv"
        minSdk = 26
        targetSdk = 34
        versionCode = 26
        versionName = "26.0"
    }

    sourceSets.getByName("main") {
        manifest.srcFile("../AndroidManifest.xml")
        java.setSrcDirs(listOf(".."))
    }
}
