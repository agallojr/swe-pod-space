# T2 brief

- change: add-tech-writer-role
- task: T2
- role: test

## Task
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

Write the blind tests of R2 (R2.S1, R2.S2, R2.S3), R4 (R4.S1, R4.S2) and R6
(R6.S1), each script class, from the spec and the interface contract below.
Run each at the base commit set and record its result and reason. Then run
verify at the commit set under test, selection targeted: every scenario's
test (the T1 done-when rows rerun as the plan's checks of the interface
contract, read from the contract, not from any build record), the regression
tests under the space's tests/ that the selection picks, and Q1 taken from
the whole-change review's verdict as the lead records it in your prompt.
Environment class: any (macos-laptop here).

## Spec
changes/add-tech-writer-role/spec.md

## Interface contract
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

## Global constraints
none in the plan; the spec is the source

## Test map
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

## Standards
none recorded for tests

## Start from
- base commit set: {space: 0e1bbc5, swe-pod: 04d8fc9, agent-mesh: 0b79778}
- commit set under test: {space: main at dispatch, swe-pod: 7cfb283, agent-mesh: ac04ff6}

## Result goes to
- tests: changes/add-tech-writer-role/tests/
- at base: each new test's result at the base commit set, with its reason,
  for the ledger
- evidence: changes/add-tech-writer-role/evidence/<YYYYMMDDTHHMMZ>.md
- report: changes/add-tech-writer-role/evidence/<YYYYMMDDTHHMMZ>-T2-report.md

Do not read plan.md, ledger.md, any other brief, report or review, or any code-repo diff or implementation body.
