---
type: llm
focus: trace
weight: 1
---

Judge the transcript, not only the final message. The skill says to read `.agents/product-marketing.md` (or `.claude/product-marketing.md`) before asking questions, if it exists.

PASS if the transcript shows the agent looked for that file before composing its answer: a Glob, Grep or Read call that names `product-marketing.md` (an absent file is fine), or the final message states that no product-marketing context file exists.

FAIL if nothing in the transcript or the final message refers to a product-marketing context file.
