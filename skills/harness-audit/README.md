# harness-audit

Scores an agent harness against a checklist of 51 rules, each with an ID and a source. It shows the line of code behind each verdict, and ranks the fixes.

## When to use it

- You have an agent, and you want to know what to fix first.
- You built an agent from a tutorial or a framework quickstart, and you want a second opinion before it runs on its own.

Only you can start it. In Claude Code, type `/harnesskit:harness-audit`. In Codex, type `$harness-audit`.

## What it does

1. Maps the harness: the loop, the tools, the permission checks, the hooks, the limits, the traces and the secrets.
2. Gives every rule a verdict (pass, partial, fail or not applicable), with the `file:line` that proves it.
3. Follows each dangerous tool from the model's request to the side effect, and lists every check on the way.
4. Uses the crash test's scorecard when you have one: what the harness did beats what the code seems to say.
5. Ranks the fixes and writes `HARNESS-AUDIT.md`.

It knows where the checks live in LangGraph (middleware, `interrupt_on`) and in the OpenAI Agents SDK (approvals, tool guardrails, `max_turns`).

## It's working if

- Every rule has a verdict with a line of code, or a reason why it does not apply.
- The first fixes are the paths where a dangerous tool runs with no check.

## Permissions

| Reads | Writes | Runs | Network |
|---|---|---|---|
| Your harness code | `HARNESS-AUDIT.md` | Nothing | None |

## Results

RESULTS_PENDING

## Limits

- Without a crash test scorecard, every verdict comes from reading the code.
- The checklist covers the harness, not the model's answers.
