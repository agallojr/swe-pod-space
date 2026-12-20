---
scenario: R7.S1
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-check/mesh-stale.sh, swe-pod:agents/swe-lead.md, swe-pod:PROCESS.md, swe-pod:templates/records/ledger.md]
fixture: harness/mesh.py
expected_s: 3
heavy: false
env: any
cap_s: 60
risk: at risk: the lead posts a mesh task to a class whose only node has stopped, so it waits forever; mesh-stale.sh --live must give LIVE linux-server 0 and exit 1, and the lead's text must post nothing on it and ask the human
---

# R7.S1 The only node of the class has stopped

Serves R7 ("The lead SHALL dispatch a task to the mesh only when at least
one live node of the task's environment class is registered, where live
means its last heartbeat is younger than 3 of its heartbeat intervals")
through R7.S1. The part of the risk it covers: the count the lead acts on
(contract 2.6), and the lead's rule for a count of 0 (contract 2.7). The
behavior that fails it: a node whose last heartbeat was 3 h ago at a 900 s
interval, or one with no heartbeat, is counted live; a live node of another
class is counted; or the lead's text does not stop the post and ask.

Expected values: 3 h is 10800 s, past 3 x 900 s = 2700 s, so the node is
not live; the lead's words are contract 2.7's, exactly.

## Given

A bus folder at the fixed time 2026-12-16T12:00:00Z (`--now`) with three
registrations, each `heartbeat_sec: 900`: a `linux-server` node whose
`last_poll` is 10800 s old, a `linux-server` node with no `last_poll`, and a
`macos-laptop` node whose `last_poll` is 60 s old.

## When

`mesh-stale.sh <REPO> --live linux-server --now 2026-12-16T12:00:00Z` runs;
`agents/swe-lead.md`, `PROCESS.md` and `templates/records/ledger.md` of
swe-pod are read.

## Then

1. It prints exactly `LIVE linux-server 0` and exits 1.
2. `agents/swe-lead.md` and `PROCESS.md` each run
   `mesh-stale.sh <REPO> --live <class>` before a mesh dispatch, and each
   holds the question
   `No live <class> node is registered. Run T<n> local, or wait?`.
3. In `agents/swe-lead.md`, the paragraph with that question says the lead
   posts nothing.
4. `agents/swe-lead.md` and `templates/records/ledger.md` each hold the
   ledger line `T<n> not dispatched: no live <class> node`.

```python check
import os
import re
import sys

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R7.S1")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
bus = mesh.plain_bus(RUN / "bus", [("a1c0d1", "linux-server", 10800, 900),
                                   ("a2c0d2", "linux-server", None, 900),
                                   ("b1c0d1", "macos-laptop", 60, 900)])
rc, out = mesh.stale(AM, bus, "--live", "linux-server", "--now", mesh.NOW)
c.ok(1, rc == 1 and out == "LIVE linux-server 0", f"gives [{out}] exit {rc}, "
     "want [LIVE linux-server 0] exit 1")
lead = checks.read(SP, "agents/swe-lead.md")
proc = checks.read(SP, "PROCESS.md")
ask = "No live <class> node is registered. Run T<n> local, or wait?"
live = re.compile(r"mesh-stale\.sh\s+(?:«REPO»|<REPO>|\S+)\s+--live\s+<class>")
both = {n: bool(live.search(t)) and ask in checks.flat(t)
        for n, t in (("swe-lead.md", lead), ("PROCESS.md", proc))}
c.ok(2, all(both.values()), f"--live call and the question: {both}")
paras = [p for p in checks.paragraphs(lead) if "No live <class> node" in p]
nothing = [p for p in paras if re.search(
    r"posts? nothing|nothing is posted|does not post|no post", checks.flat(p))]
c.ok(3, bool(nothing), f"{len(paras)} paragraph(s) hold the question, "
     f"{len(nothing)} say it posts nothing")
line = "T<n> not dispatched: no live <class> node"
tpl = checks.read(SP, "templates/records/ledger.md")
c.ok(4, line in lead and line in tpl, f"ledger line in swe-lead.md: "
     f"{line in lead}, in the ledger template: {line in tpl}")
c.done()
```

## Fails if

- A stopped node, a node with no heartbeat, or a node of another class is
  counted, or the exit status does not follow the count.
- The lead's text or the ledger template lacks the check, the question or
  the line.

## At base

Expected: fail, because at agent-mesh `13d5d5e` `mesh-stale.sh` has no
`--live` mode (check 1, the first to fail), and swe-pod `82a59fe` has no
live-node rule (checks 2 to 4).
