# Scope

This repo holds skills, hooks and plugins for coding agents that I use and measure. It is curated. The bar below decides which issues stay open. It follows the bar in [mattpocock/skills](https://github.com/mattpocock/skills/blob/main/SCOPE.md), with one addition: evidence.

## The bar

An issue stays open only if it clears all three parts:

1. **Observed failure.** It describes a real session: the host and its version, what you ran, what the skill did and what you expected. "It would be better if" does not clear this part.
2. **Fits the scope.** It is not a config option or a tweak for one workflow. Those belong in your own `CLAUDE.md` or `AGENTS.md`, or in a copy of the skill (skills.sh gives you an editable copy).
3. **Can become a test.** The failure can turn into an eval case that fails before the fix and passes after it. A change ships only with that case, and only if no other case gets worse.

Size does not matter. A one-word fix and a rewrite face the same bar. Reactions and +1 comments do not count.

## New skills

Proposals for new skills are closed. A new skill ships only when it beats the same model without it on at least one host, in published runs.

## Unclear issues

An issue that the bar cannot judge gets one round of questions and the `needs-info` label. If the reporter does not reply in 14 days, a workflow closes it.
