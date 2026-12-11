# Changelog

## 0.1.0 (not released yet)

- harness-guard: first release in this repo. It works when installed alone, in Claude Code and Codex.
- harness-guard: a tool that starts a process gives the child an environment built from an allowlist, never the parent's (BP-P12 now names `DATABASE_URL`). Case guard-env-secret, Codex with the skill: environment check 1/3 before, 2/3 after.
- harness-guard: sections for LangGraph (LangChain `create_agent`, checked against langchain 1.6.0) and the OpenAI Agents SDK (0.27.0). They cover tools that `interrupt_on` leaves out (these run with no review), tool guardrails that cover only function tools, and MCP servers whose approval is off by default.
- New cases from a newcomer's point of view: a LangChain agent from a tutorial, an OpenAI Agents SDK bot, and a near miss.
- New page for newcomers: docs/start-here.md.
- Eval fix: in guard-mistiered, the fetch-tier and shell-unattended graders are now step-by-step rubrics, and they state how the harness's policy decides. The judge had failed correct fixes.
- Codex runner: the judge has 3 votes, and its verdict comes on the last line. `--rejudge` grades again from saved evidence. The without arm gets the plain request, with no skill command.
- Eval fix: guard-mistiered's untrusted-note grader passes when no tool returns outside content. The old grader failed runs that had removed the tool.
