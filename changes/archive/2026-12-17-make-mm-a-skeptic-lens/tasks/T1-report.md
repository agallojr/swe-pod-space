# T1 report

- change: make-mm-a-skeptic-lens
- task: T1
- actor: agallojr/build

## Status
DONE_WITH_CONCERNS

## What I did
1. Wrote `tests/unit/test_install_prune_links.sh` first. It builds the brief's
   fixture and also checks a relative link, a `hooks/` link, a sibling folder
   whose name only starts with the bus name, a nested link one level down, and
   a missing `hooks/` folder. It went red at base: 10 checks failed, and
   `prune-links` exited 2 as an unknown subcommand.
2. Added `prune-links <config dir> <bus path>` to `install/node-config.py`,
   with a docstring entry. It looks only at entries directly in `hooks/`,
   `skills/` and `agents/`. It unlinks an entry when three things hold: the
   entry is a symlink; its target, made absolute against the link's folder
   (with `normpath`), starts with `<bus>/` or `realpath(<bus>)/`; and
   `os.path.exists` on the link is false. The test went green. The file
   parses with `ast.parse(..., feature_version=(3, 6))`.
3. `install/install.sh` `setup_node` calls
   `"$PY" "$HELPER" prune-links "$CONFIG" "$B"` after the three link loops.
   I added one sentence to the Claude Code config bullet in `INSTALL.md`.
4. Created `lenses/skeptic/agent.md` with front matter `name: lens-skeptic`,
   `model: inherit` and the brief's tools. Under Load first it reads only the
   contract. It grades two axes, grounding and merits, and gives `holds` only
   when both pass. A conclusion that does not follow from its sourced numbers
   gets a `major` or `fatal` objection that quotes it, and a verdict other
   than `holds`. It cites only what it read this session (a file by repo path,
   a page by full URL), never a dossier id, and puts every other claim under
   `## Unverified / out of lane`. It does not grade against operator
   guidance, and it concedes what holds. Its final message is the verdict line
   and the top objection. There is no `dossier.md`.
5. `lenses/README.md`: the dossier is marked optional in the intro and the
   layout. Contract rule 1 adds the no-dossier rule. Rule 6 now applies only to
   a lens that has a dossier. The `Evidence` line is reworded as the brief
   says. "Adding a lens" says the dossier is optional. The
   `skills/lens/SKILL.md` description now names `skeptic` beside
   `qc-skeptic`; its steps are unchanged.
