# add-standards-chain: standards with their own definition, an override chain and a gate

- size: light
- owner: agallojr
- repos: [swe-pod]
- approved: agallojr 2026-12-21T03:55Z
- integrated: agallojr 2026-12-21T16:01Z

## Why

An external review (note-20261221T0340Z-68ce) found that standards
injection is a one-time snapshot: the lead copies the operator's guidance
into a space's `standards.md` once, nothing says when it has gone stale,
nothing says which standard wins when two disagree, nothing runs a
standard, and nothing says how one is added later. Each surveyed space took
a different cut of the same guidance, and one space holds an unfilled
template that a naive check would read as surveyed.

The operator, in their words: "since i'm the only user, we can assume my
standards can be, if we like, product standards. but the product should
permit the chain of overrides." And on the order: "repo wins. then
personals. then product." And on where the product's standards live:
"product guidance is in swe-pod. agent mesh doesn't need coding standards.
so swe-pod, personal, repo." And on existing spaces: "don't backfill spaces
except swe-pod and agent-mesh if needed."

## Scope

In: the standards definition, moved out of `docs/code.md` into its own
`docs/standards.md` and listed beside the other docs; swe-pod's own product
standards; the precedence chain; an optional check an entry carries and
verify runs; the lead's staleness check at the go; the amendment path and
its Progress form; the survey trigger; the standards of `proj:swe-pod` and
`proj:agent-mesh` brought under the new definition.

