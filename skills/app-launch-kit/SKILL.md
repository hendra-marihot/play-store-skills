---
name: app-launch-kit
description: >
  Produce the complete Google Play launch kit for a mobile app in one pass: store listing
  copy, screenshots and store cards rendered from a real ad-free build, feature graphic and
  icon, an animated portrait promo video (<30s), a release checklist audited against the
  code, and launch social content for 8 platforms. Use whenever the user says "store
  listing", "Play Store assets", "screenshots for the store", "promo video", "launch kit",
  "release checklist", "what do I need to publish", "prepare for launch", or asks for any
  two of those items together, even if they only name one. Also use when a release build
  exists and the user asks "what next". Flutter/Android first; the HTML/ffmpeg pipeline is
  framework-agnostic.
---

# App launch kit

One `store/` directory per project, built from bundled templates and the app's own theme.
Everything is regenerable from `store/src/`, so a UI change means "rerun", not "redo".

```
store/
├── copy/listing-en.md        ← title / short / full / what's new / settings
├── release_checklist.md      ← audited, ticked as you go
├── src/                      ← copied from this skill's assets/store-src, then edited
├── raw/en/*.png              ← cropped device captures
├── en/*.png                  ← phone-1..8, tablet7/10, feature-graphic, app_icon-512, endcard
└── promo/*.mp4
social-content/<app>-launch/  ← 8 platform files + summary.md
```

Read `references/pipeline.md` before step 3. Play limits and asset specs live in
`${CLAUDE_PLUGIN_ROOT}/references/play-specs.md` (plugin root, two directories above this
skill); never restate its numbers here. Paths below are relative to the repo root;
`$SKILL` is this skill's directory.

## 0. Gather (no questions if the repo answers)

- Run `$SKILL/scripts/doctor.sh` first. It names every missing tool (Chrome, Node 22+, ffmpeg, adb,
  Pillow, …) and exits non-zero; fix those before step 1. The env vars it honours (`CHROME`,
  `ANDROID_HOME`, `VOICE_FILE`) are listed in `references/pipeline.md` § Requirements.
- App name, applicationId, platforms, positioning line, price/ads model. Sources: CLAUDE.md,
  README, spec docs, `pubspec.yaml`, `android/app/build.gradle*`.
- Brand tokens: colours, font, radius, shadow style. Source: the theme module. Map them onto
  the `:root` block in `store/src/shared.css`.
- Icon PNG (≥512). Voice profile: `$VOICE_FILE` if set, else `~/.claude/voice.md`; optional, skip when
  neither exists.
- `$SKILL/examples/sample-app/`: a stripped-down kit for a fictional app, the shape every output
  below should take. Read it once before writing anything; copy its structure, never its claims.
- Existing build flavours: is there an ad-free screenshot flavour or flag? Is there demo data?

## 1. Scaffold

```bash
mkdir -p store/copy store/raw/en store/en store/promo
cp -R $SKILL/assets/store-src/ store/src/     # templates (drop a licensed bgm.m4a here for music)
cp <icon.png> store/src/icon.png
```

Edit `store/src/shared.css` `:root` to the app's tokens (and the Google Font import).
Edit the text nodes in `feature.html` and `endcard.html`. Smoke-render before capturing:

```bash
store/src/render.sh --allow-missing store/raw/en store/en   # feature graphic + text card render without captures
```

Without `--allow-missing`, `render.sh` exits 1 and lists every card whose capture is absent, so
the final render in step 4 cannot succeed with holes in the set.

View the PNGs. Fix layout before moving on.

## 2. Ad-free demo build

If the app has no screenshot flavour or the flavour shows empty data, add it now, in the app:
one flag that disables ads, grants rewarded unlocks, and routes the data seam to a
deterministic demo table. Pattern and pitfalls: `references/pipeline.md` § Ad-free demo build.
Keep it to one new file plus one-line guards. Add one test pinning the headline number.
Build release for the emulator's ABI, install, walk onboarding once by hand and screencap
each screen to learn tap coordinates.

## 3. Capture

Edit `store/src/capture.sh`: PKG, activity, one `shot <name>` per card, taps/swipes between.
It prints the display size and the crop it detected from the system-bar insets. Build a contact
sheet of `store/raw/en/*.png` and look at it. Re-shoot anything with a cut-off button, an empty
state, or a notification icon; if the clock or the gesture pill is still visible, rerun with
`CROP_TOP=<px> CROP_BOTTOM=<px>`.

## 4. Cards

