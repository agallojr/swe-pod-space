---
scenario: R4.S3
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-on/mesh-pod-task.sh, agent-mesh:skills/mesh-on/poller-prompt.md, swe-pod:agents]
fixture: harness/mesh.py
expected_s: 3
heavy: false
env: any
cap_s: 60
risk: at risk: a pod task with no project runs with no space, or one whose role file is not on the node runs without it; each must give BLOCKED POD ROLE, saying why, and end blocked
---

# R4.S3 A pod task with no project

Serves R4 through R4.S3 ("the task ends `blocked`, its status saying a pod
task needs a project"). The part of the risk it covers: the project and
role-file rows of contract 2.4's table, in its order, and the poller's
handling of a `BLOCKED` line. The behavior that fails it: a pod task with no
`project:` is passed on as `POD`, or failed rather than blocked, or blocked
with a reason that does not say it needs a project; a node with no
`swe-pod/agents/swe-build.md` passes the task on; or the poller prompt lets
a `BLOCKED` line reach an executor.

## Given

Node folders as in R4.S1, one of them with no `swe-pod/` at all. Tasks with
`pod_role: swe.build`: one with no `project:` on the node with swe-pod; one
with `project: proj:swe-pod` on the node without it; one with no
`project:` on the node without it.

## When

`mesh-pod-task.sh <REPO> <task file>` runs on each, and the poller prompt's
step 4b0 is read.

## Then

1. No project gives exactly
   `BLOCKED POD ROLE swe.build: a pod task needs a project`, exit 4.
2. No role file gives exactly
   `BLOCKED POD ROLE swe.build: swe-pod/agents/swe-build.md not on this node`,
   exit 4.
3. Both missing gives the project line of check 1, exit 4: the table is
   checked in its order.
4. Step 4b0 says a `BLOCKED` line ends the task `blocked` with `error` set.

```python check
import os
import re
import sys

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R4.S3")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
noproj = "BLOCKED POD ROLE swe.build: a pod task needs a project"
nofile = ("BLOCKED POD ROLE swe.build: swe-pod/agents/swe-build.md not on "
          "this node")
cases = ((1, ["pod_role: swe.build"], True, noproj),
         (2, ["project: proj:swe-pod", "pod_role: swe.build"], False, nofile),
         (3, ["pod_role: swe.build"], False, noproj))
for k, front, has_sp, want in cases:
    rc, out, err = mesh.pod_task(RUN, AM, SP, f"n{k}", front,
                                 with_swe_pod=has_sp)
    c.ok(k, rc == 4 and out == want, f"gives [{out}] exit {rc}, want "
         f"[{want}] exit 4")
pp = checks.read(AM, "skills/mesh-on/poller-prompt.md")
if not pp:
    c.harness("skills/mesh-on/poller-prompt.md absent from the export")
b0 = checks.flat(checks.step_text(pp, "b0"))
said = bool("BLOCKED" in b0 and re.search(r"\bblocked\b", b0) and "error" in b0)
c.ok(4, said, f"4b0 says BLOCKED ends the task blocked with error: {said}")
c.done()
```

## Fails if

- A pod task with no project, or with no role file on the node, is passed
  on, failed, or blocked with another reason.
- The poller prompt does not end a `BLOCKED` task as `blocked`.

## At base

Expected: fail, because at agent-mesh `13d5d5e` there is no
`mesh-pod-task.sh` (check 1, the first to fail) and no step 4b0 (check 4).
