# T1 brief

- change: add-tech-writer-role
- task: T1
- role: build
- repo: swe-pod, agent-mesh

## Task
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
  only the lines that list the pod roles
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

## Requirements
### R1 A tech writer role
swe-pod SHALL define a tech writer role, `swe-doc`, that writes a change's
user-facing docs (a user manual, installation instructions, and the guide
parts of a README) on the change's branch, and never writes code, tests or
the spec.

#### R1.S1 The role is defined and in its lane
- GIVEN swe-pod at the change's head
- WHEN `agents/` and the role table of `PROCESS.md` §10 are read
- THEN `agents/swe-doc.md` exists in the form of the other role files, and
  §10 has a `doc` row whose Writes names user-facing docs on
  `change/<id>` and whose Never names code, tests and the spec

### R2 Which changes get a writer
A plan SHALL have one doc task exactly when the change is medium or large and
its spec changes behavior a user of the project can see.

#### R2.S1 Medium change with a user-visible behavior
- GIVEN an approved medium spec with a requirement that changes how a user
  installs or runs the project
- WHEN its plan is written
- THEN the plan has one doc task, after the build tasks

#### R2.S2 Small change gets no writer
- GIVEN an approved small spec that changes a command-line flag
- WHEN its plan is written
- THEN the plan has no doc task, and the build task's done-when covers the
  docs the flag appears in

#### R2.S3 Medium change with nothing user-visible
- GIVEN an approved medium spec whose requirements change only internals
  and tests
- WHEN its plan is written
- THEN the plan has no doc task

### R3 Find the docs before writing
The writer SHALL first find the project's user docs in each repo the change
names, and report each one it found, by path, or that it found none, before
it edits any.

#### R3.S1 Docs found and listed
- GIVEN a repo with `README.md` and `docs/install.md`
- WHEN the writer runs its doc task
- THEN its report lists both paths under what it found, and its edits touch
  only docs it listed

### R4 No manual: report at medium, create at large
When it finds no user manual, the writer SHALL report the absence and create
none in a medium change, and SHALL create one in a large change, covering
installation and each user-visible behavior the spec requires.

#### R4.S1 Medium change, no manual
- GIVEN a medium change in a repo with no user manual
- WHEN the writer runs its doc task
- THEN its report says no manual was found, it creates no manual file, and
  the final report lists the absence under open questions

#### R4.S2 Large change, no manual
- GIVEN a large change in a repo with no user manual
- WHEN the writer runs its doc task
- THEN it creates one, with an installation section and a section for each
  requirement the spec marks user-visible

### R5 The writer works from the spec
The writer SHALL read the approved spec, the existing docs and the code at
the branch head, and SHALL not read the builders' reports or briefs.

#### R5.S1 Inputs in the role file and the brief
- GIVEN swe-pod at the change's head
- WHEN `agents/swe-doc.md` and the doc brief template are read
- THEN both name the spec, the docs and the code at the branch head as its
  inputs, and the role file's Never names builder reports and briefs

### R6 Terse by rule
The writer's role definition SHALL state the tone it writes to: each passage
says what the reader does next, one idea per sentence, an example in place
of a paragraph, units on every number, the spec's reasons linked not
restated, no marketing words and no exclamation marks, only the sections the
change touches edited, and the existing voice kept; a large change's manual
covers more and is no wordier.

#### R6.S1 The rules are in the role file
- GIVEN `agents/swe-doc.md` at the change's head
- WHEN it is read
- THEN it states each of the rules R6 lists

### R7 A project's docs standard wins
Where the space's `standards.md` has an entry with `area: docs`, the doc
brief SHALL quote it, and the writer SHALL follow it over the role's default
tone where the two differ.

#### R7.S1 A docs standard overrides a default
- GIVEN a space whose `standards.md` has a docs standard asking for full
  paragraphs in its tutorial
- WHEN the lead writes the doc brief and the writer runs
- THEN the brief quotes that entry, and the tutorial is written in
  paragraphs

### R8 The builder's doc scope
In a change with a doc task, the builder SHALL write only reference docs that
sit with the code (API docs, docstrings and `--help` text), and leave
user-facing docs to the writer; in a change without one, it SHALL update the
docs it changes, as before.

#### R8.S1 Builder scope in the role file
- GIVEN `agents/swe-build.md` at the change's head
- WHEN it is read
- THEN it says which docs the builder writes with and without a doc task

### R9 The review reads the docs
The whole-change review of a change with a doc task SHALL review the
writer's docs against the spec and the tone rules (R6, or the docs standard
of R7).

#### R9.S1 Docs in the review's scope
- GIVEN `agents/swe-review.md` and `PROCESS.md` at the change's head
- WHEN the whole-change review's scope is read
- THEN it includes the writer's docs, checked against the spec and the tone
  rules

### R10 The role is listed and installed
`swe.doc` SHALL be listed wherever the other pod roles are listed, in
swe-pod and in agent-mesh, and swe-pod's install SHALL link `swe-doc` with
the other role definitions.

#### R10.S1 Listed everywhere the others are
- GIVEN swe-pod and agent-mesh at the change's heads
- WHEN each file that names `swe.review` as a pod role is searched
- THEN each also names `swe.doc`

#### R10.S2 Installed with the others
- GIVEN a node with no pod roles installed
- WHEN swe-pod's `install.sh` runs
- THEN `swe-doc` is linked beside the other six role definitions

Quality check the whole-change review judges:

### Q1 One rule, one wording
The changed files SHALL state each rule this change adds or alters the same
way wherever they state it.
- check: the whole-change review reads every file in swe-pod and agent-mesh
  that states which sizes get a writer, its inputs, its tone rules, the
  no-manual rule or the builder's doc scope, and compares them; passing is
  no Critical or Important finding on a disagreement

## Interfaces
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

## Standards
### S1 Writing
- area: docs
- applies to: all
- source: agent-mesh:guidance/best-practices.base.md@529f3f0, section "Writing & communication"
- status: found

### S2 Python
- area: code
- applies to: Python
- source: agent-mesh:guidance/best-practices.base.md@529f3f0, section "Python & code"
- status: found

### S3 Shell scripts
- area: code
- applies to: the repos' shell scripts
- source: verbatim, from the operator's word at the survey
- status: default, confirmed by agallojr
Portable POSIX `sh` that runs unchanged with BSD and GNU tools. ShellCheck
was suggested with it and is not confirmed.

### S4 Markdown docs and diagrams
- area: docs
- applies to: all
- source: verbatim, from the operator's guidance
- status: found
Notes are Markdown, not HTML. Standardize research notes and documents on
Markdown (`.md`) so they diff cleanly and render anywhere. Diagrams: use D2,
not PlantUML. For new diagrams (architecture cartoons, flow/box diagrams),
author in D2 with the ELK layout engine.

## Rulings
- 2026-12-01T18:35Z Ruling: T1 is one build task over two repos, swe-pod and agent-mesh;
  why: the agent-mesh part is the role listings in three files, too small
  for a task of its own, and a small plan has one build task; cost if wrong:
  one review covers two repos
- 2026-12-01T18:51Z Ruling: the agent-mesh base moves from 529f3f0 to 0b79778, on the
  operator's word to push the README rewrite to main before branching

## Start from
- swe-pod: branch change/add-tech-writer-role at 04d8fc9
- agent-mesh: branch change/add-tech-writer-role at 0b79778
- space: main at 0e1bbc5

## Result goes to
- code: commits on change/add-tech-writer-role in swe-pod and in agent-mesh,
  trailers Change: add-tech-writer-role and Task: T1, pushed
- report: changes/add-tech-writer-role/tasks/T1-report.md
