---
scenario: R4.S1
mode: inspect
class: script
deliverables: [swe-pod:agents, swe-pod:PROCESS.md, swe-pod:templates/records]
fixture: none
expected_s: 2
heavy: false
env: any
cap_s: 30
risk: at risk: at medium the absence of a user manual is reported and no manual is created; a writer that creates a manual in a medium change writes more than the size carries, and one that stays silent, or a report the final report does not carry to Open questions, hides the gap from the operator
---

# R4.S1 Medium change, no manual: reported, none created, carried to Open questions

Serves R4 ("When it finds no user manual, the writer SHALL report the
absence and create none in a medium change") through R4.S1: given a medium
change in a repo with no user manual, the writer's report says no manual
was found, it creates no manual file, and the final report lists the
absence under open questions. The part of the risk it covers: the role
file's Steps, which the writer follows, its report format, which carries
the absence, the size table, which tells the lead what a medium writer
does, and the process text that moves the absence into the final report.

## Given

`agents/` (with `swe-doc.md`), `PROCESS.md` and `templates/records/`,
exported read-only from swe-pod at the sha under test. The expected text is
the interface contract's (T2 brief):

- `agents/swe-doc.md` Steps: "first find the user docs in each repo the
  brief names; then, with no user manual, report it and create none at
  medium, or create one at large with an installation section and one
  section per user-visible requirement; then edit";
- the writer's report has, first, `## Docs found` (one path per line per
  repo, or `none found in <repo>`), `## Edited`, `## Created` and `## Not
  created` (the medium no-manual case, which the final report carries to
  Open questions);
- §9 medium cell: `one doc task when the spec changes what a user sees;
  reports a missing manual`.

## When

```text
The runner exports agents/, PROCESS.md and templates/records/ from swe-pod
by sha and runs the check below on them. No agent is run.
```

## Then

Text is read as in R2.S1's test. A step is a top-level list item of the
`## Steps` section of `agents/swe-doc.md`, with its nested lines; a clause
of a step is one of its sentences or one of its nested list items.

1. `agents/swe-doc.md` exists and has a `## Steps` section with steps.
2. A step names a manual and medium, and one of its clauses names medium,
   reporting (`report`) and creating none (`create none`, `creates none`,
   `creates no manual`, `not create`, `without creating`, `create no`);
   a step before it finds the docs (`find`, `locate` or `look for`, with
   `doc`).
3. `agents/swe-doc.md` names the report sections `## Docs found`, `##
   Edited`, `## Created` and `## Not created`, first seen in that order,
   and the phrase `none found in`.
4. `PROCESS.md` has the size table with a `Tech writer` column after `Test
   agents`, and its medium cell says it reports a missing manual
   (`report` and `missing manual`).
5. A file among `PROCESS.md`, `agents/*.md` and `templates/records/*.md`
   has a unit naming `open questions` with the manual's absence (`not
   created`, or `no`, `missing` or `absent` before `manual`, or
   `absence`).

```python check
import os
import re
import sys
from pathlib import Path

TAG = "R4.S1"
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

NONE_RE = (r"\bcreates? none\b|\bcreat\w* no\b|\bnot create\b|"
           r"\bwithout creating\b|\bcreates? nothing\b|\bno manual is created")
FIND_RE = r"\b(find|finds|locate|locates|look for|looks for)\b"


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
       if re.search(r"\bmanual", s) and re.search(r"\bmedium\b", s)
       and any(re.search(r"\bmedium\b", c) and re.search(r"\breport", c)
               and re.search(NONE_RE, c) for c in clauses(s))]
finds = [i for i, s in enumerate(steps)
         if re.search(FIND_RE, s) and re.search(r"\bdocs?\b", s)]
ok2 = bool(hit and finds and min(finds) < hit[0])
report(2, ok2, "Steps: " + (
    "no step reports the missing manual and creates none at medium"
    if not hit else "no find-the-docs step before it" if not ok2 else
    f"find step {min(finds) + 1}, medium no-manual step {hit[0] + 1}"))

names = ["docs found", "edited", "created", "not created"]
pos = []
if doc:
    for n in names:
        m = re.search(rf"^\s*##\s+{n}\b|`##\s+{n}\b|##\s+{n}`",
                      doc, re.I | re.M)
        pos.append(m.start() if m else None)
ok3 = bool(doc and None not in pos and pos == sorted(pos)
           and re.search(r"none found in", norm(doc)))
report(3, ok3, "report sections: " + (
    "swe-doc.md absent" if not doc else
    "missing: " + ", ".join(f"## {n}" for n, p in zip(names, pos) if p is None)
    if None in pos else "out of order" if pos != sorted(pos) else
    "no 'none found in' phrase" if not ok3 else
    "Docs found, Edited, Created, Not created in order"))

proc = read("PROCESS.md")
if proc is None:
    report(4, False, f"swe-pod {SHA}: PROCESS.md absent")
else:
    t, where = size_table(proc)
    col = writer_col(t) if t else None
    med = row_cell(t, "medium", col) if col is not None else None
    ok4 = bool(med and re.search(r"\breport", med)
               and re.search(r"missing manual", med))
    report(4, ok4, "size table: " + (
        "none with a Test agents column" if t is None else
        "no Tech writer column after Test agents" if col is None else
        f"Tech writer medium cell {med!r}"))

ABSENT_RE = (r"\bnot created\b|\b(no|missing|absent)\s+(user\s+)?manual\b|"
             r"\babsence\b")
files = ([ROOT / "PROCESS.md"] + sorted((ROOT / "agents").glob("*.md"))
         + sorted((ROOT / "templates" / "records").glob("*.md")))
carried = []
for f in files:
    if not f.is_file():
        continue
    for u in units(unfenced(f.read_text())):
        if "open questions" in u and re.search(ABSENT_RE, u):
            carried.append((f.relative_to(ROOT).as_posix(), u))
report(5, bool(carried), "Open questions: " + (
    f"{carried[0][0]}: {carried[0][1][:140]}" if carried else
    "no file carries the missing manual to the final report's Open "
    "questions"))
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- `agents/swe-doc.md` is missing or has no Steps.
- No step tells the writer, at medium with no manual, to report it and
  create none; or it does so before finding the docs.
- The report format lacks `## Not created` (or the other three sections),
  has them out of order, or has no way to say no docs were found.
- The size table's medium cell does not say the writer reports a missing
  manual.
- Nothing in the process, the role files or the record templates carries
  the absence to the final report's Open questions.

## At base

Expected: fail at check 1. At the base commit set `agents/swe-doc.md`
does not exist, the size table has no `Tech writer` column, and no file
carries a missing manual to Open questions.

Observed 2026-12-01T19:49Z at the base commit set (space 0e1bbc5, swe-pod
04d8fc9; the check reads only swe-pod), under 1 s wall time, no agent;
runner result:

```
fail (check R4.S1.1: swe-pod 04d8fc9: agents/swe-doc.md absent)
```

Checks 2 to 5 also failed: no Steps, no report sections, no Tech writer
column, and no file carries a missing manual to Open questions.

On a control export written from the interface contract alone, and on one
in other phrasings (the medium and large cases as nested bullets), every
check passes; each fault planted in a copy of it (create one at medium,
`## Not created` dropped, the Open questions line removed) is caught by
the check Fails if names.
