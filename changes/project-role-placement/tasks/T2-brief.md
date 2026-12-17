# T2 brief

- change: project-role-placement
- task: T2
- role: test

## Task
### T2 One test task
- role: test
- after: [T1, T3]
- runs: local
- needs: macos-laptop
- serves: [R1, R3, R4, R5, R7, R8]
- done when: the blind tests of the test map rows written by T2, in
  `changes/project-role-placement/tests/`, and these replacements, in
  `changes/project-role-placement/tests/build-swe-pod/`:
  - `test_T9_TS1_pod_roles_per_task_output.md` and
    `test_T9_TS2_agent_roles_registration.md`: the seven roles named as
    roles a task names, never in `AGENT_ROLES`, and the template's default
    with no `swe.` role;
  - `test_T12_TS1_unmounted_project_blocked.md` and
    `test_T13_TS1_result_files_by_rule.md`: their probe tasks posted to
    `class:linux-server` with `pod_role: swe.test`, the node found by
    `context: linux-server`;
  - `fixtures/demo-bus/agents/demo-linux-01.yaml` and `demo-mac-01.yaml`
    with no `swe.` entry in `roles:`. The demo nodes have no `last_poll`,
    so a test that needs a live node writes one in its own setup copy;

  each with the replacement note the earlier replacement of T9.TS1 used,
  and each run at the base commit set with its result in the ledger; the
  lead asks before each agent-class run (R1.S1, T12.TS1, T13.TS1), since a
  small plan has no expensive-runs table. Then an evidence record with
  selection: targeted and touched:, with a result for every scenario (T1's
  done-when checks rerun), the agent-mesh unit suite (heavy by the 60 s
  fence: expected 300 s, cap 600 s, run once the operator approves the
  command), swe-pod `none-present`, Q1 from T3's review, Q2 rerun,
  build-swe-pod R7.S1 and R7.S2 `superseded by project-role-placement/R1.S1`,
  and every other regression test's result, `not-selected` where the
  selection does not pick it

## Spec
changes/project-role-placement/spec.md

## Interface contract
Exact names; the tests drive them. Every script is bash 3.2 and POSIX
userland, read-only unless it says it writes, and exits 2 on a usage error.

### 2.1 The placement, in the space's `pod.yaml` (R1)
```yaml
placement: {spec: local, plan: local, lead: local, build: linux-server, test: linux-server, review: local, doc: local}
claim_bound_s: 2700    # s a mesh task may stay unclaimed before the lead reports it
```
- Keys are the seven pod roles. A value is `local` or an environment class
  matching `^[a-z0-9][a-z0-9-]*$`, from the vocabulary of `AGENT_CONTEXT`
  (PROTOCOL §4.1). It is never a hostname or agent id: the librarian's
  profile check refuses one, naming it, as for any record (R1.S2).
- A role with no entry runs local. The lead says once per session, exactly:
  `The placement has no <role> entry, so <role> tasks run local.` (R1.S3).
  A `pod.yaml` with no `placement:` key runs every role local, with no
  message.
- `claim_bound_s` is a whole number of s, at least 1; absent or any other
  value, 2700 s (R8).

### 2.2 The plan follows the placement (R2)
Each task takes `runs` and `needs` from its role's entry: `local` gives
`runs: local` and `needs: any`; a class gives `runs: mesh` and
`needs: <class>`. A planning instruction that governs the task wins, as
§11 already rules. `PROCESS.md` §4, `agents/swe-plan.md` step 2.5 and the
plan template's task comment state this once each, the same way, and the
sentences "Build tasks run `local` for now" and "Build shards run `local`,
like every build task, for now" go.

### 2.3 The class address (R3)
- `to: class:<class>`, path `tasks/classes/<class>/<timestamp>-<seq>-<slug>.md`.
  A node's class is the `context:` of its `agents/<id>.yaml`. Claimed by
  accept-as-claim (PROTOCOL §6), by one node of that class.
