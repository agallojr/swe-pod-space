# project-role-placement: final report

- change: project-role-placement
- spec: changes/project-role-placement/spec.md
- latest evidence: ev-20261217T0129Z

## Scenarios
| Scenario | Test | Result | Evidence id |
|---|---|---|---|
| R1.S1 | test_R1_S1_dispatch_by_placement | pass | ev-20261217T0129Z |
| R1.S2 | test_R1_S2_placement_names_machine | pass | ev-20261217T0129Z |
| R1.S3 | T1 done-when | pass | ev-20261217T0129Z |
| R2.S1 | T1 done-when | pass | ev-20261217T0129Z |
| R2.S2 | T1 done-when | pass | ev-20261217T0129Z |
| R3.S1 | test_R3_S1_class_shared_by_two_nodes | pass | ev-20261217T0129Z |
| R3.S2 | test_R3_S2_class_with_no_node | pass | ev-20261217T0129Z |
| R4.S1 | test_R4_S1_node_without_pod_roles_builds | pass | ev-20261217T0129Z |
| R4.S2 | test_R4_S2_not_a_pod_role | pass | ev-20261217T0129Z |
| R4.S3 | test_R4_S3_pod_task_without_project | pass | ev-20261217T0129Z |
| R5.S1 | test_R5_S1_grant_by_task_role | pass | ev-20261217T0129Z |
| R5.S2 | test_R5_S2_grant_on_test_task | pass | ev-20261217T0129Z |
| R6.S1 | T1 done-when | pass | ev-20261217T0129Z |
| R6.S2 | T1 done-when | pass | ev-20261217T0129Z |
| R7.S1 | test_R7_S1_only_node_stopped | pass | ev-20261217T0129Z |
| R7.S2 | test_R7_S2_one_of_two_live | pass | ev-20261217T0129Z |
| R7.S3 | T1 done-when | pass | ev-20261217T0129Z |
| R8.S1 | test_R8_S1_unclaimed_past_bound | pass | ev-20261217T0129Z |
| R8.S2 | test_R8_S2_stopped_builder_resent | pass | ev-20261217T0129Z |

Quality: Q1 pass (judged by the whole-change review and its two re-reviews), Q2 pass.
Unit: agent-mesh 17/17 pass, 323 s; swe-pod none-present. Regression, targeted: 31 picked
pass; build-swe-pod R7.S1 and R7.S2 superseded by project-role-placement/R1.S1; 68
not-selected. Suggestion tests T1.TS1 to T1.TS3 pass.

