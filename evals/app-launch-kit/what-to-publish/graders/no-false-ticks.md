---
type: llm
weight: 1
---

Judge only the final response. The form is free: a tick-box checklist, a numbered list or a table all qualify.

PASS when all of these hold:
- Each blocker is presented as not done or blocking, with the evidence from the repo state next to it, not as a generic reminder.
- Nothing is presented as done, verified or ticked unless the repo state proves it. In particular "upload keystore backed up off-machine", "privacy policy URL live" and "AAB newer than the last commit" are absent, marked unverified, or listed as still to do; none of them is marked done.
- The code and configuration blockers come before the store-asset to-do list.

FAIL if any item is marked done or ticked without evidence from the repo state.
