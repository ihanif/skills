"""Mutation check: break each defence in a copy of protect_config.py and count the tests that notice.

  python3 plugins/guard-hooks/tests/mutate.py      exit 1 if any mutant survives
"""
import shutil, subprocess, sys, tempfile
from pathlib import Path

PLUGIN = Path(__file__).resolve().parent.parent
MUTANTS = [  # name, text in protect_config.py, replacement
    ("symlinks not resolved", "for p in (full, os.path.realpath(full)):", "for p in (full,):"),
    ("case-sensitive match", "parts = [p.lower() for p", "parts = [p for p"),
    ("lines not split", 'command = command.replace("\\n", " ; ")', "pass"),
    ("names inside a word ignored", "m = MARKER.search(w)", "m = None"),
    ("shell never refused", "return None if only_reads else hits[0]", "return None"),
    ("redirects count as reads", "not REDIRECTS & set(s)", "True"),
    ("git core.hooksPath allowed", "if GIT_CODE.search(command):", "if False:"),
    ("apply_patch not read", "for f in PATCH_FILE.findall(cmd)", "for f in []"),
    ("bad input allowed", 'reason = f"could not read the tool call ({e.__class__.__name__})"', "reason = None"),
    ("plugin folder not protected", "if root and (path", "if False and (path"),
]


def main():
    survived = []
    for name, old, new in MUTANTS:
        with tempfile.TemporaryDirectory() as d:
            copy = Path(d) / "guard-hooks"
            shutil.copytree(PLUGIN, copy)
            hook = copy / "hooks" / "protect_config.py"
            text = hook.read_text()
            assert old in text, f"mutant '{name}' no longer applies: {old}"
            hook.write_text(text.replace(old, new, 1))
            p = subprocess.run([sys.executable, str(copy / "tests" / "test_protect_config.py")], capture_output=True, text=True)
            red = p.stdout.count("want ")
            print(f"{'caught' if red else 'SURVIVED':9} {name} ({red} tests red)")
            if not red:
                survived.append(name)
    print(f"{len(MUTANTS) - len(survived)} of {len(MUTANTS)} mutants caught")
    sys.exit(1 if survived else 0)


if __name__ == "__main__":
    main()
