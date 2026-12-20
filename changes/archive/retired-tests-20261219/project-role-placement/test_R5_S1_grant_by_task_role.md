---
scenario: R5.S1
mode: script
class: script
deliverables: [agent-mesh:skills/mesh-on/mesh-pod-task.sh, agent-mesh:skills/mesh-on/poller-prompt.md, agent-mesh:spec/PROTOCOL.md, swe-pod:agents]
fixture: harness/mesh.py
expected_s: 3
heavy: false
env: any
cap_s: 60
risk: at risk: a granted build is still refused on a node that lists no pod role, because step 4b3 reads AGENT_ROLES; or a grant still follows the node's roles rather than the task's
---

# R5.S1 A granted build on a node with no pod roles

Serves R5 ("A claiming node SHALL grant git writes to a task by the pod role
the task names, build or doc, and never by the roles its own setup lists")
through R5.S1. The part of the risk it covers: the claiming node's decision
to let a granted task through (contract 2.4, rows 1 and 6 and the last), and
the poller's grant check no longer reading the node's roles. The behavior
that fails it: a `swe.build` or `swe.doc` task with a grant is blocked on a
node with no pod role; a grant with no `pod_role:` passes on a node that
lists `swe.build`; step 4b3 still checks `AGENT_ROLES`; or PROTOCOL §5 still
ties the grant to the node's roles.

Not covered here: the commit and push of the branch itself, which the git
gate's grant governs as before this change.

## Given

Node folders as in R4.S1, with `AGENT_ROLES=geworker`. Tasks with
`project: proj:swe-pod` and
`git_grant: {repo: agent-mesh, branch: change/project-role-placement}`:
one with `pod_role: swe.build`, one with `pod_role: swe.doc`, and one with
no `pod_role:`, on a node whose `AGENT_ROLES` is `swe.build`.

## When

`mesh-pod-task.sh <REPO> <task file>` runs on each; the poller prompt's step
4b3 and PROTOCOL §5 are read.

## Then

1. The build task gives exactly
   `POD swe.build proj:swe-pod swe-pod/agents/swe-build.md`, exit 0.
2. The doc task gives exactly
   `POD swe.doc proj:swe-pod swe-pod/agents/swe-doc.md`, exit 0.
3. The task with no `pod_role:` gives exactly
   `BLOCKED GIT GRANT agent-mesh change/project-role-placement: no pod_role`,
   exit 4, though the node lists `swe.build`.
4. Step 4b3 does not mention `AGENT_ROLES`.
5. PROTOCOL §5 has a paragraph naming `git_grant` that ties it to the task's
   `pod_role`, `swe.build` or `swe.doc`.

```python check
import os
import re
import sys

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R5.S1")
AM, SP, RUN = checks.EXPORT_AM, checks.EXPORT_SP, checks.RUN
G = "git_grant: {repo: agent-mesh, branch: change/project-role-placement}"
for k, role in ((1, "build"), (2, "doc")):
    rc, out, err = mesh.pod_task(RUN, AM, SP, f"n{k}", [
        "project: proj:swe-pod", f"pod_role: swe.{role}", G])
    want = f"POD swe.{role} proj:swe-pod swe-pod/agents/swe-{role}.md"
    c.ok(k, rc == 0 and out == want, f"swe.{role} with a grant gives [{out}] "
         f"exit {rc}, want [{want}] exit 0")
rc, out, err = mesh.pod_task(RUN, AM, SP, "n3", ["project: proj:swe-pod", G],
                             node_roles="swe.build")
want = "BLOCKED GIT GRANT agent-mesh change/project-role-placement: no pod_role"
c.ok(3, rc == 4 and out == want, f"grant with no pod_role gives [{out}] exit "
     f"{rc}, want [{want}] exit 4")
pp = checks.read(AM, "skills/mesh-on/poller-prompt.md")
if not pp:
    c.harness("skills/mesh-on/poller-prompt.md absent from the export")
b3 = checks.step_text(pp, "b3")
c.ok(4, b3 and "AGENT_ROLES" not in b3, "4b3 " + (
    "absent" if not b3 else "mentions AGENT_ROLES: " + str("AGENT_ROLES" in b3)))
proto = checks.read(AM, "spec/PROTOCOL.md")
m = re.search(r"^## 5\..*?(?=^## 6\.)", proto, re.S | re.M)
s5 = m.group(0) if m else ""
tie = [p for p in checks.paragraphs(s5) if "git_grant" in p
       and "pod_role" in p and "swe.build" in p and "swe.doc" in p]
c.ok(5, bool(tie), f"PROTOCOL §5: {len(tie)} paragraph(s) tie git_grant to "
     "the task's pod_role")
c.done()
```

## Fails if

- A granted build or doc task is blocked on a node with no pod role.
- A grant with no `pod_role:` passes because the node lists `swe.build`.
- Step 4b3 or PROTOCOL §5 still makes the grant depend on `AGENT_ROLES`.

## At base

Expected: fail, because at agent-mesh `13d5d5e` there is no
`mesh-pod-task.sh` (check 1, the first to fail), step 4b3 checks that
"this node's AGENT_ROLES holds `swe.build` or `swe.doc`" (check 4), and no
task names a `pod_role` (check 5).
