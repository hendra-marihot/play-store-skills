# Google Play listing copy (en-US)

Limits are hard; the console truncates silently. Count characters before pasting.

## Title (30 max)

`<App>: <3-word hook>` — brand first, primary keyword second. No emoji, no ALL CAPS, no "free"/"best".

## Short description (80 max)

One sentence. Outcome + two features + the trust line. This is the only copy most people read.

## Full description (4000 max)

Structure (filled example: `examples/sample-app/store/copy/listing-en.md`):

1. One-line hook that restates the positioning. No throat-clearing.
2. Two-sentence "what it is" paragraph with the concrete nouns people search for.
3. Emoji-headed feature blocks (`🧠 SECTION` then `• bullet` lines, 3-5 bullets each). One block per tab/screen.
4. Privacy block (`🔒`): what leaves the device (ideally nothing), what permissions and why.
5. Price block (`🆓`): free / ads / IAP, stated plainly.
6. Permission disclosure line if the app needs a sensitive one (usage access, accessibility, location).
7. Closing "Perfect for anyone who wants …" sentence stuffed with the long-tail keywords.

Rules: sentences under 20 words, no hedging, no competitor names, no "#1" claims, no store badges in text.

**Scope every claim to where it is true.** An ad-funded app never gets a bare "NO ADS" / "AD-FREE" label, a
freemium app never gets "FREE FOREVER", an app with analytics never gets "NO TRACKING". Bind the claim to its
scope in the same phrase ("ads pause while you focus", "free, no Pro tier"). Grep every pill, headline, and
social line for the unscoped version before shipping; Play review and Reddit both check. On Play screenshots,
the feature graphic and the video, price and promo words are out even when true ("free" included), as are
ranking and call-to-action copy: `${CLAUDE_PLUGIN_ROOT}/references/play-specs.md` § 2.1, enforced by
`scripts/lint-cards.py`. Scoped price claims belong in the description.

## Bahasa Indonesia listing (`store/copy/listing-id.md`)

Write it in everyday spoken Indonesian, never formal "bahasa baku": "kamu" register with nggak, udah, aja, buat, bakal; verbs like pamerin, benerin. No "lo/gue" unless asked. Keep product names, feature names and English UI labels as the app shows them. Reuse the app's own localised terms: read its Indonesian ARB or strings file (`lib/l10n/app_id.arb`, `res/values-in/strings.xml`) and use the same words for every feature, screen and status the UI names, so the listing and the app agree. Do not invent a new translation for something the app already names. Same character limits as English; count them.

## What's new (500 max)

"First release." + one sentence of features + the privacy line.

## Store settings

- Category (+ alternative). Tags (5).
- Contains ads: yes/no. In-app purchases: yes/no.
- Target audience: 13+ unless the product is for kids. Under-13 triggers Families Policy (no personalised ads).

## Asset specs

Specs live in `${CLAUDE_PLUGIN_ROOT}/references/play-specs.md` (plugin root, two directories above
this skill); every row there has a source link and a verified date. Do not copy numbers here. What
the kit renders, and why it passes:

| Asset | Kit output | Why it passes |
|---|---|---|
| Icon | `app_icon-512.png`, 512×512 PNG with alpha | Required; ≤ 1 MB; full-bleed square, Play rounds it |
| Feature graphic | `feature-graphic.png`, 1024×500 | Required to publish; doubles as the video's cover image |
| Phone screenshots | 8 × 1080×1920 PNG | Hard rule: 2 in total to publish, up to 8 per type, 320-3840 px per side, long edge ≤ 2× short. 1080×1920 also meets the 9:16 ≥ 1080 px large-format recommendation (4+ shots). Never upload raw 1080×2424 captures: 2.24:1 fails the 2:1 rule |
| 7"/10" tablet | phone captures re-framed at `dw=760`, 1080×1920 | Optional on Play; Google's large-screen guidance is 4+ shots, 16:9 or 9:16, 1080-7680 px |
| Video | YouTube URL of `store/promo/*.mp4` | Required: public or unlisted, ads off, no age gate, embeddable. No length rule; Play may autoplay up to the first 30 s, muted, so the < 30 s promo is the listing video as-is |