6. Deleted `skills/mm/`, `skills/mm-on/`, `skills/mm-off/` and
   `hooks/mm-qa-gate.py`. Dropped the flag comparison from
   `skills/mesh-load/SKILL.md` §6 and from `spec/memory-spaces.md` ("Load
   projX" step 3), keeping the rest of each sentence.
7. Committed one commit with the `Change:` and `Task: T1` trailers. The
   merge-base check exited 0, so I pushed with no rebase.

## Files
Commit range: agent-mesh 13d5d5e..aaaa95c. Branch head pushed:
`aaaa95cd97debda80160fea638c25853c989cf2c` on `change/make-mm-a-skeptic-lens`.

- agent-mesh/lenses/skeptic/agent.md: created, the general skeptic lens
- agent-mesh/lenses/README.md: changed, dossier optional, rules 1 and 6,
  Evidence line, Adding a lens
- agent-mesh/skills/lens/SKILL.md: changed, description names `skeptic`
- agent-mesh/skills/mm/SKILL.md: deleted
- agent-mesh/skills/mm-on/SKILL.md: deleted
- agent-mesh/skills/mm-off/SKILL.md: deleted
- agent-mesh/hooks/mm-qa-gate.py: deleted
- agent-mesh/install/node-config.py: changed, `prune-links` subcommand and
  docstring
- agent-mesh/install/install.sh: changed, `prune-links` call in `setup_node`
- agent-mesh/tests/unit/test_install_prune_links.sh: created, unit test of
  `prune-links`
- agent-mesh/INSTALL.md: changed, one sentence on the prune
- agent-mesh/skills/mesh-load/SKILL.md: changed, §6 reworded
- agent-mesh/spec/memory-spaces.md: changed, "Load projX" step 3 reworded

## Test output
Temporary paths are shown as `<tmp>` and `<cfg>` (the test's config dir).

### test_install_prune_links.sh (unit, R5)
- command: `bash tests/unit/test_install_prune_links.sh`
- red (the test copied into a `git archive 13d5d5e` tree):
  ```
  FAIL: prune-links exits 0          (got 2: usage printed)
  FAIL: four dead bus links reported (got nothing)
  FAIL: retired-a removed
  FAIL: retired-b removed
  FAIL: lens-retired.md removed
  FAIL: old removed
  ok: live skill link kept
  ok: live agent link kept
  ok: dead link outside the bus kept
  ok: outside link target unchanged
  ok: regular file kept, same bytes
  ok: regular file still not a link
  FAIL: second run exits 0
  ok: second run prints nothing
  FAIL: relative dead bus link removed
  FAIL: dead bus hook link removed
  ok: prefix-named sibling of the bus not matched
  ok: sibling link kept
  FAIL: missing hooks folder is no error
  ok: nested dead link not looked at
  ok: nested link kept
  10 check(s) failed          exit 1
  ```
- green at aaaa95c: all 21 checks `ok:`, exit 0.

### Q1: bash -n
- command: `bash -n install/install.sh`; `bash -n tests/unit/test_install_prune_links.sh`
- green: both exit 0. `git diff --name-only 13d5d5e HEAD -- '*.sh'` lists only
  those two files.

### Q2: full unit suite
- command: `bash tests/unit/run.sh`
- run 1, before the commit (working tree identical to aaaa95c): `unit 11/12
  pass`, exit 1, 214 s wall. `FAIL test_mesh_scan_workers.sh`. I discarded its
  stderr, so its failing check is not recorded. That file and the files it
  uses (`skills/mesh-on/mesh-scan-loop.sh`, `tests/unit/lib.sh`) are not
  changed by T1. Run alone right after, it passed: exit 0, 33 s wall.
- run 2, the one counted, with the same tree:
  ```
  PASS test_email_monitor_staging.py
  PASS test_install_prune_links.sh
  PASS test_mesh_commit.sh
  PASS test_mesh_model.sh
  PASS test_mesh_post_scope.sh
  PASS test_mesh_register.sh
  PASS test_mesh_scan_cadence.sh
  PASS test_mesh_scan_heartbeat.sh
  PASS test_mesh_scan_workers.sh
  PASS test_mesh_stale.sh
  PASS test_mesh_wait.sh
  PASS test_mesh_workers.sh
  unit 12/12 pass
  ```
  exit 0, 217 s wall (cap 600 s).

### R4.S1
- command: `git grep -n -I -w -E 'mm|mm-on|mm-off|mm-qa-gate|mini-me' HEAD`
- red at 13d5d5e: hits in `hooks/mm-qa-gate.py`, `skills/mm*/SKILL.md`,
  `skills/mesh-load/SKILL.md:162`, `spec/memory-spaces.md:309`, and the two
  date patterns.
- green at aaaa95c, only the date patterns:
  ```
  HEAD:skills/space-librarian/SKILL.md:240:...`changes/archive/<yyyy-mm-dd>-<id>/`, and
  HEAD:skills/space-librarian/SKILL.md:250:...`changes/archive/<yyyy-mm-dd>-<id>`. Each `<from>`
  ```
- command: `git ls-tree -r --name-only HEAD | grep -w -E 'mm|mm-on|mm-off|mm-qa-gate|mini-me'`
- red at 13d5d5e: four paths (`hooks/mm-qa-gate.py`, `skills/mm/SKILL.md`,
  `skills/mm-on/SKILL.md`, `skills/mm-off/SKILL.md`). Green at aaaa95c: no
  output, grep exit 1.

### R1.S1, R1.S2, R1.S3: not run, harness error
The ledger holds the operator's ask for these runs
(`2026-12-16T22:23Z ask: agallojr before T1`), so I set up a fixture node:
- a throwaway bus folder under the system temp dir, with no remote;
- `product/` from `git archive aaaa95c`;
- a fixture HOME whose `.agent-identity.env` sets `REPO_PATH` to that bus;
- a config dir with the product's skills and `lens-*` agents linked by the
  installer's rule (`lens-qc-skeptic.md` and `lens-skeptic.md` resolved).

No session could sign in, so no lens ran:
- With `HOME` and `CLAUDE_CONFIG_DIR` both pointing into the fixture,
  `claude -p "Reply with exactly: ok"` gave
  `API Error: Not signed in to the Cloud gateway — run /login.`, exit 1.
- With `HOME` pointing into the fixture and no config-dir variable set, the
  same probe gave the same error (on its second launch; the first only created
  its config file).
- Auto mode then blocked my attempt to read the names of the sign-in stores,
  as unauthorized access. I stopped there and used no other route.

The brief classes this as a harness error for the lead to rule on
(`PROCESS.md §7`), not a fail. Spent: under 5 s of wall time and no model
calls, against 1740 s and 10.00 USD estimated. The fixture was deleted.

### Review gate
The whole-change review is the lead's to dispatch, so it has not run.

## Concerns
- R1.S1 to R1.S3 were not run (see Test output). They need a ruling on how
  the fixture session signs in. Two options: the operator runs `/login` once
  in a fixture config dir, or a session with the live sign-in reaches the
  fixture's `REPO_PATH` without editing the live config dir or identity. T3's
  verify reruns of R1 will hit the same wall.
- The brief's step 1 cannot be built as written. Called with `"$T/bus"`, the
  `old` link's target `$T/buslink/product/skills/old` starts with neither
  `$T/bus/` nor `realpath($T/bus)/`. So the algorithm in step 2 keeps that link
  dead, while step 1 asserts it is removed. I kept the algorithm exactly as
  step 2 states it, and the test passes `"$T/buslink"` as the bus path. Then
  `old` matches on the bus path and the other three match on its real path,
  which covers both branches. The consequence: a dead link made through a bus
  alias other than the `--path` the installer is given, or its real path,
  stays. That is a conservative miss, never a wrong removal.
- `test_mesh_scan_workers.sh` failed once in a full run, after which it passed
  alone and in the counted run (Q2 above). It asserts wall-clock slack of a
  few seconds, so it likely flakes under load. It is not T1's file.
- Not tested: Python 3.6 itself (no 3.6 interpreter here). The file parses
  under the 3.6 grammar and runs under `/usr/bin/python3` 3.9.6. Also not
  tested: a whole `install.sh` rerun, which is T3's R5 tests.
- After merge, the spec's operator steps still stand. Until the shared
  settings entry for the retired per-turn hook is removed, that hook command
  points at a file the bus no longer has.

## Test suggestions
### T1.TS1 Bus reached through a symlinked path
- for the tester: R5.S1 is at risk when the installer's `--path` names the
  bus through a symlink (or the links were made through one path and the
  rerun is given the other). Input: an upgrading node whose bus folder is
  reached through a symlink, installed and re-run through that link. Expected
  failure: the retired skill links stay dead after the rerun.
- for the reviewer: agent-mesh/install/node-config.py:241-262. The match is a
  plain string-prefix test on the normalized link target against the bus path
  and its real path. Intermediate symlinks inside the target are not resolved.
  The unit test covers the bus-path, real-path and relative-target branches.

### T1.TS2 Dead link into a folder named like the bus
- for the tester: R5.S2 is at risk when a dead link in the config dir points
  into a folder beside the bus whose name begins with the bus folder's name
  (the bus with a suffix). Input: such a link, then an installer rerun.
  Expected failure: that link is removed even though it points outside the
  bus.
- for the reviewer: agent-mesh/install/node-config.py:245-249. Each root gets
  a trailing separator before the prefix test. The unit test
  `prefix-named sibling of the bus not matched` covers it.
