---
scenario: R8.S1, T1.TS2
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-check/mesh-stale.sh, agent-mesh:skills/mesh-post, agent-mesh:skills/mesh-on, agent-mesh:hooks/git-gate.py, agent-mesh:spec/LAYOUT_VERSION, swe-pod:agents/swe-lead.md, swe-pod:templates/records/ledger.md]
fixture: harness/mesh.py
expected_s: 20
heavy: false
env: any
cap_s: 120
risk: at risk: a mesh task no node claims within the bound is never reported, or is resent while its first copy can still be claimed, so two copies run; --lost must name it at the default bound, the withdraw must make it unclaimable, and a withdraw that loses its race to a claim must say TAKEN and leave the claim standing
---

# R8.S1 Unclaimed past the bound

Serves R8 ("The lead SHALL report to the human a mesh task that no node has
claimed within the project's claim bound, default 2700 s, ..., and resend
it, local or mesh, only on their word, with the first copy withdrawn so that
one copy at most ever runs") through R8.S1, and builder suggestion T1.TS2
(a withdraw racing a claim). The part of the risk it covers: the report
(contract 2.6 `--lost`), the withdraw of a task no node holds and both
orders of its race with a claim (contract 2.6 `mesh-withdraw.sh`, PROTOCOL
§6 accept-as-claim), and the lead's rule for what it resends. The behavior
that fails it: a task 2800 s old is not named at the default bound, or one
inside the bound or of another project is; the withdraw leaves the task
claimable, writes more than its status file, or lets a late claim stand
beside it; a withdraw that loses to a claim reports anything but `TAKEN` or
leaves a cancel behind; or the lead's text resends on `TAKEN`.

Expected values: 2800 s > 2700 s, the default bound; 2600 s < 2700 s;
2800 s < 3000 s. Status keys and `progress: withdrawn by its sender` are
contract 2.6's.

## Given

A fixture mesh: a bare origin and clones for the lead's node (`c1d2e3`, the
sender of every task) and a live `linux-server` node (`a1b2c3`), each
registered. All times are the real time at setup, `NOW`, given to every
`--now`. Tasks to `class:linux-server`, each a `task.request` from
`c1d2e3`:

- A, `project: proj:swe-pod`, created `NOW - 2800 s`;
- B, `project: proj:swe-pod`, created `NOW - 2600 s`;
- C, `project: proj:swe-pod`, created `NOW - 2800 s`;
- D, `project: proj:other`, created `NOW - 2800 s`.

## When

The lead's clone runs `mesh-stale.sh --lost --project proj:swe-pod`, then
`mesh-withdraw.sh A`; the `linux-server` node, whose clone saw A before the
withdraw, then claims A by step 4a of the poller prompt and scans. Then the
lead withdraws C while, just before the withdraw's first push, the
`linux-server` node claims C (a `git` wrapper on the withdraw's PATH runs
that claim and then the real git).

## Then

1. `--lost` (default bound) gives exactly the two lines
   `UNCLAIMED <A> class:linux-server: posted 2800 s ago, bound 2700 s` and
   the same for C, in task id order, and exits 0.
2. `--lost --bound 3000` gives no line, exit 0.
3. `mesh-withdraw.sh A` gives exactly `WITHDRAWN <A>`, exit 0; origin's
   `status/<A>.json` has `agent_id: c1d2e3`, `state: cancelled`,
   `accepted` and `updated` equal to `NOW`, and
   `progress: withdrawn by its sender`.
4. The commit that put that status on origin changes that file alone.
5. The node's late claim of A does not stand: it yields (step 4a), and
   origin's status of A is still the withdraw's.
6. The node's scanner (`MESH_CLASS=linux-server`) lists C and not A; and
   `--lost` names A no more.
7. Withdrawing C as the node claims it gives exactly `TAKEN <C>`, exit 1;
   origin's status of C is the node's `accepted`; the lead's clone holds no
   commit that origin lacks, and origin holds no `task.cancel` naming C.
8. `agents/swe-lead.md` runs
   `mesh-stale.sh <REPO> --lost --project proj:<name> --bound <claim_bound_s>`
   and `mesh-withdraw.sh <task id>`, holds the ledger line
   `T<n> withdrawn: unclaimed after <age> s, bound <bound> s; on <handle>'s word`
   (as does `templates/records/ledger.md`), and the paragraph that names
   `TAKEN` says the lead resends nothing.

