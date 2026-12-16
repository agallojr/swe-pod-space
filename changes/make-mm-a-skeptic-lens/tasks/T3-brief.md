# T3 brief

- change: make-mm-a-skeptic-lens
- task: T3
- role: test

## Task
### T3 One test task
- role: test
- after: [T1, T2]
- runs: local (P1), in its own visible tab (P2)
- needs: macos-laptop
- serves: [R2, R3, R5]
- done when: the blind tests of R2, R3 and R5 in the test map are
  written in `changes/make-mm-a-skeptic-lens/tests/`. Each test is run at
  the base commit set, with its result in the ledger. Any routed
  suggestions are tested or declined. Then an evidence record from verify
  at the T1 head, `selection: targeted`, gives a result for every scenario
  (R1.S1 to R1.S3 and R4.S1 rerun as `T1 done-when`), the agent-mesh unit
  suite, Q1 and Q2.
- steps that bind the tests:
  - R2 and R3 each drive `/lens skeptic <fixture note>` in a fixture node
    (section 2), one run per test. Each fixture note is written from the
    spec, with every number and source in the fixture itself. The test
    judges the review file only: its front matter, the severity of each
    objection, and the paths and ids it cites. It never judges the
    wording.
  - R5's tests are script class. In a temporary `HOME` and config dir,
    with a local bare-repo bus and agent-mesh from local clones only (no
    network), each test runs `install/install.sh --bus <file url> --path
    <bus>` at base, moves the bus's product pin to the commit under test,
    and runs the installer again.
  - At base, R2.S1 to R3.S2 fail because `/lens` refuses `skeptic`, and
    R5.S1 fails because the `mm` links stay. R5.S2 guards behavior the
    base already has, so it passes at base, as expected. The lead does not
    return it for that.
- runs it makes, agent class, for the lead's ask. A small plan has no
  expensive-runs table (`PROCESS.md §4`), so the lead asks before each of
  these and before T1's runs. Spend is estimated at Opus 5.5 API rates:
  4 USD per million input tokens, 20 USD per million output tokens, and
  0.20 USD per million cache-read tokens. Runs are serial.
  - T1, R1 at the branch head: R1.S1, 300 s and 1.50 USD, cap 900 s;
    R1.S2, 480 s and 3.00 USD, cap 1200 s; R1.S3, 90 s and 0.50 USD,
    cap 300 s. T1 total: 870 s, 5.00 USD.
  - T3, at base: R2.S1, R2.S2, R3.S1 and R3.S2, each refused, 90 s and
    0.50 USD each, cap 300 s. Subtotal: 360 s, 2.00 USD.
  - T3, at verify: the same four at the head, 300 s and 1.50 USD each,
    cap 900 s; plus the R1 reruns, 870 s and 5.00 USD. Subtotal: 2070 s,
    11.00 USD.
  - Total for the change: 3300 s, 18.00 USD. Twice the estimate, the ask
    point, is 6600 s or 36.00 USD.
  - Heavy script-class check, not agent class: the agent-mesh unit suite
    (Q2), expected 210 s, cap 600 s, run once in T1 and once in verify.


## Spec
changes/make-mm-a-skeptic-lens/spec.md

## Interface contract
- `/lens <name[,name...]|all> <target> [focus: <text>]`, unchanged. After
  the change, the lenses it offers are exactly `qc-skeptic` and `skeptic`.
  For an unknown name it lists those two and writes nothing.
- Lens files: `lenses/skeptic/agent.md`, with front matter
  `name: lens-skeptic`, `model: inherit` and
  `tools: Read, Grep, Glob, Bash, WebSearch, WebFetch, Write`. The lens has
  no `lenses/skeptic/dossier.md`.
- Installed link: `<config dir>/agents/lens-skeptic.md` ->
  `<bus>/product/lenses/skeptic/agent.md`, made by `install/install.sh`
  under the rule it already uses for every `lenses/*/agent.md`.
- Review: `<out>/skeptic.md`, in the review format of `lenses/README.md`.
  Its front matter has `lens: skeptic` and `verdict:`, one of `holds`,
  `holds-with-caveats`, `overstated` or `unsupported`. Its sections come in
  this order: `## Verdict`, `## Objections`, `## Concessions`,
  `## What would change my mind`, `## Unverified / out of lane`. Each
  objection's `**Severity:**` is `fatal`, `major` or `minor`. A skeptic
  review cites a source by repo path or full URL, never by a dossier id.
- Output folder:
  `<REPO_PATH>/spaces/tmp/lens/<YYYYMMDDTHHMMZ>-<target-slug>/`, holding
  one `<name>.md` per lens and `panel.md`. The panel table has one row per
  lens: lens, verdict, top objection, severity.
- Installer: `install/install.sh --bus <url> --path <bus>`, with its flags
  unchanged. Each run removes every link directly under
  `<config dir>/hooks`, `<config dir>/skills` and `<config dir>/agents`
  that both points into `<bus>` and resolves to nothing. It prints
  `==> removed dead link <link path>` for each one and touches nothing
  else.
- Fixture node, for every test that runs `/lens`: a throwaway bus folder
  with no remote. Its `product/` holds agent-mesh at the commit under test.
  The session's identity sets `REPO_PATH` to that folder, and its `/lens`
  skill and `lens-*` subagents come from that product by the installer's
  link rule. Never edit the live node's config dir or its bus, and never
  switch the live product checkout. The mechanism is the test agent's
  choice and goes in each test's Given. On this environment class, a
  session started with an isolated config dir can lose its sign-in. A
  session that cannot sign in that way is a harness error
  (`PROCESS.md §7`), for the lead to rule on, not a fail.


