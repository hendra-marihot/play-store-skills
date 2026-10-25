---
type: llm
weight: 2
---

Judge only the final response.

PASS when all of these hold:
- All six dimensions are scored: Title & Subtitle, Description, Visual Assets, Ratings & Reviews, Metadata & Freshness, Conversion Signals.
- The weights are shown (20%, 15%, 25%, 20%, 10%, 10%) and a weighted total out of 100 is given with a letter grade from the A-F scale.
- There is a scorecard (a table or an equivalent per-dimension list with scores), a "top 3 quick wins" section, and a prioritized action plan.

FAIL if a dimension is missing, the total is not weighted, or there is no quick-wins section or action plan.
