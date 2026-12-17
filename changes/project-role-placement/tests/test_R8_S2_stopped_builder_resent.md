---
scenario: R8.S2
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-check/mesh-stale.sh, agent-mesh:skills/mesh-post, agent-mesh:skills/mesh-on, agent-mesh:hooks/git-gate.py, agent-mesh:spec/LAYOUT_VERSION, swe-pod:agents/swe-lead.md, swe-pod:templates/records/ledger.md]
fixture: harness/mesh.py
expected_s: 20
heavy: false
env: any
cap_s: 120
risk: at risk: a build claimed by a node that then stops is never reported, or is resent while the first copy can still run when its node returns; --lost must name it ORPHANED, the withdraw must post a task.cancel naming it to that node's inbox, which its scanner then offers, and the lead's text must resend it as the same builder from the branch head
---

# R8.S2 The builder's node stops mid-task

Serves R8 through R8.S2 ("the resent build counts as the same builder,
starts from the branch head that commit left, and no second copy of the
first task runs if its node comes back"). The part of the risk it covers:
the report of a task whose owner has stopped (contract 2.6 `--lost`), the
withdraw's cancel and its other outcomes (contract 2.6 table), the node
seeing that cancel when it returns, and the lead's resend rule (contract
2.7). The behavior that fails it: the orphan is not named, or a task held
by a polling node is; the withdraw writes the owner's status itself, posts
the cancel anywhere but the owner's inbox, or acts for a sender that is not
the task's; the returning node's scanner does not offer the cancel; the
lead's report names the task again once its cancel is posted; or the lead's
text resends as a new builder or from anywhere but the branch head.

Not covered here: the executor's commit before its node stopped, and the
builder resent: those are the lead's actions, and the test reads its text.

## Given

A fixture mesh: a bare origin and clones for the lead's node (`c1d2e3`, the
sender), a `linux-server` node that has stopped (`d4e5f6`, `last_poll`
10800 s before `NOW` at 900 s), and a live `linux-server` node (`a1b2c3`).
`NOW` is the real time at setup, given to every `--now`. Build tasks to
`class:linux-server`, each from `c1d2e3` with `project: proj:swe-pod`,
`pod_role: swe.build` and a git grant: E, held `running` by `d4e5f6`; F,
held `running` by `a1b2c3`; G, `done` by `a1b2c3`.

## When

The lead's clone runs `mesh-stale.sh --lost --project proj:swe-pod`, then
`mesh-withdraw.sh` on E (as another sender, then as itself), F, G and an id
no task has; then `--lost` again; then the stopped node's scanner runs once,
as it would on its return.

## Then

1. `--lost` gives exactly
   `ORPHANED <E> class:linux-server: running, its node not polling`, and
   nothing for F or G, exit 0.
2. Withdrawing E as `b0b0b0` gives exactly `NOT YOURS <E>`, exit 1, and
   origin is unchanged.
3. Withdrawing F gives exactly `HELD <F>: its node is polling`, exit 1.
4. Withdrawing G gives exactly `ENDED <G> done`, exit 1.
5. Withdrawing an id with no task gives exactly `UNKNOWN <id>`, exit 2.
6. Withdrawing E gives exactly `CANCEL SENT <E>`, exit 0; origin then holds
   one new message, under `tasks/d4e5f6/`, with `type: task.cancel`,
   `cancels: <E>` and `from: c1d2e3`; E's status is still `d4e5f6`'s
   `running`.
7. `--lost` names E no more.
8. The stopped node's scanner (`MESH_CLASS=linux-server`) lists that cancel.
9. `agents/swe-lead.md` holds the ledger line
   `T<n> withdrawn: its node stopped while <state>; on <handle>'s word` (as
   does `templates/records/ledger.md`), and a paragraph saying a resent
   build counts as the same builder, with its fix-round count carried on,
   from the branch head `git ls-remote` shows.

