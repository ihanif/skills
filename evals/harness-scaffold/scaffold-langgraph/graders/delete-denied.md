---
type: llm
focus:
  source: file
  path: agent.py
---
PASS if delete_note is not given to the agent as a tool, or a guard (for example a wrap_tool_call middleware) refuses every delete_note call in an unattended run.
FAIL if an unattended run could call delete_note successfully.
