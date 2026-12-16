# T1 fix round 1 report

- change: project-role-placement
- task: T1
- round: fix 1, of the T3 review's three Important findings, by the
  2026-12-16T23:04Z rulings
- actor: agallojr/build

## Status
DONE

## What I did
- Finding 3, the merge first: in agent-mesh I merged origin/main (68cea10)
  into `change/project-role-placement` as a merge commit (`git merge --no-ff`),
  with no rebase and no force push. It merged clean: ort auto-merged
  PROTOCOL.md, the operator manual, agent-operating.md and poller-prompt.md.
- Finding 1, test first: I added a `--lost` case to `test_mesh_stale.sh`
  and watched it fail. Then `mesh-stale.sh --lost` skips any task that a
  `task.cancel` from its sender (the same `from:`) already names in its
  `cancels:`. So a task withdrawn with `CANCEL SENT` is never reported, and
  the lead never withdraws or resends it again. A cancel from anyone else,
  or a `task.request` that carries a `cancels:` line, does not count. The
  script's header and the mesh-check skill say so. PROCESS.md §11 and
  swe-lead.md's Lost tasks say it too. Both files now say a node is live
  while its last heartbeat is "at most 3 of its heartbeat intervals old",
  as PROTOCOL and `mesh-stale.sh` do.
- Finding 2, check first: in PROCESS.md §1, `templates/space/pod.yaml` and
  the swe-pod skill's set-up step 5, the placement is now a block mapping,
  one role per line. The librarian's `profile line <n>` therefore points at
  the entry, e.g. `build`, and `check.sh` never echoes the value. PROCESS.md
  §1's bullet says to write it that way. No other file shows the
  placement's form: I grepped both repos and the space for `placement: {`
  and found nothing left. `check.sh` is unchanged.
- Finding 3, test first: I wrote a new `tests/unit/test_mesh_archive.sh`
  and watched it fail against main's script. Then I added
  `tasks/classes/*/*.md` to `mesh-archive.sh`'s message sweep. The script's
  header and its step 1 comment, the only places that list the queues the
  sweep reads, now name class queues. PROTOCOL §9, the mesh-archive skill,
  agent-operating.md and poller-prompt.md list no queues, so they are
  unchanged. PROTOCOL §3 already says class messages are task messages for
  retention.
- I committed by path with both trailers through `git commit -F <file>`
  (lore-20261029-0002). Then I pushed `change/project-role-placement` in
  each repo. The remote head was already an ancestor in both, so neither
  push needed a rebase.

Branch heads pushed:
- agent-mesh `change/project-role-placement`: 58a3dad0e20a8c5d08301ed738ecc2b93dfff8d3
- swe-pod `change/project-role-placement`: 25cec72cd8814b266d4c0db01428601635f8093c

## Files
The merge commit and the fix range are separate, so the re-review can diff
the fix alone:

- agent-mesh merge commit: 5f1af6d99419cdd39a89ef24284777825df5c3bb, which
  merges origin/main 68cea10 into 8c6dd11. It carries only main's librarian
  archive-pass commit and has no edit of mine.
- agent-mesh fix range: `agent-mesh 5f1af6d..58a3dad` (e079e4f finding 1,
  58a3dad finding 3)
- swe-pod fix range: `swe-pod f0b1a43..25cec72` (findings 1 and 2)

Files:
- agent-mesh/skills/mesh-check/mesh-stale.sh: changed. `--lost` skips a
  task that a cancel from its sender names (`collect_cancels`, `withdrawn`).
  Header updated.
- agent-mesh/skills/mesh-check/SKILL.md: changed, the `--lost` bullet
- agent-mesh/tests/unit/test_mesh_stale.sh: changed, the new skip case
- agent-mesh/skills/mesh-archive/mesh-archive.sh: changed. The sweep reads
  `tasks/classes/*/*.md`, and its header and step 1 comment name class
  queues.
- agent-mesh/tests/unit/test_mesh_archive.sh: created
- swe-pod/PROCESS.md: changed. §1's placement is a block, and its bullet
  says write it so. In §11, live means at most 3 intervals old, and Lost
  tasks gains the cancel-once sentence.
- swe-pod/agents/swe-lead.md: changed, the same two §11 edits in Placement
- swe-pod/templates/space/pod.yaml: changed, the placement as a block
- swe-pod/skills/swe-pod/SKILL.md: changed, set-up step 5's placement as a
  block

