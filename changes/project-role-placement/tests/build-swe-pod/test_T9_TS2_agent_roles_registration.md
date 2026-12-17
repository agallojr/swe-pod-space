---
scenario: T9.TS2
mode: inspect
class: script
deliverables: [agent-mesh:templates/agent-identity.env.template, agent-mesh:docs/operator-manual.md]
fixture: none
expected_s: 2
heavy: false
env: any
cap_s: 60
---

# T9.TS2 No pod role is registered in AGENT_ROLES

> Replacement (change `project-role-placement`, T2, as its brief lists):
> the template's default, and every `AGENT_ROLES` example it gives, lists no
> `swe.` role, and the template and the operator manual say that pod roles
> come from the task. Reason: that change's spec supersedes build-swe-pod/R7,
> under which a node registered a pod role by listing it in `AGENT_ROLES`;
> its R6 (contract 2.5) leaves node setup only the non-project roles.
> Integrate moves this file into `tests/build-swe-pod/`, in place of the old
> one.

Builder suggestion T9.TS2, on build-swe-pod R7.S1, as superseded. The
expected values come from project-role-placement's contract 2.5: "PROTOCOL
§2, `templates/agent-identity.env.template` and `docs/operator-manual.md`
name the same non-project roles: `librarian`, `archiver` and
`email-monitor`, ... Each says pod roles come from the task (`pod_role:`),
never from a node's setup. The template's `AGENT_ROLES` example lists no
`swe.` role."

## Given

`templates/agent-identity.env.template` and `docs/operator-manual.md`
exported read-only from agent-mesh at the sha under test. The template's
default is its uncommented `AGENT_ROLES=` line; a comment paragraph is a run
of consecutive `#` lines.

## When

```text
The runner exports the deliverables by sha and runs the check below on them. No agent is run.
```

## Then

1. The template has an uncommented `AGENT_ROLES=` line, and no
   `AGENT_ROLES=` line in it, commented or not, lists a `swe.` role.
2. A comment paragraph of the template that names `AGENT_ROLES` names
   `librarian`, `archiver` and `email-monitor`, and it or the next comment
   paragraph says pod roles come from the task's `pod_role`.
3. A paragraph of the operator manual that names `AGENT_ROLES`, or the one
   after it, says pod roles come from the task's `pod_role`.

```python check
TAG = "T9.TS2"
import os
import re
import sys
from pathlib import Path

EXP = Path(os.environ.get("EXPORT_AGENT_MESH", ""))
OK = []


def report(n, ok: bool, why: str) -> None:
    OK.append(bool(ok))
    print(f"{TAG}.{n} {'pass' if ok else 'fail'} {why}")


def doc(rel: str) -> str:
    p = EXP / rel
    return p.read_text() if p.is_file() else ""


def blocks(text: str) -> list:
    return [b for b in re.split(r"\n\s*\n", text) if b.strip()]


def comment_runs(text: str) -> list:
    out, cur = [], []
    for ln in text.splitlines() + [""]:
        if ln.lstrip().startswith("#"):
            cur.append(ln)
        elif cur:
            out.append("\n".join(cur))
            cur = []
    return out


tpl = doc("templates/agent-identity.env.template")
live = re.findall(r"^\s*(?:export\s+)?AGENT_ROLES\s*=\s*(.*)$", tpl, re.M)
every = re.findall(r"^\s*#?\s*(?:export\s+)?AGENT_ROLES\s*=\s*(.*)$", tpl,
                   re.M)
pods = [v for v in every if re.search(r"\bswe\.", v)]
report(1, bool(live) and not pods, "template " + (
    "absent" if not tpl else f"default {live[:1] or 'missing'}; AGENT_ROLES= "
    f"lines listing a swe. role: {pods or 'none'}"))
com = comment_runs(tpl)
names = [i for i, b in enumerate(com) if "AGENT_ROLES" in b and all(
    re.search(r"\b" + r + r"\b", b) for r in ("librarian", "archiver",
                                              "email-monitor"))]
tied = [i for i in names if "pod_role" in "\n".join(com[i:i + 2])]
report(2, bool(tied), f"template: {len(names)} comment paragraph(s) name "
       f"AGENT_ROLES and the three one-node roles, {len(tied)} say pod roles "
       "come from pod_role")
man = doc("docs/operator-manual.md")
bl = blocks(man)
says = [i for i, b in enumerate(bl) if "AGENT_ROLES" in b
        and "pod_role" in "\n".join(bl[i:i + 2])]
report(3, bool(says), "operator manual " + (
    "absent" if not man else f"{len(says)} AGENT_ROLES paragraph(s) say pod "
    "roles come from pod_role"))
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- The template's default, or any `AGENT_ROLES` example in it, lists a pod
  role.
- The template or the operator manual does not say, where it describes
  `AGENT_ROLES`, that pod roles come from the task.

## At base

Expected: fail, because at agent-mesh `13d5d5e` the template ties
`AGENT_ROLES` to the pod roles a node registers and names no `pod_role`
(check 2, the first to fail, and check 3; check 1 may pass at base).
