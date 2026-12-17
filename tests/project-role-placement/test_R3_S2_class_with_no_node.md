---
scenario: R3.S2
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-post, agent-mesh:skills/mesh-on, agent-mesh:skills/mesh-check/mesh-stale.sh, agent-mesh:hooks/git-gate.py, agent-mesh:spec/LAYOUT_VERSION]
fixture: harness/mesh.py
expected_s: 10
heavy: false
env: any
cap_s: 120
risk: at risk: a task posted to a class no registered node has is taken by a node of another class, or leaves its queue
---

# R3.S2 No node of the class

Serves R3 through R3.S2 ("no node claims it, and it stays in its queue").
The part of the risk it covers: the class queue is read only by nodes of
that class (contract 2.3), shown beside a task of a class the nodes have,
which the right scanner does list, so that a scanner that reads no class
queue at all does not pass. The behavior that fails it: the `hpc-login`
post lands outside `tasks/classes/hpc-login/`; a node of another class
lists it; the `linux-server` task is not listed by its node; or the task
gains a status or leaves its path.

## Given

A fixture mesh: a bare origin and clones for the lead's node (`c1d2e3`,
`macos-laptop`), a `linux-server` node (`a1b2c3`) and a `macos-laptop` node
(`e7f8a9`), each registered and live. No node is of class `hpc-login`.

## When

The lead's clone posts one task with `--to class:hpc-login` and one with
`--to class:linux-server`; each worker node's scanner runs once with
`MESH_CLASS` set to its class; `mesh-stale.sh --live hpc-login` runs.

## Then

1. The `hpc-login` post exits 0 and its message is on origin at
   `tasks/classes/hpc-login/<id>-<slug>.md`, with `to: class:hpc-login`.
2. The `linux-server` scanner lists the `linux-server` task and not the
   `hpc-login` one; the `macos-laptop` scanner lists neither. Each task is
   matched in a scanner's output by its file path on origin, not by its id.
3. Origin has no `status/<id>.json` for the `hpc-login` task, and its
   message is still at its path.
4. `--live hpc-login` gives exactly `LIVE hpc-login 0`, exit 1.

```python check
import os
import sys
import time

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R3.S2")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
LEAD, L1, MAC = "c1d2e3", "a1b2c3", "e7f8a9"
NOW = mesh.utc(time.time())
m = mesh.Mesh(RUN / "fx", AM, SP)
try:
    m.build()
    cl = {n: m.clone(n) for n in ("lead", "l1", "mac")}
    m.register(cl["lead"], LEAD, "macos-laptop", ["librarian"], NOW)
    m.register(cl["l1"], L1, "linux-server", ["build"], NOW)
    m.register(cl["mac"], MAC, "macos-laptop", ["build"], NOW)
except mesh.HarnessError as e:
    c.harness(str(e))
got = {}
for cls, title in (("hpc-login", "probe-hpc"), ("linux-server", "probe-ls")):
    rc, out, err = mesh.post(m, cl["lead"], LEAD, f"class:{cls}", title)
    files = [p for p in m.origin_files(f"tasks/classes/{cls}")
             if p.endswith(f"-{title}.md")]
    fm = mesh.front(m.origin_file(files[0])) if len(files) == 1 else {}
    got[cls] = (rc, files, fm)
rc, files, fm = got["hpc-login"]
hid = fm.get("id")
c.ok(1, rc == 0 and len(files) == 1 and fm.get("to") == "class:hpc-login",
     f"hpc-login post: exit {rc}, files {files}, to {fm.get('to')}")
hpath = files[0] if len(files) == 1 else None
lfiles = got["linux-server"][1]
lpath = lfiles[0] if len(lfiles) == 1 else None
s1, o1 = m.scan(cl["l1"], "build", L1, "linux-server")
s2, o2 = m.scan(cl["mac"], "build", MAC, "macos-laptop")
seen = {"l1": [p for p in (hpath, lpath) if p and p in o1],
        "mac": [p for p in (hpath, lpath) if p and p in o2]}
c.ok(2, bool(hpath and lpath) and seen == {"l1": [lpath], "mac": []},
     f"scanners list {seen} (hpc-login {hpath}, linux-server {lpath})")
still = bool(files) and m.origin_file(files[0]) != ""
c.ok(3, bool(hid) and not m.origin_file(f"status/{hid}.json") and still,
     f"hpc-login task: status on origin "
     f"{bool(hid and m.origin_file(f'status/{hid}.json'))}, still queued "
     f"{still}")
rc, out = mesh.stale(AM, cl["lead"], "--live", "hpc-login")
c.ok(4, rc == 1 and out == "LIVE hpc-login 0", f"--live hpc-login gives "
     f"[{out}] exit {rc}")
c.done()
```

## Fails if

- The post lands outside `tasks/classes/hpc-login/`.
- A node lists the `hpc-login` task, or the `linux-server` node misses its
  own class's task.
- The task gains a status or leaves its queue, or the class counts a live
  node.

## At base

Expected: fail, because at agent-mesh `13d5d5e` `mesh-post.sh` has no
`class:` target (check 1, the first to fail), the scanner reads no class
queue (check 2) and `mesh-stale.sh` has no `--live` mode (check 4).

## Correction

On the lead's ruling filed 2026-12-17T01:25Z, check 2 matches each posted
task by its file path on origin, not by its id: two `mesh-post.sh` calls in
one minute to two queues can give one id, a gap older than this change that
this test does not test. No expected value moved.