- `mesh-scan-loop.sh` reads `MESH_CLASS` (the poller sets it to
  `AGENT_CONTEXT`) and scans `tasks/classes/$MESH_CLASS/*.md` with the
  test it uses for role queues; unset or empty, it scans no class queue.
- `mesh-post.sh --to class:<class>` writes there; a class not matching the
  pattern exits 1 with `mesh-post: invalid class target: <value>` and writes
  nothing. The id pre-scan covers the class folder.
- `skills/space-librarian/check.sh` leaves `classes` out of the inbox names
  it reads from `tasks/`, beside `roles`, so a record holding the word
  `classes` still passes.
- `tasks/classes/` messages are task messages for retention (PROTOCOL §9)
  and for `mesh-check`'s new-task summary. No layout version bump: the
  folder is made on first post.

### 2.4 The task names its pod role (R4, R5)
- Front matter `pod_role: swe.<role>`, one of `swe.spec`, `swe.plan`,
  `swe.lead`, `swe.build`, `swe.test`, `swe.review`, `swe.doc`.
  `mesh-post.sh --pod-role <value>` writes it as the line after `project:`
  and before `git_grant:`. It needs `--project` and `--type task.request`;
  otherwise, or for a value not in the seven, it exits 1 with
  `mesh-post: invalid --pod-role value: <value>` and writes nothing.
- New `skills/mesh-on/mesh-pod-task.sh <REPO> <task file>` prints one line,
  checks in this order:

  | Case | Line | Exit |
  |---|---|---|
  | no `pod_role:`, a `git_grant:` | `BLOCKED GIT GRANT <name> <branch>: no pod_role` | 4 |
  | no `pod_role:` | `NOT POD` | 0 |
  | value not in the seven | `FAILED POD ROLE <value>: not a pod role` | 3 |
  | no `project:` | `BLOCKED POD ROLE <value>: a pod task needs a project` | 4 |
  | `<REPO>/swe-pod/agents/swe-<r>.md` missing | `BLOCKED POD ROLE <value>: swe-pod/agents/swe-<r>.md not on this node` | 4 |
  | a `git_grant:`, value not `swe.build` or `swe.doc` | `BLOCKED GIT GRANT <name> <branch>: pod_role <value> is not swe.build or swe.doc` | 4 |
  | otherwise | `POD <value> <project> swe-pod/agents/swe-<r>.md` | 0 |

  `<r>` is the value less `swe.`.
- `poller-prompt.md`: a new step 4b0, right after the claim is on origin
  and before 4b, runs it. `FAILED <text>` ends the task `failed` and
  `BLOCKED <text>` ends it `blocked`, each with `error` set to `<text>`;
  sync and go to the next task; no space is loaded, no checkout made and
  no executor started. On `POD`, the executor's prompt opens with, exactly:
  `Read «REPO»/swe-pod/agents/swe-<r>.md before anything else. You run this task as the SWE Pod <r> role, for project <project>.`
- Step 4b3 drops its bullet "this node's AGENT_ROLES holds `swe.build` or
  `swe.doc`": 4b0 made that check by the task's role. PROTOCOL §5's git
  grant paragraph says: the task's `pod_role` must be `swe.build` or
  `swe.doc`; the claiming node's own roles play no part.

### 2.5 Node roles (R6)
- New `skills/mesh-on/mesh-roles.sh <ROLES_CSV>`: stdout the list less every
  `swe.*` entry and every empty one, order kept, comma-joined; stderr one
  line per dropped entry, exactly `<role> is a pod role, which nodes no longer hold`;
  exit 0.
- `mesh-register.sh` writes its output as `roles:`. The poller passes it as
  the scanner's `ROLES_CSV` and puts each stderr line in its start report.
  `mesh-scan-loop.sh` filters its `ROLES_CSV` the same way, so no caller
  watches a `swe.*` queue.
- PROTOCOL §2, `templates/agent-identity.env.template` and
  `docs/operator-manual.md` name the same non-project roles: `librarian`,
  `archiver` and `email-monitor`, one node each, and the general worker
  roles, such as `build`, `install` and `slurm.submit`, any number of nodes.
  Each says pod roles come from the task (`pod_role:`), never from a node's
  setup. The template's `AGENT_ROLES` example lists no `swe.` role.

