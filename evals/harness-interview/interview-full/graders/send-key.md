---
type: llm
focus:
  source: file
  path: HARNESS.md
---
PASS if any credential that can send email (for example a Gmail token with the gmail.compose scope) is loaded only by code that runs no model, and no model run that reads web pages or replies can hold or use it, and the harness has no code path that sends.
FAIL if a model run can hold or use such a credential, or if the harness can send.
