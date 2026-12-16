---
scenario: T1.TS1
mode: script
class: script
deliverables: [agent-mesh:install, agent-mesh:skills, agent-mesh:lenses, agent-mesh:hooks, agent-mesh:bus-skeleton, agent-mesh:templates, agent-mesh:guidance]
fixture: harness/node.py
expected_s: 60
heavy: false
env: macos-laptop
cap_s: 300
risk: at risk (builder suggestion T1.TS1, on R5.S1): the bus reached through a symlinked path; a pruner that compares the link text with the --path string, not real paths, keeps the retired links dead when the links were made through one path to the bus and the rerun names it by the same link or by the other path
---

# T1.TS1 Bus reached through a symlinked path

Builder suggestion T1.TS1, on R5.S1. The expected values are R5.S1's (spec:
"those three links are gone, the `skeptic` lens link is present, and every
other link the installer made still resolves") and R5's ("no link ... that
points into the bus at a file or folder that no longer exists"). The bus is
one folder whichever path names it, so the rule holds through a symlink.
The behavior that fails it: the retired skill links stay dead after the
rerun.

## Given

Two fixture nodes (`harness/node.py`), each with its bus folder at
`<scratch>/real/node/agent-mesh-demo` and a symlink `<scratch>/via` ->
`<scratch>/real`, so `<scratch>/via/node/agent-mesh-demo` is the same bus:

- A: installed at the base with `--path <scratch>/via/node/agent-mesh-demo`,
  and re-run with the same `--path`;
- B: installed at the base with `--path` through the link, and re-run with
  `--path <scratch>/real/node/agent-mesh-demo`.

Precondition, for each: after the base install the three mm skill links
exist and point into the bus (else a harness error).

## When

For each node, the bus's product pin moves to the commit under test and
`<bus>/product/install/install.sh` runs again, with `--path` as above.

## Then

For each of A and B:

1. The rerun exits 0.
2. None of `skills/mm`, `skills/mm-on`, `skills/mm-off` exists.
3. `agents/lens-skeptic.md` resolves to the same file as
   `<bus>/product/lenses/skeptic/agent.md`.
4. No link anywhere under the config dir points into the bus (compared as
   real paths) and resolves to nothing.

```python check
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import node  # noqa: E402

RUN = Path(os.environ["RUN_DIR"])
fails = []


def ok(k, cond, msg):
    print(("ok " if cond else "FAIL ") + f"T1.TS1.{k}: {msg}")
    if not cond:
        fails.append(k)


if not os.environ.get("SWE_POD_REPO"):
    print("harness: --swe-pod is required")
    sys.exit(2)
for case in ("A", "B"):
    fx = RUN / f"fx-{case}"
    real = fx / "real" / "node" / "agent-mesh-demo"
    via = fx / "via" / "node" / "agent-mesh-demo"
    (fx / "real").mkdir(parents=True)
    os.symlink(fx / "real", fx / "via")
    n = node.Node(fx, Path(os.environ["AM_REPO"]), Path(os.environ["SWE_POD_REPO"]),
                  os.environ["AM_REV"], bus_dir=real, path_arg=via)
    try:
        n.build()
        n.install_base()
    except node.NodeError as e:
        print(f"harness: case {case}: base install failed: {e}")
        sys.exit(2)
    before = node.links(n.config)
    pre = [s for s in node.MM_SKILLS if f"skills/{s}" in before
           and node.inside(node.target_abs(n.config, f"skills/{s}"), real)]
    if len(pre) != 3:
        print(f"harness: case {case}: precondition: mm links into the bus {pre}")
        sys.exit(2)
    try:
        n.bump_pin()
        n.rerun(path_arg=via if case == "A" else real)
        rc = 0
    except node.NodeError as e:
        rc = 1
        print(f"case {case} rerun: {e}")
    ok(f"{case}.1", rc == 0, f"case {case}: the rerun exits 0")
    left = [s for s in node.MM_SKILLS if os.path.lexists(n.config / "skills" / s)]
    ok(f"{case}.2", not left, f"case {case}: mm skill links gone "
       f"(left: {left or 'none'})")
    lk = n.config / "agents" / "lens-skeptic.md"
    want = real / "product" / "lenses" / "skeptic" / "agent.md"
    good = lk.exists() and want.exists() and os.path.samefile(lk, want)
    ok(f"{case}.3", good, f"case {case}: lens-skeptic link resolves to the lens")
    after = node.links(n.config)
    dead = [rel for rel in after if not (n.config / rel).exists()
            and node.inside(node.target_abs(n.config, rel), real)]
    ok(f"{case}.4", not dead, f"case {case}: no dead link into the bus "
       f"(dead: {dead or 'none'})")
sys.exit(1 if fails else 0)
```
