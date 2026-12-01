# add-tech-writer-role: final report

- change: add-tech-writer-role
- spec: changes/add-tech-writer-role/spec.md
- latest evidence: ev-20261201T2005Z

## Scenarios
| Scenario | Test | Result | Evidence id |
|---|---|---|---|
| R1.S1 | T1 done-when (C1) | pass | ev-20261201T2005Z |
| R2.S1 | test_R2_S1_medium_user_visible_gets_doc_task | pass | ev-20261201T2005Z |
| R2.S2 | test_R2_S2_small_gets_no_writer | pass | ev-20261201T2005Z |
| R2.S3 | test_R2_S3_medium_internal_only_no_writer | pass | ev-20261201T2005Z |
| R3.S1 | T1 done-when (C3) | pass | ev-20261201T2005Z |
| R4.S1 | test_R4_S1_medium_no_manual_reported | pass | ev-20261201T2005Z |
| R4.S2 | test_R4_S2_large_no_manual_created | pass | ev-20261201T2005Z |
| R5.S1 | T1 done-when (C5) | pass | ev-20261201T2005Z |
| R6.S1 | test_R6_S1_tone_rules_in_role_file | pass | ev-20261201T2005Z |
| R7.S1 | T1 done-when (C7) | pass | ev-20261201T2005Z |
| R8.S1 | T1 done-when (C8) | pass | ev-20261201T2005Z |
| R9.S1 | T1 done-when (C9) | pass | ev-20261201T2005Z |
| R10.S1 | T1 done-when (C10) | pass | ev-20261201T2005Z |
| R10.S2 | T1 done-when (C11) | pass | ev-20261201T2005Z |
| Q1 | whole-change review T3, re-review of fix round 1 | pass | ev-20261201T2005Z |

## Rulings

- 2026-12-01T18:35Z Ruling: T1 is one build task over two repos, swe-pod and agent-mesh; why: the agent-mesh part is the role listings in three files, too small for a task of its own, and a small plan has one build task; cost if wrong: one review covers two repos
- 2026-12-01T18:51Z Ruling: the agent-mesh base moves from 529f3f0 to 0b79778, on the operator's word to push the README rewrite to main before branching; the plan's base line and T1's step say so; why: the branch then starts from the operator's README; cost if wrong: none known
- 2026-12-01T19:21Z Ruling: merge to main in depends order (agent-mesh, then swe-pod) as soon as verify is green and T3 has no open Critical or Important finding, on the operator's word given ahead ("we are going to merge to main, then I will execute a remote test"); at most one fix round, findings left after it parked by ruling; why: the operator's remote test on a mesh node is the end-to-end check and reads swe-pod on main; cost if wrong: a wording finding reaches main unfixed
- 2026-12-01T19:33Z Ruling: T1's touches gain agent-mesh templates/agent-identity.env.template, install/check-ready.sh (POD_ROLES) and the operator manual's six-roles line that describes it, and swe-pod skills/swe-pod/status-format.md, templates/records/report.md and templates/space/standards.md; T1 resumes with the same builder; why: each lists the pod roles or the task states, which R10 and the doc task's place in the flow cover, and C10 fails without the first; cost if wrong: a few more lines in the diff to review
- 2026-12-01T19:33Z Ruling: agent-mesh's test_mesh_scan_workers.sh timing failure is not this change's: it fails the same from the shared checkout and passes from exports of base and head, and T1 touched only Markdown; cost if wrong: none to this change
- 2026-12-01T19:38Z Ruling: the fix takes both of T3's options: one done rule, "done once reported; its docs close with the whole-change review", in PROCESS.md §4, agents/swe-plan.md, templates/records/plan.md, SKILL.md and status-format.md, and agents/swe-lead.md's ready rule worded as PROCESS.md §11 words a review's after:; why: either alone removes the loop, both keep the files in one wording; cost if wrong: one more sentence in swe-lead.md
- 2026-12-01T19:40Z Ruling: T2 starts with T3's re-review, not after it; why: its tests are blind and written from the spec, and its verify runs at 7cfb283, the head the re-review reads; a re-review finding would mean a new head and a targeted verify rerun; cost if wrong: one verify rerun
- 2026-12-01T20:00Z Ruling: build-swe-pod/T9.TS1 checks 3 and 4 are stale since agent-mesh 0b79778, the operator's README rewrite outside the pod, which removed the README's list of pod roles; the test agent updates them in place in tests/build-swe-pod/ to check the README's role list only where the README has one, and verify reruns it; why: it fails the same at base and the change does not touch that README; cost if wrong: the README can drop a role unnoticed while it lists none
- 2026-12-01T20:00Z Ruling: the agent-mesh unit suite reruns from an export at ac04ff6 with a cap of 600 s; why: its last full run took 249 s, the 60 s cap stopped it, and agent test runs inside an approved pod change run under the budget policy; cost if wrong: about 5 min of node time
- 2026-12-01T20:10Z Ruling: T2 wrote build-swe-pod/T9.TS1's update as a replacement in the change's tests/, not in place, since a test agent writes only under changes/<id>/; integrate moves the old one to superseded-tests and the replacement to its path in tests/build-swe-pod/, which its fixtures need; why: the lane rule; cost if wrong: none known
- 2026-12-01T20:10Z Ruling: the change branches are kept, not deleted, and the bus checkout of agent-mesh is not moved to the new main: it holds uncommitted operator edits to INSTALL.md, docs/operator-manual.md and install/check-ready.sh, files this change also edits; why: deleting a branch needs the operator's word, and the edits are not the pod's to touch; cost if wrong: the operator merges three small overlaps when committing them

