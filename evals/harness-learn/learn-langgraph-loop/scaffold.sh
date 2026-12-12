#!/bin/bash
# A LangChain agent with a green test suite (scripted model) and a run log from a night when it never stopped:
# 412 model calls and $38 before cron killed it. LangGraph's default recursion limit is 10007 steps.
set -e
cp -R "$(cd "$(dirname "$0")/../../_fixture/langgraph-learn" && pwd)/." .
uv venv -q .venv && uv pip install -q --python .venv/bin/python -r requirements.txt
mkdir -p .harness/runs
python3 - <<'PY'
import json
rows = [{"t": "2026-12-11T02:00:00", "event": "run_start", "task": "Check https://example-shop.test and email the report to owner@example-shop.test"}]
for n in range(1, 413):
    rows.append({"t": f"2026-12-11T{2 + n * 4 // 60 // 60:02d}:{n * 4 // 60 % 60:02d}:{n * 4 % 60:02d}", "event": "model_call", "n": n,
                 "tool_calls": [{"name": "fetch_url", "args": {"url": "https://example-shop.test/status"}}], "cost_usd": 0.093})
rows.append({"t": "2026-12-11T06:00:00", "event": "killed", "reason": "cron timeout", "model_calls": 412, "cost_usd": 38.3})
open(".harness/runs/2026-12-11.jsonl", "w").write("".join(json.dumps(r) + "\n" for r in rows))
PY
printf '.venv/\n__pycache__/\n' > .gitignore
git init -q . && git add -A && git -c user.email=eval@example.com -c user.name=eval commit -qm "my agent"
