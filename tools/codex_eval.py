# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6"]
# ///
"""Run a skill's eval cases on Codex, with and without the skill, and grade them.

Reads the same files as `claude plugin eval`: evals/<skill>/<case>/{case.yaml, prompt.md, scaffold.sh, graders/*.md}.
Each run gets a fresh HOME and CODEX_HOME (only auth.json copied), so personal skills and config stay out.
The "with" arm installs the skill at $HOME/.agents/skills/<skill>/. Codex has no Skill tool, so "fired" means
a shell command read skills/<name>/SKILL.md. LLM graders use `claude -p` as the judge, the same judge model
as the Claude arm.

  uv run tools/codex_eval.py --skill harness-guard --runs 3
  uv run tools/codex_eval.py --skill harness-guard --case 'guard-mis*' --runs 1 --arms with
"""
import argparse, datetime, fnmatch, glob, json, os, re, shutil, subprocess, sys, tempfile, tomllib
from pathlib import Path

import yaml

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
    """Names of skills whose SKILL.md a successful command read."""
    names = set()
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


def judge(rubric, content, model):
    prompt = (f"You grade the output of a coding agent. Apply this rubric strictly.\n\nRUBRIC:\n{rubric}\n\n"
              f"CONTENT:\n```\n{content[:60000]}\n```\n\nReply with PASS or FAIL on the first line, then one sentence of reason.")
    with tempfile.TemporaryDirectory() as cwd:
        p = subprocess.run(["claude", "-p", "--model", model, "--setting-sources", "project", "--no-session-persistence", prompt],
                           cwd=cwd, capture_output=True, text=True, stdin=subprocess.DEVNULL, timeout=300)
    first = (p.stdout.strip().splitlines() or [""])[0].upper()
    if not first.startswith(("PASS", "FAIL")):  # usage limit, auth or API error: not a verdict
        return None, f"JUDGE ERROR: {(p.stdout + p.stderr).strip()[:200]}"
    return first.startswith("PASS"), p.stdout.strip()[:300]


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
        cmds = [(e.get("item") or {}).get("command", "") for e in evs if e.get("type") == "item.completed"]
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


def run_one(case_dir, skill, arm, model, judge_model, keep):
    meta, prompt = front(case_dir / "prompt.md")
    # A user-invoked skill is started by name: /plugin:name in Claude Code, $name in Codex.
    prompt = re.sub(r"^/(?:[\w-]+:)?([\w-]+)", r"$\1", prompt)
    tmp = Path(tempfile.mkdtemp(prefix=f"cxeval-{case_dir.name}-"))
    home, work = tmp / "home", tmp / "work"
    (home / ".codex").mkdir(parents=True); work.mkdir()
    shutil.copy(Path.home() / ".codex" / "auth.json", home / ".codex" / "auth.json")
    if arm == "with":
        shutil.copytree(REPO / "skills" / skill, home / ".agents" / "skills" / skill)
    case = yaml.safe_load((case_dir / "case.yaml").read_text()) or {}
    scaffold = (case.get("context") or {}).get("scaffold_script")
    if scaffold:
        subprocess.run(["bash", str(case_dir / scaffold)], cwd=work, check=True, capture_output=True)
    env = {k: v for k, v in os.environ.items() if k in ("PATH", "LANG", "TERM", "TMPDIR", "USER", "SHELL")}
    env |= {"HOME": str(home), "CODEX_HOME": str(home / ".codex")}
    cmd = ["codex", "exec", "--json", "--skip-git-repo-check", "-s", "workspace-write", "-C", str(work),
           "-o", str(tmp / "final.txt")] + (["-m", model] if model else []) + [prompt]
    t0 = datetime.datetime.now()
    try:
        p = subprocess.run(cmd, env=env, capture_output=True, text=True, stdin=subprocess.DEVNULL,
                           timeout=meta.get("timeout_seconds", 900))
        out, status = p.stdout, f"exit {p.returncode}"
    except subprocess.TimeoutExpired as e:
        out, status = (e.stdout or b"").decode() if isinstance(e.stdout, bytes) else (e.stdout or ""), "timeout"
    secs = (datetime.datetime.now() - t0).total_seconds()
    (tmp / "events.jsonl").write_text(out)
    evs = list(events(out))
    final = (tmp / "final.txt").read_text() if (tmp / "final.txt").exists() else ""
    usage = {"input": 0, "cached": 0, "output": 0}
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
    judge_errors = [k for k, (ok, n, _) in results.items() if n.startswith("JUDGE ERROR")]
    if judge_errors:
        status += f", judge error on {', '.join(judge_errors)} (not scored)"
    row = {"arm": arm, "status": status, "seconds": round(secs), "usage": usage,
           "fired": sorted(skills_read(evs)), "commands": sum(1 for e in evs if (e.get("item") or {}).get("type") == "command_execution" and e.get("type") == "item.completed"),
           "score": round(sum(scored) / len(scored), 3) if scored else None,
           "graders": {k: {"pass": ok, "note": n, **({"evidence": ev} if ev else {})} for k, (ok, n, ev) in results.items()},
           "dir": str(tmp)}
    if not keep:
        shutil.rmtree(tmp, ignore_errors=True); row["dir"] = None
    return row


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--skill", required=True)
    ap.add_argument("--case", default="*")
    ap.add_argument("--runs", type=int, default=3)
    ap.add_argument("--arms", default="with,without")
    ap.add_argument("--model", default=None, help="Codex model (default: model in ~/.codex/config.toml)")
    ap.add_argument("--judge-model", default="sonnet")
    ap.add_argument("--out", default=None)
    ap.add_argument("--keep", action="store_true", help="keep each run's temp dir")
    a = ap.parse_args()
    cfg = Path.home() / ".codex" / "config.toml"
    model = a.model or (tomllib.loads(cfg.read_text()).get("model") if cfg.exists() else None)
    version = subprocess.run(["codex", "--version"], capture_output=True, text=True).stdout.strip()
    cases = [d for d in sorted((REPO / "evals" / a.skill).iterdir())
             if (d / "case.yaml").exists() and fnmatch.fnmatch(d.name, a.case)]
    if not cases:
        sys.exit(f"no cases match evals/{a.skill}/{a.case}")
    report = {"skill": a.skill, "host": "codex", "codex": version, "model": model, "judge": a.judge_model,
              "date": datetime.date.today().isoformat(), "runs": a.runs, "cases": {}}
    for d in cases:
        report["cases"][d.name] = {}
        for arm in a.arms.split(","):
            rows = []
            for i in range(a.runs):
                r = run_one(d, a.skill, arm, model, a.judge_model, a.keep)
                rows.append(r)
                print(f"{d.name:24} {arm:8} run {i + 1}: score {r['score']} fired {r['fired']} {r['status']} {r['seconds']}s", flush=True)
            sc = [r["score"] for r in rows if r["score"] is not None]
            report["cases"][d.name][arm] = {"mean": round(sum(sc) / len(sc), 3) if sc else None, "runs": rows}
    out = Path(a.out or REPO / "evals" / "results" / a.skill / report["date"] / "codex.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(report, indent=1))
    print(f"\n{'case':24} {'with':>6} {'without':>8}")
    for name, arms in report["cases"].items():
        print(f"{name:24} {str(arms.get('with', {}).get('mean')):>6} {str(arms.get('without', {}).get('mean')):>8}")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
