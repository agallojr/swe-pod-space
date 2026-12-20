---
scenario: R2.S2
mode: inspect
class: script
deliverables: [swe-pod:PROCESS.md, swe-pod:templates/records/plan.md, swe-pod:agents/swe-build.md]
fixture: none
expected_s: 2
heavy: false
env: any
cap_s: 30
risk: at risk: a small change gets no doc task, and its builder keeps the docs; a size table, plan rule or plan template that gives a small (or trivial) change a writer adds an agent the size does not carry, and a builder file that drops the docs from a change with no doc task leaves a changed flag undocumented
---

# R2.S2 A small change gets no writer, and its builder keeps the docs

Serves R2 ("A plan SHALL have one doc task exactly when the change is
medium or large and its spec changes behavior a user of the project can
see") through R2.S2: given an approved small spec that changes a
command-line flag, its plan has no doc task, and the build task's
done-when covers the docs the flag appears in. The part of the risk it
covers: the rule that limits the writer to medium and large, in the size
table, in §4 and in the plan template's Docs entry; and the builder's side
of it (R8, "in a change without one, it SHALL update the docs it changes,
as before"), so the docs of a small change still get written.

## Given

`PROCESS.md`, `templates/records/plan.md` and `agents/swe-build.md`,
exported read-only from swe-pod at the sha under test. The expected text is
the interface contract's (T2 brief): the §9 `Tech writer` column with
trivial `none` and small `none`; §4's "a medium or large plan has one
exactly when a requirement is user-visible"; the plan template's `### T<n>
Docs (medium or large, user-visible)` entry; §10's build row with its
Writes narrowed per R8; and `agents/swe-build.md` stating the builder's doc
scope (R8) as PROCESS.md does.

## When

```text
The runner exports the three files from swe-pod by sha and runs the check
below on them. No agent is run.
```

## Then

Text is read as in R2.S1's test: backticks and emphasis removed, lower
case, white-space runs as one space; units are paragraphs, list items and
table rows.

1. `PROCESS.md` has the size table with a `Tech writer` column right after
   `Test agents`, and its trivial and small cells are each `none` (a
   closing full stop allowed).
2. In §4, the unit that gives a doc task exactly when a requirement is
   user-visible (doc-task term, `exactly when` or `only when` or `if and
   only if`, `user-visible`) names `medium or large` (or `medium and
   large`).
3. `templates/records/plan.md` has a level-3 heading `T<n> Docs (medium or
   large, user-visible)`.
4. `agents/swe-build.md` has a unit that names a change without a doc task
   (`without a doc task`, `no doc task`, or a back-reference after `doc
   task` in the same unit: `without one`, `without it`, `without such a
   task`, `no such task`) and says the builder updates or
   writes the docs (`update`, `write`, `edit` or `keep`, with `doc`).
5. `PROCESS.md` §10's role table has a `build` row whose cells name docs.

```python check
import os
import re
import sys
from pathlib import Path

TAG = "R2.S2"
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
build = read("agents/swe-build.md")
NO_DOC = r"\b(without|no)\s+(a\s+)?docs? task"
# A back-reference to a doc task named earlier in the unit (lead ruling,
# 2026-12-01: "in a change without one").
BACK_REF = (r"\bdocs? task\b.*\b(without|no)\s+"
            r"(one|it|such (a )?(doc )?task)\b")

if proc is None:
    report(1, False, f"swe-pod {SHA}: PROCESS.md absent")
    report(2, False, f"swe-pod {SHA}: PROCESS.md absent")
    report(5, False, f"swe-pod {SHA}: PROCESS.md absent")
else:
    t, where = size_table(proc)
    col = writer_col(t) if t else None
    triv = row_cell(t, "trivial", col) if col is not None else None
    small = row_cell(t, "small", col) if col is not None else None
    ok1 = col is not None and all(
        c is not None and c.rstrip(".") == "none" for c in (triv, small))
    report(1, ok1, f"swe-pod {SHA}: " + (
        "no size table with a Test agents column" if t is None else
        f"size table ({where}) has no Tech writer column right after "
        "Test agents" if col is None else
        f"Tech writer cells: trivial {triv!r}, small {small!r}"))
    s4 = numbered(proc, 4)
    u4 = units(s4) if s4 is not None else []
    exact = [u for u in u4 if re.search(DOC, u)
             and re.search(r"(exactly|only) when|if and only if", u)
             and re.search(r"user[- ]visible", u)]
    sized = [u for u in exact if re.search(r"\bmedium (or|and) large\b", u)]
    report(2, bool(sized), ("no §4 heading found" if s4 is None else
                            "§4: " + (
        "the exactly-when rule names medium or large" if sized else
        "no exactly-when doc task rule" if not exact else
        "the exactly-when rule does not limit it to medium or large: "
        + exact[0][:160])))
    s10 = numbered(proc, 10)
    rows = [r for tb in tables(s10 or []) for r in tb[1:]
            if r and r[0].strip(" .:") == "build"]
    ok5 = bool(rows and any(re.search(r"\bdocs?\b", " ".join(r[1:]))
                            for r in rows))
    report(5, ok5, ("no §10 heading found" if s10 is None else "§10: " + (
        "no build row in the role table" if not rows else
        "build row names docs" if ok5 else
        f"build row names no docs: {rows[0]!r}")))

if tmpl is None:
    report(3, False, f"swe-pod {SHA}: templates/records/plan.md absent")
else:
    heads = [norm(h) for h, _ in sections(tmpl, 3)]
    ok3 = any(re.match(r"t<n> docs \(medium or large, user-visible\)$", h)
              for h in heads)
    report(3, ok3, "plan template: " + (
        "Docs entry is for medium or large" if ok3 else
        "no 'T<n> Docs (medium or large, user-visible)' heading"))

if build is None:
    report(4, False, f"swe-pod {SHA}: agents/swe-build.md absent")
else:
    hit = [u for u in units(unfenced(build))
           if (re.search(NO_DOC, u) or re.search(BACK_REF, u))
           and re.search(r"\b(update|write|edit|keep)", u)
           and re.search(r"\bdoc", u)]
    report(4, bool(hit), "swe-build.md: " + (
        hit[0][:160] if hit else
        "no unit says which docs the builder updates without a doc task"))
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- The size table gives a trivial or small change a writer, or has no
  `Tech writer` column after `Test agents`.
- §4's doc task rule is not limited to medium or large.
- The plan template's Docs entry is missing or not marked for medium or
  large.
- `agents/swe-build.md` does not say the builder updates the docs in a
  change without a doc task, so a small change's flag would go
  undocumented.
- §10 has no build row, or its build row names no docs.

## At base

Expected: fail at check 1. At the base commit set the size table has no
`Tech writer` column, §4 has no doc task rule, the plan template has no
Docs entry, and swe-build.md names no doc task. Check 5 may pass at base,
since the build row predates this change and the builder already writes
docs.

Observed 2026-12-01T19:49Z at the base commit set (space 0e1bbc5, swe-pod
04d8fc9; the check reads only swe-pod), under 1 s wall time, no agent;
runner result:

```
fail (check R2.S2.1: swe-pod 04d8fc9: size table (§9) has no Tech writer column right after Test agents)
```

Checks 2, 3 and 4 also failed (no doc task rule in §4, no Docs entry, no
doc task in swe-build.md). Check 5 passed, as expected: the base §10
build row already names docs.

On a control export written from the interface contract alone every check
passes; each fault planted in a copy of it (a small cell giving a doc
task, no exactly-when, the builder's no-doc-task line removed) is caught
by the check Fails if names.

Revised 2026-12-01T20:04Z (lead ruling): check 4 also accepts a
back-reference to a doc task named earlier in the unit, such as "in a
change without one"; no expected value changed. Rerun at the same base
commit set (swe-pod 04d8fc9), under 1 s wall time, no agent; runner result:

```
fail (check R2.S2.1: swe-pod 04d8fc9: size table (§9) has no Tech writer column right after Test agents)
```

Checks 2, 3 and 4 still fail and check 5 passes, as before. On the
control, check 4 passes on the "without one" phrasing and still fails
when the builder's no-doc-task clause is removed.
