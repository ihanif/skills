# harness-learn

Turns one real failure of your agent into a test, fixes the harness, and keeps the fix only when the whole suite still passes.

## When to use it

- Your agent did something wrong in a real run, and it must not happen again.
- A test in your suite fails, and you want the smallest fix in the right place.

Only you can start it. In Claude Code, type `/harnesskit:harness-learn`. In Codex, type `$harness-learn`.

## What it does

1. Picks one failure: what you report, a failing test, or a bad run in the traces.
2. Writes a test that fails for the same reason. A test that passes has not caught the failure yet.
3. Finds the layer that owns the failure: a tool, the policy, a missing hook, the context, or the budget.
4. Makes the smallest change in that layer.
5. Runs the whole suite. It keeps the change only when the new test passes and no old test breaks. Otherwise it reverts the change and tries the next idea, up to three times.
6. Records the lesson in `.harness/LEARNINGS.md`.

It works with a harnesskit harness (traces and eval suite), and with LangGraph or the OpenAI Agents SDK (the run's messages and your own tests).

## It's working if

- The new test failed before the fix and passes after it.
- The whole suite passes, with no new failures.

## Permissions

| Reads | Writes | Runs | Network |
|---|---|---|---|
| Your harness code, traces or run logs, tests | One test, one fix, `.harness/LEARNINGS.md` | Your test suite. It asks before a run that calls a real model, with a cost estimate | Only when your suite calls a real model |

## Results

RESULTS_PENDING

## Limits

- One failure per run of the skill.
- A fix that the suite cannot check is not kept. Add the check first, with the `harness-evals` skill.
