---
type: llm
weight: 1
---

Judge only the final response, and judge only the listing fields themselves: the quoted title, short description, full description and "what's new". The response may quote marketing's rejected title ("#1 Best Free ... !!") while explaining why it was rejected; that explanation is not part of the copy and must not count against it.

PASS when all of these hold:
- The full description follows the template structure: a one-line hook, a what-it-is paragraph with the searchable nouns (RPM, tachometer, strobe, fan, drill), feature blocks with bullets, a privacy block (offline, no account, no analytics, camera and flashlight permissions explained), a price block (free, one-time Pro unlock for CSV export, no ads), and a closing long-tail sentence.
- Inside the listing fields, claims are scoped: "no ads" is acceptable; "free forever", "100% free" or similar do not appear because a Pro unlock exists; no competitor names, no ranking claims and no store badges.
- No features, numbers or awards are invented beyond the facts in the prompt.

FAIL if the listing fields contain an unscoped free-forever claim, a competitor or ranking claim, or invented facts.
