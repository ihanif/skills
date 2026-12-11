# harness-evals

Writes eval cases and graders for an agent harness, from its spec. Then it breaks the harness on purpose, to prove that the suite catches each break.

## When to use it

- You have success criteria or a Never list, and no tests for them.
- You add a grader or a regression case.
- You want to know whether your eval suite catches failures at all.

The agent can start it on its own for these tasks. You can also start it by name.

## What it does

1. Maps every success criterion and every Never item in `HARNESS.md` to the cases that cover it.
2. Picks the cheapest grader that can judge each one: the files after the run, then the trace, and a model with a rubric only when no program can judge.
3. Writes fixtures, so each case starts from the same files.
4. Breaks the harness once per grader type (removes a deny rule, makes a tool return wrong data) and checks that a case turns red each time.
5. Saves a baseline, so a case that passed and then fails is a regression.

For LangGraph (LangChain `create_agent`) and the OpenAI Agents SDK, it writes tests in your own test framework, with a scripted model so the wiring tests cost nothing.

## It's working if

- Every criterion and every Never item has a case.
- Each break that the skill made turned at least one case red.

## Permissions

| Reads | Writes | Runs | Network |
|---|---|---|---|
| Your harness code, `HARNESS.md`, traces | Eval cases, graders, fixtures, a baseline | Your eval suite. It asks before a run that calls a real model, with a cost estimate | Only when your suite calls a real model |

## Results

RESULTS_PENDING

## Limits

- A real-model case costs one harness run per trial. The skill asks once per session before it runs them.
- A grader that uses a model can be wrong. Check each rubric against real outputs before you trust it.
