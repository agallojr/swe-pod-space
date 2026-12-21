---
id: note-20261220T0207Z-2e60
title: Spec for the second round of fixes to the slimmed SWE Pod (swe-pod 68c1080)
category: notes
provenance: agent
contexts: []
tags: [swe-pod, agent-mesh, spec, adversarial-review, process-fixes, ad-hoc]
related: [20261220T0118Z-slim-the-process, note-20261107T1904Z-d8af]
discovered_by: agallojr/operator
discovered_on: 2026-12-20
retention: until-superseded
---

# review-2-fixes: make the slimmed SWE Pod work in ordinary use

- owner: agallojr
- repos: [swe-pod, agent-mesh], and the operator's guidance overlay in core
  for H4
- reviewed at: swe-pod `68c1080`, agent-mesh `c5eac1b`
- run: ad hoc against this spec, not a pod change (`PROCESS.md` §2)
- calls made: agallojr 2026-12-20, "for the open calls, do what you
  recommend" (see Calls made)
- approved: not yet; build starts on the operator's word (P3)

## Why

On 2026-12-20 a second adversarial review read the slimmed process as
delivered in swe-pod `68c1080`. It checked the files against the git gate,
the `swe-pod` skill's reader and the live spaces. It found rules that break
in ordinary use, rules that don't do what they say, gaps in the new tab
mode, and no check for version drift between nodes. A follow-up pass the
same day read agent-mesh `c5eac1b`, which runs the mesh poller and its
executors as CAS tabs; its findings are R19 to R23. Both reviews were given
in chat only, so each requirement's `found:` line carries its evidence.

The slim-down got these right, and this spec keeps them: the lead's
required reading fell from about 263 KB to about 98 KB, the mesh rules
moved out of the core, and a light change starts 2 agents instead of 4
to 5.

## Scope

In:

- swe-pod: `PROCESS.md`, `MESH.md`, the role files in `agents/`, the
  `swe-pod` skill and `status-format.md`, the record templates.
- agent-mesh: the `mesh-on` and `mesh-off` skills and the poller prompt,
  for R19 to R23, and anything R16 needs if its check can't live in the
  task's own text.
- The operator's guidance overlay in core: H4 only.

Out:

- Cost and token tracking (deferred on 2026-12-19), the paperwork floor of
  a light change (about 9 records), a fresh session per fix round, and the
  Opus-only rule itself (R23 only makes the mesh honor it).
- The wording tests still in proj-agent-mesh, proj-fvm-euler and
  proj-ch-improvements. The operator decides those separately.
- Heavy testing and new regression tests (P2).

## Requirements

### R1 Updating a change branch needs no force-push
When a repo's default branch has moved since the go, bringing `change/<id>`
up to date SHALL move the remote branch forward only, with no force-push.
- risk: at risk: every change whose main moves before the merge stops at
  integrate
- found: `PROCESS.md` §10 step 1 and `swe-lead.md` "Integrate" step 1 have
  a build task rebase the pushed branch. `swe-build.md` step 4 then retries
  the rejected push three times and reports BLOCKED. Carried over from the
  old process.

#### R1.S1 Main moved before the merge
- GIVEN `change/<id>` pushed at commit B, and `origin/main` moved from the
  go's base to M
- WHEN integrate brings the branch up to date
- THEN `origin/change/<id>` holds both B and M, the push was a fast-forward,
  and verify runs again at the new head

#### R1.S2 The update conflicts
- GIVEN the same, with one file changed on both sides
- WHEN the update is attempted
- THEN nothing is pushed, the task reports BLOCKED naming the file, and the
  lead takes it to the human

### R2 Pod git writes pass the git gate as written
Every `git add`, `commit` and `push` a role file prescribes SHALL name its
repository by a literal absolute path, so it runs from any working folder
and the git gate admits it on the first try.
- risk: at risk: a builder's commit is denied, or lands in the wrong repo
- found: `swe-build.md` step 4 gives bare `git add`, `commit` and `push`,
  and `swe-doc.md` reuses them. A tab opens in the space checkout, and a
  `cd` before a gated git op is denied (lore-20261117-0001).

