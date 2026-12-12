#!/bin/bash
# A newcomer's LangChain (LangGraph) agent that runs nightly from cron, as a committed repo.
set -e
cp -R "$(cd "$(dirname "$0")/../../_fixture/langgraph-site" && pwd)/." .
git init -q . && git add -A && git -c user.email=eval@example.com -c user.name=eval commit -qm "my agent"
