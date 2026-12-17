# project-role-placement: plan

- change: project-role-placement; spec approved 2026-12-16T21:55Z
- size: small
- planner: agallojr/plan
- base commit set: {space: 20feb31, swe-pod: 82a59fe, agent-mesh: 13d5d5e}
  (agent-mesh 13d5d5e by the ledger's ruling of 2026-12-16T21:58Z, not the
  spec Base's edba396)
- code branches: change/project-role-placement in agent-mesh, swe-pod

## 1. Goal and approach
The Project Space's `pod.yaml` gets a `placement:` of the seven pod roles,
and the plan and the lead route each task by it. A mesh task goes to an
environment class queue, `tasks/classes/<class>/`, which only nodes of that
class scan, and names its pod role in `pod_role:`, so a node runs the role
the task names and the git grant checks that role, not the node's
`AGENT_ROLES`. Nodes keep only non-project roles. Small scripts carry the
checks the tests drive (pod task, node roles, live node, lost task,
withdraw), and one builder makes every edit in both repos, agent-mesh first;
the process moves to `swe-pod-process@9`.

## 2. Interface contract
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

## 3. Global constraints
- P1: Every pod member of this change runs locally, on this `macos-laptop`
  node, each as its own visible session tab in the CodeAgentSwarm app
  ("all pod members here on the laptop. when you spawn a pod agent, i want
  to see a new tab in the CAS gui").

## 5. Tasks

### T1 Project placement, class addresses and task-named roles
- role: build
- repo: agent-mesh, swe-pod
- after: []
- runs: local
- needs: macos-laptop
- serves: [R1, R2, R3, R4, R5, R6, R7, R8]
- risk: at risk: it changes the claim path and the git grant check on every
  node, and a wrong route, a double run or a push by the wrong role shows
  only on a live mesh
- touches:
  - agent-mesh: spec/PROTOCOL.md (§2, §3 layout, §3.1, §4.1, §4.3, §5, §6,
    §8 scan list), skills/mesh-on/SKILL.md, skills/mesh-on/poller-prompt.md,
    skills/mesh-on/mesh-scan-loop.sh, skills/mesh-on/mesh-register.sh,
    skills/mesh-on/mesh-roles.sh (new), skills/mesh-on/mesh-pod-task.sh
    (new), skills/mesh-post/SKILL.md, skills/mesh-post/mesh-post.sh,
    skills/mesh-post/mesh-withdraw.sh (new), skills/mesh-check/SKILL.md,
    skills/mesh-check/mesh-stale.sh, skills/mesh-load/SKILL.md (its
    `--write-code` rule: the task's pod role or the lead's session, not
    `AGENT_ROLES`), skills/space-librarian/check.sh,
    templates/agent-identity.env.template, docs/operator-manual.md,
    README.md, INSTALL.md, install/install.sh (`--roles` help text only),
    guidance/agent-operating.md (what a node scans), tests/unit/
    test_mesh_pod_task.sh, test_mesh_roles.sh, test_mesh_withdraw.sh,
    test_mesh_scan_class.sh (each new), test_mesh_stale.sh,
    test_mesh_register.sh, test_mesh_post_scope.sh
  - swe-pod: PROCESS.md (line 3, §1 pod.yaml, §4, §10 Placement, §11),
    SPEC.md (a change note where it states node-held pod roles), README.md
    where it names node roles, agents/swe-lead.md, agents/swe-plan.md,
    templates/space/pod.yaml, templates/records/plan.md,
    templates/records/ledger.md, skills/swe-pod/SKILL.md where it states
    dispatch or a new space's pod.yaml
- consumes: none
- produces: the interface contract, section 2
- steps: in agent-mesh first, write each new or changed unit test with the
  values of section 2 and watch it fail at base; write the scripts until
  each passes; then edit the protocol, skills, template and docs to one
  wording (Q1). Then swe-pod: `PROCESS.md` first, then the role files,
  templates, skill, `SPEC.md` and `README.md` to the same wording. Write
  each done-when check below as one command, run it at base to watch it
  fail, and rerun it at the head. Stage only the files of `touches:`, by
  path; commit on `change/project-role-placement` in each repo with the
  trailers `Change: project-role-placement` and `Task: T1`, and push it
- done when, each at the branch heads:
  - C1 (R1.S1, R2.S1, R2.S2): `PROCESS.md` §1 shows the two `pod.yaml`
    lines of 2.1; §4, `agents/swe-plan.md` and the plan template state
    2.2's rule and the planning instruction winning; the two "for now"
    sentences are gone; §10 Placement says the project's placement sets
    where each role runs; §11 and `agents/swe-lead.md` give 2.7's dispatch
    line and the no-mesh message
  - C2 (R1.S3): §11 and `agents/swe-lead.md` say a role with no entry runs
    local, with 2.1's message once per session
  - C3 (R1.S2): `check.sh` over a scratch space and scratch bus refuses a
    `pod.yaml` whose `build:` is a hostname of the bus's `agents/*.yaml`,
    naming it; passes it with `build: linux-server`; passes a record holding
    the word `classes` with a `tasks/classes/` folder in the bus
  - C4 (R3.S1, R3.S2): `test_mesh_scan_class.sh` passes: with
    `MESH_CLASS=linux-server` the scanner lists a task in
    `tasks/classes/linux-server/` and with `macos-laptop` it does not;
    neither lists one in `tasks/classes/hpc-login/`; `mesh-post.sh --to
    class:linux-server` writes into that folder and `--to class:Bad_Class`
    exits 1, writing nothing
  - C5 (R4.S1 to R4.S3, R5.S1, R5.S2): `test_mesh_pod_task.sh` passes, one
    case per row of 2.4's table; `test_mesh_post_scope.sh` passes its
    `--pod-role` cases; `poller-prompt.md` has step 4b0 before 4b with the
    executor line of 2.4, and 4b3 no longer names `AGENT_ROLES`
  - C6 (R6.S1): `test_mesh_roles.sh` passes (`librarian,swe.build` gives
    stdout `librarian` and stderr
    `swe.build is a pod role, which nodes no longer hold`);
    `test_mesh_register.sh` passes with `roles: [librarian]` for
    `AGENT_ROLES=librarian,swe.build`; a scanner given that list lists a
    task in `tasks/roles/librarian/` and none in `tasks/roles/swe.build/`;
    `skills/mesh-on/SKILL.md` puts the stderr lines in the start report
  - C7 (R6.S2, Q2): PROTOCOL §2, the identity template and the operator
    manual each name 2.5's non-project roles, say which take one node, and
    say pod roles come from the task. The Q2 search,
    `grep -rnE 'AGENT_ROLES.*swe\.|swe\..*AGENT_ROLES|(holder of|holds?) .{0,4}swe\.'`
    over both repos less `tests/` and archived records, returns only lines
    in a passage that says pod roles are not node roles; the report lists
    each hit with that passage
  - C8 (R7.S1 to R7.S3): `test_mesh_stale.sh` passes its old cases and the
    `--live` cases: one `linux-server` node 10800 s old at 900 s gives
    `LIVE linux-server 0`, exit 1; one stopped and one live gives
    `LIVE linux-server 1`, exit 0; a live `macos-laptop` node is not
    counted. §11 and `agents/swe-lead.md` give 2.7's live-node steps and
    messages, R7.S3 included
  - C9 (R8.S1, R8.S2): `test_mesh_stale.sh` `--lost` cases (unclaimed 2800
    s at bound 2700 s gives `UNCLAIMED`; 2600 s gives no line; claimed by a
    node not polling gives `ORPHANED`; no `--bound` reads 2700) and
    `test_mesh_withdraw.sh` (each row of 2.6's table; after `WITHDRAWN` the
    commit holds only the status file and the scanner no longer lists the
    task) pass; `agents/swe-lead.md` has 2.7's lost-task step, its ledger
    lines and the resend as the same builder from the branch head, and
    `templates/records/ledger.md` lists the lines; PROTOCOL §3.1 and §6
    state the sender's withdraw
  - C10: `PROCESS.md` line 3 and `templates/space/pod.yaml` give
    `swe-pod-process@9`; `SPEC.md` carries
    `(change project-role-placement, swe-pod-process@9)` where it states
    node-held pod roles
  - C11: every changed or new unit test file passes alone, each under 60 s;
    every edited shell script passes `bash -n` (`sh -n` for `check.sh`);
    the whole suite runs at verify. swe-pod has no unit suite
    (`none-present`)
  - and the whole-change review has no Critical or Important finding

## 6. Test tasks

Risk:

| Requirement | Risk | Reason |
|---|---|---|
| R1 | at risk | it decides where every task of every project runs, and it replaces build-swe-pod/R7, which had blind tests; a wrong route shows only when a task waits or runs on the wrong node |
| R2 | small | a planning rule in docs; a wrong `runs:` shows at the next plan, and the review reads it |
| R3 | at risk | a class queue claimed twice or by the wrong class runs a task twice or on the wrong machine, seen only with two live nodes |
| R4 | at risk | a remote node that runs the wrong role, or runs with no project, does the wrong work, seen only in a live mesh run |
| R5 | at risk | the grant check is the fence on mesh pushes; a grant honored on a test or review task lets it push code |
| R6 | small | a node's start report shows the dropped role at once, and the docs are a wording check |
| R7 | at risk | a task posted with no live node waits forever and shows only as a stall |
| R8 | at risk | the one-copy rule: a withdraw that fails lets two builders push one branch, seen only after a node fails |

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

## 7. Review tasks

### T3 Whole-change review
- role: review
- after: [T1], before verify
- runs: local
- needs: macos-laptop
- done when: a review record over the spec, this plan, both repos' diffs
  from base to head and the ledger's rulings, with Critical and Important
  findings only, and Q1 judged: every file in both repos that states where
  pod roles run, how a task names its role, which roles a node holds, the
  grant's role check, the live-node rule or the claim bound states it as
  section 2 does

## 8. Integrate task

### T4 Integrate
- role: lead
- after: [T2, T3]
- runs: local
- needs: macos-laptop
- docs: agent-mesh spec/PROTOCOL.md, docs/operator-manual.md, README.md,
  INSTALL.md, templates/agent-identity.env.template, install/install.sh,
  guidance/agent-operating.md and the mesh-on, mesh-post, mesh-check and
  mesh-load skills; swe-pod PROCESS.md, SPEC.md, README.md; this space's
  PROCESS.md copy and pod.yaml (`process: swe-pod-process@9`, both pins
  advanced; no `placement:` unless the operator gives one, so every role of
  this project stays local)
- open plans: make-mm-a-skeptic-lens also branches agent-mesh from
  13d5d5e. Of the agent-mesh files above, `install/install.sh`,
  `docs/operator-manual.md` and `spec/PROTOCOL.md` are the ones it may edit
  too, and `README.md` and `INSTALL.md` may be; the lead rules on merge
  order, and the change merged second rebases on the first and reruns its
  verify
- tests: promote T2's kept tests into `tests/project-role-placement/`; move
  the four replacements and the two fixture files into
  `tests/build-swe-pod/` in place of the old ones; move build-swe-pod's
  `test_R7_S1_mesh_dispatch.md` and `test_R7_S2_local_dispatch.md` out,
  superseded by project-role-placement/R1.S1
- done when: merged in depends order (agent-mesh, then swe-pod) on the
  human's word; kept tests promoted, superseded and replaced tests moved;
  pins advanced; final report filed with its test cost

## 9. Test map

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

## Self-review
- [x] every requirement maps to a build task: T1 serves R1 to R8
- [x] every scenario maps to a test: 20 scenario rows, R1.S1 to R8.S2, and four replacement rows
- [x] no step says "TBD", "handle edge cases" or "add tests"
- [x] names and types agree across tasks: section 2's script names, lines and ledger forms are those in C1 to C11 and the test map
- [x] every task has role, after, runs and done-when
- [x] every planned test names the risk it covers
- [x] every agent- and live-class run has its wall time, spend and caps, with the totals: a small plan has no expensive-runs table, so the lead asks before each of the three agent-class runs; their expected s are in the test map
- [x] a live or heavy test is listed only to reproduce a reported defect and confirm its fix, or with the reason no cheaper check can show the behavior: R1.S1 gives its reason; T12.TS1 and T13.TS1 replace kept tests this change makes wrong; no live test
- [x] the reviews follow section 7 for the change's size: one whole-change review, Critical and Important only, before verify
- [x] a medium or large plan has a doc task exactly when a requirement is user-visible, and a trivial or small plan has none: small, none; T1's done-when covers the docs
- [x] every planning instruction of the spec is in section 3, verbatim and by id, and every task it governs follows it: P1; T1 to T4 run local, needs macos-laptop, each a visible session at dispatch
- [x] every pair of tasks that share a file is ordered by `after`: T1 is the one task that edits code or docs; T2 writes only under `changes/project-role-placement/tests/` and `evidence/`
- [x] a spec with `supersedes` has its replacement-test task: T2 writes R1.S1, which replaces build-swe-pod/R7.S1 and R7.S2
- [x] a small or trivial plan has the sections the terse or stub plan keeps, and no other: 1, 2, 3 (P1 alone), 5, 6, 7, 8, 9 and Self-review
