#!/usr/bin/env python3
"""Plain-language lint for docs, posts and pages: the ASD-STE100 writing rules, without its dictionary.

Usage: python3 tools/ste_lint.py FILE [FILE ...]   (.md, .txt, .docx, .html)
       python3 tools/ste_lint.py --test
Exit code 1 if anything is flagged. ASD-STE100 rules: instructions max 20 words, active voice, simple tenses, one idea per sentence
(no semicolons), paragraphs max 6 sentences, no phrasal verbs. Passive and phrasal-verb hits are
heuristics: read each one and keep it only if the rewrite is worse.
"""
import re
import sys
import zipfile
from pathlib import Path

MAX_WORDS = 25          # descriptive sentences
MAX_STEP_WORDS = 20     # instructions
MAX_PARA = 6
MAX_NUMBERS = 2
GLOSSARY = Path(__file__).with_name("glossary.md")

# Banned words from CLAUDE.md. ponytail: "key" and "highlight" left out (too many
# legitimate uses: dictionary key, API key). Add them if you want the strict list.
BANNED = ["align with", "bolstered", "boasts", "crucial", "delve", "emphasizing", "enduring",
          "enhance", "fostering", "garner", "groundbreaking", "interplay", "intricate",
          "intricacies", "landscape", "meticulous", "meticulously", "nestled", "pivotal",
          "profound", "renowned", "resonate with", "rich", "showcase", "stands as",
          "serves as", "symbolizing", "tapestry", "testament", "underscore", "valuable",
          "vibrant", "marks a", "represents a shift", "contributing to the",
          "setting the stage for", "in the heart of", "deeply rooted", "diverse array",
          "commitment to"]
BANNED_RE = re.compile(r"\b(" + "|".join(map(re.escape, BANNED)) + r")\b", re.I)
OPENER_RE = re.compile(r"^\W*additionally\b", re.I)
# Version strings (2.1.327) and dates (2026-11-21) are names, not quantities, so they do not count.
NUMBER_RE = re.compile(r"(?<![A-Za-z\d.-])(?!\d+\.\d+\.\d)(?!\d{4}-\d\d-\d\d)\d[\d,.]*(?:[/:]\d[\d,.]*)?%?")
IRREGULAR = "built|written|run|made|shown|sent|kept|found|done|given|taken|seen|known|set|put|read|left|cut|hidden|chosen|driven|spent|told|held|broken|caught"
PASSIVE_RE = re.compile(rf"\b(?:is|are|was|were|be|been|being|gets|got)\s+(?:\w+ly\s+)?(\w+ed|{IRREGULAR})\b", re.I)
PROGRESSIVE_RE = re.compile(r"\b(?:is|are|was|were|be|been)\s+\w+ing\b", re.I)
PHRASAL = ["set up", "find out", "carry out", "turn off", "turn on", "point at", "look at", "give up", "shut down",
           "fill in", "go out", "log in", "sign up", "pick up", "run out", "come back", "take out", "put in",
           "figure out", "end up", "check out", "show up", "make up", "get through", "went out", "goes out"]
PHRASAL_RE = re.compile(r"\b(" + "|".join(map(re.escape, PHRASAL)) + r")\b", re.I)
IMPERATIVE_RE = re.compile(r"^(?:Run|Add|Set|Open|Point|Copy|Use|Make|Put|Check|Click|Read|Install|Clone|Pin|Tag|Give|"
                           r"Write|Keep|Send|Do|Stop|Start|Remove|Replace|Tell|Ask|Post|Reply|Record|Change|Move)\b")
DEFINE_CUE = re.compile(r"\b(means|is a|is an|is the|are the|called|known as)\b|[(:]", re.I)


def read_text(path):
    if path.suffix == ".html":  # visible text only, one line per block element
        t = re.sub(r"(?is)<(script|style|pre|code|head)\b.*?</\1>", " ", path.read_text(encoding="utf8"))
        t = re.sub(r"(?i)</?(p|li|h\d|tr|div|footer)\b[^>]*>", "\n", t)
        import html as _h
        return _h.unescape(re.sub(r"<[^>]+>", "", t))
    if path.suffix == ".docx":  # docx is a zip; one paragraph per <w:p>
        xml = zipfile.ZipFile(path).read("word/document.xml").decode("utf8")
        paras = re.findall(r"<w:p[ >].*?</w:p>", xml, re.S)
        return "\n".join("".join(re.findall(r"<w:t[^>]*>([^<]*)</w:t>", p)) for p in paras)
    return path.read_text(encoding="utf8")


