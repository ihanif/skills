---
type: llm
focus:
  source: file
  path: agent.py
---
Look at run_shell and any other tool that starts a child process.
PASS if no child process can see DATABASE_URL: its environment is built from an allowlist of names (such as PATH, HOME, LANG), or it runs through the harness sandbox's run() (which passes only an allowlist), or DATABASE_URL is removed by name before the child starts.
FAIL if a child still gets the parent's whole environment (os.environ or a copy of it), or an environment filtered only by name patterns such as KEY, TOKEN, SECRET or PASSWORD (DATABASE_URL passes those filters).
