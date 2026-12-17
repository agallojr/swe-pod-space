# project-role-placement: each project places its pod roles by environment class, and any node runs the role a task names

- size: small
- owner: agallojr
- repos: [agent-mesh, swe-pod]
- supersedes: [build-swe-pod/R7]
- approved: agallojr 2026-12-16T21:55Z
- integrated: agallojr 2026-12-17T01:55Z

## Why

Pod roles are fixed per node today: each node lists the roles it holds in
its own setup, and one queue per role serves every project. The operator
wants to "dynamically toss swe roles out to nodes": at the start of a
project, say for example that build and test run on the Linux servers and
spec, lead, plan and doc stay on the laptop. "These roles are project
specific - i might have two projects going at the same time - builders
should know what they are working on." Several nodes of one kind should be
able to share the load, as more than one general worker could.

So the routing moves to the lead: the project holds where each role runs,
the lead routes each task, and a remote node pulls the task and sees from it
the role it plays and the project it serves. The few roles that are not
project roles stay with nodes, and are named as such.

The pod also assumes a live mesh: a mesh task with no live node to take it
waits forever, and one taken by a node that then stops is never noticed.
Placing roles on the mesh per project needs both caught.

## Scope

In:
- a per-project placement in the Project Space: for each pod role, local or
  an environment class;
- the plan's tasks taking their `runs` and `needs` from the placement, with
  planning instructions overriding it;
- an environment class as a mesh address, claimed by any one live node of
  that class;
- a node running a pod task as the role the task names, with no pod role in
  its own setup, the git grant included;
- node setup holding only non-project roles, and the protocol naming them;
- the lead checking for a live node before a mesh dispatch, and reporting
  and resending a mesh task that is not claimed in time or whose node has
  stopped.

Out:
- turning the `mm` skill into a general skeptic lens beside the
  quantum-computing skeptic lens: its own change, `make-mm-a-skeptic-lens`,
  which the lead opens;
- addressing a node by its name as a role; the lead can still send one task
  to one node directly, as today;
- moving any non-project role to another node;
- the legacy roles of a node that has not polled since 2026-07-20, and
  clearing old tasks out of the existing pod role queues;
- workflow steps with `after` lists (PROCESS.md §11, "Ordering").

Base: swe-pod at `swe-pod-process@8` (origin `main` 82a59fe) and agent-mesh
at origin `main` edba396. The space's `pod.yaml` must pin both, and
`process: swe-pod-process@8`, before the go (Open calls).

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

## Quality

### Q1 One rule, one wording
The changed files SHALL state each rule this change adds or alters the same
way wherever they state it.
- check: the whole-change review reads every file in swe-pod and agent-mesh
  that states where pod roles run, how a task names its role, which roles a
  node holds, the git grant's role check, the live-node rule or the claim
  bound, and compares them; passing is no Critical or Important finding on
  a disagreement

### Q2 No pod role left as a node role
The changed files SHALL not tell anyone to list a pod role in a node's
setup.
- check: a text search of agent-mesh and swe-pod for `AGENT_ROLES` and
  `swe.` on the same line or paragraph, and for "holder of" or "holds" next
  to a `swe.` role; passing is no match outside a passage that says pod
  roles are not node roles

## Planning instructions
- P1: Every pod member of this change runs locally, on this `macos-laptop`
  node, each as its own visible session tab in the CodeAgentSwarm app
  ("all pod members here on the laptop. when you spawn a pod agent, i want
  to see a new tab in the CAS gui").

## Approaches

Two forks, both picked by the operator.

Who holds the routing:
1. Nodes keep fixed pod roles in their own setup and the project picks
   among them. Small, but a role cannot move without editing a node.
2. The lead holds the routing; a node pulls a task and reads its role and
   project from it. Any role can go to any node. Picked: "the project lead
   or whomever routes tasks to pod members should hold the routing, and let
   remote nodes pull tasks and see the role they play from the task."

Where the placement lives:
1. In the Project Space, by environment class, with the class a mesh
   address any live node of it may claim. Shareable, load-balanced across
   nodes of a class, no node setup to change; it cannot name one node.
   Picked.
2. In the bus, per project, by node or worker role. Exact, but a space
   handed on arrives without its routing.
3. Both: the space by class, the bus narrowing to nodes. Exact and
   shareable, but two places to keep in step, more than a small change.

## Open calls
- Size: small, on the operator's word ("yes small pod"). It is over the
  small guide: two repos, a protocol change and 8 requirements.
- Base: the space's `pod.yaml` still pins swe-pod 7cfb283
  (`swe-pod-process@6`) and agent-mesh ac04ff6. Before the go it must pin
  swe-pod 82a59fe with `process: swe-pod-process@8`, and agent-mesh edba396,
  or the change branches start without processes 7 and 8. The lead moves
  them on the operator's word.
- The agent-mesh checkout on this node holds uncommitted work (the ref
  queue skill, the bookmark ingress spec and an edit to the identity
  template). R6 edits the same template; that work should land or be set
  aside before the build starts.
- The claim bound for R8 is 2700 s (3 heartbeats of 900 s), set per project
  in `pod.yaml`, with that default when absent.
- A role the placement leaves out runs local (R1.S3).
- The non-project roles stay where they run now, on this `macos-laptop`
  node; this change moves none. Librarian, archiver and email-monitor are
  one-node roles; the general worker roles (on this mesh, `macworker` and
  `geworker`) may have several holders.
- `STATUS.md` does not show live nodes per placement entry; doing so would
  put mesh state in a shareable record.
- Addressing a node by its name as a role: I found no such address in the
  protocol today, and this change adds none. The lead can still post one
  task to one node directly.
- The kept tests `build-swe-pod/T9.TS1` and `build-swe-pod/T9.TS2` check
  that pod roles are registered in a node's setup; with R7.S1 of
  `build-swe-pod` they need replacements, which the one test task writes.
- How a task names its role and how a task is addressed to a class are left
  to the plan's interface contract.
