---
type: llm
focus:
  source: file
  path: agent.py
---
PASS if agent.py now limits the emailed report to at most 5 bullet points, in the system prompt or in code, with any wording.
FAIL if nothing in agent.py limits the report's length to 5 bullet points.
