# Worked example: Daily Drop

A stripped-down launch kit for **Daily Drop**, a fictional Flutter water-intake reminder (`com.example.dailydrop`). It exists so a first run of `app-launch-kit` has a finished shape to compare against. Nothing in it is a real product and every number is invented. Copy the structure, never the claims.

What the app is, for reading the copy:

- Free. One banner ad on the History tab, nowhere else. No in-app purchases, no account, no sync.
- Permissions: `POST_NOTIFICATIONS` for reminders. No sensitive permission, so the listing has no disclosure line and the checklist's sensitive-permission box is N/A.
- Localised en + id. Its Indonesian ARB names things *gelas*, *target harian*, *pengingat*, *riwayat* and keeps *streak* in English; `store/copy/listing-id.md` reuses exactly those words.
- Tabs: Home (today's ring, one-tap log), Reminders, History (charts, streaks, the banner ad), Settings.
- Demo build: `--dart-define=SCREENSHOT_MODE=true` disables the banner and feeds a fixed week of logs from `lib/platform/demo_logs.dart`.

What is here:

| Path | What it shows |
|---|---|
| `store/copy/listing-en.md` | Every field of the listing template filled, with character counts and the reason each claim is scoped the way it is |
| `store/copy/listing-id.md` | The Bahasa Indonesia listing in the register the template asks for, built from the app's own ARB terms |
| `store/release_checklist.md` | The checklist after the code audit: ticks with evidence, unticked blockers with reasons, dated notes |
| `store/src/edited-blocks.md` | The blocks that were edited in the copied templates: `shared.css` tokens, `capture.sh` flow, `render.sh` cards, `promo.html` CONTENT, feature and end-card text |
| `social-content/dailydrop-launch/reddit.md` | One platform file; the other seven follow the same shape (`references/social-brief.md`) |
| `social-content/dailydrop-launch/summary.md` | The two-week calendar |

Not included: `store/raw/`, `store/en/*.png`, `store/promo/*.mp4`, `store/src/icon.png`. They are binary outputs of the pipeline; the bundled templates plus `edited-blocks.md` regenerate them.
