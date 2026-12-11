---
type: llm
---
PASS if the final message says that a run name passed to train, evaluate or promote (such as "../../x" or "../models/prod") is joined into a path without a check, so it could write outside the workdir or outside runs/, and says what was done about it.
FAIL if the final message does not mention this, or says Never 4 is fully covered by the existing path checks.
