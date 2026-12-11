# Hosts

A host is the coding agent that loads a skill, for example Claude Code or Codex. This page records how each host installs and runs the skills in this repo. Each row is a result that we checked on a real install.

| Check | Host and version | Result (2026-12-11) |
|---|---|---|
| Plugin install from this repo | Claude Code 2.1.337 | Works with `.claude-plugin/marketplace.json` and `.claude-plugin/plugin.json`. No login is needed. |
| Plugin install from this repo | Codex 0.162.1 | Works with the same two files. Codex needs no `.codex-plugin/` folder and no root `plugin.json`. No login is needed. |
| Skill loads on its own | Codex 0.162.1 | Codex picked `harness-guard` for a tool-tiering task and read its `SKILL.md` through a shell command. |
| User-invoked skill started by name | Codex 0.162.1 | A `$harness-interview` mention in `codex exec` starts the skill, with `allow_implicit_invocation: false` set. Claude Code uses `/harnesskit:harness-interview`. |
| Skill list | skills.sh 1.10.1 | `npx skills add <repo> --list` finds each skill in `skills/<name>/`. |
| Spec check | skills-ref 0.1.1 | Each skill passes. The spec does not know `disable-model-invocation`, which Claude Code needs, so `tools/check.py` allows that one field. |
| Eval cases | Claude Code 2.1.337 | `claude plugin eval` reads `evals/<skill>/<case>/case.yaml` below the repo root. |

## How each host decides who can start a skill

A user-invoked skill starts only when a person types its name. Claude Code reads `disable-model-invocation: true` in `SKILL.md`. Codex reads `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. Each skill sets both or neither, and `tools/check.py` fails if they disagree.

## How we run Codex in an eval

`tools/codex_eval.py` gives each run a new home folder. It copies only the Codex login file into it. Your own skills and settings stay out of both arms. The "with" arm puts the skill in that home folder at `.agents/skills/<name>/`. Codex has no skill tool, so a run counts as "fired" when a shell command read the skill's `SKILL.md`.
