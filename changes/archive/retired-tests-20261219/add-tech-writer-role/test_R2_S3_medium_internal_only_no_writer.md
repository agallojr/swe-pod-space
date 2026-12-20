---
scenario: R2.S3
mode: inspect
class: script
deliverables: [swe-pod:PROCESS.md, swe-pod:templates/records/plan.md, swe-pod:agents/swe-plan.md]
fixture: none
expected_s: 2
heavy: false
env: any
cap_s: 30
risk: at risk: a medium change with nothing user-visible gets no doc task; a size table or plan rule that gives every medium change a writer, or a definition of user-visible that takes in internals and tests, starts a writer with nothing to write
---

# R2.S3 A medium change with nothing user-visible gets no doc task

Serves R2 ("A plan SHALL have one doc task exactly when the change is
medium or large and its spec changes behavior a user of the project can
see") through R2.S3: given an approved medium spec whose requirements
change only internals and tests, its plan has no doc task. The part of the
risk it covers: the condition on the doc task. The size table's medium
cell, §4's rule and the plan template's Docs entry must each make the doc
task conditional on a user-visible requirement, and §4 must define
user-visible by what a user does and sees, so a change to internals and
tests is not user-visible.

## Given

`PROCESS.md`, `templates/records/plan.md` and `agents/swe-plan.md`,
exported read-only from swe-pod at the sha under test. The expected text is
the interface contract's (T2 brief): the §9 medium cell `one doc task when
the spec changes what a user sees; reports a missing manual`, spike
`none`; §4's "a medium or large plan has one exactly when a requirement is
user-visible, and a requirement is user-visible when it changes how a user
installs, configures or runs the project or what they see when they do";
the plan template's `### T<n> Docs (medium or large, user-visible)`; and
the spec's Open call that "the plan says which requirements are" and "the
doc task covers those".

## When

```text
The runner exports the three files from swe-pod by sha and runs the check
below on them. No agent is run.
```

## Then

Text is read as in R2.S1's test.

1. `PROCESS.md` has the size table with a `Tech writer` column right after
   `Test agents`; its medium cell is conditional (`when` with one of `user
   sees`, `user can see`, `user-visible`, `what a user`) and names no
   `always` or `every`; its spike cell is `none`.
2. In §4, a unit names a doc-task term with `exactly when`, `only when` or
   `if and only if`, and `user-visible`.
3. In §4, one sentence defines user-visible by what a user does and sees:
   it names `user-visible`, `install`, `configur`, `run` and `see`.
4. `templates/records/plan.md` has a level-3 heading `T<n> Docs (medium or
   large, user-visible)`.
5. `agents/swe-plan.md` has a unit with a doc-task term and `user-visible`.

```python check
import os
import re
import sys
from pathlib import Path

TAG = "R2.S3"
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

proc = read("PROCESS.md")
tmpl = read("templates/records/plan.md")
plan_role = read("agents/swe-plan.md")
USER = r"(user (sees|can see)|user-visible|user visible|what a user)"

if proc is None:
    for n in range(1, 4):
        report(n, False, f"swe-pod {SHA}: PROCESS.md absent")
else:
    t, where = size_table(proc)
    col = writer_col(t) if t else None
    med = row_cell(t, "medium", col) if col is not None else None
    spike = row_cell(t, "spike", col) if col is not None else None
    ok1 = bool(med and re.search(r"\bwhen\b", med) and re.search(USER, med)
               and not re.search(r"\b(always|every)\b", med)
               and spike is not None and spike.rstrip(".") == "none")
    report(1, ok1, f"swe-pod {SHA}: " + (
        "no size table with a Test agents column" if t is None else
        f"size table ({where}) has no Tech writer column right after "
        "Test agents" if col is None else
        f"Tech writer cells: medium {med!r}, spike {spike!r}"))
    s4 = numbered(proc, 4)
    u4 = units(s4) if s4 is not None else []
    exact = [u for u in u4 if re.search(DOC, u)
             and re.search(r"(exactly|only) when|if and only if", u)
             and re.search(r"user[- ]visible", u)]
    report(2, bool(exact), ("no §4 heading found" if s4 is None else "§4: " + (
        "doc task exactly when a requirement is user-visible" if exact else
        "no unit makes the doc task conditional on a user-visible "
        "requirement")))
    defn = [s for u in u4 for s in sentences(u)
            if re.search(r"user[- ]visible", s) and re.search(r"\binstall", s)
            and re.search(r"\bconfigur", s) and re.search(r"\bruns?\b", s)
            and re.search(r"\bsees?\b", s)]
    report(3, bool(defn), "§4: " + (
        "user-visible defined: " + defn[0][:160] if defn else
        "no sentence defines user-visible by install, configure, run and "
        "see"))

if tmpl is None:
    report(4, False, f"swe-pod {SHA}: templates/records/plan.md absent")
else:
    heads = [norm(h) for h, _ in sections(tmpl, 3)]
    ok4 = any(re.match(r"t<n> docs \(medium or large, user-visible\)$", h)
              for h in heads)
    report(4, ok4, "plan template: " + (
        "Docs entry is for user-visible changes" if ok4 else
        "no 'T<n> Docs (medium or large, user-visible)' heading"))

if plan_role is None:
    report(5, False, f"swe-pod {SHA}: agents/swe-plan.md absent")
else:
    hit5 = [u for u in units(unfenced(plan_role))
            if re.search(DOC, u) and re.search(r"user[- ]visible", u)]
    report(5, bool(hit5), "swe-plan.md: " + (
        hit5[0][:160] if hit5 else
        "no unit names a doc task and user-visible"))
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- The medium cell gives a doc task with no condition, or says always or
  every; the spike cell gives a writer.
- §4 gives a medium or large plan a doc task without the exactly-when
  condition on a user-visible requirement.
- §4's definition of user-visible is missing or leaves out how a user
  installs, configures or runs the project or what they see.
- The plan template's Docs entry is missing or not marked user-visible.
- `agents/swe-plan.md` does not tie the doc task to user-visible
  requirements.

## At base

Expected: fail at check 1. At the base commit set the size table has no
`Tech writer` column, and §4, the plan template and swe-plan.md name no
doc task.

Observed 2026-12-01T19:49Z at the base commit set (space 0e1bbc5, swe-pod
04d8fc9; the check reads only swe-pod), under 1 s wall time, no agent;
runner result:

```
fail (check R2.S3.1: swe-pod 04d8fc9: size table (§9) has no Tech writer column right after Test agents)
```

Checks 2 to 5 also failed, each for the absence of the doc task.

On a control export written from the interface contract alone every check
passes; each fault planted in a copy of it (an unconditional medium cell,
no exactly-when, configure and run dropped from the definition) is caught
by the check Fails if names.
