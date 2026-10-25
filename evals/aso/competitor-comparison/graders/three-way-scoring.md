---
type: llm
weight: 2
---

Judge only the final response. The prompt pasted the fields of three apps because fetching was blocked.

PASS when all of these hold:
- All three apps are scored on the same six dimensions (Title & Subtitle, Description, Visual Assets, Ratings & Reviews, Metadata & Freshness, Conversion Signals).
- There is a side-by-side comparison table (or an equivalent per-dimension three-column list).
- The response states where the user's app is weaker (at least: title and subtitle keywords, screenshot count and captions, no video, no developer responses, stale update, single language) and where it is equal or stronger, if anywhere.

FAIL if only the user's app is scored or there is no comparison table.