Edit the card list in `store/src/render.sh`: one line per capture with title (`|` for a line
break), sub-claim, device width (640 phone, 760 tablet). Last phone card is usually a text-only
claim (`text` helper). Pills are feature labels, never CTAs or price claims: Play's asset guidance
bars ranking, award, price, promo and call-to-action wording on screenshots, the feature graphic
and the video (term table: `${CLAUDE_PLUGIN_ROOT}/references/play-specs.md` § 2.1). Pills and
headlines are also read without context: never a bare "NO ADS" / "NO TRACKING" unless true for
the whole app (see `references/listing-template.md` § scope every claim). Lint, then render:

```bash
$SKILL/scripts/lint-cards.py store/src && store/src/render.sh store/raw/en store/en
```

The lint prints file, line, field and term; fix the copy, not the table. `# lint-allow: new` on a
card line is for a term that is part of the app's own name or UI, never for price or CTA copy.
`--measure` renders each `card` caption headless and fails above Play's 20% tagline guideline.
Contact-sheet, iterate. Play needs 2 shots in total to publish and takes up to 8 per device type
at any ratio up to 2:1; the 1080×1920 frame also meets the 9:16 large-format recommendation. Ship 8.

## 5. Promo

Edit the `CONTENT` block at the bottom of `store/src/promo.html`: `BRAND` strings, `SHOTS`
(reuse the captures), `WALL` chips. This file is the listing video, so the § 4 wording rule
applies; `lint-cards.py store/src` scans the `CONTENT` strings too. Preview in Chrome
(`open store/src/promo.html`; `xdg-open` on Linux), then:

```bash
$SKILL/scripts/build-promo.sh store/src/promo.html store/promo/promo-portrait-1080x1920.mp4
```

Extract 7-9 frames with ffmpeg and inspect them. Staggered elements must appear late, not at
frame zero. Under 30 seconds: WhatsApp Status splits longer clips, and Play autoplays at most
the first 30 s of the listing video (muted, and only on some devices and surfaces), so this one
file is both the social promo and the listing video. Product on screen within the first 10 s.

## 6. Listing copy

Write `store/copy/listing-en.md` per `references/listing-template.md`. Facts only from the
repo. Count characters against the limits. Match the voice file if one was found.

## 7. Release checklist

Copy `references/release-checklist-template.md` to `store/release_checklist.md`, fill the
header, then **verify each blocker against the code** before ticking: grep for consent, list
the manifest permissions, stat the AAB against the last commit, check the demo flag's guard.
Record what you found under Notes. An unticked box with a reason beats a false tick.

## 8. Social content

Follow `references/social-brief.md`. If a `generate-social-content` command is installed, hand it the brief;
otherwise write the eight files yourself to the structure in the brief. Align placeholder numbers, add `summary.md`.

## 9. Report

Lead with what is in `store/` and `social-content/`. Then the blockers the checklist audit
surfaced (these are the real deliverable). Then code changes made for the demo build. Then
what was skipped and why. Do not commit unless asked.

## Bundled files

- `scripts/doctor.sh` dependency check: names every missing tool, exits non-zero until all are present
- `scripts/lint-cards.py [store/src | render.sh | *.html] [--measure]` wording gate: exits non-zero on
  any play-specs § 2.1 term in card, feature-graphic, end-card or promo copy
- `scripts/record.mjs` headless-Chrome frame recorder (CDP, deterministic seek)
- `scripts/build-promo.sh <promo.html> <out.mp4> [bgm|none]`
- `assets/store-src/` shared.css · frame.html · card.html · feature.html · endcard.html ·
  promo.html · render.sh · capture.sh · insets.py · crop.py
  (`crop.py <in> <out> <top> <bottom>` lives here, next to capture.sh, because the whole directory is
  copied into the app's `store/src/`)
- `examples/sample-app/` worked example for a fictional app: listing copy (en, id), audited
  checklist, the edited template blocks, one social file and the calendar
- `bgm.m4a` is **not bundled** (licensing). Put any licensed ~30s track at `store/src/bgm.m4a`
  or pass its path as the third argument to `build-promo.sh`; it is looped, trimmed and faded.
  With no file the promo renders silent.
- `references/` pipeline.md · listing-template.md · release-checklist-template.md · social-brief.md
- `${CLAUDE_PLUGIN_ROOT}/references/play-specs.md` (plugin root, shared with `aso`): Play limits,
  asset specs, prohibitions, vitals thresholds, targetSdk floor, every row sourced and dated
