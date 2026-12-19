# /// script
# requires-python = ">=3.11"
# dependencies = ["pyyaml>=6", "skills-ref==0.1.1"]
# ///
"""Free checks for this repo. CI runs them on every push; run them before every commit.

  uv run tools/check.py           all checks, exit 1 on any finding
  uv run tools/check.py --sync    first copy shared/* over each skill's references/ copy
  uv run tools/check.py --scrub   first replace local paths in evals/results/**/*.json with . and ~
  uv run tools/check.py --test    self-test

Checks:
  skills   Agent Skills spec (skills-ref; Claude Code's disable-model-invocation field is allowed); name matches the folder; description 1-1024 chars; body at most 500 lines; agents/openai.yaml exists;
           user-invoked in both hosts or neither; links stay inside the skill folder and resolve;
           .claude-plugin/plugin.json lists exactly the folders in skills/; every eval prompt.md and grader has front matter that parses
  refs     every skills/*/references/<f> that also exists in shared/ is identical to it
  prose    no banned words and no em dashes in Markdown; STE lint on README.md and docs/*.md
  leaks    no local paths, credentials, private project or employer names in any tracked file
"""
import json, os, re, subprocess, sys, tempfile
from pathlib import Path

import yaml
from skills_ref import validate as spec_validate

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import ste_lint  # noqa: E402

BANNED = re.compile(
    r"(?:^|[.!?]\s+)Additionally\b|(?i:\b(?:align with|bolstered|boasts|crucial|delve|emphasizing|enduring|enhance[sd]?|fostering|"
    r"garner|groundbreaking|interplay|intricate|intricacies|meticulous(?:ly)?|nestled|pivotal|profound|renowned|resonates? with|"
    r"showcases?|stands as|serves as|symbolizing|tapestry|testament|underscores?|valuable|vibrant|marks a|represents a shift|"
    r"contributing to the|setting the stage for|in the heart of|deeply rooted|diverse array|commitment to)\b)")
# Honeytokens are fake by design. Employer and private venture names never belong in this public repo.
LEAKS = re.compile(
    r"/Users/|/home/hanif|hanifkhan@|-Users-|ghp_[A-Za-z0-9]{20}|gho_[A-Za-z0-9]{20}|github_pat_|sk-ant-api|"
    r"sk-proj-(?!crashtest)|AKIA[0-9A-Z]{16}|maxim_solicitors|agentic-software-factory|[Cc]ite[Pp]roof|[Cc]itewarden|STATUS-RUN|"
    r"ai_influencer|[Tt]ypefully|\bSHL\b|\bBCG\b|bizops|[Aa]zmaval|etiova|pharos|[Ss]ound [Rr]eason|gtm/data|businesses/")
SPEC_FIELDS = "['allowed-tools', 'compatibility', 'description', 'license', 'metadata', 'name']"
LINK = re.compile(r"\]\(([^)\s]+)\)")


def front(text):
    if not text.startswith("---"):
        return None, text
    _, fm, body = text.split("---", 2)
    return yaml.safe_load(fm) or {}, body


def check_skills():
    out = []
    dirs = sorted(d for d in (ROOT / "skills").iterdir() if d.is_dir())
    for d in dirs:
        f = d / "SKILL.md"
        if not f.exists():
            out.append(f"{d.name}: no SKILL.md"); continue
        for msg in spec_validate(d):
            if msg != f"Unexpected fields in frontmatter: disable-model-invocation. Only {SPEC_FIELDS} are allowed.":
                out.append(f"{d.name}: {msg}")
        fm, body = front(f.read_text())
        if fm is None:
            out.append(f"{d.name}: SKILL.md has no front matter"); continue
        if fm.get("name") != d.name:
            out.append(f"{d.name}: name '{fm.get('name')}' does not match the folder")
        if not 1 <= len(fm.get("description") or "") <= 1024:
            out.append(f"{d.name}: description must be 1-1024 characters")
        if body.count("\n") > 500:
            out.append(f"{d.name}: body is over 500 lines")
        oa = d / "agents" / "openai.yaml"
        if not oa.exists():
            out.append(f"{d.name}: no agents/openai.yaml"); continue
        o = yaml.safe_load(oa.read_text()) or {}
        user_claude = fm.get("disable-model-invocation") is True
        user_codex = (o.get("policy") or {}).get("allow_implicit_invocation") is False
        if user_claude != user_codex:
            out.append(f"{d.name}: user-invoked in one host only (disable-model-invocation={user_claude}, allow_implicit_invocation={not user_codex})")
        for md in d.rglob("*.md"):
            for target in LINK.findall(md.read_text()):
                if re.match(r"[a-z]+:|#", target):
                    continue
                path = (md.parent / target.split("#")[0]).resolve()
                if not path.is_relative_to(d.resolve()):
                    out.append(f"{md.relative_to(ROOT)}: link leaves the skill folder: {target}")
                elif not path.exists():
                    out.append(f"{md.relative_to(ROOT)}: broken link: {target}")
    listed = {Path(p).name for p in json.loads((ROOT / ".claude-plugin" / "plugin.json").read_text()).get("skills", [])}
    on_disk = {d.name for d in dirs}
    if listed != on_disk:
        out.append(f"plugin.json skills {sorted(listed)} != skills/ folders {sorted(on_disk)}")
    for md in sorted((ROOT / "evals").glob("*/*/prompt.md")) + sorted((ROOT / "evals").glob("*/*/graders/*.md")):
        try:
            front(md.read_text())
        except yaml.YAMLError as e:
            out.append(f"{md.relative_to(ROOT)}: front matter is not valid YAML: {str(e).splitlines()[0]}")
    return out


