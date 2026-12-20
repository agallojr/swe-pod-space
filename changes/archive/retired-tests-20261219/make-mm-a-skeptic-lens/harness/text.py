"""Text reading for the static lens checks of make-mm-a-skeptic-lens.

Text is read with backticks and Markdown emphasis removed, in lower case,
with white-space runs as one space. A unit is a paragraph (a run of
non-blank lines) or a top-level list item with its nested lines; a list
item is read together with its lead-in (the paragraph before the list, when
it ends in a colon). A clause is a part of a unit between sentence ends and
semicolons; it is negated where a negation word comes before the matched
term in it. A term matches at a word start.
"""

import re
from pathlib import Path
from typing import Dict, List, Optional, Tuple

NEG = ("no", "not", "never", "nor", "none", "without", "cannot", "can't",
       "don't", "doesn't", "isn't")
LIST_RE = re.compile(r"^(\s*)(?:[-*+]|\d+[.)])\s+")
DOSSIER_ID = re.compile(r"\b[A-Z]{2,5}-\d{3}\b")  # as QCS-004 (lenses/README.md)


def norm(s: str) -> str:
    s = s.replace("`", "").replace("**", "").replace("__", "")
    s = re.sub(r"(?<!\w)[*_](\S)", r"\1", s)
    s = re.sub(r"(\S)[*_](?!\w)", r"\1", s)
    return re.sub(r"\s+", " ", s).strip().lower()


def front_matter(text: str) -> Tuple[Dict[str, str], str]:
    m = re.match(r"---\n(.*?)\n---\n?(.*)", text, re.S)
    if not m:
        return {}, text
    fm = {}
    for line in m.group(1).splitlines():
        if ":" in line and not line.startswith(" "):
            k, v = line.split(":", 1)
            fm[k.strip()] = v.strip()
    return fm, m.group(2)


def units(text: str) -> List[str]:
    """Paragraphs and top-level list items, each normalized."""
    _, body = front_matter(text)
    body = re.sub(r"^```.*?^```", "", body, flags=re.S | re.M)
    out: List[str] = []
    block: List[str] = []

    def flush() -> None:
        if not block:
            return
        lead = ""
        items: List[List[str]] = []
        para: List[str] = []
        for ln in block:
            m = LIST_RE.match(ln)
            if m and len(m.group(1)) == 0:
                items.append([ln])
            elif items:
                items[-1].append(ln)
            else:
                para.append(ln)
        if para:
            out.append(norm(" ".join(para)))
            if para[-1].rstrip().endswith(":"):
                lead = norm(" ".join(para))
        for it in items:
            out.append(((lead + " ") if lead else "") + norm(" ".join(it)))
        block.clear()

    for ln in body.splitlines():
        if not ln.strip() or ln.startswith("#"):
            flush()
            if ln.startswith("#"):
                out.append(norm(ln.lstrip("#")))
            continue
        block.append(ln)
    flush()
    return out


def has(unit: str, term: str) -> bool:
    return re.search(r"(?<![\w-])" + re.escape(term.lower()), unit) is not None


def any_of(unit: str, terms) -> bool:
    return any(has(unit, t) for t in terms)


def clauses(unit: str) -> List[str]:
    return [c for c in re.split(r"(?<=[.!?])\s+|;\s*", unit) if c.strip()]


def positive(clause: str, pattern: str) -> bool:
    """The pattern occurs in the clause with no negation word before it."""
    m = re.search(pattern, clause)
    if not m:
        return False
    before = clause[:m.start()]
    return not any(re.search(r"(?<![\w-])" + re.escape(n) + r"(?![\w-])", before)
                   for n in NEG)


def sections(text: str) -> List[Tuple[str, str]]:
    """H2 sections: (heading as written, body)."""
    _, body = front_matter(text)
    parts = re.split(r"^## +(.+?)\s*$", body, flags=re.M)
    return [(parts[i], parts[i + 1]) for i in range(1, len(parts) - 1, 2)]


def section(text: str, heading: str) -> Optional[str]:
    for h, b in sections(text):
        if h.strip().lower() == heading.lower():
            return b
    return None


def entries(body: str) -> List[str]:
    """Objection or concession entries: numbered or top-level bulleted blocks,
    or paragraphs; an objection's `**Claim:**` bullet starts a new entry."""
    out: List[str] = []
    cur: List[str] = []
    for ln in body.splitlines():
        starts = (re.match(r"^(\d+[.)]|[-*+])\s", ln) is not None
                  and not re.match(r"^[-*+]\s+\*\*(objection|evidence|severity|"
                                   r"resolves it)", ln, re.I)) \
            or re.match(r"^#{3,}\s", ln) is not None
        if starts and cur:
            out.append("\n".join(cur))
            cur = []
        if not ln.strip() and cur and not any(
                re.match(r"^\s*[-*+]\s+\*\*", c) for c in cur):
            out.append("\n".join(cur))
            cur = []
            continue
        if ln.strip():
            cur.append(ln)
    if cur:
        out.append("\n".join(cur))
    return [e for e in out if e.strip()]


def read(p: Path) -> Optional[str]:
    return p.read_text() if p.is_file() else None
