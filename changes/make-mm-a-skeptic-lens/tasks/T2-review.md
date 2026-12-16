---
task: T2
diff: agent-mesh 13d5d5e..aaaa95c
verdict: pass
---

## Spec compliance
- missing: none. R1: `lenses/skeptic/agent.md` exists with the plan's front
  matter (`name: lens-skeptic`, `model: inherit`, the seven tools) and no
  `dossier.md`. The installer's lens loop links it as `lens-skeptic.md`
  with no change. `/lens` finds lenses by the folders under
  `product/lenses/` and the bus overlay, so `all` gives `qc-skeptic` and
  `skeptic`, and an unknown name lists those two and stops. Its steps are
  unchanged. R2: contract rule 1 lets a lens have no dossier. Such a lens
  cites only what it read this session and labels the rest `unverified`.
  Rule 6 binds only a lens with a dossier, and the `Evidence` line takes a
  path or URL. No other file in the product says a dossier is required.
  R3: the lens grades grounding and merits and gives `holds` only when
  both pass. A conclusion that does not follow from its sourced numbers
  gets a `major` or `fatal` objection that quotes it, and a verdict other
  than `holds`. R4: the deletions and the two rewordings are in. R5:
  `prune-links` is called in `setup_node` after the three link loops.
- extra: the unit test adds five checks beyond plan step 1: a relative
  target, a `hooks/` link, a prefix-named sibling, a nested link and a
  missing `hooks/` folder. They test the rule; none goes past it.
- misread: none. The unit test passes the bus alias as the bus path, not
  plan step 1's `"$T/bus"`. The 2026-12-16T22:30Z ruling covers this, and
  the step 2 rule is built exactly as written.
- rulings: under the 22:23Z ruling, R2 and R3 are judged here by reading
  the lens and the contract, not by a run. Both read as the spec means.
  Under the 22:30Z ruling on R1.S1 to R1.S3, the desk check holds: the
  branch's `lenses/` holds exactly `qc-skeptic`, `skeptic` and
  `README.md`, and `skills/lens/SKILL.md` only changes its description.
  The R1.S1 run is for T3's verify.
- done-when, re-run at aaaa95c: `bash -n install/install.sh` and
  `bash -n tests/unit/test_install_prune_links.sh` both exit 0. The R4.S1
  `git grep -w` finds only the two `<yyyy-mm-dd>` hits in
  `skills/space-librarian/SKILL.md`, at lines 240 and 250. The `ls-tree`
  grep prints nothing. A wider case-insensitive grep for `mini-me` and
  `qa-gate` also finds nothing. `bash tests/unit/test_install_prune_links.sh`
  passes all 21 checks and exits 0 in 1.3 s. I did not re-run the full
  suite (Q2, about 215 s). Verify runs it.
- the rule this review must check: `prune-links` cannot remove a regular
  file or a link outside the bus. It holds, from
  `install/node-config.py:241-262`:
  - It unlinks an entry only when `os.path.islink` is true. A regular file
    or a real folder is skipped before its target is read.
  - It unlinks only when `os.path.exists` on the link is false, so a link
    that still resolves is kept.
  - Every root gets a trailing separator, so a target counts as in the bus
    only if a whole path part matches. A sibling folder whose name starts
    with the bus's name does not match.
  - `normpath` resolves `..` in the target as text, so
    `<bus>/../elsewhere` does not match.
  - It reads only the first level of `hooks/`, `skills/` and `agents/`.
  I probed it by hand in a temporary folder I then deleted. A bus path
  with a trailing slash still matched. So did a relative bus path, which
  matches through its real path. A real folder, a regular file and a link
  to the bus root were all kept.
- unit test coverage of that rule, both halves:
  - Regular file: the test checks `skills/notes.txt` keeps its bytes and is
    still not a link. The step-6 run also has a real folder, `skills/deep`,
    in `skills/`, and that run prints nothing.
  - Link outside the bus: `skills/outside` stays a dead link with the same
    target. The `bus2` sibling stays too, and its run prints nothing.
- deployment note, not a finding: after the bus takes this product pin,
  the shared settings entry for the retired per-turn hook runs a path that
  no longer exists. Claude Code calls it directly, not through an
  interpreter. So it fails with exit 127, which Claude Code treats as a
  non-blocking error, until the operator does the spec's step to remove
  it. Prompts are not blocked.
- size: small still fits. One repo, one build task, 13 files.

## Quality
- structure: `prune_links` is short, follows the file's other subcommands
  (`say` output, an entry in the `cmds` table and in the docstring), and
  parses under the Python 3.6 grammar. Its added lines fit in 88 columns,
  and `git diff --check` is clean. The two long lines are the front-matter
  `description:` of each lens file, as `qc-skeptic/agent.md` has (S2). The
  installer call is one line in the existing style (S3; the repo's tests
  and `install.sh` are bash, as before). The docs are terse Markdown (S1,
  S4).
- error handling: a missing `hooks/`, `skills/` or `agents/` folder is
  skipped, and the unit test checks that. If unlinking fails, the
  installer stops, because it runs under `set -euo pipefail`. That is
  right for a step that changes the config dir.
- tests: the unit test checks behavior, not wording. It checks that links
  exist and resolve, that targets are unchanged, that file bytes match,
  the exact removal lines, and that a second run changes nothing. The
  scenarios at risk (R2, R3, R5) are T3's tests. R1 and R4 are small, and
  their checks are T1's done-when. R4 passes at the head. The R1 runs
  were set by ruling for T3's verify.
- test suggestions:
  - T1.TS1: covered. Calling with `"$T/buslink"`, `old` matches on the
    bus path and the other three removals match on its real path. The
    `rel` case covers a relative target. Links made through an alias
    other than the two roots are not matched. The ruling accepts that as
    a miss that never removes a wrong link.
  - T1.TS2: covered by `prefix-named sibling of the bus not matched` and
    `sibling link kept`.

## Findings
none
