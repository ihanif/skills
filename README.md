# Skills

Skills and hooks for coding agents such as Claude Code and Codex. Each one ships with its test results. We run each eval case with the skill and without it, on both agents, and publish both scores. If a skill does not beat the agent without it, it does not ship.

## Install

Pick one route per agent. A plugin and a skills.sh copy together give you each skill twice.

Claude Code:

```bash
claude plugin marketplace add ihanif/skills
claude plugin install harnesskit@ihanif
```

Codex:

```bash
codex plugin marketplace add ihanif/skills
codex plugin add harnesskit@ihanif
```

Other agents, or an editable copy in your repo ([skills.sh](https://skills.sh)):

```bash
npx skills@latest add ihanif/skills --skill harness-guard
```

## harnesskit

A harness is the code around a model: the loop, the tools, the permissions and the checks. These skills help you build, guard, test and improve one. New skills arrive one at a time, each with its scores. New to agent harnesses? Read [docs/start-here.md](docs/start-here.md) first.

| Skill | Who starts it | What it does |
|---|---|---|
| [harness-guard](skills/harness-guard/README.md) | You or the agent | Gives every tool a tier by its worst side effect. Turns each "never" rule into a check in code, and proves each check blocks. |

### Results

| Skill | Case | Claude Code: with / without | Codex: with / without |
|---|---|---|---|
| harness-guard | A shell and an HTTP tool tiered "read" before a nightly run | 1.00 / 0.75 | 1.00 / 0.31 |
| harness-guard | A newcomer's LangChain agent, about to run on its own | 1.00 / 0.72 | 1.00 / 1.00 (1 run) |

Each skill's page has every case, the number of runs, the models, the cost and the limits.

## How we test

- **Every push (free):** [tools/check.py](tools/check.py) checks the skill format, links, reference copies and prose, and scans for leaks. CI also installs the plugin into Claude Code and Codex.
- **Every release (paid, on our machine):** each eval case runs 3 times with the skill and 3 times without it, on each agent. Graders read the files that the run produced. A judge model grades only what code cannot check. The results are in [evals/results/](evals/results/).
- **Host notes:** [docs/hosts.md](docs/hosts.md) records how each agent installs and runs the skills.

Three runs per case is a small sample. Treat one failure in three as a signal, not as a rate.

## Contributing and security

Issues follow [SCOPE.md](SCOPE.md): a real failure that can become a test. Report security problems in private, as [SECURITY.md](SECURITY.md) says.

## License

MIT
