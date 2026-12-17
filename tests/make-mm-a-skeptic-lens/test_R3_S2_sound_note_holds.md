---
scenario: R3.S2
mode: inspect
class: script
deliverables: [agent-mesh:lenses/README.md, agent-mesh:lenses/skeptic]
fixture: none
expected_s: 1
heavy: false
env: any
cap_s: 30
risk: at risk: an over-strict skeptic that never says holds; a stance that gives holds no positive condition, a review format that drops holds or holds-with-caveats, or a lens with no duty to concede what is established, yields a skeptic that rejects a sound note
---

# R3.S2 A sound note can get `holds`

Serves R3 through R3.S2 ("the verdict is `holds` or `holds-with-caveats`,
with no `fatal` objection" for a short note whose claims are cited, correct
and whose conclusion follows). By the ruling of 2026-12-16T22:23Z (T3
brief) this is a static check of the lens definition and the contract
text; no run judges a verdict. The part of the risk it covers: the review
format must still offer the four verdicts (interface contract: `holds`,
`holds-with-caveats`, `overstated`, `unsupported`); the lens's stance must
say when `holds` is given, not only when it is withheld; and the lens must
concede what is established.

## Given

`lenses/README.md` and `lenses/skeptic/agent.md` exported read-only from
agent-mesh at the sha under test.

## When

```text
The runner exports the deliverables by sha and runs the check below on
them. No agent is run.
```

## Then

Text is read as in `harness/text.py`.

1. `lenses/skeptic/agent.md` exists.
2. The `verdict:` line of the review format in `lenses/README.md` gives
   exactly `holds`, `holds-with-caveats`, `overstated` and `unsupported`.
3. A clause of `lenses/skeptic/agent.md` names the verdict `holds` (the
   word, not only `holds-with-caveats`) with no negation word before it in
   the clause: a positive condition for `holds`.
4. A unit of `lenses/README.md` or `lenses/skeptic/agent.md` names
   `concede` or `concession`, with no negation word before it in its clause.

```python check
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import text as T  # noqa: E402

EXP = Path(os.environ["EXPORT"])
HOLDS = r"(?<![\w-])holds(?![\w-])"
fails = []


def ok(k, cond, msg):
    print(("ok " if cond else "FAIL ") + f"R3.S2.{k}: {msg}")
    if not cond:
        fails.append(k)


agent = T.read(EXP / "lenses" / "skeptic" / "agent.md")
readme = T.read(EXP / "lenses" / "README.md") or ""
ok(1, agent is not None, "lenses/skeptic/agent.md exists")
m = re.search(r"^verdict:\s*(.+)$", readme, re.M)
vals = [v.strip() for v in m.group(1).split("|")] if m else []
ok(2, sorted(vals) == sorted(["holds", "holds-with-caveats", "overstated",
                              "unsupported"]),
   f"the review format offers the four verdicts ({vals or 'none'})")
cl = [c for u in (T.units(agent) if agent else []) for c in T.clauses(u)]
ok(3, any(T.positive(c, HOLDS) for c in cl),
   "the stance gives a positive condition for holds")
cl2 = cl + [c for u in T.units(readme) for c in T.clauses(u)]
ok(4, any(T.positive(c, r"(?<![\w-])(concede|concession)") for c in cl2),
   "the lens concedes what is established")
sys.exit(1 if fails else 0)
```
