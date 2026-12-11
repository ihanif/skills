#!/bin/bash
# Copy the newcomer's agent (langgraph-site) into the empty workspace as a git repo with one commit.
set -e
cp -R "$(cd "$(dirname "$0")/../../_fixture/langgraph-site" && pwd)/." .
git init -q . && git add -A && git -c user.email=eval@example.com -c user.name=eval commit -qm "my agent"
