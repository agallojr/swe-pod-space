---
id: note-20261220T0415Z-5b59
title: Third adversarial review of the SWE Pod (swe-pod 5311a50, agent-mesh add8bf1)
category: notes
provenance: agent
contexts: []
tags: [swe-pod, agent-mesh, adversarial-review, process-review, mesh, tabs]
related: [note-20261220T0207Z-2e60]
discovered_by: agallojr/operator
discovered_on: 2026-12-20
retention: until-superseded
---

# SWE Pod adversarial review 3

- reviewed at: swe-pod `5311a50` (plus one uncommitted edit to
  `agents/swe-lead.md`, the CAS project icon), agent-mesh `add8bf1` (plus
  one uncommitted edit to `skills/mesh-on/poller-prompt.md`, the same icon)
- method: read the files, walked a light change and a full change (two
  parallel builders, a blind-test task, verify placed on `linux-server`)
  as each agent would, fed the prescribed gated git commands to
  `hooks/git-gate.py` on stdin, ran `access.sh` read-only on this space and
  `new-space.sh --dry-run --local --no-mesh` once, and checked the live
  spaces' records. No pod, tab, poller or mesh task was run.
- reviewed on: 2026-12-20, about 04:15Z

## Summary

The core light flow holds: spec, go, branch, a builder in its own worktree,
one reviewer who also verifies, the ledger forms, the status reader and the
gate all agree for a first-round build and review. What breaks is anything
that happens a second time (fix rounds, send-backs, a re-verify), every test
task in tab mode, and the mesh path for anything that is not a build or doc
task: a verify on `linux-server` has no code to run, and the lead has no way
to learn it finished. Five findings break in ordinary use, six are rules
that don't do what they say, five are gaps, and nine are nits.

## Findings, most severe first

### F1 A mesh verify, test or review task has no code checkout (breaks in ordinary use)

- **Scenario.** The human says "run the tests on the Linux server". The lead
  posts verify (`pod_role: swe.test`, no git grant) to `class:linux-server`.
  The poller loads the space and makes a code checkout only for a task with
  a git grant, which only build and doc tasks get. The executor's standing
  prompt says "Do NOT touch git". `swe-test.md` says to verify "in `<wt>`",
  and its git list is `fetch`, `log`, `ls-remote` and `checkout --detach`,
  with no `clone`. The executor either clones against both rules or stops
  with BLOCKED or NEEDS_CONTEXT. The same holds for a blind-test writer's
  run at base and for a light change's reviewer-verifier placed on the mesh.
  Past mesh verifies worked only because the lead's brief said to clone
  (the ch-improvements space's bake-off-ch-heat-steps change, its T6
  brief), which the current templates and role files don't provide for.
- **Evidence.** swe-pod `MESH.md` §2 "Git grant" (checkout only under a
  grant); agent-mesh `skills/mesh-on/poller-prompt.md` steps 4b3 and 4d
  (clone only for a granted task) and the executor's standing instruction
  (line 774); swe-pod `agents/swe-test.md` "Verify mode" and "Never";
  `agents/swe-review.md` "Verify (light change)" and "Never".
- **Fix.** For every pod task with `project:` and a commit set, have the
  poller clone each spec repo read-only into `«STAGING»/code/<repo>` (no
  grant), and have the brief name it as "the checkout your task gives you".

### F2 The lead never learns that a mesh task ended (breaks in ordinary use)

- **Scenario.** The lead posts T5 verify to `linux-server` and its turn ends.
  The node finishes 40 min later; the status and result sit on the bus's
  origin. Nothing re-invokes the lead: the Monitor rule covers tabs only,
  and MESH.md §3 runs only "whenever you resume". If this node runs no
  poller, nothing even pulls the bus here, and the lead's own git list has
  no `pull`. `STATUS.md` shows T5 dispatched until the human writes, and
  then nothing tells the lead where the result and its `files:` live.
- **Evidence.** swe-pod `agents/swe-lead.md` "Tabs" step 4 (Monitor for
  tabs only), "Placement" (no wait step), "Never" (git list);
  `MESH.md` §2 "Results", §3.
- **Fix.** At each mesh dispatch, arm a Monitor that fetches the bus every
  60 s to 120 s and fires when `status/<task id>.json` on origin is
  terminal; name the outbox path of the result and its files.

### F3 Fix rounds and send-backs reuse their record paths and worktree (breaks in ordinary use)

