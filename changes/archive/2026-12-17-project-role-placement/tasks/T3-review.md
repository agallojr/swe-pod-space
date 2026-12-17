---
task: T3
diff: agent-mesh 13d5d5e..8c6dd11
diff: swe-pod 82a59fe..f0b1a43
verdict: fix
---

## Spec compliance
- missing: R1.S2's "naming the entry". `check.sh` refuses a placement
  that names a machine with `REFUSED <file>: profile line <n>`. Contract
  2.1 writes the placement as one flow-style line, so the refusal names
  neither the entry (`build`) nor its value. C3's green output,
  `REFUSED a/pod.yaml: profile line 1`, shows this. An agent id in the
  entry is refused the same way: I re-ran C3 with `build: a1b2c3`, a
  registered agent id. R8's "one copy at most" is open after
  `CANCEL SENT`: see the first finding.
- extra: none outside `touches:` except the PROCESS.md §3 step 2 and
  swe-lead.md "Relaying the spec" edits, which the 2026-12-16T22:55Z
  ruling covers. They are needed: after R6, a spec round posted to
  `role:swe.spec` would wait in a queue no node scans.
- misread: none in the scripts. Every row of 2.4's and 2.6's tables
  matches the code and its unit test. The builder's open choices (Concerns)
  hold up: the whole `--to` value in the class error; an owner with no
  `agents/` record counted as not polling, the same in `mesh-stale.sh` and
  `mesh-withdraw.sh`; `PUSH FAILED`, exit 3, with the local commit taken
  back; `--dry-run` writes nothing; `mesh-stale.sh`'s extra usage errors;
  and `swe.doc` added to `mesh-load`'s `--write-code`, which matches
  2.4's grant rule.
- requirements, read against the diff: R1.S1 and R1.S3 (§11 and
  swe-lead's Placement give the dispatch line and the missing-entry
  message), R2.S1 and R2.S2 (§4, swe-plan step 2.5, the plan template;
  both "for now" sentences are gone), R3 (class queue scanned only when
  `MESH_CLASS` is a valid class; claim by step 4a's accept-as-claim and
  yield), R4 and R5 (step 4b0 before 4b, the executor line exactly as
  written, the 4b3 `AGENT_ROLES` bullet gone; the git gate and
  `check-ready.sh` read no pod role), R6 (`mesh-roles.sh` in register,
  scanner and start report), R7.S1 to R7.S3, and R8.S1 hold.
- rulings: the 22:12Z bash 3.2 ruling holds. Every new script is bash 3.2
  with explicit character lists, and `check.sh` stays POSIX sh. Under the
  22:23Z ruling, see the third finding: rebasing onto main adds a gap that
  no merge conflict shows. The 22:55Z rulings on the diagram and the
  scanner flake stand. Swe-pod `spec-process.d2` still says "role queue
  swe.role".
- Q1, judged: PROTOCOL §2, §4.1, §4.3, §5 and §6, the identity template,
  the operator manual, README, INSTALL, `install.sh --roles`,
  agent-operating, the mesh-on, mesh-post, mesh-check and mesh-load skills,
  and in swe-pod PROCESS.md §1, §4, §10 and §11, swe-lead, swe-plan, the
  plan, ledger and pod.yaml templates, the swe-pod skill and README. All of
  them state the same rules the same way: where pod roles run, that a task
  names its role in `pod_role:`, the same non-project roles (one node
  each, or any number), the grant checked by the task's `pod_role`, the
  live-node check and the 2700 s claim bound. The one difference is in
  the live-node rule. PROCESS and swe-lead say "younger than 3 intervals",
  while PROTOCOL, `mesh-stale.sh` and mesh-check say "at most 3 intervals
  old". They differ only at exactly 3 intervals, so I found no
  disagreement of Important severity. SPEC.md §7 still describes the old
  role-queue dispatch, with the change note below it, as SPEC.md does for
  every superseded rule and as C10 asks.
- Q2, re-run at both heads: the C7 grep, both repos without `tests/`,
  gives no hit. No other line or paragraph tells a node to list a `swe.`
  role.
