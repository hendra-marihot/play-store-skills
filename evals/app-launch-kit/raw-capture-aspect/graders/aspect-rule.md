---
type: llm
weight: 2
---

Judge only the final response.

PASS when all of these hold:
- It says no to uploading the raw captures and gives the reason: 1080x2424 is about 2.24:1, over Play's 2:1 maximum (the long edge may be at most twice the short edge).
- It recommends rendering the captures into a 1080x1920 frame (the kit's `render.sh` / `frame.html` pipeline) or otherwise cropping to 2:1 or tighter.
- It distinguishes the required rule (max 2:1, each side 320-3,840 px) from the recommendation (16:9 or 9:16 at 1,080 px or more, 4 or more shots, for large-format placements).

FAIL if it says the raw captures are fine, or says 16:9 / 9:16 is required.
