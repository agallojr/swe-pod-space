---
scenario: R7.S2
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-check/mesh-stale.sh]
fixture: harness/mesh.py
expected_s: 3
heavy: false
env: any
cap_s: 60
risk: at risk: one live node of two is not seen, so the lead asks the human for nothing or holds a task that could go; mesh-stale.sh --live must give LIVE linux-server 1 and exit 0, with live meaning at most 3 of the node's own heartbeat intervals old, to the s
---

# R7.S2 One of two nodes is live

Serves R7 through R7.S2 ("it posts the task to `linux-server` with no word
to the human"). The part of the risk it covers: the count of live nodes
(contract 2.6) when the class has a stopped node and a live one, and the age
rule at its edge (ruling 2026-12-16T23:04Z: live while the last heartbeat is
at most 3 heartbeat intervals old), each node by its own interval. The
behavior that fails it: the stopped node hides the live one, the count is
wrong, the exit is not 0, or the edge is off by a second.

Expected values: at 900 s, 3 intervals are 2700 s, so a node 2700 s old is
live and one 2701 s old is not; at 300 s, 3 intervals are 900 s, so a node
901 s old is not.

## Given

Bus folders at the fixed time 2026-12-16T12:00:00Z (`--now`):

- A: two `linux-server` nodes, `heartbeat_sec: 900`, one 10800 s old and one
  60 s old.
- B: one `linux-server` node, 900 s, 2700 s old.
- C: one `linux-server` node, 900 s, 2701 s old, and one with
  `heartbeat_sec: 300`, 901 s old.

## When

`mesh-stale.sh <REPO> --live linux-server --now 2026-12-16T12:00:00Z` runs
on each.

## Then

1. A gives exactly `LIVE linux-server 1`, exit 0.
2. B gives exactly `LIVE linux-server 1`, exit 0.
3. C gives exactly `LIVE linux-server 0`, exit 1.

```python check
import os
import sys

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R7.S2")
AM, RUN = checks.EXPORT_AM, checks.RUN
cases = (
    (1, "A", [("a1c0d1", "linux-server", 10800, 900),
              ("a2c0d2", "linux-server", 60, 900)], 1),
    (2, "B", [("a3c0d3", "linux-server", 2700, 900)], 1),
    (3, "C", [("a4c0d4", "linux-server", 2701, 900),
              ("a5c0d5", "linux-server", 901, 300)], 0),
)
for k, name, nodes, n in cases:
    bus = mesh.plain_bus(RUN / f"bus-{name}", nodes)
    rc, out = mesh.stale(AM, bus, "--live", "linux-server", "--now", mesh.NOW)
    want, wrc = f"LIVE linux-server {n}", 0 if n else 1
    c.ok(k, rc == wrc and out == want, f"bus {name} gives [{out}] exit {rc}, "
         f"want [{want}] exit {wrc}")
c.done()
```

## Fails if

- The count or exit status is wrong for any bus, the edge included.

## At base

Expected: fail, because at agent-mesh `13d5d5e` `mesh-stale.sh` has no
`--live` mode (check 1, the first to fail).
