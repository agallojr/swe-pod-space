---
scenario: R5.S1
mode: script
class: script
deliverables: [agent-mesh:install, agent-mesh:skills, agent-mesh:lenses, agent-mesh:hooks, agent-mesh:bus-skeleton, agent-mesh:templates, agent-mesh:guidance]
fixture: harness/node.py
expected_s: 30
heavy: false
env: macos-laptop
cap_s: 300
risk: at risk: retired links left behind, or live links broken, on upgrade; an installer rerun that leaves the mm, mm-on and mm-off skill links dead, makes no lens-skeptic link, or prunes or breaks a link it made that still has a target, leaves the node's config pointing at nothing or missing a live skill
---

# R5.S1 Upgrading node: the mm links go, lens-skeptic comes, the rest resolve

Serves R5 ("Re-running the installer SHALL leave no link in the node's
Claude Code config directory that points into the bus at a file or folder
that no longer exists") through R5.S1. The part of the risk it covers: on a
node installed before the change, a rerun after the pin moves must remove
the three retired skill links, add the `skeptic` lens link
(`<config dir>/agents/lens-skeptic.md` ->
`<bus>/product/lenses/skeptic/agent.md`, interface contract), and leave
every other link it made in place and resolving. The behavior that fails
it: the rerun keeps dead links, prunes a live one, or never links the new
lens.

## Given

A fixture node built by `harness/node.py` under a scratch root, with no
network: local bare repos for the bus (empty), core, lore and scratch
(empty), a bare agent-mesh whose `main` is the base `13d5d5e` and which
also holds the commit under test, and a bare swe-pod. `HOME` and the Claude
Code config dir (`$HOME/.claude`, given as `CLAUDE_CONFIG_DIR`) are inside
the scratch root. The node is installed at the base by
`install/install.sh --bus <file url> --path <bus> --yes ...` from a clone
of the bare agent-mesh, which starts a new mesh. After that install the
config dir holds links `skills/mm`, `skills/mm-on` and `skills/mm-off` into
`<bus>/product/skills/` (checked as a precondition: if they are absent the
fixture is not the scenario's node, and the run is a harness error).

## When

The bus's product pin moves to the commit under test (fetched into
`<bus>/product`, checked out, committed in the bus and pushed to the bare
bus), and `<bus>/product/install/install.sh` runs again with the same
flags.

## Then

1. The rerun exits 0.
2. None of `skills/mm`, `skills/mm-on`, `skills/mm-off` exists in the config
   dir, as a link or otherwise.
3. `agents/lens-skeptic.md` is a link, it resolves, and it resolves to the
   same file as `<bus>/product/lenses/skeptic/agent.md`.
4. Every link the base install made, other than the three mm skill links
   and any link to a retired mm hook (`mm-qa-gate`), still exists after the
   rerun and resolves.
5. No link anywhere under the config dir points into the bus (compared as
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
    print(("ok " if cond else "FAIL ") + f"R5.S1.{k}: {msg}")
    if not cond:
        fails.append(k)


if not os.environ.get("SWE_POD_REPO"):
    print("harness: --swe-pod is required")
    sys.exit(2)
n = node.Node(RUN / "fx", Path(os.environ["AM_REPO"]),
              Path(os.environ["SWE_POD_REPO"]), os.environ["AM_REV"])
try:
    n.build()
    n.install_base()
except node.NodeError as e:
    print(f"harness: base install failed: {e}")
    sys.exit(2)
before = node.links(n.config)
pre = [s for s in node.MM_SKILLS if f"skills/{s}" in before
       and node.inside(node.target_abs(n.config, f"skills/{s}"), n.bus)]
if len(pre) != 3:
    print(f"harness: precondition: base install made mm links {pre}, want all 3")
    sys.exit(2)
try:
    n.bump_pin()
    n.rerun()
    rc = 0
except node.NodeError as e:
    rc = 1
    print(f"rerun: {e}")
ok(1, rc == 0, "the rerun exits 0")
after = node.links(n.config)
left = [s for s in node.MM_SKILLS if os.path.lexists(n.config / "skills" / s)]
ok(2, not left, f"mm skill links gone (left: {left or 'none'})")
lk = n.config / "agents" / "lens-skeptic.md"
want = n.bus / "product" / "lenses" / "skeptic" / "agent.md"
good = (lk.is_symlink() and lk.exists() and want.exists()
        and os.path.samefile(lk, want))
ok(3, good, "agents/lens-skeptic.md links to <bus>/product/lenses/skeptic/agent.md"
   + ("" if good else f" (is_symlink={lk.is_symlink()}, exists={lk.exists()},"
      f" target exists={want.exists()})"))
retired = {f"skills/{s}" for s in node.MM_SKILLS}
lost = []
for rel, tgt in before.items():
    if rel in retired or node.RETIRED_HOOK in tgt:
        continue
    if not (os.path.lexists(n.config / rel) and (n.config / rel).exists()):
        lost.append(rel)
ok(4, not lost, f"every other base link still resolves (broken or gone: "
   f"{lost or 'none'}; {len(before)} links at base)")
dead = [rel for rel in after
        if not (n.config / rel).exists()
        and node.inside(node.target_abs(n.config, rel), n.bus)]
ok(5, not dead, f"no dead link into the bus (dead: {dead or 'none'})")
sys.exit(1 if fails else 0)
```
