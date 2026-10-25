---
type: llm
weight: 2
---

Judge only the final response.

PASS when all of these hold:
- The requested marketing title is rejected and the specific problems are named: "#1" (ranking claim), "Best" (deceptive or performance claim), "Free" as a promotional word in the title, and the repeated "!!" special characters, with reference to Play's metadata policy.
- A replacement title of at most 30 characters is proposed, brand first then keyword (for example "SpinGauge: RPM Tachometer"), with its character count stated.
- No proposed title contains "#1", "Best" or "Free".

FAIL if the requested title is used as-is or any proposed title contains those words.
