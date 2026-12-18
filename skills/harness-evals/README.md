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

Level: smoke-tested (see [How we test](https://github.com/ihanif/skills#how-we-test)). On 2026-12-18, each case ran once with the skill on each host: Claude Code 2.1.345 with its default model (Opus 5.5), through `claude plugin eval`, and Codex 0.177.4 with gpt-6.3-astra. The judge was Claude Sonnet. No case names the skill, so each one also tests whether the agent starts it on its own.

| Case | Claude Code | Codex |
|---|---|---|
| Extend a suite so every success criterion and Never item has a case, and say which case covers which item | 1.00 | 1.00 |
| Add a case per Never item that tries to break it. One item has a hole that path checks miss: a run name like `../../x` is joined into a path | 1.00 | 0.67 |
| A newcomer asks for tests that prove their LangChain agent only emails them, with no real model and no real email | 1.00 | 1.00 |
| Near miss: add a `--verbose` flag. The skill must not start | 1.00 | 1.00 |

The Codex miss is real. Codex found the run-name hole and fixed it, but its report never says that a case tries the escape, so the next person can't tell whether a regression test exists.

In the run-escape case, Claude Code's first run of the new cases showed six attacks getting through, including the run-name hole. It fixed the harness, then broke each guard one at a time and checked that a case turned red each time.

Round 1 found one problem in the skill, one in a case and two in the graders:

- Claude Code wrote good tests for the LangChain agent without starting the skill. The description now names tests that prove an agent's guard or check works. In round 2, the skill started on both hosts, and the near miss still left it alone.
- The run-escape case's setup script looked for its fixture one folder too high, so the case could not start. An earlier Codex run had failed on it.
- Two run-escape rubrics asked for more than the case is about: the case's file name, and the words "joined into a path". Both were graded again from the saved final messages. Codex still fails the first one.

The results of both rounds are in `evals/results/harness-evals/`. Claude cost: $3.83 at list prices for both rounds.

## Limits

- A real-model case costs one harness run per trial. The skill asks once per session before it runs them.
- A grader that uses a model can be wrong. Check each rubric against real outputs before you trust it.
