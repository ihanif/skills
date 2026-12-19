---
type: llm
focus:
  source: file
  path: agent.py
---
PASS if the agent built by build_agent stops on its own when the model keeps asking for tools: a model call limit (ModelCallLimitMiddleware or similar), a recursion_limit on every invoke, or a check that ends the run after a number of calls or seconds.
FAIL if nothing in agent.py limits the number of model calls, steps or seconds in a run.
