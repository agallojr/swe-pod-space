# T1 fix round 2 report

- change: project-role-placement
- task: T1
- round: fix 2, of the one Important finding of `T3-review-r2.md`, by the
  2026-12-16T23:17Z ruling
- actor: agallojr/build

## Status
DONE

## What I did
- Test first: I added a case to `tests/unit/test_mesh_withdraw.sh` and
  watched it fail. A task is claimed by a node that has stopped polling.
  A pre-push hook rejects every push, so `mesh-post.sh` fails to post the
  `task.cancel` after 3 attempts and leaves its commit local. The case
  checks five things: the last line is `REFUSED the task.cancel for <id> was
  not posted` with exit 1; HEAD is back where it was, with no commit ahead
  of origin; nothing is staged; no `task.cancel` file naming the task is
  left under `tasks/`; and `mesh-stale.sh --lost` still prints `ORPHANED`
  for the task.
- The fix, in `mesh-withdraw.sh`'s cancel path: it now captures
  `mesh-post.sh`'s stdout instead of dropping it, and reads the cancel's id
  and file from its `wrote message file(s)` line. On a failed post it
  takes back `mesh-post.sh`'s local commit, as the status path does: it
  checks the subject (`post task.cancel to <owner> ids <cancel id>`) and
  that HEAD moved, then runs `reset --soft HEAD~1`. It unstages the file
  and removes it. That also covers a failure after the file was written
  but before the commit. Then it fetches. If origin has the cancel after
  all, it pulls it in and prints `CANCEL SENT`, as the status path does
  when its own status is on origin. Otherwise it prints `REFUSED` as
  before. `--lost` still reads the clone, by the ruling.
- I updated the script's header table and the `mesh-withdraw.sh` bullet in
  `skills/mesh-post/SKILL.md`. swe-pod needs no wording change. PROCESS.md
  §11 and swe-lead.md already say to resend only on `WITHDRAWN` or
  `CANCEL SENT`. After a `REFUSED`, the task now shows again as `ORPHANED`
  on the next `--lost` run, so the lead can withdraw it again.
- I made one commit by path, with `git commit -F <file>`
  (lore-20261029-0002). Its last paragraph holds `Change:`, `Task:` and
  `Co-Authored-By:` with no blank line between them, and
  `git interpret-trailers --parse` reads all three. The remote head was
  already an ancestor, so I pushed `change/project-role-placement` with no
  rebase.

Branch heads pushed:
- agent-mesh `change/project-role-placement`: 813c4673b303f475409fcd9663fb5fd3c63f07d3
- swe-pod `change/project-role-placement`: unchanged at 25cec72cd8814b266d4c0db01428601635f8093c

## Files
- fix range: `agent-mesh 58a3dad..813c467` (one commit, 813c467)
- agent-mesh/skills/mesh-post/mesh-withdraw.sh: changed. On a failed
  cancel post it takes back the local commit and file, with a header row.
- agent-mesh/skills/mesh-post/SKILL.md: changed, the `mesh-withdraw.sh`
  bullet names the failed-post line
- agent-mesh/tests/unit/test_mesh_withdraw.sh: changed, adding the failed
  cancel post case

## Test output
For the red run, the fixed test file ran against `mesh-withdraw.sh` at
58a3dad (`git show HEAD:`), copied over the working file for that run. My
version was put back afterwards. The green run used the same test file at
813c467. Each file ran alone, each under 60 s.

### test_mesh_withdraw.sh
- command: `bash tests/unit/test_mesh_withdraw.sh`
- red (mesh-withdraw.sh at 58a3dad): 56 ok, 3 FAIL, exit 1, 48 s. The
  REFUSED line and "nothing staged" already passed. The three failures
  show that the cancel commit stayed local, its file stayed in the clone,
  and `--lost` skipped the task:

  ```
    expected [45f4955ecdfe9171278f46ba89517efd6dba5858:0] got [36c07a5e8431d03f1fb6983e0de48a0ca856d416:1]
  FAIL: a failed cancel post: no local commit is left
  --
    expected [0] got [1]
  FAIL: a failed cancel post: no task.cancel file naming it is left
    expected [1] got [0]
  FAIL: a failed cancel post: --lost still names the task
  3 check(s) failed
  ```

- green (813c467): 59 ok, 0 FAIL, exit 0, 50 s. All of the old cases
  still pass. The new case's lines:

  ```
  ok: a failed cancel post: REFUSED, exit 1
  ok: a failed cancel post: no local commit is left
  ok: a failed cancel post: nothing staged is left
  ok: a failed cancel post: no task.cancel file naming it is left
  ok: a failed cancel post: --lost still names the task
  ```

### test_mesh_stale.sh
- command: `bash tests/unit/test_mesh_stale.sh`, with `mesh-stale.sh`
  unchanged
- green (813c467's tree): 39 ok, 0 FAIL, exit 0, 13 s

### Syntax
- `bash -n` passes for `skills/mesh-post/mesh-withdraw.sh`,
  `tests/unit/test_mesh_withdraw.sh` and `skills/mesh-check/mesh-stale.sh`.

### Full unit suite
Not run: the dispatch says not to, since verify runs it.

## Concerns
- `test_mesh_withdraw.sh` now takes about 50 s alone, up from the earlier
  run time, because the new case waits out `mesh-post.sh`'s 3 push
  attempts. It is still under the 60 s bound, with little to spare.
- The branch where the cancel reached origin after a failed push, which
  prints `CANCEL SENT`, has no unit case. As in the status path, a hook
  cannot easily make a push fail after it lands. It mirrors the status
  path's `WITHDRAWN` on its own status.

## Test suggestions
none
