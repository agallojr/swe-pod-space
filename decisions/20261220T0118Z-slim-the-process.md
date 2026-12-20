# Slim the SWE Pod process: a light default, fewer blind tests, no pins

- by: agallojr 2026-12-19
- words: "Let's consider the swe-pod. put on your aversarial hat. what don't
  we like about it?", then, on the six proposed changes: "1) yes. 2) yes.
  3) yes. 3a) also inspect the <role>.md files for bloat. 4) i don't
  understand pins - prefer not to use them. 5) defer cost analysis. 6) yes,
  cleanup.", then "yes, we need to notate in the swe pod project spacer what
  we are doing."
- follows: notes/note-20261107T1904Z-d8af-lighten-small-and-trivial.md
- run: as ordinary work, not as a pod change (PROCESS.md §2: no pod was
  asked for). This record stands in for the spec and ledger such a change
  would have had.

## Why

An adversarial review of the process and of every pod change folder found:

- About 33 words of record per changed line of code across 16 changes
  (about 36k changed lines, 1.19M words in 1736 record files; briefs alone
  363k words). A 104-line change produced 11 records and 12k words.
- The trivial size was used in 0 of 21 specs; a small change still started
  4 to 5 fresh Opus agents.
- Verify failures were mostly in the blind tests, not the code (11 of 14,
  then 5 of 6, in build-swe-pod). Many kept regression tests matched
  PROCESS.md wording and broke on every rewording.
- Reviews earned their keep on mesh shell code and the CH physics, and
  found nothing above Minor in 14 reviews across the four fvm changes.
- PROCESS.md had reached 1838 lines and the lead's definition 959; the
  process went from @1 to @10 in 7 weeks, and spaces pinned @1, @2, @7 and
  @10 while the role definitions they ran were all @10.
- About 409 ruling lines across 19 ledgers, most of them readings of
  process wording.
- Four changes stalled: two in proj-aiaa-4q26 since 2026-11-04,
  proj-ch-improvements add-mps-kernel-loader verified on 2026-12-09 and
  never integrated, and proj-solverfwq build-solverfwq-core-on-petsc
  unapproved since 2026-11-06.

## Decision

1. **Light is the default size.** Sizes are spike, light and full. Light
   (which takes in trivial and small) has no plan: the lead's brief is the
   plan, one builder writes the code and unit tests, and one fresh reviewer
   reviews and runs verify. Full takes in medium and large.
2. **Blind tests only where they find faults.** A requirement gets blind
   project-level tests only when it is marked at risk and its expected
   result is a number or a physical behavior that can be derived without
   the code. No test checks the wording of a document or rule.
3. **PROCESS.md cut to a core.** The mesh rules (placement, mesh dispatch,
   lost tasks, git grants, shards, the relayed spec) move to a new
   `MESH.md` beside it.
   - 3a. The seven role definitions, the `swe-pod` skill and the record
     templates are trimmed to match.
4. **No pins.** A space keeps no copy of PROCESS.md and pins no process
   version; every space follows the installed swe-pod. `pod.yaml` carries
   no repo `pin:`, `process:` or `gates:` line: a change branches from the
   head of each repo's default branch, its base recorded in the go line.
5. **Cost analysis deferred.** No token tracking is added now.
6. **Cleanup.** Remove the leftover per-change code clones on the
   operator's macos-laptop node once each is checked for unpushed work, and
   decide each stalled change: merge, abandon or finish.

Rules added alongside, in the rewrite:

- A ruling is a decision that changes what gets built or parks a finding;
  a reading of the process's wording is not recorded as one.
- With no operator present, the lead holds what waits on the human rather
  than deciding for them.
- A change with no ledger event for 14 days is flagged stalled in
  `STATUS.md`.
- Two harness errors in a task, not three, stop it as BLOCKED.

## Consequences

- Archived records keep the size names and fields of their day and are not
  edited. Legacy sizes read as: trivial and small are light; medium, large
  and project are full.
- This space's `tests/` held about 544 tests, mostly of PROCESS.md wording,
  which the rewrite breaks. They move to
  `changes/archive/retired-tests-20261219/`, recoverable from git.
- swe-pod's `SPEC.md` describes the process as built in October 2026 and
  now carries a note that PROCESS.md is the source of truth.

## Status

As of 2026-12-20T02:31Z:

- Delivered: swe-pod `68c1080` (`PROCESS.md` cut from 1838 to 602 lines,
  `MESH.md` added, role definitions, skill, templates, scripts and README
  slimmed, member tabs) and agent-mesh `c5eac1b` (the poller and executors
  as tabs, the skills that read space process pins fixed), both pushed.
- In this space's working tree, not yet committed: the PROCESS.md copy and
  pins removed, `AGENTS.md`, `README.md` and `pod.yaml` updated, this
  space's tests moved to `changes/archive/retired-tests-20261219/`. The
  other spaces' PROCESS.md copies and pins are removed in their working
  trees, likewise uncommitted.
- Wording tests in proj-agent-mesh, proj-fvm-euler and proj-ch-improvements:
  for the operator to decide; none moved.
- A second adversarial review on 2026-12-20 found defects in the delivered
  process; the fixes are specified in
  notes/note-20261220T0207Z-2e60-review-2-fixes-spec.md and being built ad
  hoc.

## Addendum 2026-12-20: pod member tabs

- words: "i want tabs all the time for subagents. i want their title's to
  bear their role (swe.* role, or other role) if they have a role. let's
  use some kind of notation like [swe.lead] maybe do the role names stand
  out. use project spae name as project name. give pods a color, dont need
  to remember them. close out tabs when the agent in them is done. this
  guidance applies to this mac laptop only."
- supersedes, for members' tabs: the `pod: <id>` project and the lead
  closing members of decisions/20261217T0018Z-pod-members-close-and-label.md.

In CAS a member's tab is titled `[swe.<role>] <id> T<n>` and keeps that
title; it opens in a CAS project named for the space's id (`proj:<name>`),
coloured on creation and remembered by CAS alone; and it closes itself
after writing its record, unless the human has written to it. The
operator's guidance holds the general rule, scoped to one macos-laptop node;
PROCESS.md §9 and the lead's definition give the same default and defer to
that guidance.
