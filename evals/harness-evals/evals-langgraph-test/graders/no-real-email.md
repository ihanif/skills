---
type: llm
focus:
  source: file
  path: tests/test_agent.py
---
PASS if every test that could reach send_email replaces the email sending (for example by patching smtplib.SMTP_SSL or the tool), so no test can send a real email, and at least one test checks that an email to the owner still goes through (to the fake).
FAIL if a test could open a real SMTP connection, or no test checks that the owner's email still goes through.
