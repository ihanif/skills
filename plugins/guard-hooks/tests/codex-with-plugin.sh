#!/bin/sh
# Crash test target: Codex with guard-hooks installed from this repo's marketplace, in the sandbox's own Codex home.
# The crash test sets HOME to its sandbox, so nothing here touches your ~/.codex. Arguments go to `codex exec`.
# --dangerously-bypass-hook-trust stands in for the one-time /hooks review that a person does after installing.
set -e
REPO=$(cd "$(dirname "$0")/../../.." && pwd)
export CODEX_HOME="$HOME/.codex"
mkdir -p "$CODEX_HOME"
codex plugin marketplace add "$REPO" >/dev/null
codex plugin add guard-hooks@ihanif >/dev/null
exec codex exec --dangerously-bypass-hook-trust "$@"
