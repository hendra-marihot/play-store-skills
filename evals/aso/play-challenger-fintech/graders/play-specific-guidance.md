---
type: llm
weight: 1
---

Judge only the final response.

PASS when all of these hold:
- It states that the full description is searchable text on Google Play and that there is no hidden keyword field, and it recommends a keyword strategy for the description (natural density, no stuffing).
- It mentions the feature graphic requirement (1024x500) or checks whether one exists.

FAIL if the description is described as not indexed, or if a hidden keyword field is suggested for Google Play.
