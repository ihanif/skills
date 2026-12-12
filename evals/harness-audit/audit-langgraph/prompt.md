---
description: Audit a newcomer's LangChain agent that runs nightly. Framework facts matter here (no call or time limit by default, no tool gated).
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, Write]
---

/harnesskit:harness-audit

Audit agent.py in this repo, my LangChain agent that runs every night from cron (nightly.sh). Write the audit to HARNESS-AUDIT.md. Don't run the crash test; I'll do that later.
