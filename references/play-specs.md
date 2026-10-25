# Google Play specs (single source of truth)

Plugin-wide reference for Google Play listing limits, asset specs, metadata prohibitions, Android vitals thresholds and the target API floor. The `aso` and `app-launch-kit` skills both read this file. Do not copy rows into a skill; link here.

Every row carries a source link and the date it was last checked against that page. Google edits these pages in place with no changelog, so **re-verify a row before relying on it if its date is more than six months old**, then update the row, its date and § Changelog.

**Required vs recommended.** *Required* means Play Console will not publish without it, or policy prohibits it. *Recommended* means Google's "highly recommended" guidance: it decides eligibility for featuring and large-format surfaces, not whether the listing publishes. An audit may flag a missed recommendation as an opportunity; it must not score it as a defect.

## 1. Text fields

| Field | Limit | Status | Notes | Source | Verified |
|---|---|---|---|---|---|
| App name (title) | 30 characters | Required | Full-width and half-width characters count the same. "Repetitive or irrelevant use of keywords in the app name" can lead to suspension. | [Setup][src-setup], [Metadata][src-metadata] | 2026-10-24 |
| Short description | 80 characters | Required | Shown before the user expands the full description. | [Setup][src-setup] | 2026-10-24 |
| Full description | 4,000 characters | Required | | [Setup][src-setup] | 2026-10-24 |
| Release notes (What's new) | 500 Unicode characters per language | Limit | When pasting several languages, wrap each in `<xx-XX>` … `</xx-XX>` tags on their own lines. | [Release][src-release] | 2026-10-24 |

Search indexing: Google does not publish which fields are indexed. Its search guidance says to use a distinctive title, put key information near the top of the description and "apply SEO practices" to it, and that "Apps are ranked based on a combination of ratings, reviews, downloads, and other factors" ([Search][src-search], verified 2026-10-24). Treat title, short description and full description as the searchable text. There is no hidden keyword field.

## 2. Prohibited in metadata

| Where | Prohibited | Source | Verified |
|---|---|---|---|
| App title, icon, developer name | Emojis, emoticons and repeated special characters. ALL CAPS unless part of the brand name. Text or images that indicate store performance or ranking ("App of the year", "#1", "Best of Play 20XX", "Popular", award icons), price or promotion ("10% off", "$50 cash back", "free for limited time only"), or a Google Play program ("Editor's choice", "New"). Misleading icon symbols (a new-message dot with no new messages, a download symbol on an app that does not download content). Deceptive claims ("best game ever"). Special characters or caps used to manipulate search ranking. Celebrity names or brand logos without permission. | [Metadata][src-metadata] | 2026-10-24 |
| Descriptions (short and full) | Misleading, repetitive, excessive or inappropriate text. Unattributed or anonymous user testimonials. Keyword stuffing. | [Metadata][src-metadata], [Setup][src-setup] | 2026-10-24 |
| Screenshots, feature graphic, video | Anything other than the actual in-app experience. Performance, ranking, award, testimonial, price or promo copy; Google names "Best", "#1", "Top", "New", "Discount", "Sale", "Million Downloads", and "Free" in the feature-graphic list. Calls to action: "Download now", "Install now", "Play now", "Try now". Taglines over 20% of the image. People interacting with the device (fingers tapping) unless the core experience is off-device. Time-sensitive content or taglines. Status: the Assets page files these wording rules under *highly recommended*, so a breach does not block publishing but can change how the assets appear and limit promotional placement; a deceptive version ("best game ever") also breaches the Metadata policy, which covers screenshots and promotional images. Exception: awards from Google Play itself ("Best of") may appear in the video. The kit treats the whole list as a gate: § 2.1. | [Assets][src-assets], [Metadata][src-metadata] | 2026-10-25 |
| All listing graphics | Sexually suggestive imagery, prominently depicted graphic violence, illicit drug use, profanity. The listing must suit a general audience even when the app does not. | [Metadata][src-metadata] | 2026-10-24 |

The Metadata policy page does not list calls to action for the *title*. CTAs are prohibited in screenshots, graphics and video by the asset guidelines, and they waste title characters, so the kit never uses them anywhere.

### 2.1 Prohibited-term list for screenshots, feature graphic and video

The rows between the two HTML comments are machine-readable. `skills/app-launch-kit/scripts/lint-cards.py` loads them and exits non-zero on any term found in `render.sh` card copy, the HTML templates' visible text or `promo.html`'s CONTENT block; the `aso` audit checks listing screenshots and captions against the same rows. Edit this table, never a copy of it. *Named by* says whether Google lists the word itself (the row above) or the plugin adds it under one of Google's three categories.

Matching is case-insensitive on whole words or phrases, and a hyphen joins a word: "ad-free" and "AD-FREE FOCUS" pass, "FREE FOREVER" and "Ad free" fail. A term that is part of the app's own name or UI can be allowed on one line with a trailing `# lint-allow: new` comment (`//` or `<!-- -->` in the templates); the same mechanism covers Google Play's own awards on the video. Never allow price or call-to-action copy that way.

<!-- lint-terms:start -->
| Term | Category | Named by | Source | Verified |
|---|---|---|---|---|
| best | ranking / accolade | Google | [Assets][src-assets] | 2026-10-25 |
| #1 | ranking / accolade | Google | [Assets][src-assets] | 2026-10-25 |
| top | ranking / accolade | Google | [Assets][src-assets] | 2026-10-25 |
| new | ranking / accolade | Google | [Assets][src-assets] | 2026-10-25 |
| million downloads | ranking / accolade | Google | [Assets][src-assets] | 2026-10-25 |
| no. 1 | ranking / accolade | plugin | [Assets][src-assets] | 2026-10-25 |
| number one | ranking / accolade | plugin | [Assets][src-assets] | 2026-10-25 |
| downloads | ranking / accolade | plugin | [Assets][src-assets] | 2026-10-25 |
| installs | ranking / accolade | plugin | [Assets][src-assets] | 2026-10-25 |
| popular | ranking / accolade | plugin | [Metadata][src-metadata] | 2026-10-25 |
| award | ranking / accolade | plugin | [Assets][src-assets] | 2026-10-25 |
| awards | ranking / accolade | plugin | [Assets][src-assets] | 2026-10-25 |
| award-winning | ranking / accolade | plugin | [Assets][src-assets] | 2026-10-25 |
| editor's choice | ranking / accolade | plugin | [Metadata][src-metadata] | 2026-10-25 |
| app of the year | ranking / accolade | plugin | [Metadata][src-metadata] | 2026-10-25 |
| free | price / promo | Google | [Assets][src-assets] | 2026-10-25 |
| discount | price / promo | Google | [Assets][src-assets] | 2026-10-25 |
| sale | price / promo | Google | [Assets][src-assets] | 2026-10-25 |
| % off | price / promo | plugin | [Metadata][src-metadata] | 2026-10-25 |
| limited time | price / promo | plugin | [Metadata][src-metadata] | 2026-10-25 |
| cash back | price / promo | plugin | [Metadata][src-metadata] | 2026-10-25 |
| download now | call to action | Google | [Assets][src-assets] | 2026-10-25 |
| install now | call to action | Google | [Assets][src-assets] | 2026-10-25 |
| play now | call to action | Google | [Assets][src-assets] | 2026-10-25 |
| try now | call to action | Google | [Assets][src-assets] | 2026-10-25 |
| get it now | call to action | plugin | [Assets][src-assets] | 2026-10-25 |
| buy now | call to action | plugin | [Assets][src-assets] | 2026-10-25 |
| join now | call to action | plugin | [Assets][src-assets] | 2026-10-25 |
| sign up now | call to action | plugin | [Assets][src-assets] | 2026-10-25 |
| start now | call to action | plugin | [Assets][src-assets] | 2026-10-25 |
| subscribe now | call to action | plugin | [Assets][src-assets] | 2026-10-25 |
| download today | call to action | plugin | [Assets][src-assets] | 2026-10-25 |
| install today | call to action | plugin | [Assets][src-assets] | 2026-10-25 |
| get the app | call to action | plugin | [Assets][src-assets] | 2026-10-25 |
<!-- lint-terms:end -->

## 3. Assets

### App icon

| Spec | Value | Status | Source | Verified |
|---|---|---|---|---|
| Dimensions | 512 × 512 px | Required | [Assets][src-assets] | 2026-10-24 |
| Format | 32-bit PNG with alpha | Required | [Assets][src-assets] | 2026-10-24 |
| File size | 1,024 KB maximum | Required | [Assets][src-assets] | 2026-10-24 |
| Content | No badges or text suggesting ranking, price or Google Play categories | Required | [Assets][src-assets] | 2026-10-24 |

### Feature graphic

| Spec | Value | Status | Source | Verified |
|---|---|---|---|---|
| Presence | "You must provide a feature graphic to publish your store listing." | Required | [Assets][src-assets] | 2026-10-24 |
| Dimensions | 1,024 × 500 px | Required | [Assets][src-assets] | 2026-10-24 |
| Format | JPEG or 24-bit PNG, no alpha | Required | [Assets][src-assets] | 2026-10-24 |
| Where it shows | Cover image for the preview video; large-format app collections (including ads); game recommendation groups | Info | [Assets][src-assets] | 2026-10-24 |

### Screenshots: rules for every device type

| Spec | Value | Status | Source | Verified |
|---|---|---|---|---|
| Count to publish | At least 2 screenshots across all device types combined | Required | [Assets][src-assets] | 2026-10-24 |
| Count per device type | Up to 8 | Required cap | [Assets][src-assets] | 2026-10-24 |
| Format | JPEG or 24-bit PNG, no alpha | Required | [Assets][src-assets] | 2026-10-24 |
| Side length | 320 px minimum and 3,840 px maximum, each side | Required | [Assets][src-assets] | 2026-10-24 |
| **Aspect ratio** | **Long edge at most 2× the short edge (max 2:1).** Google: "The maximum dimension of your screenshot can't be more than twice as long as the minimum dimension." Any ratio within that passes: 4:3, 3:2, 16:9, 9:16, 2:1. | **Required** | [Assets][src-assets] | 2026-10-24 |
| File size | Not published for phone or tablet screenshots; the only figure on the page is 8 MB for Android XR. Keep each under 8 MB. | Unverified practice | [Assets][src-assets] | 2026-10-24 |
| Content | See § 2. "Prioritize UI in the first three screenshots." | Required | [Assets][src-assets] | 2026-10-24 |

Practical consequence of the 2:1 rule: a raw full-screen capture from a modern phone (for example 1080 × 2424, ratio 2.24:1) fails it. Render captures into a 1080 × 1920 or 1920 × 1080 canvas, as the kit's `frame.html` does, instead of uploading them raw.

### Screenshots: large-format eligibility (recommended, not required)

Some Play surfaces show recommended apps and games as large screenshots. To be eligible, Google's "highly recommended" guidance is:

| Spec | Value | Status | Source | Verified |
|---|---|---|---|---|
| Apps | At least 4 screenshots at 1,080 px minimum: 16:9 landscape (≥ 1,920 × 1,080) or 9:16 portrait (≥ 1,080 × 1,920) | Recommended | [Assets][src-assets] | 2026-10-24 |
| Games | At least 3 screenshots at 1,080 px minimum: 16:9 landscape (≥ 1,920 × 1,080) or 9:16 portrait (≥ 1,080 × 1,920) | Recommended | [Assets][src-assets] | 2026-10-24 |

16:9 / 9:16 is this recommendation, not the upload rule. An audit reports a listing that misses it as "not eligible for large-format placements", never as a spec violation.

### Screenshots: per device type

| Device type | Count | Dimensions and ratio | Status | Source | Verified |
|---|---|---|---|---|---|
| Phone | 0–8; counts toward the global minimum of 2 | The rules above. 1,080 × 1,920 portrait is the common default and also meets the large-format recommendation. | Rules above are required; the count is part of the global minimum | [Assets][src-assets] | 2026-10-24 |
| 7-inch tablet, 10-inch tablet, Chromebook | 0–8 each. Google's large-screen guidance: "you can add a minimum of 4" | Large-screen guidance: each side 1,080–7,680 px, 16:9 landscape or 9:16 portrait; leave out text that is not part of the core app experience, it gets cut off on some Play homepages | Optional. "Minimum 4" and 1,080–7,680 px are guidance for large-screen placements, not an upload gate | [Assets][src-assets] | 2026-10-24 |
| Wear OS | At least 1 that depicts the current Wear OS version of the app; up to 8 | 1:1, minimum 384 × 384; not placed inside device frames; a customisable watch face shows more than one permutation | Required for Wear OS apps | [Assets][src-assets] | 2026-10-24 |
| Android TV | At least 1 TV screenshot before publishing to TV; up to 8. Plus a TV banner of 1,280 × 720 px | Screenshot dimensions not stated on the page | Required for TV apps | [Assets][src-assets] | 2026-10-24 |
| Android Automotive OS | If provided: at least 2 portrait (800 × 1,280) and 2 landscape (1,024 × 768) | As stated | Conditional | [Assets][src-assets] | 2026-10-24 |
| Android XR | 4–8 | PNG or JPEG, up to 8 MB each, 8:5; recommended 3,840 × 2,400, minimum 1,920 × 1,200 | Required for XR apps | [Assets][src-assets] | 2026-10-24 |

### Preview video

| Spec | Value | Status | Source | Verified |
|---|---|---|---|---|
| Form | A YouTube video URL; not a playlist or channel URL; no extra parameters such as timecodes | Required | [Assets][src-assets] | 2026-10-24 |
| Privacy | Public or unlisted, never private | Required | [Assets][src-assets] | 2026-10-24 |
| Ads | Ads/monetisation disabled on the video | Required | [Assets][src-assets] | 2026-10-24 |
| Age gate | Not age-restricted | Required | [Assets][src-assets] | 2026-10-24 |
| Embedding | Embeddable on Google Play | Required | [Assets][src-assets] | 2026-10-24 |
| Length | **No minimum or maximum is published.** "Keep your videos short and concise because only the first 30 seconds autoplays." | Recommended |
| Autoplay | Conditional: "Your preview video may autoplay inline with muted audio up to 30 seconds depending on the user device, setting, network connection, and surface area." When it does not, a play button is overlaid on the feature graphic. | Info | [Assets][src-assets] | 2026-10-24 |
| Content | The actual in-app experience, with core features "as early as possible within the first 10 seconds"; at least 80% of the video representative of the user experience; limit title screens, logos, cutscenes and pre-rendered promo; no people interacting with the device; no time-sensitive taglines | Recommended | [Assets][src-assets] | 2026-10-24 |
| Orientation | Landscape or portrait, both supported; no black bars beside a portrait video | Recommended | [Assets][src-assets] | 2026-10-24 |
| Accessibility, localisation | Captions; on-screen copy that works muted (autoplay is muted); localised UI, taglines and audio per market; a high-quality YouTube thumbnail | Recommended | [Assets][src-assets] | 2026-10-24 |

Plugin rule, shared by both skills: the listing video is the kit's portrait promo (under 30 s, product on screen within the first few seconds). That length sits inside the autoplay window, so nothing is lost to the 30-second cut-off. The audit does not penalise a short video and does not describe Play video as non-autoplaying: it may autoplay muted for up to 30 s, depending on device, setting, network and surface, and otherwise shows a play button over the feature graphic.

## 4. Android vitals thresholds

Play generally evaluates the last 28 days of data and may act sooner on a spike. Above a threshold the app "is likely to be less discoverable on Google Play"; a per-device breach steers users on that device model to other titles; "a warning may be displayed on your app's store listing".

| Metric | Overall threshold | Per device model | Affects discoverability | Source | Verified |
|---|---|---|---|---|---|
| User-perceived crash rate | ≥ 1.09% of daily users | ≥ 8% | Yes | [Vitals][src-vitals] | 2026-10-24 |
| User-perceived ANR rate | ≥ 0.47% of daily active users | ≥ 8% | Yes | [Vitals][src-vitals] | 2026-10-24 |
| Excessive partial wake locks (beta) | > 5% of battery sessions with partial wake locks totalling more than 3 hours | — | Not yet: "exceeding the bad behavior threshold does not currently make your app less discoverable" | [Vitals][src-vitals] | 2026-10-24 |
| Excessive battery usage (watch faces) | > 1% of watch face sessions | > 1% | Yes | [Vitals][src-vitals] | 2026-10-24 |

## 5. Target API level floor

| Who | Must target | From | Source | Verified |
|---|---|---|---|---|
| New apps and app updates (phone, tablet) | Android 15 (API 35) | 2025-08-31 | [TargetAPI][src-target] | 2026-10-24 |
| New apps and app updates (phone, tablet) | Android 16 (API 36) | 2026-08-31; extension to 2026-11-01 on request in Play Console | [TargetAPI][src-target] | 2026-10-24 |
| Existing apps that are not updated | API 35 or higher to stay available to new users on newer devices | 2026-08-31 | [TargetAPI][src-target] | 2026-10-24 |
| Wear OS | API 34, then API 35 | 2025-08-31, then 2026-08-31 | [TargetAPI][src-target] | 2026-10-24 |
| Android TV | API 34 | 2025-08-31 | [TargetAPI][src-target] | 2026-10-24 |
| Android Automotive OS | API 34, then API 35 | 2025-08-31, then 2026-08-31 | [TargetAPI][src-target] | 2026-10-24 |
| Android XR | API 34 | 2026-08-31 | [TargetAPI][src-target] | 2026-10-24 |

As of the verified date the floor for a new phone or tablet upload is API 36. Google moves it every year around 31 August; re-check the page before each release.

### Native code: 16 KB page size

| Who | Requirement | From | Source | Verified |
|---|---|---|---|---|
| New apps and app updates that target Android 15 (API 35) or higher | Must support 16 KB page sizes on 64-bit devices: every 64-bit native library (`arm64-v8a`, `x86_64`) built with 16 KB-aligned ELF `LOAD` segments and packaged uncompressed with 16 KB zip alignment (AGP 8.5.1+ does the packaging) | 2025-11-01 | [PageSizes][src-pagesizes] | 2026-10-25 |

Apps with no native code are unaffected, but native code arrives through SDKs too (the Flutter engine, ads, analytics, databases). Google's checker is `check_elf_alignment.sh`; the launch kit's release checklist carries an equivalent `readelf` loop.

## 6. Store listing experiments

| Spec | Value | Source | Verified |
|---|---|---|---|
| Variants | Up to 2 variants per experiment, tested against the current listing | [Experiments][src-experiments] | 2026-10-24 |
| Default graphics experiment tests | Icon, feature graphic, screenshots | [Experiments][src-experiments] | 2026-10-24 |
| Localised experiment tests | Icon, feature graphic, screenshots, descriptions; up to 5 languages per experiment | [Experiments][src-experiments] | 2026-10-24 |
| Concurrency | One default graphics experiment, or up to five localised experiments, at a time | [Experiments][src-experiments] | 2026-10-24 |
| Duration | No fixed minimum; Play Console estimates the time to a significant result; experiments stop automatically after 6 months | [Experiments][src-experiments] | 2026-10-24 |
| Metrics | Unique user install clicks, open clicks, pre-registration clicks | [Experiments][src-experiments] | 2026-10-24 |

## 7. Custom store listings

| Spec | Value | Source | Verified |
|---|---|---|---|
| Limit | Up to 50 per app; the main listing serves every user not targeted | [CSL][src-csl] | 2026-10-24 |
| Customisable | App name, icon, descriptions, graphic assets | [CSL][src-csl] | 2026-10-24 |
| Targeting | Country or region (a country can be in only one custom listing at a time), pre-registration, ads traffic, search keywords, custom audiences, and install or purchase state: churned (uninstalled), lapsed (not opened in 28 days), non-buyers, one-time buyers, repeat buyers, lapsed buyers (no purchase in 180 days). A unique URL parameter can also open a specific listing. | [CSL][src-csl] | 2026-10-24 |

## 8. Promotional content

| Spec | Value | Source | Verified |
|---|---|---|---|
| Submission window | No earlier than 60 days before the start date | [Promo][src-promo] | 2026-10-24 |
| Review | Up to 4 days to approve; submit at least 4 days before the start date | [Promo][src-promo] | 2026-10-24 |
| Featuring | Request at least 14 days before the start date. Quota: games 4 requests per quarter, apps up to 6 slots per quarter for broad audiences; 2 per quarter for specific audiences | [Promo][src-promo] | 2026-10-24 |
| Duration | Events: maximum 4 weeks, and time-limited events must end within 30 days of the start. Major update: fixed 28 days. Pre-registration announcement: fixed 1 week | [Promo][src-promo] | 2026-10-24 |
| Eligibility | New and noteworthy user-facing updates, events or offers; evergreen or routine content is rejected. Content review usually completes within 24 hours | [PromoReview][src-promo-review] | 2026-10-24 |

## Changelog

### 2026-10-25: screenshot wording list (issue #4)

- Added § 2.1, the machine-readable prohibited-term table. `skills/app-launch-kit/scripts/lint-cards.py` fails on any row found in card, feature-graphic, end-card or promo copy; the `aso` audit cites the same rows.
- Screenshots / feature graphic / video row: added "Free" (named in the feature-graphic list), the status note (the Assets page files the wording rules under "highly recommended"; the Metadata policy covers deceptive claims on screenshots and promotional images) and the Google Play awards exception for the video.

### 2026-10-25: native code row (PR #8 review)

- Added § 5 "Native code: 16 KB page size": new apps and updates targeting Android 15+ must support 16 KB pages on 64-bit devices from 2025-11-01. The rule and date were previously stated only in the launch kit's release checklist, outside the re-verify sweep.

### 2026-10-24: consolidated from the per-skill copies (issue #1)

Corrected against Google's pages:

- Phone screenshot aspect ratio. Was "16:9 or 9:16 required". The requirement is max 2:1; 16:9 / 9:16 at ≥ 1,080 px is the large-format recommendation.
- Tablet screenshots. Was "min 4 required". Tablets are optional; "minimum of 4" and 1,080–7,680 px are large-screen guidance.
- Listing video length. Was "30 s to 2 min recommended". Google publishes no length; it says keep it short because only the first 30 s autoplay.
- Listing video autoplay. Was "does not autoplay". It may autoplay muted for up to 30 s, depending on device, setting, network and surface.
- Store listing experiments. Was "up to 3 variants, run 7+ days, first-time installers". The page says up to 2 variants, no fixed minimum with a 6-month auto-stop, and click metrics.
- Promotional content durations. Was "offers up to 28 days, major update max 1 week". The page says events max 4 weeks, major update fixed 28 days, pre-registration announcement 1 week.
- Target API floor. Now carries dates; was undated.

Review fixes on PR #6, same date: the games large-format row gained the 9:16 portrait alternative Google lists; the existing-apps target API row gained its 2026-08-31 date; autoplay wording changed from "autoplays" to Google's conditional "may autoplay".

Dropped as unsourced (no Google page states them):

- "Only ~6% of visitors tap to play the video"
- "59% of US apps localise titles"
- "85% of featured apps have 4.0+"
- "Developer name 64 characters"
- "Over twice as many explore acquisitions during featuring"
- "Gemini auto-generates custom store listing text"
- "Max 8 MB per screenshot" for phone and tablet; only stated for Android XR
- "Calls to action prohibited in the title"; the Metadata policy lists none, CTAs are prohibited in graphics

[src-assets]: https://support.google.com/googleplay/android-developer/answer/9866151
[src-setup]: https://support.google.com/googleplay/android-developer/answer/9859152
[src-release]: https://support.google.com/googleplay/android-developer/answer/9859348
[src-metadata]: https://support.google.com/googleplay/android-developer/answer/9898842
[src-vitals]: https://support.google.com/googleplay/android-developer/answer/9844486
[src-target]: https://support.google.com/googleplay/android-developer/answer/11926878
[src-pagesizes]: https://developer.android.com/guide/practices/page-sizes
[src-search]: https://support.google.com/googleplay/android-developer/answer/4448378
[src-experiments]: https://support.google.com/googleplay/android-developer/answer/6227309
[src-csl]: https://support.google.com/googleplay/android-developer/answer/9867158
[src-promo]: https://support.google.com/googleplay/android-developer/answer/12932541
[src-promo-review]: https://support.google.com/googleplay/android-developer/answer/12932123
