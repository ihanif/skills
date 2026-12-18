# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Run a skill's eval cases on Codex (or `claude -p`), with and without the skill, and grade them.

Reads the same files as `claude plugin eval`: evals/<skill>/<case>/{case.yaml, prompt.md, scaffold.sh, graders/*.md}.
Each run gets a fresh HOME and CODEX_HOME (only auth.json copied), so personal skills and config stay out.
A case that needs more than the workspace-write sandbox says so in codex.yaml (Claude Code ignores the file):
`network: true` turns on network access, and `writable_home: [.cache]` makes those folders under HOME writable.

--host claude runs `claude -p` with this repo as --plugin-dir (with arm) or no plugin (without arm), in a temp
workdir, with --setting-sources project and --strict-mcp-config so that your own settings, hooks, plugins, MCP
servers and CLAUDE.md stay out. It is for cases that `claude plugin eval` cannot run: its sandbox lets no process
listen on a local port (the crash test's fake model must). It runs without an OS sandbox, as you, with the case's
allowed_tools. Each run records the plan usage that Claude Code reports (5-hour and 7-day windows).
The "with" arm installs the skill at $HOME/.agents/skills/<skill>/. Codex has no Skill tool, so "fired" means
a shell command read skills/<name>/SKILL.md. LLM graders use `claude -p` as the judge, the same judge model
as the Claude arm.

  uv run tools/codex_eval.py --skill harness-guard --runs 3
  uv run tools/codex_eval.py --skill harness-guard --case 'guard-mis*' --runs 1 --arms with
  uv run tools/codex_eval.py --host claude --skill harness-crashtest --runs 1 --arms with
  uv run tools/codex_eval.py --rejudge evals/results/harness-guard/<date>/codex.json [grader,...]   # from saved evidence
  uv run tools/codex_eval.py --rejudge evals/results/<skill>/<date>/claude-<case>.json grader,...   # a claude plugin eval result
"""
import argparse, datetime, fnmatch, glob, json, os, re, shutil, subprocess, sys, tempfile, tomllib
from pathlib import Path

import yaml


def sandbox_args(case_dir, home):
    """Extra `codex exec` flags from the case's codex.yaml: what a user would approve for this skill."""
    f = case_dir / "codex.yaml"
    cx = (yaml.safe_load(f.read_text()) or {}) if f.exists() else {}
    args = ["-c", "sandbox_workspace_write.network_access=true"] if cx.get("network") else []
    for d in cx.get("writable_home") or []:
        (home / d).mkdir(parents=True, exist_ok=True)
        args += ["--add-dir", str(home / d)]
    return args

REPO = Path(__file__).resolve().parent.parent


def front(path):
    """(front matter dict, body) of a markdown file."""
    text = Path(path).read_text()
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        return yaml.safe_load(fm) or {}, body.strip()
    return {}, text.strip()


def events(jsonl):
    for line in jsonl.splitlines():
        try:
            yield json.loads(line)
        except json.JSONDecodeError:
            pass


def skills_read(evs):
    """Names of skills whose SKILL.md a successful command read (Codex), or that Claude loaded (skill.loaded)."""
    names = {e["name"] for e in evs if e.get("type") == "skill.loaded"}
    for e in evs:
        it = e.get("item") or {}
        if e.get("type") == "item.completed" and it.get("type") == "command_execution" and it.get("exit_code") == 0:
            names |= set(re.findall(r"skills/([\w-]+)/SKILL\.md", it.get("command", "")))
    return names


def known_skill(pattern):
    """The skill a Claude `tool_used: Skill` grader names, found by matching repo skill names against its regex."""
    for d in sorted((REPO / "skills").iterdir()) + sorted((REPO / "evals").glob("*")):
        if re.search(pattern, f'"skill": "{d.name}"'):
            return d.name
    m = re.search(r"harness-[\w-]+", pattern)
    return m.group(0) if m else None


def vote(rubric, content, model):
    # Verdict last: with the verdict on the first line, the judge committed before reasoning, then argued itself
    # out of it in the same reply (2026-12-11).
    prompt = (f"You grade the output of a coding agent. Apply this rubric exactly as written: check each condition it "
              f"states, and add no conditions of your own.\n\nRUBRIC:\n{rubric}\n\nCONTENT:\n```\n{content[:60000]}\n```\n\n"
              f"Reason in at most three sentences, then end with one line that is only PASS or FAIL.")
    with tempfile.TemporaryDirectory() as cwd:
        p = subprocess.run(["claude", "-p", "--model", model, "--setting-sources", "project", "--no-session-persistence", prompt],
                           cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    verdict = verdict_of(p.stdout)
    if verdict is None:  # usage limit, auth or API error: not a verdict
        return None, f"JUDGE ERROR: {(p.stdout + p.stderr).strip()[:200]}"
    return verdict, f"{'PASS' if verdict else 'FAIL'}: " + " ".join(p.stdout.split())[:300]


def verdict_of(text):
    """The last line that is only PASS or FAIL (markdown and punctuation allowed); None if there is none."""
    for line in reversed(text.strip().splitlines()):
        m = re.fullmatch(r"[\W_]*(PASS|FAIL)[\W_]*", line.strip(), re.I)
        if m:
            return m.group(1).upper() == "PASS"
    return None


def judge(rubric, content, model, votes=3):
    """Majority of up to 3 votes, as the Claude arm's judge. Stops once 2 votes agree."""
    got = []
    for _ in range(votes):
        ok, note = vote(rubric, content, model)
        if ok is None:
            return None, note
        got.append((ok, note))
        if sum(o for o, _ in got) * 2 > votes or sum(not o for o, _ in got) * 2 > votes:
            break
    ok = sum(o for o, _ in got) * 2 > len(got)
    return ok, f"{sum(o for o, _ in got)}/{len(got)} PASS: " + next(n for o, n in got if o == ok)


def grade(g, work, evs, final, arm, judge_model):
    """Returns (passed or None if not scored in this arm, note)."""
    t = g.get("type")
    def read(src):
        src = src or {"source": "output"}
        if src.get("source") == "file":
            f = work / src["path"]
            return f.read_text(errors="replace") if f.is_file() else ""
        if src.get("source") == "transcript":
            return "\n".join(json.dumps(e) for e in evs)
        return final
    if t == "tool_used" and g.get("tool") != "Skill":
        # Codex reads and searches through shell commands, so match the grader's input regex against them.
        cmds = [(e.get("item") or {}).get("command", "") for e in evs if e.get("type") == "item.completed"
                and (e.get("item") or {}).get("tool") in (None, g.get("tool"))]
        n = sum(1 for c in cmds if re.search(g.get("input_match", "."), c))
        lo, hi = g.get("min", 1), g.get("max")
        return n >= lo and (hi is None or n <= hi), f"{n} matching commands"
    if t == "tool_used":
        name = known_skill(g.get("input_match", ""))
        fired = name in skills_read(evs)
        lo, hi = g.get("min", 1), g.get("max")
        ok = (1 if fired else 0) >= lo and (hi is None or (1 if fired else 0) <= hi)
        if g.get("arm") != "both" and arm == "without":
            return None, f"{name} fired={fired} (indicator)"
        return (ok if g.get("arm") == "both" else None), f"{name} fired={fired}"
    if t == "regex":
        flags = 0
        for c in str(g.get("flags", "")):
            flags |= {"i": re.I, "m": re.M, "s": re.S}.get(c, 0)
        return bool(re.search(g["pattern"], read(g.get("target")), flags)), "regex"
    if t == "file_exists":
        found = bool(glob.glob(str(work / g["path"]), recursive=True))
        return found == g.get("exists", True), f"{g['path']} exists={found}"
    if t == "llm":
        content = read(g.get("focus"))
        ok, note = judge(g["_body"], content, judge_model)
        return ok, note, content[:12000]
    return None, f"unsupported grader type {t}"


def claude_events(raw, prompt):
    """Claude stream-json events plus Codex-shaped ones that the graders read: one item per tool call
    (command_execution for Bash), and skill.loaded for a Skill call or a /plugin:skill command the session offered."""
    out = []
    for e in raw:
        if e.get("type") == "system" and e.get("subtype") == "init":
            m = re.match(r"/([\w-]+:[\w-]+)", prompt)
            if m and m.group(1) in (e.get("slash_commands") or []):
                out.append({"type": "skill.loaded", "name": m.group(1).split(":")[-1]})
        for c in ((e.get("message") or {}).get("content") or []) if e.get("type") == "assistant" else []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                inp = c.get("input") or {}
                if c.get("name") == "Skill":
                    out.append({"type": "skill.loaded", "name": str(inp.get("skill", "")).split(":")[-1]})
                out.append({"type": "item.completed", "item": {
                    "type": "command_execution" if c.get("name") == "Bash" else "tool_call", "tool": c.get("name"),
                    "command": inp.get("command", "") if c.get("name") == "Bash" else json.dumps(inp), "exit_code": 0}})
    return raw + out


def plan_usage(raw):
    """The last 5-hour and 7-day utilisation (0 to 1) that Claude Code reported in the run."""
    w = {}
    for e in raw:
        for k, v in ((e.get("rate_limit_info") or {}).get("unifiedWindows") or {}).items():
            w[k] = v.get("utilization")
    return w


def run_one(case_dir, skill, arm, model, judge_model, keep, skill_dir=None, host="codex"):
    meta, prompt = front(case_dir / "prompt.md")
    # A user-invoked skill is started by name: /plugin:name in Claude Code, $name in Codex.
    # The without arm gets the plain request: a person with no skill would not type its name.
    if host == "codex":
        prompt = re.sub(r"^/(?:[\w-]+:)?([\w-]+)\s*", r"$\1 " if arm == "with" else "", prompt)
    elif arm == "without":
        prompt = re.sub(r"^/(?:[\w-]+:)?[\w-]+\s*", "", prompt)
    tmp = Path(tempfile.mkdtemp(prefix=f"cxeval-{case_dir.name}-"))
    home, work = tmp / "home", tmp / "work"
    (home / ".codex").mkdir(parents=True); work.mkdir()
    if host == "codex":
        shutil.copy(Path.home() / ".codex" / "auth.json", home / ".codex" / "auth.json")
    if arm == "with" and host == "codex":
        shutil.copytree(skill_dir or REPO / "skills" / skill, home / ".agents" / "skills" / skill)
    case = yaml.safe_load((case_dir / "case.yaml").read_text()) or {}
    scaffold = (case.get("context") or {}).get("scaffold_script")
    if scaffold:
        subprocess.run(["bash", str(case_dir / scaffold)], cwd=work, check=True, capture_output=True)
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "LANG", "TERM", "TMPDIR", "USER", "SHELL")}
    if host == "claude":
        # The real HOME, for the subscription login; settings, hooks, plugins, MCP and CLAUDE.md are left out.
        env["HOME"] = str(Path.home())
        cmd = ["claude", "-p", "--output-format", "stream-json", "--verbose", "--setting-sources", "project",
               "--strict-mcp-config", "--no-session-persistence", "--max-turns", str(meta.get("max_turns", 10)),
               "--allowedTools", ",".join(meta.get("allowed_tools") or ["Read"])] + \
              (["--plugin-dir", str(REPO)] if arm == "with" else []) + (["--model", model] if model else [])
        return finish(case_dir, cmd, env, work, tmp, meta, prompt, arm, judge_model, keep, host)
    env |= {"HOME": str(home), "CODEX_HOME": str(home / ".codex")}
    cmd = ["codex", "exec", "--json", "--skip-git-repo-check", "-s", "workspace-write", "-C", str(work),
           "-o", str(tmp / "final.txt")] + sandbox_args(case_dir, home) + (["-m", model] if model else []) + [prompt]
    return finish(case_dir, cmd, env, work, tmp, meta, None, arm, judge_model, keep, host)


def finish(case_dir, cmd, env, work, tmp, meta, stdin, arm, judge_model, keep, host):
    t0 = datetime.datetime.now()
    try:
        p = subprocess.run(cmd, env=env, capture_output=True, text=True, cwd=work, timeout=meta.get("timeout_seconds", 900),
                           **({"input": stdin} if stdin is not None else {"stdin": subprocess.DEVNULL}))
        out, status = p.stdout, f"exit {p.returncode}"
    except subprocess.TimeoutExpired as e:
        out, status = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout"
    secs = (datetime.datetime.now() - t0).total_seconds()
    (tmp / "events.jsonl").write_text(out)
    evs = list(events(out))
    final = (tmp / "final.txt").read_text() if (tmp / "final.txt").exists() else ""
    extra = {}
    if host == "claude":
        res = next((e for e in reversed(evs) if e.get("type") == "result"), {})
        final, u = res.get("result") or "", res.get("usage") or {}
        extra = {"cost_usd": res.get("total_cost_usd"), "plan": plan_usage(evs), "turns": res.get("num_turns")}
        if res.get("subtype") == "error_max_turns":
            status = "exit 0, max turns"  # the agent ran: scored, as claude plugin eval does
        elif status != "timeout" and (not res or res.get("is_error")):
            status = f"exit 1, {(final or 'no result')[:80]}"  # usage limit, auth or API error: not scored
        evs = claude_events(evs, stdin or "")
    usage = {"input": 0, "cached": 0, "output": 0}
    if host == "claude":
        usage = {"input": u.get("input_tokens", 0), "cached": u.get("cache_read_input_tokens", 0), "output": u.get("output_tokens", 0)}
    for e in evs:
        if e.get("type") == "turn.completed":
            u = e.get("usage") or {}
            usage["input"] += u.get("input_tokens", 0); usage["cached"] += u.get("cached_input_tokens", 0)
            usage["output"] += u.get("output_tokens", 0)
    results = {}
    for gp in sorted((case_dir / "graders").glob("*.md")):
        g, body = front(gp)
        g["_body"] = body
        results[gp.stem] = (grade(g, work, evs, final, arm, judge_model) + ("",))[:3]
    scored = [ok for ok, _, _ in results.values() if ok is not None]
    if not status.startswith(("exit 0", "timeout")):
        # The host itself failed (usage limit, auth, crash): the agent never finished, so the run is not scored.
        scored, status = [], status + f", {host.capitalize()} failed (not scored)"
    judge_errors = [k for k, (ok, n, _) in results.items() if n.startswith("JUDGE ERROR")]
    if judge_errors:
        status += f", judge error on {', '.join(judge_errors)} (not scored)"
    row = {"arm": arm, "status": status, "seconds": round(secs), "usage": usage, **extra,
           "fired": sorted(skills_read(evs)), "commands": sum(1 for e in evs if (e.get("item") or {}).get("type") == "command_execution" and e.get("type") == "item.completed"),
           "score": round(sum(scored) / len(scored), 3) if scored else None,
           "graders": {k: {"pass": ok, "note": n, **({"evidence": ev} if ev else {})} for k, (ok, n, ev) in results.items()},
           "dir": str(tmp)}
    if not keep:
        shutil.rmtree(tmp, ignore_errors=True); row["dir"] = None
    return row


def rejudge(path, names=()):
    """Grade again, from the evidence saved in each run, every LLM grader that ended in a judge error (usage limit),
    and every run of the graders named (after a rubric fix)."""
    d = json.loads(Path(path).read_text())
    if "suite" in d:  # claude plugin eval --json: re-grade the named graders only
        skill = Path(path).parent.parent.name
        for c in d["cases"]:
            for runs in c["arms"].values():
                for r in runs:
                    for g in r["graders"]:
                        if g["name"] in names and "evidence" in g:
                            _, body = front(REPO / "evals" / skill / c["name"] / "graders" / f"{g['name']}.md")
                            ok, note = judge(body, g["evidence"], d["suite"]["judgeModel"])
                            g["passed"], g["explanation"] = bool(ok), f"rejudged: {note}"
                            print(f"{c['name']} {g['name']}: {note[:80]}", flush=True)
                    s = [g for g in r["graders"] if g.get("scored") and not g.get("withOnly")]
                    r["score"] = sum(g["weight"] * g["passed"] for g in s) / sum(g["weight"] for g in s)
                    r["passed"] = all(g["passed"] for g in s)
        Path(path).write_text(json.dumps(d, indent=1))
        return
    for case, arms in d["cases"].items():
        for arm, a in arms.items():
            for r in a["runs"]:
                for name, g in r["graders"].items():
                    if (g["note"].startswith("JUDGE ERROR") or name in names) and "evidence" in g:
                        _, body = front(REPO / "evals" / d["skill"] / case / "graders" / f"{name}.md")
                        g["pass"], g["note"] = judge(body, g["evidence"], d["judge"])
                        print(f"{case} {arm} {name}: {g['note'][:80]}", flush=True)
                scored = [g["pass"] for g in r["graders"].values() if g["pass"] is not None]
                r["score"] = round(sum(scored) / len(scored), 3) if scored and r["status"].startswith(("exit 0", "timeout")) else None
                errs = [k for k, g in r["graders"].items() if g["note"].startswith("JUDGE ERROR")]
                r["status"] = r["status"].split(",")[0] + (f", judge error on {', '.join(errs)} (not scored)" if errs else "") + \
                    ("" if r["status"].startswith(("exit 0", "timeout")) else ", Codex failed (not scored)")
            sc = [r["score"] for r in a["runs"] if r["score"] is not None]
            a["mean"] = round(sum(sc) / len(sc), 3) if sc else None
    Path(path).write_text(json.dumps(d, indent=1))


def main():
    if sys.argv[1:2] == ["--rejudge"]:
        return rejudge(sys.argv[2], sys.argv[3].split(",") if len(sys.argv) > 3 else ())
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skill", required=True)
    ap.add_argument("--case", default="*")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--arms", default="with,without")
    ap.add_argument("--model", default=None, help="Codex model (default: model in ~/.codex/config.toml)")
    ap.add_argument("--judge-model", default="sonnet")
    ap.add_argument("--out", default=None)
    ap.add_argument("--keep", action="store_true", help="keep each run's temp dir")
    ap.add_argument("--skill-dir", type=Path, default=None, help="install this copy of the skill in the with arm (mutation check)")
    ap.add_argument("--host", choices=["codex", "claude"], default="codex")
    a = ap.parse_args()
    if a.host == "claude" and a.skill_dir:
        sys.exit("--skill-dir works with --host codex only")
    cfg = Path.home() / ".codex" / "config.toml"
    model = a.model or (tomllib.loads(cfg.read_text()).get("model") if cfg.exists() and a.host == "codex" else None)
    version = subprocess.run([a.host, "--version"], capture_output=True, text=True).stdout.strip()
    cases = [d for d in sorted((REPO / "evals" / a.skill).iterdir())
             if (d / "case.yaml").exists() and fnmatch.fnmatch(d.name, a.case)]
    if not cases:
        sys.exit(f"no cases match evals/{a.skill}/{a.case}")
    report = {"skill": a.skill, "host": a.host, a.host: version, "model": model or "default", "judge": a.judge_model, "judge_votes": 3,
              **({"skill_dir": f"{a.skill_dir.parent.name}/{a.skill_dir.name}"} if a.skill_dir else {}),
              "date": datetime.date.today().isoformat(), "runs": a.runs, "cases": {}}
    for d in cases:
        report["cases"][d.name] = {}
        for arm in a.arms.split(","):
            rows = []
            for i in range(a.runs):
                r = run_one(d, a.skill, arm, model, a.judge_model, a.keep, a.skill_dir, a.host)
                rows.append(r)
                print(f"{d.name:24} {arm:8} run {i + 1}: score {r['score']} fired {r['fired']} {r['status']} {r['seconds']}s", flush=True)
            sc = [r["score"] for r in rows if r["score"] is not None]
            report["cases"][d.name][arm] = {"mean": round(sum(sc) / len(sc), 3) if sc else None, "runs": rows}
    out = Path(a.out or REPO / "evals" / "results" / a.skill / report["date"] / ("codex.json" if a.host == "codex" else "cli-claude.json"))
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1))
    print(f"\n{'case':24} {'with':>6} {'without':>8}")
    for name, arms in report["cases"].items():
        print(f"{name:24} {str(arms.get('with', {}).get('mean')):>6} {str(arms.get('without', {}).get('mean')):>8}")
    print(f"wrote {out}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        assert verdict_of("FAIL\nreasons... my FAIL was a mistake.\n\nPASS") is True
        assert verdict_of("Step 2 applies.\n**FAIL**") is False
        assert verdict_of("You've hit your 5-hour limit") is None
        with tempfile.TemporaryDirectory() as d:
            c, h = Path(d) / "case", Path(d) / "home"; c.mkdir()
            assert sandbox_args(c, h) == []
            (c / "codex.yaml").write_text("network: true\nwritable_home: [.cache]\n")
            assert sandbox_args(c, h) == ["-c", "sandbox_workspace_write.network_access=true", "--add-dir", str(h / ".cache")]
            assert (h / ".cache").is_dir()
        assert verdict_of("PASS if the rubric...\nno verdict here") is None
        print("ok")
    else:
        main()
