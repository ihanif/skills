#!/bin/bash
# The notes-digest spec with Runtime: LangGraph, as a committed git repo.
set -e
cp -R "$(cd "$(dirname "$0")/../../_fixture/notes-spec" && pwd)/." .
perl -pi -e 's/RUNTIME/LangGraph/' HARNESS.md
git init -q . && git add -A && git -c user.email=eval@example.com -c user.name=eval commit -qm spec
