---
scenario: R4.S2
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-on/mesh-pod-task.sh, agent-mesh:skills/mesh-on/poller-prompt.md, swe-pod:agents]
fixture: harness/mesh.py
expected_s: 3
heavy: false
env: any
cap_s: 60
risk: at risk: a task naming a role that is not one of the seven pod roles runs anyway, or as some other role; it must give FAILED POD ROLE and end failed before any executor
---

# R4.S2 A role that is not a pod role

Serves R4 through R4.S2 ("the task ends `failed` with an error naming the
role, and nothing runs"). The part of the risk it covers: the check of the
value against the seven roles (contract 2.4, row 3) and the poller's
handling of a `FAILED` line. The behavior that fails it: `swe.deploy`, or a
role written without its `swe.` part, is passed on as `POD`, or blocked
rather than failed, or the poller prompt lets a `FAILED` line reach the
project load or an executor.

## Given

A node folder as in R4.S1, and two tasks with `project: proj:swe-pod`: one
with `pod_role: swe.deploy`, one with `pod_role: build`.

## When

`mesh-pod-task.sh <REPO> <task file>` runs on each, and the poller prompt's
step 4b0 is read.

## Then

1. `swe.deploy` gives exactly `FAILED POD ROLE swe.deploy: not a pod role`,
   exit 3.
2. `build` gives exactly `FAILED POD ROLE build: not a pod role`, exit 3.
3. Step 4b0 says a `FAILED` line ends the task `failed` with `error` set,
   and 4b0 comes before the project load (4b2) and the executor start (4d).

```python check
import os
import re
import sys

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R4.S2")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
for k, val in ((1, "swe.deploy"), (2, "build")):
    rc, out, err = mesh.pod_task(RUN, AM, SP, f"n{k}",
                                 ["project: proj:swe-pod", f"pod_role: {val}"])
    want = f"FAILED POD ROLE {val}: not a pod role"
    c.ok(k, rc == 3 and out == want, f"{val} gives [{out}] exit {rc}, want "
         f"[{want}] exit 3")
pp = checks.read(AM, "skills/mesh-on/poller-prompt.md")
if not pp:
    c.harness("skills/mesh-on/poller-prompt.md absent from the export")
b0 = checks.flat(checks.step_text(pp, "b0"))
i0 = checks.step_span(pp, "b0")[0]
i2, i4 = checks.step_span(pp, "b2")[0], checks.step_span(pp, "d")[0]
said = bool("FAILED" in b0 and re.search(r"\bfailed\b", b0) and "error" in b0)
c.ok(3, said and 0 <= i0 < i2 and i0 < i4, f"4b0 at line {i0} (4b2 {i2}, 4d "
     f"{i4}); says FAILED ends the task failed with error: {said}")
c.done()
```

## Fails if

- Either value is passed on, blocked, or given another exit code.
- The poller prompt does not end a `FAILED` task as `failed` before the
  project load and the executor.

## At base

Expected: fail, because at agent-mesh `13d5d5e` there is no
`mesh-pod-task.sh` (check 1, the first to fail) and no step 4b0 (check 3).
