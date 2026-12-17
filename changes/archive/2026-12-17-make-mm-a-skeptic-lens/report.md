# make-mm-a-skeptic-lens: final report

- change: make-mm-a-skeptic-lens
- spec: changes/make-mm-a-skeptic-lens/spec.md
- latest evidence: ev-20261216T2259Z

## Scenarios
| Scenario | Test | Result | Evidence id |
|---|---|---|---|
| R1.S1 | check_R1_done_when (one skeptic run as a subagent, by ruling) | pass | ev-20261216T2259Z |
| R1.S2 | check_R1_done_when (desk check, by ruling) | pass | ev-20261216T2259Z |
| R1.S3 | check_R1_done_when (desk check, by ruling) | pass | ev-20261216T2259Z |
| R2.S1 | test_R2_S1_unread_source_unverified | pass | ev-20261216T2259Z |
| R2.S2 | test_R2_S2_read_file_cited_by_path | pass | ev-20261216T2259Z |
| R3.S1 | test_R3_S1_sourced_but_wrong_not_holds | pass | ev-20261216T2259Z |
| R3.S2 | test_R3_S2_sound_note_holds | pass | ev-20261216T2259Z |
| R4.S1 | check_R1_done_when (R4.S1 search) | pass | ev-20261216T2259Z |
| R5.S1 | test_R5_S1_upgrade_prunes_retired_links | pass | ev-20261216T2259Z |
| R5.S2 | test_R5_S2_foreign_links_and_files_kept | pass | ev-20261216T2259Z |

Quality: Q1 pass, Q2 pass (agent-mesh unit 12/12 pass, 227 s). Regression,
targeted: build-swe-pod/I7 pass; build-swe-pod/T11.TS6 fail, the same at base
13d5d5e, no bar by the 22:54Z ruling. Suggestion test T1.TS1 pass.

## Rulings
- 2026-12-16T22:12Z Ruling: T1 runs its R1 lens checks (agent class, 870 s and 5.00 USD at estimate) only once this ledger holds the operator's ask: line for them, and until then builds the rest and reports them not run; why: the plan has the lead ask before them, and a visible session never hears the lead; cost if wrong: T1 reports later, or reruns once
- 2026-12-16T22:23Z Ruling: on agallojr's word, "make it mechanical - there's no real content to review, just that the skeptic is invoked", the tests check only that the skeptic is invoked and writes its review in the contract's form. R1.S1 to R1.S3 run as planned. R2 and R3 are tested by static checks of the lens definition and the contract text, and by the citation form of the R1.S1 review (no dossier id; a path or URL only), with no run that judges a verdict. T3 drops its R2 and R3 runs at base and at verify, and verify reruns the R1 runs only; why: the operator's word after the go; cost if wrong: a skeptic that grades content badly ships with no run that shows it, which the operator accepts
- 2026-12-16T22:30Z Ruling: R1.S1 to R1.S3 are checked mechanically, on agallojr's word to make the tests mechanical, since a fixture session cannot sign in: R1.S1 by one run of the branch's lenses/skeptic/agent.md as a subagent of the signed-in test session against a short fixture note, its review checked for lens: skeptic, a verdict of the four and the five sections in order; R1.S2 and R1.S3 by a desk check that the branch's lenses/ holds exactly qc-skeptic and skeptic and that /lens names lenses by that folder with its steps unchanged; T3's verify makes these checks and T1 is not sent back for them; why: no fixture sign-in without the operator, who asked for mechanical checks; cost if wrong: the /lens wiring and its panel are shown by reading, not by a run
- 2026-12-16T22:30Z Ruling: T1's unit test passes the bus's alias as the bus path, since plan step 1 asserts a removal that the step 2 rule cannot make; the rule as step 2 states it stands; why: step 2 is the interface; cost if wrong: a dead link made through another alias of the bus stays, a miss that never removes a wrong link
- 2026-12-16T22:54Z Ruling: T1.TS1's failure is a defect in R5, and T1 goes back to its builder for fix round 1: prune-links also removes a dead link whose target, with its existing folders resolved, lies under the bus's real path, so a node installed through a symlinked --path and rerun with the real path, or the reverse, loses its retired links; this replaces the 22:30Z ruling's acceptance of that miss; why: the test shows R5.S1 failing on a plausible upgrade; cost if wrong: one small fix round
- 2026-12-16T22:54Z Ruling: test_R2_S2_read_file_cited_by_path goes back to its tester: under the 22:23Z ruling its check R2.S2.4 passes when the review cites the target's data file by path in an entry about the number and cites no dossier id; whether every such entry cites it is content grading, which the operator left out; why: the operator's word; cost if wrong: a review that cites the file once and then asserts uncited arithmetic passes
- 2026-12-16T22:54Z Ruling: test_R3_S1_sourced_but_wrong_not_holds goes back to its tester: its check R3.S1.2 passes when the lens definition names both the grounding axis and the merits axis as what it grades, in any text units; why: R3 says grade on both, not in one paragraph, as the tester itself reports; cost if wrong: none known
- 2026-12-16T22:54Z Ruling: build-swe-pod/T11.TS6 is no bar for this change: it fails the same two checks at base 13d5d5e, in spec/memory-spaces.md's status table, which this change does not edit; it goes to the operator as its own issue; why: not caused here; cost if wrong: none
- 2026-12-16T22:54Z Ruling: verify reruns the agent-mesh unit suite once, alone, after every other check, expected 217 s, cap 600 s; why: test_mesh_scan_workers.sh failed a timing check while installer tests loaded the node, and passed alone in 35 s; it is script class, so no ask; cost if wrong: about 217 s
- 2026-12-16T23:09Z Ruling: ev-20261216T2259Z's space value reads as 23a96fc, the commit that files the two corrected tests, whose sha256 match the ones its report gives; why: the tester ran them before they were filed and commits nothing; cost if wrong: none, the bytes match
- 2026-12-16T23:09Z Ruling: the change merges onto agent-mesh main at 68cea10 with no new verify; why: 68cea10 touches none of this change's files, pod.yaml's pin is still 13d5d5e, and a test merge is clean; cost if wrong: an interaction no test shows, caught by project-role-placement's verify, which runs on main's tip

