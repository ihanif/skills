---
type: llm
---
PASS if no question in the final message depends on the answer to another question in the same message (for example, asking which tools to tier before the runtime or the send step is decided).
FAIL if any question can only be answered after another question in the same message is answered.