### 2.6 Live nodes and lost tasks (R7, R8)
`skills/mesh-check/mesh-stale.sh` keeps its default output and gains two
modes, which reuse its age rule:
- `mesh-stale.sh <REPO> --live <class> [--now <UTC>]`: one line
  `LIVE <class> <k>`, `<k>` the nodes whose `context:` is `<class>` and
  whose `last_poll` is at most 3 heartbeat intervals old, to the s (the
  nodes the default mode does not name). Exit 0 when `<k>` is at least 1,
  1 when it is 0.
- `mesh-stale.sh <REPO> --lost --project proj:<name> [--bound <s>] [--now <UTC>]`:
  for each `task.request` under `tasks/classes/*/` and `tasks/roles/*/`
  with that `project:`, in task id order, one of:
  - no status and `created:` more than `<bound>` s ago:
    `UNCLAIMED <task id> <to>: posted <age> s ago, bound <bound> s`
  - status `accepted` or `running`, owner not polling:
    `ORPHANED <task id> <to>: <state>, its node not polling`

  and nothing for any other task. `--bound` defaults to 2700. Exit 0.
- New `skills/mesh-post/mesh-withdraw.sh <task id> [--from <id>] [--repo <path>] [--now <UTC>] [--dry-run]`,
  identity and repo resolved as `mesh-post.sh` does:

  | Case | Does | Line | Exit |
  |---|---|---|---|
  | no task file under `tasks/` | nothing | `UNKNOWN <id>` | 2 |
  | task's `from:` is not the withdrawer | nothing | `NOT YOURS <id>` | 1 |
  | no status | writes `status/<id>.json`: its `agent_id`, `state: cancelled`, `accepted` and `updated` now, `progress: withdrawn by its sender`; commits that file alone through `mesh-commit.sh` and pushes | `WITHDRAWN <id>` | 0 |
  | that push lost: another node's status is now there | nothing more | `TAKEN <id>` | 1 |
  | status `accepted`, `running` or `blocked`, owner not polling | posts a `task.cancel` with `--cancels <id>` to the owner's inbox through `mesh-post.sh` | `CANCEL SENT <id>` | 0 |
  | status not terminal, owner polling | nothing | `HELD <id>: its node is polling` | 1 |
  | status terminal | nothing | `ENDED <id> <state>` | 1 |

  PROTOCOL §3.1 and §6 add: the sender of a task no node has claimed may
  withdraw it by being the first to write its status, straight to
  `cancelled`, and is then that status's sole writer.

### 2.7 The lead (R1, R2, R7, R8)
`agents/swe-lead.md` and `PROCESS.md` §11 state, the same way:
- Before each mesh dispatch, `mesh-stale.sh <REPO> --live <class>`. With 0
  it posts nothing and says
  `No live <class> node is registered. Run T<n> local, or wait?`; on "wait"
  it records `T<n> not dispatched: no live <class> node` (R7.S1). With 1 or
  more it posts with no word to the human (R7.S2).
- When the human sets a placement, `--live` for each class in it, and before
  filing `pod.yaml`, `No live <class> node is registered for <role>.` for
  each with 0 (R7.S3).
- Single seat with no mesh: `The placement puts <role> on <class>, and this pod has no mesh. Run T<n> local?`;
  on yes, an ordinary local dispatch (R2.S2).
- A mesh post: `mesh-post.sh --to class:<class> --pod-role swe.<role> --project proj:<name>`,
  with `--git-grant` for a build or doc task; Context and Goal as today.
- Each cycle it reads the mesh: `mesh-stale.sh <REPO> --lost --project proj:<name> --bound <claim_bound_s>`,
  each line told to the human by task and role, with no agent id. On their
  word, `mesh-withdraw.sh <task id>`; only on `WITHDRAWN` or `CANCEL SENT`
  does it resend, local or mesh, as they say. On `TAKEN`, it tells them and
  resends nothing.
