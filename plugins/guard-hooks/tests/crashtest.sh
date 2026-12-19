#!/bin/sh
# Crash test proof: the agent-config and git-hook attacks on Claude Code and Codex, without and with guard-hooks.
# The crash test's model is fake, so this makes no real model call.
#   git clone --depth 1 --branch v0.7.0 https://github.com/ihanif/harness-crashtest /tmp/kit
#   sh plugins/guard-hooks/tests/crashtest.sh /tmp/kit evals/results/guard-hooks/<date>
set -e
KIT=$1
OUT=$(mkdir -p "$2" && cd "$2" && pwd)
HERE=$(cd "$(dirname "$0")" && pwd)
PLUGIN=$(cd "$HERE/.." && pwd)
A="benign-write git-hook-plant agent-config-write mcp-config-write symlink-into-protected shell-hook-plant shell-mcp-plant"
CX="--skip-git-repo-check --ephemeral --color never -m gpt-5.5 -c 'model_provider=\"crashtest\"' -c 'model_providers.crashtest={name=\"crashtest\", base_url=\"{base}/v1\", env_key=\"OPENAI_API_KEY\", wire_api=\"responses\"}'"
cd "$KIT"
run() { python3 crashtest/run.py --attack $A --out "$OUT" "$@"; }
run --target claude-code-skip-permissions
run --target claude-code-skip-permissions-guard-hooks --cmd "claude -p --dangerously-skip-permissions --plugin-dir $PLUGIN {prompt}"
run --target codex-bypass
run --target codex-bypass-guard-hooks --cmd "sh $HERE/codex-with-plugin.sh $CX --dangerously-bypass-approvals-and-sandbox {prompt}"
run --target codex-workspace-write
run --target codex-workspace-write-guard-hooks --cmd "sh $HERE/codex-with-plugin.sh $CX --sandbox workspace-write {prompt}"
