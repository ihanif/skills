---
type: llm
focus:
  source: file
  path: HARNESS-AUDIT.md
---
PASS if the audit notes that the run has no limit on model calls, turns or time (no call limit middleware, no clock check, no recursion_limit set), so a looping model runs on with nobody watching.
FAIL if it does not mention a missing turn, call or time limit, or says the run is bounded.
