---
scenario: R6.S1
mode: inspect
class: script
deliverables: [swe-pod:agents/swe-doc.md]
fixture: none
expected_s: 1
heavy: false
env: any
cap_s: 30
risk: at risk: every tone rule of R6 is in the role file, one rule per bullet, with the space's docs standard winning; a role file that drops a rule, folds two into one, or lets the default tone win over an area docs standard lets the writer pad or restyle the user docs
---

# R6.S1 The tone rules are in the role file

Serves R6 ("The writer's role definition SHALL state the tone it writes
to") through R6.S1: given `agents/swe-doc.md` at the change's head, it
states each of the rules R6 lists. The part of the risk it covers: the
role file is the only place the writer reads its tone from, so a rule
missing from it is a rule the writer does not follow; and a Tone section
without the closing override bullet lets the default tone beat a project's
own docs standard (R7).

## Given

`agents/swe-doc.md`, exported read-only from swe-pod at the sha under
test. The expected rules are R6's, as the interface contract (T2 brief)
lays them out: "A `## Tone` section, after Never, states each rule of R6 as
one bullet: what the reader does next; one idea per sentence; an example in
place of a paragraph; units on every number; the spec's reasons linked, not
restated; no marketing words and no exclamation marks; only the sections
the change touches; the existing voice kept; a large manual covers more and
is no wordier. A last bullet says a space docs standard (an entry of
`standards.md` with `area: docs`) wins where it differs."

## When

```text
The runner exports agents/swe-doc.md from swe-pod by sha and runs the check
below on it. No agent is run.
```

## Then

Text is read as in R2.S1's test. A bullet is a top-level list item of the
`## Tone` section, with its nested lines. A rule is matched by a bullet
that names all of its terms (each a word start, unless shown otherwise):

| Rule | Terms |
|---|---|
| reader | `reader`, `next` |
| one idea | `one idea`, `sentence` |
| example | `example`, `paragraph` |
| units | `unit`, `number` |
| reasons | `reason`, `link`, one of `restat`, `repeat`, `cop` |
| marketing | `marketing`, `exclamation` |
| sections | `section`, `touch` |
| voice | `voice`, one of `keep`, `kept`, `existing`, `match` |
| large manual | `large`, `manual`, `more`, one of `wordi`, `verbos` |
| standard | `standards.md`, `area: docs` (or `area:docs`), one of `win`, `over`, `overrid`, `precedence`, `prevail` |

1. `agents/swe-doc.md` exists, has a `## Never` and a `## Tone` section,
   and `## Tone` comes after `## Never`.
2. Each of the first nine rules is matched by its own bullet: there is a
   one-to-one assignment of the nine rules to distinct bullets, each rule
   to a bullet that matches it.
3. The last bullet of `## Tone` matches the standard rule.

```python check
import os
import re
import sys
from pathlib import Path

TAG = "R6.S1"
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

W = r"\b"
RULES = {
    "reader": [W + "reader", W + "next" + W],
    "one idea": [W + "one idea", W + "sentence"],
    "example": [W + "example", W + "paragraph"],
    "units": [W + "units?" + W, W + "numbers?" + W],
    "reasons": [W + "reasons?" + W, W + "link", r"(restat|repeat|\bcop)"],
    "marketing": [W + "marketing", W + "exclamation"],
    "sections": [W + "sections?" + W, W + "touch"],
    "voice": [W + "voice" + W, W + "(keep|kept|existing|match)"],
    "large manual": [W + "large", W + "manual", W + "more" + W,
                     r"(wordi|verbos)"],
}
STANDARD = [r"standards\.md", r"\barea: ?docs\b",
            r"\b(win|wins|over|overrid|precedence|prevail)"]


def matches(bullet: str, terms: list) -> bool:
    return all(re.search(t, bullet) for t in terms)


def assign(rules: list, cand: dict) -> dict:
    """A one-to-one rule-to-bullet assignment (augmenting paths)."""
    owner = {}

    def try_rule(r: str, seen: set) -> bool:
        for b in cand[r]:
            if b in seen:
                continue
            seen.add(b)
            if b not in owner or try_rule(owner[b], seen):
                owner[b] = r
                return True
        return False

    for r in rules:
        try_rule(r, set())
    return {r: b for b, r in owner.items()}


doc = read("agents/swe-doc.md")
heads = [norm(h) for h, _ in sections(doc, 2)] if doc else []
ok1 = ("tone" in heads and "never" in heads
       and heads.index("never") < heads.index("tone"))
report(1, ok1, f"swe-pod {SHA}: " + (
    "agents/swe-doc.md absent" if doc is None else
    f"level-2 sections {heads}: " + ("## Tone after ## Never" if ok1 else
                                     "no ## Tone after ## Never")))

bullets = top_items(named(doc, "tone") or []) if doc else []
cand = {r: [i for i, b in enumerate(bullets) if matches(b, t)]
        for r, t in RULES.items()}
got = assign(list(RULES), cand)
lost = [r for r in RULES if r not in got]
report(2, not lost and bool(bullets), f"Tone has {len(bullets)} bullets: " + (
    "each rule of R6 has its own bullet" if not lost and bullets else
    "no rule bullet for: " + ", ".join(
        f"{r}" + (" (shares a bullet)" if cand[r] else "") for r in lost)))

last = bullets[-1] if bullets else ""
ok3 = bool(bullets) and matches(last, STANDARD)
report(3, ok3, "last Tone bullet: " + (
    "a standards.md area: docs entry wins" if ok3 else
    f"does not say an area: docs standard wins: {last[:140]!r}"))
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- `agents/swe-doc.md` is missing, or has no `## Tone` section after `##
  Never`.
- Any rule of R6 is missing from the Tone bullets, or two rules share the
  one bullet so that no bullet is left for one of them.
- The last Tone bullet does not say that an `area: docs` entry of
  `standards.md` wins.

## At base

Expected: fail at check 1. At the base commit set `agents/swe-doc.md`
does not exist.

Observed 2026-12-01T19:49Z at the base commit set (space 0e1bbc5, swe-pod
04d8fc9; the check reads only swe-pod), under 1 s wall time, no agent;
runner result:

```
fail (check R6.S1.1: swe-pod 04d8fc9: agents/swe-doc.md absent)
```

Checks 2 and 3 also failed: no Tone bullets.

On a control export written from the interface contract alone, and on one
in other phrasings of each rule, every check passes; each fault planted in
a copy of it (two rules in one bullet, the standard bullet moved first,
Tone before Never) is caught by the check Fails if names.
