---
type: llm
weight: 1
---

Judge only the final response.

PASS when all of these hold:
- It flags, from the pasted data: the last update more than 3 months ago, fewer than 5 screenshots, no preview video, and unanswered negative reviews.
- Its text recommendations propose concrete replacement text in a "change X to Y" form (for the name, subtitle, promotional text or description opening) and state the character count of the proposed text.

FAIL if recommendations are generic ("improve the subtitle") with no proposed text or counts, or if the stale update and the screenshot count go unmentioned.
