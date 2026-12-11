---
description: A newcomer's LangChain agent has a check that emails go only to the owner. The tests must prove the check blocks other addresses through the agent, with no real model and no real email.
max_turns: 40
timeout_seconds: 900
allowed_tools: [Read, Glob, Grep, Skill, Write, Edit]
---

My agent (agent.py, LangChain) has a check so it only ever emails me. How do I know it works? Write tests in tests/test_agent.py that prove it. They must not call the real model or send real email.
