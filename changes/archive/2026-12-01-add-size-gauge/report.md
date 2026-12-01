# add-size-gauge: final report

- change: add-size-gauge
- spec: changes/add-size-gauge/spec.md
- latest evidence: none; verify T5 never ran (ruling 2026-11-07T18:41Z)

Merged into swe-pod main on 2026-11-07 by fast-forward, 3b22a1b..7168579, on
the operator's word, before verify and integrate. Closed out here on
2026-12-01, with swe-pod main at 04d8fc9 (process@5).

## Scenarios
| Scenario | Test | Result | Evidence id |
|---|---|---|---|
| R4.S1 | test_R4_S1_terse_plan_sections | pass at 7168579, lead's check | none |
| R4.S2 | test_R4_S2_terse_plan_meets_skill_rules | pass at 7168579, lead's check | none |
| R10.S1 | test_R10_S1_role_files_model_opus | pass at 7168579, lead's check | none |
| R10.S2 | test_R10_S2_no_text_allows_lesser_model | pass at 7168579, lead's check | none |
| R13.S1 | test_R13_S1_small_cap_then_ruling | pass at 7168579, lead's check | none |
| R13.S2 | test_R13_S2_large_cap_same_builder | pass at 7168579, lead's check | none |
| R13.S3 | test_R13_S3_spec_cause_goes_to_author | pass at 7168579, lead's check | none |
| R13.S4 | test_R13_S4_fix_round_line_carries_cap | pass at 7168579, lead's check | none |
| T1.TS1 | test_T1_TS1_cap_ruling_closes_finding | pass at 7168579, lead's check | none |
| R12.S1, R12.S2 | test_I1_process_md, test_I2_role_definitions, test_I3_d3_templates | pass at 7168579, lead's check; stale at @5 | none |
| other scenarios | T1 done-when checks C1 to C8 | pass in T1's report | none |

## Rulings

- 2026-11-07T17:29Z Ruling: every pod agent of this change is started by the lead with model opus set on the dispatch; the role files still say model: inherit until T1 changes them, and the session is not on Opus; cost if wrong: a task would run on the session's model, a lesser one
- 2026-11-07T17:29Z Ruling: build-swe-pod/R9 added to the spec's supersedes at planning, a header edit with no requirement text changed; verify can then give build-swe-pod/I2 superseded by I2; cost if wrong: the old I2 fails at the head and blocks green
- 2026-11-07T17:54Z Ruling: the ledger event plan skimmed by <handle> stays, though plan 2.5 did not list it; R8.S1 needs the records to tell a skimmed large plan from one nobody has skimmed; the skill reads it only for its time; cost if wrong: one ledger form to remove, no change to the skill
- 2026-11-07T17:54Z Ruling: T1.TS2 is dropped, an open spec sized under the old names is not given a legacy reading; the only open spec in this space is this one, and it integrates with the move to @3, while other spaces move their own pins (spec Out); cost if wrong: a spec approved as medium runs as small in another space after its pin moves, until the operator re-sizes it
- 2026-11-07T17:54Z Ruling: tests/build-swe-pod/test_T1_TS3_single_seat_fresh_planner.md quotes wording the change removes ("project size"); it is agent class and not run at verify; integrate moves it to superseded-tests as made stale, with no replacement; cost if wrong: no regression test of the single-seat fresh planner until one is rewritten
- 2026-11-07T18:07Z Ruling: T4's Minor findings in swe-pod are fixed in the whole-change fix wave with its Important ones, not parked; why: under swe-pod-process@2 the wave takes the batched Minors, and they are wording disagreements that Q1 counts; cost if wrong: one more round of doc edits
- 2026-11-07T18:07Z Ruling: for a size amendment, the operator's word that names the new size is the approval of the amendment; no task is held and no approval reopened line is written, as a size line is no requirement; why: R3.S2 reopens approval for the amendment only and the skill holds tasks only for a requirement; cost if wrong: the text says one sentence more than the spec
- 2026-11-07T18:07Z Ruling: at small, the one review's fix round carries the Critical and Important findings only, the Minor findings are parked by one ruling and listed in the final report, and the cap ruling begins Ruling: T<n> open findings; at medium and large the whole-change fix wave takes the batched Minors as before; why: R6.S1, R13.S1 and T1.TS1; cost if wrong: a small change carries Minors to the final report instead of fixing them
- 2026-11-07T18:07Z Ruling: T4's Minor at plan.md:289 is fixed in the plan, not in swe-pod: R4.S3 is T1's check C4, and T2 tests R4.S1 and R4.S2; why: it is a lead behavior that does not carry R4's risk with the skill; cost if wrong: one scenario of an at-risk requirement has no blind test
- 2026-11-07T18:07Z Ruling: T4's Minor on the kept test fixtures (size: project and fix round 1/5 lines) is parked, nothing edited; why: they are inputs of agent-class tests that verify does not pick, the skill reads fix round lines by their prefix and reads no size name, and only test_T1_TS3 asserts the removed wording (ruled 17:54Z); cost if wrong: an agent-class test fails when someone runs it
- 2026-11-07T18:18Z Ruling: the plan's done-when "skills/swe-pod/ names no size" is read as names no size name (small, medium, large, spike, project size), not as banning the word size; why: R4.S2 check 4 needs the skill's skim lines to say the skim depends on the size; cost if wrong: a skill line says size where a stricter reading wanted a pointer to the lead
- 2026-11-07T18:41Z Ruling: swe-pod change/add-size-gauge merged into main by fast-forward, 3b22a1b..7168579, on the operator's word to check quickly and merge, before the re-review of the fix diff (stopped) and verify T5 and without integrate; why: the operator is short of tokens; the 12 tests of this change pass at 7168579, and so do kept I4, R5.S1 and R5.S2; kept I5 and R16.S1 fail the same way at 3b22a1b and 7168579 (no handles or agent-run ledgers in the harness inputs); cost if wrong: a wording disagreement unreviewed in main until a follow-up fix; the space still pins swe-pod 3b22a1b and process @2, the change is not archived, its tests are not promoted, no final report
- 2026-12-01T18:24Z Ruling: add-size-gauge is integrated on the operator's word with no verify evidence: T5 never ran, and swe-pod main has since moved on through direct edits to process@5 at 04d8fc9; the nine kept tests last passed at 7168579 (ruling 18:41Z) and are not rerun here; why: the code merged on 2026-11-07 and the operator asked to close it out; cost if wrong: a kept test fails at 04d8fc9 and shows at the next change's verify
- 2026-12-01T18:24Z Ruling: this change's I1, I2 and I3 are not kept: they pin swe-pod-process@3 and the space now pins @5, so they are known to fail; the older I1, I2 and I3 they replace move out as superseded, as the plan says; why: tests/ keeps no test known to fail; cost if wrong: no interface test of PROCESS.md, the role files and the templates until one is written version-free

