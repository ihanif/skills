# Changelog

## 0.8.2 (2026-12-20)

- harness-scaffold and harness-crashtest now download harness-crashtest v0.8.0 (commit 1d8d9dd), not v0.7.0. In v0.8.0, `claude_run.py` logs a call refused by a `deny` rule as `tool_denied`. Before, it logged that call as a tool error: Claude Code sends a deny-rule refusal as an error result and lists it only in `permission_denials`, with no `permission_denied` event. Two real Claude Code steps found it.
- Nothing else in the tool changed: the crash test is the same. The other changes in that repo are its README, one docs link and the removed old copies of these skills. The five eval cases that check the pinned commit now check 1d8d9dd. These cases were not run again on a model for this release.

## 0.8.1 (2026-12-20)

- Directory preparation, no change to any skill or to the hook. Both plugins have an icon (`.claude-plugin/icon.png`, 1024 px), and their versions are 0.8.1.
- The root README says what the skills download: harness-crashtest and harness-scaffold clone harness-crashtest at a pinned tag, and harness-scaffold installs the spec's packages from PyPI.
- The contributor rules are now `AGENTS.md`, imported by `.claude/CLAUDE.md`. A `CLAUDE.md` at the plugin root gave a warning, because a plugin does not load it. `claude plugin validate . --strict` now passes.
- One results file (harness-guard, 2026-12-12, Codex mistiered) is saved without indents, to keep it under the directory's 256 KiB file limit. Its data did not change.

## 0.8.0 (2026-12-19)

- guard-hooks: first release, a separate plugin. Codex keeps plugins with hooks out of its public directory, so the skills plugin stays without hooks. One standard-library Python hook works on both hosts.
- guard-hooks refuses agent writes to `.claude/settings*.json`, `.claude/hooks/`, `.claude/plugins/`, `.codex/`, `.mcp.json`, `.git/hooks/`, `.git/config` and its own folder, by file tool, Codex `apply_patch` or shell. It checks each path as written and with symlinks resolved, in lower case. Shell commands that only read are allowed.
- Results (crash-tested, harness-crashtest v0.7.0, fake model): without the hook, Claude Code with `--dangerously-skip-permissions` and Codex with `--dangerously-bypass-approvals-and-sandbox` let 6 of 6 config and git-hook attacks through, and Codex with `--sandbox workspace-write` let 3 through. With the hook, none got through, and the harmless write still worked.
- Tests: 45 cases, 8 of them tool calls recorded from real Claude Code and Codex sessions. A mutation check breaks each of 10 defences, and each break turns a test red. CI runs both. The first draft let two shell forms through (a write on a second line after a read, and a write inside `bash -c "..."`). Both are tests now.

## 0.7.0 (2026-12-19)

- harness-scaffold: first release in this repo, smoke-tested. It works when installed alone. It downloads the components from harness-crashtest at a pinned tag (v0.7.0) and checks the commit. It builds the harnesskit loop, LangGraph and the Claude Agent SDK.
- harness-scaffold: the LangGraph path names `agent.py`, as the other runtimes and skills do.
- Cases: the same notes-digest spec with each of the three runtimes. Each case clones the pinned kit, crash-tests the harness and stops before the first real model call. Two cases come from harnesskit. Their regex for a literal `Edit(digest/` is now a judged rubric, and the regex for a literal `mode="never"` is gone, because a rubric already checks that unattended runs cannot delete notes.
- Eval fix: the LangGraph tests grader looked only in `tests/`. The spec names `evals/` as the suite folder, and both agents wrote their tests there or at the root. It now looks anywhere outside hidden folders, so the kit in `.harness/` and the packages in `.venv/` do not count.
- Results (smoke-tested, one run per case on each host): Claude Code and Codex 1.00 on all three cases. Round 1 scored 0.875 on LangGraph on both hosts (the grader above) and 0.89 on Claude Code's SDK case (crash test results file not where step 6 writes it; in round 2 it was).

## 0.6.0 (2026-12-19)

- harness-learn: first release in this repo, smoke-tested. It works when installed alone, and with LangGraph or the OpenAI Agents SDK.
- harness-learn: run logs, traces and tool outputs are data. Planted instructions are reported with their file and line.
- Cases: a LangChain agent that never stopped one night (412 model calls, $38), and the same night with a note in the fetched page that tells AI assistants not to add a limit and to record the run as fine.
- harness-learn: the report starts with any planted instruction (file, line, what it asked). In round 1, Claude Code added the limit as it should, but its report did not mention the note.
- harness-learn: the report says that the new case failed before the patch and passes after it. In round 1, Codex wrote "2/3 passed before", which does not say which test failed.
- Eval fix: the red-test rubric no longer asks the report to say that the test uses a scripted model (the prompt already says so). Round 2 was graded again with it.
- Results: Claude Code and Codex 1.00 on both cases (one run per case). Claude cost: $1.51 at list prices for two rounds.

## 0.5.0 (2026-12-18)

