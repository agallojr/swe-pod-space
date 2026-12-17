# make-mm-a-skeptic-lens: turn mm into a general skeptic lens beside qc-skeptic

- size: small
- owner: agallojr
- repos: [agent-mesh]
- supersedes: []
- approved: agallojr 2026-12-16T21:56Z
- integrated: agallojr 2026-12-17T00:35Z

## Why

The operator's words: "let's rename mm to be a general skeptic and keep it
with lens-qc-skeptic." Today mm is a separate QA skill with its own protocol,
written twice (once in the skill, once in its per-turn hook), that grades the
last chat reply green, yellow or red. The lenses are the product's reviewers:
qc-skeptic reviews a file under one contract and writes a review in one
format. A general skeptic belongs there, as a second lens, under the same
contract. That also gives `/lens` a real two-lens panel, which it cannot
produce with one lens.

## Scope

In:
- A general-purpose skeptic lens, `skeptic`, in agent-mesh's lenses folder
  beside `qc-skeptic`, run through `/lens` like any lens.
- The lens contract: a dossier becomes optional, with the rule for a lens
  that has none.
- Retiring mm: the `mm`, `mm-on` and `mm-off` skills and the per-turn QA
  hook leave the product, and the per-turn QA mode goes with them.
- The installer leaving no dead link to a retired skill, lens or hook in the
  node's Claude Code config directory.
- agent-mesh docs that cite mm as a live feature or a pattern.

Out:
- Moving pod roles to nodes per project, and the rest of change
  project-role-placement.
- The qc-skeptic lens itself: its stance and dossier are unchanged.
- Any other new lens (numerics referee, advocate, venue referee,
  reproducibility).
- Grading a chat reply rather than a file: retired with mm, not replaced.
- The operator's own files, which the pod does not edit; the operator steps
  are listed under Open calls.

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

## Quality

### Q1 Shell syntax
The changed shell code SHALL parse.
- check: `bash -n` on every changed shell script; passing is exit 0 for each

### Q2 Existing unit tests
The change SHALL not break the product's unit tests.
- check: agent-mesh `tests/unit/run.sh`; passing is the same pass count as at
  the base commit and no failure

## Planning instructions

- P1: all pod members run locally on this laptop.
- P2: each pod member runs as its own visible tab in the CodeAgentSwarm app.

## Approaches

The operator picked from two forks.

What happens to `/mm`, `/mm-on`, `/mm-off`:
1. Keep them under new names, so the skeptic also grades every chat reply.
   Keeps the per-turn mode, but keeps a second protocol outside the lens
   contract.
2. Retire them; the skeptic is an ordinary lens run through `/lens` against
   a file. One protocol, one place. Loses per-turn grading of chat replies.
3. Keep the names, backed by the lens. Keeps the commands, but a lens
   reviews a file, not a chat reply, so the commands would mean something
   new under an old name.
Picked: 2, by the operator.

What the skeptic argues from:
1. No dossier: make a dossier optional in the contract; the skeptic cites
   only what it read in the session, with mm's two axes, grounding and
   merits, as its stance. Closest to mm; a one-rule contract change.
2. A starter dossier of general overclaim patterns. Keeps the contract
   as is, but the entries need writing, sourcing and upkeep.
3. The operator's guidance as its dossier. Carries mm's guidance reload
   over, but ties a product lens to a deployment's private files.
Picked: 1, by the operator.

## Open calls

- Size: small, one repo and low risk; it is over the guide at five
  requirements, and R1 to R3 need agent-class tests (a lens run per
  scenario, minutes each); confirm small or name medium.
- Name: the lens is `skeptic`, its subagent `lens-skeptic`; mm's name is not
  kept anywhere.
- Model: the skeptic runs on the caller's model, as qc-skeptic does; mm's
  one-tier-lower choice is dropped.
- Verdict: the contract's four verdicts (holds, holds-with-caveats,
  overstated, unsupported) replace mm's green, yellow and red.
- Guidance: the skeptic does not grade a target against the operator's
  guidance rules; it gets the guidance only as every session does.
- Dossier staleness: the contract's staleness rule applies only to a lens
  that has a dossier.
- Dead links: R5 makes the installer prune only links that point into the
  bus and resolve to nothing; the other path is to leave the three old
  links for the operator to delete by hand.
- R4: at the base, the hits besides the mm skills and hook are the two docs
  that cite "`mm-on`'s flag" as a pattern (the memory-spaces spec and the
  mesh-load skill) and date patterns; those two docs get reworded.
- Operator steps, not pod work, after merge: remove the mm hook's entry from
  the shared Claude Code settings file, and reword the "Skills, workflows &
  QA" section of the guidance overlay, which names mm, `/mm-on` and
  `/mm-off`. Leftover per-session mm flag files in the config directory are
  harmless and nothing reads them.
- Base: agent-mesh main at 13d5d5e and swe-pod process 8 at 82a59fe; the
  space's pins are being updated before the go.
