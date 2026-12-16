# Status: proj:swe-pod

Generated from the records; never edited by hand. As of 2026-12-16T23:04Z.

- pins: swe-pod 82a59fe, agent-mesh 13d5d5e
- open changes: 2 (building: 2)

## make-mm-a-skeptic-lens   state: building   owner: agallojr

- gates: spec agallojr 2026-12-16T21:56Z, go agallojr 2026-12-16T22:12Z
- branches: change/make-mm-a-skeptic-lens: agent-mesh eaf0fa3
- tasks: waiting 1, ready 0, dispatched 1, done 2, blocked 0

| task | role | runs | state | latest |
|---|---|---|---|---|
| T1 | build | local | done | 2026-12-16T22:57Z fix round 1/2: 1 addressed, 0 open |
| T2 | review | local | done | 2026-12-16T22:34Z review: spec ok; none |
| T3 | test | local | dispatched | 2026-12-16T22:57Z dispatch -> test (local, macos-laptop) |
| T4 | lead | local | waiting | - |

- latest evidence: ev-20261216T2246Z, macos-laptop, not green, stale: scenarios 8/10 pass, regression 1/2 pass, 99 not-selected, unit agent-mesh fail, quality 1/2 pass, x-suggestions 0/1 pass
- open findings: Critical 0, Important 0, Minor 0
- next: none ready; dispatched: T3

## project-role-placement   state: building   owner: agallojr

- gates: spec agallojr 2026-12-16T21:55Z, go agallojr 2026-12-16T22:12Z
- branches: change/project-role-placement: agent-mesh 8c6dd11, swe-pod f0b1a43
- tasks: waiting 2, ready 0, dispatched 2, done 0, blocked 0

| task | role | runs | state | latest |
|---|---|---|---|---|
| T1 | build | local | dispatched | 2026-12-16T23:04Z dispatch -> build (local, macos-laptop) |
| T2 | test | local | waiting | - |
| T3 | review | local | dispatched | 2026-12-16T23:04Z review: spec issues; 3 Important |
| T4 | lead | local | waiting | - |

- latest evidence: none
- open findings: Critical 0, Important 3, Minor 0
- next: none ready; dispatched: T1, T3