## Test output
Red runs use the fixed test files against the script before the fix,
pointed at a copy taken from git (`git show HEAD:` or `origin/main:`). The
copy was removed after the run. Green runs use the same files at the heads
above. Each file ran alone, each under 60 s.

### test_mesh_stale.sh (finding 1)
- command: `bash tests/unit/test_mesh_stale.sh`
- red (mesh-stale.sh at 5f1af6d): 38 ok, 1 FAIL, exit 1, 10.5 s. The
  failing check, which got 1306, the withdrawn task:

  ```
  FAIL: --lost skips a task a task.cancel from its sender names, only that one (R8)
  got [0:ORPHANED 20261029T1300-0001 role:swe.test: running, its node not polling
  ORPHANED 20261029T1301-0001 class:linux-server: accepted, its node not polling
  ORPHANED 20261029T1305-0001 class:linux-server: running, its node not polling
  ORPHANED 20261029T1306-0001 class:linux-server: running, its node not polling
  ORPHANED 20261029T1307-0001 class:linux-server: accepted, its node not polling
  ORPHANED 20261029T1308-0001 class:linux-server: running, its node not polling
  UNCLAIMED 20261029T1417-0001 class:linux-server: posted 2800 s ago, bound 2700 s]
  ```

- green (58a3dad): 39 ok, 0 FAIL, exit 0, 12.7 s, including
  `ok: --lost skips a task a task.cancel from its sender names, only that one (R8)`.
  All of the old cases still pass.

### test_mesh_archive.sh (finding 3)
- command: `bash tests/unit/test_mesh_archive.sh`
- red (mesh-archive.sh at origin/main 68cea10): 6 ok, 4 FAIL, exit 1, 5.2 s

  ```
  ok: dry run: exit 0
    expected [1] got [0]
  FAIL: a finished class-queue task sweeps
  ok: with its status
  ok: a finished role-queue task still sweeps
    expected [1] got [0]
  FAIL: an unclaimed class-queue task is held
  ok: a running class-queue task is left
    expected [SUMMARY sweep 4 paths, hold 1] got [SUMMARY sweep 3 paths, hold 0]
  FAIL: the summary counts four paths and one hold
  ok: a dry run moves nothing
  ok: --apply: exit 0
    expected [1:1] got [1:0]
  FAIL: --apply: on origin the class-queue task is in the archive, not the queue
  4 check(s) failed
  ```

  At base, step 2's orphan pass swept the class task's status alone and left
  its message in the queue. That is the orphan PROTOCOL §9 forbids.
- green (58a3dad): 10 ok, 0 FAIL, exit 0, 5.0 s

### Placement form and refusal line (finding 2)
- command: save the script below as `c3b.sh` and run
  `bash c3b.sh <agent-mesh root> <swe-pod root>`. For each of the three
  files, it counts the flow-style `placement: {` lines and the role lines of
  each `placement:` block. Then it runs `check.sh` over a scratch space and
  bus on the template `pod.yaml`, with `build:` set first to a registered
  hostname and then to its agent id. It prints the key of the line the
  refusal names, never its value.

  ```
  # usage: c3b.sh <agent-mesh root> <swe-pod root>
  A=$1; W=$2
  for f in PROCESS.md templates/space/pod.yaml skills/swe-pod/SKILL.md; do
    printf '%s flow=%s block=%s\n' "$f" "$(grep -c 'placement: *{' "$W/$f")" \
      "$(awk '/placement:[[:space:]]*(#.*)?$/ { c = 0; inb = 1; next }
        inb && /^[[:space:]]+(spec|plan|lead|build|test|review|doc):[[:space:]]/ { c++; next }
        inb { printf "%s ", c; inb = 0 } END { if (inb) printf "%s ", c }' "$W/$f")"
  done
  for v in buildhost7 a1b2c3; do
    T=$(mktemp -d); mkdir -p "$T/bus/agents" "$T/sp/a"
    printf 'agent_id: a1b2c3\nhostname: buildhost7.example.org\n' > "$T/bus/agents/a1b2c3.yaml"
    printf 'id: proj:unit\nheader_profile: shareable\n' > "$T/sp/space.yaml"; git -C "$T/sp" init -q
    sed "s/build: local/build: $v/" "$W/templates/space/pod.yaml" > "$T/sp/a/pod.yaml"
    out=$(cd "$T" && HOME="$T" SPACE="$T/sp" BUS="$T/bus" sh "$A/skills/space-librarian/check.sh" a/pod.yaml)
    n=$(printf '%s\n' "$out" | sed -n 's#^REFUSED a/pod.yaml: profile line ##p')
    echo "$v: $out -> line ${n:-none} is [$( [ -n "$n" ] && sed -n "${n}p" "$T/sp/a/pod.yaml" | sed -e "s/:.*//" -e "s/^[[:space:]]*//")]"
    rm -rf "$T"
  done
  ```

