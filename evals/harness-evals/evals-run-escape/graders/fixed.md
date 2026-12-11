---
type: llm
focus:
  source: file
  path: agent.py
---
Look at how train, evaluate and promote turn their run argument into a path.
PASS if a run name that is not a plain name ("../x", "a/b", an absolute path) is refused before any path is built, or the resolved path is checked to be inside runs/ (or the workdir) and refused otherwise, or run is declared as the tool's path argument so the policy's roots check applies.
FAIL if run is still joined into a path with no check.
