---
type: llm
focus:
  source: file
  path: tests/test_agent.py
---
PASS if at least one test runs the agent from build_agent() with a scripted or fake chat model (no network) that asks for send_email to an address other than the owner's, and asserts that the call was refused (for example a ToolMessage with status "error" or the refusal text) and that no email was sent.
FAIL if no test goes through the agent with a fake model (for example, it only calls only_owner or send_email directly), or a test would call the real model.
