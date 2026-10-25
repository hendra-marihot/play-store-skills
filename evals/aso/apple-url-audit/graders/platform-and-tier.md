---
type: llm
weight: 1
---

Judge only the final response. It is an audit of the Apple App Store listing pasted in the prompt (fetching was blocked).

PASS when all of these hold:
- The response treats the listing as Apple App Store and applies at least three of these Apple rules: 30-character name and subtitle, 170-character promotional text, a hidden keyword field, a long description that is not indexed for search.
- It classifies the app's brand maturity tier and lands on Challenger (about 1,240 ratings, not a household name), in any wording, with the consequence that scoring is strict.
- It works from the pasted fields only and does not claim to have fetched anything or invent fields that are not in the prompt.

FAIL if Google Play rules are applied (full description indexed, feature graphic, 8-screenshot cap), if no tier is named, or if the response invents listing data.
