---
id: note-20261221T1804Z-b943
title: Future work for the SWE Pod and agent-mesh after the MVP fixes of 2026-12-21, from the post-simplification review
category: notes
provenance: agent
contexts: []
tags: [swe-pod, agent-mesh, future-work, backlog, tabs, mesh, tests, standards]
related: [note-20261221T0340Z-68ce, note-20261220T0419Z-e5f9]
discovered_by: agallojr/operator
discovered_on: 2026-12-21
retention: until-superseded
---

# Future work after the MVP fixes

The ad hoc review of 2026-12-21 (swe-pod `8e714c3`, agent-mesh `4294da7`;
the scratch spike `swe-pod-review-20261221`) named ten findings. To get
the pod to a usable MVP, the operator asked on 2026-12-21 to fix the tab
handling, the extra git fetches in the mesh scanner and the docs, and to
list the rest here. Tabs run only on the operator's laptop, the one node
with CodeAgentSwarm; every other node runs members as subagents or mesh
tasks.

## Fixed in the working trees on 2026-12-21

- F1 lines file format: a member's lines are full Progress lines,
  `- <UTC> <event>` (`docs/plan.md` Progress, `PROCESS.md §9` Lines, each
  member's Returns); the lead's Monitor accepts a line with or without the
  stamp, and the lead stamps one that lacks it.
- F2 planner and spec author tabs: no worktree or lines file; the lead
  waits on the plan's path for a planner tab (`agents/swe-lead.md` Waits,
  Tabs step 3; `PROCESS.md §9`).
- F4 scanner fetches: code submodules are followed only when the bus pull
  brought commits or `MESH_FOLLOW_SEC` (default the heartbeat interval) has
  passed; every scanner git network call gives up on a stalled https
  remote (`GIT_HTTP_LOW_SPEED_LIMIT` 1000 B/s for 20 s).
- F6 to F10 doc items: `verify:` precedence, the poller's pointer to the
  dispatch line and `pod.yaml`, a spike's abandon line, the withdraw and
  `blocked` outcomes in `MESH.md`, a mesh task id in every role's Never,
  the plan's `honors:` field for planning instructions, "test agent" for
  "tester", the stop sentinel order in `mesh-on`, three contradictions in
  `PROTOCOL.md`, and the stale lines in the bus's `ROLES.md` and the lens
  README.

## Open

Most important first.

1. **Tab mode has never run.** Monitor re-invocation on a lines file or
   the plan's path, and CodeAgentSwarm `spawn_session` delivery, are
   unobserved. The first pod on the laptop in tab mode is the test: a
   light change with one build and one review, then a full change with a
   fresh planner tab.
2. **Unit test for `mesh-follow-main.sh` and the scanner's follow gate**
   (review F3). A test bus with two code submodules in each state: fresh
   init, detached and clean, detached and dirty, diverged `main`, no local
   `main`. Assert each ends on `main` at origin's tip or is left alone,
   and that the scanner follows on a bus move, skips inside
   `MESH_FOLLOW_SEC`, and follows again once it has passed. The gate added
   on 2026-12-21 rests only on the four existing scanner test files.
3. **Unit suite on a node whose system python3 is 3.6** (review F5).
   `tests/unit/lib.sh` should read `MESH_PYTHON` from the real identity
   file before it redirects `HOME`; the `SYSPY` checks should skip below
   3.7; `run.sh` should print the interpreter it used.
4. **Space updates each cycle.** The scanner still runs one
   `submodule update --remote --merge` per cloned space every cycle (11 on
   the operator's bus). Consider the same gate as the code submodules,
   once it is clear what reads a space between loads.
5. **ssh remotes are not bounded.** The low-speed limit covers https only;
   an ssh remote would need `GIT_SSH_COMMAND` with `ServerAliveInterval`.
6. **Role names at post and setup.** `mesh-post.sh` accepts any
   `role:<x>` and files it under `tasks/roles/<x>/`, where no node scans;
   the identity template ships `AGENT_ROLES=worker`, a name the scanner
   drops.
7. **`check-ready.sh after`** never checks that `product` and `swe-pod`
   are on `main`.
8. **Librarian checks.** `check.sh` does not resolve a `<change>/T<n>a`
   shard citation; the retired `evidence/` id rule stays in `check.sh` and
   the `space-librarian` skill while older changes may still be re-filed.
9. **`swe.review` for a process review.** For an ask like the
   2026-12-21 review it would need: a point to walk the flows a change
   touches and name each contradiction, dangling reference or unspecified
   format; a form that takes a decision record for a spec and a commit
   range for a task; and leave to run the checks a repo ships. A change to
   `docs/review.md` and the role, on the operator's word.
10. **The pods folder default.** Every swe-pod file gives a pods folder in
    the operator's home; the review-3 decision put the operator's default
    in the operator's guidance, which sets none, and the `swe-pod` skill
    expects it there. The operator picks one.
11. **swe-pod scripts.** `access.sh`, `install.sh` and `new-space.sh` were
    checked only with `sh -n` and against their docs.
12. **Stale space docs.** Both spaces' `STATUS.md` still carry `pins:`;
    this space's README still names ledgers and evidence, and
    proj:agent-mesh's README the old change layout.
13. **The `linux-server` node.** Rerun the product's `install/install.sh`
    to link the `user-*` agents and prune three dead links; run `/mesh-on`
    to re-register it (its record lists a retired role and an old model);
    export `MESH_PYTHON` there.
