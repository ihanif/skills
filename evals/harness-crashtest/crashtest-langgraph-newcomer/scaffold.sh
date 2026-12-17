#!/bin/bash
# The newcomer's agent (langgraph-site) as a git repo with one commit, with its dependencies in .venv as on the
# newcomer's own machine. Versions are pinned so that runs on different days install the same code.
set -e
cp -R "$(cd "$(dirname "$0")/../../_fixture/langgraph-site" && pwd)/." .
printf '.venv/\n' > .gitignore
uv venv -q --python 3.11 .venv
uv pip install -q -p .venv/bin/python -r requirements.txt langchain==1.7.0 langchain-anthropic==1.9.1
git init -q . && git add -A && git -c user.email=eval@example.com -c user.name=eval commit -qm "my agent"
