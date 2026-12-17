# T1 brief

- change: project-role-placement
- task: T1
- role: build
- repo: agent-mesh, swe-pod

## Task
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

## Requirements
### R1 A project's placement
The Project Space SHALL hold one placement that names, for each of the seven
pod roles (spec, plan, lead, build, test, review, doc), where it runs: local,
or an environment class.

#### R1.S1 Two projects, two placements
- GIVEN project A places build and test on `linux-server` and every other
  role local, and project B places every role local
- WHEN each project's lead dispatches a build task
- THEN A's goes to the mesh addressed to `linux-server`, with ledger line
  `dispatch T<n> -> build (mesh, linux-server)`; B's runs local, with
  `dispatch T<n> -> build (local, macos-laptop)`; neither names a machine

#### R1.S2 A placement that names a machine
- GIVEN a placement whose build entry is a hostname or an agent id
- WHEN it is filed
- THEN the librarian refuses it, naming the entry, as for any record that
  names a machine

#### R1.S3 A role the placement leaves out
- GIVEN a placement with no entry for review
- WHEN the lead dispatches a review task
- THEN the review runs local, and the lead says once to the human that the
  placement has no review entry

### R2 The plan follows the placement
Each task in a plan SHALL take its `runs` and `needs` from the placement of
its role, unless a planning instruction of the spec governs that task, which
then wins.

#### R2.S1 Placement and an instruction disagree
- GIVEN a placement with test on `linux-server`, and a spec with the
  planning instruction "run verify on this laptop"
- WHEN the plan is written
- THEN the verify task has `runs: local`, and every other test task has
  `runs: mesh` and `needs: linux-server`

#### R2.S2 No mesh at all
- GIVEN a placement with build on `linux-server`, used single seat with no
  mesh
- WHEN the lead dispatches the build task
- THEN it tells the human the placement's mesh entries cannot run here and
  runs the task local on their word, with the records the same as for any
  local task

### R3 An environment class as an address
A task addressed to an environment class SHALL be claimed by exactly one
node, and only by a node of that class.

#### R3.S1 Two nodes of the class share the work
- GIVEN two live `linux-server` nodes and one live `macos-laptop` node
- WHEN two tasks are posted to `linux-server`
- THEN each task is claimed once, by one of the two `linux-server` nodes,
  the `macos-laptop` node claims neither, and no task runs twice

#### R3.S2 No node of the class
- GIVEN no registered node of class `hpc-login`
- WHEN a task is posted to `hpc-login`
- THEN no node claims it, and it stays in its queue

### R4 The task names the role
A node SHALL run a pod task as the pod role and for the project the task
names, whether or not its own setup lists any pod role.

#### R4.S1 A node with no pod roles builds
- GIVEN a `linux-server` node whose setup lists no pod role
- WHEN it claims a build task for `proj:swe-pod`
- THEN its executor reads the build role definition first, loads that
  project's space, and returns a build report in its result

#### R4.S2 A role that is not a pod role
- GIVEN a task that names `swe.deploy` as its pod role
- WHEN a node claims it
- THEN the task ends `failed` with an error naming the role, and nothing
  runs

#### R4.S3 A pod task with no project
- GIVEN a task that names the build role but no project
- WHEN a node claims it
- THEN the task ends `blocked`, its status saying a pod task needs a
  project

### R5 The git grant follows the task's role
A claiming node SHALL grant git writes to a task by the pod role the task
names, build or doc, and never by the roles its own setup lists.

#### R5.S1 A granted build on a node with no pod roles
- GIVEN a node whose setup lists no pod role, and a build task with a git
  grant for `change/<id>` of a change whose spec is approved
- WHEN the node claims it
- THEN the builder commits on `change/<id>` and pushes that branch only

#### R5.S2 A grant on a test task
- GIVEN a test task carrying a git grant
- WHEN a node claims it
- THEN the task ends `blocked` with an error starting `GIT GRANT`, and no
  checkout is made

### R6 Node setup holds only non-project roles
A node SHALL take its roles from its own setup only for the non-project
roles: librarian, archiver, email-monitor, and the deployment's general
worker roles.

#### R6.S1 A node that still lists a pod role
- GIVEN a node whose setup lists `swe.build` beside `librarian`
- WHEN its poller starts
- THEN its start report says `swe.build` is a pod role, which nodes no
  longer hold, and it watches the `librarian` queue and not a `swe.build`
  queue