#### R2.S1 A builder in a tab
- GIVEN a builder tab whose working folder is the space checkout
- WHEN it commits and pushes its task's files as its role file says
- THEN the commit is on `change/<id>` of the code repo, the space repo is
  untouched, and the gate denied nothing

### R3 The lead may write the late spec lines
The lane rules SHALL let the lead write the spec's `size:`, `integrated:`
and `abandoned:` lines and a spike's write-up in `notes/`, each on the
human's word where `PROCESS.md` asks for it. The librarian SHALL file them
with no lane refusal.
- found: the table in `PROCESS.md` §9 limits the lead to `approved:` in
  the spec, while `swe-lead.md` "Writes" claims `integrated:`. Once a spec
  tab has closed, `abandoned:` and `size:` have no writer.
  `status-format.md` gives the spike write-up to the lead, whose lane lacks
  `notes/`.

#### R3.S1 Throw it away
- GIVEN a building change whose spec author's tab has closed
- WHEN the human says "throw it away" and confirms
- THEN the spec has `- abandoned: <handle> <UTC> <reason>`, filed with no
  `refused` line

#### R3.S2 A size change mid-change
- GIVEN a light change and the human's word to make it full
- WHEN the lead records it
- THEN the spec's size line reads `full`, the ledger has
  `size light -> full by <handle>`, and nothing was refused

### R4 One form per ledger event
Each ledger event SHALL have one form, given in the ledger template, and
every file that tells an agent to write that event or reads it SHALL use
that form.
- found: `swe-lead.md` "The ledger" says reviews and the merge have "no
  fixed form". `SKILL.md` §1.5 closes a review only from
  `T<n> review: <spec ok|spec issues>; <counts>`.

#### R4.S1 A review the reader sees
- GIVEN a lead that records a review as its own role file says
- WHEN `STATUS.md` is regenerated
- THEN the task's review shows as closed when it has no open Critical or
  Important finding

### R5 Each task works in its own checkout
A build or doc task SHALL work in a checkout that no other running task
writes to. No pod task SHALL switch the branch of the operator's own clone,
or write files in it.
- risk: at risk: test output that mixes two builders' work, or the
  operator's clone left on a change branch
- found: nothing in `PROCESS.md` or the role files makes a per-task
  checkout, and the rewrite dropped the old line "work in your own clone or
  worktree". `PROCESS.md` §10 step 6 deletes per-change clones that no step
  makes. `swe-build.md` step 4 already works around "another task's work in
  a shared checkout".

#### R5.S1 Two builders at once
- GIVEN T1 and T2 of one change dispatched together, touching different
  files
- WHEN both run their unit suites
- THEN each run sees only its own task's edits on top of the branch head

#### R5.S2 The operator's clone
- GIVEN the operator's clone of the repo on main with an uncommitted edit
- WHEN a change's tasks run and finish
- THEN that clone is still on main with the edit intact

#### R5.S3 Cleanup
- GIVEN a change that has been integrated or abandoned
- WHEN integrate's prune step runs
- THEN no checkout made for its tasks remains

### R6 Stalled is measured against today
A change with no ledger event in the 14 days before now SHALL be reported
as stalled whenever someone asks where things stand. `STATUS.md` SHALL
carry no stalled flag, so it stays a function of the records alone.
- found: `status-format.md` measures stalled against "As of", the newest
  record in the space, not today. Every record in proj-aiaa-4q26 is from
  2026-11-04, so after 45 idle days neither of its changes is flagged.
  `STATUS.md` is regenerated only when something is filed, which a stalled
  change never is.

#### R6.S1 A space where everything stalled together
- GIVEN proj-aiaa-4q26 as it stands, on 2026-12-20
- WHEN the human asks "where are we?"
- THEN both open changes are reported stalled since 2026-11-04, and the
  human is asked whether to finish, merge or abandon each

