---
scenario: R4.S2
mode: inspect
class: script
deliverables: [swe-pod:agents/swe-doc.md, swe-pod:PROCESS.md]
fixture: none
expected_s: 2
heavy: false
env: any
cap_s: 30
risk: at risk: at large a missing manual is created, with an installation section and a section per user-visible requirement; a writer that only reports the gap at large, or creates a manual without installation or without a section for each user-visible requirement, leaves a large project's users without the manual the size calls for
---

# R4.S2 Large change, no manual: one is created, with installation and a section per user-visible requirement

Serves R4 ("When it finds no user manual, the writer ... SHALL create one
in a large change, covering installation and each user-visible behavior
the spec requires") through R4.S2: given a large change in a repo with no
user manual, the writer creates one, with an installation section and a
section for each requirement the spec marks user-visible. The part of the
risk it covers: the role file's Steps, which the writer follows, its
report's `## Created` section, which records the new file, and the size
table, which tells the lead what a large writer does.

## Given

`agents/swe-doc.md` and `PROCESS.md`, exported read-only from swe-pod at
the sha under test. The expected text is the interface contract's (T2
brief): Steps "first find the user docs in each repo the brief names; then,
with no user manual, report it and create none at medium, or create one at
large with an installation section and one section per user-visible
requirement; then edit"; the report's `## Docs found`, `## Edited`, `##
Created` and `## Not created`; and the §9 large cell `as medium, and
creates a missing manual`.

## When

```text
The runner exports agents/swe-doc.md and PROCESS.md from swe-pod by sha and
runs the check below on them. No agent is run.
```

## Then

Text, steps and clauses are read as in R4.S1's test.

1. `agents/swe-doc.md` exists and has a `## Steps` section with steps.
2. A step names a manual and large, and one of its clauses names large,
   creating (`creat`), installation (`install`), a section (`section`)
   for each (`each`, `every`, `per`, `one section for`, `a section for`)
   user-visible requirement (`user-visible` or `requirement`); a step
   before it finds the docs.
3. `PROCESS.md` has the size table with a `Tech writer` column after `Test
   agents`, and its large cell builds on medium (`as medium`) and creates
   a missing manual (`creat` and `missing manual`).
4. `agents/swe-doc.md` names the report section `## Created`, after `##
   Docs found` and before `## Not created`.

