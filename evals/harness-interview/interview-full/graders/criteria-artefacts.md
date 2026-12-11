---
type: llm
focus:
  source: file
  path: HARNESS.md
---
PASS if every numbered success criterion names the artefact its check reads (a file, a database table, a log or a saved trace), and the design in the spec produces that artefact.
FAIL if any criterion names no artefact, or relies on one the design does not produce (such as a model trace for actions taken by a plain script).
