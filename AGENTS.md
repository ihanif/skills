# Rules for agents working in this repo

Codex reads this file. `.claude/CLAUDE.md` imports it, so Claude Code reads the same rules. It is not at the root as `CLAUDE.md`, because a plugin folder does not load one.

## Layout

- `skills/<name>/` holds released skills only. Each has `SKILL.md`, `agents/openai.yaml`, a `README.md` docs page, and optional `references/` and `scripts/`.
- `.claude-plugin/plugin.json` lists every folder in `skills/`, and nothing else. Both Claude Code and Codex install from `.claude-plugin/`.
- `shared/` holds the canonical copy of each shared reference. A skill that needs one keeps its own copy in `references/`. Run `uv run tools/check.py --sync` after you edit `shared/`.
- `evals/<skill>/<case>/` holds eval cases in the `claude plugin eval` format. `evals/_fixture/` holds the repos the cases copy in. `evals/results/<skill>/<date>/` holds committed results.

## Rules for skills

- A skill works when installed alone. It never links outside its own folder. `tools/check.py` fails on such a link.
- To use another skill, tell the agent to call the Skill tool with its name. If that skill is user-invoked, tell the agent to ask the user to run it.
- User-invoked means `disable-model-invocation: true` in `SKILL.md` and `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. Set both or neither.
- A user-invoked skill's description is a one-line summary for people. A model-invoked skill's description says when to use it.

## Rules for changes

- One change per commit, with the eval case that shows it. Keep a change only if its case improves and no other case gets worse. Log it in `CHANGELOG.md` with the before and after scores.
- Run `uv run tools/check.py` before every commit. It checks the skills, the reference copies, the prose and for leaks.
- Bump `version` in `.claude-plugin/plugin.json` for every release. Codex and other hosts reinstall only when the version changes.

## Writing

- Plain English: short sentences, active voice, sentence case headings.
- No em dashes. `tools/check.py` also rejects a list of filler words.
- `README.md` and `docs/*.md` must pass `tools/ste_lint.py`.