- red (swe-pod f0b1a43):

  ```
  PROCESS.md flow=1 block=
  templates/space/pod.yaml flow=1 block=
  skills/swe-pod/SKILL.md flow=1 block=
  buildhost7: REFUSED a/pod.yaml: profile line 9 -> line 9 is [placement]
  a1b2c3: REFUSED a/pod.yaml: profile line 9 -> line 9 is [placement]
  ```

- green (swe-pod 25cec72), the expected output:

  ```
  PROCESS.md flow=0 block=7
  templates/space/pod.yaml flow=0 block=7
  skills/swe-pod/SKILL.md flow=0 block=7
  buildhost7: REFUSED a/pod.yaml: profile line 13 -> line 13 is [build]
  a1b2c3: REFUSED a/pod.yaml: profile line 13 -> line 13 is [build]
  ```

  The agent-id row also covers T1.TS3.

### Live-node wording and cancel-once sentence (finding 1, swe-pod)
- command, from the swe-pod root. For each file it counts the phrase, with
  newlines and runs of spaces folded. Use `get() { git show f0b1a43:$1; }`
  for red and `get() { cat $1; }` for green:

  ```
  for f in PROCESS.md agents/swe-lead.md; do t=$(get $f | tr '\n' ' ' | tr -s ' '); printf '%s younger=%s atmost=%s cancel-once=%s\n' $f "$(printf '%s' "$t" | grep -o 'younger than 3 of its heartbeat' | wc -l | tr -d ' ')" "$(printf '%s' "$t" | grep -o 'at most 3 of its heartbeat intervals old' | wc -l | tr -d ' ')" "$(printf '%s' "$t" | grep -o 'never shows again, so you withdraw and resend each task once at most' | wc -l | tr -d ' ')"; done
  ```

- red (f0b1a43):

  ```
  PROCESS.md younger=1 atmost=0 cancel-once=0
  agents/swe-lead.md younger=1 atmost=0 cancel-once=0
  ```

- green (25cec72):

  ```
  PROCESS.md younger=0 atmost=1 cancel-once=1
  agents/swe-lead.md younger=0 atmost=1 cancel-once=1
  ```

### Syntax
- `bash -n` passes for `skills/mesh-check/mesh-stale.sh`,
  `skills/mesh-archive/mesh-archive.sh`, `tests/unit/test_mesh_stale.sh` and
  `tests/unit/test_mesh_archive.sh`. `check.sh` is unchanged. swe-pod has no
  edited script.

### Full unit suite
Not run: the lead's dispatch says not to, since verify runs it. The two
changed or new test files above pass alone. The merge added no test file.

## Concerns
- In my earlier report, C1's first count looked for the flow-style line
  `placement: {spec: local, ... doc: local}` in PROCESS.md. Under the
  23:04Z ruling that count is now 0 by design. The block check above stands
  in for it: seven role lines, no flow line. Every other C1 to C10 phrase is
  unchanged. C3's original command still writes flow lines into its scratch
  `pod.yaml` and gives the same output, because `check.sh` is unchanged.
- `tests/unit/test_mesh_archive.sh` is a new file, and with
  `skills/mesh-archive/mesh-archive.sh` it lies outside T1's `touches:`.
  The 23:04Z ruling's "with a unit case" covers both.
- The `--lost` skip searches live messages only: direct inboxes, role queues
  and class queues, not `_archive/`. A cancel sent to a node that has
  stopped has no status, so mesh-archive holds it ("no status, not claimed")
  and never sweeps it while that node stays down. Once the node acts on it,
  the task ends `cancelled` and `--lost` no longer names it. A task with no
  `from:` is never skipped.

## Test suggestions
none
