# add-standards-chain: plan

- change: add-standards-chain
- planner: agallojr/lead

## Tasks

### T1 Standards definition, override chain, checks, staleness and amendment
- role: build
- repo: swe-pod
- after: []
- serves: [R1 to R7]
- risk: at risk: R2, R3 and R4 are at risk; a wrong order, a missed
  staleness or a check that does not bar green would hold work to the
  wrong rule with no signal
- touches: docs/standards.md (new), docs/code.md, docs/plan.md,
  docs/review.md, PROCESS.md, README.md, agents/swe-lead.md,
  agents/swe-review.md, agents/swe-build.md, agents/swe-test.md,
  agents/swe-doc.md, skills/swe-pod/SKILL.md, templates/space/standards.md,
  and any script the builder adds for the staleness or survey check, with
  its own test
- notes: the definition takes the doc-definition shape every other doc
  has (Path, Written by, Read by, Rules, Form). The Product standards
  section starts from the rules the spec's Open calls list, written for
  swe-pod. Every place that today points at `docs/code.md` for standards
  points at `docs/standards.md` instead. The staleness check (R3) and the
  survey trigger (R6) belong in the lead's Go steps; the amendment form
  (R5) joins the lead's Progress forms; the check field (R4) reaches the
  reviewer's verify and the skill's required results. A staleness or
  fingerprint step that an agent would otherwise compute by hand may be a
  POSIX `sh` script, with a test that runs it on fixtures.
- done when, run in the worktree at the branch head:
  - `test -f docs/standards.md && echo ok` prints `ok`
  - `grep -l 'docs/standards.md' PROCESS.md README.md docs/code.md` lists
    all three files
  - `grep -c 'surveyed:' docs/code.md` prints `0`
  - `grep -rn 'docs/code.md' agents skills | grep -i standard` prints
    nothing
  - `git diff --check 8e24272 HEAD` prints nothing
  - each script the task adds passes `sh -n` and its own test exits 0

### T2 Whole-change review
- role: review
- reviews: change
- verify: any
- after: [T1]

### T3 Integrate
- role: lead
- after: [T2]
- serves: [R8]
- done when: the merge is recorded, and `proj:swe-pod` and
  `proj:agent-mesh` each hold a `standards.md` surveyed after the merge
  under the new definition, filed through the librarian

## Outcome
- verified by: T2-20261221T0414Z.md
- merged: swe-pod e966434
- kept tests: none; not kept: no blind tests in this change
- parked findings: none
- test suggestions: none

## Progress
- 2026-12-21T03:57Z go by agallojr; branches change/add-standards-chain: swe-pod 8e24272
- 2026-12-21T03:57Z dispatch T1 -> build (local, any); at swe-pod 8e24272
- 2026-12-21T04:09Z T1 DONE_WITH_CONCERNS, swe-pod 8e24272..e966434, unit 22/22 pass: docs/standards.md (levels, survey, go check, checks, amendments, product standards); standards.sh surveyed, fp, stale with tests/standards-test.sh on fixtures; code.md points to it; PROCESS, README, plan, review, roles, skill and template updated; every done-when check gives its expected output
- 2026-12-21T04:09Z T1 concern: Q2 counts the one-line YAML description in the front matter of each agents/*.md and skills/swe-pod/SKILL.md, which were already over 88 characters and stay so; wrapping them risks the front matter parse, so they were left
- 2026-12-21T04:09Z T1 concern: the spec gives no Progress form for going on with stale standards; the lead's steps record it as a Ruling naming the entries, and a refresh as one standard S<n> changed line per entry
- 2026-12-21T04:10Z Ruling: Q2 does not count a file's YAML front matter; the description lines are one-line YAML, untouched by this change, and wrapping them risks the parse; cost if wrong: a few long lines stay in front matter
- 2026-12-21T04:10Z Ruling: going on with stale standards is recorded as a Ruling naming the entries, and a refresh as one standard S<n> changed line per entry, as T1 wrote; it keeps the Progress forms closed without a new form; cost if wrong: one more Progress form later
- 2026-12-21T04:10Z dispatch T2 -> review (local, any); at swe-pod e966434
- 2026-12-21T04:16Z T2 review: pass; 0 Critical, 0 Important, 0 Minor; T2-20261221T0414Z.md
- 2026-12-21T16:01Z merged change/add-standards-chain: swe-pod e966434 by agallojr