```python check
import json
import os
import re
import sys
import time

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R8.S1")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
LEAD, NODE = "c1d2e3", "a1b2c3"
T0 = int(time.time())
NOW = mesh.utc(T0)
m = mesh.Mesh(RUN / "fx", AM, SP)
try:
    m.build()
    lc = m.clone("lead")
    nc = m.clone("node")
    m.register(lc, LEAD, "macos-laptop", ["librarian"], NOW)
    m.register(nc, NODE, "linux-server", ["build"], NOW)
    ids = {k: f"20261216T{1000 + i:04d}-0001" for i, k in enumerate("ABCD")}
    ages = {"A": 2800, "B": 2600, "C": 2800, "D": 2800}
    for k, tid in ids.items():
        m.put_task(lc, tid, LEAD, "class:linux-server", mesh.utc(T0 - ages[k]),
                   project="proj:other" if k == "D" else "proj:swe-pod",
                   pod_role="swe.test")
    m.pull(nc)
except mesh.HarnessError as e:
    c.harness(str(e))
A, C = ids["A"], ids["C"]
rc, out = mesh.stale(AM, lc, "--lost", "--project", "proj:swe-pod", "--now",
                     NOW)
want = [f"UNCLAIMED {t} class:linux-server: posted 2800 s ago, bound 2700 s"
        for t in (A, C)]
c.ok(1, rc == 0 and out.splitlines() == want, f"--lost gives {out.splitlines()}"
     f" exit {rc}, want {want} exit 0")
rc, out = mesh.stale(AM, lc, "--lost", "--project", "proj:swe-pod", "--bound",
                     "3000", "--now", NOW)
c.ok(2, rc == 0 and out == "", f"--bound 3000 gives [{out}] exit {rc}")
rc, out, err = mesh.withdraw(m, lc, A, LEAD, NOW)
st = m.origin_file(f"status/{A}.json")
try:
    s = json.loads(st) if st else {}
except ValueError:
    s = {}
good = (s.get("agent_id") == LEAD and s.get("state") == "cancelled"
        and s.get("accepted") == NOW and s.get("updated") == NOW
        and s.get("progress") == "withdrawn by its sender")
c.ok(3, rc == 0 and out == f"WITHDRAWN {A}" and good, f"withdraw A gives "
     f"[{out}] exit {rc}; origin status {s or 'absent'}")
log = m.git(m.origin, "log", "--format=%H", "main", "--", f"status/{A}.json",
            check=False).splitlines()
files = m.git(m.origin, "show", "--name-only", "--format=", log[-1],
              check=False).split() if log else []
c.ok(4, files == [f"status/{A}.json"], f"the withdraw's commit changes {files}")
try:
    late = m.claim(nc, A, NODE, NOW)
except mesh.HarnessError as e:
    c.harness(f"late claim: {e}")
s2 = json.loads(m.origin_file(f"status/{A}.json") or "{}")
c.ok(5, not late["owner"] and s2.get("agent_id") == LEAD
     and s2.get("state") == "cancelled", f"late claim: owner {late['owner']}, "
     f"sync [{late['sync']}]; origin status of A {s2.get('agent_id')} "
     f"{s2.get('state')}")
src, sout = m.scan(nc, "build", NODE, "linux-server")
listed = {k: any(t in ln for ln in sout.splitlines()) for k, t in
          (("A", A), ("C", C))}
rc, out = mesh.stale(AM, lc, "--lost", "--project", "proj:swe-pod", "--now",
                     NOW)
c.ok(6, listed == {"A": False, "C": True} and A not in out, f"scanner exit "
     f"{src} lists {listed}; --lost after the withdraw names A: {A in out}")
m.pull(nc)
shim = mesh.race_shim(m, nc, C, NODE, NOW)
rc, out, err = mesh.withdraw(m, lc, C, LEAD, NOW, path_prefix=shim)
fired = (RUN / "fx" / "shim" / "fired").exists()
rival = checks.read(RUN / "fx" / "shim", "rival.log")
s3 = json.loads(m.origin_file(f"status/{C}.json") or "{}")
m.git(lc, "fetch", "-q", "origin", check=False)
ahead = m.git(lc, "rev-list", "origin/main..HEAD", check=False)
cancels = [p for p in m.origin_files("tasks") if
           f"cancels: {C}" in m.origin_file(p)]
if rc is not None and (not fired or "fail" in rival):
    c.harness(f"the race was not set up (fired {fired}, rival log [{rival}])")
c.ok(7, rc == 1 and out == f"TAKEN {C}" and s3.get("agent_id") == NODE
     and s3.get("state") == "accepted" and not ahead and not cancels,
     f"withdraw C as it is claimed gives [{out}] exit {rc}; origin status "
     f"{s3.get('agent_id')} {s3.get('state')}; lead commits not on origin "
     f"{len(ahead.split())}; cancels naming C {cancels}")
lead = checks.read(SP, "agents/swe-lead.md")
tpl = checks.read(SP, "templates/records/ledger.md")
fl = checks.flat(lead)
lost = ("mesh-stale.sh <REPO> --lost --project proj:<name> --bound "
        "<claim_bound_s>")
lost_ok = bool(re.search(r"mesh-stale\.sh\s+(?:«REPO»|<REPO>|\S+)\s+--lost\s+"
                         r"--project\s+proj:<name>\s+--bound\s+<claim_bound_s>",
                         fl))
line = ("T<n> withdrawn: unclaimed after <age> s, bound <bound> s; on "
        "<handle>'s word")
taken = [p for p in checks.paragraphs(lead) if "TAKEN" in p]
none = [p for p in taken if re.search(r"resends? nothing|no resend|"
                                      r"does not resend|nothing is resent",
                                      checks.flat(p))]
c.ok(8, lost_ok and "mesh-withdraw.sh <task id>" in fl and line in fl
     and line in checks.flat(tpl) and bool(none), f"--lost call {lost_ok}; "
     f"withdraw call {'mesh-withdraw.sh <task id>' in fl}; ledger line in "
     f"lead {line in fl}, in template {line in checks.flat(tpl)}; TAKEN "
     f"paragraphs {len(taken)}, saying it resends nothing {len(none)}")
c.done()
```

## Fails if

- The report misses a task past the bound, or names one inside it or of
  another project.
- A withdrawn task can still be claimed or listed, or the withdraw commits
  more than its status.
- A withdraw that loses to a claim does not say `TAKEN`, or leaves a commit
  or a cancel behind, or the claim does not stand.
- The lead's text lacks the report, the withdraw or the ledger line, or
  resends on `TAKEN`.

## At base

Expected: fail, because at agent-mesh `13d5d5e` `mesh-stale.sh` has no
`--lost` mode (check 1, the first to fail) and there is no
`mesh-withdraw.sh` (checks 3 and 7), and at swe-pod `82a59fe` the lead has
no lost-task rule (check 8).