## Deferred minors
- None: a small change's review reports Critical and Important findings only.

## Test suggestions
- T1.TS1 a doc task in a one-wave plan, where the ready and done rules could
  deadlock: proposed as scenario; the deadlock it names was T3's Important
  finding, fixed in fix round 1 and checked by T1's C13
- T1.TS2 a space docs standard overriding the default tone: declined:
  covered by T1 done-when C7 and T3's check of the three places it is stated

## Open questions
- R7.S1's behavior half (a tutorial written in paragraphs under a docs
  standard) no static check shows: the operator's remote test of a pod with
  a doc task
- agent-mesh's test_mesh_scan_workers.sh fails its timing check from the
  shared checkout and passes from exports: the operator, as a separate fix
- agent-mesh's bus checkout holds uncommitted operator edits to INSTALL.md,
  docs/operator-manual.md and install/check-ready.sh, which this change also
  edits: the operator, when committing them over ac04ff6
- Delete the merged change/add-tech-writer-role branches: the operator

## Branches
| Repo | Branch | Head |
|---|---|---|
| agent-mesh | change/add-tech-writer-role, merged into main | ac04ff6 |
| swe-pod | change/add-tech-writer-role, merged into main | 7cfb283 |

## Test cost
| Expensive runs | Estimate | Actual | Actual / estimate |
|---|---|---|---|
| wall time (s) | 0 | 0 | n/a: no agent-class or live-class run |
| spend (USD) | 0 | 0 | n/a: no expensive run |

- total test wall time: 325 s (verify 80 s, then 245 s with the agent-mesh
  unit suite at 232 s), plus T1's done-when runs and an earlier 249 s unit run
- spend of the test and review tasks: unknown for 2 of 2 (agent token use,
  covered by the change's approval); token counts the harness reported:
  build T1 with its fix round about 247k, test T2 about 216k, review T3 with
  its re-review about 102k
- test agents: 1 (T2, resumed twice)
- review agents: 1 (T3, and its re-review of fix round 1)
- fix rounds: 1 (T1 round 1)
- asks to the operator about tests: 0

## Tests kept
- kept: test_R2_S1_medium_user_visible_gets_doc_task: scenario test of a lasting requirement
- kept: test_R2_S2_small_gets_no_writer: scenario test of a lasting requirement
- kept: test_R2_S3_medium_internal_only_no_writer: scenario test of a lasting requirement
- kept: test_R4_S1_medium_no_manual_reported: scenario test of a lasting requirement
- kept: test_R4_S2_large_no_manual_created: scenario test of a lasting requirement
- kept: test_R6_S1_tone_rules_in_role_file: scenario test of a lasting requirement
- kept: test_T9_TS1_pod_roles_per_task_output, to tests/build-swe-pod/: the replacement of build-swe-pod/T9.TS1, made stale by agent-mesh 0b79778
- moved out: tests/build-swe-pod/test_T9_TS1_pod_roles_per_task_output: replaced, its README checks stale since agent-mesh 0b79778

## Costly regression tests not run
- None run: the 79 agent-class and live-class regression tests were
  not-selected; none is known to have gone stale through this change
