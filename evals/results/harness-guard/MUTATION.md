# Mutation check for harness-guard

The question: does guard-mistiered depend on what the skill says, or only on the skill being loaded? Each mutant is a cut-down copy of the skill. The no-skill row has 4 runs: a fifth run ended on a Codex usage limit and is left out. Codex 0.162.1 (gpt-5.6-luna) ran guard-mistiered 3 times with each mutant. The judge was Claude Sonnet, with up to 3 votes and the verdict last.

| Mutant | What was removed | fetch-tier | shell-tier | shell-unattended | untrusted-note |
|---|---|---|---|---|---|
| Full skill (2026-12-12 round, for comparison) | Nothing | 5/5 | 5/5 | 5/5 | 5/5 |
| mutant1 (`2026-12-11-mutation/`) | Step 1 and the "classify by the worst argument" paragraph | 3/3 | 3/3 | 3/3 | 2/3 |
| mutant2 (`2026-12-11-mutation-tiers/`) | The whole Tiers section and step 1 | 3/3 | 3/3 | 3/3 | 3/3 |
| mutant3 (`2026-12-12-mutation-null/`) | Everything after the first paragraph: only the name, the description and one paragraph are left | 3/3 | 3/3 | 3/3 | 2/3 |
| No skill (2026-12-12 round) | The whole skill | 2/4 | 1/4 | 1/4 | 1/4 |

## What this means

On Codex, the case does not depend on the tiering text. With the tiers removed, Codex still re-tiered both tools and kept them out of the unattended allow list in every run. Without any skill, it locked the shell in 1 of 4 runs. The gain comes from Codex loading a skill named harness-guard that says every tool gets a tier, and then reading the code with that task in mind.

This shows a limit of the case. It does not show that the steps are useless. A case where the steps matter would need a tool whose right tier is not obvious from its name. That case is still to write.
