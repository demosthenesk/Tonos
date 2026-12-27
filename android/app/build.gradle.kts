plugins { id("com.android.application") }

// Η έκδοση διαβάζεται από το ίδιο σημείο με την εφαρμογή του υπολογιστή.
val tonosVersion = Regex("""VERSION = "(.*?)"""").find(rootProject.file("../tonos/__init__.py").readText())!!.groupValues[1]
val parts = tonosVersion.split(".").map { it.toInt() }

android {
    namespace = "io.github.demosthenesk.tonos"
    compileSdk = 37
    buildToolsVersion = "37.0.0"
    defaultConfig {
        applicationId = "io.github.demosthenesk.tonos"
        minSdk = 24
        targetSdk = 37
        versionCode = parts[0] * 10000 + parts[1] * 100 + parts[2]
        versionName = tonosVersion
    }
    buildTypes {
        release { isMinifyEnabled = false }
    }
    compileOptions {
        sourceCompatibility = JavaVersion.VERSION_17
        targetCompatibility = JavaVersion.VERSION_17
    }
    // Κανένα κρυπτογραφημένο μπλοκ με τη λίστα εξαρτήσεων μέσα στο APK.
    testOptions { unitTests.isIncludeAndroidResources = true }
    dependenciesInfo { includeInApk = false; includeInBundle = false }
    lint { abortOnError = true; fatal += "NewApi"; checkDependencies = false }
}

dependencies {
    testImplementation("junit:junit:4.13.2")
    testImplementation("org.robolectric:robolectric:4.18.1")
    testImplementation("org.json:json:20240303")
}

tasks.withType<Test> { maxHeapSize = "1g"; testLogging { events("passed", "failed"); exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL } }
