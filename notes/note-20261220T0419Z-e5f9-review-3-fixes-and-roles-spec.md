---
id: note-20261220T0419Z-e5f9
title: Spec for the review-3 fixes to the SWE Pod and a mesh, swe and user role scheme
category: notes
provenance: agent
contexts: []
tags: [swe-pod, agent-mesh, spec, adversarial-review, roles, naming, ad-hoc]
related: [note-20261220T0415Z-5b59, note-20261220T0207Z-2e60]
discovered_by: agallojr/operator
discovered_on: 2026-12-20
retention: until-superseded
---

# review-3-fixes: make second rounds and mesh tasks work, and name every role by its kind

- owner: agallojr
- repos: [swe-pod, agent-mesh], and core for the operator's guidance and
  the user roles
- reviewed at: swe-pod `5311a50`, agent-mesh `add8bf1`
- run: ad hoc against this spec, not a pod change (`PROCESS.md` §2)
- approved: not yet; build starts on the operator's word

## Why

The third adversarial review, note-20261220T0415Z-5b59, found that a
first-round light change holds end to end, but anything that happens a
second time, every test task in tab mode, and every mesh task that isn't a
build or doc task breaks. R1 to R16 below are its findings F1 to F16, in
the same order of severity; H1 to H10 are its nits and its stale-record
finding.

