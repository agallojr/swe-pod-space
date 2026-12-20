# Project-level tests of project-role-placement

| Path | What it is |
|---|---|
| `run_test.py` | Runner: exports agent-mesh and swe-pod at given revs and runs each test's `python check` block; for the agent test, its `python setup` block first. |
| `harness/mesh.py` | Fixture mesh: a local bare origin, one clone per node, a scratch HOME and config dir holding only the git gate's allowlist, and helpers that run the agent-mesh scripts of the export. No network. |
| `harness/checks.py` | Check lines, exit codes, and text reading (paragraphs, the poller prompt's step 4 sub-steps). |
| `test_R<n>_S<m>_*.md` | The blind tests of the test map rows T2 writes. R1.S1 is agent class; every other one is script class. |
| `build-swe-pod/` | Replacements for `tests/build-swe-pod/`: `test_T9_TS1_*`, `test_T9_TS2_*`, `test_T12_TS1_*`, `test_T13_TS1_*`, and `fixtures/demo-bus/agents/*.yaml`. Each carries its replacement note. |

Builder suggestions: T1.TS1 is tested in `test_R3_S1_class_shared_by_two_nodes`
(check 4, both nodes claim at the same moment), T1.TS2 in
`test_R8_S1_unclaimed_past_bound` (checks 5 and 7, both orders of the race),
and T1.TS3 in `test_R1_S2_placement_names_machine` (check 2).

## Running

Every machine path is an argument.

```
python3 run_test.py <test.md>... --agent-mesh <clone> --am-rev <rev> \
  --swe-pod <clone> --sp-rev <rev> [--scratch <dir outside every repo>]
```

The agent test, `test_R1_S1_dispatch_by_placement.md`, runs in three steps:

```
python3 run_test.py test_R1_S1_dispatch_by_placement.md --phase setup ...
# run a fresh subagent with <run dir>/prompt.txt as its whole prompt;
# save its final reply as <run dir>/final.txt
python3 run_test.py test_R1_S1_dispatch_by_placement.md --phase check \
  --run <run dir> ...
```

The replacements run with `tests/build-swe-pod/runner.sh`, inspect mode, no
config needed. Until integrate moves them, lay them over a copy of
`tests/build-swe-pod/` in the system temp dir and run that copy's runner:

```
cp -R tests/build-swe-pod <tmp>/bsp
cp -R changes/project-role-placement/tests/build-swe-pod/. <tmp>/bsp/
bash <tmp>/bsp/runner.sh run <tmp>/bsp/test_T9_TS1_*.md ... \
  --python <py> --scratch <dir> \
  --repo agent-mesh=<clone>@<rev> --repo swe-pod=<clone>@<rev>
```

Exit 0 when every test passes, 1 on a fail, 2 on a harness error.
