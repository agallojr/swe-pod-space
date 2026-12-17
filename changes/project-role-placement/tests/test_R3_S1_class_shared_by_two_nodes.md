---
scenario: R3.S1, T1.TS1
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-post, agent-mesh:skills/mesh-on, agent-mesh:hooks/git-gate.py, agent-mesh:spec/LAYOUT_VERSION]
fixture: harness/mesh.py
expected_s: 20
heavy: false
env: any
cap_s: 180
risk: at risk: a task posted to an environment class is not seen by the nodes of that class, is seen by a node of another class, or is claimed by two nodes at once and runs twice
---

# R3.S1 Two nodes of the class share the work

Serves R3 ("A task addressed to an environment class SHALL be claimed by
exactly one node, and only by a node of that class") through R3.S1, and
builder suggestion T1.TS1 (two live nodes of one class polling at the same
moment). The part of the risk it covers: the class address end to end
through the scripts (contract 2.3: the post, the scan of
`tasks/classes/$MESH_CLASS/`), and the claim of each task by the poller's
step 4a run by both nodes at once against one origin (PROTOCOL §6,
accept-as-claim). The behavior that fails it: the post lands anywhere but
`tasks/classes/linux-server/`, a bad class is written, a `linux-server`
scanner misses a task, the `macos-laptop` one or a scanner with no class
lists one, or both nodes come away owning a task.

## Given

A fixture mesh: a bare origin and clones for the lead's node (`c1d2e3`,
`macos-laptop`), two `linux-server` nodes (`a1b2c3`, `b4c5d6`) and a
`macos-laptop` node (`e7f8a9`), each registered, live, with roles
`[build]` (the lead's `[librarian]`).

## When

The lead's clone posts two tasks with
`mesh-post.sh --type task.request --to class:linux-server`, and tries one to
`class:Linux_Server`. Each node's scanner runs once with `MESH_CLASS` set to
its class, and one `linux-server` scanner runs with `MESH_CLASS` unset. Then
for each task the two `linux-server` nodes run step 4a at the same moment,
each yielding on `PUSH FAILED` as 4a says.

## Then

1. Each post exits 0 and its message is on origin at
   `tasks/classes/linux-server/<id>-<slug>.md`, with `to: class:linux-server`;
   the two ids differ.
2. The bad class exits 1, prints
   `mesh-post: invalid class target: <value>` (the value with or without
   `class:`), and origin and the clone's work tree are unchanged.
3. Both `linux-server` scanners list both tasks; the `macos-laptop` scanner
   and the scanner with no class list neither.
4. For each task exactly one node comes away owning it; origin's status
   names that node, `accepted`; the other node holds no commit origin
   lacks.

```python check
import json
import os
import sys
import threading
import time

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R3.S1")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
LEAD, L1, L2, MAC = "c1d2e3", "a1b2c3", "b4c5d6", "e7f8a9"
NOW = mesh.utc(time.time())
m = mesh.Mesh(RUN / "fx", AM, SP)
try:
    m.build()
    cl = {n: m.clone(n) for n in ("lead", "l1", "l2", "mac")}
    m.register(cl["lead"], LEAD, "macos-laptop", ["librarian"], NOW)
    m.register(cl["l1"], L1, "linux-server", ["build"], NOW)
    m.register(cl["l2"], L2, "linux-server", ["build"], NOW)
    m.register(cl["mac"], MAC, "macos-laptop", ["build"], NOW)
except mesh.HarnessError as e:
    c.harness(str(e))
posted = []
for title in ("probe-one", "probe-two"):
    rc, out, err = mesh.post(m, cl["lead"], LEAD, "class:linux-server", title)
    files = [p for p in m.origin_files("tasks/classes/linux-server")
             if p.endswith(f"-{title}.md")]
    fm = mesh.front(m.origin_file(files[0])) if len(files) == 1 else {}
    posted.append((rc, files, fm))
ids = [fm.get("id") for _, _, fm in posted]
good = all(rc == 0 and len(f) == 1 and fm.get("to") == "class:linux-server"
           for rc, f, fm in posted) and len(set(ids)) == 2
c.ok(1, good, "posts: " + "; ".join(
    f"exit {rc}, files {f}, to {fm.get('to')}" for rc, f, fm in posted))
head0 = m.git(m.origin, "rev-parse", "main")
rc, out, err = mesh.post(m, cl["lead"], LEAD, "class:Linux_Server", "bad")
said = any(f"mesh-post: invalid class target: {v}" in (out + "\n" + err)
           for v in ("class:Linux_Server", "Linux_Server"))
dirty = m.git(cl["lead"], "status", "--porcelain", check=False)
c.ok(2, rc == 1 and said and m.git(m.origin, "rev-parse", "main") == head0
     and not dirty, f"bad class: exit {rc}, message {said}, origin moved "
     f"{m.git(m.origin, 'rev-parse', 'main') != head0}, work tree "
     f"[{dirty}]")
lists = {}
for name, aid, cls in (("l1", L1, "linux-server"), ("l2", L2, "linux-server"),
                       ("mac", MAC, "macos-laptop"), ("l1", L1, None)):
    src, sout = m.scan(cl[name], "build", aid, cls)
    lists[f"{name}/{cls}"] = [t for t in ids if t and t in sout]
want = {"l1/linux-server": ids, "l2/linux-server": ids,
        "mac/macos-laptop": [], "l1/None": []}
c.ok(3, all(ids) and lists == want, f"scanners list {lists}")
owners = {}
for tid in ids:
    if not tid:
        continue
    for n in ("l1", "l2"):
        m.pull(cl[n])
    res = {}

    def go(n, aid):
        res[n] = m.claim(cl[n], tid, aid, NOW)
    ts = [threading.Thread(target=go, args=(n, a))
          for n, a in (("l1", L1), ("l2", L2))]
    for t in ts:
        t.start()
    for t in ts:
        t.join()
    st = json.loads(m.origin_file(f"status/{tid}.json") or "{}")
    own = [n for n in ("l1", "l2") if res.get(n, {}).get("owner")]
    ahead = {n: m.git(cl[n], "rev-list", "origin/main..HEAD", check=False)
             for n in ("l1", "l2") if n not in own}
    aid = {"l1": L1, "l2": L2}.get(own[0]) if len(own) == 1 else None
    owners[tid] = (own, st.get("agent_id"), st.get("state"),
                   {n: bool(v) for n, v in ahead.items()})
    ok = (len(own) == 1 and st.get("agent_id") == aid
          and st.get("state") == "accepted" and not any(ahead.values()))
    c.ok(4, ok, f"task {tid}: owners {own}, origin status {st.get('agent_id')}"
         f" {st.get('state')}, loser commits not on origin "
         f"{[n for n, v in ahead.items() if v]}; syncs "
         f"{ {n: r.get('sync') for n, r in res.items()} }")
if not all(ids):
    c.ok(4, False, "no task was posted to claim")
c.done()
```

## Fails if

- A post lands outside `tasks/classes/linux-server/`, or a bad class is
  written.
- A `linux-server` scanner misses a task, or another scanner lists one.
- A task ends with two owners, none, or a status that names neither.

## At base

Expected: fail, because at agent-mesh `13d5d5e` `mesh-post.sh` has no
`class:` target (check 1, the first to fail) and the scanner reads no
`MESH_CLASS` (check 3).
