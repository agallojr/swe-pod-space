---
task: T3
diff: swe-pod 04d8fc9..1db4a65
diff: agent-mesh 0b79778..ac04ff6
verdict: fix
---

## Spec compliance

Read the spec's requirements, the plan, the ledger's rulings, T1's report,
and both repos' diffs from base to head, taken from git. Every commit in both
ranges carries `Task: T1` (swe-pod 77ecf76, 1db4a65; agent-mesh 5186918,
ac04ff6). No evidence yet: this review runs before verify.

- Missing: none.
  - R1: `agents/swe-doc.md` and the §10 `doc` row are present; the row
    matches the interface text exactly.
  - R2: §4, `agents/swe-plan.md`, the plan template and the §9 Tech writer
    column (five cells, after Test agents) carry the rule.
  - R3, R4: `swe-doc.md` Steps 1 and 2, and PROCESS §5 "Docs".
  - R5: `swe-doc.md` Reads and Never, and the doc brief template's
    `## Inputs`, which names no builder report or brief.
  - R6: `swe-doc.md` `## Tone`, ten bullets, the same text as PROCESS §5.
  - R7: the doc brief's `## Standards`; PROCESS §5, `swe-lead.md` and
    `templates/space/standards.md`.
  - R8: `swe-build.md`, PROCESS §5, the §10 build row and README.
  - R9: `swe-review.md` step 7 and Reads, PROCESS §7 and `swe-lead.md`.
  - R10: every file in either repo that names `swe.review` also names
    `swe.doc` (grep re-run). `install.sh` links `agents/swe-*.md`, so it
    picks up `swe-doc.md` with no edit; C11 not re-run.
  - The process moves to `swe-pod-process@6` at PROCESS.md line 3 and in
    `templates/space/pod.yaml`.
- Extra: none beyond the 19:33Z ruling that widened T1's touches.
- Misread: none. `agent-mesh:README.md` is rightly unedited: at 0b79778 it
  names no pod roles. `## Tone` sits after Never, before Returns.
- Merge order: agent-mesh first adds `doc` to `check-ready.sh` POD_ROLES;
  until swe-pod merges, a node at swe-pod main gets `MISSING agent swe-doc`.
  The merge-order ruling accepts this window.
- Size: within small; the 18:35Z ruling covers the two repos.

Q1, one rule, one wording: fails. Which sizes get a writer, the inputs, the
tone rules, the no-manual rule and the builder's doc scope each read the same
in every file that states them. The doc task's done rule does not: the
finding below.

## Quality

- `swe-doc.md` follows the other role files, with the extra `## Tone`; its
  commit and push steps copy `swe-build.md`'s.
- The rule that a finding on the writer's docs goes to the writer reads the
  same in PROCESS §5, `swe-lead.md` and `swe-review.md`.
- swe-pod has no unit suite; T1's C1 to C12 compare wording, which is the
  behavior of a process-text change, red at base and green at head. C1, C10
  and C12 re-run by reading and grep agree with the report.
- Requirements not at risk are each exercised by their done-when check. R7.S1's
  behavior half (a tutorial written in paragraphs) no static check can show;
  C7 covers what can be read.
- T1.TS2: the docs-standard override reads the same in the doc brief, the
  last Tone bullet and Step 3.
- T1.TS1: the doc task's ready rule agrees across `swe-lead.md`, SKILL.md 1.3
  and `status-format.md`; the done rule does not.

## Findings

- Important swe-pod/PROCESS.md:428 Q1: the doc task's done rule is stated two
  ways, and one combination is circular. PROCESS.md §4 (line 427),
  `agents/swe-plan.md:110` and `templates/records/plan.md:93-95` make the doc
  task done only when the writer has reported and the whole-change review has
  no open Critical or Important finding on its docs; `skills/swe-pod/SKILL.md:125`
  and `skills/swe-pod/status-format.md:178` make it done once reported. The
  whole-change review's `after:` names the doc task, and `agents/swe-lead.md:249`
  makes a review ready only when every non-build task in its `after:` is done,
  so a lead applying §4's done rule with that ready rule never dispatches the
  review. PROCESS.md:1446-1447 (in a review task, `after:` means reported)
  avoids the loop, but `swe-lead.md` does not say so. Fix: one done rule in all
  five places, such as "done once reported; its docs close with the
  whole-change review", or word `swe-lead.md:249` as PROCESS.md:1446 does.
