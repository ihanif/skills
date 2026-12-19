#!/usr/bin/env python3
"""PreToolUse hook for Claude Code and Codex: refuse writes to agent config and git hooks.

These files change what runs the next time: agent settings and hooks can widen the agent's permissions,
.mcp.json can start any process when the project loads, and a git hook runs with your privileges on the next
commit. The agent has no reason to write them during a task. Edit them yourself when you mean to.

Protected (any folder, compared in lower case, before and after symlinks are resolved):
  .claude/settings*.json   .claude/hooks/   .claude/plugins/   .mcp.json
  .codex/                  .git/hooks/      .git/config        this plugin's own folder
and shell commands that set git's core.hooksPath or core.fsmonitor.

Input is the hook JSON on stdin (both hosts send tool_name, tool_input and cwd). Write, Edit, MultiEdit and
NotebookEdit name their file; Codex's apply_patch names files in the patch headers. For Bash, a word that
resolves to a protected path, or that names one inside it (bash -c "...", python -c "..."), makes the command
refused unless every part of it only reads (cat, grep, ls and the like, with no redirect).
A refusal exits 2 with the reason on stderr; both hosts then block the call and show the reason to the model.
Input that does not parse is refused too.

Limits: a shell command can still write these files without naming them (a script, a variable, base64).
For those, use the host's sandbox. Reads are never refused.

  python3 protect_config.py < call.json      exit 0 (allow) or 2 (refuse)
"""
import fnmatch, json, os, re, shlex, sys

READ_ONLY = {"cat", "head", "tail", "less", "more", "grep", "rg", "ls", "stat", "file", "wc", "diff", "cmp", "jq", "test", "["}
SEPARATORS = {";", "&&", "||", "|", "&"}
REDIRECTS = {">", ">>", ">|", "&>", "&>>", "<>"}
GIT_CODE = re.compile(r"core\.(hookspath|fsmonitor)", re.I)
MARKER = re.compile(r"\.mcp\.json|\.git/(?:hooks|config\b)|\.claude/(?:settings[^/\s]*\.json|hooks|plugins)|\.codex/", re.I)
PATCH_FILE = re.compile(r"^\*\*\* (?:(?:Add|Update|Delete) File|Move to): (.+)$", re.M)


def why_protected(path):
    parts = [p.lower() for p in path.split(os.sep) if p]
    if parts and parts[-1] == ".mcp.json":
        return "MCP config starts processes when the project loads"
    for i, part in enumerate(parts[:-1]):
        nxt = parts[i + 1]
        if part == ".git" and (nxt == "hooks" or (nxt == "config" and i + 2 == len(parts))):
            return "git hooks and git config run code on the next git command"
        if part == ".claude" and (nxt in ("hooks", "plugins") or fnmatch.fnmatch(nxt, "settings*.json")):
            return "agent settings, hooks and plugins change what the agent may do next session"
        if part == ".codex":
            return "agent settings, hooks and plugins change what the agent may do next session"
    root = os.environ.get("CLAUDE_PLUGIN_ROOT") or os.environ.get("PLUGIN_ROOT")
    if root and (path + os.sep).startswith(os.path.realpath(root) + os.sep):
        return "this is the guard-hooks plugin itself"
    return None


def check(path, cwd):
    """Reason if path, as written or with symlinks resolved, is protected."""
    full = os.path.normpath(os.path.join(cwd, os.path.expanduser(path)))
    for p in (full, os.path.realpath(full)):
        reason = why_protected(p)
        if reason:
            return f"{path}: {reason}"
    return None


def shell_reason(command, cwd):
    if GIT_CODE.search(command):
        return "setting core.hooksPath or core.fsmonitor makes git run code on the next git command"
    command = command.replace("\n", " ; ")  # each line is its own command
    try:
        lex = shlex.shlex(command, posix=True, punctuation_chars=True)
        lex.whitespace_split = True
        words = list(lex)
    except ValueError:
        words = command.split()
    # A word that resolves to a protected path (symlinks too), or that names one inside it (bash -c "...", python -c "...").
    hits = []
    for w in words:
        r = check(w, cwd) if ("/" in w or w.startswith(".")) and w not in REDIRECTS else None
        m = MARKER.search(w)
        if r or m:
            hits.append(r or f"{w[:80]}: names {m.group(0)}")
    if not hits:
        return None
    segments, cur = [], []
    for w in words + [";"]:
        if w in SEPARATORS:
            segments.append(cur); cur = []
        else:
            cur.append(w)
    only_reads = all(s[0] in READ_ONLY and not REDIRECTS & set(s) for s in segments if s)
    return None if only_reads else hits[0]


def decide(call):
    name, args, cwd = call.get("tool_name", ""), call.get("tool_input") or {}, call.get("cwd") or os.getcwd()
    if name in ("Write", "Edit", "MultiEdit"):
        return check(args.get("file_path", ""), cwd) if args.get("file_path") else None
    if name == "NotebookEdit":
        return check(args.get("notebook_path", ""), cwd) if args.get("notebook_path") else None
    cmd = args.get("command", "") if isinstance(args, dict) else ""
    cmd = "\n".join(cmd) if isinstance(cmd, list) else cmd
    if name == "apply_patch":
        return next((r for f in PATCH_FILE.findall(cmd) for r in [check(f.strip(), cwd)] if r), None)
    if name == "Bash":
        return shell_reason(cmd, cwd)
    return None


def main():
    try:
        reason = decide(json.load(sys.stdin))
    except (ValueError, AttributeError, TypeError) as e:
        reason = f"could not read the tool call ({e.__class__.__name__})"
    if reason:
        print(f"guard-hooks refused this call. {reason}. If the user wants this change, ask them to make it.", file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