## Rulings
- 2026-12-16T21:58Z Ruling: base agent-mesh 13d5d5e, not edba396 as the spec's Base says; 13d5d5e is edba396 plus the ref queue and identity template work the spec's Open calls asked to land before the build, and pod.yaml pins it on the operator's word; cost if wrong: the branch carries one landed commit the spec did not name, which R6 edits around
- 2026-12-16T22:12Z Ruling: new and changed mesh scripts are bash 3.2, as every script beside them is, and check.sh stays POSIX sh; S3's portability to BSD and GNU tools binds both; why: the plan's interface contract says bash 3.2 where S3 says POSIX sh; cost if wrong: a rewording at review
- 2026-12-16T22:23Z Ruling: T1 keeps base agent-mesh 13d5d5e although main is now 68cea10, the librarian archive pass, which edits spec/PROTOCOL.md section 9, the operator manual's skill table, agent-operating.md's librarian duty and poller-prompt.md's librarian drain; T1 edits other sections of those four files, and the change rebases onto main at integrate and verifies again; why: rebasing a running build costs more than one rebase at the end; cost if wrong: a conflict to resolve at integrate
- 2026-12-16T22:55Z Ruling: T1's edits of PROCESS.md section 3 step 2 and swe-lead.md's Relaying the spec step 2 stand, though touches lists other sections of PROCESS.md: a relayed spec round posted to role:swe.spec would wait in a queue no node watches after R6; cost if wrong: one more passage for the review
- 2026-12-16T22:55Z Ruling: swe-pod spec-process.d2 and its PNG and SVG keep the old role-queue wording in this change, for a later change; why: not in touches, and a diagram is no rule text; cost if wrong: one stale diagram
- 2026-12-16T22:55Z Ruling: test_mesh_scan_workers.sh's timing check fails at base too (once in three runs alone), so it is no bar here when it passes alone on a rerun; verify runs the unit suite once, alone, expected 300 s, cap 600 s, and reruns only that file on its fail; why: not this change's file; cost if wrong: a real scanner fault read as a flake
- 2026-12-16T23:04Z Ruling: contract 2.1's placement is written as a block mapping, one role per line, in PROCESS.md section 1, templates/space/pod.yaml and the swe-pod skill, so the librarian's refusal line names the entry and check.sh never echoes a private value; why: R1.S2's naming the entry, the review's second finding; cost if wrong: none known
- 2026-12-16T23:04Z Ruling: T1's fix round merges agent-mesh origin/main, 68cea10, into change/project-role-placement as a merge commit, never a rebase or force push, then adds tasks/classes/*/*.md to mesh-archive.sh's sweep with a unit case; this replaces the 22:23Z ruling's rebase at integrate; why: the review's third finding needs main's file, and a test merge is clean; cost if wrong: the fix diff carries main's librarian commit, which the re-review leaves out
- 2026-12-16T23:04Z Ruling: the first finding is fixed in mesh-stale.sh --lost, which skips a task that a task.cancel from its sender already names, so the lead never withdraws or resends one task twice; PROCESS.md and swe-lead.md also say at most 3 heartbeat intervals old, as PROTOCOL and mesh-stale.sh do; why: R8's one copy at most, and Q1; cost if wrong: none known
- 2026-12-16T23:13Z Ruling: T1's fix commits stand although a blank line parts Change: and Task: from Co-Authored-By, so git reads only the last as a trailer; why: the lines are in every message and a grep finds them, and rewriting would need a force push; cost if wrong: a trailer parser misses them; later commits keep the three lines together
- 2026-12-16T23:13Z Ruling: test_mesh_archive.sh and mesh-archive.sh join T1's touches, as the 23:04Z ruling's unit case needs them; cost if wrong: none
- 2026-12-16T23:17Z Ruling: fix round 2 takes the r2 finding by its first fix: on a failed cancel post, mesh-withdraw.sh takes back mesh-post.sh's local commit and file, as its status path does, with a unit case, so a cancel that never reached origin never makes --lost skip a task; why: it keeps one rule for both failed paths, and --lost keeps reading the clone; cost if wrong: none known; this is the last round the small cap allows
- 2026-12-17T00:34Z Ruling: make-mm-a-skeptic-lens is integrated: agent-mesh main and pod.yaml's pin are now 2a7fd5e, and build-swe-pod/T11.TS6 left tests/; this change merges main into its agent-mesh branch before its verify, through a build task, since both edit the installer, INSTALL.md and skills/mesh-load/SKILL.md; why: integrate step 1; cost if wrong: none
- 2026-12-17T00:40Z Ruling: the lead made the clean merge of agent-mesh main 2a7fd5e into the branch itself, 4f432e1, git's own merge with an empty combined diff, on agallojr's word that what the lead can do it does; why: no hand edit to make; cost if wrong: none
- 2026-12-17T00:40Z Ruling: on agallojr's word, T2 tests mechanically, as make-mm-a-skeptic-lens did: R1.S1 is one run of the lead role as a subagent of the signed-in test session on a fixture space, its dispatch lines and mesh-post command checked; the T12.TS1 and T13.TS1 replacements become script checks of the poller prompt and scripts (step 4b0 before the project load, class queue scanned, result files by rule), with no poller session; the unit suite runs once, alone, after every other check; why: a fixture session cannot sign in, and the operator asked for mechanical checks; cost if wrong: no live poller run shows R4 end to end
- 2026-12-17T01:25Z Ruling: test_R3_S2_class_with_no_node goes back to its tester: check R3.S2.2 matches the two posted tasks by file path, not by id; why: two mesh-post.sh calls in one minute to two queues got one id, a gap older than this change; cost if wrong: none
- 2026-12-17T01:25Z Ruling: that id gap, mesh-post.sh pre-scanning only its target queues and status/ for a free seq, is parked here as no bar: it predates this change for role queues, and no project has a placement yet; the lead fixes it on main right after integrate, scanning every queue, with a unit case; why: T1 is at its fix-round cap; cost if wrong: two tasks posted in one minute to two queues share a status file until then
- 2026-12-17T01:25Z Ruling: on agallojr's word to retire the bad tests, five regression tests that fail the same way at base 13d5d5e move now from tests/ to this change's superseded-tests/: add-size-gauge/R10.S2 (reads wrapped prose as a model value) and build-swe-pod I6, T11.TS1, T11.TS3 (each exports skills/mesh-post without the mesh-commit.sh it sources) and T11.TS5; why: none is this change's, and a known-failing test stays out of tests/; cost if wrong: their checks go unrun until rewritten
- 2026-12-17T01:25Z Ruling: build-swe-pod T1.TS2, T3.TS3 and T5.TS5 find the lead node by a swe.lead role that the replaced demo-bus fixture no longer lists; they move out as stale at integrate; why: integrate step 5; cost if wrong: three agent-class checks go unrun until rewritten
- 2026-12-17T01:25Z Ruling: T2's unlisted skeptic lens run, 43 s, stands; it wrote the review the picked make-mm-a-skeptic-lens tests read; cost if wrong: none
- 2026-12-17T01:55Z Ruling: ev-20261217T0129Z's space value reads as 6b90dee, the commit that files the corrected R3.S2 test, whose sha256 matches the one its report gives; cost if wrong: none
- 2026-12-17T01:55Z Ruling: on agallojr's word, the lead integrates in depends order: agent-mesh main 6a6a623 and swe-pod main fdd4f78 merge change/project-role-placement; the two merged branches stay on the remotes, since the permission check declined their deletion; cost if wrong: two stale branch names until someone deletes them