- size: well past the small guide (two repos, 36 files, a protocol change,
  8 requirements), as the spec's Open calls already record.

## Quality
- structure: the new scripts follow their neighbours: the same `fmv` and
  `jv` readers, usage exit 2, the gitlink lift around pulls, and commits
  only through `mesh-commit.sh` with a pathspec. Step 4b0 sits where 2.4
  puts it and blocks before any space load, checkout or executor.
- error handling: `mesh-withdraw.sh` takes back its local commit on every
  failed push and reads origin before it answers. A `mesh-commit.sh`
  refusal removes the file it wrote. `mesh-stale.sh` refuses malformed
  modes and values.
- tests: each new or changed file checks real behaviour on a fixture bus:
  output lines and exit codes, the commit's paths, origin's state, and the
  scanner listing or not listing the task. They do not check wording. I
  re-ran all seven alone at 8c6dd11: roles 15 ok in 0 s, pod_task 25 ok in
  2 s, scan_class 24 ok in 12 s, stale 38 ok in 9 s, post_scope 62 ok in
  13 s, withdraw 54 ok in 43 s, register 53 ok in 27 s, all 0 FAIL. This
  matches the report.
- not-at-risk scenarios: R2.S1 and R2.S2 are exercised by C1's text
  checks, R6.S1 by `test_mesh_roles.sh`, `test_mesh_register.sh` and
  `test_mesh_scan_class.sh`, and R6.S2 by C7.
- test suggestions:
  - T1.TS1: covered as far as one scanner goes. The class queue uses
    `claimable` unchanged, and the single claim rests on step 4a, which
    is the same for both queue kinds. No unit test runs two scanners; that
    is T2's R3.S1 test.
  - T1.TS2: covered. The lost race (`TAKEN`, no local commit, nothing
    staged, origin keeps the other claim) runs through a pre-push hook.
    The push-failed path with no other status on origin has no unit case.
    Read at lines 185 to 207, it is correct.
  - T1.TS3: not covered by a unit test. Re-running C3 with a registered
    agent id as the build entry refuses it, so the rule holds. It names
    only the line, as in the first finding of Spec compliance.

## Findings
- Important agent-mesh/skills/mesh-check/mesh-stale.sh:231 After `CANCEL SENT`, the withdrawn task keeps its `accepted` or `running` status under a node that is not polling. So `--lost` names it `ORPHANED` on every cycle, and forever if that node never returns. swe-lead.md:436 and PROCESS.md:1490 tell the human each line, then withdraw again on their word (a second `task.cancel`, `CANCEL SENT` again) and resend again. Two resent copies of one task can then run, against R8's "one copy at most ever runs". Fix: have `--lost` skip a task that a `task.cancel` from its sender already names, or have the lead skip a task its ledger shows withdrawn.
- Important agent-mesh/skills/space-librarian/check.sh:268 R1.S2 asks the librarian to refuse a placement that names a machine "naming the entry". The refusal names only `profile line <n>`, and 2.1's placement is one flow-style line (swe-pod/PROCESS.md:53, templates/space/pod.yaml:9, skills/swe-pod/SKILL.md:552), so line 1 does not tell the human which role names a machine. Fix: write `placement:` as a block, one role per line, in those three places, so the line number names the entry and `check.sh` never echoes a private value. That changes contract 2.1's form, so the lead rules on it first.
- Important agent-mesh/skills/mesh-archive/mesh-archive.sh:164 This file is on origin/main, not on this branch. Its sweep globs `tasks/roles/*/*.md` and `tasks/*/*.md`, which never reach `tasks/classes/<class>/*.md`. After the rebase at integrate that the 22:23Z ruling plans, finished class-queue tasks are never archived, and PROTOCOL §3's "Its messages are task messages for retention (§9)" (spec/PROTOCOL.md:107) is false. No merge conflict will flag it. Fix: at the rebase, add `tasks/classes/*/*.md` to the sweep, with a unit case.
