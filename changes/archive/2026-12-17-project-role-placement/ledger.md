# Ledger: project-role-placement

```
2026-12-16T21:58Z spec approved by agallojr
2026-12-16T21:58Z Ruling: base agent-mesh 13d5d5e, not edba396 as the spec's Base says; 13d5d5e is edba396
                  plus the ref queue and identity template work the spec's Open calls asked to land
                  before the build, and pod.yaml pins it on the operator's word; cost if wrong: the
                  branch carries one landed commit the spec did not name, which R6 edits around
2026-12-16T22:12Z filed changes/project-role-placement/spec.md, changes/project-role-placement/ledger.md,
                  changes/project-role-placement/plan.md
2026-12-16T22:12Z go by agallojr; branches change/project-role-placement: agent-mesh 13d5d5e, swe-pod 82a59fe
2026-12-16T22:12Z Ruling: new and changed mesh scripts are bash 3.2, as every script beside them is, and
                  check.sh stays POSIX sh; S3's portability to BSD and GNU tools binds both; why: the
                  plan's interface contract says bash 3.2 where S3 says POSIX sh; cost if wrong: a
                  rewording at review
2026-12-16T22:12Z dispatch T1 -> build (local, macos-laptop), base agent-mesh 13d5d5e, swe-pod 82a59fe
2026-12-16T22:23Z Ruling: T1 keeps base agent-mesh 13d5d5e although main is now 68cea10, the librarian
                  archive pass, which edits spec/PROTOCOL.md section 9, the operator manual's skill table,
                  agent-operating.md's librarian duty and poller-prompt.md's librarian drain; T1 edits
                  other sections of those four files, and the change rebases onto main at integrate and
                  verifies again; why: rebasing a running build costs more than one rebase at the end;
                  cost if wrong: a conflict to resolve at integrate
2026-12-16T22:55Z T1 DONE_WITH_CONCERNS, agent-mesh 13d5d5e..8c6dd11, swe-pod 82a59fe..f0b1a43, unit 14/15 pass
2026-12-16T22:55Z filed changes/project-role-placement/tasks/T1-report.md
2026-12-16T22:55Z Ruling: T1's edits of PROCESS.md section 3 step 2 and swe-lead.md's Relaying the spec step 2
                  stand, though touches lists other sections of PROCESS.md: a relayed spec round posted to
                  role:swe.spec would wait in a queue no node watches after R6; cost if wrong: one more
                  passage for the review
2026-12-16T22:55Z Ruling: swe-pod spec-process.d2 and its PNG and SVG keep the old role-queue wording in this
                  change, for a later change; why: not in touches, and a diagram is no rule text; cost if
                  wrong: one stale diagram
2026-12-16T22:55Z Ruling: test_mesh_scan_workers.sh's timing check fails at base too (once in three runs alone),
                  so it is no bar here when it passes alone on a rerun; verify runs the unit suite once,
                  alone, expected 300 s, cap 600 s, and reruns only that file on its fail; why: not this
                  change's file; cost if wrong: a real scanner fault read as a flake
2026-12-16T22:55Z T1.TS1 -> test: covers R3.S1 with two live nodes of one class and one task
2026-12-16T22:55Z T1.TS2 -> test: covers R8.S1 and R8.S2 with a withdraw racing a claim
2026-12-16T22:55Z T1.TS3 -> test: covers R1.S2 with a placement entry that is an agent id
2026-12-16T22:55Z dispatch T3 -> review (local, macos-laptop)
2026-12-16T23:04Z T3 review: spec issues; 3 Important [agent-mesh/skills/mesh-check/mesh-stale.sh:231,
                  agent-mesh/skills/space-librarian/check.sh:268, agent-mesh/skills/mesh-archive/mesh-archive.sh:164]
2026-12-16T23:04Z filed changes/project-role-placement/tasks/T3-review.md
2026-12-16T23:04Z Ruling: contract 2.1's placement is written as a block mapping, one role per line, in
                  PROCESS.md section 1, templates/space/pod.yaml and the swe-pod skill, so the librarian's
                  refusal line names the entry and check.sh never echoes a private value; why: R1.S2's
                  naming the entry, the review's second finding; cost if wrong: none known
2026-12-16T23:04Z Ruling: T1's fix round merges agent-mesh origin/main, 68cea10, into change/project-role-placement
                  as a merge commit, never a rebase or force push, then adds tasks/classes/*/*.md to
                  mesh-archive.sh's sweep with a unit case; this replaces the 22:23Z ruling's rebase at
                  integrate; why: the review's third finding needs main's file, and a test merge is clean;
                  cost if wrong: the fix diff carries main's librarian commit, which the re-review leaves out
2026-12-16T23:04Z Ruling: the first finding is fixed in mesh-stale.sh --lost, which skips a task that a
                  task.cancel from its sender already names, so the lead never withdraws or resends one task
                  twice; PROCESS.md and swe-lead.md also say at most 3 heartbeat intervals old, as PROTOCOL
                  and mesh-stale.sh do; why: R8's one copy at most, and Q1; cost if wrong: none known
2026-12-16T23:04Z dispatch T1 -> build (local, macos-laptop), base agent-mesh 8c6dd11, swe-pod f0b1a43
2026-12-16T23:13Z T1 DONE, agent-mesh 8c6dd11..58a3dad, swe-pod f0b1a43..25cec72
2026-12-16T23:13Z T1 fix round 1/2: 3 addressed, 0 open, 8c6dd11..58a3dad
                  (swe-pod f0b1a43..25cec72; agent-mesh merge commit 5f1af6d brings main 68cea10 in,
                  with no hand edit: its combined diff is empty)
2026-12-16T23:13Z filed changes/project-role-placement/tasks/T1-fix-1-report.md
2026-12-16T23:13Z Ruling: T1's fix commits stand although a blank line parts Change: and Task: from
                  Co-Authored-By, so git reads only the last as a trailer; why: the lines are in every
                  message and a grep finds them, and rewriting would need a force push; cost if wrong: a
                  trailer parser misses them; later commits keep the three lines together
2026-12-16T23:13Z Ruling: test_mesh_archive.sh and mesh-archive.sh join T1's touches, as the 23:04Z ruling's
                  unit case needs them; cost if wrong: none
2026-12-16T23:13Z dispatch T3 -> review (local, macos-laptop)
2026-12-16T23:17Z T3 review r2: spec issues; 1 Important [agent-mesh/skills/mesh-check/mesh-stale.sh:219]
2026-12-16T23:17Z filed changes/project-role-placement/tasks/T3-review-r2.md
2026-12-16T23:17Z Ruling: fix round 2 takes the r2 finding by its first fix: on a failed cancel post,
                  mesh-withdraw.sh takes back mesh-post.sh's local commit and file, as its status path does,
                  with a unit case, so a cancel that never reached origin never makes --lost skip a task;
                  why: it keeps one rule for both failed paths, and --lost keeps reading the clone; cost if
                  wrong: none known; this is the last round the small cap allows
2026-12-16T23:17Z dispatch T1 -> build (local, macos-laptop), base agent-mesh 58a3dad, swe-pod 25cec72
2026-12-16T23:25Z T1 DONE, agent-mesh 58a3dad..813c467
2026-12-16T23:25Z T1 fix round 2/2: 1 addressed, 0 open, 58a3dad..813c467
2026-12-16T23:25Z filed changes/project-role-placement/tasks/T1-fix-2-report.md
2026-12-16T23:25Z dispatch T3 -> review (local, macos-laptop)
2026-12-16T23:30Z T3 review r3: spec ok; 0 Important
2026-12-16T23:30Z filed changes/project-role-placement/tasks/T3-review-r3.md
2026-12-17T00:34Z Ruling: make-mm-a-skeptic-lens is integrated: agent-mesh main and pod.yaml's pin are now
                  2a7fd5e, and build-swe-pod/T11.TS6 left tests/; this change merges main into its
                  agent-mesh branch before its verify, through a build task, since both edit the installer,
                  INSTALL.md and skills/mesh-load/SKILL.md; why: integrate step 1; cost if wrong: none
2026-12-17T00:40Z Ruling: the lead made the clean merge of agent-mesh main 2a7fd5e into the branch itself,
                  4f432e1, git's own merge with an empty combined diff, on agallojr's word that what the lead
                  can do it does; why: no hand edit to make; cost if wrong: none
2026-12-17T00:40Z Ruling: on agallojr's word, T2 tests mechanically, as make-mm-a-skeptic-lens did: R1.S1 is one
                  run of the lead role as a subagent of the signed-in test session on a fixture space, its
                  dispatch lines and mesh-post command checked; the T12.TS1 and T13.TS1 replacements become
                  script checks of the poller prompt and scripts (step 4b0 before the project load, class
                  queue scanned, result files by rule), with no poller session; the unit suite runs once,
                  alone, after every other check; why: a fixture session cannot sign in, and the operator
                  asked for mechanical checks; cost if wrong: no live poller run shows R4 end to end
2026-12-17T00:40Z ask: agallojr before T2: R1.S1 lead run at base and at verify; unlisted; spent 0 s, 0.00 USD
                  of 600 s, unknown USD estimated
2026-12-17T00:40Z dispatch T2 -> test (local, macos-laptop)
2026-12-17T01:25Z T2 DONE_WITH_CONCERNS
2026-12-17T01:25Z T2 at base: test_R1_S1_dispatch_by_placement fail (posts to a node inbox with no pod role),
                  test_R1_S2_placement_names_machine fail (classes read as an inbox), test_R3_S1, test_R3_S2,
                  test_R4_S1, test_R4_S2, test_R4_S3, test_R5_S1, test_R5_S2, test_R7_S1, test_R7_S2, test_R8_S1,
                  test_R8_S2 fail (no class queue, mesh-pod-task.sh, --live, --lost or mesh-withdraw.sh), and
                  the replacements test_T9_TS1, test_T9_TS2, test_T12_TS1, test_T13_TS1 fail (pod roles held
                  as node roles; no class queue scanned)
2026-12-17T01:25Z T2 cost: actual 1070 s, unknown USD; estimate 600 s, unknown USD
2026-12-17T01:25Z T2 harness error: make-mm-a-skeptic-lens/R5.S1 and R5.S2, attempt 1/3, stopped at a swe-pod
                  clone with no local main; attempt 2/3 passed
2026-12-17T01:25Z T1.TS1 outcome: tested test_R3_S1_class_shared_by_two_nodes
2026-12-17T01:25Z T1.TS2 outcome: tested test_R8_S1_unclaimed_past_bound
2026-12-17T01:25Z T1.TS3 outcome: tested test_R1_S2_placement_names_machine
2026-12-17T01:25Z filed changes/project-role-placement/tests/, changes/project-role-placement/evidence/20261217T0103Z.md,
                  changes/project-role-placement/evidence/20261217T0122Z-T2-report.md
2026-12-17T01:25Z Ruling: test_R3_S2_class_with_no_node goes back to its tester: check R3.S2.2 matches the two
                  posted tasks by file path, not by id; why: two mesh-post.sh calls in one minute to two queues
                  got one id, a gap older than this change; cost if wrong: none
2026-12-17T01:25Z Ruling: that id gap, mesh-post.sh pre-scanning only its target queues and status/ for a free
                  seq, is parked here as no bar: it predates this change for role queues, and no project has
                  a placement yet; the lead fixes it on main right after integrate, scanning every queue, with
                  a unit case; why: T1 is at its fix-round cap; cost if wrong: two tasks posted in one minute
                  to two queues share a status file until then
2026-12-17T01:25Z Ruling: on agallojr's word to retire the bad tests, five regression tests that fail the same
                  way at base 13d5d5e move now from tests/ to this change's superseded-tests/:
                  add-size-gauge/R10.S2 (reads wrapped prose as a model value) and build-swe-pod I6, T11.TS1,
                  T11.TS3 (each exports skills/mesh-post without the mesh-commit.sh it sources) and T11.TS5;
                  why: none is this change's, and a known-failing test stays out of tests/; cost if wrong: their
                  checks go unrun until rewritten
2026-12-17T01:25Z Ruling: build-swe-pod T1.TS2, T3.TS3 and T5.TS5 find the lead node by a swe.lead role that the
                  replaced demo-bus fixture no longer lists; they move out as stale at integrate; why: integrate
                  step 5; cost if wrong: three agent-class checks go unrun until rewritten
2026-12-17T01:25Z Ruling: T2's unlisted skeptic lens run, 43 s, stands; it wrote the review the picked
                  make-mm-a-skeptic-lens tests read; cost if wrong: none
2026-12-17T01:25Z dispatch T2 -> test (local, macos-laptop)
2026-12-17T01:55Z T2 DONE
2026-12-17T01:55Z T2 at base: test_R3_S2_class_with_no_node fail (no class queue at base)
2026-12-17T01:55Z T2 cost: actual 1138 s, unknown USD; estimate 600 s, unknown USD
2026-12-17T01:55Z filed changes/project-role-placement/tests/test_R3_S2_class_with_no_node.md,
                  changes/project-role-placement/evidence/20261217T0129Z.md,
                  changes/project-role-placement/evidence/20261217T0149Z-T2-report.md
2026-12-17T01:55Z Ruling: ev-20261217T0129Z's space value reads as 6b90dee, the commit that files the
                  corrected R3.S2 test, whose sha256 matches the one its report gives; cost if wrong: none
2026-12-17T01:55Z Ruling: on agallojr's word, the lead integrates in depends order: agent-mesh main 6a6a623
                  and swe-pod main fdd4f78 merge change/project-role-placement; the two merged branches stay
                  on the remotes, since the permission check declined their deletion; cost if wrong: two
                  stale branch names until someone deletes them
2026-12-17T01:55Z T4 DONE, agent-mesh 13d5d5e..6a6a623, swe-pod 82a59fe..fdd4f78
2026-12-17T01:55Z filed the integrate: tests/project-role-placement/, the four build-swe-pod replacements and
                  two fixtures, pod.yaml at swe-pod-process@9, PROCESS.md, and
                  changes/archive/2026-12-17-project-role-placement/ with spec.md, report.md and superseded-tests/
```
