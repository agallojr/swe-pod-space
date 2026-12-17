# make-mm-a-skeptic-lens: plan

- change: make-mm-a-skeptic-lens; spec approved 2026-12-16T21:56Z
- size: small
- planner: agallojr/plan
- base commit set: {space: 20feb31, agent-mesh: 13d5d5e, swe-pod: 82a59fe}
- code branches: change/make-mm-a-skeptic-lens in agent-mesh

## 1. Goal and approach
Add a general `skeptic` lens beside `qc-skeptic`. It has no dossier and
grades a target on two axes, grounding and merits, so the lens contract
makes a dossier optional. The `mm`, `mm-on` and `mm-off` skills and the
`mm-qa-gate.py` hook are deleted. The installer then removes the dead links
in the node's config directory that point into the bus. One build task in
agent-mesh does all of it.

## 2. Interface contract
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

## 3. Global constraints
- P1: all pod members run locally on this laptop.
- P2: each pod member runs as its own visible tab in the CodeAgentSwarm app.

## 5. Tasks
### T1 Skeptic lens, optional dossier, mm retired, installer prune
- role: build
- repo: agent-mesh
- after: []
- runs: local (P1), in its own visible tab (P2)
- needs: macos-laptop
- serves: [R1, R2, R3, R4, R5]
- risk: at risk: R2, R3 and R5 are at risk (section 6); R1 and R4 are small
- touches: lenses/skeptic/agent.md (create), lenses/README.md,
  skills/lens/SKILL.md, skills/mm/ (delete), skills/mm-on/ (delete),
  skills/mm-off/ (delete), hooks/mm-qa-gate.py (delete),
  install/install.sh, install/node-config.py,
  tests/unit/test_install_prune_links.sh (create), INSTALL.md,
  skills/mesh-load/SKILL.md, spec/memory-spaces.md
- consumes: nothing from another task
- produces: the surface in section 2
- steps:
  1. Unit test first:
     `tests/unit/test_install_prune_links.sh`, sourcing `lib.sh` and
     calling `unit_setup`. Build `$T/bus/product/skills/lens/SKILL.md`
     and `$T/bus/product/lenses/skeptic/agent.md`, plus a link
     `$T/buslink -> $T/bus`. In `$CLAUDE_CONFIG_DIR`, create these links:
     `skills/retired-a`, `skills/retired-b` and `agents/lens-retired.md`,
     each pointing at a missing path under `$T/bus/product/` (the names
     stand in for the mm skills; R4 keeps those words out of the repo);
     `skills/lens` pointing at its existing folder;
     `agents/lens-skeptic.md` pointing at the existing `agent.md`;
     `skills/old`, pointing at the missing
     `$T/buslink/product/skills/old`; and `skills/outside`, pointing at the
     missing `$T/elsewhere/gone`. Also create a regular file,
     `skills/notes.txt`. Run
     `/usr/bin/python3 install/node-config.py prune-links "$CLAUDE_CONFIG_DIR" "$T/bus"`.
     Assert exit 0 and exactly four lines `==> removed dead link <path>`,
     for `retired-a`, `retired-b`, `lens-retired.md` and `old`. Assert
     that `skills/lens`, `agents/lens-skeptic.md`, `skills/outside` (still
     a link, still dead) and `skills/notes.txt` (same bytes) remain. Assert that a second run
     prints nothing. Watch the test fail.
  2. Add the `prune-links <config dir> <bus path>` subcommand to
     `install/node-config.py`. It must run under Python 3.6 or later, and
     the docstring lists it. It looks only at entries directly in `hooks/`,
     `skills/` and `agents/`. It unlinks an entry when three things hold:
     the entry is a symlink; its target, made absolute against the link's
     folder, begins with `<bus path>/` or with `realpath(<bus path>)/`;
     and `os.path.exists` on the link is false. Watch the test pass.
  3. In `setup_node` of `install/install.sh`, after the three link loops,
     call `"$PY" "$HELPER" prune-links "$CONFIG" "$B"`. Add one sentence
     on it to the Claude Code config bullet of `INSTALL.md`.
  4. Create `lenses/skeptic/agent.md` from `qc-skeptic/agent.md`'s shape.
     Under Load first, it reads only the contract. Its stance covers two
     axes. Grounding: is each claim checked against its source? Merits: is
     the content right, and does the conclusion follow? Its verdict rule:
     `holds` only when both axes pass. A conclusion that does not follow
     from its own sourced numbers gets a `major` or `fatal` objection that
     names the conclusion, and a verdict other than `holds`. It cites only
     what it read in this session, a file by repo path and a page by full
     URL. Every other claim goes under `## Unverified / out of lane`. It
     never cites a dossier id. It does not grade against any operator
     guidance. It concedes what holds, and its final message is the
     verdict line and the top objection. No file T1 adds or edits,
     `node-config.py`'s docstring and the unit test included, contains
     any of R4's search words.
  5. `lenses/README.md`. In the layout, mark `dossier.md` as optional.
     Contract rule 1 adds: a lens with no `dossier.md` cites only sources
     it read in the same session, and labels every other claim
     `unverified`. Rule 6 applies only to a lens that has a dossier. The
     `Evidence` line becomes "dossier id(s), or the path or URL of a source
     read this session; `unverified` if neither". "Adding a lens" says the
     dossier is optional. In `skills/lens/SKILL.md`, name `skeptic` beside
     `qc-skeptic` in the description. Leave its steps as they are.
  6. Delete `skills/mm/`, `skills/mm-on/`, `skills/mm-off/` and
     `hooks/mm-qa-gate.py`. In `skills/mesh-load/SKILL.md` §6 and
     `spec/memory-spaces.md` (the "Load projX" list), drop the comparison
     to `mm-on`'s flag and keep the rest of each sentence.
  7. Commit to `change/make-mm-a-skeptic-lens` with the `Change:` and
     `Task: T1` trailers, and push.