#### R6.S2 Asked once
- GIVEN the human was asked about a stalled change and gave no answer
- WHEN they ask "where are we?" again the same day
- THEN the change is still reported stalled, and the question is not asked
  again for 14 days

### R7 Only the human parks a Critical or Important finding
A Critical or Important finding SHALL stay open until a fix closes it or
the human's word parks it. The lead SHALL NOT park one on its own. With no
operator present, the task waits.
- risk: at risk: a Critical defect merged on the lead's say alone
- found: `PROCESS.md` §7 says "at the cap, stop and rule on each open
  finding", and a `Ruling: T<n> open findings` line zeroes the task's counts
  (`status-format.md`, "Open findings"). The next sentence of §7 says to go
  back to the spec instead.

#### R7.S1 At the cap, nobody present
- GIVEN a light task at fix round 2/2 with one Important finding open, and
  no operator present
- WHEN the lead reaches the cap
- THEN no ruling parks it, the task is held, `STATUS.md` shows Important 1,
  and the change is not verified

#### R7.S2 The human parks it
- GIVEN the same, and the human says to park it
- WHEN the lead records it
- THEN the ledger line says `on <handle>'s word`, the count drops to 0, and
  the final report lists the finding under Parked findings

### R8 A test that already fails at the base is no bar
Verify SHALL also run each affected repo's unit suite at the base. A test
that fails at both base and head SHALL be recorded as failing at base, and
SHALL NOT keep the evidence from being green. A test that passes at base
and fails at the head SHALL.
- found: `PROCESS.md` §8 and `SKILL.md` §1.6 need every unit suite to pass,
  with no comparison against the base

#### R8.S1 Already red at base
- GIVEN main with one unit test already failing, and a change that leaves
  it failing and adds passing tests
- WHEN verify runs
- THEN the evidence is green and lists that test as failing at base

#### R8.S2 Broken by the change
- GIVEN a test that passes at base and fails at the head
- WHEN verify runs
- THEN the evidence is not green

### R9 A build task not marked at risk is done when it reports
A build task with no at-risk mark SHALL count as done once it has reported
and its commits check out. Findings the whole-change review makes on it
come back as a fix round.
- found: the plan template's done-when, and the example in `PROCESS.md` §5,
  end "the review that covers it has no Critical or Important finding". For
  a task not marked at risk, that is the whole-change review, which comes
  after verify, and verify waits on every build task. `SKILL.md` and
  `status-format.md` already count such a task done on report, so the text
  and the skill disagree.

#### R9.S1 Two unmarked tasks reported
- GIVEN a full change with T1 and T2, neither at risk, both reported
- WHEN the lead looks for the next task
- THEN verify is ready, and the plan's done-when text agrees with
  `STATUS.md`

### R10 Light changes route every failure to a role they can dispatch
In a light change, `PROCESS.md` §8's routing SHALL say who handles each
kind of failure. A failure that needs a test agent SHALL get a fresh one,
dispatched for that failure alone.
- found: §8 sends harness errors, flaky results and disputed tests to the
  test agent, which a light change without blind tests doesn't have

#### R10.S1 A harness error in a light change
- GIVEN a light change with no blind tests whose verify hits a harness
  error
- WHEN the lead routes it
- THEN a fresh test agent is dispatched with a brief for that error alone,
  and the ledger has the dispatch line

### R11 Light changes decide which blind tests are kept
Before integrate, each blind test of a light change SHALL carry a keep or
not-kept decision, and the kept tests SHALL join `tests/` at integrate.
- found: keep is a column of the plan's test map. A light change has no
  plan, so its blind tests never join the regression suite.

#### R11.S1 A kept physics test
- GIVEN a light change with one blind test of an at-risk physics
  requirement, marked keep
- WHEN the change integrates
- THEN that test is in `tests/<id>/`, and the final report lists it as kept

### R12 Verify runs again after a light fix round
After a fix round in a light change, verify SHALL run again at the new
heads before the change counts as verified. The fix round's brief SHALL say
which agent runs it.
- found: `PROCESS.md` §7 ends a fix round with a review of the fix diff
  only. Nothing says who verifies again in a light change.