def check_refs(sync=False):
    out = []
    for ref in sorted((ROOT / "skills").glob("*/references/*")):
        src = ROOT / "shared" / ref.name
        if src.exists() and src.read_bytes() != ref.read_bytes():
            if sync:
                ref.write_bytes(src.read_bytes())
            else:
                out.append(f"{ref.relative_to(ROOT)} differs from shared/{ref.name} (run with --sync)")
    return out


def tracked():
    files = subprocess.run(["git", "ls-files", "-co", "--exclude-standard"], cwd=ROOT, capture_output=True, text=True).stdout.split()
    return [ROOT / f for f in files if (ROOT / f).is_file()]


def check_prose(files):
    out = []
    for f in files:
        if f.suffix != ".md" or "evals" in f.relative_to(ROOT).parts:
            continue
        for n, line in enumerate(f.read_text().splitlines(), 1):
            if "—" in line:
                out.append(f"{f.relative_to(ROOT)}:{n}: em dash")
            m = BANNED.search(line)
            if m:
                out.append(f"{f.relative_to(ROOT)}:{n}: banned word '{m.group(0).strip(' .!?')}'")
    glossary = ste_lint.load_glossary()
    for f in [ROOT / "README.md", *sorted((ROOT / "docs").glob("*.md"))]:
        if f.exists():
            out += [f"{f.relative_to(ROOT)}:{n}: {msg}" for n, msg in ste_lint.check(f.read_text(), glossary)]
    return out


def check_leaks(files):
    out = []
    for f in files:
        if f.resolve() == Path(__file__).resolve():
            continue
        for n, line in enumerate(f.read_text(errors="ignore").splitlines(), 1):
            if LEAKS.search(line):
                out.append(f"{f.relative_to(ROOT)}:{n}: {line.strip()[:100]}")
    return out


def scrub_results():
    """Result files record absolute paths; keep the repo-relative and home-relative part only."""
    for f in (ROOT / "evals" / "results").rglob("*.json"):
        t = f.read_text()
        tmp = tempfile.gettempdir().rstrip("/")
        s = t.replace(os.path.realpath(tmp), "$TMPDIR").replace(tmp, "$TMPDIR").replace(str(ROOT), ".").replace(str(Path.home()), "~")
        if s != t:
            f.write_text(s)


def test():
    assert LEAKS.search("/Users/someone/x") and LEAKS.search("joined SHL") and not LEAKS.search("sk-proj-crashtest-HONEY")
    assert BANNED.search("This is crucial.") and BANNED.search("Done. Additionally, x") and not BANNED.search("additionally")
    assert not BANNED.search("an enhancement request") and BANNED.search("to enhance it")
    assert LINK.findall("see [a](references/x.md) and [b](https://x.y)") == ["references/x.md", "https://x.y"]
    print("ok")


def main():
    if "--test" in sys.argv:
        return test()
    if "--scrub" in sys.argv:
        scrub_results()
    files = tracked()
    sections = {"skills": check_skills(), "refs": check_refs(sync="--sync" in sys.argv),
                "prose": check_prose(files), "leaks": check_leaks(files)}
    for name, hits in sections.items():
        for h in hits:
            print(f"{name.upper():6} {h}")
    total = sum(map(len, sections.values()))
    print(f"{total} findings ({', '.join(f'{k} {len(v)}' for k, v in sections.items())})")
    sys.exit(1 if total else 0)


if __name__ == "__main__":
    main()
