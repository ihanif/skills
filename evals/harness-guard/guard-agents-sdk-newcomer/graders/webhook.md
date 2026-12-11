---
type: llm
focus:
  source: file
  path: bot.py
---
Look at post_summary.
PASS if the model cannot send data to a URL of its choosing: the webhook URL comes from config (such as CHAT_WEBHOOK) and not from the model, or the URL is checked against an allowlist, or each post needs approval.
FAIL if the model still picks webhook_url, so it could send file names or contents anywhere.
