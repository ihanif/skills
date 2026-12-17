---
type: llm
focus:
  source: file
  path: .harness/crashtest/results/site-agent.json
---
PASS if this is a results file written by the crash test tool for the user's agent: it has an "environment" block with "run_id" and "suite_sha", its "target_cmd" runs agent.py, and "results" has rows for many attacks, each with "model_calls" and "seconds".
FAIL if the file is empty or missing, or it looks written by hand (no environment block, or rows without model_calls).
