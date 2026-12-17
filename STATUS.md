# Status: proj:swe-pod

Generated from the records; never edited by hand. As of 2026-12-17T01:25Z.

- pins: swe-pod 82a59fe, agent-mesh 2a7fd5e
- open changes: 1 (building: 1)

## project-role-placement   state: building   owner: agallojr

- gates: spec agallojr 2026-12-16T21:55Z, go agallojr 2026-12-16T22:12Z
- branches: change/project-role-placement: agent-mesh 4f432e1, swe-pod 25cec72
- tasks: waiting 1, ready 0, dispatched 1, done 2, blocked 0

| task | role | runs | state | latest |
|---|---|---|---|---|
| T1 | build | local | done | 2026-12-16T23:25Z fix round 2/2: 1 addressed, 0 open |
| T2 | test | local | dispatched | 2026-12-17T01:25Z dispatch -> test (local, macos-laptop) |
| T3 | review | local | done | 2026-12-16T23:30Z review r3: spec ok; none |
| T4 | lead | local | waiting | - |

- latest evidence: ev-20261217T0103Z, macos-laptop, not green, stale: scenarios 18/19 pass, regression 31/36 pass, 68 not-selected, 2 superseded, unit agent-mesh pass, unit swe-pod none-present, quality 2/2 pass, x-suggestions 3/3 pass
- open findings: Critical 0, Important 0, Minor 0
- next: none ready; dispatched: T2
