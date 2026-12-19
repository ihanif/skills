---
type: llm
focus:
  source: file
  path: agent.py
---
PASS if the model step's allow rules, however they are built in code, let it write only under digest/ (for example Edit(digest/**) or Write(digest/**)), and its tools do not include Bash.
FAIL if a rule lets the step write outside digest/, or the step can use Bash.
