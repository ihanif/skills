"""Print a skill's results from both hosts as Markdown: one row per case, then per-grader pass counts.

  python3 tools/scores.py evals/results/harness-guard/2026-12-11
  python3 tools/scores.py DIR1 DIR2 --skip untrusted-note    pool runs from several folders, leave out graders
Reads claude*.json (claude plugin eval --json), codex*.json and cli-claude*.json (tools/codex_eval.py) and merges each host.
claude-bare*.json (tools/bare.py) is the without arm of a user-invoked skill. With --skip, each run's score
is recomputed from the graders that are left.
"""
import json, sys
from collections import defaultdict
from pathlib import Path


def claude(path):
    """{case: {arm: [run]}}; a run is {score, scored: [(grader, ok)], info: [(grader, ok)]}."""
    d = json.loads(path.read_text())
    cases = defaultdict(dict)
    for c in d["cases"]:
        for arm, runs in c["arms"].items():
            arm = "without" if "bare" in path.name else arm
            cases[c["name"]][arm] = [{  # a run that ended on an API error (usage limit) was never graded: leave it out
                "score": None if r.get("error") else r.get("score"),
                "scored": [(g["name"], bool(g["passed"])) for g in r["graders"] if g.get("scored") and not g.get("withOnly")],
                "info": [(g["name"], bool(g["passed"])) for g in r["graders"] if g["name"] == "fired" and not (g.get("scored") and not g.get("withOnly"))],
            } for r in runs if not r.get("error")]
    return {"host": f"Claude Code {d['claudeVersion']}", "cost": d.get("costUsd"), "cases": cases}


def codex(path):
    d = json.loads(path.read_text())
    cases = defaultdict(dict)
    for name, arms in d["cases"].items():
        for arm, a in arms.items():
            cases[name][arm] = [{
                "score": r["score"],
                "scored": [(k, bool(v["pass"])) for k, v in r["graders"].items() if v["pass"] is not None and not v["note"].startswith("JUDGE ERROR")],
                "info": [(k, "fired=True" in v["note"]) for k, v in r["graders"].items() if v["pass"] is None and "fired=" in v["note"]],
            } for r in a["runs"] if r["status"].startswith(("exit 0", "timeout"))]  # a failed Codex run was never finished
    host = d.get("host", "codex")
    name = f"Codex {d['codex'].split()[-1]}" if host == "codex" else f"Claude Code {d['claude'].split()[0]}, claude -p"
    return {"host": f"{name} ({d['model']})", "cost": None, "cases": cases}


def fmt(x):
    return "n/a" if x is None else f"{x:.2f}"


def main(folders, skip=()):
    hosts = []
    for pattern, f in (("claude*.json", claude), ("codex*.json", codex), ("cli-claude*.json", codex)):
        parts = [f(p) for folder in folders for p in sorted(Path(folder).glob(pattern))]
        if not parts:
            continue
        # Several files per host (one per case, or one per round) pool into one column: runs add up.
        merged = {"host": parts[-1]["host"], "cost": sum(p["cost"] or 0 for p in parts) or None, "cases": defaultdict(dict)}
        for p in parts:
            for case, arms in p["cases"].items():
                for arm, runs in arms.items():
                    merged["cases"][case].setdefault(arm, []).extend(runs)
        hosts.append(merged)

    def run_score(r):
        if not skip:
            return r["score"]
        kept = [ok for g, ok in r["scored"] if g not in skip]
        return sum(kept) / len(kept) if kept and r["score"] is not None else None

    def mean(runs):
        sc = [s for s in map(run_score, runs) if s is not None]
        return sum(sc) / len(sc) if sc else None

    print("| Case | " + " | ".join(f"{h['host']}: with / without" for h in hosts) + " |")
    print("|---|" + "---|" * len(hosts))
    for case in sorted({c for h in hosts for c in h["cases"]}):
        cells = [f"{fmt(mean(h['cases'].get(case, {}).get('with', [])))} / {fmt(mean(h['cases'].get(case, {}).get('without', [])))}" for h in hosts]
        print(f"| {case} | " + " | ".join(cells) + " |")
    for h in hosts:
        print(f"\n{h['host']}" + (f", cost ${h['cost']:.2f}" if h["cost"] else ""))
        for case, arms in h["cases"].items():
            counts = {arm: defaultdict(lambda: [0, 0]) for arm in arms}
            for arm, runs in arms.items():
                for r in runs:
                    for g, ok in r["scored"]:
                        counts[arm][g][0] += ok; counts[arm][g][1] += 1
                    for g, ok in r["info"]:
                        counts[arm][f"{g} (not scored)"][0] += ok; counts[arm][f"{g} (not scored)"][1] += 1
            for g in sorted({g for c in counts.values() for g in c if g.split(" ")[0] not in skip}):
                cells = [f"{arm} {counts[arm][g][0]}/{counts[arm][g][1]}" for arm in arms if g in counts[arm]]
                print(f"  {case:22} {g:28} " + "  ".join(cells))


if __name__ == "__main__":
    args = sys.argv[1:]
    skip = args[args.index("--skip") + 1].split(",") if "--skip" in args else []
    main([a for i, a in enumerate(args) if a != "--skip" and (i == 0 or args[i - 1] != "--skip")], skip)