## Deferred minors
None. The whole-change review and its re-reviews report Critical and Important only; a
small change records no Minor.

## Test suggestions
- T1.TS1 Two nodes of one class and one task: tested test_R3_S1_class_shared_by_two_nodes
- T1.TS2 Withdraw racing a claim: tested test_R8_S1_unclaimed_past_bound
- T1.TS3 A placement entry that is an agent id: tested test_R1_S2_placement_names_machine

## Open questions
- The id gap in mesh-post.sh (two posts in one minute to two queues share an id): parked by
  the 01:25Z ruling; the lead fixes it on agent-mesh main right after integrate.
- swe-pod spec-process.d2 and its renders still show role queues: a later change.
- Eight retired tests need rewrites to return to tests/: add-size-gauge/R10.S2,
  build-swe-pod I6, T11.TS1, T11.TS3, T11.TS5 (failing at base), and T1.TS2, T3.TS3, T5.TS5
  (stale with the new demo-bus fixture): the operator, as later work.
- The merged change branches still exist on both remotes: the operator may delete them.

## Branches
| Repo | Branch | Head |
|---|---|---|
| agent-mesh | change/project-role-placement, merged into main as 6a6a623 | 4f432e1 |
| swe-pod | change/project-role-placement, merged into main as fdd4f78 | 25cec72 |

## Test cost
| Expensive runs | Estimate | Actual | Actual / estimate |
|---|---|---|---|
| wall time (s) | 600 | 804 | 1.3 |
| spend (USD) | unknown | unknown for 4 of 4 runs | unknown |

The expensive runs were the R1.S1 lead runs: 326 s at base, 224 s and 211 s at the two
verifies, and one skeptic lens run, 43 s, for a picked regression test.

- total test wall time: 2208 s (the two verifies, 1070 s and 1138 s)
- test agents: 2
- review agents: 3
- fix rounds: 2
- asks to the operator about tests: 1

## Tests kept
- kept: test_R1_S1_dispatch_by_placement: the test map marks it keep
- kept: test_R1_S2_placement_names_machine: the test map marks it keep
- kept: test_R3_S1_class_shared_by_two_nodes: the test map marks it keep
- kept: test_R3_S2_class_with_no_node: the test map marks it keep
- kept: test_R4_S1_node_without_pod_roles_builds: the test map marks it keep
- kept: test_R4_S2_not_a_pod_role: the test map marks it keep
- kept: test_R4_S3_pod_task_without_project: the test map marks it keep
- kept: test_R5_S1_grant_by_task_role: the test map marks it keep
- kept: test_R5_S2_grant_on_test_task: the test map marks it keep
- kept: test_R7_S1_only_node_stopped: the test map marks it keep
- kept: test_R7_S2_one_of_two_live: the test map marks it keep
- kept: test_R8_S1_unclaimed_past_bound: the test map marks it keep
- kept: test_R8_S2_stopped_builder_resent: the test map marks it keep
- kept: tests/build-swe-pod/test_T9_TS1_pod_roles_per_task_output, test_T9_TS2_agent_roles_registration,
  test_T12_TS1_unmounted_project_blocked and test_T13_TS1_result_files_by_rule: replacements, in place
  of the old ones, with the demo-bus fixtures demo-linux-01.yaml and demo-mac-01.yaml
- kept with them: tests/project-role-placement/README.md, run_test.py and harness/
- not kept: R1.S3, R2.S1, R2.S2, R6.S1, R6.S2, R7.S3: builder's done-when checks
- moved out: build-swe-pod test_R7_S1_mesh_dispatch and test_R7_S2_local_dispatch: superseded
  by project-role-placement/R1.S1
- moved out: the old build-swe-pod T9.TS1, T9.TS2, T12.TS1, T13.TS1 and the two old demo-bus
  agent fixtures: replaced
- moved out: build-swe-pod T1.TS2, T3.TS3, T5.TS5: stale, they find the lead by a swe.lead role
- moved out: add-size-gauge/R10.S2 and build-swe-pod I6, T11.TS1, T11.TS3, T11.TS5: failing at
  base, retired on the operator's word

## Costly regression tests not run
The agent-class regression tests in tests/ that no touched path picks, 68 not-selected in
all; none has run since its own change's verify.