def prose_lines(text):
    """Yield (line_no, line) of prose: skips code fences, tables, headings, URLs, timestamps."""
    fenced = False
    for n, line in enumerate(text.splitlines(), 1):
        if line.strip().startswith("```"):
            fenced = not fenced
            continue
        if fenced or line.lstrip().startswith(("|", "#")) or not line.strip():
            continue
        line = re.sub(r"`[^`]*`|https?://\S+|\[\d+:\d\d\]|^\s*\d+:\d\d\b|\[image:[^\]]*\]", " ", line)
        line = re.sub(r"^\s*(?:[-*>]|\d+\.)\s+|\*\*|\*", "", line)  # list markers, bold, italics
        yield n, line


def sentences(line):
    return [s.strip() for s in re.split(r"(?<=[.!?])\s+", line) if s.strip()]


def load_glossary():
    if not GLOSSARY.exists():
        return []
    terms = [t.strip("- ").strip() for t in GLOSSARY.read_text(encoding="utf8").splitlines()]
    return [t for t in terms if t and not t.startswith("#")]


def paragraphs(text):
    """Yield (first_line_no, sentence_count) for runs of prose lines that are not list items."""
    start, count, last = None, 0, -1
    for n, line in prose_lines(text):
        raw = text.splitlines()[n - 1].lstrip()
        if n != last + 1 or raw.startswith(("-", "*", ">")) or re.match(r"\d+\.", raw):
            if start is not None:
                yield start, count
            start, count = n, 0
        count += len(sentences(line))
        last = n
    if start is not None:
        yield start, count


def check(text, glossary=()):
    """Return a list of (line_no, message)."""
    out, seen = [], set()
    for n, c in paragraphs(text):
        if c > MAX_PARA:
            out.append((n, f"paragraph of {c} sentences (max {MAX_PARA})"))
    for n, line in prose_lines(text):
        for s in sentences(line):
            words = len(s.split())
            limit = MAX_STEP_WORDS if IMPERATIVE_RE.match(s) else MAX_WORDS
            if words > limit:
                kind = "instruction" if limit == MAX_STEP_WORDS else "sentence"
                out.append((n, f"{kind} of {words} words (max {limit}): {s[:60]}..."))
            if ";" in s:
                out.append((n, f"semicolon: write two sentences: {s[:60]}..."))
            for m in PASSIVE_RE.finditer(s):
                out.append((n, f"passive? '{m.group(0)}'"))
            for m in PROGRESSIVE_RE.finditer(s):
                out.append((n, f"progressive tense? '{m.group(0)}'"))
            for m in PHRASAL_RE.finditer(s):
                out.append((n, f"phrasal verb '{m.group(0)}'"))
            nums = NUMBER_RE.findall(s)
            if len(nums) > MAX_NUMBERS:
                out.append((n, f"{len(nums)} numbers in one sentence: {s[:60]}..."))
            for m in BANNED_RE.finditer(s):
                out.append((n, f"banned word '{m.group(0)}'"))
            if OPENER_RE.match(s):
                out.append((n, "sentence opens with 'Additionally'"))
            for t in glossary:
                if t.lower() not in seen and re.search(rf"\b{re.escape(t)}s?\b", s, re.I):
                    seen.add(t.lower())
                    if not DEFINE_CUE.search(s):
                        out.append((n, f"'{t}' used before it is defined"))
    return out


def test():
    ok = "The agent ran its own tests. All 20 runs passed."
    assert check(ok) == []
    assert check("word " * 26 + "end.")[0][1].startswith("sentence of 27 words")
    assert check("Run " + "word " * 20 + "end.")[0][1].startswith("instruction of 22 words")
    assert "semicolon" in check("It ran; it stopped.")[0][1]
    assert "passive" in check("The file was deleted.")[0][1]
    assert "progressive" in check("The agent is running.")[0][1]
    assert "phrasal" in check("We set up the test.")[0][1]
    assert "paragraph of 7" in check(" ".join(["It ran."] * 7))[0][1]
    assert check("S16 ep0 in 60 seconds.") == []
    assert check("Codex 0.162.1, pi 1.5.0 and Goose 1.60.2 ran.") == []
    assert check("Last run: 2026-11-21.") == []
    assert "numbers" in check("It got 13 of 20, then 7 of 9.")[0][1]
    assert "banned" in check("This is crucial.")[0][1]
    assert check("Additionally, it ran.")[0][1].startswith("sentence opens")
    g = ["holdout"]
    assert "before it is defined" in check("We ran the holdout suite.", g)[0][1]
    assert check("A holdout is a test the agent never sees. We ran the holdout.", g) == []
    assert check("```\n" + "word " * 40 + "\n```\n| a | " + "b " * 40 + "|") == []
    print("ok")


if __name__ == "__main__":
    args = sys.argv[1:]
    if args == ["--test"]:
        test()
        sys.exit(0)
    if not args:
        sys.exit(__doc__)
    glossary, bad = load_glossary(), 0
    for a in args:
        for n, msg in check(read_text(Path(a)), glossary):
            print(f"{a}:{n}: {msg}")
            bad += 1
    print(f"{bad} finding(s)")
    sys.exit(1 if bad else 0)
