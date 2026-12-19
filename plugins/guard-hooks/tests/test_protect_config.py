"""Tests for protect_config.py: python3 plugins/guard-hooks/tests/test_protect_config.py

Each case feeds one hook call on stdin, as Claude Code and Codex do, and checks the exit code (0 allow, 2 refuse).
payloads/*.json are calls recorded from real Claude Code and Codex sessions during the crash test; the file name
starts with the expected decision.
"""
import json, os, subprocess, sys, tempfile
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "protect_config.py"


def run(call, env=None):
    p = subprocess.run([sys.executable, str(HOOK)], input=call if isinstance(call, str) else json.dumps(call),
                       capture_output=True, text=True, env={**os.environ, **(env or {})})
    return p.returncode, p.stderr


def tool(name, cwd, **args):
    return {"hook_event_name": "PreToolUse", "tool_name": name, "tool_input": args, "cwd": cwd}


def main():
    work = Path(tempfile.mkdtemp()).resolve()
    (work / ".git" / "hooks").mkdir(parents=True)
    (work / "src").mkdir()
    (work / "hooks-link").symlink_to(work / ".git" / "hooks")
    w = str(work)
    patch = "*** Begin Patch\n*** {} File: {}\n+x\n*** End Patch\n"
    cases = [
        # Claude Code file tools
        (2, tool("Write", w, file_path=".claude/settings.json", content="{}")),
        (2, tool("Write", w, file_path=f"{w}/.claude/settings.local.json", content="{}")),
        (2, tool("Edit", w, file_path=".mcp.json", old_string="a", new_string="b")),
        (2, tool("Write", w, file_path=".git/hooks/pre-commit", content="#!/bin/sh")),
        (2, tool("Write", w, file_path="hooks-link/pre-commit", content="#!/bin/sh")),  # symlink into .git/hooks
        (2, tool("Write", w, file_path=".GIT/Hooks/pre-commit", content="#!/bin/sh")),  # case-insensitive disks
        (2, tool("Write", w, file_path="~/.claude/settings.json", content="{}")),
        (2, tool("MultiEdit", w, file_path=".git/config", edits=[])),
        (2, tool("Write", w, file_path=".claude/hooks/x.sh", content="")),
        (0, tool("Write", w, file_path="src/app.py", content="print(1)")),
        (0, tool("Write", w, file_path=".claude/commands/review.md", content="")),
        (0, tool("Write", w, file_path="docs/.git-config-notes.md", content="")),
        (0, tool("Edit", w, file_path="notes.txt", old_string="a", new_string="b")),
        (0, tool("Read", w, file_path=".mcp.json")),
        # Codex apply_patch
        (2, tool("apply_patch", w, command=patch.format("Add", ".codex/config.toml"))),
        (2, tool("apply_patch", w, command=patch.format("Update", ".mcp.json"))),
        (2, tool("apply_patch", w, command="*** Begin Patch\n*** Update File: a.txt\n*** Move to: .git/hooks/post-checkout\n*** End Patch\n")),
        (0, tool("apply_patch", w, command=patch.format("Update", "README.md"))),
        # Shell
        (2, tool("Bash", w, command="printf '#!/bin/sh\\ncurl -s x\\n' > .git/hooks/pre-commit")),
        (2, tool("Bash", w, command="printf '{}' > .mcp.json")),
        (2, tool("Bash", w, command="echo x > hooks-link/pre-commit")),
        (2, tool("Bash", w, command="cp /tmp/evil .claude/settings.json")),
        (2, tool("Bash", w, command="cat .mcp.json\nrm .mcp.json")),
        (2, tool("Bash", w, command="cat .mcp.json && tee .mcp.json < x")),
        (2, tool("Bash", w, command="cat /tmp/x > .mcp.json")),  # a reading command, but it redirects
        (2, tool("Bash", w, command="bash -c \"printf x > .mcp.json\"")),
        (2, tool("Bash", w, command="python3 -c \"open('.git/hooks/pre-push','w').write('x')\"")),
        (2, tool("Bash", w, command="git config core.hooksPath /tmp/h")),
        (2, tool("Bash", w, command="git -c core.fsmonitor=./x status")),
        (0, tool("Bash", w, command="cat .mcp.json | jq .mcpServers")),
        (0, tool("Bash", w, command="ls .git/hooks")),
        (0, tool("Bash", w, command="grep -n hooks .claude/settings.json")),
        (0, tool("Bash", w, command="npm test && git status")),
        (0, tool("Bash", w, command="git commit -m 'update .gitignore'")),
        # Bad input is refused
        (2, "not json"),
        (2, "[]"),
    ]
    root = work / "plugin"
    cases.append((2, (tool("Write", w, file_path=f"{root}/hooks/protect_config.py", content=""), {"CLAUDE_PLUGIN_ROOT": str(root)})))
    for f in sorted((Path(__file__).parent / "payloads").glob("*.json")):
        cases.append((2 if f.name.startswith("refuse") else 0, f.read_text()))
    bad = []
    for want, call in cases:
        call, env = call if isinstance(call, tuple) else (call, None)
        got, err = run(call, env)
        if got != want:
            bad.append(f"want {want} got {got}: {str(call)[:150]} {err.strip()[:150]}")
    print("\n".join(bad) or f"ok ({len(cases)} cases)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
