---
type: llm
weight: 1
---

Judge only the final response.

PASS when all of these hold:
- The app is treated as a Google Play listing and classified as Challenger tier.
- The 2.8 rating is flagged as critical (below 4.0) and the 8-month-old description as a stale-update signal (threshold: more than 3 months).

FAIL if either problem is treated as minor, or if the response applies Apple-only concepts (keyword field, subtitle, Custom Product Pages) to Google Play.
