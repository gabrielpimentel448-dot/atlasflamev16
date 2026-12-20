plugins {
    id("com.android.application")
    id("org.jetbrains.kotlin.android")
}

android {
    namespace = "com.atlasflame.tv"
    compileSdk = 35

    signingConfigs {
        create("release") {
            storeFile = file(
                System.getenv("ANDROID_RELEASE_KEYSTORE_PATH") ?: "release-key.jks",
            )
            storePassword = System.getenv("ANDROID_RELEASE_STORE_PASSWORD").orEmpty()
            keyAlias = System.getenv("ANDROID_RELEASE_KEY_ALIAS").orEmpty()
            keyPassword = System.getenv("ANDROID_RELEASE_KEY_PASSWORD").orEmpty()
        }
    }

    androidComponents {
        beforeVariants(selector().withBuildType("debug")) {
            enable = false
        }
    }

    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }

    kotlinOptions {
        jvmTarget = "17"
    }

    defaultConfig {
        applicationId = "com.atlasflame.tv"
        minSdk = 26
        targetSdk = 34
        versionCode = 27
        versionName = "26.0.1"
    }

    buildTypes {
        release {
            isDebuggable = false
            isMinifyEnabled = true
            isShrinkResources = true
            signingConfig = signingConfigs.getByName("release")
            proguardFiles(
                getDefaultProguardFile("proguard-android-optimize.txt"),
                "proguard-rules.pro",
            )
        }
    }
}
