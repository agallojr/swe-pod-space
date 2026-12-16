---
task: T3
diff: agent-mesh 5f1af6d..58a3dad
diff: swe-pod f0b1a43..25cec72
verdict: fix
---

## Spec compliance
- mode: fix, round 1 of T1, over the three Important findings of
  `T3-review.md` and the 2026-12-16T23:04Z rulings. Read from the fix
  diff only.
- the merge: `git show --cc 5f1af6d` gives an empty combined diff, and
  `git merge-tree --write-tree 8c6dd11 68cea10` gives tree d2dcf37, the
  tree of 5f1af6d. So the merge is git's own clean merge, with no hand
  edit. Main's content is left out of this review.
- finding 1 (`mesh-stale.sh` ORPHANED after `CANCEL SENT`): fixed as the
  ruling asks. `--lost` skips a task that a `task.cancel` from the same
  `from:` names in `cancels:`. That matches what `mesh-withdraw.sh` posts,
  because it refuses a task whose `from:` is not the sender (`NOT YOURS`)
  and posts the cancel with `--from` set to that sender. The skip applies
  before both the UNCLAIMED and ORPHANED checks. PROCESS.md §11 and
  swe-lead.md's Lost tasks now say a task withdrawn by a cancel never
  shows again. The fix opens a new gap on a failed cancel post: see the
  finding below.
- finding 2 (the refusal names only `profile line <n>`): fixed. The
  placement is a block, one role per line, in PROCESS.md §1,
  `templates/space/pod.yaml` and the swe-pod skill's set-up step 5, and no
  `placement: {` line is left in either repo. I re-ran the report's check
  at 25cec72: with `build:` set to a registered hostname and then to its
  agent id, `check.sh` gives `REFUSED a/pod.yaml: profile line 13`. Line 13
  is the `build` entry, and the value is not echoed. The all-local
  template gives `CHECKED`. No script in either repo parses `placement:`,
  so the change of form breaks no reader.
- finding 3 (class queues not archived): fixed. Step 1 of
  `mesh-archive.sh` globs `tasks/classes/*/*.md`, and its header names
  class queues. `tasks/*/*.md` does not reach class queue files, so
  nothing is read twice. PROTOCOL §9, the mesh-archive skill,
  agent-operating.md and poller-prompt.md list no queues.
- the live-node wording: PROCESS.md §11 and swe-lead.md now say "at most 3
  of its heartbeat intervals old", as PROTOCOL §4.3 and `mesh-stale.sh`
  do, by the 23:04Z ruling. The spec's R7 still says "younger than". The
  two differ only at exactly 3 intervals, and the ruling settles it.
- extra: `mesh-archive.sh` and `test_mesh_archive.sh`, covered by the
  23:13Z ruling. Nothing else lies outside the rulings.

## Quality
- structure: `collect_cancels` and `withdrawn` follow `polling`: one pass
  over the bus with `fmv`, then an awk match per task. A task with no
  `from:` is never skipped.
- tests: I re-ran each file alone at 58a3dad. `test_mesh_stale.sh`: 39 ok,
  0 FAIL, exit 0, 16 s. `test_mesh_archive.sh`: 10 ok, 0 FAIL, exit 0,
  8 s. Both match the report. The new stale case checks the skip on output
  lines, with a cancel from another sender and a `task.request` that
  carries `cancels:` as negatives. The archive case checks SWEEP, HOLD and
  the summary in the dry run, then origin's tree after `--apply`. Both
  check behaviour, not wording.
- the cancel skip reads the working tree of the lead's clone, not origin.
  No unit case covers a cancel that is committed but never pushed. This is
  the finding below.

## Findings
- Important agent-mesh/skills/mesh-check/mesh-stale.sh:219 `collect_cancels` counts any `task.cancel` file in the local clone, including one that never reached origin. When `mesh-withdraw.sh` posts its cancel and `mesh-post.sh` fails (the push fails 3 times, or an outgoing gitlink blocks it), `mesh-post.sh` exits with "commit is local" and leaves the cancel file committed. `mesh-withdraw.sh` (skills/mesh-post/mesh-withdraw.sh:157-158) prints `REFUSED`, so by PROCESS.md §11 the lead resends nothing. Unlike its status path, the cancel path does not take back the local commit. From the next `--lost` run on, the task is skipped as withdrawn, so it is no longer reported. Nothing was resent, and the cancel goes out unseen with the lead's next push. The task is then dropped with no line to the human, against R8's "SHALL report". Before this fix, the ORPHANED line kept showing, so the lead could withdraw again. Fix: on a failed post, have `mesh-withdraw.sh`'s cancel path take back `mesh-post.sh`'s local commit and file, as its status path does at lines 185-193, with a unit case. Or have `collect_cancels` count only cancels on origin.
