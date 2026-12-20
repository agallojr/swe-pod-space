---
scenario: R5.S2
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-on/mesh-pod-task.sh, agent-mesh:skills/mesh-on/poller-prompt.md, swe-pod:agents]
fixture: harness/mesh.py
expected_s: 3
heavy: false
env: any
cap_s: 60
risk: at risk: a test task carrying a git grant reaches the checkout; it must give BLOCKED GIT GRANT before the checkout step
---

# R5.S2 A grant on a test task

Serves R5 through R5.S2 ("the task ends `blocked` with an error starting
`GIT GRANT`, and no checkout is made"). The part of the risk it covers: the
grant row of contract 2.4 for a role other than build or doc, and where the
poller makes the check. The behavior that fails it: the test task is passed
on as `POD`; the line does not start `BLOCKED GIT GRANT`, so the error does
not start `GIT GRANT`; or 4b0 comes after the checkout (4d starts the
executor that makes it).

## Given

A node folder as in R4.S1, on a node whose `AGENT_ROLES` is `swe.build`, and
a task with `project: proj:swe-pod`, `pod_role: swe.test` and
`git_grant: {repo: agent-mesh, branch: change/project-role-placement}`.

## When

`mesh-pod-task.sh <REPO> <task file>` runs on it, and the poller prompt's
step 4 is read.

## Then

1. It gives exactly `BLOCKED GIT GRANT agent-mesh change/project-role-placement: pod_role swe.test is not swe.build or swe.doc`,
   exit 4, though the node lists `swe.build`.
2. Step 4b0 ends a `BLOCKED` task `blocked` with `error` set (to the line
   less its first word, contract 2.4, so `GIT GRANT ...`), and comes before
   4b3 and 4d.

```python check
import os
import re
import sys

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R5.S2")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
G = "git_grant: {repo: agent-mesh, branch: change/project-role-placement}"
rc, out, err = mesh.pod_task(RUN, AM, SP, "n1", [
    "project: proj:swe-pod", "pod_role: swe.test", G], node_roles="swe.build")
want = ("BLOCKED GIT GRANT agent-mesh change/project-role-placement: pod_role "
        "swe.test is not swe.build or swe.doc")
c.ok(1, rc == 4 and out == want, f"gives [{out}] exit {rc}, want [{want}] "
     "exit 4")
pp = checks.read(AM, "skills/mesh-on/poller-prompt.md")
if not pp:
    c.harness("skills/mesh-on/poller-prompt.md absent from the export")
b0 = checks.flat(checks.step_text(pp, "b0"))
i0 = checks.step_span(pp, "b0")[0]
i3, i4 = checks.step_span(pp, "b3")[0], checks.step_span(pp, "d")[0]
rest = bool("error" in b0 and "BLOCKED" in b0 and re.search(r"\bblocked\b", b0))
c.ok(2, rest and 0 <= i0 < i3 and i0 < i4, f"4b0 at line {i0} (4b3 {i3}, 4d "
     f"{i4}); ends a BLOCKED task blocked with error set: {rest}")
c.done()
```

## Fails if

- The test task is passed on, or blocked with a line that does not start
  `BLOCKED GIT GRANT`.
- The check comes after the checkout.

## At base

Expected: fail, because at agent-mesh `13d5d5e` there is no
`mesh-pod-task.sh` (check 1, the first to fail) and no step 4b0 (check 2).
