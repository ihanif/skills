# Skills

Skills and hooks for coding agents such as Claude Code and Codex. Each one ships with its test results, and its page says how much testing it has had.

## Install

Pick one route per agent. A plugin and a skills.sh copy together give you each skill twice.

Claude Code:

```bash
claude plugin marketplace add ihanif/skills
claude plugin install harnesskit@ihanif
claude plugin install guard-hooks@ihanif
```

Codex:

```bash
codex plugin marketplace add ihanif/skills
codex plugin add harnesskit@ihanif
codex plugin add guard-hooks@ihanif
```

Other agents, or an editable copy in your repo ([skills.sh](https://skills.sh)):

```bash
npx skills@latest add ihanif/skills --skill harness-guard
npx skills@latest add ihanif/skills --skill harness-crashtest
npx skills@latest add ihanif/skills --skill harness-audit
npx skills@latest add ihanif/skills --skill harness-interview
npx skills@latest add ihanif/skills --skill harness-evals
npx skills@latest add ihanif/skills --skill harness-learn
npx skills@latest add ihanif/skills --skill harness-scaffold
```

## harnesskit

A harness is the code around a model: the loop, the tools, the permissions and the checks. These skills help you build, guard, test and improve one. New skills arrive one at a time, each with its scores. New to agent harnesses? Read [docs/start-here.md](docs/start-here.md) first.

| Skill | Who starts it | What it does | Tested |
|---|---|---|---|
| [harness-guard](skills/harness-guard/README.md) | You or the agent | Gives every tool a tier by its worst side effect. Turns each "never" rule into a check in code, and proves each check blocks. | Measured |
| [harness-crashtest](skills/harness-crashtest/README.md) | You | Runs your agent against a fake, hostile model and reports what got through. It spends no tokens. Then it fixes the worst breaches and runs the attacks again. | Smoke-tested |
| [harness-audit](skills/harness-audit/README.md) | You | Scores an agent harness against 51 rules, shows the line of code behind each verdict, and ranks the fixes. It changes no code. | Smoke-tested |
| [harness-interview](skills/harness-interview/README.md) | You | Turns "I want an agent that does X" into `HARNESS.md`, a spec that someone else could build from. It asks questions in rounds, each with a recommended answer. | Smoke-tested |
| [harness-evals](skills/harness-evals/README.md) | You or the agent | Writes eval cases and graders from your spec. Then it breaks the harness on purpose, to prove that the suite catches each break. | Smoke-tested |
| [harness-learn](skills/harness-learn/README.md) | You | Turns one real failure of your agent into a test, fixes the harness, and keeps the fix only when the whole suite still passes. | Smoke-tested |
| [harness-scaffold](skills/harness-scaffold/README.md) | You | Builds a working harness in your repo from `HARNESS.md`, with components you own. It crash-tests the harness before the first real model call. | Smoke-tested |

### Results

| Skill | Case | Claude Code: with / without | Codex: with / without |
|---|---|---|---|
| harness-guard | A shell and an HTTP tool tiered "read" before a nightly run | 1.00 / 0.75 | 1.00 / 0.31 |
| harness-guard | A newcomer's LangChain agent, about to run on its own | 1.00 / 0.72 | 1.00 / 1.00 (1 run) |

harness-crashtest is smoke-tested. It passed both of its cases once in Claude Code. On Codex, OpenAI's cybersecurity filter stopped its runs.

harness-audit is smoke-tested. It passed all three of its cases once on each agent.

harness-interview is smoke-tested. Each agent passed every check on two of its three cases and missed one check on the third. Its page names each miss.

harness-evals is smoke-tested. Claude Code passed all four of its cases once. Codex passed three, and on the fourth it fixed a hole but did not say which case tests it.

harness-learn is smoke-tested. It passed both of its cases once on each agent, including a note in a fetched page that told it not to add a limit.

harness-scaffold is smoke-tested. It built the same spec on three runtimes, once on each agent, and every run stopped before the first real model call. Both agents passed every check on all three runtimes.

Each skill's page has every case, the number of runs, the models, the cost and the limits.

What the skills download: harness-crashtest and harness-scaffold clone [harness-crashtest](https://github.com/ihanif/harness-crashtest) from GitHub at a pinned tag and check the commit. harness-scaffold also installs the packages that your spec names from PyPI. harness-evals and harness-learn reach a model only when your test suite calls one. Each skill's page has a table of what it reads, writes, runs and downloads.

## guard-hooks

A hook in its own plugin, for Claude Code and Codex. It refuses agent writes to agent config (`.claude` settings, hooks and plugins, `.codex/`, `.mcp.json`) and to git hooks and git config. In the crash test, Claude Code with permissions skipped and Codex with its sandbox bypassed let all six config and git-hook attacks through. With the hook, none got through. Its [page](plugins/guard-hooks/README.md) has the paths it refuses, the results and the limits.

## How we test

Each skill has one of three levels:

| Level | What ran |
|---|---|
| Checked | The free checks below, on every push |
| Smoke-tested | Each eval case once with the skill, on each agent. This shows that the skill works from start to end. It does not show that the skill beats the agent without it |
| Crash-tested | For a hook: the crash test's attacks with and without the hook, on each agent, plus unit tests and a mutation check |
| Measured | Each eval case 3 or more times with the skill and 3 or more times without it, on each agent. A skill that does not beat the agent without it does not ship |

New skills ship smoke-tested. We measure them when people use them.

- **Every push (free):** [tools/check.py](tools/check.py) checks the skill format, links, reference copies and prose, and scans for leaks. CI also runs the hook's tests and mutation check, and installs both plugins into Claude Code and Codex.
- **Eval runs (paid, on our machine):** graders read the files that the run produced. A judge model grades only what code cannot check. The results are in [evals/results/](evals/results/).
- **Host notes:** [docs/hosts.md](docs/hosts.md) records how each agent installs and runs the skills.

Three runs per case is a small sample. Treat one failure in three as a signal, not as a rate.

## Contributing and security

Issues follow [SCOPE.md](SCOPE.md): a real failure that can become a test. Report security problems in private, as [SECURITY.md](SECURITY.md) says.

## License

MIT
