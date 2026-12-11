"""Build the no-skill arm of a user-invoked skill's cases for Claude Code.

`claude plugin eval --ablation with-without` sends one prompt to both arms. For a user-invoked skill that
prompt starts with "/harnesskit:<skill>", so the without arm would get a command that does not exist as text.
This copies evals/<skill>/ to evals-bare/<skill>/ with that prefix removed and the Skill graders left out:

  python3 tools/bare.py harness-interview
  claude plugin eval . --eval-dir evals-bare --ablation none --disallow-tools Skill --scaffold --trust-plugin \
      --judge-model sonnet --json evals/results/harness-interview/<date>/claude-bare.json
tools/scores.py reads claude-bare*.json as the without arm. Codex needs none of this: tools/codex_eval.py
strips the prefix in its without arm.
"""
import re, shutil, sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PREFIX = re.compile(r"^(\s*)/(?:[\w-]+:)?[\w-]+[ \t]*")


def strip(text):
    """Remove the leading /plugin:skill from a prompt.md body, keep the front matter."""
    _, fm, body = text.split("---", 2)
    return f"---{fm}---{PREFIX.sub(r'\1', body, count=1)}"


def main(skill):
    out = REPO / "evals-bare"
    shutil.rmtree(out, ignore_errors=True)
    shutil.copytree(REPO / "evals" / skill, out / skill)
    (out / "_fixture").symlink_to(REPO / "evals" / "_fixture")
    for p in (out / skill).glob("*/prompt.md"):
        p.write_text(strip(p.read_text()))
    for g in (out / skill).glob("*/graders/*.md"):
        if re.search(r"^tool:\s*Skill\s*$", g.read_text(), re.M):
            g.unlink()
    print(f"wrote {out / skill}")


if __name__ == "__main__":
    if sys.argv[1:] == ["--test"]:
        t = "---\na: 1\n---\n\n/harnesskit:harness-interview I want X.\n\nThen stop.\n"
        assert strip(t) == "---\na: 1\n---\n\nI want X.\n\nThen stop.\n", strip(t)
        assert strip("---\na: 1\n---\nAdd a tool.\n") == "---\na: 1\n---\nAdd a tool.\n"
        print("ok")
    else:
        main(sys.argv[1])
