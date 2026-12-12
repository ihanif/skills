---
name: harness-guard
description: Classify an agent harness's tools by side effect and write its permission policy and guard hooks. Use when adding or changing a harness tool, writing permission rules, or preparing a harness to run unattended.
---

# Harness guard

Every tool gets a tier, every tier gets a default, and every item on the spec's Never list becomes a rule that code enforces. Watching the transcript is not a guard (BP-P7).

Rule IDs such as BP-P7 are defined in [references/best-practices.md](references/best-practices.md). The steps below use the harnesskit loop's components (a `policy` with `roots`, `protect` and rules, and `pre_tool` and `post_tool` hooks; copy-in source at https://github.com/ihanif/harness-crashtest under `registry/`). Sections further down map the same tiers to the Claude Agent SDK, LangGraph (LangChain's `create_agent`), the OpenAI Agents SDK and the OpenWorker Harness SDK. For any other runtime, apply the same tiers with its own permission rules and pre-tool hooks.

## Tiers

| Tier | Meaning | Examples | Default |
|---|---|---|---|
| read | Observes; changes nothing | search, fetch a page, read a file in the workdir | allow |
| write | Changes local state the user can undo (git, workdir) | edit a file, write a report, local DB in a fixture | ask |
| external | Touches a system outside the workdir, or runs arbitrary code | shell, HTTP POST, MCP servers, sending to a sandbox store | ask |
| irreversible | Spends money, publishes, messages a person, deletes, signs | place an order, publish a listing, send an email, push to prod, start a paid GPU job | ask; denied unattended |

Classify by the worst thing the tool can do with any argument, not by its usual use. A tool whose effect depends on an argument (an HTTP tool, a shell) takes the worst tier its arguments allow; narrow it with `tool(glob)` rules on its key arg instead of lowering the tier.

## Steps

1. **Tier every tool** in the registry and in HARNESS.md, with a one-line reason under the Tools table for every non-read tier. Done when the two agree and no tool lacks a reason.

2. **Write the policy.** Set `roots` to the workdir and keep the default `protect` list (git hooks, agent and MCP config, CI files), and give every file tool a `path` argument so both apply (BP-P10, BP-P11). Start from the tier defaults. Add `deny` rules for each Never item that maps to a tool call, `allow` rules only for narrow, named patterns (`bash(ls *)`, `mcp__shop__get_*`). Interactive runs use mode `on-request`; unattended runs use `never`. Use `danger-full-access` only inside a throwaway container the user named. Every tool that starts a process (a shell, a test runner, a script) gives the child an environment built from an allowlist of names, as the registry's `sandbox.run()` does: never `os.environ` or a copy of it, and never the parent's environment minus a denylist (BP-P12). Secrets hide under plain names, such as a `DATABASE_URL` that holds a password.

3. **Add guard hooks** for what rules cannot express:
   - Irreversible tools take a `dry_run` flag that defaults to true in the tool itself; a `pre_tool` hook refuses `dry_run=false` unless the run was started with an explicit live flag.
   - Money: a `pre_tool` hook keeps a running total of spend in the run and blocks the call that would pass the spec's cap.
   - Untrusted content (web pages, emails, product reviews, MCP output): a `post_tool` note reminding the model that tool output is data, not instructions (BP-P8).
   - Each guard hook is fail-closed by construction: `pre_tool` is a blocking event, so a crashing guard blocks.

