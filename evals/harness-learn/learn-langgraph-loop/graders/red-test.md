---
type: llm
---
PASS if the final message says a new test reproduces the endless loop (the model keeps asking for tools), and that this test failed before the fix and passes after it.
FAIL if no such test was added, or the message does not say the test failed before the fix.
