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

## Progress
- 2026-12-21T03:57Z go by agallojr; branches change/add-standards-chain: swe-pod 8e24272
- 2026-12-21T03:57Z dispatch T1 -> build (local, any); at swe-pod 8e24272
