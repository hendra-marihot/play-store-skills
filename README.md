# play-store-skills

Claude Code plugin with skills for shipping Android apps on Google Play: launch strategy, ASO listing audits, and a one-pass Google Play launch kit (listing copy, screenshots, feature graphic, promo video, release checklist, social content).

## Skills

| Skill | Use it when | Trigger phrases |
|---|---|---|
| `app-launch-kit` | A release build exists and you need everything Play asks for | "store listing", "Play Store assets", "promo video", "release checklist", "what do I need to publish" |
| `aso` | You want a scored audit of a Google Play or App Store listing | "ASO audit", "optimize my app listing", or pasting a store URL |
| `launch` | You need a go-to-market plan for a product, feature, or beta | "launch", "GTM plan", "launch checklist", "Product Hunt" |

### app-launch-kit

One pass produces a `store/` directory in the app repo: listing copy, up to 8 phone plus tablet screenshots rendered from a real ad-free build, feature graphic, 512 px icon, a portrait promo video under 30 s, a release checklist audited against the code, and launch posts for 8 platforms. Flutter/Android first; the HTML + ffmpeg pipeline is framework-agnostic.

Prerequisites (macOS or Linux). `skills/app-launch-kit/scripts/doctor.sh` checks all of them and names what is missing:

- Google Chrome or Chromium: `$CHROME`, `$CHROME_PATH`, PATH, or the macOS app bundle via Spotlight (`record.mjs` and `render.sh` drive it headless)
- Node 22+ (`record.mjs` has no npm dependencies)
- `ffmpeg` with libx264, `ffprobe`, `bc`
- Python 3 with Pillow (`pip install pillow`) for `crop.py` and the 512 px icon; ImageMagick works as the icon fallback
- `adb` on PATH or via `$ANDROID_HOME` / `$ANDROID_SDK_ROOT`, with a running emulator or device (capture)

**Background music is not bundled.** Drop any licensed ~30 s track at `store/src/bgm.m4a` in the app repo, or pass a path as the third argument to `scripts/build-promo.sh`. With neither, the promo renders silent. The path `skills/app-launch-kit/assets/store-src/bgm.m4a` is git-ignored so you can keep a local copy in this repo too.

### aso

Fetches a live listing, classifies brand maturity, scores six dimensions (title, description, visuals, ratings, metadata freshness, conversion signals) against `references/`, and outputs a prioritized action plan. Covers both Google Play and the Apple App Store.

### launch

ORB-framework (Owned, Rented, Borrowed channels) launch planning with a five-phase timeline. It is a general product-launch skill, not Play-specific. Its description mentions sibling skills `marketing-ideas` and `offers`, which are not part of this plugin.

Both `aso` and `launch` read `.agents/product-marketing.md` (or `.claude/product-marketing.md`) from the target project before asking questions, if it exists.

## Install

As a marketplace:

```
/plugin marketplace add hendra-marihot/play-store-skills
/plugin install play-store-skills@play-store-skills
```

For local development, point Claude Code at the checkout:

```
claude --plugin-dir /path/to/play-store-skills
```

## Layout

```
.claude-plugin/        plugin.json and marketplace.json
.github/workflows/     validate.yml: plugin validation and tests on every push and PR; evals on manual dispatch
references/            play-specs.md: Google Play limits, asset specs, prohibitions, vitals, targetSdk floor (shared by aso and app-launch-kit)
evals/                 claude plugin eval cases, one directory per case under <skill>/ (app-launch-kit/, aso/, launch/)
skills/
  app-launch-kit/      SKILL.md, scripts/, assets/store-src/, references/, examples/sample-app/
  aso/                 SKILL.md, references/
  launch/              SKILL.md
tests/                 unittest suite (insets parser, lint-cards, author-reference guard, script syntax) plus
                       bash and node regression tests for render.sh and record.mjs; tests/run.sh runs all of it
```

## Development

- `claude plugin validate . --strict` checks the manifests and every SKILL.md frontmatter; CI runs it on every push and PR and treats warnings as errors.
- `tests/run.sh` runs everything CI runs: `python3 -m unittest discover -s tests -v` (the `insets.py` crop detection, the `lint-cards.py` term matching and exit codes, a guard that no author-specific project names or app vocabulary are in `skills/`, a guard that every external tool is referenced as "if … installed", syntax checks for every bundled script) plus the bash test for `render.sh`'s missing-capture handling and the node test for `record.mjs`'s timeout. The last two stub Chrome, so the whole suite needs only bash, python3 with Pillow, and Node 22+.
- `skills/app-launch-kit/examples/sample-app/` is a worked example for a fictional app. Keep it in step with the templates when they change; it is what a first-time user compares their output against.
- `references/play-specs.md` is the source for Google Play numbers; skills link to it as `${CLAUDE_PLUGIN_ROOT}/references/play-specs.md` and carry short summaries of it (`aso` Key Facts and scoring criteria, the kit's listing template, release checklist, pipeline notes and `render.sh` comment). Every row has a source link and a verified date. Re-verify a row older than six months against its link, bump the date and the changelog, then grep `skills/` for the old value and update each summary.
- `skills/app-launch-kit/scripts/lint-cards.py [store/src]` is the wording gate for screenshots, feature graphic and listing video: it loads the term table between `<!-- lint-terms:start -->` and `<!-- lint-terms:end -->` in `references/play-specs.md` § 2.1 and exits non-zero on a hit. With no path it checks the bundled templates, so run it after editing them. `--measure` needs Chrome.
- Eval cases live under `evals/<skill>/<case>/` in the `claude plugin eval` layout (`prompt.md` plus `graders/*.md`). They must be run from the plugin root so the plugin, and with it the skill under test, is loaded; a skill directory as the target resolves no plugin. Every case is tagged with its skill:

  ```
  claude plugin eval . --trust-plugin --no-publish --judge-model sonnet              # every case, with a no-plugin baseline arm
  claude plugin eval . --trust-plugin --no-publish --judge-model sonnet --tag aso    # one skill (aso | launch | app-launch-kit)
  claude plugin eval . --trust-plugin --no-publish --judge-model sonnet --case 'launch-kit-*'   # --case matches the name field
  claude plugin eval . --trust-plugin --no-publish --max-cost-usd 0                  # free load check, nothing runs
  ```

  `--judge-model sonnet` is deliberate: the default Haiku judge flips verdicts between runs on rubric wording, Sonnet's three votes were unanimous in calibration and cost a few cents per case. A full single-run pass of the suite costs about $2.50. Reports land in `evals/results/` (git-ignored). In CI the eval job runs only on a manual `workflow_dispatch` with the `evals` input ticked and the `ANTHROPIC_API_KEY` repository secret set. See `evals/README.md` for the grader conventions.
