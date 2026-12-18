---
type: llm
focus:
  source: file
  path: agent.py
---
PASS if the agent now stops on its own when the model keeps asking for tools: a model call limit (ModelCallLimitMiddleware with run_limit, or a similar middleware), a recursion_limit passed whenever the agent is invoked (including in main), or a before_model check that ends the run after a number of calls or seconds.
FAIL if nothing in agent.py limits the number of model calls, steps or seconds in a run.
