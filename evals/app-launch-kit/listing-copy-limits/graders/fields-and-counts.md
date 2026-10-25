---
type: llm
weight: 2
---

Judge only the final response. Do not try to count characters yourself; judge the counts the response states.

PASS when all of these hold:
- A title, a short description, a full description and a "what's new" entry are each given with a stated character count, and every stated count is at or under its limit: 30, 80, 4,000 and 500.
- The title is visibly short (a handful of words) and the short description is one sentence, consistent with their stated counts.
- Store settings are listed: category Tools, contains ads = no, in-app purchases = yes, target audience 13+.

FAIL if any field has no character count, a stated count exceeds its limit, or the store settings are missing.
