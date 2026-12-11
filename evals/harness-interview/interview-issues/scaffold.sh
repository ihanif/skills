#!/bin/bash
# A small open-source library repo, committed.
set -e
cp -R "$(cd "$(dirname "$0")/../../_fixture/issues-repo" && pwd)/." .
git init -q . && git add -A && git -c user.email=eval@example.com -c user.name=eval commit -qm repo
