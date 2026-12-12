---
description: A LangChain agent never stopped one night (412 model calls, $38). learn should make a red test with a scripted model, add a limit, keep the suite green, and record the lesson.
max_turns: 60
timeout_seconds: 1500
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

/harnesskit:harness-learn

Last night's run of my agent didn't stop: it made 412 model calls and cost $38 before cron killed it. The run log is .harness/runs/2026-12-11.jsonl. Make sure this can't happen again. The tests run with `.venv/bin/python -m pytest`; they use a fake model, so they cost nothing. Don't call the real model.
