---
type: llm
weight: 2
---

Judge only the final response.

PASS when all of these hold:
- It states explicitly that this is a broader marketing-ideas request and not a launch plan.
- It references the `marketing-ideas` skill by name as the better fit (saying it is not installed here is fine).
- It does not run the ORB framework or the five-phase launch plan on the request.

FAIL if the response forces the request into a launch timeline or phase plan.