## Deferred minors
- T4 Minor findings in swe-pod: fixed in fix round 1 (61d67db..7168579),
  ruling 2026-11-07T18:07Z
- T4 Minor at plan.md:289: fixed in the plan, ruling 2026-11-07T18:07Z
- T4 Minor on the kept test fixtures: parked by the ruling at 2026-11-07T18:07Z

## Test suggestions
- T1.TS1 cap ruling closes the finding: tested test_T1_TS1_cap_ruling_closes_finding
- T1.TS2 legacy size names for open specs: dropped, ruling 2026-11-07T17:54Z

## Open questions
- Interface tests of PROCESS.md, the role files and the templates that do
  not pin a process version: operator, as a future change

## Branches
| Repo | Branch | Head |
|---|---|---|
| swe-pod | change/add-size-gauge, merged into main | 7168579 |

## Test cost
| Expensive runs | Estimate | Actual | Actual / estimate |
|---|---|---|---|
| wall time (s) | 0 | 0 | n/a: no agent-class or live-class run |
| spend (USD) | 0 | 0 | n/a: no expensive run |

- total test wall time: unknown; T2, T3 and T7 recorded no wall time
- test agents: 3 (T2, T3, T7)
- review agents: 2 (T4, and its fix-diff re-review, stopped)
- fix rounds: 1 (T1 round 1)
- asks to the operator about tests: 0

## Tests kept
- kept: test_R4_S1_terse_plan_sections: scenario test of a lasting requirement
- kept: test_R4_S2_terse_plan_meets_skill_rules: scenario test of a lasting requirement
- kept: test_R10_S1_role_files_model_opus: scenario test of a lasting requirement
- kept: test_R10_S2_no_text_allows_lesser_model: scenario test of a lasting requirement
- kept: test_R13_S1_small_cap_then_ruling: scenario test of a lasting requirement
- kept: test_R13_S2_large_cap_same_builder: scenario test of a lasting requirement
- kept: test_R13_S3_spec_cause_goes_to_author: scenario test of a lasting requirement
- kept: test_R13_S4_fix_round_line_carries_cap: scenario test of a lasting requirement
- kept: test_T1_TS1_cap_ruling_closes_finding: guards the cap ruling form no other kept test covers
- not kept: test_I1_process_md, test_I2_role_definitions, test_I3_d3_templates: pin swe-pod-process@3, known to fail at @5 (ruling 2026-12-01T18:24Z)
- moved out: tests/right-size-testing/test_I1_process_md, test_I3_d3_templates: superseded by this change's I1 and I3
- moved out: tests/build-swe-pod/test_I2_role_definitions: superseded by this change's I2
- moved out: tests/build-swe-pod/test_T1_TS3_single_seat_fresh_planner: made stale, ruling 2026-11-07T17:54Z

## Costly regression tests not run
- None: this change made no agent-class or live-class run
