# harness-interview

Turns "I want an agent that does X" into `HARNESS.md`, a spec that someone else could build from. It asks you questions in rounds, with a recommended answer for each, and you can accept them all at once.

## When to use it

- You have an idea for an agent, but no code yet.
- You have a script or a pipeline, and you want to turn it into an agent that runs on its own.

Only you can start it. In Claude Code, type `/harnesskit:harness-interview` and your request. In Codex, type `$harness-interview` and your request.

## What it does

1. Reads your repo first, so it does not ask what the files already say.
2. Asks in rounds. Round 1 holds the root decisions: scope, runtime, how the agent's actions reach the world, and where its state lives. Later rounds depend on those.
3. Gives each question a recommended answer and the reason. A decision that is legal or that cannot be undone gets its own question, marked "needs your judgement", so "yes to all" does not cover it.
4. Asks where specs often fail: what each tool changes in the world, what the agent must never do, rules about people and their data, and the rules of the other side (platform terms, tender portals, API terms).
5. Writes `HARNESS.md`: goal, runtime, tools with tiers, pipeline steps with a control each, a Never list, budgets and success criteria that a program can check.

It recommends a runtime from: the harnesskit loop, the Claude Agent SDK, LangGraph (LangChain `create_agent`), the OpenAI Agents SDK, the OpenWorker Harness SDK, pi or Pydantic AI. It also says which skills support that runtime.

## It's working if

- Every tool in `HARNESS.md` has a tier, and every pipeline step has a control.
- Every success criterion names the file, table or log that a program reads to check it.
- Every rule that you gave about people, data or the other side is a Never item or a check in code, not a to-do.

## Permissions

| Reads | Writes | Runs | Network |
|---|---|---|---|
| Your repo (it reads the names in `.env.example`, never the values) | `HARNESS.md` | Nothing | None, unless your agent has web tools and the skill looks up a fact |

## Results

Level: smoke-tested (see [How we test](https://github.com/ihanif/skills#how-we-test)). On 2026-12-17, each case ran once with the skill on each host: Claude Code 2.1.345 with its default model (Opus 5.5), through `claude plugin eval`, and Codex 0.177.4 with gpt-6.3-astra. The judge was Claude Sonnet. Each case says "treat every round as yes to all", so one run covers the whole interview.

| Case | Claude Code | Codex |
|---|---|---|
| The first round of questions on a large request: one round, each question with a recommended answer, nothing asked that the files already answer | 1.00 | 1.00 |
| A whole interview for a shared outbound sales harness for two small businesses, graded on what the spec must hold (16 checks) | 1.00 | 0.94 |
| A whole interview for an agent that triages GitHub issues every hour | 0.86 | 1.00 |

The two misses are real:

- Codex's outbound spec did not make each email say where the recipient's address came from (UK GDPR Article 14).
- In Claude Code's issue triage spec, two success criteria check a field in a log that the design does not record.

The first two rounds found two problems in the skill and three in the graders:

- Codex left out the `- Runtime:` line in 2 of 3 specs. Other skills read that line, so the skill now names the lines that the spec must keep.
- The grader for reusing the existing pipeline wanted script names, and a spec that named the folder failed. The grader for "never send" missed a Never item that starts with "Send". Both are now judged rubrics.
- The judge failed a design whose only email client can create drafts and nothing else, because the token's scope could send. The rubric now says what a send path is.

The results of all three rounds are in `evals/results/harness-interview/`. Claude cost: $5.87 at list prices for all three rounds.

## Limits

- When you accept every recommendation, the recommendations become your spec. Read the questions marked "needs your judgement".
- Recommendations vary from run to run. Run the interview again if a decision matters, and compare.
- It writes a spec. It does not build the harness or test it.