Out: removing coding rules from agent-mesh's base guidance, which binds
ordinary sessions too (a separate edit, on the operator's word); moving
rules out of the operator's private guidance; refreshing the standards of
any other space (each meets R3 or R6 at its next go);
tab members returning plan lines instead of writing the plan (its own
change); the one-line edits the review named (one word per role, the lead
in Independence, a spike's spec, the lead on the librarian node, the
space's `decisions/`, `notes/` and `lore/`).

## Requirements

### R1 Standards have their own definition
swe-pod SHALL define a space's standards in a doc definition of their own,
listed with the other docs in `PROCESS.md`'s doc table and the README's, and
`docs/code.md` SHALL point to it rather than define them.
- risk: low

#### R1.S1 Finding the definition
- GIVEN someone who wants to give the pod their coding standards
- WHEN they read the doc table in `PROCESS.md` or the README
- THEN a row names the standards and the definition's path, and that
  definition holds Path, Written by, Read by, Rules and Form like every other

#### R1.S2 No second definition
- GIVEN the change is built
- WHEN `docs/code.md` is read
- THEN it holds no entry form or survey rule of its own, only a pointer to
  the standards definition

### R2 The precedence chain
When two standards that bear on the same work disagree, the standards
definition SHALL make the one from the higher level win, in this order: the
code repo's own configuration, then the operator's own guidance, then
swe-pod's product standards, then a community default.
- risk: at risk: every build and review applies it, and a wrong order
  silently holds work to the wrong rule

#### R2.S1 Repo beats the operator
- GIVEN a repo whose formatter config sets lines to 100 characters, and
  operator guidance that sets 88
- WHEN a builder or reviewer applies the standards to that repo
- THEN the 100-character limit binds that repo, and the 88-character limit
  binds every repo with no line-length config of its own

#### R2.S2 Operator beats the product
- GIVEN operator guidance and swe-pod's product standards that disagree on
  a rule, and no repo config on it
- WHEN the standards are applied
- THEN the operator's rule binds

#### R2.S3 A default only where nothing else speaks
- GIVEN an area no repo config, operator guidance or product standard covers
- WHEN the survey runs
- THEN the community default is entered as `default, unconfirmed`, and is
  overridden by any higher-level entry added later

### R3 Stale standards are reported at the go
At each go, before dispatching any task, the lead SHALL compare the source
text each standards entry rests on with that source as it is now, and for
each that differs report `standards stale: S<n> <title>: <source> moved`,
then dispatch nothing until the human says to refresh the entries or to go
on as they are.
- risk: at risk: a missed staleness lets the pod build to an old rule with
  no signal, which is the fault the review found

#### R3.S1 The operator edits their guidance
- GIVEN a space surveyed with an entry copied from a section of the
  operator's guidance, and that section edited since
- WHEN the human says go on a change in that space
- THEN the lead reports `standards stale` for that entry, names its source,
  and dispatches nothing until the human answers

#### R3.S2 Nothing moved
- GIVEN every entry's source unchanged since the survey
- WHEN the human says go
- THEN no `standards stale` line is given and dispatch proceeds

#### R3.S3 A source that cannot be read
- GIVEN an entry whose source repo or file cannot be read at the go
- WHEN the lead checks the standards
- THEN it reports `standards unchecked: S<n> <title>: <source> unreadable`
  and treats it as stale

#### R3.S4 A repo config changes on the default branch
- GIVEN an entry citing a repo's config file at a commit, and that file
  changed on the repo's default branch since
- WHEN the human says go
- THEN the lead reports it stale

### R4 An entry may carry a check, and verify runs it
A standards entry MAY carry a command that checks it, and verify SHALL run
each such check that applies to a repo the change touches, give its result
in the review beside the quality checks, and count a failing one as a bar
to green.
- risk: at risk: a check that runs on the wrong repo, or whose failure does
  not bar green, turns enforcement back into prose

#### R4.S1 A passing check
- GIVEN an entry for one repo with a check command that exits 0 on the
  change branch
- WHEN the whole-change review runs verify
- THEN the review gives that entry `pass` under its quality results

#### R4.S2 A failing check bars green
- GIVEN the same entry's check exits non-zero
- WHEN verify runs
- THEN the review gives it `fail` and the change is not green

#### R4.S3 A check for an untouched repo
- GIVEN an entry whose check applies only to a repo the change does not
  touch
- WHEN verify runs
- THEN the check is not run and the review says it was not selected

#### R4.S4 No checks
- GIVEN a space whose entries carry no checks
- WHEN verify runs
- THEN the review's quality results are as they are today, with no
  standards result required

### R5 Entries change only on the human's word, and the plan records it
After the survey, a standards entry SHALL be added, changed or removed only
on the human's word, each recorded in the change's Progress as
`standard S<n> <added|changed|removed>: <title>; on <handle>'s word`.
- risk: low

#### R5.S1 Adding a standard mid-change
- GIVEN a building change and the human asks for a new standard
- WHEN the lead files it
- THEN `standards.md` gains the next free `S<n>`, the Progress gains the
  `standard S<n> added` line, and the review that follows cites it

#### R5.S2 An agent proposes one
- GIVEN a builder or reviewer who thinks a standard is missing
- WHEN it says so
- THEN nothing is added until the human's word, and the lead records it then

### R6 The survey runs when the standards are missing or unfilled
The lead SHALL survey a space's standards at the go when the space has no
`standards.md`, or when the file has no `- surveyed:` line outside a
comment that holds a real handle and a UTC.
- risk: low

#### R6.S1 No file
- GIVEN a space with no `standards.md`
- WHEN the human says go
- THEN the lead surveys and files the standards before dispatching

#### R6.S2 An unfilled template
- GIVEN a `standards.md` whose only `- surveyed:` line is the template's
  placeholder inside its comment
- WHEN the human says go
- THEN the lead treats it as unsurveyed and surveys

#### R6.S3 A surveyed file
- GIVEN a `standards.md` with `- surveyed: agallojr 2026-12-01T18:35Z`
  outside any comment
- WHEN the human says go
- THEN no survey runs, and R3's staleness check runs instead

### R7 swe-pod ships the product standards
swe-pod SHALL hold the product's own standards, the lowest cited level of
the chain, in one place a space's entry can cite by path, commit and
section; no other product's guidance is a level of the chain.
- risk: low

#### R7.S1 Citing a product standard
- GIVEN a survey in a space with no repo config and no operator guidance on
  an area the product standards cover
- WHEN the lead writes the entry
- THEN its source names swe-pod, the file, a commit and the section

#### R7.S2 Agent-mesh guidance is not a level
- GIVEN agent-mesh's base guidance holds a coding rule
- WHEN the survey runs
- THEN no entry cites agent-mesh's guidance as its source

### R8 The swe-pod and agent-mesh spaces meet the new definition
At integrate, the standards of `proj:swe-pod` SHALL be surveyed again under
the new definition, and `proj:agent-mesh` SHALL get its first survey, each
filed through the space's librarian; no other space's standards are
touched.
- risk: low

#### R8.S1 Both spaces surveyed
- GIVEN the change is merged
- WHEN `proj:swe-pod` and `proj:agent-mesh` are read
- THEN each has a `standards.md` with a `- surveyed:` line newer than the
  merge, its entries in the new form with levels and sources

#### R8.S2 Other spaces untouched
- GIVEN any other Project Space
- WHEN the change integrates
- THEN its `standards.md`, or its lack of one, is as it was

## Quality

### Q1 Clean Markdown
- check: `git diff --check origin/main...change/add-standards-chain` in
  swe-pod; passing is no output (no trailing whitespace or blank-line
  errors)

### Q2 Width
- check: in each Markdown file the change touches, every line outside
  tables and fenced blocks is at most 88 characters; passing is none longer

## Design

Three ways to catch a moved source were weighed:

1. Copy the operator's guidance in verbatim and keep a fingerprint of the
   section it came from. Works for private guidance; one guidance edit
   still means refreshing each space.
2. One shared standards record in core, cited by path and sha. One edit
   reaches every space, but every project space would have to cite private
   core, which loosens the shareable profile.
3. The product's guidance holds the shared standards, cited by path and
   sha, with the operator's guidance and repo config overriding it.

The operator chose 3, with the product's standards in swe-pod, not
agent-mesh. The chain then has three cited levels and a default:

| Level | Source in an entry | Stale when |
|---|---|---|
| repo config | `<repo>:<path>@<sha7>` | the file differs between `<sha7>` and the default branch head |
| operator guidance | `verbatim, from the operator's guidance, <file> "<section>" #<fp>` | the section's fingerprint now differs from `<fp>` |
| product standards | `swe-pod:docs/standards.md@<sha7>, section "<section>"` | the section's text differs between `<sha7>` and the default branch head |
| community default | `default, unconfirmed` or `default, confirmed by <handle>` | never |

`<fp>` is the first 12 hex digits of the sha256 of the section's text, from
its heading to the next heading of the same or higher level. It names no
private content, so the space stays shareable. The level of an entry is read
from its source, so no new field is needed. An entry's check is a
`- check: <command>` line, run from the repo's checkout, passing on exit 0;
the review gives it as `S<n>` under `quality:`.

## Open calls

- Size: light, as asked; one repo, eight requirements.
- The product standards sit in `docs/standards.md` itself, in a "Product
  standards" section after the definition, so one file answers "what are
  the standards and where do mine go".
- They start as the rules a pod's work most often meets, written for
  swe-pod: Python (PEP 8, imports grouped at the top, 88 characters, type
  hints where they help, a project venv), POSIX shell, Markdown with units
  and UTC. Agent-mesh's base guidance keeps its own copy, since it binds
  ordinary sessions; trimming it is out of scope.
- A stale or unchecked entry stops dispatch until the human answers (R3);
  the alternative is to report and go on.
- An operator section's fingerprint covers the whole section, so an edit
  anywhere in it reports the entry stale, even when the copied part is
  unchanged.
- A space entry the human rules on (`default, confirmed by <handle>`) is a
  community default the human confirmed; it does not outrank a higher
  level. To override a repo config the human says so and the lead records a
  Ruling.
- Only `proj:swe-pod` and `proj:agent-mesh` are surveyed by this change
  (R8), by the lead at integrate; every other space meets R3 or R6 at its
  next go.
- All roles run local; no placement.
