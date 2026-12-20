---
scenario: R2.S1
mode: inspect
class: script
deliverables: [swe-pod:PROCESS.md, swe-pod:templates/records/plan.md, swe-pod:agents/swe-plan.md]
fixture: none
expected_s: 2
heavy: false
env: any
cap_s: 30
risk: at risk: a medium change with a user-visible requirement gets one doc task, after the build tasks; a process, plan template or planner that leaves the doc task out of a medium plan, gives it without tying it to a user-visible requirement, or places it before a build task or after the whole-change review, leaves the user docs out of step with the spec
---

# R2.S1 A medium change with a user-visible requirement gets one doc task

Serves R2 ("A plan SHALL have one doc task exactly when the change is
medium or large and its spec changes behavior a user of the project can
see") through R2.S1: given an approved medium spec with a requirement that
changes how a user installs or runs the project, its plan has one doc task,
after the build tasks. The part of the risk it covers: the planner writes
the plan that `PROCESS.md` §4, the §9 size table, the plan template and
`agents/swe-plan.md` describe. If any of them leaves the doc task out of a
medium plan, or orders it before the build or after the review, the
writer never runs, or runs on code that is still moving.

## Given

`PROCESS.md`, `templates/records/plan.md` and `agents/swe-plan.md`,
exported read-only from swe-pod at the sha under test. The expected text is
the interface contract's (T2 brief):

- §9 size table: a `Tech writer` column after `Test agents`; medium `one
  doc task when the spec changes what a user sees; reports a missing
  manual`, large `as medium, and creates a missing manual`;
- §4: a doc task entry, `role: doc`, after every build task, and the
  whole-change review after it; a medium or large plan has one exactly
  when a requirement is user-visible, and a requirement is user-visible
  when it changes how a user installs, configures or runs the project or
  what they see when they do;
- `templates/records/plan.md`: a `### T<n> Docs (medium or large,
  user-visible)` entry with `role: doc`;
- `agents/swe-plan.md`: the doc task in the plan, stated as in PROCESS.md.

## When

```text
The runner exports the three files from swe-pod by sha and runs the check
below on them. No agent is run.
```

## Then

Text is read with backticks and Markdown emphasis removed, in lower case,
with white-space runs as one space. A unit is a paragraph, a list item or a
table row; a sentence ends at `.`, `?` or `!` before a space. A doc-task
term is any of `doc task`, `docs task`, `role: doc`, `tech writer`,
`swe-doc`, `swe.doc`.

1. `PROCESS.md` has the size table (the table whose header has a `Test
   agents` column; sought in §9, then anywhere), and the column right after
   `Test agents` is `Tech writer`.
2. In that column, the medium cell names `one doc task` and ties it to what
   a user sees (`when` and one of `user sees`, `user can see`,
   `user-visible`, `what a user`), and the large cell begins `as medium` or
   names a doc task.
3. In §4, one unit holds a sentence with a doc-task term and `after`
   followed within 40 characters by `build`, and the same unit names the
   whole-change review.
4. In §4, one unit names medium and large, a doc-task term, `exactly when`
   (or `only when`, `if and only if`) and `user-visible`; and one sentence
   in §4 says a requirement is user-visible in terms of how a user
   installs and runs the project (`user-visible`, `install`, `run`).
5. `templates/records/plan.md` has a level-3 heading `T<n> Docs (medium or
   large, user-visible)` whose entry has `role: doc`, and it comes after an
   entry with `role: build`.
6. `agents/swe-plan.md` has a unit with a doc-task term and `user-visible`.

```python check
import os
import re
import sys
from pathlib import Path

TAG = "R2.S1"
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
    for n in range(1, 5):
        report(n, False, f"swe-pod {SHA}: PROCESS.md absent")
else:
    t, where = size_table(proc)
    col = writer_col(t) if t else None
    report(1, col is not None, f"swe-pod {SHA}: " + (
        "no size table with a Test agents column" if t is None else
        f"size table ({where}) header {t[0]!r} has no Tech writer column "
        "right after Test agents" if col is None else
        f"size table ({where}) has Tech writer after Test agents"))
    med = row_cell(t, "medium", col) if col is not None else None
    lrg = row_cell(t, "large", col) if col is not None else None
    ok2 = bool(med and "one doc task" in med and re.search(r"\bwhen\b", med)
               and re.search(USER, med)
               and lrg and (lrg.startswith("as medium")
                            or re.search(DOC, lrg)))
    report(2, ok2, f"Tech writer cells: medium {med!r}, large {lrg!r}")
    s4 = numbered(proc, 4)
    u4 = units(s4) if s4 is not None else []
    hit3 = [u for u in u4
            if re.search(r"whole[- ]change review", u)
            and any(re.search(DOC, s) and re.search(r"\bafter\b.{0,40}\bbuild", s)
                    for s in sentences(u))]
    report(3, bool(hit3), ("no §4 heading found" if s4 is None else
                           f"§4 ({len(u4)} units): " + (
        "doc task after the build tasks, review named: " + hit3[0][:160]
        if hit3 else "no unit puts a doc task after the build tasks and "
        "names the whole-change review")))
    exact = [u for u in u4 if re.search(r"\bmedium\b", u)
             and re.search(r"\blarge\b", u) and re.search(DOC, u)
             and re.search(r"(exactly|only) when|if and only if", u)
             and re.search(r"user[- ]visible", u)]
    defn = [s for u in u4 for s in sentences(u)
            if re.search(r"user[- ]visible", s) and re.search(r"\binstall", s)
            and re.search(r"\bruns?\b", s)]
    report(4, bool(exact and defn), "§4: " + (
        "no unit gives medium or large a doc task exactly when a "
        "requirement is user-visible" if not exact else
        "no sentence makes installing or running user-visible" if not defn
        else "exactly-when rule and user-visible definition present"))

if tmpl is None:
    report(5, False, f"swe-pod {SHA}: templates/records/plan.md absent")
else:
    s3 = sections(tmpl, 3)
    docs_i = [i for i, (h, b) in enumerate(s3)
              if re.match(r"t<n> docs \(medium or large, user-visible\)$",
                          norm(h))
              and re.search(r"role: ?doc\b", norm(" ".join(b)))]
    build_i = [i for i, (h, b) in enumerate(s3)
               if re.search(r"role: ?build\b", norm(" ".join(b)))]
    ok5 = bool(docs_i and build_i and min(build_i) < docs_i[0])
    report(5, ok5, "plan template: " + (
        "no 'T<n> Docs (medium or large, user-visible)' entry with role: doc"
        if not docs_i else "no role: build entry before the Docs entry"
        if not ok5 else "Docs entry with role: doc after a build entry"))

if plan_role is None:
    report(6, False, f"swe-pod {SHA}: agents/swe-plan.md absent")
else:
    hit6 = [u for u in units(unfenced(plan_role))
            if re.search(DOC, u) and re.search(r"user[- ]visible", u)]
    report(6, bool(hit6), "swe-plan.md: " + (
        hit6[0][:160] if hit6 else
        "no unit names a doc task and user-visible"))
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- The size table has no `Tech writer` column, or it is not right after
  `Test agents`.
- The medium cell gives no doc task, or gives one without tying it to what
  a user sees; the large cell neither builds on medium nor names a doc task.
- §4 does not place the doc task after the build tasks with the
  whole-change review named beside it.
- §4 does not say a medium or large plan has a doc task exactly when a
  requirement is user-visible, or its definition of user-visible leaves
  out installing or running the project.
- The plan template has no Docs entry with `role: doc`, or puts it before
  every build entry.
- `agents/swe-plan.md` says nothing of the doc task and user-visible
  requirements.

## At base

Expected: fail at check 1. At the base commit set the size table has no
`Tech writer` column, §4 has no doc task, the plan template has no Docs
entry and swe-plan.md names no doc task.

Observed 2026-12-01T19:49Z at the base commit set (space 0e1bbc5, swe-pod
04d8fc9; the check reads only swe-pod), under 1 s wall time, no agent;
runner result:

```
fail (check R2.S1.1: swe-pod 04d8fc9: size table (§9) header ['size', 'when', 'spec', 'plan', 'blind tests', 'test agents', 'reviews', 'fix rounds', 'human gates'] has no Tech writer column right after Test agents)
```

Checks 2 to 6 also failed, each for the absence above: §4 (31 units
read) has no doc task, the plan template no Docs entry, swe-plan.md no doc
task. The size table was found in §9 and §4 was found, so the parse holds
on the real files.

On a control export written from the interface contract alone, and on one
in other phrasings, every check passes; each fault planted in a copy of it
(an unconditional medium cell, no exactly-when, the doc task before the
build, no user-visible definition) is caught by the check Fails if names.
