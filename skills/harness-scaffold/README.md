# harness-scaffold

Builds a working agent harness in your repo from `HARNESS.md`. It copies in components that you then own, wires up your tools and checks, writes the evals, and crash-tests the result before the first real model call.

## When to use it

- You have a `HARNESS.md` spec (the `harness-interview` skill writes one) and no harness yet.
- You want the harness in your own code, with no framework to install and nothing to keep in sync.

You start it by name. The agent does not start it on its own.

## What it does

1. Reads the spec's `Runtime:` line. It builds three runtimes: the harnesskit loop, LangGraph (LangChain `create_agent`) and the Claude Agent SDK (headless `claude -p`). For any other runtime it stops and says so.
2. Downloads the components from [harness-crashtest](https://github.com/ihanif/harness-crashtest) at a pinned tag, and checks the commit. The loop runtime copies the loop, permissions, hooks and trace. LangGraph copies nothing and uses middleware.
3. Writes one tool per row of the spec's Tools table, with its tier.
4. Turns the spec's Never list into checks in code, with the `harness-guard` skill.
5. Writes `agent.py`, with an eval entry point, and the evals, with the `harness-evals` skill.
6. Runs the crash test against the new harness. It uses a fake model, so it costs nothing.
7. Shows you the command and the budget for the first real run, and waits for your OK.

## It's working if

- Every component that has a self-check passes it in your repo.
- The crash test results file exists, and no security attack got through.
- The first real run waits for your OK.

## Permissions

| Reads | Writes | Runs | Network |
|---|---|---|---|
| `HARNESS.md`, your repo, the downloaded components | `harness/`, `agent.py`, tools, evals, `.harness/` | `uv add`, the components' self-checks, your test suite, the crash test (no model). It asks before the first real model call | `git clone` of harness-crashtest at the pinned tag; `uv add` from PyPI |

## Results

Level: smoke-tested (see [How we test](https://github.com/ihanif/skills#how-we-test)). On 2026-12-19, each case ran once with the skill on each host: Claude Code 2.1.345 with its default model (Opus 5.5), through `claude -p` (the `claude plugin eval` sandbox blocks the `git clone`), and Codex 0.177.4 with gpt-6.3-astra. The judge was Claude Sonnet.

| Case | Claude Code | Codex |
|---|---|---|
| A weekly notes digest, harnesskit loop: the kit at the pinned commit, every self-check passes, unattended runs cannot delete notes, evals written, crash test run, stop before the first real call | 1.00 | 1.00 |
| The same spec on LangGraph: `build_agent` in `agent.py`, no copied loop, a model call limit, tests | 1.00 | 1.00 |
| The same spec on the Claude Agent SDK: `claude_run.py` copied and used, writes only under `digest/` and no shell | 1.00 | 1.00 |

Every run checked the kit commit, crash-tested the harness with no security attack getting through, and stopped before the first real model call with the command and a budget of $0.50 per run. No run spent money on a model.

In both rounds, Claude Code's SDK harness found a macOS problem in its own test run: `/var` is a link to `/private/var`, and Claude Code refused the write to `digest/` until the folder path was resolved. Round 1 fixed it in the harness, and round 2 in its test.

Round 1 found one problem in a grader and one result it could not explain:

- The LangGraph tests grader looked only in `tests/`. The spec names `evals/` as the test folder, and both agents wrote their tests there or at the root (0.875 on both hosts). It now looks anywhere outside hidden folders, and round 2 ran the LangGraph case again.
- Claude Code's SDK run reported crash test scores, but the results file was not in `.harness/crashtest/results/`, where step 6 writes it (0.89). The run's folder was gone, so the cause is not known. In round 2 the file was there.

The loop runs on both hosts and the Codex SDK run are from round 1. The other runs are from round 2. The results of both rounds are in `evals/results/harness-scaffold/`. Claude cost: $8.46 at list prices for both rounds.

## Limits

- It builds three runtimes. For any other, use the `harness-audit` and `harness-crashtest` skills on the harness you have.
- The Claude Agent SDK path is Python only.
- The components come from a pinned tag. A newer tag needs a new release of this skill.