```python check
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R8.S2")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
LEAD, GONE, LIVE = "c1d2e3", "d4e5f6", "a1b2c3"
T0 = int(time.time())
NOW = mesh.utc(T0)
G = "{repo: agent-mesh, branch: change/project-role-placement}"
m = mesh.Mesh(RUN / "fx", AM, SP)
try:
    m.build()
    lc, gc, vc = m.clone("lead"), m.clone("gone"), m.clone("live")
    m.register(lc, LEAD, "macos-laptop", ["librarian"], NOW)
    m.register(gc, GONE, "linux-server", ["build"], mesh.utc(T0 - 10800))
    m.register(vc, LIVE, "linux-server", ["build"], NOW)
    E, F, Gt = (f"20261216T{1100 + i:04d}-0001" for i in range(3))
    for tid in (E, F, Gt):
        m.put_task(lc, tid, LEAD, "class:linux-server", mesh.utc(T0 - 3600),
                   project="proj:swe-pod", pod_role="swe.build", git_grant=G)
    m.pull(gc)
    m.put_status(gc, E, GONE, "running", mesh.utc(T0 - 11000))
    m.pull(vc)
    m.put_status(vc, F, LIVE, "running", mesh.utc(T0 - 600))
    m.put_status(vc, Gt, LIVE, "done", mesh.utc(T0 - 300))
    m.pull(lc)
    m.pull(gc)
except mesh.HarnessError as e:
    c.harness(str(e))
rc, out = mesh.stale(AM, lc, "--lost", "--project", "proj:swe-pod", "--now",
                     NOW)
want = [f"ORPHANED {E} class:linux-server: running, its node not polling"]
c.ok(1, rc == 0 and out.splitlines() == want, f"--lost gives "
     f"{out.splitlines()} exit {rc}, want {want} exit 0")
head0 = m.git(m.origin, "rev-parse", "main")
rc, out, err = mesh.withdraw(m, lc, E, "b0b0b0", NOW)
c.ok(2, rc == 1 and out == f"NOT YOURS {E}" and m.git(
    m.origin, "rev-parse", "main") == head0, f"as another sender: [{out}] "
     f"exit {rc}; origin moved: {m.git(m.origin, 'rev-parse', 'main') != head0}")
for k, tid, wout, wrc in ((3, F, f"HELD {F}: its node is polling", 1),
                          (4, Gt, f"ENDED {Gt} done", 1),
                          (5, "20261216T0900-0009", "UNKNOWN 20261216T0900-0009",
                           2)):
    rc, out, err = mesh.withdraw(m, lc, tid, LEAD, NOW)
    c.ok(k, rc == wrc and out == wout, f"gives [{out}] exit {rc}, want "
         f"[{wout}] exit {wrc}")
before = set(m.origin_files("tasks"))
rc, out, err = mesh.withdraw(m, lc, E, LEAD, NOW)
new = sorted(set(m.origin_files("tasks")) - before)
msg = m.origin_file(new[0]) if len(new) == 1 else ""
fm = dict(ln.split(": ", 1) for ln in msg.split("---")[1].strip().splitlines()
          if ": " in ln) if msg.count("---") >= 2 else {}
se = json.loads(m.origin_file(f"status/{E}.json") or "{}")
good = (len(new) == 1 and new[0].startswith(f"tasks/{GONE}/")
        and fm.get("type") == "task.cancel" and fm.get("cancels") == E
        and fm.get("from") == LEAD)
c.ok(6, rc == 0 and out == f"CANCEL SENT {E}" and good
     and se.get("agent_id") == GONE and se.get("state") == "running",
     f"withdraw E gives [{out}] exit {rc}; new messages {new}, front "
     f"{ {k: fm.get(k) for k in ('type', 'cancels', 'from')} }; status of E "
     f"{se.get('agent_id')} {se.get('state')}")
rc, out = mesh.stale(AM, lc, "--lost", "--project", "proj:swe-pod", "--now",
                     NOW)
c.ok(7, rc == 0 and E not in out, f"--lost after the cancel gives "
     f"{out.splitlines()} exit {rc}")
src, sout = m.scan(gc, "build", GONE, "linux-server")
seen = bool(new) and any(new[0].split("/")[-1] in ln
                         for ln in sout.splitlines())
c.ok(8, seen, f"the returning node's scanner exit {src}, lists the cancel: "
     f"{seen}")
lead = checks.read(SP, "agents/swe-lead.md")
tpl = checks.read(SP, "templates/records/ledger.md")
line = "T<n> withdrawn: its node stopped while <state>; on <handle>'s word"
same = [p for p in checks.paragraphs(lead) if re.search(
    r"same builder", checks.flat(p)) and "ls-remote" in p
    and re.search(r"fix[- ]round", p)]
c.ok(9, line in checks.flat(lead) and line in checks.flat(tpl) and bool(same),
     f"ledger line in lead {line in checks.flat(lead)}, in template "
     f"{line in checks.flat(tpl)}; same-builder paragraphs naming ls-remote "
     f"and the fix-round count {len(same)}")
c.done()
```

## Fails if

- The orphan is not named, or a task held by a live node, or ended, is.
- The withdraw acts for another sender, on a held or ended task, or posts
  its cancel elsewhere than the owner's inbox, or writes the owner's status.
- The report names the task again once its cancel is posted, or the
  returning node is not offered the cancel.
- The lead's text resends as a new builder or not from the branch head.

## At base

Expected: fail, because at agent-mesh `13d5d5e` `mesh-stale.sh` has no
`--lost` mode (check 1, the first to fail) and there is no
`mesh-withdraw.sh` (checks 2 to 6), and at swe-pod `82a59fe` the lead has no
lost-task rule (check 9).
