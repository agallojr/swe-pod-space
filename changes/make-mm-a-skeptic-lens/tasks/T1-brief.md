# T1 brief

- change: make-mm-a-skeptic-lens
- task: T1
- role: build
- repo: agent-mesh

## Task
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

## Requirements
### R1 A general skeptic lens
The product SHALL offer a lens named `skeptic`, installed beside
`qc-skeptic`, that `/lens` runs against any target file and that writes one
review in the contract's review format.

#### R1.S1 Run alone
- GIVEN a node installed from the change's agent-mesh commit
- WHEN the operator runs `/lens skeptic <a Markdown note>`
- THEN one review file appears in the run's output folder, with front matter
  `lens: skeptic` and a verdict from the contract's four values, and the
  sections the contract lists, in its order

#### R1.S2 Panel of two
- GIVEN the same node
- WHEN the operator runs `/lens all <a Markdown note>`
- THEN the panel lists two lenses, `qc-skeptic` and `skeptic`, each with its
  verdict and top objection

#### R1.S3 Unknown name still refused
- GIVEN the same node
- WHEN the operator runs `/lens mm <a Markdown note>`
- THEN no review is written, and the reply lists `qc-skeptic` and `skeptic`
  as the available lenses

### R2 A dossier is optional
The lens contract SHALL let a lens have no dossier, and SHALL require such a
lens to cite only sources it read in the same session, labelling every other
claim it makes as unverified.

#### R2.S1 Claim the skeptic cannot check
- GIVEN a target note stating a result whose source is neither in the note
  nor in any file or page it cites
- WHEN the `skeptic` lens reviews it
- THEN the review lists that claim under "Unverified / out of lane", and
  cites no dossier id anywhere

#### R2.S2 Claim it can check
- GIVEN a target note that cites a file in the same repo for a number
- WHEN the `skeptic` lens reviews it
- THEN any objection or concession about that number cites that file by
  path, as a source the lens read

### R3 Grounding and merits
The `skeptic` lens SHALL grade a target on both whether its claims are
checked against their sources and whether its content is right on the
merits, so that a well-sourced but wrong conclusion does not get the verdict
`holds`.

#### R3.S1 Well-sourced, wrong
- GIVEN a target note whose every number is copied correctly from a cited
  file, but whose conclusion does not follow from those numbers
- WHEN the `skeptic` lens reviews it
- THEN the verdict is not `holds`, and an objection of severity `major` or
  `fatal` names the conclusion

#### R3.S2 Sound target
- GIVEN a short target note whose claims are cited, correct, and whose
  conclusion follows
- WHEN the `skeptic` lens reviews it
- THEN the verdict is `holds` or `holds-with-caveats`, with no `fatal`
  objection

### R4 mm is gone
The product SHALL carry no `mm`, `mm-on` or `mm-off` skill, no per-turn QA
hook, and no doc that names mm as a current feature or uses it as a
pattern.

#### R4.S1 Nothing left in the product
- GIVEN agent-mesh at the change's commit
- WHEN its files are searched, whole word, for `mm`, `mm-on`, `mm-off`,
  `mm-qa-gate` and `mini-me`
- THEN the only hits are the month field of date patterns such as
  `yyyy-mm-dd`

### R5 No dead links after reinstall
Re-running the installer SHALL leave no link in the node's Claude Code
config directory that points into the bus at a file or folder that no
longer exists.

#### R5.S1 Upgrading node
- GIVEN a node installed before the change, with links for the `mm`,
  `mm-on` and `mm-off` skills
- WHEN the bus is moved to the change's commit and the installer is re-run
- THEN those three links are gone, the `skeptic` lens link is present, and
  every other link the installer made still resolves

#### R5.S2 Links it did not make
- GIVEN the same node, with a dead link in its config directory that points
  outside the bus, and a regular file in its skills folder
- WHEN the installer is re-run
- THEN both are left as they were

## Interfaces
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

## Standards
### S1 Writing
- area: docs
- applies to: all
- source: agent-mesh:guidance/best-practices.base.md@529f3f0, section "Writing & communication"
- status: found

### S2 Python
- area: code
- applies to: Python
- source: agent-mesh:guidance/best-practices.base.md@529f3f0, section "Python & code"
- status: found

### S3 Shell scripts
- area: code
- applies to: the repos' shell scripts
- source: verbatim, from the operator's word at the survey
- status: default, confirmed by agallojr
Portable POSIX `sh` that runs unchanged with BSD and GNU tools. ShellCheck
was suggested with it and is not confirmed.

### S4 Markdown docs and diagrams
- area: docs
- applies to: all
- source: verbatim, from the operator's guidance
- status: found
Notes are Markdown, not HTML. Standardize research notes and documents on
Markdown (`.md`) so they diff cleanly and render anywhere. Diagrams: use D2,
not PlantUML. For new diagrams (architecture cartoons, flow/box diagrams),
author in D2 with the ELK layout engine.

## Rulings
2026-12-16T22:12Z Ruling: T1 runs its R1 lens checks (agent class, 870 s and 5.00 USD at estimate) only once
                  this ledger holds the operator's ask: line for them, and until then builds the rest
                  and reports them not run; why: the plan has the lead ask before them, and a visible
                  session never hears the lead; cost if wrong: T1 reports later, or reruns once

## Start from
- agent-mesh: branch change/make-mm-a-skeptic-lens at 13d5d5e
- space: main at 8b93cfd

## Result goes to
- code: commits on change/make-mm-a-skeptic-lens in agent-mesh, trailers Change: make-mm-a-skeptic-lens and
  Task: T1, pushed
- report: changes/make-mm-a-skeptic-lens/tasks/T1-report.md