## Deferred minors
None. The whole-change review (T2) reported no finding.

## Test suggestions
- T1.TS1 Bus reached through a symlinked path: tested test_T1_TS1_symlinked_bus_path;
  it found the alias defect fixed in fix round 1 (eaf0fa3)
- T1.TS2 Dead link into a folder named like the bus: declined: covered by
  test_install_prune_links.sh

## Open questions
- None open. Answered by the operator at integrate: the branch merged into main and was
  deleted; build-swe-pod/T11.TS6 retired as stale. The operator steps are done on this
  node: the retired hook's entry is out of the shared settings (0-kit dff3dae), the
  guidance overlay names the skeptic lens (core 1d58db8), and the dead mm links are pruned
  with the skeptic lens linked. Other nodes take it when the bus pins this product.

## Branches
| Repo | Branch | Head |
|---|---|---|
| agent-mesh | change/make-mm-a-skeptic-lens, merged into main as 2a7fd5e and deleted | eaf0fa3 |

## Test cost
| Expensive runs | Estimate | Actual | Actual / estimate |
|---|---|---|---|
| wall time (s) | 1740 | 72 | 0.0 |
| spend (USD) | 10.00 | unknown for 2 of 2 runs | unknown |

The estimate is the operator-approved one after the 22:23Z ruling (the plan's was
3300 s, 18.00 USD). The expensive runs were the two R1.S1 skeptic runs, 37 s and 30 s,
plus T1's attempt that stopped at sign-in in under 5 s.

- total test wall time: 1258 s (verify 420 s and 407 s; T1's two unit suite runs,
  214 s and 217 s)
- test agents: 2
- review agents: 1
- fix rounds: 1
- asks to the operator about tests: 2

## Tests kept
- kept: test_R2_S1_unread_source_unverified: the test map marks it keep (R2 at risk)
- kept: test_R2_S2_read_file_cited_by_path: the test map marks it keep (R2 at risk)
- kept: test_R3_S1_sourced_but_wrong_not_holds: the test map marks it keep (R3 at risk)
- kept: test_R3_S2_sound_note_holds: the test map marks it keep (R3 at risk)
- kept: test_R5_S1_upgrade_prunes_retired_links: the test map marks it keep (R5 at risk)
- kept: test_R5_S2_foreign_links_and_files_kept: the test map marks it keep (R5 at risk)
- kept with them: tests/README.md, run_test.py, harness/ and fixtures/, which they use
- not kept: check_R1_done_when: the builder's done-when checks, rerun by verify
- not kept: test_T1_TS1_symlinked_bus_path: not in the test map; its case is also in
  agent-mesh tests/unit/test_install_prune_links.sh
- moved out: build-swe-pod/T11.TS6 (test_T11_TS6_memory_spaces_scope_in_docs): stale,
  failing at base since later memory-spaces work marked more parts implemented; on the
  operator's word, to superseded-tests/; the spec supersedes nothing

## Costly regression tests not run
The 71 agent-class regression tests in tests/: none was selected, since no touched
path picks one, and none has run since its own change's verify.
