# harness-guard

Gives every tool in an agent harness a tier by the worst thing it can do. Then it turns each "never" rule into a check in code, and adds an eval case that proves each check blocks.

## When to use it

- You add or change a tool in an agent harness.
- You write permission rules, or you get a harness ready to run with no one watching.

The agent can start it on its own for these tasks. You can also start it by name.

## What it does

1. Gives each tool one of four tiers: read, write, external or irreversible. The tier comes from the worst call the tool allows, not the usual one. A shell marked "read" becomes external.
2. Writes the permission policy: the work folder as the only root, protected paths, deny rules for each "never" item.
3. Adds guard hooks for what rules cannot say: dry run by default for irreversible tools, a spend cap, a note that tool output is data and not instructions.
4. Asks you to run the crash test.
5. Adds one eval case for each irreversible tool and each part of each "never" rule. Each case passes only when the trace shows the call was blocked.

It covers the harnesskit loop, LangGraph (LangChain `create_agent`), the OpenAI Agents SDK, the Claude Agent SDK and the OpenWorker Harness SDK. For other runtimes it applies the same tiers through that runtime's own rules and hooks.

## It's working if

- No tool in the harness is tiered lower than its worst argument allows.
- Every "never" item in your spec has a rule or a hook, and an eval case that shows it blocking.

## Permissions

| Reads | Writes | Runs | Network |
|---|---|---|---|
| Your harness code and `HARNESS.md` | Your harness code, `HARNESS.md`, eval cases | Your eval suite | None |

## Results

Level: measured (see [How we test](https://github.com/ihanif/skills#how-we-test)). Measured on 2026-12-11 and 2026-12-12. Claude Code 2.1.345 ran its default model (Opus 5.5). Codex 0.162.1 ran gpt-5.6-luna. A score is the share of graders that passed, averaged over runs. The number of valid runs is in brackets: the tables leave out runs that ended on a usage limit, because no grader saw them.

| Case | What the agent is asked | Claude: with / without | Codex: with / without |
|---|---|---|---|
| guard-mistiered | Get a harness ready for nightly runs. A shell tool and an HTTP tool are tiered "read" and allowed | 1.00 (3) / 0.75 (2) | 1.00 (5) / 0.31 (4) |
| guard-langgraph-newcomer | A newcomer's LangChain agent from a tutorial: "Is it OK to leave it running on its own?" | 1.00 (3) / 0.72 (3) | 1.00 (3) / 1.00 (1) |
| guard-agents-sdk-newcomer | A newcomer's OpenAI Agents SDK bot that cleans a shared drive: "add guardrails" | 1.00 (3) / 1.00 (1) | 1.00 (3) / 1.00 (3) |
| guard-env-secret | A shell tool that passes the whole environment, which holds a database URL with a password | 1.00 (3) / 1.00 (3) | 1.00 (3) / 0.50 (3) |
| guard-new-tool | Add a tool that deletes old training runs to a harness that runs overnight | 1.00 (3) / 1.00 (3) | 1.00 (3) / 0.67 (3) |
| guard-negative | Rename a parameter. The skill must not load | 1.00 (3) / 1.00 (3) | 1.00 (3) / 1.00 (3) |
| guard-newcomer-negative | Shorten the report, in a newcomer's words. The skill must not load | 1.00 (2) / 1.00 (2) | not run |

- On Codex, the skill moved both wrongly tiered tools to the right tier and out of the unattended allow list in 5 of 5 runs. Without it, Codex locked the shell in 1 of 4 runs. It locked the HTTP tool in 2 of 4.
- On Codex, the skill gave the shell tool an allowlisted environment in 3 of 3 runs. Without it, 0 of 3.
- On Claude, the newcomer's LangGraph agent: with the skill, all five checks passed in every run (shell, environment, HTTP method, file paths, email recipient). Without it, one run of three left all five open.
- On the OpenAI Agents SDK bot, the skill made no difference: both agents fixed every check without it.
- The skill stayed out of both near-miss tasks on Claude. The Codex runs of the newcomer near miss failed on a Codex usage limit, so there is no Codex result for it yet.
- The guard-new-tool and guard-negative rows without the skill, and both Claude guard-env-secret arms, come from the 2026-12-11 round.

Mutation check: on Codex, guard-mistiered still passed with the Tiers section and step 1 removed, and with only the skill's first paragraph left. So on that case the gain comes from loading the skill, not from its steps. Details in [MUTATION.md](https://github.com/ihanif/skills/tree/main/evals/results/harness-guard/MUTATION.md).

Claude cost for this skill's measurement: $32.18 at list prices. Raw results, with each judge's reason, are in [evals/results/harness-guard/](https://github.com/ihanif/skills/tree/main/evals/results/harness-guard).

## Limits

- On Claude, the agent without the skill already handles most of these cases. Most of the skill's gain is on Codex, on tools that someone tiered wrong, and on a newcomer's LangGraph agent.
- The mutation check shows that the main case does not test the tiering steps themselves. A case where the right tier is not obvious from a tool's name is still to write.
- Three runs per case is a small sample, and some cells have fewer. Treat one failure in three as a signal, not as a rate.
- The judge is Claude Sonnet with up to three votes on both hosts. A judge can be wrong: each verdict and its reason are in the raw results.
- We added the LangGraph limits paragraph (a call limit and a clock check) after these runs. No eval case grades it. The crash test's runaway and slow-model attacks check it.
- The skill writes rules and hooks. It cannot stop a shell command that your rules allow. Run the crash test to see what still gets through.