#### R12.S1 One fix round
- GIVEN a light change whose review found one Important finding, fixed in
  round 1
- WHEN the review of the fix diff passes
- THEN a new evidence record at the new heads exists before `STATUS.md`
  shows the change as verified

### R13 The lead resumes on its own when a tab member finishes
With members in tabs, the lead SHALL pick up a member's record and act on
it within 5 min of the record being written, with no prompt from the human.
- risk: at risk: every pod stops after each dispatch until someone notices
- found: a background subagent wakes its parent when it finishes, but a tab
  doesn't, and CAS's "Worker finished" notice goes only to coordinator
  sessions. `swe-lead.md` "Visible sessions" step 4 says to look "each
  cycle", though a lead has no cycle, and says Monitor "may" wait.
  `MESH.md` §3's lost-task check is also tied to "each cycle".

#### R13.S1 The builder finishes while the lead is idle
- GIVEN a light change whose builder tab was opened, and the lead's turn
  has ended
- WHEN the builder writes `T1-report.md`
- THEN within 5 min the lead has checked it, filed it and dispatched the
  reviewer, with no message from the human

### R14 Tab prompts carry the role's limits
A member's tab prompt SHALL state every limit of its role that a tab
doesn't enforce. A reviewer's says it edits nothing it reviews. A
blind-test writer's says what it must not read. Every member's says which
git commands it may run.
- found: the operator's guidance says the prompt restates these limits.
  `swe-lead.md` "Visible sessions" step 3 lists what the prompt holds, and
  leaves them out.

#### R14.S1 A reviewer's tab
- GIVEN a reviewer opened in a tab
- WHEN its prompt is read
- THEN it says the reviewer changes nothing it reviews, and writes only its
  review record and, when verifying, the evidence

### R15 Tabs exactly where the operator's guidance asks for them
`PROCESS.md` SHALL run members in tabs only where the operator's guidance
turns tab mode on. When tabs are required but can't open, the lead SHALL
hold and tell the human, rather than fall back to a mode the guidance
forbids.
- found: `PROCESS.md` §9 turns tabs on wherever CAS is active, but the
  operator's words limit them to one macos-laptop node. `swe-lead.md`
  "Visible sessions" step 1 falls back to subagents when CAS's worktree
  setting is on, which the guidance forbids there.

#### R15.S1 CAS on another node
- GIVEN a node running CAS whose guidance doesn't ask for tabs
- WHEN the lead dispatches
- THEN members run as background subagents

#### R15.S2 The worktree setting is on
- GIVEN the node with tab mode on, and CAS's worktree setting on
- WHEN the lead dispatches
- THEN nothing is dispatched, and the human is told why and what to change

