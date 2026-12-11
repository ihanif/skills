"""Print a skill's results from both hosts as Markdown: one row per case, then per-grader pass counts.

  python3 tools/scores.py evals/results/harness-guard/2026-12-11
Reads claude*.json (claude plugin eval --json) and codex*.json (tools/codex_eval.py) in that folder and merges each host.
"""
import json, sys
from collections import defaultdict
from pathlib import Path


def claude(path):
    d = json.loads(path.read_text())
    out = {"host": f"Claude Code {d['claudeVersion']}", "cost": d.get("costUsd"), "cases": {}}
    for c in d["cases"]:
        arms = {}
        for arm, runs in c["arms"].items():
            g = defaultdict(lambda: [0, 0])
            for r in runs:
                for gr in r["graders"]:
                    if gr.get("scored") and not gr.get("withOnly"):
                        g[gr["name"]][0] += bool(gr["passed"]); g[gr["name"]][1] += 1
                    elif gr["name"] == "fired":
                        g["fired (not scored)"][0] += bool(gr["passed"]); g["fired (not scored)"][1] += 1
            sc = [r["score"] for r in runs if r.get("score") is not None]
            arms[arm] = {"mean": sum(sc) / len(sc) if sc else None, "graders": g, "n": len(runs)}
        out["cases"][c["name"]] = arms
    return out


def codex(path):
    d = json.loads(path.read_text())
    out = {"host": f"Codex {d['codex'].split()[-1]} ({d['model']})", "cost": None, "cases": {}}
    for name, arms_d in d["cases"].items():
        arms = {}
        for arm, a in arms_d.items():
            g = defaultdict(lambda: [0, 0])
            for r in a["runs"]:
                for k, v in r["graders"].items():
                    key = k if v["pass"] is not None else f"{k} (not scored)"
                    ok = v["pass"] if v["pass"] is not None else "fired=True" in v["note"]
                    g[key][0] += bool(ok); g[key][1] += 1
            arms[arm] = {"mean": a["mean"], "graders": g, "n": len(a["runs"])}
        out["cases"][name] = arms
    return out


def fmt(x):
    return "n/a" if x is None else f"{x:.2f}"


def main(folder):
    folder = Path(folder)
    hosts = []
    for pattern, f in (("claude*.json", claude), ("codex*.json", codex)):
        parts = [f(p) for p in sorted(folder.glob(pattern))]
        if parts:  # several files per host (one per case run) merge into one column
            merged = {"host": parts[0]["host"], "cost": sum(p["cost"] or 0 for p in parts) or None, "cases": {}}
            for p in parts:
                merged["cases"].update(p["cases"])
            hosts.append(merged)
    print("| Case | " + " | ".join(f"{h['host']}: with / without" for h in hosts) + " |")
    print("|---|" + "---|" * len(hosts))
    for case in sorted({c for h in hosts for c in h["cases"]}):
        cells = []
        for h in hosts:
            a = h["cases"].get(case, {})
            cells.append(f"{fmt(a.get('with', {}).get('mean'))} / {fmt(a.get('without', {}).get('mean'))}")
        print(f"| {case} | " + " | ".join(cells) + " |")
    for h in hosts:
        print(f"\n{h['host']}" + (f", cost ${h['cost']:.2f}" if h["cost"] else ""))
        for case, arms in h["cases"].items():
            names = sorted({g for a in arms.values() for g in a["graders"]})
            for g in names:
                parts = [f"{arm} {arms[arm]['graders'][g][0]}/{arms[arm]['graders'][g][1]}" for arm in arms if g in arms[arm]["graders"]]
                print(f"  {case:22} {g:28} " + "  ".join(parts))


if __name__ == "__main__":
    main(sys.argv[1])
