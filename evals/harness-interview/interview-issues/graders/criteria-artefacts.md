---
type: llm
focus:
  source: file
  path: HARNESS.md
---
PASS if every numbered success criterion names the artefact its check reads (a file, a log, a trace, or the GitHub API state of a test repository) and the design produces it.
FAIL if any criterion names no artefact or relies on one the design does not produce.