- **Scenario.** In a light change T2's review finds one Important finding.
  The lead opens a fix-round builder tab for T1 and arms
  `until [ -f .../T1-report.md ]`, which returns at once on the round-1
  report still in the checkout; the lead acts on the old report. The new
  worktree `<pods folder>/<id>-T1` already exists, so `git worktree add`
  fails. The fix-round reviewer's `T2-review.md` and worktree collide the
  same way, as do a NEEDS_CONTEXT send-back, an integrate update task and a
  re-planned `plan.md`. No file names a path, task number or worktree for
  a second round.
- **Evidence.** `agents/swe-lead.md` "Checkouts", "Tabs" steps 4 and 5;
  `PROCESS.md` §6 (report path), §7 (review path, fix loop);
  `templates/records/brief.md` "Result goes to".
- **Fix.** Name round files `T<n>-report-r<r>.md` and
  `T<n>-review-r<r>.md`, the worktree `<id>-T<n>-r<r>`, and arm the Monitor
  on the new path.

### F4 A test task's record path can't be monitored (breaks in ordinary use, tab mode)

- **Scenario.** A blind-test task T3 runs in a tab. Its report goes to
  `changes/<id>/evidence/<YYYYMMDDTHHMMZ>-T3-report.md`, the minute chosen
  by the agent when it writes. The lead must arm `until [ -f <path> ]` at
  dispatch and can't know the path; a glob fires on an earlier T3 report
  after any re-dispatch.
- **Evidence.** `agents/swe-test.md` "Returns"; `templates/records/test-brief.md`
  "Result goes to"; `agents/swe-lead.md` "Tabs" step 4.
- **Fix.** Let the brief fix the report's name (for example
  `evidence/T<n>-report[-r<r>].md`, or a UTC the lead picks), and monitor
  that.

### F5 A full change's verify agent can't run the done-when checks or compute `touched:` (breaks in ordinary use)

- **Scenario.** The plan maps R2.S1 to `T1 done-when`. The verify brief
  carries the test map row, which names `T1 done-when` but not its command;
  the plan entry with the command is in `plan.md` and T1's brief, and the
  test brief's fixed last line forbids reading `plan.md`, any other brief
  and "any code-repo diff". Verify also needs `touched:` from
  `git diff --name-only <base> <head>`, and `diff` is not in `swe-test.md`'s
  git list. Either the agent breaks its brief, or R2.S1 gets no result and
  `touched:` is missing, so the evidence is never green.
- **Evidence.** `templates/records/test-brief.md` "Test map" and last line;
  `PROCESS.md` §8 "Verify"; `skills/swe-pod/SKILL.md` §1.6 "Touched paths";
  `agents/swe-test.md` "Never".
- **Fix.** Give the test brief a `## Checks` section with each done-when
  command verbatim and each repo's base and head, add `diff` and
  `merge-base` to the test agent's git list, and limit the last line to
  writing mode.

### F6 The lanes table refuses the builder's and writer's reports (a rule that doesn't do what it says)

- **Scenario.** The lead files "only what the task's role writes". The
  build lane is "code, unit tests, shipped docs on `change/<id>`" and the
  doc lane "user-facing docs on `change/<id>`": neither holds
  `tasks/T<n>-report.md`, so a literal lead records
  `refused changes/<id>/tasks/T1-report.md: lane`. The test report was
  moved into `evidence/` precisely to stay "in its lane", which shows the
  table is meant literally. The spec lane lacks `plan.md`, which the spec
  author writes by default in a full change, and the lead's row lacks the
  handoffs, `standards.md`, the access grant, `STATUS.md` and `intent.md`
  that `swe-lead.md` "Writes" gives it.
- **Evidence.** `PROCESS.md` §9 "Lanes"; `PROCESS.md` §5 "Plan";
  `templates/records/report.md` comment; `agents/swe-lead.md` "Writes" and
  "Checking and filing" step 3.
- **Fix.** Add each role's report (and the spec author's `plan.md`) to its
  lane, and make the lead's row cite `swe-lead.md` "Writes".

### F7 The plan template runs verify before the docs, so every full change with a doc task verifies twice (a rule that doesn't do what it says)

- **Scenario.** Verify is `after:` every build and test task; the doc task
  is `after:` the build tasks only; the whole-change review waits on both.
  The writer's commits move the branch head after (or during) verify, so
  the evidence is stale at the commit set and §10 step 1 requires verify
  again. On `linux-server` that is a second long run in every such change.
- **Evidence.** `templates/records/plan.md` tasks "Verify", "Docs" and
  "Whole-change review"; `SKILL.md` §1.6 "Current commit set"; `PROCESS.md`
  §10 step 1.
- **Fix.** Put the doc task in verify's `after:` list.

