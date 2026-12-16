# Project-level tests of make-mm-a-skeptic-lens

| Path | What it is |
|---|---|
| `run_test.py` | Runner: exports agent-mesh at a sha and runs each test's `python check` block. |
| `harness/node.py` | Fixture node for the R5 tests: local bare repos, temp `HOME` and config dir, no network. |
| `harness/text.py` | Text reading (units, clauses, negation) for the static lens checks. |
| `fixtures/r1s1-note/` | The note the R1.S1 lens run reviews, with the data file it cites. |
| `test_R2_*`, `test_R3_*` | Static checks of the lens and contract (ruling 2026-12-16T22:23Z), plus the R1.S1 review's citation form. |
| `test_R5_*`, `test_T1_TS1_*` | Installer reruns on a fixture node. |
| `check_R1_done_when.md` | Not kept: the T1 done-when checks verify reruns (ruling 2026-12-16T22:30Z). |

## Running

Every machine path is an argument.

```
python3 run_test.py <test.md>... --agent-mesh <agent-mesh clone> --rev <sha> \
  [--swe-pod <swe-pod clone>] [--scratch <dir outside every repo>] \
  [--review <review the R1.S1 run wrote>]
```

- R5 and T1.TS1 tests need `--swe-pod`. They clone from the given clones with
  `--no-local` and write nothing to them.
- The R2 tests and `check_R1_done_when.md` need `--review`. To make it, run
  `lenses/skeptic/agent.md` at the sha under test as a subagent: its text
  with the front matter dropped, then the target
  `<copy of fixtures/r1s1-note>/notes/result.md`, the review path
  `<out>/skeptic.md`, and `REPO_PATH` as a folder whose `product` is an
  export of agent-mesh at that sha. Copy the fixture out of the space first,
  so the lens cannot read these tests.
- Exit 0 when every test passes, 1 on a fail, 2 on a harness error.
