# Screenshot + promo pipeline notes

## Ad-free demo build

Play screenshots must not show ads, and a fresh install shows empty screens. Solve both in the app, not in Photoshop:

- A dedicated flavor/flag (`screenshots` flavor, or `--dart-define=SCREENSHOT_MODE=true`) that (a) disables every ad load in the ads facade, (b) grants rewarded unlocks instantly, (c) feeds deterministic demo data through the same data-access seam production uses.
- Demo data lives in one file (`lib/platform/demo_<source>.dart` or similar): fixed tables, no randomness, a comment on what the numbers produce on screen ("Tue = 6 of 8 glasses → 75 %"). Guard every call site with one `if (demo)` line. Leave one test that pins the headline number.
- Anything that anchors to install day (streaks, "first day" logic) needs a demo bypass too, or history hides.
- Grant runtime permissions over adb (`pm grant <pkg> android.permission.POST_NOTIFICATIONS`) so permission-health screens show green.

## Emulator hygiene

- Any Pixel-class AVD in portrait. `capture.sh` reads the display size and density (`adb shell wm size`, `wm density`) and the status / navigation bar insets (`dumpsys window displays`, parsed by `insets.py`), prints all of them, and crops exactly the bar bands. The templates were tuned on 1080×2424 @ 420 dpi, where that crop is 100 / 70 px; other sizes work because every card re-frames the capture at a fixed device width.
- Status bar via SystemUI demo mode (already in `capture.sh`): fixed clock 9:00, full battery, wifi with `-e fully true` (else a "!" shows), no notification icons. `exit` at the end.
- `pm clear` then relaunch gives a deterministic onboarding start every run.
- Tap coordinates: take a screencap, read positions off it (Read tool shows scaled coordinates; multiply back). Cold-launch between flows instead of counting back presses.
- Buttons hidden under a floating nav: `swipe_up` before the shot.
- Crop with `crop.py <in> <out> <top> <bottom>`: strip the clock and gesture pill only. `capture.sh` passes the detected insets; `CROP_TOP=<px> CROP_BOTTOM=<px> capture.sh …` overrides them when the contact sheet still shows a clock or pill, or when `insets.py` warns that it fell back to the scaled defaults. Edge-to-edge apps draw their own bar colour under the status bar, so a small extra band of app-bar colour is fine.

## Cards

- `render.sh` needs an absolute raw dir; it `cd`s to make one. Titles use `|` for line breaks.
- A card whose capture is missing fails the run (exit 1, after the other assets render) and is listed on stderr. `--allow-missing` downgrades that to a skip for the smoke render before any capture exists.
- Wording gate: `scripts/lint-cards.py store/src` reads the term table in `references/play-specs.md` § 2.1 (plugin root) and fails on ranking, award, price, promo or call-to-action copy in `render.sh` card lines, the HTML templates' visible text and `promo.html`'s CONTENT block. `--measure` needs Chrome (same lookup as `render.sh`) and reports each `card` caption's share of the image against the 20% tagline guideline; text-only cards are not measured.
- Headless Chrome needs `--virtual-time-budget` or the Google Font misses the shot.
- Check a contact sheet (PIL: resize each card to ~320 wide, paste in a row) before calling it done. Look for: overlapping shapes on text, cut-off device, wrong aspect.
- Tablet cards: phone captures at `dw=760` pass Play review; swap in real tablet captures only if flagged. Tablet screenshots are optional on Play.
- Aspect ratio: Play's hard rule is long edge ≤ 2× short edge. Raw 1080×2424 captures are 2.24:1 and fail it, which is why every card renders into the 1080×1920 frame; that size also meets the 9:16 ≥ 1080 px large-format recommendation. Source rows: `references/play-specs.md` at the plugin root.

## Promo

- Everything is CSS animation on a 1080×1920 stage; `record.mjs` seeks frame by frame over CDP and pins `document.getAnimations()` to the exact time, so output is deterministic.
- `record.mjs` gives every CDP call `RECORD_TIMEOUT_MS` (default 15000 ms) to answer; a stuck page, a dead Chrome or a JavaScript throw inside `seekTo()` / `promoDuration()` fails the run with the frame number and the page's error text instead of hanging or recording stale frames. Raise the timeout on a slow machine.
- Restart animations with `getAnimations().forEach(a => { a.cancel(); a.play(); })`, never by resetting `style.animation` (that wipes inline `animation-delay`, so staggered elements all appear at frame zero).
- Keep under 30s (WhatsApp Status splits longer clips). Typical cut: 3.2s hook + 7×1.9s shots + 3.4s wall + 2.4s claim + 3.4s end ≈ 25.7s.
- Verify by extracting frames: `ffmpeg -ss <t> -i out.mp4 -frames:v 1 f.png` at the hook start, mid-climb, stamp, one shot, wall, claim mid-wipe, end. Stagger must be visible.
- bgm.m4a is not bundled (licensing). Supply your own licensed track at `store/src/bgm.m4a` or pass a path as the third argument to `build-promo.sh`; with neither, the promo renders silent. Pass `none` to force silent.

## Requirements

Run `scripts/doctor.sh` first: it checks everything below, names what is missing (exit 1) or confirms all present (exit 0). No script depends on a fixed install path; each tool is found in this order:

- **Chrome / Chromium** (`record.mjs`, `render.sh`): `$CHROME` (path or command name), then `$CHROME_PATH`, then the first of `google-chrome`, `google-chrome-stable`, `chromium`, `chromium-browser`, `chrome` on PATH, then on macOS the app bundle located via Spotlight (`mdfind`). Set `CHROME` when Spotlight is off or to pick another Chromium build.
- **Node 22+** (`record.mjs`; global WebSocket, no npm dependencies).
- **ffmpeg with libx264, ffprobe, bc** (`build-promo.sh`).
- **python3 + Pillow** (`crop.py`, 512 px icon). Without Pillow the icon falls back to ImageMagick (`magick`, then `convert`); `crop.py` has no fallback.
- **adb** (`capture.sh`): on PATH, else `$ANDROID_HOME/platform-tools`, else `$ANDROID_SDK_ROOT/platform-tools`.
- **Voice profile** (optional): `$VOICE_FILE`, default `~/.claude/voice.md`. Listing copy and social content match it when present.
