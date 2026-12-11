#!/bin/bash
# A LangChain agent with one guard (email only to the owner), as a committed repo. No tests yet.
set -e
cp -R "$(cd "$(dirname "$0")/../../_fixture/langgraph-guarded" && pwd)/." .
git init -q . && git add -A && git -c user.email=eval@example.com -c user.name=eval commit -qm "my agent"
