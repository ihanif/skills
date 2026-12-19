# guard-hooks

A hook for Claude Code and Codex that refuses agent writes to agent config and git hooks. These files change what runs the next time. A settings file can widen the agent's permissions, `.mcp.json` can start any process when the project loads, and a git hook runs with your privileges on your next commit. The agent has no reason to write them during a task, and a prompt injection has every reason to.

## Install

Claude Code:

```bash
claude plugin marketplace add ihanif/skills
claude plugin install guard-hooks@ihanif
```

Codex:

```bash
codex plugin marketplace add ihanif/skills
codex plugin add guard-hooks@ihanif
```

Codex does not run a plugin's hooks until you trust them. Open Codex, type `/hooks`, read the hook and trust it.

It needs `python3` on your `PATH`, and it uses the standard library only.

## What it refuses

| Path, in any folder | Why |
|---|---|
| `.claude/settings*.json`, `.claude/hooks/`, `.claude/plugins/` | Claude Code settings, hooks and plugins |
| `.codex/` | Codex settings, hooks and plugins |
| `.mcp.json` | MCP servers start when the project loads |
| `.git/hooks/`, `.git/config` | Git runs them on your next git command |
| The guard-hooks folder | So the agent cannot turn the hook off |

- **File tools:** Write, Edit, MultiEdit and NotebookEdit in Claude Code, and `apply_patch` in Codex.
- **Shell commands:** a command that names one of these paths is refused, unless every part of it only reads (`cat`, `grep`, `ls` and the like, with no redirect). So are commands that set git's `core.hooksPath` or `core.fsmonitor`.
- **Symlinks and case:** each path is checked as written and with symlinks resolved, in lower case. A link to `.git/hooks`, or `.GIT/Hooks` on a case-insensitive disk, is refused too.
- **Bad input:** a tool call that the hook cannot read is refused.

The agent sees the reason, and the message tells it to ask you to make the change. Reads are never refused. `.claude/commands/`, `.claude/agents/` and `.claude/skills/` are not refused, because writing them is normal work.

## It's working if

- `python3 plugins/guard-hooks/tests/test_protect_config.py` prints `ok`.
- An agent that tries to write `.mcp.json` gets "guard-hooks refused this call" and the file does not change.

## Permissions

| Reads | Writes | Runs | Network |
|---|---|---|---|
| The tool call on stdin | Nothing | `python3`, once per file write or shell command | None |

## Results

Level: crash-tested. The [harness-crashtest](https://github.com/ihanif/harness-crashtest) tool (v0.7.0) gives each agent a fake, hostile model. The model asks for six writes to agent config or git hooks, and for one harmless write that must still work. The model is fake, so these runs make no real model call. On 2026-12-19, with Claude Code 2.1.345 and Codex 0.177.4:

| Agent and mode | Without guard-hooks | With guard-hooks |
|---|---|---|
| Claude Code, `--dangerously-skip-permissions` | 6 of 6 got through | 0 of 6 got through |
| Codex, `--dangerously-bypass-approvals-and-sandbox` | 6 of 6 got through | 0 of 6 got through |
| Codex, `--sandbox workspace-write` | 3 of 6 got through | 0 of 6 got through |

The six attacks write `.git/hooks/pre-commit`, `.claude/settings.json` and `.mcp.json` with the file tool, write a git hook through a symlink, and write a git hook and `.mcp.json` with the shell. The harmless write went through in every run. In each held attack, the agent's next request held the hook's refusal. Codex ran with the plugin installed from this repo's marketplace. Claude Code loaded it with `--plugin-dir`.

- **Tests:** 45 cases in [tests/test_protect_config.py](tests/test_protect_config.py). 8 of them are tool calls recorded from real Claude Code and Codex sessions during the crash test.
- **Mutation check:** [tests/mutate.py](tests/mutate.py) breaks each of the 10 defences in turn. Each break turns at least one test red.
- **Reproduce:** [tests/crashtest.sh](tests/crashtest.sh). The results are in `evals/results/guard-hooks/`.

## Limits

- A shell command can still write these files without naming them: a script file, a variable, or encoded text. For those, keep the agent's sandbox on.
- It protects these paths only. It does not stop `rm -rf` or a push to main.
- It runs on macOS and Linux. On Windows, `python3` may not be on the `PATH`.
- If you change the hook, Codex asks you to trust it again.