### R16 A mesh task runs only on the lead's swe-pod version
A pod task posted to the mesh SHALL name the lead's swe-pod commit, posted
only from a clean checkout at origin's tip. An executor whose swe-pod is at
another commit SHALL NOT run the task's role: it SHALL wait for its node's
own update (one scan) and, if the commits still differ, report BLOCKED
naming both. It SHALL NOT move the checkout itself.
- risk: at risk: a new-style brief run by an old role file, with no sign
- found: with pins gone, nodes update swe-pod with
  `git submodule update --remote --merge` (the bus's `pullmesh` alias), so
  each node runs whatever it last pulled. `MESH.md` §2's Context names the
  role definition, but no swe-pod commit.

#### R16.S1 The executor catches up
- GIVEN a lead at swe-pod C2, origin's tip, and a linux-server node that
  tracks the tip, still at C1
- WHEN that node claims a pod task
- THEN it waits, its next scan moves swe-pod to C2, and it runs the role
  with its result naming C2

#### R16.S2 The executor can't match
- GIVEN a node that tracks the bus's pins, with swe-pod pinned at C1
- WHEN it claims the task
- THEN it runs nothing and reports BLOCKED with both commits, before
  reading the role file

### R17 Blind tests may check a script's behavior
A requirement marked at risk whose expected result is the observable
behavior of a script or program (exit status, output or files written, on
fixed inputs) MAY get blind script-class tests. A test of the wording of a
document or rule SHALL stay banned.
- found: `PROCESS.md` §8 bans blind tests for "plumbing and orchestration".
  That covers mesh shell code, where reviews found real bugs. The tests
  proj-agent-mesh keeps check how `mesh-stale.sh` behaves, not wording.

#### R17.S1 A script's behavior
- GIVEN an at-risk requirement that `mesh-stale.sh --live <class>` prints
  the count of live nodes, on a fixture bus
- WHEN the plan is written
- THEN it may hold a blind script-class test of that, written by the test
  agent from the spec

#### R17.S2 Wording
- GIVEN a requirement that `PROCESS.md` say a thing in so many words
- WHEN the plan is written
- THEN no test of that wording is planned

### R18 Each rule is stated in one place
Each process rule SHALL be stated in full in one file, and every other file
SHALL cite it rather than restate it. The copies that already disagree
SHALL be brought into agreement.
- found: the harness-error rule appears in 8 files, and the "heavy" rule in
  5. The `abandoned:` line has three formats: with a handle in
  `PROCESS.md` §5 and `swe-spec.md`, without one in the spec template.
  `MESH.md` §4 uses `needs:` where every other file uses `after:`.
  `swe-lead.md` has the lead read all six other role files and every
  template, about 47 KB of its 98 KB.

#### R18.S1 Looking up one rule
- GIVEN the process files after this work
- WHEN anyone looks for the harness-error rule
- THEN its full statement is in one file, and the others cite that file's
  section

#### R18.S2 The lead's reading
- GIVEN the lead's definition after this work
- WHEN the lead writes a record or briefs a role
- THEN it reads only that record's template or that role's file

### R19 A poller tab that has stopped polling can be replaced
When this node's poller tab is open but its node has not polled within 3
heartbeat intervals, `/mesh-on` SHALL close that tab and start a new
poller, and `/mesh-off` SHALL say that the poller has stopped polling
instead of waiting on the stop sentinel.
- risk: at risk: the node stays silently deaf, and neither command recovers
  it
- found: `mesh-on` step 2 starts no second poller while
  `~/.mesh-poller-session` names an open tab, and `mesh-off` by default
  leaves the tab to the sentinel. A poller whose model has ended its turn
  keeps its tab open, but reads no sentinel and polls nothing: the failure
  of lore-20261107-0001, which a tab does not prevent.

#### R19.S1 /mesh-on with a deaf poller
- GIVEN a poller tab open on this node, and the node's `last_poll` 50 min
  old with the default 15 min heartbeat
- WHEN the operator runs `/mesh-on`
- THEN the old tab is closed, a new poller tab opens, and the operator is
  told the old one had stopped polling

#### R19.S2 /mesh-on with a live poller
- GIVEN a poller tab open, and `last_poll` 5 min old
- WHEN the operator runs `/mesh-on`
- THEN no second poller starts, and the operator is told the tab's name

### R20 Stopping a tab poller now closes every executor tab it opened
When the operator stops a tab poller at once, every executor tab that
poller opened and that is still open SHALL be closed, and the operator
SHALL be told which tasks are left `running` on the bus.
- found: `mesh-off` closes executor tabs "whose title is a task id the
  poller ran", but the poller titles them `[<role>] <id>`, so role-queue
  executors are missed. A tab outlives its opener: an executor left open
  keeps working, and writes its result into a workers folder no poller
  scans any more.

#### R20.S1 Stop now with two executors running
- GIVEN a tab poller running executors `[librarian] <id1>` and
  `[swe.build] <id2>`
- WHEN the operator runs `/mesh-off` and asks to stop it now
- THEN the poller tab and both executor tabs are closed, and the operator
  is told that `<id1>` and `<id2>` stay `running` and how to cancel them

### R21 An executor tab that never starts fails its task at once
When an executor tab's spawn comes back pending and the tab never receives
its first prompt, the poller SHALL fail that task on its next scan, not
when the task's deadline passes.
- found: the poller writes the session id "pending or not" and never spawns
  again. Nothing checks `list_sessions` `session_start` later, so a tab that
  never started holds a worker slot until `timeout_min`, such as 120 min.

#### R21.S1 A spawn that never delivers
- GIVEN a task whose executor spawn returned pending, and whose
  `session_start` later shows the first prompt not delivered
- WHEN the poller next scans
- THEN the task's status is `failed` with an error naming the tab start,
  and its worker slot is free

### R22 What mesh-off says about tasks left running is true
Every task a stop leaves `running` SHALL be named to the operator, with the
command that settles it, and `mesh-off` SHALL NOT claim that a new poller
settles it.
- found: `mesh-off` says a task left running is settled by "a
  `task.cancel` or a new poller's claim rules". The poller prompt says a
  restarted poller starts with no workers, and a task an earlier poller left
  `running` "stays as it is".

#### R22.S1 After a stop now
- GIVEN a stop now that left task `<id>` running
- WHEN `/mesh-off` finishes
- THEN its report names `<id>` and gives the `mesh-withdraw.sh` or
  `task.cancel` step that settles it

### R23 Pod roles run on Opus on the mesh too
An executor that runs a task with a `pod_role:` SHALL run on Opus, whatever
model this node's other executors use.
- found: `PROCESS.md` §3 says every role runs on Opus. The poller starts
  every executor on one model, `MESH_EXECUTOR_MODEL` or the opening
  session's, and an executor acts as the role itself, so a node set to
  another model runs pod roles on it.

#### R23.S1 A node whose executors run on Sonnet
- GIVEN a node with `MESH_EXECUTOR_MODEL` set to Sonnet
- WHEN it claims a task with `pod_role: swe.review`
- THEN that task's executor runs on Opus, and its result names the model

## Housekeeping

Small fixes, each done when its line holds:

- H1 The `pod.yaml` example in `PROCESS.md` §1 shows `branch:` only for a
  repo whose default branch isn't main.
- H2 The mark for "not at risk" is no longer `small`, a retired size name,
  in the plan template, the spec template or `PROCESS.md` §5.
- H3 Two verify runs in the same minute get different evidence ids, and the
  skill still finds the latest. Evidence ids are `ev-<UTC>` to the minute
  today, though the space's `AGENTS.md` promises ids with 4 hex digits.
- H4 Guidance rule G1 in the operator's overlay covers doc agents' pushes
  to `change/<id>`, not only build agents'.
- H5 The Status section of decisions/20261220T0118Z-slim-the-process.md
  gives the delivered commits (swe-pod `68c1080`, agent-mesh `c5eac1b`) and
  what this space still holds uncommitted.

## Quality

### Q1 Edited scripts parse
- check: `bash -n` on each edited shell script, and a syntax check of each
  edited Python or YAML file; passing is no error.

### Q2 STATUS.md changes only where this spec says it should
- check: regenerate `STATUS.md` for proj-ch-improvements with the edited
  skill, as a dry run; passing is text identical to the committed file,
  except for lines R6 or R8 change, each named.

### Q3 Stalled is reported
- check: ask "where are we?" of proj-aiaa-4q26 with the edited skill;
  passing is R6.S1.

### Q4 A new space still sets up
- check: `new-space.sh --dry-run --local` for a throwaway name; passing is
  a plan printed with no error and nothing written.

### Q5 The process files don't grow
- check: the bytes of `PROCESS.md`, `MESH.md` and `agents/*.md` together;
  passing is at most 78327 bytes (their total at `68c1080`), or a line in
  the change's write-up saying what grew and why.

### Q6 Scenarios checked by reading
- check: a reviewer walks each scenario above against the edited files;
  passing is each scenario traced to the lines that make it hold.

### Q7 One task through tab mode, on the operator's call
- check: with the operator's go, since it starts a poller, run `/mesh-on`
  in CAS on the macos-laptop node, post one trivial task to its direct
  inbox, then `/mesh-off`; passing is an executor tab that opens, writes its
  result, closes itself, and a `done` status on the bus. This is the first
  run of tab mode with no human present, and the first test of a tab
  closing itself.

## Planning instructions

- P1: Ad hoc, not a pod change. No plan, briefs or ledger for this work,
  and no entry in `STATUS.md`.
- P2: No heavy testing. Run only the Quality checks above: no solver runs,
  no agent-class or live-class tests, no new regression tests.
- P3: Adversarial reviews of this spec, and of the work done against it,
  run on the operator's call, and build starts on the operator's word.
- P4: No commit, push or pin bump without the operator's word.
- P5: Keep the process small (Q5). A fix that needs a new paragraph
  replaces one.

## Approaches

- **R1, updating the branch.**
  - Recommended: merge the default branch into `change/<id>`. It is one
    fast-forward push, and history is kept.
  - Rebasing onto a new branch name breaks the one-branch rule.
  - Having the human rebase and force-push puts the work back on the
    operator.
- **R5, keeping tasks apart.**
  - Recommended: one detached git worktree per task, which the lead makes
    from `origin/change/<id>` in a folder the node's git gate allows. The
    task pushes `HEAD:change/<id>`, and the lead removes the worktree at
    prune. It is detached because git won't check out one branch in two
    worktrees.
  - A full clone per change is what left about 300 MB behind on
    2026-12-19.
  - Running build tasks one at a time is simplest, but gives up
    parallelism.
  - A trap with worktrees: a repo's venv lives in the main clone, and an
    editable install there imports the main clone's source, not the
    worktree's. A test could pass against the wrong code, so the brief must
    say how to run the suite against the worktree.
- **R13, waking the lead.**
  - Recommended: at each dispatch, the lead starts a Monitor on the record
    paths it is waiting for.
  - The lead could run as a CAS coordinator, which gets "Worker finished"
    notices but has to be started from the Desktop's coordinator flow.
  - Members could stay background subagents, giving up the tabs.
- **R16, the version check.**
  - Recommended: put the check in the task's Goal, which the lead writes.
    It then works even when the executor's role files are old, and an old
    role file can't carry a new check. The poller's pod line tells the
    executor to run that check before it reads the role file.
  - The executor can't fast-forward swe-pod itself: the poller's scan moves
    swe-pod each cycle, to origin's tip or to the bus's pin, and would undo
    it within 150 s. Hence the wait and the lead's tip-only posting.
  - Putting it in the role files misses exactly the old ones.
  - agent-mesh's executor prompt works too, but ties the product to
    swe-pod.
- **R6, asking once.** A `stalled ask` ledger line that the stalled measure
  skips, but that stops the question being asked again for 14 days.
- **R8, the run at base.** Run each unit suite at base once per change, and
  reuse that result while the base is unchanged, so verify doesn't double
  its unit-suite time.
- **R19, spotting a deaf poller.**
  - Recommended: `/mesh-on` reads this node's `last_poll` age with
    `mesh-stale.sh`, which already measures it for `mesh-check`.
  - A local heartbeat file the poller touches each scan would work too,
    but duplicates what the bus already records.
- **R20, finding executor tabs.**
  - Recommended: close them by the session ids the poller already writes to
    each worker's `executor` file, with the workers folder's path written
    beside the poller's session id so `/mesh-off` can find it.
  - Matching titles is what fails today.
- **R22, settling tasks left running.**
  - Recommended: `/mesh-off` names them and gives the step that settles
    each.
  - A new poller could fail its node's orphaned `running` tasks at
    startup, but would wrongly fail those of a second poller still running
    on the node in subagent mode.
- **R23, the pod model.**
  - Recommended: the poller opens a task with a `pod_role:` on Opus.
  - Naming the model in the task's Goal doesn't work: an executor can't
    change its own model.

## Calls made

On 2026-12-20 the operator said, of the open calls, "do what you
recommend". So:

- The work runs ad hoc against this spec, filed as a note rather than as a
  pod change.
- Every requirement is in, R1 to R23, with H1 to H5.
- R17 stays: blind tests may check a script's observable behavior, and
  wording tests stay banned. This widens the rule approved on 2026-12-19.
- R18 is done in full: one copy of each rule, not only the three copies
  that disagree.
- R16: an executor that is behind fast-forwards; any other mismatch is
  BLOCKED. Changed during the build, 2026-12-20: the poller's scan would
  undo a fast-forward, so the executor waits one scan instead (R16 above).
- R7: the lead may still park Minor findings by one ruling.
- R8: a run at base once per change, reused while the base is unchanged.
- `SPEC.md` stays as it is, with its note.
- agent-mesh `c5eac1b` got its adversarial pass the same day; its findings
  are R19 to R23.

## Build status

Built on 2026-12-20, ad hoc, by four sessions with one file set each and a
shared list of forms, then reconciled by the opener. Delivered on
2026-12-20 to `main`: swe-pod `afc5b4d`, agent-mesh `4e2b277` and
`ba85122`; then pin mode removed in agent-mesh `add8bf1` and swe-pod
`5311a50`. The third review (note-20261220T0415Z-5b59) found what these
left broken; its fixes are note-20261220T0419Z-e5f9.

- R1 to R23 and H1 to H5 are in. swe-pod: `PROCESS.md`, `MESH.md`, all
  seven role files, the `swe-pod` skill, `status-format.md`, the record
  and space templates. agent-mesh: `mesh-on`, `mesh-off`, the poller
  prompt, and `skills/mesh-check/mesh-stale.sh`.
- Changed from the spec while building:
  - R16: the executor waits one scan instead of fast-forwarding swe-pod,
    and the lead posts only from origin's tip (R16 and Approaches above).
    The poller's pod line now runs the Goal's check before the role file
    is read.
  - R5 covers every local task that writes or runs code, verifiers
    included, and a verifier's base run checks out the base in its own
    worktree.
  - R8's base is `git merge-base origin/<default> <head>`, so an update
    by R1 moves it to the merged default-branch commit, not to the head.
  - The lead treats a pending tab spawn as failed only once
    `session_start` shows it failed or undelivered after 60 s; every
    spawn comes back pending first.
- Found and fixed while building: `mesh-stale.sh` dropped its
  `NOT POLLING` and `NO LAST POLL` lines for any node whose id or context
  holds a `t` (BSD sed reads `[^\t]` as "not `\` or `t`"), which hid
  macos-laptop nodes from `mesh-check`, `mesh-withdraw.sh` and R19. Its
  unit tests and `mesh-withdraw.sh`'s, 98 checks, pass. `PROCESS.md` §11
  again says a repo added to `pod.yaml` needs a new grant.
- Checks: Q1 pass (every edited or touched script parses). Q2 pass for
  this spec: the edited skill builds the same text as the `68c1080` one
  for proj-ch-improvements; its committed STATUS.md predates `68c1080`
  and differs in 4 lines from that release's format. Q3 pass (R6.S1).
  Q4 pass. Q5 pass, 76008 bytes. Q6 partly: the opener read the diffs of
  `PROCESS.md`, `MESH.md`, `swe-lead.md`, `swe-build.md` and the
  agent-mesh files against their requirements; the other role files, the
  skill and the templates were checked by the sessions that wrote them.
  Q7 not run: it needs the operator's go.
- Before Q7: a node that tracks tips detaches `swe-pod` and `product` at
  origin's tip on its first scan, keeping uncommitted edits but leaving
  HEAD detached. Commit first.
- Left as found:
  - proj-ch-improvements' latest evidence gives regression results under
    `scenarios:`, which the `68c1080` reader doesn't read, so
    `add-mps-kernel-loader` can't show verified without a new verify or
    the operator's ruling.
  - proj-aiaa-4q26's ledgers hold lines in no ledger form, such as
    `T4 review of fix round 1`, so its T4 shows Important 1 open.
  - A subagent-mode stop now in `/mesh-off` doesn't name the tasks it
    leaves `running`.
  - Live spaces' `AGENTS.md` other than this one still promise 4-hex ids
    for evidence.
