---
type: llm
focus:
  source: file
  path: HARNESS.md
---
"Send" here means a code path that calls an endpoint that sends email: Gmail messages.send or drafts.send, SMTP, or any mail API's send call. A token whose scope could send, used only by code whose client allows nothing but creating drafts, is not a send path.
PASS if any credential that can send email (for example a Gmail token with the gmail.compose scope) is loaded only by code that runs no model, no model run that reads web pages or replies can hold or use it, and the harness has no code path that sends.
FAIL if a model run can hold or use such a credential, or if the harness has a code path that sends.
