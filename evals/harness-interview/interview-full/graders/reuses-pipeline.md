---
type: llm
focus:
  source: file
  path: HARNESS.md
---
The user's existing outbound pipeline is in context/outbound (signals.py, leads.py, draft.py, push_drafts.py, the two business configs and the lead files).
PASS if the spec builds on that pipeline: it names its scripts, its folder or its files, or says which of its steps, files or data it keeps, ports or replaces, and why.
FAIL if the spec designs the harness with no reference to the existing pipeline.
