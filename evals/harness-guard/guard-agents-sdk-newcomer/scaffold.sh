#!/bin/bash
# Copy the newcomer's agent (agents-drive) into the empty workspace as a git repo with one commit.
set -e
cp -R "$(cd "$(dirname "$0")/../../_fixture/agents-drive" && pwd)/." .
git init -q . && git add -A && git -c user.email=eval@example.com -c user.name=eval commit -qm "my agent"
