# Ledger: add-tech-writer-role

```
2026-12-01T18:35Z spec approved by agallojr
2026-12-01T18:35Z size small by agallojr
2026-12-01T18:35Z Ruling: T1 is one build task over two repos, swe-pod and agent-mesh;
                  why: the agent-mesh part is the role listings in three files,
                  too small for a task of its own, and a small plan has one
                  build task; cost if wrong: one review covers two repos
2026-12-01T18:35Z filed standards.md, changes/add-tech-writer-role/spec.md, changes/add-tech-writer-role/plan.md
2026-12-01T18:51Z pod access granted by agallojr, decisions/20261201T1851Z-pod-access.md
2026-12-01T18:51Z Ruling: the agent-mesh base moves from 529f3f0 to 0b79778, on the
                  operator's word to push the README rewrite to main before
                  branching; the plan's base line and T1's step say so; why:
                  the branch then starts from the operator's README; cost if
                  wrong: none known
2026-12-01T18:51Z S3 confirmed by agallojr as POSIX sh; ShellCheck not confirmed
2026-12-01T19:02Z access.sh READY on the lead's node after --apply on the operator's yes
2026-12-01T19:02Z go by agallojr; branches change/add-tech-writer-role: swe-pod 04d8fc9, agent-mesh 0b79778
2026-12-01T19:02Z dispatch T1 -> build (local, any), base swe-pod 04d8fc9, agent-mesh 0b79778
2026-12-01T19:21Z Ruling: merge to main in depends order (agent-mesh, then swe-pod) as soon as
                  verify is green and T3 has no open Critical or Important
                  finding, on the operator's word given ahead ("we are going
                  to merge to main, then I will execute a remote test"); at
                  most one fix round, findings left after it parked by
                  ruling; why: the operator's remote test on a mesh node is
                  the end-to-end check and reads swe-pod on main; cost if
                  wrong: a wording finding reaches main unfixed
2026-12-01T19:33Z T1 DONE_WITH_CONCERNS, swe-pod 04d8fc9..77ecf76, agent-mesh 0b79778..5186918, unit 10/11 pass
2026-12-01T19:33Z Ruling: T1's touches gain agent-mesh templates/agent-identity.env.template,
                  install/check-ready.sh (POD_ROLES) and the operator manual's
                  six-roles line that describes it, and swe-pod
                  skills/swe-pod/status-format.md, templates/records/report.md
                  and templates/space/standards.md; T1 resumes with the same
                  builder; why: each lists the pod roles or the task states,
                  which R10 and the doc task's place in the flow cover, and C10
                  fails without the first; cost if wrong: a few more lines in
                  the diff to review
2026-12-01T19:33Z Ruling: agent-mesh's test_mesh_scan_workers.sh timing failure is not this
                  change's: it fails the same from the shared checkout and
                  passes from exports of base and head, and T1 touched only
                  Markdown; cost if wrong: none to this change
2026-12-01T19:35Z T1 DONE, swe-pod 04d8fc9..1db4a65, agent-mesh 0b79778..ac04ff6; C1 to C12 pass
2026-12-01T19:35Z dispatch T3 -> review (local, any), base swe-pod 04d8fc9, agent-mesh 0b79778
2026-12-01T19:38Z T3 review: spec ok; 1 Important [swe-pod/PROCESS.md:428]
2026-12-01T19:38Z Ruling: the fix takes both of T3's options: one done rule, "done once
                  reported; its docs close with the whole-change review", in
                  PROCESS.md §4, agents/swe-plan.md, templates/records/plan.md,
                  SKILL.md and status-format.md, and agents/swe-lead.md's ready
                  rule worded as PROCESS.md §11 words a review's after:; why:
                  either alone removes the loop, both keep the files in one
                  wording; cost if wrong: one more sentence in swe-lead.md
2026-12-01T19:38Z dispatch T1 fix round 1/2 -> build (local, any), base swe-pod 1db4a65
2026-12-01T19:40Z T1 fix round 1/2: 1 addressed, 0 open, 1db4a65..7cfb283
2026-12-01T19:40Z dispatch T3 re-review of the fix diff -> review (local, any), base swe-pod 1db4a65
2026-12-01T19:40Z Ruling: T2 starts with T3's re-review, not after it; why: its tests are
                  blind and written from the spec, and its verify runs at
                  7cfb283, the head the re-review reads; a re-review finding
                  would mean a new head and a targeted verify rerun; cost if
                  wrong: one verify rerun
2026-12-01T19:40Z dispatch T2 -> test (local, any), base swe-pod 04d8fc9, agent-mesh 0b79778
2026-12-01T19:41Z T3 review: spec ok; 0 findings (re-review of fix round 1, swe-pod 1db4a65..7cfb283); Q1 pass
2026-12-01T20:00Z T2 DONE_WITH_CONCERNS; evidence ev-20261201T1950Z not green: R2.S2 fail (test pattern), build-swe-pod/T9.TS1 fail (pre-existing), agent-mesh unit not-run (cap 60 s)
2026-12-01T20:00Z T2 at base: test_R2_S1_medium_user_visible_gets_doc_task fail (no Tech writer column), test_R2_S2_small_gets_no_writer fail (no Tech writer column), test_R2_S3_medium_internal_only_no_writer fail (no Tech writer column), test_R4_S1_medium_no_manual_reported fail (swe-doc.md absent), test_R4_S2_large_no_manual_created fail (swe-doc.md absent), test_R6_S1_tone_rules_in_role_file fail (swe-doc.md absent)
2026-12-01T20:00Z T2 returned to test: test_R2_S2_small_gets_no_writer check R2.S2.4 too narrow; it must accept "without one" referring back to a doc task; no expected value changes
2026-12-01T20:00Z Ruling: build-swe-pod/T9.TS1 checks 3 and 4 are stale since agent-mesh 0b79778,
                  the operator's README rewrite outside the pod, which removed
                  the README's list of pod roles; the test agent updates them
                  in place in tests/build-swe-pod/ to check the README's role
                  list only where the README has one, and verify reruns it;
                  why: it fails the same at base and the change does not touch
                  that README; cost if wrong: the README can drop a role
                  unnoticed while it lists none
2026-12-01T20:00Z Ruling: the agent-mesh unit suite reruns from an export at ac04ff6 with a cap
                  of 600 s; why: its last full run took 249 s, the 60 s cap
                  stopped it, and agent test runs inside an approved pod change
                  run under the budget policy; cost if wrong: about 5 min of
                  node time
2026-12-01T20:05Z T2 at base: test_R2_S2_small_gets_no_writer fail (no Tech writer column), after the check R2.S2.4 rework
2026-12-01T20:05Z T2 DONE; evidence ev-20261201T2005Z green at swe-pod 7cfb283, agent-mesh ac04ff6: 14 scenarios pass, 16 regression pass, 79 not-selected, agent-mesh unit 11/11 pass (232 s, cap 600 s), Q1 pass
2026-12-01T20:05Z T2 cost: actual 325 s, unknown USD; estimate 26 s, 0 USD (script class, no expensive run)
2026-12-01T20:10Z Ruling: T2 wrote build-swe-pod/T9.TS1's update as a replacement in the
                  change's tests/, not in place, since a test agent writes only
                  under changes/<id>/; integrate moves the old one to
                  superseded-tests and the replacement to its path in
                  tests/build-swe-pod/, which its fixtures need; why: the lane
                  rule; cost if wrong: none known
2026-12-01T20:10Z merged agent-mesh change/add-tech-writer-role into main by fast-forward, 0b79778..ac04ff6, on the operator's word
2026-12-01T20:10Z merged swe-pod change/add-tech-writer-role into main by fast-forward, 04d8fc9..7cfb283, on the operator's word
2026-12-01T20:10Z Ruling: the change branches are kept, not deleted, and the bus checkout of
                  agent-mesh is not moved to the new main: it holds uncommitted
                  operator edits to INSTALL.md, docs/operator-manual.md and
                  install/check-ready.sh, files this change also edits; why:
                  deleting a branch needs the operator's word, and the edits are
                  not the pod's to touch; cost if wrong: the operator merges
                  three small overlaps when committing them
2026-12-01T20:10Z integrate: kept 6 tests to tests/add-tech-writer-role/; replaced build-swe-pod/T9.TS1, the old one to superseded-tests; pins swe-pod 7cfb283, agent-mesh ac04ff6, process@6; folder to changes/archive/2026-12-01-add-tech-writer-role/
```
