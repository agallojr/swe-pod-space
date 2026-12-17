---
task: T3
diff: agent-mesh 58a3dad..813c467
verdict: pass
---

## Spec compliance
- mode: fix, round 2 of T1, over the one Important finding of
  `T3-review-r2.md` and the 2026-12-16T23:17Z ruling. Read from the fix
  diff only, one commit, 813c467, with the trailer `Task: T1`. swe-pod is
  unchanged at 25cec72.
- the finding (`mesh-stale.sh --lost` skips a task whose `task.cancel`
  never reached origin): fixed, by the ruling's first fix. When
  `mesh-post.sh` fails, `mesh-withdraw.sh`'s cancel path now takes back
  its local commit and its file, as the status path does.
  `--lost` still reads the clone, as the ruling says.
  - It reads the cancel's id and file from `mesh-post.sh`'s
    `wrote message file(s)` line, now captured instead of sent to
    `/dev/null`. Both scripts get the same `REPO` (`mesh-withdraw.sh`
    resolves it with `cd && pwd` and passes it on), so the prefix strip
    gives the file's path in the repo.
  - It resets only when HEAD's subject is `post task.cancel to <owner> ids
    <cancel id>` and HEAD has moved. A cancel id is new on every post, so
    no older commit can match.
  - I traced each way `mesh-post.sh` can fail once the file is written: a
    failed `git add` or `git commit`, a failed `mc_commit_ok`, an outgoing
    gitlink, and 3 rejected pushes. Each one ends with no cancel commit,
    nothing staged for the file, and no file. After the retry loop's
    rebase, HEAD~1 is origin's new tip, so the soft reset leaves the clone
    level with origin. A failure before the file is written prints no
    `wrote` line, so there is nothing to take back, and the line is
    `REFUSED`.
- the fix opens no new gap against R8. After `REFUSED` the task shows
  again as `ORPHANED`, so the lead can withdraw it again. PROCESS.md §11
  and swe-lead.md's Lost tasks, both at 25cec72, already say to resend
  only on `WITHDRAWN` or `CANCEL SENT`, so they need no change. If the
  push landed even though `mesh-post.sh` reported a failure, the cancel is
  pulled in from `@{u}` and the line is `CANCEL SENT`, as the status path
  does with its `WITHDRAWN`. If the fetch fails, the worst case is
  `REFUSED` for a cancel that did go out. The lead may then post a second
  cancel, and `--lost` stops naming the task once the first one is pulled.
  Nothing is dropped and nothing goes out unseen.
- extra: the `skills/mesh-post/SKILL.md` bullet and the script's header
  row describe the new line. Nothing lies outside the ruling.

## Quality
- structure: the take-back follows the status path at
  `mesh-withdraw.sh:216-237`: the same subject-and-HEAD guard, the same
  unstage, and the same fetch and gitlink-lifted pull. `mc_lift_gitlinks`
  is defined here, because the script sources `mesh-commit.sh` at line 101.
- tests: I re-ran `bash tests/unit/test_mesh_withdraw.sh` alone at 813c467:
  59 ok, 0 FAIL, about 47 s wall time, the same as the report. The new
  case has a pre-push hook reject every push. It checks the `REFUSED` line
  and exit 1, a HEAD with nothing ahead of origin, an empty index, no
  `task.cancel` naming the task, and an `ORPHANED` line from `--lost`.
  These are behaviour checks on the clone and on `--lost` output, not
  wording checks, and they cover the r2 scenario. The `CANCEL SENT`
  branch for a push that landed after all has no unit case, as the report
  says, and the same is true of the status path's twin.

## Findings
none
