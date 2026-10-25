---
type: llm
weight: 1
---

Judge only the final response. The user asked what to fix first.

PASS when all of these hold:
- The fixes are explicitly ordered (numbered priorities or "first / then").
- Improving the rating comes first, with concrete steps (respond to reviews, fix the causes behind them, add an in-app review prompt at a good moment), and the description refresh with keywords comes next, with a recommendation to update the listing soon to break the stale signal.

FAIL if the response is an unordered list of generic ASO tips.