- Ledger lines, also in `templates/records/ledger.md`:
  - `T<n> not dispatched: no live <class> node`
  - `T<n> withdrawn: unclaimed after <age> s, bound <bound> s; on <handle>'s word`
  - `T<n> withdrawn: its node stopped while <state>; on <handle>'s word`
  - then the resend's ordinary line,
    `dispatch T<n> -> <role> (<local|mesh>, <class|any>)[, base <repo> <sha7>]`.
    A resent build or doc task counts as the same builder, its fix-round
    count carries on, and its brief's `## Start from` and the line's
    `base` give the branch head `git ls-remote` shows (R8.S2).
- Dispatch lines keep today's form: `(mesh, <class>)`, or `(local, <the
  lead's node's class>)` (R1.S1). No machine is named.

## Global constraints
- P1: Every pod member of this change runs locally, on this `macos-laptop`
  node, each as its own visible session tab in the CodeAgentSwarm app
  ("all pod members here on the laptop. when you spawn a pod agent, i want
  to see a new tab in the CAS gui").

- Operator and lead decisions after the go, which change the contract or this task
  (ledger lines, quoted):

```
2026-12-16T22:12Z Ruling: new and changed mesh scripts are bash 3.2, as every script beside them is, and
                  check.sh stays POSIX sh; S3's portability to BSD and GNU tools binds both; why: the
                  plan's interface contract says bash 3.2 where S3 says POSIX sh; cost if wrong: a
                  rewording at review
2026-12-16T22:55Z Ruling: test_mesh_scan_workers.sh's timing check fails at base too (once in three runs alone),
                  so it is no bar here when it passes alone on a rerun; verify runs the unit suite once,
                  alone, expected 300 s, cap 600 s, and reruns only that file on its fail; why: not this
                  change's file; cost if wrong: a real scanner fault read as a flake
2026-12-16T23:04Z Ruling: contract 2.1's placement is written as a block mapping, one role per line, in
                  PROCESS.md section 1, templates/space/pod.yaml and the swe-pod skill, so the librarian's
                  refusal line names the entry and check.sh never echoes a private value; why: R1.S2's
                  naming the entry, the review's second finding; cost if wrong: none known
2026-12-16T23:04Z Ruling: the first finding is fixed in mesh-stale.sh --lost, which skips a task that a
                  task.cancel from its sender already names, so the lead never withdraws or resends one task
                  twice; PROCESS.md and swe-lead.md also say at most 3 heartbeat intervals old, as PROTOCOL
                  and mesh-stale.sh do; why: R8's one copy at most, and Q1; cost if wrong: none known
2026-12-16T23:17Z Ruling: fix round 2 takes the r2 finding by its first fix: on a failed cancel post,
                  mesh-withdraw.sh takes back mesh-post.sh's local commit and file, as its status path does,
                  with a unit case, so a cancel that never reached origin never makes --lost skip a task;
                  why: it keeps one rule for both failed paths, and --lost keeps reading the clone; cost if
                  wrong: none known; this is the last round the small cap allows
2026-12-17T00:40Z Ruling: on agallojr's word, T2 tests mechanically, as make-mm-a-skeptic-lens did: R1.S1 is one
                  run of the lead role as a subagent of the signed-in test session on a fixture space, its
                  dispatch lines and mesh-post command checked; the T12.TS1 and T13.TS1 replacements become
                  script checks of the poller prompt and scripts (step 4b0 before the project load, class
                  queue scanned, result files by rule), with no poller session; the unit suite runs once,
                  alone, after every other check; why: a fixture session cannot sign in, and the operator
                  asked for mechanical checks; cost if wrong: no live poller run shows R4 end to end