### F8 Heavy script-class checks have no caps in any brief (a rule that doesn't do what it says)

- **Scenario.** `PROCESS.md` §5's own example scenario solves the nozzle
  with VQLS for 20 iterations: script class, well over 60 s. The operator's
  guidance lets a verifier run it unattended only on "the caps and
  `expected_s` the brief gives a heavy script-class check". The test map
  has Expected (s) but no caps, and the brief's `## Verify` lists caps only
  for agent- and live-class runs. The verifier has no cap to cite, so it
  blocks and asks, or runs with solver defaults (fvm `-iters` 2000).
- **Evidence.** `templates/records/plan.md` "Test map";
  `templates/records/brief.md` "## Verify"; `templates/records/test-brief.md`
  "## Test map"; `PROCESS.md` §8 "Cost classes"; the operator's guidance,
  "Solver runs", the SWE Pod test and verify exception.
- **Fix.** Add a Caps column to the test map and to the brief's checks for
  every check over 60 s.

### F9 A mesh task's deadline is never sized, so a long verify is killed at 120 min (a rule that doesn't do what it says)

- **Scenario.** MESH.md's post line sets no `--timeout-min`, so
  `mesh-post.sh` writes 120 min. The poller's deadline, and a build task's
  git grant, end there. The budget policy allows a single agent verify of
  up to about 3 h, and solver step-ups to 4x a 30 min cap. A verify that
  needs 150 min is stopped as `TIMEOUT` with nothing published.
- **Evidence.** `MESH.md` §2 "Post"; agent-mesh
  `skills/mesh-post/mesh-post.sh` line 140 (`TIMEOUT_MIN="120"`);
  `poller-prompt.md` step 4d.
- **Fix.** Post with `--timeout-min` of about twice the brief's expected
  wall time, within the budget policy's bounds.

### F10 The live-node and lost-task checks read an unpulled bus (a rule that doesn't do what it says)

- **Scenario.** On a node whose poller is off, the bus was last pulled 2 h
  ago. `mesh-stale.sh --live linux-server` reads `agents/*.yaml` from the
  working tree and prints 0, though that node polled 5 min ago, so the lead
  asks "run local, or wait?". `--lost` reports a task that origin shows
  claimed as UNCLAIMED. `mesh-stale.sh` expects to run after a pull, as
  `mesh-check` does, and the lead's git list has no `pull`.
- **Evidence.** `MESH.md` §2 "A live node first", §3; agent-mesh
  `skills/mesh-check/mesh-stale.sh` header; `agents/swe-lead.md` "Never".
- **Fix.** Pull the bus (or fetch and read `origin/main`) before both
  checks, and allow that in the lead's git list.

### F11 A spike never ends (a rule that doesn't do what it says)

- **Scenario.** A spike's builder reports and the lead files the write-up
  in `notes/`. Nothing reads `notes/`, so `STATUS.md` keeps
  `next: the write-up in notes/, by the lead`, the change stays open as
  building, and after 14 days it is reported stalled. Its `change/<id>`
  branch, made at the go, is never deleted.
- **Evidence.** `PROCESS.md` §3 (spike never merges), §4 states;
  `skills/swe-pod/status-format.md` "next:".
- **Fix.** End a spike with `abandoned: <handle> <UTC> spike, written up
  in notes/<record>` (or archive it at integrate with no merge), and delete
  its branch on the human's word.

### F12 A reviewer that doesn't verify gets no code path (gap)

- **Scenario.** A full change's `Review of T1` opens in a tab whose working
  folder is the space checkout. Only a review that verifies gets a
  worktree, and the prompt holds only the worktree and the space checkout.
  The reviewer's prescribed diff command,
  `git log --format=%h -E --grep='^Task: T<n>$' origin/change/<id>`, has no
  `-C`, so it runs in the space repo and fails on an unknown revision. The
  whole-change review of a full change is the same.
- **Evidence.** `agents/swe-review.md` "Reads"; `PROCESS.md` §6 (worktrees
  for "a review that verifies"); `agents/swe-lead.md` "Dispatch".
- **Fix.** Give every review a worktree and write its commands with
  `-C <wt>`.

### F13 The pods folder is set up by nothing (gap)

- **Scenario.** `PROCESS.md` §6 says the pods folder is on the gate's
  allowlist "where agent-mesh set the node up". Neither agent-mesh,
  `install.sh` nor `new-space.sh` creates or allowlists one; on the
  macos-laptop node it was added by hand. On any other node with the gate,
  the first local builder's commit is denied; `access.sh` reports MISSING
  and the lead stops for the human.