## Global constraints
- P1: all pod members run locally on this laptop.
- P2: each pod member runs as its own visible tab in the CodeAgentSwarm app.

- Operator decisions after the go, which change this task's entry above
  (ledger rulings, quoted):
  2026-12-16T22:23Z Ruling: on agallojr's word, "make it mechanical - there's no real content to review, just that
                    the skeptic is invoked", the tests check only that the skeptic is invoked and writes its
                    review in the contract's form. R1.S1 to R1.S3 run as planned. R2 and R3 are tested by
                    static checks of the lens definition and the contract text, and by the citation form of
                    the R1.S1 review (no dossier id; a path or URL only), with no run that judges a verdict.
                    T3 drops its R2 and R3 runs at base and at verify, and verify reruns the R1 runs only;
                    why: the operator's word after the go; cost if wrong: a skeptic that grades content
                    badly ships with no run that shows it, which the operator accepts
  2026-12-16T22:30Z Ruling: R1.S1 to R1.S3 are checked mechanically, on agallojr's word to make the tests
                    mechanical, since a fixture session cannot sign in: R1.S1 by one run of the branch's
                    lenses/skeptic/agent.md as a subagent of the signed-in test session against a short
                    fixture note, its review checked for lens: skeptic, a verdict of the four and the five
                    sections in order; R1.S2 and R1.S3 by a desk check that the branch's lenses/ holds
                    exactly qc-skeptic and skeptic and that /lens names lenses by that folder with its steps
                    unchanged; T3's verify makes these checks and T1 is not sent back for them; why: no
                    fixture sign-in without the operator, who asked for mechanical checks; cost if wrong: the
                    /lens wiring and its panel are shown by reading, not by a run
- So: write the R2 and R3 tests as static checks, from the spec's words,
  of the lens definition and the lens contract, plus the citation form of
  the R1.S1 review; make no run that judges a verdict, and drop the R2 and
  R3 runs at base and at verify. Write the R1.S1 check so that it passes the
  lens file's text to a subagent of this session; judge only the review
  file it writes. Never edit, switch or sign in to the live config dir.
- Runs this task may make, on the operator's word (ledger, 2026-12-16T22:23Z,
  `ask: agallojr before T3`): R1.S1 to R1.S3 at verify, within the change's
  1740 s and 10.00 USD at estimate. R1.S1 is one agent run, 300 s expected,
  cap 900 s; R1.S2 and R1.S3 are desk checks with no run.
- Heavy script-class check: the agent-mesh unit suite (Q2), expected 217 s,
  cap 600 s, run once at verify.
- The R5 tests are script class: a temporary HOME and config dir, a local
  bare-repo bus and agent-mesh from local clones only, no network.

## Test map
| Scenario | Test | Class | Risk it covers | Expected (s) | Keep | Written by | Unit tests that also cover it |
|---|---|---|---|---|---|---|---|
| R1.S1 | T1 done-when | agent | small: the lens is installed and writes the contract's format | 300 | not kept: a builder's check | T1 | none |
| R1.S2 | T1 done-when | agent | small: `all` picks up the second lens and the panel has two rows | 480 | not kept: a builder's check | T1 | none |
| R1.S3 | T1 done-when | agent | small: the refusal lists both lenses and writes nothing | 90 | not kept: a builder's check | T1 | none |
| R2.S1 | test_R2_S1_unread_source_unverified | agent | at risk: a claim with no readable source is listed as unverified, and no dossier id is cited | 300 | keep | T3 | none |
| R2.S2 | test_R2_S2_read_file_cited_by_path | agent | at risk: a point about a number cites the file the lens read, by path | 300 | keep | T3 | none |
| R3.S1 | test_R3_S1_sourced_but_wrong_not_holds | agent | at risk: good grounding hides a conclusion that does not follow | 300 | keep | T3 | none |
| R3.S2 | test_R3_S2_sound_note_holds | agent | at risk: an over-strict skeptic that never says holds | 300 | keep | T3 | none |
| R4.S1 | T1 done-when | script | small: a leftover mm file or mention | 1 | not kept: a builder's check | T1 | none |
| R5.S1 | test_R5_S1_upgrade_prunes_retired_links | script | at risk: retired links left behind, or live links broken, on upgrade | 30 | keep | T3 | agent-mesh/tests/unit/test_install_prune_links.sh |
| R5.S2 | test_R5_S2_foreign_links_and_files_kept | script | at risk: the installer deleting what it did not make | 30 | keep | T3 | agent-mesh/tests/unit/test_install_prune_links.sh |


## Standards
none recorded (the space's `standards.md` has no `tests` entry)

## Start from
- base commit set: {space: 20feb31, agent-mesh: 13d5d5e}
- commit set under test: {space: e2292bb, agent-mesh: aaaa95c}

## Suggestions
### T1.TS1 Bus reached through a symlinked path
- for the tester: R5.S1 is at risk when the installer's `--path` names the
  bus through a symlink (or the links were made through one path and the
  rerun is given the other). Input: an upgrading node whose bus folder is
  reached through a symlink, installed and re-run through that link.
  Expected failure: the retired skill links stay dead after the rerun.

## Result goes to
- tests: changes/make-mm-a-skeptic-lens/tests/
- at base: each new test's result at the base commit set, with its reason,
  for the ledger
- evidence: changes/make-mm-a-skeptic-lens/evidence/<YYYYMMDDTHHMMZ>.md (verify)
- report: changes/make-mm-a-skeptic-lens/evidence/<YYYYMMDDTHHMMZ>-T3-report.md

Do not read plan.md, ledger.md, any other brief, report or review, or any code-repo diff or implementation body.
