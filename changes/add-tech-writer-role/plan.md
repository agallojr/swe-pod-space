# add-tech-writer-role: plan

- change: add-tech-writer-role; spec approved 2026-12-01T18:35Z
- size: small
- planner: agallojr/spec
- base commit set: {space: the commit that files this plan, swe-pod: 04d8fc9, agent-mesh: 529f3f0}
- code branches: change/add-tech-writer-role in swe-pod, agent-mesh

## 1. Goal and approach
Add a tech writer role, `swe-doc`, to the pod's process, role files and
templates, and list it beside the other pod roles in agent-mesh. One build
task makes every edit; the process moves to `swe-pod-process@6`.

## 2. Interface contract
The tests read these files and names; they are exact.

- `swe-pod:agents/swe-doc.md`: front matter `name: swe-doc`, a
  `description:` that begins "Use only when a SWE Pod lead dispatches one doc
  task", `tools: Read, Grep, Glob, Bash, Write, Edit`, `model: opus`; then
  the sections the other role files have, in their order: Reads, Writes,
  Never, Returns, Steps.
  - Reads names the approved spec, the existing user docs and the code at
    the branch head. Never names builder reports and briefs, code, tests and
    the spec as things it writes or reads as stated.
  - A `## Tone` section, after Never, states each rule of R6 as one bullet:
    what the reader does next; one idea per sentence; an example in place of
    a paragraph; units on every number; the spec's reasons linked, not
    restated; no marketing words and no exclamation marks; only the sections
    the change touches; the existing voice kept; a large manual covers more
    and is no wordier. A last bullet says a space docs standard (an entry of
    `standards.md` with `area: docs`) wins where it differs.
  - Steps: first find the user docs in each repo the brief names; then, with
    no user manual, report it and create none at medium, or create one at
    large with an installation section and one section per user-visible
    requirement; then edit.
- The writer's report, in the report format, has these sections first:
  `## Docs found` (one path per line per repo, or `none found in <repo>`),
  `## Edited`, `## Created`, and `## Not created` (the medium no-manual
  case, which the final report carries to Open questions).
