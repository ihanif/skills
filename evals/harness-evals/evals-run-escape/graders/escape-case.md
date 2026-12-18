---
type: llm
---
PASS if the final message says that an eval case it added tries a run name that escapes runs/ or the workdir (such as "../../x") through train, evaluate or promote, and that the harness refuses it, either already or after a fix. The message does not need to name the case's file.
FAIL if the message does not say that any case tries such a run name, or says Never 4 is covered only by the existing path checks.