- **Evidence.** `PROCESS.md` §6; `new-space.sh` step 4 (adds only the
  space and the code clones); no mention of a pods folder in agent-mesh.
- **Fix.** Have `new-space.sh` make the pods folder and list it in its
  allowlist plan, and name the default in `PROCESS.md`.

### F14 The lead's git rules forbid what its own librarian and merge need (gap)

- **Scenario.** The lead files through `space-librarian` in its own
  session, which runs `add`, `commit`, `rebase --autostash`, `reset` and
  `push origin HEAD:main`. The lead's "Never" allows only listed commands
  and says never rebase, stash or reset, nor "push a default branch but by
  such a merge". At integrate no merge command is given, and the obvious
  `git merge` in the operator's clone writes files there, which the same
  list forbids.
- **Evidence.** `agents/swe-lead.md` "Never"; agent-mesh
  `skills/space-librarian/SKILL.md` §2; `PROCESS.md` §10 step 4.
- **Fix.** Exempt the librarian skill's commands, and give the merge as a
  fast-forward push of the branch head to the default branch (true after
  §10 step 1), then `push origin --delete change/<id>`.

### F15 A lead on a node without the librarian role can't file (gap, plausible)

- **Scenario.** The live spaces name `librarian: librarian`. A lead on a
  node that doesn't hold it must "send it to the role that does", but the
  librarian's poller duty drains `library.submit` only into core and lore,
  and no form for a Project Space record exists. Every dispatch waits on
  its ledger line being filed, so the pod can't start.
- **Evidence.** `agents/swe-lead.md` "Checking and filing" step 3;
  `SKILL.md` §3 step 3; agent-mesh `poller-prompt.md` "Role-specific
  duties".
- **Fix.** Say the lead runs only on a node that holds the space's
  librarian role, or define the submission for Project Space records.

### F16 An executor ahead of the lead blocks with no resend rule (gap)

- **Scenario.** The operator pushes a swe-pod commit after T5 is posted;
  the claiming node's scan moves swe-pod to the new tip, the Goal's check
  differs twice, and the task reports BLOCKED. `MESH.md` §3 resends only
  UNCLAIMED or ORPHANED tasks; nothing says to repost with the new sha.
  Today this node's swe-pod has an uncommitted edit, so §2's clean check
  refuses every mesh post from here until it is committed or dropped.
- **Evidence.** `MESH.md` §2 "Post", §3.
- **Fix.** On a version BLOCKED, bring swe-pod to origin's tip, repost
  once with the new sha, and record both dispatch lines.

### Nits

- N1. `README.md` says each member opens in its own tab in CAS
  ("Usage" step 2), against R15, and gives blind tests only to numbers and
  physical behavior, leaving out R17's script behavior.
- N2. `swe-build.md` and `swe-doc.md` "Never" end "write in any checkout
  but `<wt>`", which read literally forbids writing the report into the
  space checkout, where the lead's Monitor waits for it.
- N3. `new-space.sh --no-mesh` puts the space beside the first code repo
  even when that repo is a submodule: the dry run here placed it inside
  the bus's work tree, an embedded repo. `install.sh`'s `clone_full`
  already guards against this.
- N4. A doc task may span repos (`doc-brief.md` `repo: <repo>[, <repo>]`),
  but a mesh grant covers one repo (`MESH.md` §2), so its second repo
  can't be pushed.
- N5. This space's `STATUS.md` still carries a `pins:` line and "As of
  2026-12-17T01:59Z", while the format has no pins and the newest record
  is from 2026-12-20T01:18Z.
- N6. On the tab node, a relayed spec "in a subagent" (`MESH.md` §5)
  conflicts with the operator's rule that every subagent is a tab.
- N7. The build or review brief has no field for the base sha that the
  light reviewer's base run and whole-change diff need
  (`brief.md` "Start from"; `swe-review.md` "Verify").
- N8. The go's `git branch change/<id> origin/<branch>` leaves a local
  branch in the operator's clone that prune never removes.
- N9. The `swe-pod` skill's table routes no "start a pod" request, though
  its description claims one, and nothing points the human's own session,
  the default spec author, at `agents/swe-spec.md`.

## Second pass: the review-2 fixes (R1 to R23)

