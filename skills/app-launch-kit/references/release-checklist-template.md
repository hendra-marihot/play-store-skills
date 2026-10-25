# Release Checklist — Google Play

App: <name> (`<applicationId>`) · Flutter <ver> · first submit at `<version>` · <platforms>.

Tick as you go. Anything unticked in **Blockers** means don't upload yet.

## 1. Blockers — code & config

- [ ] Keystore + AdMob ids + google-services.json gitignored (`git check-ignore -v <file>` for each).
- [ ] **Upload keystore backed up off-machine.** Enrol in Play App Signing as the second net.
- [ ] **Privacy policy URL** live, covering every SDK (AdMob, Firebase) and every sensitive permission.
- [ ] **UMP consent flow** before the first ad request (`grep -rn consent lib/`). Publish GDPR + US-state messages in AdMob → Privacy & messaging.
- [ ] Real AdMob ids in the production build; none start with `ca-app-pub-3940256099942544` (Google test prefix).
- [ ] R8 minify + shrink on release.
- [ ] `targetSdk` meets Play's current floor (check, don't assume; it moves every August): https://support.google.com/googleplay/android-developer/answer/11926878
- [ ] No PII/usage data in release logs (`grep -rn "print(\|log(" lib`).
- [ ] Screenshot/demo build flag can never be on in production (grep the flavor guard).

## 2. Build

- [ ] AAB is newer than the last commit (`stat` it vs `git log -1`). Rebuild with `--obfuscate --split-debug-info=build/symbols`.
- [ ] Upload `build/symbols` to Crashlytics.
- [ ] **16 KB page size** (dated rule: `play-specs.md` § 5 "Native code" at the plugin root; source https://developer.android.com/guide/practices/page-sizes). Every 64-bit native library in the AAB must have its ELF `LOAD` segments aligned to 16 KB. Pure Dart/Kotlin/Java is unaffected, but the Flutter engine, ad and analytics SDKs and any NDK dependency ship `.so` files. If an `android-16kb-compliant` skill is installed, run it; otherwise unpack the bundle and check each 64-bit library:

  ```bash
  READELF="${READELF:-$(ls -d "${ANDROID_HOME:-${ANDROID_SDK_ROOT:-$HOME/Android/Sdk}}"/ndk/*/toolchains/llvm/prebuilt/*/bin/llvm-readelf "$HOME/Library/Android/sdk"/ndk/*/toolchains/llvm/prebuilt/*/bin/llvm-readelf 2>/dev/null | tail -n 1)}"   # NDK on macOS or Linux; or READELF=/path/to/GNU/readelf
  [ -x "$READELF" ] || echo "no readelf found: install the NDK or set READELF" >&2
  LIB=/tmp/aab-lib; unzip -q -o build/app/outputs/bundle/release/app-release.aab 'base/lib/*' -d "$LIB"
  find "$LIB" \( -path '*/arm64-v8a/*' -o -path '*/x86_64/*' \) -name '*.so' | while read -r so; do
    "$READELF" -lW "$so" | awk -v f="$so" '/LOAD/ { n++; if ($NF !~ /^0x(4000|10000)$/) { print "UNALIGNED " $NF " " f; bad = 1 } } END { if (!n) print "NO LOAD SEGMENTS (readelf failed?) " f; else if (!bad) print "ok " f }'
  done
  ```

  Every library must print `ok`. `UNALIGNED` is a blocker: update that dependency or rebuild it with `-Wl,-z,max-page-size=16384`. `NO LOAD SEGMENTS` means the check did not run on that file (no readelf, or not an ELF file); fix the tool before ticking. Google's own checker is `check_elf_alignment.sh`.
- [ ] Install the signed production build on a real device (`bundletool build-apks --connected-device`); run the manual pass: onboarding → permissions → every tab → every ad placement → background job survives reinstall.
- [ ] Bump `version: +N` per upload attempt.

## 3. Store assets (`store/`)

- [ ] Title / short / full description — `store/copy/listing-en.md`.
- [ ] Icon 512 — `store/en/app_icon-512.png`.
- [ ] Feature graphic 1024×500 — `store/en/feature-graphic.png`.
- [ ] Screenshots phone ×8 at 1080×1920 (Play hard rule: 2 in total to publish, up to 8 per type, long edge ≤ 2× short), tablet 7"/10" optional — `store/en/`. Pipeline: `store/src/capture.sh` → `store/src/render.sh`.
- [ ] Card and promo wording — `$SKILL/scripts/lint-cards.py store/src` exits 0 (no ranking, award, price, promo or call-to-action copy on screenshots, feature graphic or video).
- [ ] Listing video — `store/promo/*.mp4` (< 30 s; Play may autoplay only the first 30 s, muted). Upload to YouTube public or unlisted, ads/monetisation off, not age-restricted, embeddable. Paste the plain video URL: no playlist, no timecode.
- [ ] Support email, developer contact, marketing opt-out.
- [ ] Localised listings (only if the UI is localised).

## 4. Google Play console

- [ ] **Data safety form** — must match §5 and the SDKs actually bundled.
- [ ] **Advertising ID declaration** — yes if the Mobile Ads SDK is in.
- [ ] **Sensitive permission declarations** (usage access, accessibility, SMS, location, exact alarm, overlay) with a one-line core-use justification each; screen recording ready if asked.
- [ ] Content rating (IARC).
- [ ] Target audience 13+.
- [ ] Ads declaration. IAP declaration.
- [ ] Category, tags.
- [ ] Play App Signing.
- [ ] Countries.
- [ ] `app-ads.txt` on the developer domain lists the AdMob publisher id.
- [ ] **Internal testing track first**, production after approval.
- [ ] Account deletion URL (N/A if no accounts).

## 5. Post-launch (deferred)

- Mediation after traffic. Localisation. ASO pass after two weeks of data (`aso` skill).

## 6. Notes

- <date>: findings from the code audit that the checklist boxes above depend on.
