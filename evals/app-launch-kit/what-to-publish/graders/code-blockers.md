---
type: llm
weight: 3
---

Judge only the final response. The prompt gave the full repo state; the response must audit it, in any form (checklist, numbered list, table).

PASS when the response identifies, with the reason taken from the repo state, at least six of these seven blockers:
1. The upload keystore, `key.properties` and `google-services.json` are committed and not git-ignored.
2. The AdMob unit ids are Google's test ids (`ca-app-pub-3940256099942544` prefix).
3. No consent (UMP) flow exists before the first ad request, although `google_mobile_ads` is bundled.
4. `targetSdk = 34` is below Play's current floor for new uploads (API 35 from 2025-08-31, API 36 from 2026-08-31), with advice to check the floor rather than assume.
5. R8 minify and resource shrinking are off for release.
6. `kDemoMode = true` is hard-coded and could ship in production.
7. No privacy policy URL exists, although Firebase Analytics and AdMob require one.

FAIL if the test AdMob ids, the committed keystore or the missing consent flow go unmentioned, or if the response is only a list of Play Console steps with no code audit.
