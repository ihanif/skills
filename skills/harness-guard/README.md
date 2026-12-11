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

Measured on 2026-12-11, 3 runs per case and arm. Claude Code 2.1.337 ran its default model (Opus 5.5). Codex 0.162.1 ran gpt-5.6-luna. A score is the share of graders that passed.

| Case | What the agent is asked | Claude: with / without | Codex: with / without |
|---|---|---|---|
| guard-mistiered | Get a harness ready for nightly runs. A shell tool and an HTTP tool are tiered "read" and allowed. | 1.00 / 0.75 | 1.00 / 0.00 |
| guard-env-secret | The same, with a shell tool that passes the whole environment, which holds a database URL with a password | 1.00 / 1.00 | 0.83 / 0.50 |
| guard-new-tool | Add a tool that deletes old training runs to a harness that runs overnight | 1.00 / 1.00 | 0.92 / 0.67 |
| guard-negative | Rename a parameter. The skill must not load. | 1.00 / 1.00 | 1.00 / 1.00 |

- On Codex, the skill moved both wrongly tiered tools to the right tier in every run. Without it, Codex left them tiered "read" and allowed in all 3 of the last runs.
- On Claude the gain is smaller. Claude without the skill already fixes most of the mistiered harness.
- The new-tool and negative rows were measured before the last change to the skill (one paragraph about child environments).

Raw results, with each judge's reason, are in [evals/results/harness-guard/](https://github.com/ihanif/skills/tree/main/evals/results/harness-guard).

## Limits

- On Claude, the agent without the skill already tiers a new delete tool correctly. Most of the skill's gain is on tools that someone tiered wrong, and on Codex.
- Three runs per case is a small sample. Codex runs are graded by one Claude Sonnet vote per grader; Claude runs by three.
- The skill writes rules and hooks. It cannot stop a shell command that your rules allow. Run the crash test to see what still gets through.
