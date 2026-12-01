# add-tech-writer-role: a medium or large change that alters what a user sees gets a tech writer who brings the user docs in line with the spec, tersely

- size: small
- owner: agallojr
- repos: [swe-pod, agent-mesh]
- supersedes: []
- approved: agallojr 2026-12-01T18:35Z
- integrated: agallojr 2026-12-01T20:10Z

## Why

The pod has no tech writer. Builders update the docs that ship with the code
as a side task, from inside their own code, and the lead updates the space's
project docs at integrate. No one looks for the project's user manual or its
installation instructions, checks them against the spec, or keeps them
current. A medium or large project should have its user docs found and
updated to match what the spec changed, and a large project may need a
weightier manual. The docs must stay concise: the aim is to get the ideas
across without overloading the reader.

## Scope

In:
- a tech writer role, `swe-doc` (mesh role `swe.doc`), with its role
  definition, and its place in the process: which sizes get it, what it
  reads and writes, when it runs, and what it does when no manual exists;
- the tone and terseness the role writes to, and how a project's own docs
  standard overrides it;
- the builder's doc scope, narrowed where the writer takes over;
- the whole-change review reading the writer's docs;
- the role's listing where the other pod roles are listed, in swe-pod and in
  agent-mesh, and its install.

Out:
- the space's project docs (README, decisions), which stay the lead's at
  integrate;
- API reference docs, docstrings and `--help` text, which stay the
  builder's;
- trivial and small changes, which get no writer;
- any change to the mesh protocol beyond listing the role;
- tests that run documented commands (installation, quick start).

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

## Quality

### Q1 One rule, one wording
The changed files SHALL state each rule this change adds or alters the same
way wherever they state it.
- check: the whole-change review reads every file in swe-pod and agent-mesh
  that states which sizes get a writer, its inputs, its tone rules, the
  no-manual rule or the builder's doc scope, and compares them; passing is
  no Critical or Important finding on a disagreement

## Approaches

1. **A new role, `swe-doc`.** A fresh agent with its own role file and
   lane, run after build. It works from the spec, so it catches drift
   between spec and code, and the tone rules live in one place. Costs one
   more agent per medium or large change, and edits to the role tables and
   listings.
2. **A doc task run by a builder.** No new role: a build agent takes a doc
   brief that carries the tone rules. Cheaper, but the writer is a builder
   reading its own code, so the independence is lost, and the tone rules
   sit in a template rather than a role.
3. **Docs in the reviewer's lane.** The whole-change reviewer also fixes the
   docs. The fewest agents, but a reviewer would change what it reviews,
   which the process forbids.

Picked: 1, as the operator asked for a tech writer role, and because it
keeps the writer independent of the code it describes.

## Open calls

- Size: small, as the operator asked for a light pod. It is over the
  small guide: 10 requirements and two repos. The agent-mesh part is two
  lines in its role listings, and every scenario is a cheap inspection, so
  the risk stays low; confirm small or name medium
- The role is named `swe-doc`, mesh role `swe.doc`
- The writer reads the code at the branch head but not the builders'
  reports or briefs (R5)
- A change is user-visible when its spec changes how a user installs,
  configures or runs the project, or what they see when they do; the plan
  says which requirements are, and the doc task covers those
- The doc task runs after the last build wave and before the whole-change
  review, which reviews the docs with the code (R9)
- The writer runs on Opus, as every role does (add-size-gauge/R10)
- A test that runs the documented install and quick-start commands is left
  out; it could be a later change