The same day the operator decided the role scheme that R17 to R21 build,
in these words: "we should be able to speak to a node via a bus queue for
that node (e.g. [a node's name]) regardless of roles. i like dotted role names.
let's be clear about which are mesh.* roles. the others besides swe are
user.* I'm going to call researcher a user.* . yes we can fold archiver
into librarian. i assume that is a mesh.* role. skeptics are user roles.
user roles can live where my personal best practices live."

## Scope

In:

- swe-pod: `PROCESS.md`, `MESH.md`, the role files, the `swe-pod` skill
  and `status-format.md`, the templates, `README.md`, `new-space.sh`.
- agent-mesh: the poller prompt and `mesh-on`/`mesh-off` skills, the
  `mesh-post` skill and script, `mesh-roles.sh` and the node-role docs,
  the `lens` skill, the librarian and archiver duties, the research layer's
  pointer to its role file.
- core: the operator's guidance overlay, and the user role definitions
  moved there.
- The bus's `guidance/ROLES.md`.

Out:

- Cost and token tracking, the paperwork floor of a light change, the
  Opus-only rule.
- The wording tests still waiting for the operator in three spaces.
- Running a pod, a poller or a mesh task (Q7 below is the operator's call).

## Requirements

### R1 A member that runs code is told which repo and branch to pull
Every brief for a task that runs or reads code SHALL name each repo's
remote, branch and commit, and the member SHALL pull exactly that, read
only, wherever it runs; a mesh executor's no-git rule SHALL allow that
pull. Where tasks run in parallel, the plan SHALL say which repo and
branch each builder and tester works on.
- risk: at risk: a mesh verify, test or review has no code, or breaks its
  rules getting it
- found: F1. The poller clones only for a git grant, and the executor's
  standing prompt says not to touch git; past mesh verifies worked only
  because a brief said to clone. Operator, 2026-12-20: "the tester can be
  told what repo to pull & what branch ... builders and testers have to
  coordinate on the repo branch if there is to be parallelism - that's the
  planning step."

#### R1.S1 Verify on a Linux server
- GIVEN a full change's verify posted to `class:linux-server` with no grant
- WHEN a node claims it
- THEN the executor clones each repo the brief names at its branch and
  commit, runs verify there, and pushes nothing

### R2 The lead tracks every member it starts
Every member the lead starts, as a subagent, a tab or a mesh task, SHALL
have a wait armed at its dispatch that wakes the lead when its record or
result lands, within 5 min and with no prompt from the human; for a mesh
task the lead SHALL know where the result and its files are.
- risk: at risk: a dispatch stalls until someone notices
- found: F2. The Monitor rule covers tabs only, and nothing pulls the bus
  on a node with no poller. Operator: "lead should track all pod members."

#### R2.S1 A verify finishes after 40 min on the mesh
- GIVEN T5 posted to `linux-server` and the lead's turn ended
- WHEN the node writes T5's status `done` and its result
- THEN within 5 min the lead has fetched it, checked its `files:` and filed
  the evidence

### R3 A record's time stamp comes last in its name, and each round writes a new one
Every record a pod member writes SHALL be named `<name>-<UTC>.md`, the
UTC appended, never prepended, so each round writes a new file and the
lead waits for one newer than its dispatch; each round's worktree SHALL be
new too.
- risk: at risk: the lead acts on the previous round's report, and the new
  worktree can't be made
- found: F3 and F4. Report, review and worktree names carry no round, and
  a test report's minute is prepended and unknown at dispatch. Operator:
  "timestamps should be appended not prepended to filenames."

#### R3.S1 A light fix round
- GIVEN T1 reported in round 1 as `T1-report-20261220T0500Z.md`, and T2's
  review found one Important finding
- WHEN the lead opens the fix round at 05:40Z
- THEN the builder writes `T1-report-<UTC after 05:40Z>.md` in a new
  worktree, the reviewer a new `T2-review-<UTC>.md`, the lead's wait fires
  only on files newer than 05:40Z, and the status reader counts round 2

#### R3.S2 A blind-test report in a tab
- GIVEN T3, a blind-test task, opened in a tab at 06:00Z
- WHEN T3 writes `T3-report-<UTC>.md`
- THEN the lead's wait fires on it, and not on any earlier T3 report

### R4 Open changes move to the new names once; nothing reads the old
The records of every open change in a live space SHALL be renamed once to
R3's names, and readers SHALL read the new names only; archived changes
stay as they are, unread by the status reader. R3 covers the records in a
change's folder; `decisions/` and `handoffs/` keep their names, since
other records cite them by name.
- found: the R3 change. Operator, 2026-12-20: "there's no reason to
  maintain backward compatibility. I'm the only user."

#### R4.S1 An open change
- GIVEN proj-ch-improvements' open change with evidence
  `evidence/20261209T0538Z.md`
- WHEN the build is done
- THEN that record is `evidence/ev-20261209T0538Z.md`, its id unchanged,
  and STATUS.md reads it

### R5 The reviewer audits the whole change and runs verify
`swe.review` SHALL watch and audit the whole change: read the spec, plan,
briefs, reports, ledger and every diff, run verify in every size, and
check that the process records are complete; `swe.test` SHALL only write
blind tests, and stay blind.
- found: F5. A full change's verify fell to the blind test agent, which
  may not read the done-when commands or diff the branch. Operator:
  "swe.reviewer is intended to watch and/or audit the entire process."

#### R5.S1 A full change's verify
- GIVEN a full change with R2.S1 mapped to `T1 done-when`
- WHEN its whole-change reviewer runs verify
- THEN the evidence has R2.S1's result and a complete `touched:`, and the
  review notes any record the process calls for that is missing

### R6 Every review gets its own worktree
Every review task SHALL get a worktree, and every git command a reviewer
runs SHALL name it with `-C`.
- found: F12. Only a review that verifies gets one, and the reviewer's
  diff command has no `-C`.

#### R6.S1 A full change's review of T1
- GIVEN `Review of T1` opened in a tab whose folder is the space checkout
- WHEN the reviewer reads T1's commits
- THEN the commands run in its worktree and find them

### R7 The lanes list every record each role writes
The lanes SHALL list each role's report, the spec author's `plan.md`, and
everything the lead writes, stated in one place.
- found: F6. The build and doc lanes hold no report, the spec lane no
  `plan.md`, and the lead's row disagrees with `swe-lead.md` "Writes".

#### R7.S1 Filing a builder's report
- GIVEN T1's report at `changes/<id>/tasks/T1-report.md`
- WHEN the lead files it
- THEN no `refused ... lane` line is written

### R8 Verify comes after the docs
In a full change with a doc task, verify SHALL run after the doc task, so
one verify covers the docs' commits.
- found: F7. The plan template runs verify before the doc task, so the
  doc commits make the evidence stale.

#### R8.S1 A full change with a doc task
- GIVEN build tasks, a doc task and verify
- WHEN the plan is written
- THEN the whole-change review, which runs verify (R5), comes after the doc
  task, and the change verifies once

### R9 Every check over 60 s has caps
Every check whose expected time is over 60 s SHALL carry its caps in the
test map and in the brief that runs it, so the verifier can cite them
under the operator's budget policy.
- found: F8. Caps exist only for agent- and live-class runs.

#### R9.S1 A solver check
- GIVEN a scenario that runs the nozzle solver for 20 iterations, expected
  900 s
- WHEN its verifier runs it
- THEN the brief gives `-iters 20` and the wall-time cap, and the run
  needs no ask

### R10 A mesh task runs at most 120 min unless the spec says otherwise
Every mesh pod task SHALL be posted with a timeout of 120 min, or the
longer one its spec sets, and the brief SHALL say which.
- found: F9. MESH.md sets none, so `mesh-post.sh` writes its default of
  120 min, which nothing states. Operator: "120 min is a good max unless
  the spec says otherwise."

#### R10.S1 A spec that needs longer
- GIVEN a spec whose planning instruction allows verify 180 min
- WHEN the verify is posted
- THEN its `timeout_min` is 180; with no such instruction it is 120

### R11 The lead's mesh checks read the bus as origin has it
The live-node and lost-task checks SHALL read the bus after a fetch or
pull, and the lead SHALL be allowed that git.
- found: F10. `mesh-stale.sh` reads the working tree, which may be hours
  old on a node with no poller.

#### R11.S1 A node that polled 5 min ago
- GIVEN this node's bus last pulled 2 h ago and a linux-server node that
  polled 5 min ago
- WHEN the lead checks for a live node
- THEN it finds 1 and posts

### R12 A spike ends
A spike SHALL end, once its write-up is filed, in a state the status
reader treats as closed, and its branch SHALL be deleted on the human's
word.
- found: F11. Nothing reads `notes/`, so a spike stays open and is later
  reported stalled.

#### R12.S1 A spike written up
- GIVEN a spike whose builder reported and whose write-up is in `notes/`
- WHEN the lead closes it
- THEN its spec has `- abandoned: <handle> <UTC> spike, written up in
  notes/<record>`, it leaves the open changes, and the human is asked once
  about its branch

### R13 The lead may run what filing and merging need
The lead's git rules SHALL allow the commands the `space-librarian` skill
runs and a merge that writes nothing in the operator's clone.
- found: F14. The lead's "Never" forbids the librarian's rebase, reset and
  push, and gives no merge command.

#### R13.S1 Merging a verified light change
- GIVEN a verified change whose branch is up to date with main
- WHEN the human says to merge
- THEN the lead pushes the branch head to main as a fast-forward and
  deletes `change/<id>`, with no command refused by its rules

### R14 A lead runs where it can file
A lead SHALL run on a node that holds the space's librarian role, and
SHALL say so at the go when it doesn't, rather than stall.
- found: F15. A lead elsewhere must send records to the librarian, which
  drains submissions only into core and lore.

#### R14.S1 A lead on a node without the librarian role
- GIVEN a node that doesn't hold `mesh.librarian` for the space
- WHEN the human gives the go there
- THEN the lead says it can't file from this node and dispatches nothing

### R15 A version mismatch where the executor is ahead is resent
When a mesh executor reports a swe-pod version BLOCKED because its
checkout is newer than the lead's, the lead SHALL bring its own swe-pod to
origin's tip and repost the task once with the new sha.
- found: F16. MESH.md §3 resends only unclaimed or orphaned tasks.

#### R15.S1 swe-pod moved after the post
- GIVEN T5 posted at swe-pod C1, and C2 pushed before a node claims it
- WHEN the node reports BLOCKED with C1 and C2
- THEN the lead moves to C2, reposts T5 once, and the ledger has both
  dispatch lines

### R16 Setup makes the pods folder
Setting up a space SHALL make the folder pod worktrees go in and list it
in the git gate's allowlist plan, so the first local commit isn't denied.
- found: F13. Nothing makes or allowlists it; on the macos-laptop node it
  was added by hand.

#### R16.S1 A new node's first pod
- GIVEN a node set up by `new-space.sh` with nothing added by hand
- WHEN the lead makes the first worktree and the builder commits
- THEN the gate admits the commit

### R17 Every role is named by its kind
Every role a human, a task, a tab title or a node's setup names SHALL be
dotted and carry its kind: `mesh.*` for the mesh's own roles, `swe.*` for
pod roles, `user.*` for the operator's own roles. No old name SHALL be
read anywhere.
- found: the operator's decision; today `librarian`, `swe.build`,
  `lens-skeptic` and `researcher` follow three conventions.

#### R17.S1 A node's roles
- GIVEN this node's setup, changed to `mesh.librarian,mesh.email-monitor`
- WHEN its poller starts
- THEN it scans `tasks/roles/mesh.librarian/` and
  `tasks/roles/mesh.email-monitor/`, and no queue under an old name exists

### R18 The librarian does the archiving
`mesh.librarian` SHALL hold the archiver's duties, and no `archiver` role
SHALL remain.
- found: the operator's decision; the archive sweep already ends every
  librarian pass on the same node.

#### R18.S1 A librarian pass
- GIVEN a node holding `mesh.librarian` and no archiver role
- WHEN it ends a librarian pass
- THEN it runs the archive sweep and writes `_archive/**`

### R19 A node is addressed by its name
`mesh-post --to <node name>` SHALL deliver to that node's inbox, whatever
roles it holds, and the general worker roles `macworker` and `geworker`
SHALL be removed.
- found: the operator's decision; the inbox exists but is addressed by
  agent id only, and the two worker roles have had no task, ever.

#### R19.S1 Posting to a node by name
- GIVEN a node registered with name `node-a`
- WHEN the operator runs `mesh-post.sh --to node-a ...`
- THEN the task lands in that node's inbox, and an unknown name is refused
  with the registered names listed

### R20 User roles live with the operator's own guidance
The operator's roles, `user.researcher`, `user.skeptic` and
`user.qc-skeptic`, SHALL be defined in core beside the operator's
guidance, and the product's `/lens` skill and research layer SHALL find
them there.
- found: the operator's decision; today the skeptic and researcher are
  defined in the product and qc-skeptic in the bus.

#### R20.S1 /lens skeptic
- GIVEN the skeptic's definition moved to core
- WHEN the operator runs `/lens skeptic <file>`
- THEN the lens runs from its definition in core

### R21 One page lists every role
`guidance/ROLES.md` SHALL list every role under its prefix, where it is
defined and who holds it, and nothing retired.
- found: it was last checked 2026-12-17 and lists retired roles and old
  section numbers.

#### R21.S1 Reading it cold
- GIVEN a new agent reading ROLES.md
- WHEN it looks up any role a task or tab names
- THEN it finds it under its prefix, with its file

## Housekeeping

Each done when its line holds:

- H1 `README.md` says tabs only where the operator's guidance asks, and
  gives blind tests their three kinds (N1).
- H2 The builder's and writer's "Never" allows the record they write in
  the space checkout (N2).
- H3 `new-space.sh` never places a space inside another repo's work tree
  (N3).
- H4 A doc task spans one repo, or each repo gets its own doc task (N4).
- H5 This space's `STATUS.md` is regenerated in the current format (N5).
- H6 A relayed spec on a tab node runs its author as a tab (N6).
- H7 The build and review briefs carry the base sha (N7).
- H8 Prune removes the go's local `change/<id>` branch in the operator's
  clone (N8).
- H9 The `swe-pod` skill routes "start a pod", and points the human's own
  session at `agents/swe-spec.md` (N9).
- H10 The slim decision's Status and the 2e60 note's Build status name the
  delivered commits (swe-pod `afc5b4d`, `5311a50`; agent-mesh `4e2b277`,
  `ba85122`, `add8bf1`).

## Quality

### Q1 Edited scripts parse and their tests pass
- check: `bash -n` on each edited script, and the unit tests covering
  `mesh-post`, `mesh-roles.sh`, the scanner and the poller's checkout step;
  passing is no error and every check passing that passed before.

### Q2 Second rounds and mesh tasks traced by reading
- check: a reviewer walks a light change through two fix rounds, and a
  full change with a doc task and verify on `linux-server`, against the
  edited files; passing is R1 to R8 and R10 to R15 each traced to the
  lines that make it hold.

### Q3 STATUS.md unchanged where nothing should change
- check: a dry-run regenerate for proj-ch-improvements; passing is no
  line changed except by R3's naming and R5's verify move.

### Q4 Posting by name
- check: `mesh-post.sh --to node-a --dry-run` and an unknown name;
  passing is R19.S1.

### Q5 The process files stay small
- check: the bytes of `PROCESS.md`, `MESH.md` and `agents/*.md`; passing
  is at most 80000 (76084 at `5311a50` plus the icon edit).

### Q6 One task through tab mode, on the operator's call
- check: Q7 of note-20261220T0207Z-2e60, still unrun.

## Planning instructions

- P1: Ad hoc, not a pod change.
- P2: No heavy testing: the Quality checks only.
- P3: Adversarial reviews on the operator's call; build starts on the
  operator's word.
- P4: No commit or push without the operator's word.
- P5: Keep the process small (Q5): a fix that needs a new paragraph
  replaces one.

## Approaches

- **R1, the pull.** The brief's "Start from" gives each repo as
  `<remote> <branch> <sha7>`; the member clones or fetches it read only
  (locally into its worktree, on the mesh into its staging folder), and
  the executor's standing prompt allows a read-only clone of what a pod
  brief names. The plan's task entries say which branch each parallel
  task uses; today that is always `change/<id>`.
- **R2, tracking members.** One wait per dispatch: for a subagent, its
  completion notice; for a tab, a Monitor on its record; for a mesh task, a
  Monitor that fetches the bus every 60 s to 120 s and fires on a terminal
  `status/<task id>.json` on origin. STATUS.md already lists each
  dispatched task.
- **R3, names.** `tasks/T<n>-report-<UTC>.md`, `tasks/T<n>-review-<UTC>.md`,
  `evidence/T<n>-report-<UTC>.md`, `evidence/ev-<UTC>.md`,
  `handoffs/<id>-<UTC>.md`, `decisions/<slug>-<UTC>.md`, and worktree
  `<id>-T<n>-<UTC of dispatch>`. Briefs keep one name each,
  `T<n>-brief.md`, rewritten per round. The ledger's fix-round line
  already counts rounds. The librarian's id rule and the status reader
  accept both forms (R4).
- **R5, verify by the reviewer.** The test agent's verify mode moves to
  the reviewer, who may read everything; the test agent keeps writing
  mode only. A full change's plan has no separate verify task: the
  whole-change review runs it.
- **R13, merging.** Recommended: after §10 step 1 the branch is a
  descendant of main, so the merge is
  `git -C <clone> push origin change/<id>:<default>`, a fast-forward, then
  `push origin --delete change/<id>`. It writes nothing in the operator's
  clone.
- **R17, renaming.** One switch, no compatibility: the bus's role queues,
  every node's setup and every file move to the new names together; a
  node still listing an old name gets a one-line warning that it holds an
  unknown role.
- **R20, where user roles live.** Recommended: `spaces/core/roles/<name>/`
  (each with its `agent.md`, and a `dossier.md` where it has one), with
  `~/.claude/agents/user-<name>.md` symlinks the installer makes from
  whatever it finds there. The product keeps the `/lens` skill and the
  research layer's spec and tools, and ships no user role.

## Open calls

The operator settled F1 to F5 and the timeout on 2026-12-20 (R1 to R5,
R10); F6 to F16 stand as written. These remain:

- R3's appended time stamps cover pod records only. The library's ids,
  `<category>-<UTC>-<4 hex>` (notes, lore, refs), keep their form, since
  every space's records and the librarian's id rule use it. Default: yes.
- R5 reads "watch and/or audit the entire process" as: the reviewer runs
  verify in every size and checks the change's records are complete, while
  ruling stays with the lead. Default: yes.
- `email-monitor` becomes `mesh.email-monitor`: the mechanism is the
  product's, and the operator's mailbox is its configuration. Default:
  yes.
- The product ships no lens of its own once the skeptic moves to core, so
  an outside user of agent-mesh starts with none. Default: yes, and the
  lens README says how to add one.
- The research layer's `RESEARCH.md` and `research-views.py` stay in the
  product; only the researcher's role file moves. Default: yes.
- No backward compatibility anywhere (operator, 2026-12-20): old role
  names and old record names are not read.
- The poller and its executors are machinery, not roles, and get no
  prefix; the `[poller]` tab title stays. Default: yes.
- The default pods folder for R16: `~/proj/src/pods` on this operator's
  nodes, set in the operator's guidance; the product's default is
  `~/pods`. Default: yes.

## Build status

Built on 2026-12-20, ad hoc, by four sessions with one file set each and a
shared contract, then reconciled by the opener. Everything is in the
working trees; nothing is committed.

- R1 to R21 and H1 to H10 are in: swe-pod (`PROCESS.md`, `MESH.md`, all
  seven role files, the skill, the templates, `README.md`, `new-space.sh`,
  `access.sh`); agent-mesh (59 files: the poller prompt and scanner,
  `mesh-roles.sh`, `mesh-post.sh` and its mobile twin, `mesh-archive`, the
  librarian's `check.sh`, PROTOCOL, the docs, the installer, the email
  monitor and ingress, the tests); core (the operator's guidance and the
  new `roles/` holding `user.skeptic`, `user.qc-skeptic` and
  `user.researcher`); the bus (`spaces.yaml`, `tasks/roles/`, this node's
  registration, `guidance/ROLES.md`); the two open changes renamed by R4.
- Decided while building:
  - In plans, ledgers and placement the role stays the bare word
    (`build`, `review`); tasks, tab titles and docs say `swe.<role>`.
  - The two open changes' ledgers keep their old `filed` lines: a ledger
    is append-only, and the status reader doesn't read those lines.
  - A filed decision record can't be edited, so the slim decision keeps
    its Status; the 2e60 note's Build status names the delivered commits
    (H10).
  - `mesh-post` also takes a bare id that a status file names, so a cancel
    still reaches a node that has dropped its registration.
- Checks: every edited shell script parses; 12 agent-mesh unit test files
  pass (mesh-roles, mesh-post, register, the scanner's four, archive,
  withdraw, stale, install links, email monitor); `check.sh` accepts the
  new evidence ids and refuses the old shard form; `mesh-post --to <node name>`
  in a throwaway bus resolves to its inbox, an unknown name is refused;
  `new-space.sh --dry-run` makes the pods folder plan and writes nothing;
  the status reader's text for proj-ch-improvements is unchanged by this
  round (a hand derivation); Q5 79935 bytes; the librarian check passes
  every new or renamed record.
- Left for the operator: the linux-server node's `~/.agent-identity.env` still lists
  `geworker` (now `AGENT_ROLES=`, empty, on that node);
  `tasks/roles/swe.test/` holds one cancelled October task the archive
  sweep moves after 2026-12-23T22:15Z; the git gate keeps a comment naming
  an operator path (gate edits are the operator's); Q6 (one task through
  tab mode) is still unrun.