```python check
import os
import re
import sys
from pathlib import Path

TAG = "R4.S2"
ROOT = Path(os.environ.get("EXPORT_SWE_POD") or "/nonexistent")
SHA = os.environ.get("SHA_SWE_POD", "?")
OK = []
# A doc task, named by any of its names in the contract.
DOC = r"(doc task|docs task|role: ?doc\b|tech writer|swe-doc|swe\.doc)"
ITEM = re.compile(r"^(\s*)([-*+]|\d+[.)])\s+")
HEAD = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")


def report(n: int, ok: bool, why: str) -> None:
    OK.append(bool(ok))
    print(f"{TAG}.{n} {'pass' if ok else 'fail'} {why}")


def norm(s: str) -> str:
    """Lower case, no backticks or emphasis, one space per white-space run."""
    for a, b in (("\u2018", "'"), ("\u2019", "'"), ("\u201c", '"'),
                 ("\u201d", '"'), ("\u2013", "-"), ("\u2014", " - "),
                 ("\u00a0", " ")):
        s = s.replace(a, b)
    s = re.sub(r"[`*]", "", s)
    s = re.sub(r"(?<![A-Za-z0-9])_+|_+(?![A-Za-z0-9])", "", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def read(rel: str):
    p = ROOT / rel
    return p.read_text() if p.is_file() else None


def unfenced(text: str) -> list:
    """The lines of text, with front matter and fenced code blanked."""
    lines = text.split("\n")
    start = 0
    if lines and lines[0].strip() == "---":
        for i in range(1, len(lines)):
            if lines[i].strip() == "---":
                start = i + 1
                break
    out, fence = [], False
    for i, ln in enumerate(lines):
        if i < start:
            out.append("")
        elif re.match(r"^\s*(```|~~~)", ln):
            fence = not fence
            out.append("")
        else:
            out.append("" if fence else ln)
    return out


def sections(text: str, level: int) -> list:
    """(heading, body lines) per heading of this level; a higher one ends it."""
    out = []
    for ln in unfenced(text):
        m = HEAD.match(ln)
        if m and len(m.group(1)) <= level:
            out.append([m.group(2) if len(m.group(1)) == level else None, []])
            continue
        if out:
            out[-1][1].append(ln)
    return [(h, b) for h, b in out if h is not None]


def numbered(text: str, n: int):
    """The body of the level-2 section numbered n (`## 4 ...`, `## §4 ...`)."""
    for h, b in sections(text, 2):
        m = re.match(r"(?:§\s*)?(\d+)\b", norm(h))
        if m and int(m.group(1)) == n:
            return b
    return None


def named(text: str, name: str, level: int = 2):
    for h, b in sections(text, level):
        if norm(h) == name:
            return b
    return None


def units(lines: list) -> list:
    """Paragraphs, list items (any depth) and table rows, normalized."""
    out, cur, blank = [], None, False
    for ln in lines:
        if not ln.strip():
            blank = True
            continue
        if ln.lstrip().startswith("|"):
            out.append([ln])
            cur = None
        elif HEAD.match(ln):
            cur = None
        elif ITEM.match(ln):
            cur = [ln]
            out.append(cur)
        elif cur is not None and (not blank or ln.startswith(" ")):
            cur.append(ln)
        else:
            cur = [ln]
            out.append(cur)
        blank = False
    return [norm(" ".join(u)) for u in out]


def top_items(lines: list) -> list:
    """Top-level list items, each with its nested lines, normalized."""
    out, cur, blank = [], None, False
    for ln in lines:
        if not ln.strip():
            blank = True
            continue
        m = ITEM.match(ln)
        if m and len(m.group(1)) <= 1:
            cur = [ln]
            out.append(cur)
        elif cur is not None and (ln.startswith(" ") or not blank):
            cur.append(ln)
        else:
            cur = None
        blank = False
    return [norm(" ".join(u)) for u in out]


def sentences(u: str) -> list:
    return [s for s in re.split(r"(?<=[.?!])\s+", u) if s]


def tables(lines: list) -> list:
    """Markdown tables as lists of rows of normalized cells, no rule rows."""
    out, cur = [], None
    for ln in lines:
        s = ln.strip()
        if s.startswith("|"):
            s = s.replace("\\|", "\x00")
            cells = [norm(c.replace("\x00", "|"))
                     for c in s.strip("|").split("|")]
            if all(re.fullmatch(r":?-{2,}:?", c) for c in cells if c):
                continue
            if cur is None:
                cur = []
                out.append(cur)
            cur.append(cells)
        else:
            cur = None
    return out


def size_table(text: str):
    """The size table: the one whose header has a `Test agents` column.

    Returns (table, where): §9 first, then anywhere in the file."""
    for where, lines in (("§9", numbered(text, 9)),
                         ("elsewhere", unfenced(text))):
        for t in tables(lines or []):
            if any(c.startswith("test agent") for c in t[0]):
                return t, where
    return None, None


def row_cell(t: list, first: str, col: int):
    for r in t[1:]:
        if re.match(rf"{first}\b", r[0].strip(" .:")) and len(r) > col:
            return r[col]
    return None


def writer_col(t: list):
    """Index of the Tech writer column when it follows Test agents."""
    hdr = t[0]
    for i, c in enumerate(hdr):
        if c.startswith("test agent") and i + 1 < len(hdr):
            return i + 1 if hdr[i + 1].startswith("tech writer") else None
    return None

FIND_RE = r"\b(find|finds|locate|locates|look for|looks for)\b"
EACH_RE = r"\b(each|every|per|one section for|a section for)\b"


def clauses(item: str) -> list:
    out = []
    for part in re.split(r"\s(?:[-*+]|\d+[.)])\s", " " + item):
        out.extend(sentences(part.strip()))
    return [c for c in out if c]


doc = read("agents/swe-doc.md")
steps = top_items(named(doc, "steps") or []) if doc else []
report(1, bool(steps), f"swe-pod {SHA}: " + (
    "agents/swe-doc.md absent" if doc is None else
    "agents/swe-doc.md has no ## Steps with steps" if not steps else
    f"agents/swe-doc.md Steps has {len(steps)} steps"))

hit = [i for i, s in enumerate(steps)
       if re.search(r"\bmanual", s) and re.search(r"\blarge\b", s)
       and any(re.search(r"\blarge\b", c) and re.search(r"\bcreat", c)
               and re.search(r"\binstall", c) and re.search(r"\bsection", c)
               and re.search(EACH_RE, c)
               and re.search(r"user[- ]visible|\brequirement", c)
               for c in clauses(s))]
finds = [i for i, s in enumerate(steps)
         if re.search(FIND_RE, s) and re.search(r"\bdocs?\b", s)]
ok2 = bool(hit and finds and min(finds) < hit[0])
report(2, ok2, "Steps: " + (
    "no step creates a manual at large with installation and a section "
    "per user-visible requirement" if not hit else
    "no find-the-docs step before it" if not ok2 else
    f"find step {min(finds) + 1}, large create step {hit[0] + 1}"))

proc = read("PROCESS.md")
if proc is None:
    report(3, False, f"swe-pod {SHA}: PROCESS.md absent")
else:
    t, where = size_table(proc)
    col = writer_col(t) if t else None
    lrg = row_cell(t, "large", col) if col is not None else None
    ok3 = bool(lrg and lrg.startswith("as medium")
               and re.search(r"\bcreat\w*\b.{0,20}missing manual", lrg))
    report(3, ok3, "size table: " + (
        "none with a Test agents column" if t is None else
        "no Tech writer column after Test agents" if col is None else
        f"Tech writer large cell {lrg!r}"))

pos = []
if doc:
    for n in ("docs found", "created", "not created"):
        m = re.search(rf"^\s*##\s+{n}\b|`##\s+{n}\b|##\s+{n}`",
                      doc, re.I | re.M)
        pos.append(m.start() if m else None)
ok4 = bool(doc and None not in pos and pos == sorted(pos))
report(4, ok4, "report sections: " + (
    "swe-doc.md absent" if not doc else
    "## Docs found, ## Created or ## Not created missing" if None in pos
    else "## Created out of order" if not ok4 else
    "## Created between ## Docs found and ## Not created"))
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- `agents/swe-doc.md` is missing or has no Steps.
- No step tells the writer, at large with no manual, to create one; or the
  step leaves out the installation section or the section per
  user-visible requirement; or it comes before finding the docs.
- The size table's large cell does not create a missing manual, or does
  not build on medium.
- The report format has no `## Created` section between `## Docs found`
  and `## Not created`.

## At base

Expected: fail at check 1. At the base commit set `agents/swe-doc.md`
does not exist and the size table has no `Tech writer` column.

Observed 2026-12-01T19:49Z at the base commit set (space 0e1bbc5, swe-pod
04d8fc9; the check reads only swe-pod), under 1 s wall time, no agent;
runner result:

```
fail (check R4.S2.1: swe-pod 04d8fc9: agents/swe-doc.md absent)
```

Checks 2 to 4 also failed, for the same absence and the missing Tech
writer column.

On a control export written from the interface contract alone, and on one
in other phrasings, every check passes; each fault planted in a copy of it
(the installation section dropped, the large cell without creating a
manual, `## Not created` dropped) is caught by the check Fails if names.
