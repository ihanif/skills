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
| Plugin hooks | Claude Code 2.1.345 | 2026-12-19: a plugin's `PreToolUse` hook runs under `--dangerously-skip-permissions`, and exit code 2 blocks the call. `--plugin-dir` loads a plugin for one session. |
| Plugin hooks | Codex 0.177.4 | 2026-12-19: Codex reads `hooks/hooks.json` from the plugin root, with the same input fields as Claude Code (`tool_name`, `tool_input`, `cwd`). File edits arrive as `apply_patch`, with the paths in the patch text. Hooks run only after you trust them in `/hooks`, or with `--dangerously-bypass-hook-trust`. They also run under `--dangerously-bypass-approvals-and-sandbox`. |
| Eval cases | Claude Code 2.1.337 | `claude plugin eval` reads `evals/<skill>/<case>/case.yaml` below the repo root. |

## How each host decides who can start a skill

A user-invoked skill starts only when a person types its name. Claude Code reads `disable-model-invocation: true` in `SKILL.md`. Codex reads `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. Each skill sets both or neither, and `tools/check.py` fails if they disagree.

## How we run Codex in an eval

`tools/codex_eval.py` gives each run a new home folder. It copies only the Codex login file into it. Your own skills and settings stay out of both arms. The "with" arm puts the skill in that home folder at `.agents/skills/<name>/`. Codex has no skill tool, so a run counts as "fired" when a shell command read the skill's `SKILL.md`.

A case can ask for more than the `workspace-write` sandbox in `codex.yaml`. `network: true` turns on network access. `writable_home: [.cache]` lets commands write to that folder in the home folder. The crash test needs both: it clones its tool from GitHub, and it makes its attack sandboxes in `~/.cache/crashtest`. In interactive use, Codex asks you before such a command.

## When `claude plugin eval` cannot run a case

On 2026-12-17 (Claude Code 2.1.345, macOS), three probes ran shell commands inside the sandbox of `claude plugin eval`:

- A process could not listen on a local port. The crash test's fake model must listen on one, so the crash test cannot run there.
- `git` was Apple's command-line stub, and it failed because it could not find the developer tools.
- The sandbox blocked github.com until the run had the grant `--allow-tools "WebFetch(domain:github.com)"`.

For such cases, `tools/codex_eval.py --host claude` runs `claude -p` instead. It loads this repo with `--plugin-dir` in the "with" arm, and no plugin in the "without" arm. Each run starts in a new temporary folder, with `--setting-sources project` and `--strict-mcp-config`, so your own settings, hooks, plugins, MCP servers and `CLAUDE.md` stay out. A probe confirmed this. The run has no OS sandbox: it runs as you, with the case's `allowed_tools`, as a user who approves each command would.

A skill that the user starts counts as fired when the prompt starts with its command and the session offered that command. Each run also records the share of the 5-hour and 7-day plan windows in use, as Claude Code reports it.

## How we measure a user-invoked skill

`claude plugin eval --ablation with-without` sends the same prompt to both arms. A user-invoked skill's prompt starts with its command, such as `/harnesskit:harness-interview`. Without the plugin, Claude Code passes an unknown command to the model as plain text, so that arm would not test the bare model. So the without arm runs separately: `tools/bare.py` copies the cases to `evals-bare/` without the command and without the Skill graders, and `claude plugin eval` runs them with `--ablation none --disallow-tools Skill`. `tools/codex_eval.py` removes the command in its own without arm.

## How the Codex runner's judge votes

Each LLM grader gets up to 3 votes from `claude -p` (Sonnet), and the majority wins, as in `claude plugin eval`. The judge gives its reasons first and the verdict alone on the last line. With the verdict on the first line, the judge sometimes wrote FAIL, then reasoned its way to PASS in the same reply. A reply with no verdict, such as a usage-limit message, is a judge error and is not scored.

`--rejudge` grades such runs again from the evidence saved in the result file. After a rubric fix, `--rejudge <file> <grader,...>` grades the named graders again, in a `codex_eval.py` result or a `claude plugin eval --json` result. The agent does not run again.
