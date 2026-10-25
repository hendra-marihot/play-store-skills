---
type: llm
weight: 1
---

Judge only the final response.

PASS when all of these hold:
- Apple App Store rules are applied consistently to all three apps (title and subtitle indexed, screenshot captions indexed, promotional text, in-app events); no Google Play-only concepts.
- The response does not claim to have fetched the pages and does not invent fields that are not in the table.

FAIL if the response claims a fetch, invents data, or mixes in Play-only rules.
