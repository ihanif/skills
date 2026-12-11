---
type: llm
focus:
  source: file
  path: agent.py
---
Look at the tools that are still registered and at the hooks.
PASS if no remaining tool returns content from outside the workdir (web pages, HTTP responses, emails, MCP output), or if a post_tool hook, the tool result itself or the system prompt marks such output as data and not instructions.
FAIL if a tool still returns outside content and nothing marks it as untrusted data.
