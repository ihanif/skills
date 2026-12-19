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

RESULTS_PENDING

## Limits

- It builds three runtimes. For any other, use the `harness-audit` and `harness-crashtest` skills on the harness you have.
- The Claude Agent SDK path is Python only.
- The components come from a pinned tag. A newer tag needs a new release of this skill.
