# T1 fix round 1 report

- change: make-mm-a-skeptic-lens
- task: T1
- round: fix 1
- actor: agallojr/build

## Status
DONE

## What I did
Fix round 1 takes one failure: verify's `T1.TS1 fail` (evidence
`changes/make-mm-a-skeptic-lens/evidence/20261216T2246Z.md`, case B of
`changes/make-mm-a-skeptic-lens/tests/test_T1_TS1_symlinked_bus_path.md`).
The fix follows the lead's ruling of 2026-12-16T22:54Z.

1. Added case B to `tests/unit/test_install_prune_links.sh` first. Two dead
   links are made through the bus's link (`$T/buslink/...`): a skill link and
   an agent link. `prune-links` is then given the bus's real path, `$T/bus`.
   The block asserts that both links are removed, with exactly two
   `==> removed dead link` lines. It also adds a dead link made through a link
   that leads outside the bus (`$T/outlink -> $T/outside-real`) and asserts
   that it is kept. It rechecks the live link, the dead outside link and the
   regular file. Ran it at aaaa95c: 3 checks failed, which were the two
   removals and the report lines.
2. `install/node-config.py` `prune_links`: an entry now also matches when
   `os.path.realpath` of its absolute target lies under `realpath(<bus>)/`.
   `realpath` resolves the folders that exist and keeps the missing tail.
   Every other condition is unchanged: an entry directly in `hooks/`,
   `skills/` or `agents/`, a symlink, and `os.path.exists` false. The plain
   prefix test on the bus path and its real path also stays as it was, so the
   reverse direction (links made through the real path, rerun through the
   alias) still matches. The docstring now names the new branch. It contains
   none of R4's search words.
3. Reran the unit test (green, 29 checks), `bash -n` on the changed shell file
   and on `install/install.sh`, and a Python 3.6 grammar parse of
   `node-config.py`. As the lead's dispatch says, I did not run the full unit
   suite. Verify runs it.
4. Committed one commit with the `Change:` and `Task: T1` trailers. The
   merge-base check exited 0, so I pushed with no rebase.

## Files
Fix commit range: agent-mesh aaaa95c..eaf0fa3. Branch head pushed:
`eaf0fa38b254017b33254507e09edea490a01e6e` on `change/make-mm-a-skeptic-lens`
(`git ls-remote` confirms it).

- agent-mesh/install/node-config.py: changed, `prune_links` matches on the
  resolved target too, docstring
- agent-mesh/tests/unit/test_install_prune_links.sh: changed, case B block

## Test output
The test's temp dir and config dir are shown as `<tmp>` and `<cfg>`.

### test_install_prune_links.sh (unit, R5, T1.TS1 case B)
- command: `bash tests/unit/test_install_prune_links.sh`
- red (the new test with the aaaa95c `node-config.py`), exit 1:
  ```
  ok: prune-links exits 0
  ok: four dead bus links reported
  ok: retired-a removed
  ok: retired-b removed
  ok: lens-retired.md removed
  ok: old removed
  ok: live skill link kept
  ok: live agent link kept
  ok: dead link outside the bus kept
  ok: outside link target unchanged
  ok: regular file kept, same bytes
  ok: regular file still not a link
  ok: second run exits 0
  ok: second run prints nothing
  ok: alias links, real bus path: exits 0
    expected [==> removed dead link <cfg>/agents/lens-via.md
  ==> removed dead link <cfg>/skills/via-a] got []
  FAIL: alias links, real bus path: two reported
  FAIL: alias skill link removed
  FAIL: alias agent link removed
  ok: dead link through an outside link kept
  ok: live skill link still kept
  ok: dead link outside the bus still kept
  ok: regular file still kept
  ok: relative dead bus link removed
  ok: dead bus hook link removed
  ok: prefix-named sibling of the bus not matched
  ok: sibling link kept
  ok: missing hooks folder is no error
  ok: nested dead link not looked at
  ok: nested link kept
  3 check(s) failed
  ```
- green at eaf0fa3, exit 0:
  ```
  ok: prune-links exits 0
  ok: four dead bus links reported
  ok: retired-a removed
  ok: retired-b removed
  ok: lens-retired.md removed
  ok: old removed
  ok: live skill link kept
  ok: live agent link kept
  ok: dead link outside the bus kept
  ok: outside link target unchanged
  ok: regular file kept, same bytes
  ok: regular file still not a link
  ok: second run exits 0
  ok: second run prints nothing
  ok: alias links, real bus path: exits 0
  ok: alias links, real bus path: two reported
  ok: alias skill link removed
  ok: alias agent link removed
  ok: dead link through an outside link kept
  ok: live skill link still kept
  ok: dead link outside the bus still kept
  ok: regular file still kept
  ok: relative dead bus link removed
  ok: dead bus hook link removed
  ok: prefix-named sibling of the bus not matched
  ok: sibling link kept
  ok: missing hooks folder is no error
  ok: nested dead link not looked at
  ok: nested link kept
  ```

### Q1: bash -n
- command: `bash -n tests/unit/test_install_prune_links.sh`;
  `bash -n install/install.sh`
- green at eaf0fa3: both exit 0. `install/install.sh` is unchanged in this
  round. `git diff --name-only aaaa95c -- '*.sh'` lists only the test.

### Python 3.6 grammar
- command: `/usr/bin/python3 -c "import ast; ast.parse(open('install/node-config.py').read(), feature_version=(3,6))"`
- green: parses. Not run under a 3.6 interpreter, since there is none here.
  Under 3.6, `os.path.realpath` takes no `strict` argument and never needs the
  path to exist, so the new call behaves the same there.

### R4 words in the changed files
- command: `grep -n -w -E 'mm|mm-on|mm-off|mm-qa-gate|mini-me' install/node-config.py tests/unit/test_install_prune_links.sh`
- green: no output, exit 1.

### Full unit suite
Not run in this round, as the dispatch says: verify runs it.

## Concerns
- My earlier report's second concern no longer holds. Under the new rule, the
  brief's step-1 call with `"$T/bus"` also removes the `old` link (made through
  `$T/buslink`). The first block of the test still passes `"$T/buslink"`, which
  covers the reverse direction (links made through the real path, prune given
  the alias). The new block covers case B.
- One case is left as it was: a link whose text runs through the bus path, but
  through a symlinked folder inside the bus that leads outside it. It still
  matches on the plain prefix test, as it did at aaaa95c. The ruling keeps that
  test, and the installer makes no such links.

## Test suggestions
none
