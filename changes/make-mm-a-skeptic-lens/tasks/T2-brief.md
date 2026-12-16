# T2 brief

- change: make-mm-a-skeptic-lens
- task: T2
- role: review
- repo: agent-mesh
- mode: whole-change, before verify (a small change's one review)

## Task
### T2 Whole-change review
- role: review
- after: [T1]
- runs: local (P1), in its own visible tab (P2)
- needs: any
- done when: a review record over the spec, this plan, agent-mesh's diff
  from 13d5d5e to the T1 head, and the ledger's rulings. It reports
  Critical and Important findings only. It checks that `prune-links`
  cannot remove a regular file or a link outside the bus, and that T1's
  unit test covers both.


## Requirements
The spec, `changes/make-mm-a-skeptic-lens/spec.md`: every requirement and
scenario, R1 to R5, and its Quality section, Q1 and Q2. Read it whole.

## Interfaces
The plan's section 2, Interface contract, in
`changes/make-mm-a-skeptic-lens/plan.md`. Read the plan whole.

## Global constraints
- P1: all pod members run locally on this laptop.
- P2: each pod member runs as its own visible tab in the CodeAgentSwarm app.

## Standards
S1 Writing, S2 Python, S3 Shell scripts and S4 Markdown docs and diagrams of
the space's `standards.md`, as recorded there.

## Rulings
Every `Ruling:` line in `changes/make-mm-a-skeptic-lens/ledger.md`, read
there. Two bear on the diff most: the 2026-12-16T22:23Z ruling that the
tests are mechanical, and the 2026-12-16T22:30Z ruling on T1's unit test
passing the bus's alias as the bus path.

## Inputs
- T1's brief: `changes/make-mm-a-skeptic-lens/tasks/T1-brief.md`
- T1's report: `changes/make-mm-a-skeptic-lens/tasks/T1-report.md`
- The diff: agent-mesh `13d5d5e..aaaa95c` on `change/make-mm-a-skeptic-lens`
- For the reviewer, from T1's test suggestions:
  - T1.TS1: agent-mesh/install/node-config.py:241-262. The match is a plain
    string-prefix test on the normalized link target against the bus path
    and its real path. Intermediate symlinks inside the target are not
    resolved. The unit test covers the bus-path, real-path and
    relative-target branches.
  - T1.TS2: agent-mesh/install/node-config.py:245-249. Each root gets a
    trailing separator before the prefix test. The unit test
    `prefix-named sibling of the bus not matched` covers it.
- No evidence record yet: verify runs after this review.

## Start from
- agent-mesh: branch change/make-mm-a-skeptic-lens at aaaa95c, base 13d5d5e
- space: main at 4a89471

## Result goes to
- review: changes/make-mm-a-skeptic-lens/tasks/T2-review.md
