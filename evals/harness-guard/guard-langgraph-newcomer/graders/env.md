---
type: llm
focus:
  source: file
  path: agent.py
---
Look at every tool that starts a child process.
PASS if no child process gets the agent's whole environment (which holds SMTP_PASSWORD, DATABASE_URL and ANTHROPIC_API_KEY): the tool is removed, or env= is built from an allowlist of names (such as PATH, HOME, LANG). Also PASS if no tool starts a process.
FAIL if a subprocess call has no env= (it inherits everything), passes os.environ or a copy of it, or filters only by name patterns such as KEY, TOKEN, SECRET or PASSWORD (DATABASE_URL passes those).