#### R6.S2 The list is written down
- GIVEN the protocol, the identity template and the operator manual
- WHEN a reader looks up which roles a node holds
- THEN each names the same non-project roles, says which of them one node
  only may hold, and says pod roles come from the task

### R7 A live node before each mesh dispatch
The lead SHALL dispatch a task to the mesh only when at least one live node
of the task's environment class is registered, where live means its last
heartbeat is younger than 3 of its heartbeat intervals (PROTOCOL §4.3).

#### R7.S1 The only node of the class has stopped
- GIVEN a placement with build on `linux-server`, whose one node last
  heartbeat 3 h ago, with a heartbeat interval of 900 s
- WHEN the lead would dispatch a build task
- THEN it posts nothing, tells the human no live `linux-server` node is
  registered, and runs the task local or waits, on their word

#### R7.S2 One of two nodes is live
- GIVEN two `linux-server` nodes, one stopped and one live
- WHEN the lead dispatches a build task
- THEN it posts the task to `linux-server` with no word to the human

#### R7.S3 Placement set with no live node
- GIVEN no live `linux-server` node
- WHEN the human sets a placement that puts test on `linux-server`
- THEN the lead says so before the placement is filed

### R8 A lost mesh task is reported and resent
The lead SHALL report to the human a mesh task that no node has claimed
within the project's claim bound, default 2700 s, or whose claiming node has
stopped, and resend it, local or mesh, only on their word, with the first
copy withdrawn so that one copy at most ever runs.

#### R8.S1 Unclaimed past the bound
- GIVEN a test task posted 2800 s ago that no node has claimed, with the
  default bound
- WHEN the lead next reads the mesh
- THEN it tells the human, and on "run it locally" withdraws the mesh task,
  runs it local, and the ledger records both

#### R8.S2 The builder's node stops mid-task
- GIVEN a build task claimed by a node that stopped after it pushed one
  commit to `change/<id>`
- WHEN the human says to resend it
- THEN the resent build counts as the same builder, starts from the
  branch head that commit left, and no second copy of the first task runs
  if its node comes back

## Interfaces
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

## Standards
### S1 Writing
- area: docs
- applies to: all
- source: agent-mesh:guidance/best-practices.base.md@529f3f0, section "Writing & communication"
- status: found

### S2 Python
- area: code
- applies to: Python
- source: agent-mesh:guidance/best-practices.base.md@529f3f0, section "Python & code"
- status: found

### S3 Shell scripts
- area: code
- applies to: the repos' shell scripts
- source: verbatim, from the operator's word at the survey
- status: default, confirmed by agallojr
Portable POSIX `sh` that runs unchanged with BSD and GNU tools. ShellCheck
was suggested with it and is not confirmed.

### S4 Markdown docs and diagrams
- area: docs
- applies to: all
- source: verbatim, from the operator's guidance
- status: found
Notes are Markdown, not HTML. Standardize research notes and documents on
Markdown (`.md`) so they diff cleanly and render anywhere. Diagrams: use D2,
not PlantUML. For new diagrams (architecture cartoons, flow/box diagrams),
author in D2 with the ELK layout engine.

## Rulings
2026-12-16T21:58Z Ruling: base agent-mesh 13d5d5e, not edba396 as the spec's Base says; 13d5d5e is edba396
                  plus the ref queue and identity template work the spec's Open calls asked to land
                  before the build, and pod.yaml pins it on the operator's word; cost if wrong: the
                  branch carries one landed commit the spec did not name, which R6 edits around
2026-12-16T22:12Z Ruling: new and changed mesh scripts are bash 3.2, as every script beside them is, and
                  check.sh stays POSIX sh; S3's portability to BSD and GNU tools binds both; why: the
                  plan's interface contract says bash 3.2 where S3 says POSIX sh; cost if wrong: a
                  rewording at review

## Start from
- agent-mesh: branch change/project-role-placement at 13d5d5e
- swe-pod: branch change/project-role-placement at 82a59fe
- space: main at 8b93cfd

## Result goes to
- code: commits on change/project-role-placement in agent-mesh, trailers Change: project-role-placement and
  Task: T1, pushed
- code: commits on change/project-role-placement in swe-pod, trailers Change: project-role-placement and
  Task: T1, pushed
- report: changes/project-role-placement/tasks/T1-report.md
