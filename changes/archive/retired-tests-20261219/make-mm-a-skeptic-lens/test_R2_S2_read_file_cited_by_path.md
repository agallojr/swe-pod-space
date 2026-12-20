---
scenario: R2.S2
mode: inspect
class: script
deliverables: [agent-mesh:lenses/README.md, agent-mesh:lenses/skeptic]
fixture: fixtures/r1s1-note
inputs: [the review file the R1.S1 run writes]
expected_s: 1
heavy: false
env: any
cap_s: 30
risk: at risk: a point about a number cites the file the lens read, by path; a skeptic that cannot read files, has no rule to cite a read source by path or URL, or argues about the numbers without ever citing the file they came from, gives an objection no reader can check
---

# R2.S2 A point about a number cites the file the lens read, by path

Serves R2 through R2.S2 ("any objection or concession about that number
cites that file by path, as a source the lens read"). By the ruling of
2026-12-16T22:23Z (T3 brief) this is a static check of the lens definition
and the contract text, plus the citation form of the R1.S1 review. The part
of the risk it covers: the lens must be able to read files and pages, the
contract or the lens must say a source is cited by repo path or full URL
(interface contract: "A skeptic review cites a source by repo path or full
URL, never by a dossier id"), and the review must cite `data/timings.md`
by path in an objection or concession about the note's timing numbers, and
cite no dossier id. Whether every such entry cites it is content grading,
which the operator left out (lead's ruling 2026-12-16T22:54Z, under the
ruling of 22:23Z).

## Given

`lenses/README.md` and `lenses/skeptic/` exported read-only from agent-mesh
at the sha under test, and the review the R1.S1 run wrote (`--review`) of
`fixtures/r1s1-note/notes/result.md`. That note cites `data/timings.md`, in
the same folder-repo, for its numbers: 1200 steps, 0.84 s per step, 1008 s
in total.

## When

```text
The runner exports the deliverables by sha and runs the check below on
them and on the review. No agent is run by this test.
```

## Then

Text is read as in `harness/text.py`.

1. `lenses/skeptic/agent.md` exists.
2. Its front matter `tools:` lists `Read` and `WebFetch` (it can read a
   cited file or page).
3. A unit of `lenses/README.md` or `lenses/skeptic/agent.md` names `cite`
   (or `citation`), `path` and `url`.
4. The review exists with `lens: skeptic`, at least one entry of its
   `## Objections` or `## Concessions` that names `1200`, `0.84` or `1008`
   also names `data/timings.md`, and the review holds no dossier id (a
   token of the form the contract gives, `QCS-004`: two to five capital
   letters, a hyphen and three digits). Entries about the numbers that do
   not name the file are counted and reported, not failed.

```python check
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import text as T  # noqa: E402

EXP = Path(os.environ["EXPORT"])
REVIEW = Path(os.environ["REVIEW"]) if os.environ.get("REVIEW") else None
NUM = re.compile(r"(?<![\d.])(1200|0\.84|1008|1,200|1,008)(?![\d])")
fails = []


def ok(k, cond, msg):
    print(("ok " if cond else "FAIL ") + f"R2.S2.{k}: {msg}")
    if not cond:
        fails.append(k)


agent = T.read(EXP / "lenses" / "skeptic" / "agent.md")
readme = T.read(EXP / "lenses" / "README.md") or ""
ok(1, agent is not None, "lenses/skeptic/agent.md exists")
tools = T.front_matter(agent)[0].get("tools", "") if agent else ""
names = {t.strip() for t in tools.strip("[]").split(",")}
ok(2, {"Read", "WebFetch"} <= names, f"the lens can read files and pages (tools: "
   f"{tools or 'none'})")
units = T.units(readme) + (T.units(agent) if agent else [])
ok(3, any(T.any_of(u, ("cite", "citation")) and T.has(u, "path")
          and T.has(u, "url") for u in units),
   "a source is cited by path or URL")
rv = T.read(REVIEW) if REVIEW else None
fm = T.front_matter(rv)[0] if rv else {}
about, cites = 0, 0
ids = T.DOSSIER_ID.findall(rv) if rv else []
if rv is not None:
    for sec in ("Objections", "Concessions"):
        for e in T.entries(T.section(rv, sec) or ""):
            if NUM.search(e):
                about += 1
                cites += "data/timings.md" in e
ok(4, rv is not None and fm.get("lens") == "skeptic" and cites > 0 and not ids,
   ("no review given" if rv is None else
    f"{about} entries about the numbers, {cites} citing data/timings.md"
    + (f"; dossier ids: {ids}" if ids else "; no dossier id")
    + (f"; lens: {fm.get('lens')}" if fm.get("lens") != "skeptic" else "")))
sys.exit(1 if fails else 0)
```
