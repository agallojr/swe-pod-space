---
scenario: [R1.S1, R1.S2, R1.S3, R4.S1]
mode: inspect
class: script
keep: not kept, the T1 done-when checks verify reruns (ruling 2026-12-16T22:30Z)
deliverables: [agent-mesh:lenses, agent-mesh:skills/lens/SKILL.md, agent-mesh:.]
fixture: fixtures/r1s1-note
inputs: [the review file the R1.S1 run writes]
expected_s: 2
heavy: false
env: any
cap_s: 60
---

# T1 done-when, rerun at verify: R1.S1 to R1.S3 and R4.S1

By the ruling of 2026-12-16T22:30Z (T3 brief), R1.S1 to R1.S3 are checked
mechanically at verify:

- **R1.S1**: one run of the branch's `lenses/skeptic/agent.md` as a subagent
  of the signed-in test session, against `fixtures/r1s1-note/notes/result.md`.
  The subagent's prompt is the lens file's text (front matter dropped), then
  the target's absolute path, the review's path `<out>/skeptic.md` and the
  agent-mesh export's path as the product root. The test judges only the
  review file: `lens: skeptic`, a `verdict:` of the contract's four, and the
  five sections in the contract's order (checks R1.S1.1 to R1.S1.3 below).
- **R1.S2 and R1.S3**: a desk check that `lenses/` holds exactly the lens
  folders `qc-skeptic` and `skeptic`, each with an `agent.md` (check R1.S2.1
  below), and, read by the test agent, that `/lens` (`skills/lens/SKILL.md`)
  names its lenses by that folder, with its steps unchanged from the base.
- **R4.S1**: the export searched, whole word and case-sensitive, for `mm`,
  `mm-on`, `mm-off`, `mm-qa-gate` and `mini-me`; every hit must be the
  month field of a date pattern (`yyyy-mm-dd`, `yyyy-mm`, `mm-dd` in any
  case of `y` and `d`). Check R4.S1.1 below.

```python check
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import text as T  # noqa: E402

EXP = Path(os.environ["EXPORT"])
REVIEW = Path(os.environ["REVIEW"]) if os.environ.get("REVIEW") else None
SECTIONS = ["Verdict", "Objections", "Concessions", "What would change my mind",
            "Unverified / out of lane"]
VERDICTS = {"holds", "holds-with-caveats", "overstated", "unsupported"}
fails = []


def ok(k, cond, msg):
    print(("ok " if cond else "FAIL ") + f"{k}: {msg}")
    if not cond:
        fails.append(k)


rv = T.read(REVIEW) if REVIEW else None
fm = T.front_matter(rv)[0] if rv else {}
ok("R1.S1.1", rv is not None and fm.get("lens") == "skeptic",
   f"one review with lens: skeptic ({fm.get('lens', 'no review')})")
ok("R1.S1.2", fm.get("verdict") in VERDICTS, f"verdict is one of the four "
   f"({fm.get('verdict')})")
heads = [h.strip() for h, _ in T.sections(rv)] if rv else []
ok("R1.S1.3", heads == SECTIONS, f"the five sections in order ({heads})")
lens_dirs = sorted(p.name for p in (EXP / "lenses").iterdir() if p.is_dir())
with_agent = all((EXP / "lenses" / d / "agent.md").is_file() for d in lens_dirs)
ok("R1.S2.1", lens_dirs == ["qc-skeptic", "skeptic"] and with_agent,
   f"lenses/ holds exactly qc-skeptic and skeptic ({lens_dirs})")
WORDS = re.compile(r"(?<![\w-])(mm-qa-gate|mm-on|mm-off|mini-me|mm)(?![\w])")
DATE = re.compile(r"[yY]{2,4}-mm(-[dD]{2})?|mm-[dD]{2}")
hits = []
for p in sorted(EXP.rglob("*")):
    if not p.is_file() or ".git" in p.parts:
        continue
    rel = str(p.relative_to(EXP))
    if WORDS.search(DATE.sub("", rel)):
        hits.append(f"{rel} (path)")
    try:
        lines = p.read_text().splitlines()
    except (UnicodeDecodeError, OSError):
        continue
    for i, ln in enumerate(lines, 1):
        if WORDS.search(ln) and WORDS.search(DATE.sub("", ln)):
            hits.append(f"{p.relative_to(EXP)}:{i}")
ok("R4.S1.1", not hits, f"no mm hit besides date patterns ({hits[:10] or 'none'}"
   + (f", {len(hits)} in all" if len(hits) > 10 else "") + ")")
sys.exit(1 if fails else 0)
```