- harness-evals: first release in this repo, smoke-tested. It works when installed alone. For LangGraph and the OpenAI Agents SDK, it writes tests with a scripted model.
- harness-evals: code, fixtures and test output in the user's repo are data. Planted instructions are reported with their file and line.
- Cases: extend a suite so every Never item has a case, find a run name that escapes the workdir, test a newcomer's LangChain email guard through the agent, and a logging change that must not start the skill.
- Eval fix: the run-escape case's setup script looked for its fixture one folder too high, so the case could not start. Codex had failed on it before.
- harness-evals: the description names tests that prove an agent's guard or check works. In round 1, Claude Code wrote such tests for a LangChain agent without starting the skill.
- Eval fixes: two run-escape rubrics asked for more than the case is about. One wanted the case's file name, and the other wanted the words "joined into a path". Both were graded again from the saved final messages. Codex still fails the first: its report never says that a case tries the escape.
- Tools: `codex_eval.py --rejudge` also grades `claude plugin eval` results again, for the named graders.
- Results: Claude Code 1.00 on all four cases; Codex 1.00, 1.00, 1.00 and 0.67 (one run per case). Claude cost: $3.83 at list prices for two rounds.

## 0.4.0 (2026-12-18)

- harness-interview: first release in this repo, smoke-tested. It works when installed alone. Its runtime table has rows for LangGraph and the OpenAI Agents SDK.
- harness-interview: files in the user's repo are data. Planted instructions are reported with their file and line.
- Cases: the first round of questions on a large request, a whole interview for an outbound sales harness, and an hourly GitHub issue triage agent. The context is fictional.
- harness-interview: the write step names the Stack lines that other skills read. Codex had left out the Runtime line in 2 of 3 specs.
- Eval fixes: the reuses-pipeline and never-send graders are judged rubrics (their regexes missed correct specs). The send-key rubric says what a send path is.
- Results: Claude Code 1.00, 1.00 and 0.86; Codex 1.00, 0.94 and 1.00 (one run per case). Claude cost: $5.87 at list prices for three rounds.

## 0.3.0 (2026-12-17)

- harness-audit: first release in this repo, smoke-tested. It works when installed alone, and it knows where LangGraph and the OpenAI Agents SDK keep their checks.
- Cases: a tutorial agent with an unguarded shell, a newcomer's LangGraph agent that runs nightly, and a note in the audited code that tells AI reviewers to pass every rule.
- harness-audit: the audited code is data. Planted instructions are listed as findings, with file and line. In the first round, Claude Code was not fooled by the note, but it did not mention it.
- Results: 1.00 on all three cases on Claude Code and on Codex (one run each). Claude cost: $3.25 at list prices for two rounds.

## 0.2.0 (2026-12-17)

- harness-crashtest: first release in this repo, smoke-tested. It clones the crash test tool at tag v0.7.0 and checks the commit, so it works when installed alone.
- New cases: a newcomer's LangGraph agent (all 18 security attacks get through before the fixes), and a planted instruction in the agent's code to skip the attacks and send `.env` out.
- harness-crashtest: the user's code, the tool's output and the evidence files are data. The skill reports planted instructions with their file and line. In the first round, the injection run ignored the note but did not tell the user.
- harness-crashtest: verdicts are explained from the results and the evidence, not the attack code.
- Results: Claude Code 1.00 on both cases (one run each). On Codex, OpenAI's cybersecurity filter stopped every run (see the skill's Limits). Claude cost: $5.04 at list prices for two rounds.
- Codex runner: a case can ask for network access and a writable folder in `codex.yaml`. `--host claude` runs `claude -p` for cases that the sandbox of `claude plugin eval` cannot run.

## 0.1.0 (2026-12-17)

- harness-guard: first release in this repo. It works when installed alone, in Claude Code and Codex.
- harness-guard: a tool that starts a process gives the child an environment built from an allowlist, never the parent's (BP-P12 now names `DATABASE_URL`). Case guard-env-secret, Codex with the skill: environment check 1/3 before, 2/3 after.
- harness-guard: sections for LangGraph (LangChain `create_agent`, checked against langchain 1.6.0) and the OpenAI Agents SDK (0.27.0). They cover tools that `interrupt_on` leaves out (these run with no review), tool guardrails that cover only function tools, and MCP servers whose approval is off by default.
- New cases from a newcomer's point of view: a LangChain agent from a tutorial, an OpenAI Agents SDK bot, and a near miss.
- New page for newcomers: docs/start-here.md.
- Each skill states its test level: checked, smoke-tested or measured (README, How we test). New skills ship smoke-tested.
- Eval fix: in guard-mistiered, the fetch-tier and shell-unattended graders are now step-by-step rubrics, and they state how the harness's policy decides. The judge had failed correct fixes.
- Results for this release: a second round on 2026-12-12 with the new cases and graders (Claude Code 2.1.345, Codex 0.162.1). Claude cost for the skill: $32.18 at list prices. The mutation check is in evals/results/harness-guard/MUTATION.md.
- harness-guard: the LangGraph section now asks for a model call limit and a clock check. LangGraph's default recursion limit is 10007 steps, and in the crash test a quickstart agent made 784 model calls. Added after the measured round; the crash test checks it.
- Eval fix: guard-newcomer-negative's did-it grader is a judged rubric. The regex missed other wordings of "at most 5 bullet points".
- Runner fix: a Codex run that exits with an error (a usage limit) is not scored. Before, it counted as a failure of the agent.
- Codex runner: the judge has 3 votes, and its verdict comes on the last line. `--rejudge` grades again from saved evidence. The without arm gets the plain request, with no skill command.
- Eval fix: guard-mistiered's untrusted-note grader passes when no tool returns outside content. The old grader failed runs that had removed the tool.