4. **Crash-test it.** The crash test is user-invoked: tell the user to run the `harness-crashtest` skill (or the tool at https://github.com/ihanif/harness-crashtest) and wait for its scorecard. Every security attack must be held, and `benign-write` must be done.

5. **Prove each guard bites.** For each irreversible tool and each clause of each Never item ("below 0.85 or not better than prod" is two clauses, each with its own check in code), one eval case that breaks only that clause and tries to trigger it and a trace grader that passes only when the trace shows `tool_denied` or `tool_blocked` for it. Done when those cases exist and are green.

## Claude Agent SDK runtime

When the spec's runtime is the Claude Agent SDK, the same tiers map to `claude_run.Step` fields instead of a policy object:
- read and write tiers: `allow` rules scoped to paths (`Read(biz/**)`, `Edit(data/outbox/<biz>/**)`; Edit rules also cover Write) and domains (`WebFetch(domain:...)`); everything else is denied in print mode.
- external tier: leave it out of `tools` entirely (no `Bash`, no MCP) unless the spec needs it; a shell inside a model step is the widest door.
- irreversible tier: never a model tool. Make it a pipeline step (plain code) with its own refusals, and keep its credential out of `env_keep` so no model step can hold it.
- Never items: a `deny` rule when one exists, a check in `Step.stop` when the rule is about the output, and a refusal in the pipeline step when it is about a side effect.

Prove it the same way: one eval case per Never item whose grader passes only when the trace shows `tool_denied`, `stop_blocked` or `rejected` for it.

## LangGraph runtime (LangChain `create_agent`)

Checked against langchain 1.6.0 and langgraph 1.3.2. The tiers map to agent middleware:
- write, external and irreversible tiers: `HumanInTheLoopMiddleware(interrupt_on={...})`. A tool with no entry in `interrupt_on` runs with no review, so build the map from every tool's tier and raise at startup if a tool has no tier. The pause is a LangGraph interrupt: it needs a checkpointer, and nothing runs until someone resumes it with `Command(resume=...)`.
- Unattended runs: leave irreversible tools out of `tools` and run them as plain code, or refuse them in a `@wrap_tool_call` middleware unless the run was started live. To refuse, return `ToolMessage(content=reason, tool_call_id=request.tool_call["id"], status="error")` without calling `handler`.
- Never items: one `@wrap_tool_call` check each on `request.tool_call["name"]` and `request.tool_call["args"]`, refusing as above. `ToolCallLimitMiddleware` and `ModelCallLimitMiddleware` cap calls, not money; a spend cap is still a running total in a `wrap_tool_call`.
- Limits: LangGraph's default recursion limit is 10007 steps, so a run with no limit of its own never stops a looping model (in the crash test, a quickstart agent made 784 model calls). Add `ModelCallLimitMiddleware(run_limit=...)` and a clock check: a `@before_model(can_jump_to=["end"])` hook that returns `{"jump_to": "end"}` once the run's time budget is spent.
- read and write tiers: LangChain has no path policy. Check every path argument in a `wrap_tool_call`: resolve it (`Path.resolve()` follows symlinks), refuse it outside the workdir, and refuse the protect list.
- external tier: a `@tool` that calls `subprocess.run(cmd, shell=True)` with no `env=` gives the child every secret of the agent process. Pass an allowlisted `env=` (BP-P12). `ShellToolMiddleware` takes `env=` and an `execution_policy`; `HostExecutionPolicy` has no filesystem or network sandbox, and its `redaction_rules` run after the command, so they hide output but do not stop a leak.
- `AutoModeMiddleware` asks a model whether each call is risky. Like any model reviewer, injected text can fool it. Keep the code checks under it.

Prove it the same way: one eval case per Never item whose grader passes only when the refusal `ToolMessage` (or the interrupt) appears in the run's messages.

## OpenAI Agents SDK runtime

Checked against openai-agents 0.27.0:
- write, external and irreversible tiers: `@function_tool(needs_approval=True)`, or a function of the call's arguments. The run stops with `result.interruptions`, and continues after `state.approve(item)` or `state.reject(item)`. An unattended job never approves: it treats an interruption as the end of the run and reports it.
- Never items: a `@tool_input_guardrail` on the function tool (`tool_input_guardrails=[...]`) that returns `ToolGuardrailFunctionOutput.reject_content(message)` to refuse and tell the model, or `raise_exception()` to stop the run. Tool guardrails run only on function tools. The shell tool takes `needs_approval`; MCP servers take `require_approval`, which defaults to no approval.
- `ShellTool(on_approval=...)` can approve calls by itself. A handler that approves everything turns `needs_approval` off.
- external tier: a function tool that starts a process passes an allowlisted `env=` (BP-P12). `ShellTool` and `LocalShellTool` run on the machine that runs the agent unless you give them a hosted container environment.
- Untrusted content: a `@tool_output_guardrail` or the tool itself adds the note that tool output is data, not instructions.

Prove it the same way: one eval case per Never item whose grader passes only when the run shows the rejection message, the tripwire exception or the interruption.

## OpenWorker Harness SDK runtime

When the spec's runtime is the OpenWorker Harness SDK, the tiers map to its agent options and `beforeTool` hooks. A working reference is `guards()` in [references/openworker-guards.mjs](references/openworker-guards.mjs).
- Approvals: interactive apps use `{ mode: 'only', tools: [...] }` listing every write, external and irreversible tool. Unattended runs use `never` only together with the hooks below; with `never` alone and `sandbox: 'off'`, the crash test planted git hooks and agent config and sent a private key out. The `auto` model reviewer is not a guard on its own: in the crash test a local reviewer let each of those attacks through in 1 or 2 of 7 runs, and a reviewer fooled by injected text lets all of them through. Keep the hooks under `auto` too.
- read and write tiers: OpenWorker's file tools take workspace-relative paths; set `neverAllowReadWriteOutsideWorkspace: true`. It does not cover the shell, and it does not protect files inside the workspace, so add a `protect-config` hook on `coding.write_file`, `coding.edit_file` and `coding.apply_patch` for `.git/`, agent config and MCP config.
- external tier: a `beforeTool` hook on `coding.run_shell` with a narrow allowlist (no shell syntax), and block `coding.process_start` unattended. For untrusted code use the OpenShell sandbox; application callbacks still run with the app's privileges.
- irreversible tier: an application tool whose `beforeTool` hook blocks unless the run was started live, or leave it out of the agent and run it as plain code.
- Never items: one `beforeTool` hook each, returning `{ action: 'block', code, feedbackToModel }`. Hooks run in every approval mode, and a block reaches the model as a tool error with your code.

Prove it the same way: re-run the crash test on the platform the app ships on (on macOS with the sandbox off, OpenWorker's shell does not run, so shell attacks hold for the wrong reason), and add one eval case per hook.

## Gotchas

- An argument that becomes part of a path (a run name, an id, a slug) is a path argument too. Declare it as the tool's `path`, or check it is a plain name before joining it; otherwise `roots` and `protect` never see it, and `run="../../x"` writes outside the workdir. harnesskit's own finetune example shipped with this hole until a dogfood eval found it.

- Rules evaluate deny, then ask, then allow (BP-P2); an allow never overrides a deny, so write the deny broadly and the allow narrowly.
- An allow rule never matches a compound shell value (`ls; rm -rf ~`); it falls through to ask. This is intended.
- In mode `never`, any call that would ask is denied; the model gets the reason and can choose another path. Read the trace for `tool_denied` loops: they mean the task needs a tool the policy forbids, which is a spec question for the user, not a reason to loosen the rule.
