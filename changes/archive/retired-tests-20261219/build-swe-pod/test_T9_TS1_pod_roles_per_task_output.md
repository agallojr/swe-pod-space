---
scenario: T9.TS1, T14.TS3
mode: inspect
class: script
deliverables: [agent-mesh:templates/agent-identity.env.template, agent-mesh:docs/operator-manual.md, agent-mesh:README.md, agent-mesh:spec/PROTOCOL.md]
fixture: none
expected_s: 2
heavy: false
env: any
cap_s: 60
---

# T9.TS1 The seven pod roles, named as roles a task names

> Replacement (change `project-role-placement`, T2, as its brief lists):
> the pod roles are now seven (`swe.doc` came with `add-tech-writer-role`)
> and are roles a task names in `pod_role:`, never roles a node lists in
> `AGENT_ROLES`. Reason: that change's spec supersedes build-swe-pod/R7,
> under which a node registered pod roles in its setup and any number of
> nodes held each; its R4 and R6 (contract 2.4, 2.5) move the role to the
> task. The README is still read for a full list only where it has one, as the
> `add-tech-writer-role` replacement ruled, now where it names three or more
> roles (at agent-mesh `13d5d5e` it names two); PROTOCOL is read too, since
> contract 2.5 names its §2 beside the template and the manual. Integrate
> moves this file into `tests/build-swe-pod/`, in place of the old one.

Builder suggestions T9.TS1 and T14.TS3, on build-swe-pod R7 and spec §14
M1, as superseded. The expected values come from project-role-placement's
contract 2.4 (`pod_role: swe.<role>`, one of `swe.spec`, `swe.plan`,
`swe.lead`, `swe.build`, `swe.test`, `swe.review`, `swe.doc`) and 2.5 ("Each
says pod roles come from the task (`pod_role:`), never from a node's
setup. The template's `AGENT_ROLES` example lists no `swe.` role.").

## Given

`templates/agent-identity.env.template`, `docs/operator-manual.md`,
`README.md` and `spec/PROTOCOL.md` exported read-only from agent-mesh at the
sha under test. A paragraph is a run of non-blank lines; a role is read in
the paragraph that names it with the one before and the one after.

## When

```text
The runner exports the deliverables by sha and runs the check below on them. No agent is run.
```

## Then

1. At least one of the four names all seven pod roles.
2. Each of the four that has a pod-role list (names three or more of the
   seven; a rule that names two, such as the git grant's `swe.build` or
   `swe.doc`, is not a list) names all seven.
3. Wherever the template, the manual or the README names a pod role, it
   says there that the role comes from the task: `pod_role` is in the
   paragraph or the one before or after. (PROTOCOL names pod roles in many
   rules of its own, so it is read for checks 1, 2 and 4 only.)
4. No `AGENT_ROLES=` line (commented or not) and no `roles: [...]` line in
   the four lists a `swe.` role, outside a passage that says a node no longer
   holds pod roles (`no longer`, `dropped` or `not a node role` in the
   paragraph or the one before or after).

```python check
TAG = "T9.TS1"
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


ROLES = ["swe.spec", "swe.plan", "swe.lead", "swe.build", "swe.test",
         "swe.review", "swe.doc"]
ONE = re.compile(r"\bswe\.(spec|plan|lead|build|test|review|doc)\b")
FILES = [("identity template", "templates/agent-identity.env.template"),
         ("operator manual", "docs/operator-manual.md"),
         ("README", "README.md"), ("PROTOCOL", "spec/PROTOCOL.md")]
EXEMPT = re.compile(r"no longer|dropped|not a node role|not node roles", re.I)
named, lists, untied, listed = {}, {}, {}, {}
for label, rel in FILES:
    text = doc(rel)
    names = [r for r in ROLES if re.search(re.escape(r) + r"\b", text)]
    named[label] = len(names)
    lists[label] = len(names) < 3 or len(names) == 7
    bl = blocks(text)
    wins = ["\n".join(bl[max(0, i - 1):i + 2]) for i in range(len(bl))]
    if label != "PROTOCOL":
        untied[label] = sum(1 for i, b in enumerate(bl)
                            if ONE.search(b) and "pod_role" not in wins[i])
    bad = 0
    for i, b in enumerate(bl):
        for ln in b.splitlines():
            if (re.search(r"AGENT_ROLES\s*=.*\bswe\.", ln)
                    or re.search(r"\broles:\s*\[[^\]]*\bswe\.", ln)) \
                    and not EXEMPT.search(wins[i]):
                bad += 1
    listed[label] = bad
report(1, any(n == 7 for n in named.values()), "roles named of 7: " +
       ", ".join(f"{k} {v}" for k, v in named.items()))
report(2, all(lists.values()), "a list names all seven: " +
       ", ".join(f"{k} {v}" for k, v in lists.items()))
report(3, not any(untied.values()), "paragraphs naming a pod role with no "
       "pod_role beside them: " + ", ".join(f"{k} {v}"
                                            for k, v in untied.items()))
report(4, not any(listed.values()), "AGENT_ROLES= or roles: lines listing a "
       "swe. role: " + ", ".join(f"{k} {v}" for k, v in listed.items()))
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- No document names all seven roles, or a pod-role list leaves one out.
- A document names a pod role without saying it comes from the task's
  `pod_role`.
- A document lists a pod role in `AGENT_ROLES` or a node's `roles:`.

## At base

Expected: fail, because at agent-mesh `13d5d5e` the template and the
manual describe the pod roles as roles a node registers in `AGENT_ROLES`,
with no `pod_role` beside them (check 3, the first to fail), and the
template's example lists `swe.build,swe.test` in `AGENT_ROLES` (check 4).
Checks 1 and 2 pass at base: the template and the manual already name all
seven.
