---
name: launch-kit-what-to-publish
tags: [app-launch-kit]
max_turns: 15
allowed_tools: [Read, Glob, Grep, Skill]
---

What do I need to publish our Flutter app on Google Play? The release AAB is built. Here is the state of the repo (nothing else exists beyond these files; treat this as the result of your own greps):

`pubspec.yaml`
```yaml
name: quit_ledger
version: 1.0.0+3
environment:
  sdk: ^3.6.0
dependencies:
  flutter: {sdk: flutter}
  google_mobile_ads: ^5.2.0
  firebase_core: ^3.8.0
  firebase_analytics: ^11.3.0
  shared_preferences: ^2.3.0
```

`android/app/build.gradle.kts` (excerpt)
```kotlin
android {
    namespace = "com.example.quitledger"
    compileSdk = 35
    defaultConfig {
        applicationId = "com.example.quitledger"
        minSdk = 24
        targetSdk = 34
    }
    buildTypes {
        release {
            isMinifyEnabled = false
            isShrinkResources = false
            signingConfig = signingConfigs.getByName("release")
        }
    }
}
```

`android/key.properties` exists and is **not** listed in any `.gitignore`. `android/app/upload-keystore.jks` is committed. `android/app/google-services.json` is committed.

`android/app/src/main/AndroidManifest.xml` permissions:
```xml
<uses-permission android:name="android.permission.INTERNET"/>
<uses-permission android:name="android.permission.POST_NOTIFICATIONS"/>
<uses-permission android:name="android.permission.SCHEDULE_EXACT_ALARM"/>
```

`lib/ads/ad_ids.dart`
```dart
const bannerAdUnitId = 'ca-app-pub-3940256099942544/6300978111';
const rewardedAdUnitId = 'ca-app-pub-3940256099942544/5224354917';
```

`lib/config/demo.dart`
```dart
const bool kDemoMode = true; // TODO flip before release
```

`grep -rn consent lib/` returns nothing. `grep -rn "privacy" lib/ README.md` returns nothing. There is no `store/` directory and no screenshots yet.
