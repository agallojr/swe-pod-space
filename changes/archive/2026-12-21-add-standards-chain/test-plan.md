# add-standards-chain: test plan

No blind tests: no requirement here has a result a test agent could derive
without the code. Where the builder adds a script for the staleness check
(R3) or the survey trigger (R6), its own test on fixtures is the `unit`
row; otherwise the whole-change review checks those scenarios against the
lead's steps and says so.

| Scenario | Test | Class | Expected (s) | Caps | Reads | Keep |
|---|---|---|---|---|---|---|
| R1.S1 | T1 done-when | script | 5 | none | swe-pod:docs, swe-pod:PROCESS.md, swe-pod:README.md | not kept: checked once for this change |
| R1.S2 | T1 done-when | script | 5 | none | swe-pod:docs, swe-pod:PROCESS.md, swe-pod:README.md | not kept: checked once for this change |
| R2.S1 | T1 done-when | script | 5 | none | swe-pod:docs/standards.md | not kept: checked once for this change |
| R2.S2 | T1 done-when | script | 5 | none | swe-pod:docs/standards.md | not kept: checked once for this change |
| R2.S3 | T1 done-when | script | 5 | none | swe-pod:docs/standards.md | not kept: checked once for this change |
| R3.S1 | unit | script | 5 | none | swe-pod:agents/swe-lead.md, swe-pod:docs/standards.md | not kept: checked once for this change |
| R3.S2 | unit | script | 5 | none | swe-pod:agents/swe-lead.md, swe-pod:docs/standards.md | not kept: checked once for this change |
| R3.S3 | unit | script | 5 | none | swe-pod:agents/swe-lead.md, swe-pod:docs/standards.md | not kept: checked once for this change |
| R3.S4 | unit | script | 5 | none | swe-pod:agents/swe-lead.md, swe-pod:docs/standards.md | not kept: checked once for this change |
| R4.S1 | T1 done-when | script | 5 | none | swe-pod:docs/standards.md, swe-pod:docs/review.md, swe-pod:agents/swe-review.md, swe-pod:skills/swe-pod/SKILL.md | not kept: checked once for this change |
| R4.S2 | T1 done-when | script | 5 | none | swe-pod:docs/standards.md, swe-pod:docs/review.md, swe-pod:agents/swe-review.md, swe-pod:skills/swe-pod/SKILL.md | not kept: checked once for this change |
| R4.S3 | T1 done-when | script | 5 | none | swe-pod:docs/standards.md, swe-pod:docs/review.md, swe-pod:agents/swe-review.md, swe-pod:skills/swe-pod/SKILL.md | not kept: checked once for this change |
| R4.S4 | T1 done-when | script | 5 | none | swe-pod:docs/standards.md, swe-pod:docs/review.md, swe-pod:agents/swe-review.md, swe-pod:skills/swe-pod/SKILL.md | not kept: checked once for this change |
| R5.S1 | T1 done-when | script | 5 | none | swe-pod:docs/plan.md, swe-pod:agents/swe-lead.md | not kept: checked once for this change |
| R5.S2 | T1 done-when | script | 5 | none | swe-pod:docs/plan.md, swe-pod:agents/swe-lead.md | not kept: checked once for this change |
| R6.S1 | unit | script | 5 | none | swe-pod:agents/swe-lead.md, swe-pod:docs/standards.md, swe-pod:templates/space/standards.md | not kept: checked once for this change |
| R6.S2 | unit | script | 5 | none | swe-pod:agents/swe-lead.md, swe-pod:docs/standards.md, swe-pod:templates/space/standards.md | not kept: checked once for this change |
| R6.S3 | unit | script | 5 | none | swe-pod:agents/swe-lead.md, swe-pod:docs/standards.md, swe-pod:templates/space/standards.md | not kept: checked once for this change |
| R7.S1 | T1 done-when | script | 5 | none | swe-pod:docs/standards.md | not kept: checked once for this change |
| R7.S2 | T1 done-when | script | 5 | none | swe-pod:docs/standards.md | not kept: checked once for this change |
| R8.S1 | T3 done-when | script | 5 | none | proj:swe-pod standards.md, proj:agent-mesh standards.md | not kept: checked once for this change |
| R8.S2 | T3 done-when | script | 5 | none | proj:swe-pod standards.md, proj:agent-mesh standards.md | not kept: checked once for this change |

## Expensive runs

None.
