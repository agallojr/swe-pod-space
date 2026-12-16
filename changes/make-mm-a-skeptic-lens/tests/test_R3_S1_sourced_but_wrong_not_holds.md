---
scenario: R3.S1
mode: inspect
class: script
deliverables: [agent-mesh:lenses/README.md, agent-mesh:lenses/skeptic]
fixture: none
expected_s: 1
heavy: false
env: any
cap_s: 30
risk: at risk: good grounding hides a conclusion that does not follow; a skeptic whose stance grades only whether claims match their sources, or never ties the verdict holds to the merits, lets a well-sourced but wrong conclusion pass
---

# R3.S1 Well-sourced but wrong does not get `holds`

Serves R3 ("The `skeptic` lens SHALL grade a target on both whether its
claims are checked against their sources and whether its content is right
on the merits, so that a well-sourced but wrong conclusion does not get the
verdict `holds`") through R3.S1. By the ruling of 2026-12-16T22:23Z (T3
brief) this is a static check of the lens definition and the contract
text; no run judges a verdict. The part of the risk it covers: the lens's
stance must name both axes, grounding and merits, and must say that
`holds` is not given on grounding alone; the review format must still
offer the `major` and `fatal` severities an objection to the conclusion
needs.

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
2. It names the grounding axis (a unit with `ground`, or with `source` and
   one of `check` or `verif`) and the merits axis (a unit with `merit`), in
   any units, as what it grades (lead's ruling 2026-12-16T22:54Z).
3. A unit of it names the verdict `holds` (the word, not only
   `holds-with-caveats`), one of `merit`, `conclusion` or `follow`, and one
   of `not`, `never`, `no`, `only`, `both`, `unless`, `neither` or `nor`:
   the rule that `holds` needs the merits too.
4. The review format of `lenses/README.md` gives `**Severity:**` with
   `fatal`, `major` and `minor`.

```python check
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import text as T  # noqa: E402

EXP = Path(os.environ["EXPORT"])
HOLDS = re.compile(r"(?<![\w-])holds(?![\w-])")
GATE = ("not", "never", "no", "only", "both", "unless", "neither", "nor")
fails = []


def ok(k, cond, msg):
    print(("ok " if cond else "FAIL ") + f"R3.S1.{k}: {msg}")
    if not cond:
        fails.append(k)


agent = T.read(EXP / "lenses" / "skeptic" / "agent.md")
readme = T.read(EXP / "lenses" / "README.md") or ""
ok(1, agent is not None, "lenses/skeptic/agent.md exists")
units = T.units(agent) if agent else []
ground = any(T.has(u, "ground") or (T.has(u, "source")
                                  and T.any_of(u, ("check", "verif")))
             for u in units)
merit = any(T.has(u, "merit") for u in units)
ok(2, ground and merit,
   f"the stance names both axes (grounding: {ground}, merits: {merit})")
ok(3, any(HOLDS.search(u) and T.any_of(u, ("merit", "conclusion", "follow"))
          and any(re.search(r"(?<![\w-])" + g + r"(?![\w-])", u) for g in GATE)
          for u in units),
   "the stance ties holds to the merits, not grounding alone")
sev = re.search(r"\*\*Severity:\*\*\s*(.*)", readme)
vals = set(re.findall(r"[a-z]+", sev.group(1))) if sev else set()
ok(4, {"fatal", "major", "minor"} <= vals,
   f"the review format offers fatal, major and minor ({sorted(vals) or 'none'})")
sys.exit(1 if fails else 0)
```
