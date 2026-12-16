# T3 brief

- change: project-role-placement
- task: T3
- role: review
- repo: agent-mesh, swe-pod
- mode: whole-change, before verify (a small change's one review)

## Task
### T3 Whole-change review
- role: review
- after: [T1], before verify
- runs: local
- needs: macos-laptop
- done when: a review record over the spec, this plan, both repos' diffs
  from base to head and the ledger's rulings, with Critical and Important
  findings only, and Q1 judged: every file in both repos that states where
  pod roles run, how a task names its role, which roles a node holds, the
  grant's role check, the live-node rule or the claim bound states it as
  section 2 does


## Requirements
The spec, `changes/project-role-placement/spec.md`: every requirement and
scenario, R1 to R8, and its Quality section, Q1 and Q2. Read it whole.

## Interfaces
The plan's section 2, Interface contract, in
`changes/project-role-placement/plan.md`. Read the plan whole.

## Global constraints
- P1: Every pod member of this change runs locally, on this `macos-laptop`
  node, each as its own visible session tab in the CodeAgentSwarm app.

## Standards
S1 Writing, S2 Python, S3 Shell scripts and S4 Markdown docs and diagrams of
the space's `standards.md`, as recorded there, with the ledger's
2026-12-16T22:12Z ruling on bash 3.2 and S3.

## Rulings
Every `Ruling:` line in `changes/project-role-placement/ledger.md`, read
there. Those at 2026-12-16T22:55Z bear on T1's concerns: the PROCESS.md
section 3 edit, the diagram left for later, and the scanner timing flake.

## Inputs
- T1's brief: `changes/project-role-placement/tasks/T1-brief.md`
- T1's report: `changes/project-role-placement/tasks/T1-report.md`, whose
  Concerns list the choices the contract left open, for this review to
  confirm or find against
- The diffs: agent-mesh `13d5d5e..8c6dd11` and swe-pod `82a59fe..f0b1a43`,
  each on `change/project-role-placement`
- For the reviewer, from T1's test suggestions:
  - T1.TS1: agent-mesh/skills/mesh-on/mesh-scan-loop.sh:297-304, the class
    queue reuses the role-queue `claimable` test; the single-claim guarantee
    rests on accept-as-claim and the yield, which no unit test drives with
    two scanners.
  - T1.TS2: agent-mesh/skills/mesh-post/mesh-withdraw.sh:185-207, the
    push-failed path that takes back the local commit and reads origin's
    status. The unit test drives the lost race with a pre-push hook only.
  - T1.TS3: agent-mesh/skills/space-librarian/check.sh:52-67, agent ids
    match only at alphanumeric boundaries, and C3 covers the hostname case
    only.
- No evidence record yet: verify runs after this review.

## Start from
- agent-mesh: branch change/project-role-placement at 8c6dd11, base 13d5d5e
- swe-pod: branch change/project-role-placement at f0b1a43, base 82a59fe
- space: main at the commit that files this brief

## Result goes to
- review: changes/project-role-placement/tasks/T3-review.md
