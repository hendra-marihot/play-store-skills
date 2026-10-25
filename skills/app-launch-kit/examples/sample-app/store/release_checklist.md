# Release Checklist — Google Play

App: Daily Drop (`com.example.dailydrop`) · Flutter 3.35 · first submit at `1.0.0+3` · Android only.

Tick as you go. Anything unticked in **Blockers** means don't upload yet.

## 1. Blockers — code & config

- [x] Keystore + AdMob ids + google-services.json gitignored (`git check-ignore -v <file>` for each). Notes 1.
- [ ] **Upload keystore backed up off-machine.** Enrol in Play App Signing as the second net. Cannot be verified from the repo; owner to confirm the backup location before upload.
- [x] **Privacy policy URL** live, covering every SDK (AdMob) and every permission. Notes 2.
- [x] **UMP consent flow** before the first ad request (`grep -rn consent lib/`). Publish GDPR + US-state messages in AdMob → Privacy & messaging. Notes 3.
- [x] Real AdMob ids in the production build; none start with `ca-app-pub-3940256099942544` (Google test prefix). Notes 3.
- [x] R8 minify + shrink on release. `android/app/build.gradle.kts` release block: `isMinifyEnabled = true`, `isShrinkResources = true`.
- [x] `targetSdk` meets Play's current floor (check, don't assume; it moves every August): https://support.google.com/googleplay/android-developer/answer/11926878 — `targetSdk = 36`, checked against `play-specs.md` § 5 and its source page on 2026-10-25 (floor for new uploads is API 36 since 2026-08-31).
- [x] No PII/usage data in release logs (`grep -rn "print(\|log(" lib`). Two `debugPrint` calls, both inside `kDebugMode` guards.
- [x] Screenshot/demo build flag can never be on in production (grep the flavor guard). Notes 4.

## 2. Build

- [x] AAB is newer than the last commit (`stat` it vs `git log -1`). Rebuilt with `--obfuscate --split-debug-info=build/symbols` at 2026-10-25 14:10, last commit 13:52.
- [ ] Upload `build/symbols` to Crashlytics. No Crashlytics in this app; N/A, left unticked so the line is not mistaken for done.
- [x] **16 KB page size.** Notes 5.
- [x] Install the signed production build on a real device (`bundletool build-apks --connected-device`); run the manual pass: onboarding → permissions → every tab → every ad placement → background job survives reinstall. Pixel 7a, 2026-10-25; reminder fired after reinstall.
- [x] Bump `version: +N` per upload attempt. `1.0.0+3` is the third internal-testing upload.

## 3. Store assets (`store/`)

- [x] Title / short / full description — `store/copy/listing-en.md` (and `listing-id.md`).
- [x] Icon 512 — `store/en/app_icon-512.png`.
- [x] Feature graphic 1024×500 — `store/en/feature-graphic.png`.
- [x] Screenshots phone ×8 at 1080×1920, tablet 7"/10" — `store/en/`. Pipeline: `store/src/capture.sh` → `store/src/render.sh`.
- [x] Listing video — `store/promo/promo-portrait-1080x1920.mp4`, 20.0 s. Uploaded unlisted, monetisation off, not age-restricted, embeddable. Plain URL pasted.
- [x] Support email, developer contact, marketing opt-out.
- [x] Localised listings: id-ID, because the UI ships `app_id.arb`.

## 4. Google Play console

- [x] **Data safety form** — matches §5: no data collected by the app; Advertising ID and coarse location collected by the AdMob SDK, declared as such.
- [x] **Advertising ID declaration** — yes, Mobile Ads SDK is bundled.
- [x] **Sensitive permission declarations** — N/A, only `POST_NOTIFICATIONS` (Notes 2).
- [x] Content rating (IARC): Everyone.
- [x] Target audience 13+.
- [x] Ads declaration: yes. IAP declaration: no.
- [x] Category: Health & Fitness. Tags: water tracker, hydration, reminders, habit tracker, health.
- [x] Play App Signing.
- [x] Countries: all.
- [ ] `app-ads.txt` on the developer domain lists the AdMob publisher id. Domain is not live yet; blocks ad serving, not publishing. Owner to add before the production rollout.
- [x] **Internal testing track first**, production after approval.
- [x] Account deletion URL: N/A, no accounts.

## 5. Post-launch (deferred)

- Mediation after traffic. ASO pass after two weeks of data (`aso` skill).

## 6. Notes

- 2026-10-25, 1: `git check-ignore -v` reports `android/key.properties`, `android/app/upload-keystore.jks` and `android/app/google-services.json` all matched by `android/.gitignore`. `git log --all -- android/app/google-services.json` is empty, so the file was never committed.
- 2026-10-25, 2: `AndroidManifest.xml` declares `INTERNET`, `POST_NOTIFICATIONS`, `RECEIVE_BOOT_COMPLETED` and the AdMob SDK's `AD_ID`. None is in Play's sensitive list. The privacy policy page names AdMob and the advertising ID.
- 2026-10-25, 3: `lib/platform/ads.dart` requests `ConsentInformation` and only calls `MobileAds.instance.initialize()` after `canRequestAds()`. Production unit ids come from `--dart-define=ADMOB_BANNER_ID`; the default in code is the Google test id, and `tool/check_release_defines.sh` fails the build if the define is missing.
- 2026-10-25, 4: `SCREENSHOT_MODE` is read once in `lib/platform/demo.dart` as `const bool.fromEnvironment` and guarded by `kReleaseMode == false` in `main.dart`, so a release build ignores it even if the define is passed. `test/demo_logs_test.dart` pins the demo week at 6 of 8 glasses on Tuesday (75 %).
- 2026-10-25, 5: `base/lib/arm64-v8a/` holds `libapp.so` and `libflutter.so`; both report `LOAD` alignment `0x4000` with the readelf loop from the template. No `x86_64/` directory in the bundle.
