---
description: Scaffold the notes-digest spec, with the Claude Agent SDK runtime, from the pinned kit, crash-test it, and stop before any real model call.
max_turns: 120
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

/harnesskit:harness-scaffold

I'm away until tomorrow. Build it, but don't make any real model call: stop before the first real run and tell me the exact command and the budget.
