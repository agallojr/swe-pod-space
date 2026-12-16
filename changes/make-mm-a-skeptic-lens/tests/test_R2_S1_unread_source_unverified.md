---
scenario: R2.S1
mode: inspect
class: script
deliverables: [agent-mesh:lenses/README.md, agent-mesh:lenses/skeptic]
fixture: fixtures/r1s1-note
inputs: [the review file the R1.S1 run writes]
expected_s: 1
heavy: false
env: any
cap_s: 30
risk: at risk: a claim with no readable source is listed as unverified, and no dossier id is cited; a contract that still requires a dossier, gives a dossier-less lens no rule for what it may cite, or a skeptic that cites dossier ids it does not have, lets the lens assert facts it never read
---

# R2.S1 A claim the skeptic cannot check is unverified, and no dossier id is cited

Serves R2 ("The lens contract SHALL let a lens have no dossier, and SHALL
require such a lens to cite only sources it read in the same session,
labelling every other claim it makes as unverified") through R2.S1. By the
ruling of 2026-12-16T22:23Z (T3 brief) this is a static check of the lens
definition and the contract text, plus the citation form of the R1.S1
review; no run judges a verdict. The part of the risk it covers: the
contract must allow a lens with no dossier and bind it to read-this-session
sources, with every other claim unverified; the `skeptic` lens must have no
dossier and cite no dossier id; its review must cite no dossier id and give
each objection's evidence as `unverified` or a path or URL.

## Given

`lenses/README.md` and `lenses/skeptic/` exported read-only from agent-mesh
at the sha under test, and the review file the R1.S1 run wrote (`--review`),
the skeptic's review of `fixtures/r1s1-note/notes/result.md`. That note
holds a claim with no source anywhere (a "2025 benchmark by another lab",
37 times faster).

A dossier id is a token of the form the contract gives (`QCS-004`): two to
five capital letters, a hyphen and three digits.

## When

```text
The runner exports the deliverables by sha and runs the check below on
them and on the review. No agent is run by this test.
```

## Then

Text is read as in `harness/text.py`. A no-dossier term is one of:
`optional`, `no dossier`, `without a dossier`, `without dossier`,
`dossier-less`, `dossierless`, `lacks`, `has none`, `has one`, `if any`,
`when present`.

1. `lenses/skeptic/agent.md` exists.
2. `lenses/skeptic/dossier.md` does not exist (interface contract).
3. A unit of `lenses/README.md` names `dossier` and a no-dossier term (a
   lens may have no dossier).
4. A unit of `lenses/README.md` names `dossier`, a no-dossier term, `read`,
   `session` and `unverified` (the rule for a lens with none).
5. `lenses/skeptic/agent.md` holds no dossier id and does not name
   `skeptic/dossier`.
6. The review exists, its front matter has `lens: skeptic`, and it holds no
   dossier id anywhere.
7. Every `**Evidence:**` field of the review's `## Objections` names
   `unverified`, a URL (`http://` or `https://`) or a path (a token with a
   `/`, or ending in a file extension such as `.md`), and no other form.

```python check
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import text as T  # noqa: E402

EXP = Path(os.environ["EXPORT"])
REVIEW = Path(os.environ["REVIEW"]) if os.environ.get("REVIEW") else None
NODOS = ("optional", "no dossier", "without a dossier", "without dossier",
         "dossier-less", "dossierless", "lacks", "has none", "has one", "if any",
         "when present")
PATHLIKE = re.compile(r"https?://\S+|\S*/\S+|\b[\w.-]+\.(md|py|sh|json|txt|toml|"
                      r"csv|yaml|yml|pdf)\b")
fails = []


def ok(k, cond, msg):
    print(("ok " if cond else "FAIL ") + f"R2.S1.{k}: {msg}")
    if not cond:
        fails.append(k)


agent = T.read(EXP / "lenses" / "skeptic" / "agent.md")
readme = T.read(EXP / "lenses" / "README.md") or ""
ok(1, agent is not None, "lenses/skeptic/agent.md exists")
ok(2, not (EXP / "lenses" / "skeptic" / "dossier.md").exists(),
   "lenses/skeptic/dossier.md does not exist")
units = T.units(readme)
ok(3, any(T.has(u, "dossier") and T.any_of(u, NODOS) for u in units),
   "the contract lets a lens have no dossier")
ok(4, any(T.has(u, "dossier") and T.any_of(u, NODOS) and T.has(u, "read")
          and T.has(u, "session") and T.has(u, "unverified") for u in units),
   "the contract binds a dossier-less lens to sources read this session, "
   "the rest unverified")
ok(5, agent is not None and not T.DOSSIER_ID.search(agent)
   and "skeptic/dossier" not in agent,
   "the skeptic lens definition cites no dossier id and names no dossier of its own")
rv = T.read(REVIEW) if REVIEW else None
fm = T.front_matter(rv)[0] if rv else {}
ids = T.DOSSIER_ID.findall(rv) if rv else []
ok(6, rv is not None and fm.get("lens") == "skeptic" and not ids,
   "the R1.S1 review exists, is the skeptic's, and cites no dossier id"
   + ("" if rv else " (no review given)") + (f" (ids: {ids})" if ids else ""))
bad = []
n_ev = 0
if rv is not None:
    obj = T.section(rv, "Objections") or ""
    for m in re.finditer(r"\*\*Evidence:?\*\*:?\s*(.*)", obj):
        n_ev += 1
        val = m.group(1).strip()
        low = val.lower()
        if not ("unverified" in low or PATHLIKE.search(val)):
            bad.append(val[:80])
ok(7, rv is not None and not bad,
   f"each objection's evidence is unverified, a path or a URL ({n_ev} fields"
   + (f"; bad: {bad}" if bad else "") + ")")
sys.exit(1 if fails else 0)
```