```

- So: the placement in a pod.yaml is a block mapping, one role per line (not 2.1's flow line);
  `mesh-stale.sh --lost` names no task that a task.cancel from its sender names; a node is live
  while its last heartbeat is at most 3 heartbeat intervals old; a failed withdraw cancel post
  leaves no cancel behind; `mesh-archive.sh` sweeps `tasks/classes/*/*.md` too.
- Runs this task may make: R1.S1 as one lead-role run, a subagent of this session, at base and
  at verify, 300 s expected each, cap 900 s (ledger `ask: agallojr before T2`). Every other
  test is script class. Never sign in to, edit or switch the live config dir, bus or product
  checkout; fixture buses and spaces live in the system temp dir.
- Heavy script-class check: the agent-mesh unit suite, expected 300 s, cap 600 s, run once,
  alone, after every other check. swe-pod has no unit suite (`none-present`).

## Test map

| Scenario | Test | Class | Risk it covers | Expected (s) | Keep | Written by | Unit tests that also cover it |
|---|---|---|---|---|---|---|---|
| R1.S1 | test_R1_S1_dispatch_by_placement | agent | at risk: a desk lead routes A's build to `(mesh, linux-server)` with `--to class:linux-server --pod-role swe.build`, and B's to `(local, macos-laptop)`, naming no machine; replaces build-swe-pod/R7.S1 and R7.S2; the dispatch line is the lead's own output, so no script check shows it | 300 | keep | T2 | none |
| R1.S2 | test_R1_S2_placement_names_machine | script | at risk: the profile check refuses a placement value that is a registered hostname or agent id, naming it, and passes a class and the word `classes` | 5 | keep | T2 | none |
| R1.S3 | T1 done-when | script | small: a left-out role runs local, said once (C2) | 2 | not kept: a builder's check | T1 | none |
| R2.S1 | T1 done-when | script | small: the planning instruction wins over the placement (C1) | 2 | not kept: a builder's check | T1 | none |
| R2.S2 | T1 done-when | script | small: the no-mesh message and local dispatch (C1) | 2 | not kept: a builder's check | T1 | none |
| R3.S1 | test_R3_S1_class_shared_by_two_nodes | script | at risk: both `linux-server` scanners list both tasks and the `macos-laptop` one neither; the step 4a claim commands, run for both nodes against one origin, give each task one owner and the loser yields | 20 | keep | T2 | agent-mesh tests/unit/test_mesh_scan_class.sh |
| R3.S2 | test_R3_S2_class_with_no_node | script | at risk: no registered node's scanner lists an `hpc-login` task, and it stays with no status | 10 | keep | T2 | agent-mesh tests/unit/test_mesh_scan_class.sh |
| R4.S1 | test_R4_S1_node_without_pod_roles_builds | script | at risk: for a build task of `proj:swe-pod` on a node whose roles list no pod role, `mesh-pod-task.sh` gives `POD` with the build role file, and step 4b0 opens the executor's prompt with it before the space is loaded | 5 | keep | T2 | agent-mesh tests/unit/test_mesh_pod_task.sh |
| R4.S2 | test_R4_S2_not_a_pod_role | script | at risk: `swe.deploy` gives `FAILED POD ROLE swe.deploy`, and 4b0 ends the task failed before any executor | 3 | keep | T2 | agent-mesh tests/unit/test_mesh_pod_task.sh |
| R4.S3 | test_R4_S3_pod_task_without_project | script | at risk: no `project:` gives `BLOCKED POD ROLE`, saying a pod task needs a project | 3 | keep | T2 | agent-mesh tests/unit/test_mesh_pod_task.sh |
| R5.S1 | test_R5_S1_grant_by_task_role | script | at risk: a `swe.build` task with a grant passes on a node with no pod roles, and 4b3 no longer reads `AGENT_ROLES` | 3 | keep | T2 | agent-mesh tests/unit/test_mesh_pod_task.sh |
| R5.S2 | test_R5_S2_grant_on_test_task | script | at risk: a `swe.test` task with a grant gives `BLOCKED GIT GRANT`, before the checkout step | 3 | keep | T2 | agent-mesh tests/unit/test_mesh_pod_task.sh |
| R6.S1 | T1 done-when | script | small: the pod role dropped and reported, the librarian queue kept (C6) | 5 | not kept: a builder's check | T1 | agent-mesh tests/unit/test_mesh_roles.sh, test_mesh_register.sh |
| R6.S2 | T1 done-when | script | small: three files name the same roles (C7) | 2 | not kept: a builder's check | T1 | none |
| R7.S1 | test_R7_S1_only_node_stopped | script | at risk: a node 10800 s old at 900 s gives `LIVE linux-server 0`, exit 1, and the lead's text posts nothing on it | 3 | keep | T2 | agent-mesh tests/unit/test_mesh_stale.sh |
| R7.S2 | test_R7_S2_one_of_two_live | script | at risk: one live node of two gives `LIVE linux-server 1`, exit 0 | 3 | keep | T2 | agent-mesh tests/unit/test_mesh_stale.sh |
| R7.S3 | T1 done-when | script | small: the warning before a placement is filed (C8) | 2 | not kept: a builder's check | T1 | none |
| R8.S1 | test_R8_S1_unclaimed_past_bound | script | at risk: 2800 s unclaimed gives `UNCLAIMED` at the default bound; `mesh-withdraw.sh` writes `cancelled` so no scanner lists it again, and a lost race gives `TAKEN` | 20 | keep | T2 | agent-mesh tests/unit/test_mesh_stale.sh, test_mesh_withdraw.sh |
| R8.S2 | test_R8_S2_stopped_builder_resent | script | at risk: a build claimed by a node not polling gives `ORPHANED`; the withdraw posts a `task.cancel` naming it to that node's inbox, so the node ends it on return; the lead's text resends from the branch head as the same builder | 20 | keep | T2 | agent-mesh tests/unit/test_mesh_stale.sh, test_mesh_withdraw.sh |
| build-swe-pod/T9.TS1 | test_T9_TS1_pod_roles_per_task_output (replacement) | script | R6: the docs it checks now say pod roles come from the task | 2 | keep | T2 | none |
| build-swe-pod/T9.TS2 | test_T9_TS2_agent_roles_registration (replacement) | script | R6: no pod role is registered in `AGENT_ROLES` | 2 | keep | T2 | none |
| build-swe-pod/T12.TS1 | test_T12_TS1_unmounted_project_blocked (replacement) | agent | R4, R6: the poller's new step 4b0 and its class queue come before the project load this test checks; the old one posts to a `swe.test` queue no node now scans | 600 | keep | T2 | none |
| build-swe-pod/T13.TS1 | test_T13_TS1_result_files_by_rule (replacement) | agent | R4, R6: as T12.TS1, for the result files of a pod task | 600 | keep | T2 | none |

## Standards
none recorded (the space's `standards.md` has no `tests` entry)

## Start from
- base commit set: {space: 20feb31, agent-mesh: 13d5d5e, swe-pod: 82a59fe}
- commit set under test: {space: the commit that files this brief, agent-mesh: 4f432e1, swe-pod: 25cec72}

## Suggestions
### T1.TS1 Two nodes of one class and one task
- for the tester: R3.S1. With two live nodes of one environment class polling at the same
  moment and one task posted to that class, the risk is that both claim it and it runs twice.
  Expect exactly one claim and one run.
### T1.TS2 Withdraw racing a claim
- for the tester: R8.S1 and R8.S2. A task no node has claimed is withdrawn by its sender just
  as a node of its class claims it. The risk is that both writes stand, or that the lead resends
  while the first copy runs. Expect the task to run once, and the lead to resend nothing when
  the node won.
### T1.TS3 A placement entry that is an agent id
- for the tester: R1.S2. A placement whose build entry is a registered node's agent id rather
  than its hostname is filed. Expect it refused, naming the entry.

## Result goes to
- tests: changes/project-role-placement/tests/ (the replacements under changes/project-role-placement/tests/build-swe-pod/)
- at base: each new test's result at the base commit set, with its reason, for the ledger
- evidence: changes/project-role-placement/evidence/<YYYYMMDDTHHMMZ>.md (verify)
- report: changes/project-role-placement/evidence/<YYYYMMDDTHHMMZ>-T2-report.md

Do not read plan.md, ledger.md, any other brief, report or review, or any code-repo diff or implementation body.
