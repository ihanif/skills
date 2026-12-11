"""Print a skill's results from both hosts as Markdown: one row per case, then per-grader pass counts.

  python3 tools/scores.py evals/results/harness-guard/2026-12-11
  python3 tools/scores.py DIR1 DIR2 --skip untrusted-note    pool runs from several folders, leave out graders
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
            arms[arm] = {"scores": sc, "graders": g}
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
            arms[arm] = {"scores": [r["score"] for r in a["runs"] if r["score"] is not None], "graders": g}
        out["cases"][name] = arms
    return out


def fmt(x):
    return "n/a" if x is None else f"{x:.2f}"


def main(folders, skip=()):
    hosts = []
    for pattern, f in (("claude*.json", claude), ("codex*.json", codex)):
        parts = [f(p) for folder in folders for p in sorted(Path(folder).glob(pattern))]
        if not parts:
            continue
        # Several files per host (one per case, or one per round) pool into one column: runs and grader counts add up.
        merged = {"host": parts[-1]["host"], "cost": sum(p["cost"] or 0 for p in parts) or None, "cases": {}}
        for p in parts:
            for case, arms in p["cases"].items():
                for arm, a in arms.items():
                    m = merged["cases"].setdefault(case, {}).setdefault(arm, {"scores": [], "graders": defaultdict(lambda: [0, 0])})
                    m["scores"] += a["scores"]
                    for g, (ok, n) in a["graders"].items():
                        if g.split(" ")[0] not in skip:
                            m["graders"][g][0] += ok; m["graders"][g][1] += n
        for arms in merged["cases"].values():
            for a in arms.values():
                a["mean"] = sum(a["scores"]) / len(a["scores"]) if a["scores"] else None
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
    args = sys.argv[1:]
    skip = args[args.index("--skip") + 1].split(",") if "--skip" in args else []
    main([a for i, a in enumerate(args) if a != "--skip" and (i == 0 or args[i - 1] != "--skip")], skip)