- `swe-pod:templates/records/doc-brief.md`: sections `## Task`,
  `## Inputs` (the spec's path, each repo and its branch head, the
  user-visible requirements), `## Standards` (the `area: docs` entries,
  quoted), `## Result` (the report's path). It names no builder report or
  brief.
- `swe-pod:PROCESS.md`:
  - line 3 `process: swe-pod-process@6`;
  - §9 size table: a `Tech writer` column after `Test agents`: trivial
    `none`, small `none`, medium `one doc task when the spec changes what a
    user sees; reports a missing manual`, large `as medium, and creates a
    missing manual`, spike `none`;
  - §10 role table: a row `| **doc** | user-facing docs (manual,
    installation, the guide parts of a README) on change/<id> | writes code,
    tests or the spec; reads builder reports or briefs |`, and the build
    row's Writes narrowed per R8;
  - §4: a doc task entry, `role: doc`, after every build task, and the
    whole-change review after it; a medium or large plan has one exactly
    when a requirement is user-visible, and a requirement is user-visible
    when it changes how a user installs, configures or runs the project or
    what they see when they do;
  - §5 or §11: the lead writes the doc brief from `doc-brief.md`, quoting
    the space's `area: docs` standards;
  - the whole-change review's scope includes the writer's docs, against the
    spec and the tone rules or the docs standard.
- `swe-pod:templates/records/plan.md`: a `### T<n> Docs (medium or large,
  user-visible)` entry with `role: doc`.
- `swe-pod:agents/swe-build.md`, `agents/swe-review.md`,
  `agents/swe-plan.md`, `agents/swe-lead.md`: the builder's doc scope (R8),
  the review's scope (R9), the doc task in the plan (R2), and the doc brief
  and dispatch (R7), each stated as in PROCESS.md.
- `swe-pod:templates/space/pod.yaml`: `swe-pod-process@6`.
- `swe-pod:SPEC.md`: a note `(change add-tech-writer-role,
  swe-pod-process@6)` that says what the role adds.
- Mesh role `swe.doc`, named beside `swe.review` in `swe-pod:README.md`,
  `swe-pod:SPEC.md` (M1), `agent-mesh:README.md`, `agent-mesh:INSTALL.md`
  (with `swe-doc.md` in its file list) and
  `agent-mesh:docs/operator-manual.md` (the six roles become seven).
- `swe-pod:install.sh` links `agents/swe-*.md`, so it links `swe-doc.md`
  with no edit; T1 confirms it.

## 5. Tasks

### T1 The tech writer role
- role: build
- repo: swe-pod, agent-mesh
- after: []
- runs: local
- needs: any
- serves: [R1, R2, R3, R4, R5, R6, R7, R8, R9, R10]
- risk: small: text edits to the process and its listings, every one
  checked by reading
- touches: swe-pod: agents/swe-doc.md, templates/records/doc-brief.md,
  PROCESS.md, SPEC.md, README.md, agents/swe-build.md, agents/swe-review.md,
  agents/swe-plan.md, agents/swe-lead.md, templates/records/plan.md,
  templates/space/pod.yaml, skills/swe-pod/SKILL.md where it lists roles;
  agent-mesh: README.md, INSTALL.md, docs/operator-manual.md
- consumes: none
- produces: the interface contract above
- steps: write each done-when check as a shell command first and run it at
  base to watch it fail; make the edits; rerun and watch each pass; commit on
  `change/add-tech-writer-role` in each repo and push it. In agent-mesh, edit
  only the role listings: the operator has an unfiled rewrite of its
  README in a local checkout, so keep the edit to the one line that lists
  the pod roles
- done when, each at the branch heads:
  - C1 `agents/swe-doc.md` exists with the front matter of section 2, and
    PROCESS.md §10 has the `doc` row (R1.S1)
  - C2 PROCESS.md §9 has the Tech writer column with the five cells of
    section 2, and §4 and `agents/swe-plan.md` give the doc task's rule:
    medium or large, and a user-visible requirement (R2.S1, R2.S2, R2.S3)
  - C3 `agents/swe-doc.md` Steps find the docs first and list them under
    `## Docs found` (R3.S1)
  - C4 the no-manual rule, medium report and large create, in
    `agents/swe-doc.md` and PROCESS.md, worded the same (R4.S1, R4.S2)
  - C5 `agents/swe-doc.md` Reads and `doc-brief.md` Inputs name the spec,
    the docs and the branch head, and neither names a builder report or
    brief as an input (R5.S1)
  - C6 `agents/swe-doc.md` has the `## Tone` section with every bullet of
    section 2 (R6.S1)
  - C7 `doc-brief.md` has `## Standards`, and PROCESS.md and
    `agents/swe-lead.md` say the lead quotes the `area: docs` entries and the
    writer follows them over the default tone (R7.S1)
  - C8 `agents/swe-build.md` states the builder's doc scope with and
    without a doc task (R8.S1)
  - C9 `agents/swe-review.md` and PROCESS.md put the writer's docs in the
    whole-change review's scope (R9.S1)
  - C10 `grep -rl 'swe.review'` over each repo, less `tests/` and archived
    records, lists no file that lacks `swe.doc` (R10.S1)
  - C11 `install.sh --no-mesh` into a scratch config directory links
    `swe-doc.md` beside the other six (R10.S2)
  - C12 PROCESS.md line 3 and `templates/space/pod.yaml` give
    `swe-pod-process@6`
  - and the whole-change review has no Critical or Important finding

## 6. Test tasks

Risk:

| Requirement | Risk | Reason |
|---|---|---|
| R1 | small | a missing file or row shows on first read |
| R2 | at risk | it decides whether every medium or large change starts one more agent; a wrong gate costs tokens on every change, or leaves docs stale, and shows only in later pods |
| R3 | small | a wording check, seen on first read |
| R4 | at risk | it decides whether a writer creates a whole manual; wrong, it writes files the operator did not ask for, seen only in a later pod |
| R5 | small | a wording check, seen on first read |
| R6 | at risk | the tone rules are the operator's main ask; a missing rule shows only in the docs a later pod writes |
| R7 | small | a wording check, seen on first read |
| R8 | small | a wording check, seen on first read |
| R9 | small | a wording check, seen on first read |
| R10 | small | a missing listing shows on a grep |

### T2 One test task
- role: test
- after: [T1, T3]
- runs: local
- needs: any
- serves: [R2, R4, R6]
- done when: the blind tests of R2, R4 and R6 of the test map, each run at
  the base commit set with its result in the ledger; then an evidence
  record with selection: targeted and touched:, with a result for every
  scenario (T1's done-when checks rerun), Q1 from T3's review, and every
  regression test's result, not-selected where the selection does not pick
  it

## 7. Review tasks

### T3 Whole-change review
- role: review
- after: [T1], before verify
- runs: local
- needs: any
- done when: a review record over the spec, this plan, both repos' diffs
  from base to head, and the ledger's rulings, with Critical and Important
  findings only, and Q1 judged

## 8. Integrate task

### T4 Integrate
- role: lead
- after: [T2, T3]
- runs: local
- needs: any
- docs: swe-pod README.md, SPEC.md; agent-mesh README.md, INSTALL.md,
  docs/operator-manual.md; this space's PROCESS.md copy and pod.yaml
  (`process: swe-pod-process@6`, the swe-pod and agent-mesh pins)
- open plans: none
- tests: keep T2's tests of R2, R4 and R6; move none out
- done when: merged in depends order (agent-mesh, then swe-pod) on the
  human's word; kept tests promoted; pins advanced; final report filed with
  its test cost

## 9. Test map

| Scenario | Test | Class | Risk it covers | Expected (s) | Keep | Written by | Unit tests that also cover it |
|---|---|---|---|---|---|---|---|
| R1.S1 | T1 done-when | script | small: the role file and its row (C1) | 2 | not kept: a builder's check | T1 | none |
| R2.S1 | test_R2_S1_medium_user_visible_gets_doc_task | script | at risk: a medium change with a user-visible requirement gets one doc task, after the build tasks | 2 | keep | T2 | none |
| R2.S2 | test_R2_S2_small_gets_no_writer | script | at risk: a small change gets no doc task, and its builder keeps the docs | 2 | keep | T2 | none |
| R2.S3 | test_R2_S3_medium_internal_only_no_writer | script | at risk: a medium change with nothing user-visible gets no doc task | 2 | keep | T2 | none |
| R3.S1 | T1 done-when | script | small: find first, listed by path (C3) | 2 | not kept: a builder's check | T1 | none |
| R4.S1 | test_R4_S1_medium_no_manual_reported | script | at risk: at medium the absence is reported and no manual is created | 2 | keep | T2 | none |
| R4.S2 | test_R4_S2_large_no_manual_created | script | at risk: at large a manual is created with installation and a section per user-visible requirement | 2 | keep | T2 | none |
| R5.S1 | T1 done-when | script | small: inputs, no builder reports (C5) | 2 | not kept: a builder's check | T1 | none |
| R6.S1 | test_R6_S1_tone_rules_in_role_file | script | at risk: every tone rule of R6 is in the role file | 2 | keep | T2 | none |
| R7.S1 | T1 done-when | script | small: the docs standard is quoted and wins (C7) | 2 | not kept: a builder's check | T1 | none |
| R8.S1 | T1 done-when | script | small: the builder's doc scope (C8) | 2 | not kept: a builder's check | T1 | none |
| R9.S1 | T1 done-when | script | small: docs in the review's scope (C9) | 2 | not kept: a builder's check | T1 | none |
| R10.S1 | T1 done-when | script | small: listed wherever the others are (C10) | 2 | not kept: a builder's check | T1 | none |
| R10.S2 | T1 done-when | script | small: installed with the others (C11) | 5 | not kept: a builder's check | T1 | none |

## Self-review
- [x] every requirement maps to a build task: T1 serves R1 to R10
- [x] every scenario maps to a test: 14 rows, one per scenario
- [x] no step says "TBD", "handle edge cases" or "add tests"
- [x] names and types agree across tasks: section 2's names are used in T1's checks and the test map
- [x] every task has role, after, runs and done-when
- [x] every planned test names the risk it covers
- [x] every agent- and live-class run has its wall time, spend and caps, with the totals: none planned, every test is script class
- [x] a live or heavy test is listed only to reproduce a reported defect and confirm its fix, or with the reason no cheaper check can show the behavior: none planned
- [x] the reviews follow section 7 for the change's size: one whole-change review, Critical and Important only
- [x] a small or trivial plan has the sections the terse or stub plan keeps, and no other: 1, 2, 5, 6, 7, 8, 9 and Self-review