- done when, at the branch head:
  - `bash -n install/install.sh` exits 0 (Q1). It is the only changed
    shell script besides the new test, which also passes `bash -n`.
  - `bash tests/unit/run.sh` prints `unit 12/12 pass` and exits 0. The
    base prints `unit 11/11 pass` in 209 s. Q2 is read as the 11 base
    files all still passing, with no failure; the added file makes 12.
    Cap: 600 s.
  - R4.S1: `git grep -n -I -w -E 'mm|mm-on|mm-off|mm-qa-gate|mini-me' HEAD`
    prints only hits inside a `yyyy-mm-dd` or `YYYY-MM-DD` pattern.
    `git ls-tree -r --name-only HEAD | grep -w -E 'mm|mm-on|mm-off|mm-qa-gate|mini-me'`
    prints nothing.
  - R1.S1: in a fixture node (section 2), `/lens skeptic <a short Markdown
    note>` leaves one `skeptic.md` in the run's output folder, with
    `lens: skeptic`, a verdict from the four, and the five sections in
    order.
  - R1.S2: in the same node, `/lens all <the same note>` writes a
    `panel.md` with exactly two rows, `qc-skeptic` and `skeptic`. Each row
    has a verdict and a top objection.
  - R1.S3: in the same node, `/lens mm <the same note>` writes no file
    under `spaces/tmp/lens/`, and its reply names `qc-skeptic` and
    `skeptic`.
  - The R1 runs are agent class: the lead asks before T1 (section 6, T3).
  - The whole-change review has no Critical or Important finding.

## 6. Test tasks
Risk:

| Requirement | Risk | Reason |
|---|---|---|
| R1 | small | A missing link, a wrong name or a malformed review shows on the first `/lens` run. The format is the contract's, and the steps of `/lens` that make the panel and refuse a name do not change. |
| R2 | at risk | A lens with no dossier that cites a source it never read looks grounded. The fault shows only when a reader chases the citation. |
| R3 | at risk | Grading merits as well as grounding is the reason the lens exists. A skeptic that passes a well-sourced wrong conclusion fails silently, and so does one that never says `holds`. |
| R4 | small | One grep at the branch head shows any leftover at once. |
| R5 | at risk | The installer deletes in the operator's config dir. A loose rule removes links it did not make, which shows only later, when a skill or agent goes missing, and the upgrade path runs once per node. |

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

## 7. Review tasks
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

## 8. Integrate task
### T4 Integrate
- role: lead
- after: [T3, T2]
- runs: local (P1), in its own visible tab (P2)
- needs: any
- docs: agent-mesh `lenses/README.md`, `skills/lens/SKILL.md`,
  `INSTALL.md`, `skills/mesh-load/SKILL.md`, `spec/memory-spaces.md`.
  `docs/operator-manual.md` is not edited by this change.
- open plans: project-role-placement also branches agent-mesh from
  13d5d5e. Of the files T1 touches, these are ones it may edit too:
  `install/install.sh`, `install/node-config.py` (it holds the identity
  subcommand), `INSTALL.md` and `spec/memory-spaces.md`. Rule on merge
  order at integrate. The change that merges second rebases onto the new
  `main` and verifies again (`PROCESS.md §2`).
- tests: promote `test_R2_S1_*`, `test_R2_S2_*`, `test_R3_S1_*`,
  `test_R3_S2_*`, `test_R5_S1_*` and `test_R5_S2_*` to
  `tests/make-mm-a-skeptic-lens/`. Nothing is superseded.
- operator steps after merge, from the spec's Open calls, which the pod
  does not do: remove the mm hook's entry from the shared Claude Code
  settings, reword the guidance overlay's "Skills, workflows & QA"
  section, and rerun the installer on each node.
- done when: merged in depends order on the human's word; kept tests
  promoted; pins advanced; final report filed with its test cost, actual
  against the 3300 s, 18.00 USD estimate.

## 9. Test map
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

## Self-review
- [x] every requirement maps to a build task: R1 to R5 all map to T1
- [x] every scenario maps to a test: all ten are in section 9, each with a test name and its writer
- [x] no step says "TBD", "handle edge cases" or "add tests"
- [x] names and types agree across tasks: `lens-skeptic`, `skeptic.md`, `prune-links` and the removal line are the same in sections 2, 5, 6 and 9
- [x] every task has role, after, runs and done-when: T1 to T4
- [x] every planned test names the risk it covers: section 9's risk column
- [x] every agent- and live-class run has its wall time, spend and caps, with the totals: in T3's run list, since a small plan has no expensive-runs table; the lead still asks before them
- [x] a live or heavy test is listed only to reproduce a reported defect and confirm its fix, or with the reason no cheaper check can show the behavior: there is no live test; the agent runs are there because only a `/lens` session shows R1 to R3; the heavy unit suite is Q2, which the spec declares
- [x] the reviews follow section 7 for the change's size: small, so one whole-change review, Critical and Important only, after T1 and before T3
- [x] a medium or large plan has a doc task exactly when a requirement is user-visible, and a trivial or small plan has none: small, no doc task; T1's done-when covers the docs it touches
- [x] every planning instruction of the spec is in section 3, verbatim and by id, and every task it governs follows it: P1 and P2; every task runs local in its own tab
- [x] a small or trivial plan has the sections the terse or stub plan keeps, and no other: 1, 2, 3, 5, 6, 7, 8, 9 and Self-review
