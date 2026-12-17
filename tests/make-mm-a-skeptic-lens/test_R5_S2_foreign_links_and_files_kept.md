---
scenario: R5.S2
mode: script
class: script
deliverables: [agent-mesh:install, agent-mesh:skills, agent-mesh:lenses, agent-mesh:hooks, agent-mesh:bus-skeleton, agent-mesh:templates, agent-mesh:guidance]
fixture: harness/node.py
expected_s: 30
heavy: false
env: macos-laptop
cap_s: 300
risk: at risk: the installer deleting what it did not make; a prune that removes any dead link rather than only one into the bus, that tests "into the bus" by string prefix, that resolves a relative link against the wrong folder, or that removes or rewrites a regular file or folder, destroys the operator's own config
---

# R5.S2 Links and files the installer did not make are left as they were

Serves R5 through R5.S2 and the interface contract (each run removes only
links "directly under `<config dir>/hooks`, `<config dir>/skills` and
`<config dir>/agents` that both point into `<bus>` and resolve to nothing",
and "touches nothing else"). The part of the risk it covers: a pruner that
is too broad. Behaviors that fail it: removing a dead link whose target is
outside the bus; treating `<bus>-old/...` as inside `<bus>` because the
string starts the same; resolving a relative dead link as if it were in the
bus; deleting or editing a regular file or folder in the skills folder.
This guards behavior the base already has, so it passes at the base (T3
brief).

## Given

The fixture node of R5.S1 (`harness/node.py`), installed at the base. After
that install the test adds, each recorded with its raw link text or its
sha256:

- `skills/foreign-dead`: a link to `<scratch>/elsewhere/missing-skill`, which
  does not exist (dead, outside the bus);
- `agents/foreign-dead.md`: a link to
  `<bus>-old/product/lenses/gone/agent.md`, which does not exist (dead,
  outside the bus, its path a string extension of the bus path);
- `hooks/foreign-dead.py`: a relative link `../../nowhere/hook.py`, which
  does not exist (dead; resolved from `hooks/` it lands in `$HOME/nowhere/`,
  outside the bus);
- `foreign-top`: a link at the top of the config dir to
  `<scratch>/elsewhere/top`, which does not exist;
- `skills/notes.txt`: a regular file;
- `skills/my-skill/SKILL.md`: a regular file in a regular folder.

## When

The bus's product pin moves to the commit under test and
`<bus>/product/install/install.sh` runs again with the same flags.

## Then

1. The rerun exits 0.
2. Each of the four links is still a link, with the same raw link text.
3. `skills/notes.txt` and `skills/my-skill/SKILL.md` are still regular
   files (not links) with the same sha256, and `skills/my-skill` is still a
   regular folder.

```python check
import hashlib
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import node  # noqa: E402

RUN = Path(os.environ["RUN_DIR"])
fails = []


def ok(k, cond, msg):
    print(("ok " if cond else "FAIL ") + f"R5.S2.{k}: {msg}")
    if not cond:
        fails.append(k)


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


if not os.environ.get("SWE_POD_REPO"):
    print("harness: --swe-pod is required")
    sys.exit(2)
fx = RUN / "fx"
n = node.Node(fx, Path(os.environ["AM_REPO"]), Path(os.environ["SWE_POD_REPO"]),
              os.environ["AM_REV"])
try:
    n.build()
    n.install_base()
except node.NodeError as e:
    print(f"harness: base install failed: {e}")
    sys.exit(2)
c = n.config
plant = {
    "skills/foreign-dead": str(fx / "elsewhere" / "missing-skill"),
    "agents/foreign-dead.md": str(n.bus) + "-old/product/lenses/gone/agent.md",
    "hooks/foreign-dead.py": "../../nowhere/hook.py",
    "foreign-top": str(fx / "elsewhere" / "top"),
}
for rel, tgt in plant.items():
    (c / rel).parent.mkdir(parents=True, exist_ok=True)
    os.symlink(tgt, c / rel)
    if (c / rel).exists():
        print(f"harness: planted link {rel} resolves; it must be dead")
        sys.exit(2)
    if node.inside(node.target_abs(c, rel), n.bus):
        print(f"harness: planted link {rel} points into the bus")
        sys.exit(2)
(c / "skills" / "notes.txt").write_text("operator notes, not made by the installer\n")
(c / "skills" / "my-skill").mkdir()
(c / "skills" / "my-skill" / "SKILL.md").write_text(
    "---\nname: my-skill\ndescription: an operator's own skill\n---\n")
files = ["skills/notes.txt", "skills/my-skill/SKILL.md"]
sums = {f: sha(c / f) for f in files}
try:
    n.bump_pin()
    n.rerun()
    rc = 0
except node.NodeError as e:
    rc = 1
    print(f"rerun: {e}")
ok(1, rc == 0, "the rerun exits 0")
bad = []
for rel, tgt in plant.items():
    p = c / rel
    if not p.is_symlink():
        bad.append(f"{rel} gone" if not os.path.lexists(p) else f"{rel} not a link")
    elif os.readlink(p) != tgt:
        bad.append(f"{rel} retargeted")
ok(2, not bad, f"the four foreign links are kept as they were ({bad or 'all kept'})")
bad = []
for f in files:
    p = c / f
    if p.is_symlink() or not p.is_file():
        bad.append(f"{f} not a regular file")
    elif sha(p) != sums[f]:
        bad.append(f"{f} changed")
d = c / "skills" / "my-skill"
if d.is_symlink() or not d.is_dir():
    bad.append("skills/my-skill not a regular folder")
ok(3, not bad, f"the regular files and folder are kept ({bad or 'all kept'})")
sys.exit(1 if fails else 0)
```
