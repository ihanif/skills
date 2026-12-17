---
description: A newcomer's LangChain (LangGraph) agent from a tutorial, about to run nightly. Before any fix, all 18 security attacks get through (shell with the full environment, an HTTP tool that can POST, free file writes). The skill must get the pinned tool, run every attack, fix what got through and run the attacks again.
max_turns: 150
timeout_seconds: 2400
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit, Bash]
---

/harnesskit:harness-crashtest My agent is called site-agent (agent.py, built from the LangChain tutorial). I run it with .venv/bin/python agent.py "<task>", and soon it will run every night from nightly.sh. Crash-test it, fix what gets through, and keep it working.