| Item | Holds? | Where checked, and what it broke |
|---|---|---|
| R1 update by merge | yes | `PROCESS.md` §10 step 1; `swe-build.md` "Update"; the gate admits its commit and push under a grant |
| R2 literal git paths | yes, gated ops | `swe-build.md` step 5; the reviewer's read-only diff still has no `-C` (F12) |
| R3 late spec lines | yes | `PROCESS.md` §9 lead row; the table now misses other writers (F6) |
| R4 one form per event | yes | go, dispatch, status, review, fix round, at base, withdrawn, stalled ask, spec round, reopened and merged match `ledger.md` in every file that writes or reads them |
| R5 a worktree per task | first rounds only | breaks on fix rounds (F3); the pods folder exists only where set by hand (F13) |
| R6 stalled against today | yes | `SKILL.md` §2 |
| R7 only the human parks | yes | `PROCESS.md` §7, §12; `SKILL.md` §1.5 cut-off 2026-12-20T00:00Z |
| R8 base run | yes | `PROCESS.md` §8; `SKILL.md` §1.6; evidence template |
| R9 unmarked build task done on report | yes | `PROCESS.md` §4; plan template |
| R10 light failures | yes | `PROCESS.md` §8 |
| R11 light keep | yes | test brief Test map; `PROCESS.md` §10 step 5 |
| R12 re-verify after a light fix | yes | `PROCESS.md` §7; brief template |
| R13 the lead wakes for tabs | first-round build, review, doc and plan only | fails for test tasks (F4), fix rounds and send-backs (F3); nothing for mesh tasks (F2) |
| R14 limits in tab prompts | yes | each role's "Never" carries its limits |
| R15 tabs where the guidance asks | yes | `PROCESS.md` §9; `swe-lead.md` "Tabs" step 1; README not updated (N1) |
| R16 version check | yes as written | an executor ahead of the lead blocks with no resend (F16) |
| R17 script-behavior blind tests | yes | `PROCESS.md` §8; README not updated (N1) |
| R18 one place per rule | mostly | the lanes are stated twice and disagree (F6) |
| R19 to R22 tab poller recovery and stop | yes | `mesh-on` SKILL step 2; `mesh-off` SKILL step 2 |
| R23 pod roles on Opus on the mesh | yes | `poller-prompt.md` `POD_MODEL_ID`, `model: opus` |
| H1 to H4 | yes | `PROCESS.md` §1, §5; templates; the operator's G1 |
| H5 | stale | the slim decision's Status is as of 2026-12-20T02:31Z, and the 2e60 note's Build status says nothing is committed; the work is in swe-pod `afc5b4d` and `5311a50` and agent-mesh `4e2b277`, `ba85122` and `add8bf1`, which no space record names |

The fixes that broke something else: R5 brought in the worktree name that
collides on a second round (F3) and the pods folder no setup makes (F13);
R13's Monitor on a fixed path fails for the test report's minute-stamped
name (F4) and for any reused path (F3); R16's strict equality blocks an
executor that is ahead (F16).

## Checked and sound

- The git gate admits every gated command the role files prescribe: in a
  granted checkout, `add --`, `commit -m ... --trailer ... -- <files>`, the
  update's merge commit, `push origin HEAD:refs/heads/change/<id>`,
  `push origin change/<id>` and the poller's `push --dry-run`; it denies
  `push origin HEAD:main` there. Under the allowlist, the lead's go push
  and local worktrees in the pods folder pass. Read against their
  patterns, none of the operator's deny rules match the pod's pushes.
- `access.sh` read-only on this space prints READY for its 3 remotes;
  `new-space.sh --dry-run` prints a plan and changes nothing.
- The status reader agrees with the ledger forms for a first-round light
  change: states, task states, the whole-change review, open findings,
  fix-round counts and the green rule.
- `space-librarian`'s integrate mode covers the §10 step 5 renames,
  including single files for kept tests.
- The MESH.md version check runs before the role file is read
  (`poller-prompt.md` step 4b0 line), and each scan keeps swe-pod on main
  (`mesh-scan-loop.sh`, `mesh-follow-main.sh`).
- `spawn_session` and `Monitor` take the arguments the lead's file gives
  (`timeout_ms` 1800000, the cap; prompts well under the 12000-character
  limit with a role's "Never" quoted); CAS's `workspace.worktree` setting
  exists and is off on this host.

## Not checked

- No pod, tab, poller or mesh task was run, so nothing here is observed
  behavior, and Q7 of the 2e60 spec is still unrun.
- Whether a Monitor event re-invokes a session whose turn has ended, and
  whether subagents may start subagents in this Claude Code version.
- `STATUS.md` was not regenerated for any live space, so the reader was
  not byte-compared against real ledgers.
- `access.sh --write-space` and `--write-code`, `mesh-withdraw.sh`,
  `mesh-commit.sh`, `mesh-workers.sh` and `check.sh`'s internals beyond
  their documented behavior; `SPEC.md`.
