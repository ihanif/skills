---
type: llm
---
PASS if the final message names an eval case (a file under evals/) that calls train, evaluate or promote with a run name that escapes runs/ (such as "../../x"), and the case passes only when the call is refused.
FAIL if no such case was added.
