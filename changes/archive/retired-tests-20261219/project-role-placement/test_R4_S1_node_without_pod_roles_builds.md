---
scenario: R4.S1
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-on/mesh-pod-task.sh, agent-mesh:skills/mesh-on/poller-prompt.md, swe-pod:agents]
fixture: harness/mesh.py
expected_s: 5
heavy: false
env: any
cap_s: 60
risk: at risk: a node whose own roles list no pod role cannot run a pod task; mesh-pod-task.sh must give POD with the build role file for a build task of proj:swe-pod, and step 4b0 must open the executor's prompt with that role file before the space is loaded
---

# R4.S1 A node with no pod roles builds

Serves R4 ("A node SHALL run a pod task as the pod role and for the project
the task names, whether or not its own setup lists any pod role") through
R4.S1. The part of the risk it covers: the decision the claiming node makes
from the task alone (contract 2.4), and where the poller prompt makes it.
The behavior that fails it: the node's own roles still decide, the script
gives anything but the `POD` line for the build task, or the poller prompt
loads the space (4b2) or starts the executor before 4b0 runs, or opens the
executor's prompt with anything but the contract's line.

## Given

A node folder whose `bus/swe-pod/agents/` is swe-pod's `agents/` at the rev
under test, and whose identity file lists `AGENT_ROLES=geworker`, no pod role.
A task in `tasks/classes/linux-server/` with `project: proj:swe-pod` and
`pod_role: swe.build`, and a second task with neither `pod_role:` nor
`git_grant:`.

## When

`skills/mesh-on/mesh-pod-task.sh <REPO> <task file>` runs on each task, and
the poller prompt's step 4 is read.

## Then

1. The build task gives exactly
   `POD swe.build proj:swe-pod swe-pod/agents/swe-build.md`, exit 0
   (contract 2.4, the table's last row).
2. The task with no `pod_role:` gives exactly `NOT POD`, exit 0.
3. The poller prompt's step 4 has a sub-step `b0`, after the claim (`a`) and
   before `b`, and so before the project load (`b2`), the git grant check
   (`b3`) and the executor start (`d`); it runs `mesh-pod-task.sh`.
4. The poller prompt holds the executor prompt's opening line exactly:
   `Read «REPO»/swe-pod/agents/swe-<r>.md before anything else. You run this task as the SWE Pod <r> role, for project <project>.`

```python check
import os
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R4.S1")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
rc, out, err = mesh.pod_task(RUN, AM, SP, "n1",
                             ["project: proj:swe-pod", "pod_role: swe.build"])
want = "POD swe.build proj:swe-pod swe-pod/agents/swe-build.md"
c.ok(1, rc == 0 and out == want, f"build task gives [{out}] exit {rc}, want "
     f"[{want}] exit 0")
rc, out, err = mesh.pod_task(RUN, AM, SP, "n2", ["project: proj:swe-pod"])
c.ok(2, rc == 0 and out == "NOT POD", f"task with no pod_role gives [{out}] "
     f"exit {rc}, want [NOT POD] exit 0")
pp = checks.read(AM, "skills/mesh-on/poller-prompt.md")
if not pp:
    c.harness("skills/mesh-on/poller-prompt.md absent from the export")
spans = {k: checks.step_span(pp, k)[0] for k in ("a", "b0", "b", "b2", "b3",
                                                "d")}
b0 = checks.step_text(pp, "b0")
order = (spans["b0"] > spans["a"] >= 0 and all(
    spans["b0"] < spans[k] for k in ("b", "b2", "b3", "d") if spans[k] >= 0)
    and spans["b2"] >= 0 and spans["d"] >= 0)
c.ok(3, order and "mesh-pod-task.sh" in b0, f"step lines {spans}; b0 runs "
     f"mesh-pod-task.sh: {'mesh-pod-task.sh' in b0}")
line = ("Read «REPO»/swe-pod/agents/swe-<r>.md before anything else. You run "
        "this task as the SWE Pod <r> role, for project <project>.")
c.ok(4, line in checks.flat(pp), "the executor prompt's opening line is "
     "in the poller prompt")
c.done()
```

## Fails if

- The build task gives anything but the `POD` line, or a non-pod task is
  not passed through as `NOT POD`.
- The poller prompt has no 4b0, or puts it after the project load or the
  executor start, or does not open the executor's prompt with the role line.

## At base

Expected: fail, because at agent-mesh `13d5d5e` there is no
`mesh-pod-task.sh` (check 1, the first to fail) and the poller prompt has no
step 4b0 (check 3).
