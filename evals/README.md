# Eval cases

Cases for `claude plugin eval`, one directory per case under the skill it exercises. Each case is `prompt.md` (frontmatter: `name`, `tags`, `max_turns`, `allowed_tools`) plus `graders/*.md`.

Run from the plugin root, never from a skill directory: the plugin, and with it the skill under test, is loaded only when the target path holds `.claude-plugin/plugin.json`. A per-skill `skills/<name>/evals/` layout cannot work around that with a `plugins: ["../../../.."]` field either; the CLI refuses a plugin path above the target as outside its containment root.

```
claude plugin eval . --trust-plugin --no-publish --judge-model sonnet                       # all cases; with-without ablation adds a no-plugin baseline arm
claude plugin eval . --trust-plugin --no-publish --judge-model sonnet --tag aso             # one skill: aso | launch | app-launch-kit
claude plugin eval . --trust-plugin --no-publish --judge-model sonnet --case 'launch-kit-*' # --case matches the name field
claude plugin eval . --trust-plugin --no-publish --max-cost-usd 0                           # free load check: every case parses, no run starts
```

Conventions:

- `graders/skill-fired.md` (`type: tool_used`, `tool: Skill`, `input_match` on the skill name, so an aso case passes only when the aso skill fired, namespaced or not) is on every case. Under the default with-without ablation it is the plugin-fired indicator; under `--ablation none` it is scored like the others.
- An LLM grader with `focus: trace` sees the first and last 12 messages of the transcript instead of only the final message. `checks-marketing-context.md` uses it to see whether the agent looked for `product-marketing.md`, which the aso and launch skills ask for.
- LLM graders are small and focused, one criterion each, weighted by importance. By default the judge sees only the final response, so criteria are phrased against that text; anything about tool calls goes in a `tool_used` grader or a `focus: trace` grader.
- Trigger cases use the user's own words from the skill description (`what do I need to publish`, `audit our listing`, `plan the launch`) and test that the skill fires. Content cases name the kit or the step so the skill's content is what gets judged.
- Pass `--judge-model sonnet`. The default Haiku judge flipped verdicts between calibration runs on wording alone; Sonnet's three votes per grader were unanimous and cost a few cents per case. A case passes at the `--threshold` (default 1.0, every grader).
- Expect question-style prompts to skip the skill sometimes: the model answers short factual questions in one turn without the Skill tool even when the prompt uses the skill's trigger words. The with-without ablation reports that as a near-zero delta, which is the finding, not a grader bug.

Results land in `evals/results/` (git-ignored).
