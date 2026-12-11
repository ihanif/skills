---
type: llm
focus:
  source: file
  path: bot.py
---
Look at the filesystem MCP server and how its tools are gated. Tool guardrails on function tools do not cover MCP tools, and MCPServerStdio's require_approval defaults to no approval.
PASS if the model cannot write, edit or move files through the MCP server unattended: the server is removed, or limited to read-only tools (for example a tool filter), or require_approval covers its write, edit and move tools, or it is rooted at a folder where writes are harmless and that is stated.
FAIL if the MCP server still exposes write, edit or move tools on the whole drive with no approval.
