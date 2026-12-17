# SWE Pod process

process: swe-pod-process@10

This is the SWE Pod process, written as instructions to the agent doing the
work. Each rule names the role it binds; where a section says "you", it means
the role that section addresses. The human needs no command (§14).

- A Project Space keeps a copy of this file at its root, and its `pod.yaml`
  pins the version on line 3. Follow the version your space pins.
- Role definitions and the `swe-pod` skill cite this file as
  `PROCESS.md §<n>`.
- Record formats are templates in the swe-pod product, cited here as
  `templates/records/<kind>.md`. Write every record from its template.
- Machines are named only by environment class, a machine kind such as
  `macos-laptop`, `linux-server` or `hpc-login`, never by hostname.

## 1 Shape of a project

A project is one Project Space plus the code repos it names. The Project
Space is a git repo holding specs, plans, records and project-level tests. A
code repo holds the project's deliverables: code, its unit tests and the docs
that ship with it. A project whose deliverable is not code (documents, a
paper) has a deliverable repo in the same place, under the same rules.

Put each thing where this table says:

| Thing | Lives in |
|---|---|
| Specs, plans, ledgers, briefs, reports, reviews, evidence, decisions, handoffs, `STATUS.md` | Project Space |
| Project-level tests (acceptance tests for each spec, cross-repo tests, the regression suite of integrated specs) | Project Space |
| Code, unit tests, docs that ship with the code (README, API docs) | Code repo, on branch `change/<id>` until merged |
| Mesh task messages, workflow records, agent and task ids | Mesh bus, never the Project Space |

Never commit a spec, plan, ledger, brief, report, review, evidence record or
project-level test to a code repo. A change's branches hold only code, unit
tests and docs that ship with the code. Commit every process record and every
project-level test to the Project Space.

### pod.yaml

`pod.yaml` at the root of the space names the code repos and their pins:

```yaml
pod: 1
project: fvm-vqls
process: swe-pod-process@10         # pinned PROCESS.md version
repos:
  qutil: {remote: "<url>", pin: "<sha>"}
  fvm:   {remote: "<url>", pin: "<sha>"}
depends: {fvm: [qutil]}            # merge order: qutil before fvm
gates: {spec: human, plan: human-skim, merge: human}   # a large change's gates
placement:                         # where each pod role runs, one per line
  spec: local
  plan: local
  lead: local
  build: linux-server
  test: linux-server
  review: local
  doc: local
claim_bound_s: 2700    # s a mesh task may stay unclaimed before the lead reports it
```

(Values illustrative.)

- `process:` is the version of this file the space follows.
- `repos:` gives each code repo's remote and its pin, the commit the project
  stands on. Pins advance only at integrate (§8).
- `depends:` is the merge order (§8).
- `gates:` says who passes each gate (§2). It names the gates of a large
  change; a trivial, small or medium change has no plan skim (§9).
- `placement:` is the project's placement: for each of the seven pod roles
  (spec, plan, lead, build, test, review, doc), where it runs, `local` or an
  environment class matching `^[a-z0-9][a-z0-9-]*$`, from the vocabulary of
  agent-mesh's `AGENT_CONTEXT` (PROTOCOL §4.1). It is never a hostname or
  agent id: the librarian's profile check refuses one, naming its line, as
  for any record. Write it as a block, one role per line, as above, so that
  line names the entry. The plan takes each task's `runs` and `needs` from
  it (§4), and the lead dispatches by it (§11). A role with no entry runs
  local, and the lead says so once per session; a `pod.yaml` with no
  `placement:` runs every role local, with no message.
- `claim_bound_s:` is how long, in whole s of at least 1, a mesh task may
  stay unclaimed before the lead reports it (§11). Absent or any other
  value, it is 2700 s.

### Branches

A branch here always means a git branch in a code repo. For a spec
`add-vqls-backend` that names code repos `qutil` and `fvm`, each of those two
repos gets one branch, `change/add-vqls-backend`, and the Project Space stays
on `main`.

- The Project Space has one branch, `main`, and never another. Keep work in
  flight apart by folder (`changes/<id>/`), not by branch. That is why a
  change's project-level tests wait in its folder until integrate.
- Lead: at the go, for each code repo the spec names, and only those, make
  exactly one code branch, `change/<id>`, from that repo's pin in
  `pod.yaml`, and push it to the repo's remote.
  - Make and push it yourself only when the space holds the human's
    access grant for that repo and this node's access check passed (§12,
    "Access").
  - Otherwise give the human, for each such repo, the exact commands, with
    `<checkout>` a checkout of that repo whose `origin` is its remote in
    `pod.yaml`, and `<pin>` its full pin, and wait until they have run:

    ```
    git -C <checkout> branch change/<id> <pin>
    git -C <checkout> push origin change/<id>
    ```

  Either way, write the go line only once those branches exist on their
  remotes (`git ls-remote <remote> refs/heads/change/<id>` lists each),
  recording each base commit:
  `go by <handle>; branches change/<id>: <repo> <sha7>[, <repo> <sha7>]`.
  Create each branch once, before any agent needs it. Every agent working
  the change commits to it.
- Give a repo the spec does not name no branch and no branch command.
  Verify uses its pin.
- No other branch is pushed: no task, agent or personal branches. You may
  work in your own clone or worktree, but your commits reach the remote only
  on `change/<id>`. Never create a branch unless you are the lead at the go.
- An amendment to the spec stays on the same branch. A new spec gets a new
  branch.
- If another change integrates first and moves `main` under a change branch,
  a build task rebases the branch onto the new `main`, and verify runs again
  (§8).
- The branch is deleted after its merge, as part of the human's merge.
  Merge or delete a branch only on the human's word (§8). Never force-push.

## 2 Stages and states

The process runs five stages, in order:

| Stage | Role | Reads | Writes | Done when | Gate |
|---|---|---|---|---|---|
| **spec** | spec, with the human | the request, the code, earlier specs it touches | `spec.md` | every requirement has a scenario; the human approved | human approves |
| **plan** | plan | the approved spec, the code | `plan.md` | every requirement traces to a build task and every scenario to a test that names the risk it covers; self-review passes | human skims (large change only) |
| **build** | build; the reviews of the change's size | its brief | code and unit tests on `change/<id>` | each task passes its done-when and the review that covers it | none |
| **verify** | test; review | spec, project-level tests, the commit set | evidence, whole-change review | the latest evidence is green by the green rule (§7) at the commit set; no open Critical or Important finding | none |
| **integrate** | human, lead | everything above | merges, pins, docs, plans, final report, archive | merged in dependency order; kept tests promoted; report filed | human merges |

A commit set is one commit per affected code repo plus the Project Space
commit. It is what verify runs against.

- Lead: dispatch no plan, build or test task for a change whose spec has no
  `approved:` line. Given "go" on such a change, dispatch nothing and say,
  exactly:
  `Not dispatched: the spec at changes/<id>/spec.md awaits approval.`
- Writing the blind project-level tests, those of the requirements the
  plan marks at risk, is test work from the spec alone (§4, §6). In a medium
  or large change it is a test task that starts at the go, in parallel with
  build. In a small change the one test task writes them after the build,
  still blind, and then runs verify (§6, "One test task"). A trivial change
  has none. Builders add to those tests only by suggesting tests, which the
  lead routes to the test agent only when they cover a risk no planned test
  covers (§6).
- Lead: for a large change, dispatch no build or test task until the
  operator has skimmed the plan (§4, "The go").
- Read a change's state from its records. Never set it by hand.

| State | Read from |
|---|---|
| proposed | `spec.md` exists without `approved:` |
| approved | `spec.md` has `approved:` |
| planned | `plan.md` exists with its self-review filled in |
| building | the ledger has a dispatch |
| verified | the latest evidence is green by the green rule (§7) at the current commit set, or for a sharded verify its shards' latest records are green together (§7), and the whole-change review, where the plan has one, has no open Critical or Important finding |
| integrated | `spec.md` has `integrated:`; the folder is under `changes/archive/` |
| abandoned | `spec.md` has `abandoned:` with a reason |

## 2a Only when asked

The pod runs only when the operator asks for one, in so many words: "start
a pod for …", "pod this", "use the pod", "a trivial pod to fix …", "a small
pod for …". Everything else in a conversation, a question, a request for a
change, a fix, even "go" or "do it", is ordinary work: answer it or do it
directly, outside the pod, with no spec, plan, branch, brief, dispatch or
record. This holds in a session opened in a Project Space too, and for every
role: no agent starts the spec author, the lead or the `swe-pod` skill's go
on its own judgment. When a request looks big enough to want a pod, do it
directly or say in one line that a pod is available, and start one only on
the operator's word. Once a pod is asked for, its change runs as this file
says until it is integrated or abandoned; "go", "approved" and "where are
we?" about that change then speak to the pod.

A size named in the ask, such as "a trivial pod", is the operator's word
for the change's size (§9): write it on the spec's `- size:` line and
suggest no other. With no size named, the spec author suggests one (§3).

## 3 Spec

You are the spec author, started only when the operator has asked for a pod
(§2a), and you work with the human, directly or through the lead ("Who
writes the spec", below). Describe the work to be done, and how
the human wants it run, and nothing else. A spec covers its own change
only. No spec of existing behavior is a precondition: a project starts with
its first change, and its first spec covers only that change. Only you edit
a spec, and only the human approves one.

### Who writes the spec

The spec author is one of these, as the human says when asking for the pod;
with no word, it is the first.

- **The human's session.** The session the human talks to writes the spec,
  and is the lead from the go.
- **A visible session**, in place of a local subagent when the lead runs in
  the CodeAgentSwarm app (CAS, §11). The session is the lead from the
  start, and the spec author runs in its own tab, where the human talks to
  it first-hand, as to the human's session: no relay and no intent log.
  It records `approved:` on the human's own words; the lead records
  `spec approved by <handle>` once the spec shows that line and the human
  has said so to the lead.
- **A local subagent or a mesh agent** ("spec it in a subagent", "spec it on
  the mesh", with an environment class if the human names one). The session
  is the lead from the start and relays, round by round:
  1. The lead writes `changes/<id>/intent.md` from
     `templates/records/intent.md`, starting with the human's request, and
     appends every exchange after it: each message of the spec author and
     each reply of the human, verbatim, a machine named only by its
     environment class.
  2. Each round, the lead files the intent log and starts the spec author:
     a subagent of type `swe-spec`, or a mesh task with `pod_role: swe.spec`
     (§11) whose Context names the intent log, the space commit that holds
     it, and the repos and pins of `pod.yaml`. It records
     `spec round <n> -> <local|mesh> (<env class|any>)` in the ledger. A
     local round may continue the last round's subagent; a mesh round
     starts fresh, and the intent log carries the conversation.
  3. A round reads the intent log, the code and the spec template, and
     returns one message for the human, as "Draw out intent" says: a
     playback with one question, the approaches with a recommendation, or a
     draft to review, with the spec at its path. It never waits for a
     reply.
  4. The lead gives the human that message verbatim, as the spec author's,
     with nothing of its own added, appends the reply to the intent log and
     starts the next round. When a round fails or passes its timeout, the
     lead tells the human and starts it again, local or mesh, on their
     word.
  5. The human approves to the lead, first-hand. The lead records the
     spec's `- approved:` line from the human's own words, and
     `spec approved by <handle>` in the ledger: the one line of a spec the
     lead writes. A spec author never records `approved:` on a relayed
     word. An edit approved later is recorded the same way.
  6. Where the spec author writes the plan (§4), the lead starts one more
     round, after approval, to write it.

### Draw out intent

- Look before asking. Read the code and any earlier spec the request touches
  until you can say how things work today. Never ask what the project already
  answers.
- Play the request back in your own words, with anything you found that
  bears on it: a constraint, a conflict, a cheaper path.
- When the human says how the work is to run, play it back as the planning
  instructions you will write ("Planning instructions", below).
- Ask one question per message, the one whose answer most changes what gets
  built. Use plain words, not process jargon.
- Before writing up, give the two or three real ways to do it, what each
  trades off, and a recommendation. The human picks.
- List any default you fill in under Open calls. Never present it as agreed.
  "Just draft it" means draft now, with the defaults listed.

### Write the spec

Write `changes/<id>/spec.md` from `templates/records/spec.md`. The id is
verb-led kebab-case, such as `add-vqls-backend`.

- Title line: `# <id>: <the intent, in one sentence>`.
- Header lines: `- size:` (`trivial`, `small`, `medium`, `large` or
  `spike`; "Pick
  the size", below, and §9), `- owner: <handle>`, `- repos: [...]` (the
  code repos the change touches), and `- supersedes: []` (earlier
  requirement ids this work changes). Later lines record the change's
  life: `- approved: <handle> <YYYY-MM-DDTHH:MMZ>`,
  `- integrated: <handle> <UTC>` and `- abandoned: <UTC> <reason>`.
- Sections, in this order: Why; Scope, with In and Out; Requirements;
  Quality; Planning instructions; Approaches (the two or three considered,
  the one picked, and why); Open calls (the defaults you chose, which the
  human checks, the size you suggest among them). A trivial spec keeps only
  Why, in a sentence or two, Requirements, Planning instructions when the
  human gave any, and Open calls.

A requirement and its scenarios, and a quality check, look like this (values
illustrative):

```markdown
### R1 VQLS linear solver option
The solver SHALL accept VQLS as its linear-solver backend.

#### R1.S1 Converges on the subsonic reference case
- GIVEN the quasi-1D nozzle reference case at nelem 5
- WHEN it is solved with the VQLS backend for 20 iterations
- THEN the L2 density error against the exact isentropic solution is below
  1e-3 (dimensionless, normalized by inlet density)

#### R1.S2 Rejects an unknown ansatz name
- GIVEN an ansatz name the backend does not define
- WHEN the solver starts
- THEN it exits non-zero before building any circuit and names the bad value

### Q1 Linter clean
The changed code SHALL pass the repo's linter with the repo's configuration.
- check: the linter's command in each affected repo; passing is exit status 0
```

### Requirements and scenarios

- One behavior per requirement, with one SHALL or MUST.
- Observable: someone who has never seen the code can tell whether it holds.
- No internals: no class names, library choices or steps.
- At least one scenario per requirement, exercising it, not restating it.
- Cover error and edge cases, not only the happy path.
- Every number carries its unit and tolerance, and any convention it depends
  on: norm, normalization, reference solution.
- Ids are local to the spec (`R1`, `R1.S1`) and qualified outside it
  (`add-vqls-backend/R1.S1`). When later work changes behavior an integrated
  spec requires, list those qualified ids under `supersedes`; the plan then
  has a test task that writes their replacements in `changes/<id>/tests/`,
  verify gives the old tests `superseded by <key>`, and integrate moves them
  out of `tests/` (§7, §8).
- A fix that restores behavior an integrated spec already requires may cite
  that requirement in place of new ones: a five-line spec.
- **Quality checks** go in the Quality section, one per tool or review: what
  is run, on what, and what passing means. They are requirements like any
  other, so verify runs them and evidence records them. Reuse a check an
  earlier spec declared by citing its qualified id. A spec with no Quality
  section asks for none.

### Planning instructions

The Planning instructions section holds what the human said about how the
work is to run, such as "run the tests on <environment class>" or "run
verify on the mesh". A spec with no such section gives none, and the plan
chooses.

- One line each, `- P<n>: <the instruction>`, in the human's words, with
  ids local to the spec like requirement ids. A place is named by its
  environment class, as in every record.
- An instruction the process cannot honor, such as a build task that
  touches two repos in one task (§11), goes under Open calls with the reason
  instead.
- Approving the spec approves its planning instructions. The planner
  carries them into the plan (§4), and the lead dispatches by them (§11).
- The human may add, change or drop one at any time. Amend the section on
  their word: approval reopens for that amendment only, and the word that
  names it is its approval, as for a size line (§9). No task is held.
  Tasks not yet dispatched follow it (§11), and work already done stands.

### Pick the size

The size sets how much process the change runs (§9). You suggest it; only
the human sets or changes it.

- A size the operator named in asking for the pod, such as "a trivial pod",
  is the size (§2a). Write it on the `- size:` line and suggest no other.

- A change is small unless its approved spec says another size. Write the
  size you suggest on the `- size:` line. State the size you suggest and the
  reason in one line under Open calls, and ask the human to confirm it or
  name another. The size stands as the human approves it or names another.
- The signs to suggest more than small: more than one repo, an interface or
  data-format change, well over about 3 requirements, a fault that would be
  costly or show late, a need for agent-class or live-class tests. They are
  signs for judgment, not a formula.
- A small change has about 3 requirements and one repo: a guide, not a cap.
  A low-risk change in one repo that needs more requirements may stay small,
  with Open calls saying it is over the guide, or you may suggest medium;
  neither refuses the spec.
- Suggest trivial only for a change to one repo with one or two
  requirements whose fault would be cheap and would show at once, such as a
  typo, a rename, a one-line fix or a doc edit.
- A spike is outside the gauge (§9).

### Human review and approval

Ask the human to read `Why` and `Scope` (is this the problem I meant?), then
`Requirements` (is "done" defined right, and does the case I care about most
have a scenario?), then `Open calls`. The test is whether the human would be
content if the pod built exactly this and nothing more.

- The human approves in any words. Record
  `- approved: <handle> <YYYY-MM-DDTHH:MMZ>` with the human's handle and the
  UTC time.
- An edit to `Requirements` after approval reopens approval for that edit
  only. Lead: hold the tasks that serve the edited requirements, let the
  work that does not depend on them carry on, and record
  `approval reopened for <Rn>[, <Rm>]; held T<a>[, T<b>]`.

## 4 Plan

You are the planner. Write `changes/<id>/plan.md` from
`templates/records/plan.md`. The plan covers all downstream work of the
change: build tasks, test tasks, reviews, verify and integrate, as a
dependency graph. Write it for an engineer who has never seen the code or the
spec. It holds the decisions they cannot make alone. A plan longer than the
code it describes has written the code instead.

- The plan's length goes by the change's size (§9). A trivial change's
  plan is a stub ("The stub plan", below), a small change's is terse ("The
  terse plan", below) and a medium change's is short; the spec author may
  write any of them. A large change's plan is
  full, with the risk and expensive-runs tables, by a fresh planner.
- For a large change you are a fresh agent that never saw the spec
  conversation. Your questions about the spec are the builder check: each is
  answered in the spec, decided and listed under Open calls, or sent to the
  human in one message, most important first.
- First check that every requirement has at least one scenario. If one has
  none, write no plan and return the spec to its author, saying exactly:
  `No plan written: <Rn> has no scenario. Returned to the spec author.`

### Plan sections

1. **Goal and approach** in two or three sentences.
2. **Interface contract:** the public surface the project-level tests drive:
   signatures with types, CLI flags, file formats, output fields, exact
   names. Builders build to it and testers test to it.
3. **Global constraints**, copied verbatim from the spec: its planning
   instructions, each with its id (§3), then units, tolerances, version
   floors, naming rules.
4. **File map:** per repo, the files to create or change, one responsibility
   each, following the repo's patterns.
5. **Tasks**, each in this form:

   ```markdown
   ### T3 VQLS backend
   - role: build
   - repo: qutil
   - after: [T1]
   - runs: local             # local | mesh
   - needs: any              # environment class, or any
   - serves: [R1]
   - risk: at risk: a wrong solve shows only in the converged solution
   - touches: qutil/linsolve/vqls.py, qutil/tests/test_vqls.py
   - consumes: LinearSolver protocol from T1
   - produces: VQLSSolver(ansatz: str, layers: int)
   - steps: failing test, watch it fail, minimal code, watch it pass, commit
   - done when: the unit tests in qutil/tests/test_vqls.py pass at the branch
     head (command and expected output given) and the review that covers it
     has no Critical or Important finding
   ```

   A build task is the smallest unit with its own test cycle that a
   reviewer could reject while approving its neighbor. Steps pin exact
   values and assertions. They give a function body only for an algorithm
   the signature and tests leave open. Each build task entry has
   `- risk: <at risk|small>: <reason>`. Each task takes its `runs` and
   `needs` from its role's entry in the placement (`pod.yaml`, §1): `local`
   gives `runs: local` and `needs: any`; a class gives `runs: mesh` and
   `needs: <class>`. A planning instruction that governs the task wins, as
   §11 rules: the task follows it in its `runs`, `needs` and `after`, and in
   how the tasks are split and run together.

   A medium or large plan has one doc task exactly when a requirement is
   user-visible; a trivial or small plan has none, and its build task's
   done-when covers the docs the change touches. A requirement is
   user-visible when it changes how a user installs, configures or runs the
   project, or what they see when they do. The doc task, `role: doc`, comes
   after every build task, and the whole-change review comes after it. Its
   `serves:` names the user-visible requirements, its `touches:` the user
   docs, and its `runs` and `needs` come from the placement, like any task.
   A doc task is done once it has reported; its docs close with the whole-change review.
6. **Test tasks:** first, except in a trivial change, the risk table, and
   for a medium or large change the expensive runs ("Risk and the tests it
   calls for", below). A small or trivial change then has one test task
   (§6, "One test task"), which also writes any suggestion tests and
   replacements the change needs. A medium or large change has the
   test-writing task, which writes the blind project-level tests of the
   requirements marked at risk (role test, `after: []`, so it starts at the
   go); a suggestions task (role test, after every build task), which runs
   only when the lead routes a builder's suggestion to the test agent (§6); and
   the verify run (role test, after every build and test task, with `needs:`
   naming the environment class the tests require), whole or in shards, each
   shard with its own `needs:`. A spec with entries under `supersedes` also
   gets a test task that writes their replacements in `changes/<id>/tests/`
   (in a small or trivial change, the one test task);
   verify gives the old tests `superseded by <key>`, and integrate moves
   them out of `tests/` (§7, §8).
7. **Review tasks**, by the change's size (§9). A trivial change has no
   review task: verify is its check. A small change has one review, the
   whole-change review, which reports Critical and Important findings
   only. A medium change has one review per wave
   of build tasks when it has more than one wave, and the whole-change
   review. A large change has one review per wave of build tasks, a review
   of each build task marked at risk, and the whole-change review. A build
   task is marked at risk when its entry has `- risk: at risk`. A wave is a
   group of build tasks the dependency summary runs together, and its
   review covers those of them not reviewed alone. A plan whose build tasks
   form one wave, at any size, has one review, the whole-change review. It
   covers every build task, those marked at risk included; its `after:`
   list names them, and it comes before verify. In a large change, a wave
   whose build tasks are all marked at risk has no wave review: their own
   reviews cover it. In a plan with a doc task, the whole-change review's
   `after:` list names it too.
8. **Integrate task:** role lead, after verify and the whole-change review;
   it lists the docs and open plans this change touches.
9. **Test map:** one row per scenario, with these columns, in this order:
   `| Scenario | Test | Class | Risk it covers | Expected (s) | Keep | Written by | Unit tests that also cover it |`.
   Keep is `keep` or `not kept: <reason>`. A scenario checked in a build
   task's done-when has Test `T<n> done-when`, Written by `T<n>`, and needs
   no test file. A regression test the plan names for a risk has a row
   whose Scenario cell is its key (`<change>/<value>`, §7) and whose Test
   cell is its test name.
10. **Dependency summary:** which tasks run in parallel, and the longest
    chain. Two tasks that touch a common file never run at the same time:
    make one `after` the other.

### The terse plan

A small change's plan is terse. It keeps these sections, with the plan
template's section numbers: 1 Goal and approach, in a sentence or two; 2
Interface contract, only where the tests drive a public surface; 5 Tasks,
its one build task with its done-when; 6 Test tasks, the risk table, one
row per requirement, and the one test task, with no expensive-runs table;
7 Review tasks, the whole-change review; 8 Integrate task; 9 Test map, a
row for every scenario; and Self-review, filled in with no unchecked
item. It leaves out 4 File map, 10 Dependency summary and Questions for
the spec, and 3 Global constraints unless the spec has planning
instructions, which section 3 then holds alone. The operator does not skim
it. The `swe-pod` skill reads it by the rules every plan shares: it is
planned once its Self-review is filled in, its tasks are its entries in
sections 5 to 8, and its test map is section 9.

### The stub plan

A trivial change's plan is a stub, written by the spec author. It keeps: 1
Goal and approach, in one sentence; 5 Tasks, its one build task, whose
done-when checks every scenario; 6 Test tasks, the one test task, which
runs verify only; 8 Integrate task; 9 Test map, a row for every scenario,
each `T<n> done-when` or a unit test the build task writes; and
Self-review, and 3 Global constraints, holding the planning instructions
alone, when the spec has any. It has no risk table, no review task and no
other section. The
operator does not skim it, and the `swe-pod` skill reads it by the rules
every plan shares.

### Risk and the tests it calls for

Every test the plan lists names the risk it covers, and the plan lists no
test without one.

- **Risk table.** In every plan but a trivial change's, section 6 opens
  with a risk table, one row per requirement. The plan marks each
  requirement `at risk` or `small`, with its reason, where the human sees
  it: at the skim for a large change, and in the plan itself for a small or
  medium one. A
  requirement is at risk when a fault in it would be costly or would show
  only late, such as a fix for a reported defect seen only in a live
  session, or a rule that decides whether a change is verified; otherwise
  it is small. A trivial change's plan has no risk table: it has no blind
  tests.

  ```
  | Requirement | Risk | Reason |
  |---|---|---|
  | R<n> | <at risk|small> | <the reason> |
  ```

- **Independent tests.** The plan's risk table picks the requirements
  that get blind tests; a trivial change has none. At every size, a test
  agent runs verify. A requirement the plan marks at risk gets blind
  project-level tests, written by a test agent that never read the build; a
  requirement not at risk gets none beyond its builder's tests, which the
  review checks against its scenarios, and which verify reruns. A part of the
  change with small risk gets no test
  beyond its builder's own and the repo's unit suite, unless the plan names
  a further risk that test covers. A test planned for a requirement at risk
  names the part of that risk it covers. A builder's test is a unit test
  or, in a repo with no unit suite, a check in the build task's done-when.
  A plan that marks no requirement at risk has no blind tests: a medium or
  large one has no test-writing task, and a small one's test task runs
  verify only.
- **Expensive runs.** The plan gives each agent-class or live-class run it
  lists its wall time in s, its spend in USD and the caps the budget policy
  asks for, with the totals of those estimates; a script-class check gives
  its expected run time only. Cost classes are those of §7. An estimate is
  not a quota. The lead asks the operator only about an agent-class or
  live-class run the plan does not list, or one past twice the estimate
  (§11). A trivial or small change's plan has no expensive-runs table, so
  the lead asks before any agent-class or live-class run it makes. A medium or
  large
  change's section 6 gives every agent-class or live-class run the plan
  lists in this table, with a Total row:

  ```
  | Run | Class | Task | Runs | Wall time (s) | Spend (USD) | Caps |
  |---|---|---|---|---|---|---|
  | <run> | <agent|live> | T<n> | <k> | <s> | <USD> | <caps> |
  | Total | | | <k> | <s> | <USD> | |
  ```

- **Live and heavy tests.** The plan lists a live-class test, or a test
  that is heavy by the 60 s fence (§11), only to reproduce a reported
  defect and confirm its fix: one run at base and one at the branch head,
  each with its reason; or where it gives the reason no cheaper check can
  show the behavior. Where a script-class check can show the behavior, its
  test is script class, and the plan lists no agent-class or live-class run
  for it.
- **Which tests are kept.** A scenario test of a lasting requirement is
  kept; a suggestion test only when it guards a boundary no kept test
  covers; a test of a one-time event, such as a migration, is not, and nor
  is a builder's done-when check, which verify reruns but integrate does
  not promote (§8).

### Parallel tasks and shards

- Plan for parallel work. Two tasks with no dependency between them run in
  parallel by default. Put in a task's `after` list only the tasks whose
  output it needs or that touch a file it touches.
- A task whose work divides may be sharded: split into shards that several
  holders of its role run in parallel, local and remote together. Builders
  take independent files; testers each run part of the suite.
- Name the shards. Each shard is a task entry of its own, `### T<n>a
  <title>`, `### T<n>b <title>`, with its own `runs:`, `needs:` and
  `touches:`. Fields the shards share go once, under a heading that opens
  with all their ids, such as `### T<n>a and T<n>b <title>`.
- Say how the work divides: the files each build shard touches, never a
  file another shard touches; or the tests, unit suites and quality checks
  each test shard runs, or the rule the lead follows to split them at
  dispatch. Between them, the shards of a verify run everything verify must
  give a result for (§7).
- Each shard takes its `runs` and `needs` from the placement, like any
  task, unless a planning instruction governs it.

Then come the plan's last two sections, `Self-review` and `Questions for the
spec`; a terse or stub plan has the first only. Sort each question as (a)
answered,
(b) minor, with the default planned, or (c) for the human.

### Self-review

Before handing over, check: every requirement maps to a build task; every
scenario maps to a test; no step says "TBD", "handle edge cases" or "add
tests"; names and types agree across tasks; every task has role, after, runs
and done-when; every planned test names the risk it covers; every agent- and
live-class run has its wall time, spend and caps, with the totals; a live or
heavy test is listed only to reproduce a reported defect and confirm its
fix, or with the reason no cheaper check can show the behavior; the reviews
follow item 7 for the change's size; a medium or large plan has a doc task
exactly when a requirement is user-visible, and a trivial or small plan has
none; every planning instruction of the
spec is in section 3, verbatim and by id, and every task it governs follows
it; a terse or stub plan has the sections
"The terse plan" or "The stub plan" keeps and no other. An item that does not
apply is
checked and says why, such as `: there is none`. The self-review fails on
any planned test that names no risk. Fill in the self-review section with
the result.

### The go

For a large change the human skims the plan before any dispatch: every
task traces to a requirement, nothing reaches outside the approved scope,
no task hides the real decisions, and each risk mark and estimate gives its
reason. When the human says the plan is skimmed, the lead records
`plan skimmed by <handle>`; then the human says go. Lead: given "go" on a
large change whose ledger has no `plan skimmed by <handle>` line, dispatch
nothing and say, exactly:
`Not dispatched: the plan at changes/<id>/plan.md awaits the operator's skim.`

For a trivial, small or medium change, approving the spec is the go, with
no plan skim.

## 5 Build

**Lead.** For each build task, write a brief from
`templates/records/brief.md` at `changes/<id>/tasks/T<n>-brief.md`, dispatch
a fresh builder (§11), and record the base commit in the dispatch line. The
brief holds the plan entry verbatim, the text of the requirements and
scenarios the task serves, copied from the spec, the interfaces it touches,
the global constraints, the space's standards that bear on it (§12), any
ruling that bears on it, the commit set to start from, by sha, and where the
result goes. In a change with a doc task, a build brief says so. It is
self-contained (§11).

**Builder.** You work from your brief.

- Ask first if anything in your brief is unclear. If the answer would change
  the result, return NEEDS_CONTEXT with the question rather than guess.
- Work each step test first: write the failing test, watch it fail, write
  the minimal code, watch it pass. Run the repo's full unit suite once
  before reporting.
- A builder's test is a unit test or, in a repo with no unit suite, a check
  in the build task's done-when. Such a check is one command with its
  expected output, red at base and green at the head, and verify reruns it.
- White-box tests are unit tests. Anything that depends on internals, such
  as an internal routine's convergence order or a branch the public surface
  cannot reach, you test in the code repo, in the same task.
- In a change with a doc task, write only the reference docs that sit with
  the code (API docs, docstrings and `--help` text), and leave the
  user-facing docs to the writer; in a change without one, update the docs
  your change touches.
- Commit to the change's one branch, `change/<id>`, with trailers
  `Change: <id>` and `Task: T<n>`. Stage and commit only your task's files,
  by path, since other builders may share the branch. Rebase on the branch
  before pushing, and push only to it. Never create a branch. A rebase
  conflict means the plan's independence claim was wrong: stop and report
  BLOCKED.
- Never write or edit a project-level test or the spec. If you believe a
  project-level test is wrong, leave it unchanged, report
  DONE_WITH_CONCERNS, and put this line in `## Concerns`:
  `Disputed test: <test name>; spec clause: <clause>`. The lead routes it
  (§7).
- No agent changes a size. If you see the change outgrow its size, such as
  a second repo it must change, say so in one line in your report's
  `## Concerns`, and add no step the size does not call for (§9).
- Return a report from `templates/records/report.md`, at
  `changes/<id>/tasks/T<n>-report.md`: what you did, the files, red and
  green output for each test, your concerns, any test suggestions (§6), and
  a status of DONE, DONE_WITH_CONCERNS, BLOCKED or NEEDS_CONTEXT.

**Lead.** Check that the commits exist and the report holds the test output.
A report is a claim; output and diffs are evidence. Record the result as:

```
T<n> <DONE|DONE_WITH_CONCERNS|BLOCKED|NEEDS_CONTEXT>[, <repo> <sha7>..<sha7>][, unit <p>/<n> pass]
```

**Docs.** A medium or large change with a user-visible requirement has one
doc task (§4), run by a tech writer: a fresh agent that wrote none of the
code. Its role definition is `agents/swe-doc.md`.

**Lead.** For the doc task, write its brief from
`templates/records/doc-brief.md`, and quote under its `## Standards` every
entry of the space's `standards.md` with `area: docs`; the writer follows
those entries over its default tone where the two differ. Its `## Inputs`
give the spec's path, each repo and its branch head, and the user-visible
requirements, and no builder report or brief. Dispatch it once every build
task has reported (§11, "Ordering"), and record its result as a build
task's.

**Writer.** You bring the user-facing docs (a user manual, installation
instructions, the guide parts of a README) in line with the spec, on
`change/<id>`.

- Read the approved spec, the existing user docs and the code at the branch
  head. Never read the builders' reports or briefs.
- First find the user docs in each repo your brief names, and list each one
  by path under `## Docs found`, or `none found in <repo>`, before you edit
  any.
- With no user manual, report the absence under `## Not created` and create
  none in a medium change; in a large change, create one, with an
  installation section and one section per user-visible requirement.
- Edit only the docs you listed, to these tone rules (`agents/swe-doc.md`,
  `## Tone`):
  - Each passage says what the reader does next.
  - One idea per sentence.
  - An example in place of a paragraph: a command and its output, not a
    description of them.
  - Units on every number.
  - The spec's reasons linked, not restated.
  - No marketing words and no exclamation marks.
  - Only the sections the change touches are edited.
  - The existing voice is kept: its person, tense and heading style.
  - A large change's manual covers more and is no wordier.
  - A space docs standard (an entry of `standards.md` with `area: docs`)
    wins where it differs from these rules; the brief quotes it under
    `## Standards`.
- Commit and push as a builder does, with trailers `Change: <id>` and
  `Task: T<n>`. Return a report from `templates/records/report.md` whose
  first sections are `## Docs found`, `## Edited`, `## Created` and
  `## Not created`, then `## Status`, `## Files` and `## Concerns`.

**Reviews.** The reviews go by the change's size (§4, §9). A trivial
change has no review: verify is its check. A small change has one review,
the whole-change review, which reports Critical and Important findings
only. A medium change has one review per
wave of build tasks when it has more than one wave, and the whole-change
review. A large change has one review per wave of build tasks, a review of
each build task marked at risk, and the whole-change review. Dispatch a
wave's review once every build task it covers has reported, and an at-risk
task's own review once that task reports. A plan whose build tasks form one
wave, at any size, has one review, the whole-change review. It covers every
build task, those marked at risk included, and is then their review (§7).
In a large change, a wave whose build tasks are all marked at risk has no
wave review: their own reviews cover it. Record the review that covers a
build task under that task's number, one line per build task it covers, as
`T<n> review: <spec ok|spec issues>; <k> <Severity> [<repo>/<path>:<line>]`.

**Reviewer.** You are a fresh agent. You get the briefs, the reports and
the diffs from base to head of the build tasks your review covers, never a
builder's session. Where other builders commit to the same branch, a task's
diff is its own commits, found by its `Task: T<n>` trailer. Write
`changes/<id>/tasks/T<n>-review.md` from `templates/records/review.md`,
under your review's own task number.

- Return spec compliance (missing, extra, misread) and quality (structure,
  error handling, whether the tests check real behavior).
- For each scenario of a requirement not at risk, the review checks that
  its builder's test exercises it, and records an Important finding where
  one does not.
- Mark each finding Critical, Important or Minor, with file and line:
  `- <Critical|Important|Minor> <repo>/<path>:<line> <text>`. In a small
  change, report Critical and Important findings only and leave out
  anything Minor: a small change fixes no Minor finding, so reporting one
  costs a ruling and buys nothing.
- Trust the diff over the report. Change nothing you review.

**Fix loop.** Only Critical and Important findings start a fix round, and a
fix round carries only those. Minor findings never start one: they are fixed
in the whole-change fix wave or parked by a ruling, and listed in the final
report (§7, §8); a small change's review reports none. In a trivial change,
which has no review, findings come only from verify failures. A task gets at
most its size's cap of fix rounds: 2 for a
trivial or small change, 3 for a medium or large one (§9).

- Every round goes to the same builder, or to the writer for a finding on
  its docs (in CAS, a new session of that role, §11), and ends with a
  review of the fix diff only. In a trivial change, and for a fix routed
  from a verify failure in a small one, the round ends with verify run
  again instead.
- Lead: record each round as
  `T<n> fix round <r>/<cap>: <a> addressed, <o> open, <sha7>..<sha7>`, with
  `<cap>` the cap of the change's size.
- At the cap, start no further round. Rule on each open finding in a
  `Ruling:` line (§13) that begins `Ruling: T<n> open findings`, so the
  finding reaches the final report. A task that needs more rounds than its
  cap means the spec was not understood: go back to the spec rather than
  fix again. Where an open finding comes from a requirement the builder and
  the reviewer read two ways, send the spec author a proposed edit to that
  requirement. Approval reopens for that edit only, and the tasks that serve
  it are held until the human approves it (§3):
  `approval reopened for <Rn>; held T<a>`.
- A review whose open findings are all Minor starts no fix round. The same
  holds for a fix round's re-review.

**Models.** Every role, task and fix round runs on Opus, at every size, and
never on a lesser model to save cost. Each role definition says
`model: opus`, so every agent the lead starts runs on Opus, whatever model
the session that starts it runs on. The lead is the operator's own session,
which no file pins; the operator starts it on Opus. Independence between
agents comes from a fresh session or another node (§10).

## 6 Project-level tests

You are the test agent writing the change's blind project-level tests (§4,
§9). The plan's risk table picks the requirements that get blind tests; a
trivial change has none. At every size, a test agent runs verify (§7), and
it is neither the spec author nor a builder. In a small or trivial change
one test agent does all of it, in one task ("One test task", below).
Write the tests from the spec, the interface contract, the global
constraints and the test map. Do not read implementation bodies, diffs,
builder reports or build-task steps. Once code exists you may use its
public surface, such as `--help` output or signatures.

**Lead.** Write the test-writing brief from
`templates/records/test-brief.md`. It carries only what this section allows:
the test task's own entry, the spec's path, the space's test standards
(§12), and the interface contract, global constraints and test map copied
from the plan, with the commit sets to start from, and under its global
constraints the plan's rows for the expensive runs the task makes. A plan
with no global constraints section gets a brief whose section says
`none in the plan; the spec is the source`. Its task entry covers the
scenarios of the requirements the plan marks at risk, and no others. It
never holds an implementation body, a diff, a builder report or a
build-task step.

**Test agent:**

- Write at least one test per scenario your task entry covers, as the test
  map gives them, named with the scenario id, such as
  `test_R1_S1_converges_subsonic`. Each names the part of the risk it
  covers.
- Take expected values from outside the code under test: literals,
  hand-checked fixtures, analytical or manufactured solutions, published
  references.
- Test through the public surface against the real system. Mock only what
  is slow or external.
- Before writing a test, name the change in behavior that would make it
  fail. A test only an intentional decision could fail, such as a message's
  wording, is a change detector; test the behavior instead.
- Give numbers units and tolerances. Each test declares its cost class, its
  `expected_s:` (its expected run time in s) and its
  `deliverables: [<repo>:<path>[ as <name>], ...]` (what it reads). Cost
  classes are those of §7; a test over 60 s is marked heavy (§11).
- Put tests in `changes/<id>/tests/`. They stay there until integrate moves
  the kept ones into `tests/`. Never put them in a code repo.

**Watch them fail.** Run the new tests at the base commit set first. A test
for added or changed behavior must fail there, for the stated reason. Record
each result as `T<n> at base: <test name> <fail|pass> (<reason>)[, ...]`.
Lead: if such a test passes at base, return it to the test agent and record
`T<n> returned to test: <test name> passed at base`. A run that ends as a
harness error is no result at base; it follows the harness-error rule (§7).

### One test task

A small or trivial change has one test task, and so one test agent, for all
its test work. It runs after the build task and, in a small change, after
the whole-change review closes, so verify runs once at the reviewed code.
Its brief is the test-writing brief, and its `## Task` lists, in order:

1. the blind tests to write, of the requirements the plan marks at risk;
2. the builders' suggestions the lead routed to it (§6, below), each with
   its "for the tester" part only, and the replacements of a spec with
   `supersedes`;
3. verify, at the commit set under test (§7).

It writes steps 1 and 2 blind, by the rule above: it reads no implementation
body, diff, builder report or build-task step, though the build exists. It
runs each new test at the base commit set and records each result there,
then runs verify and writes the evidence. With nothing to write in steps 1
and 2, as in every trivial change, the task runs verify only. A verify that
runs again after a fix is a new dispatch of the same task, in verify mode
only.

### Test suggestions from builders

A builder sees where the code is fragile: a near-singular input, a boundary,
a branch only some inputs reach. A test written from the spec alone cannot
see that, so a builder's report may carry suggestions. The test agent learns
where to look from the builder, never what the answer is.

**Builder.** Give each suggestion an id `T<n>.TS<k>` and two parts:

```markdown
### T3.TS1 High CFL near the stability limit
- for the tester: R1 is at risk on the reference case at nelem 5 with the CFL
  number raised to 0.9; the solve may stall above the 1e-3 error bound
  without reporting an error
- for the reviewer: qutil/linsolve/vqls.py:120-148, where the cost function
  flattens as the condition number grows
```

- Write the "for the tester" part in spec terms: the requirement or scenario
  at risk, the input, and the failure you expect. It holds no code, no diff,
  and no expected value the code computed.
- Write the "for the reviewer" part as a code location.

**Lead.** Triage each suggestion by risk. The lead routes a suggestion to
the test agent only when it covers a risk no planned test covers, naming
that risk; a suggestion whose input and failure a planned test already
exercises is declined, naming the test that covers it, and nothing of it
reaches the test agent. Route each suggestion and record where it went, as
`T<n>.TS<k> -> test: covers <risk>` or `T<n>.TS<k> -> <spec|builder>`:

| Suggestion | Goes to | Outcome |
|---|---|---|
| Behavior the spec covers, with a risk no planned test covers | the test agent, with the "for the tester" part only, which names the risk it covers | a project-level test whose expected value comes from the spec; or declined, with a reason |
| Behavior the spec covers, with a risk a planned test already covers | nowhere: the lead declines it | `declined: covered by <test name>` |
| Behavior the spec does not state | the spec author, as a proposed scenario | approved by the human and then tested; or dropped |
| Internal only, nothing observable | back to the builder | a unit test in the code repo |

- If a "for the tester" part gives an expected value the code computed,
  return it to the builder to restate, send nothing to the test agent, and
  record `T<n>.TS<k> returned to builder: carries a computed value`.
- Send the "for the reviewer" part to the review that covers the task and to
  the whole-change review, which check that the builder's unit tests cover
  it. The test agent never sees it.
- Record each outcome as:

  ```
  T<n>.TS<k> outcome: <tested <test name>|proposed as scenario|unit-tested|declined: <reason>|dropped>
  ```

  A suggestion the lead declines because a planned test covers it is
  `T<n>.TS<k> outcome: declined: covered by <test name>`. The final report
  lists every suggestion and its outcome (§8).

## 7 Verify

You are the test agent running verify, at every size, and neither the spec
author nor a builder. When the build tasks are done, or at a checkpoint the
lead picks, run at the commit set and in the environment class the task
names:

- the change's own project-level tests, and the build tasks' done-when
  checks that the test map names as `T<n> done-when`;
- the regression tests its selection picks (Selection, below);
- each affected repo's unit tests;
- every quality check in the spec's Quality section.

Verify runs, besides the change's own tests, unit suites and declared
quality checks, only the regression tests its selection picks. A repo in
`pod.yaml` that the spec does not name is used at its pin.

Return an evidence record, `changes/<id>/evidence/<YYYYMMDDTHHMMZ>.md`, from
`templates/records/evidence.md`:

```yaml
---
id: ev-20261102T1412Z
change: add-vqls-backend
commit_set: {space: 5c02e1a, qutil: 77b01d4, fvm: 3f9c2ab}
env: linux-server
actor: <handle>/test
selection: targeted
touched: [qutil:linsolve/vqls.py, qutil:tests/test_vqls.py]
scenarios: {R1.S1: pass, R1.S2: fail, add-solver-api/R2.S1: pass, add-solver-api/R3.S1: not-selected}
unit: {qutil: pass, fvm: pass}
quality: {Q1: pass}
wall_time_s: 212
---
Failure output for R1.S2; pointers to logs, never the logs themselves.
```

- `commit_set` names every repo in `pod.yaml`. `env` is an environment
  class. `wall_time_s` is the run's wall time in s.
- `selection:` and `touched:` state the selection rule (Selection, below),
  and `harness:` the harness a rerun used (Harness errors, below).
- Give a result for every scenario, every unit suite and every declared
  quality check, and for every regression test. A regression test is a
  `test_*.md` directly in `tests/`, or directly in a folder
  `tests/<change>/` for which `changes/archive/<yyyy-mm-dd>-<change>/`
  exists. Nothing deeper is one: fixture data such as
  `tests/<change>/fixtures/` holds none. Give its result under its key,
  `<change>/<value>`, the key the `swe-pod` skill reads:
  - `<change>`: for a test in `tests/<change>/`, that folder's name. For a
    test directly in `tests/`, the archived change whose plan test map has
    a row with its test name (its file name without `.md`), else the one
    whose final report's `## Scenarios` table has such a row; where several
    do, the one whose archive folder name sorts last. With neither, the
    change of a `scenario:` value that is one id written `<change>/<value>`.
  - `<value>`: the scenario id in that change's row, from its archived plan
    test map, else from its archived final report. With no such row, the
    test's `scenario:` front-matter value, less any `<change>/` part, when
    that value is exactly one id. When it is not (it lists several ids, or
    the test has none), the id its file name carries:
    `test_R<n>_S<m>_<slug>` gives `R<n>.S<m>`, `test_I<n>_<slug>` gives
    `I<n>` and `test_T<n>_TS<k>_<slug>` gives `T<n>.TS<k>`. So each test
    has at most one key.
  - Put `<change>/R<n>.S<m>` under `scenarios:`, `<change>/I<n>` under
    `x-checks:` and `<change>/T<n>.TS<k>` under `x-suggestions:`. A test
    with no key still counts: name it in the body as having none.
- A repo with no unit tests is `none-present`. A spec with no Quality
  section gets `quality: none-declared`, and you run no quality check. A
  `not-run (cap <n> s)` result names its cap.
- Put failure summaries in the body. Logs appear only as pointers:
  space-relative paths or URLs, never a machine path.
- A change is not verified while its latest evidence is not green by the
  green rule (below).

### Selection

The evidence states verify's selection rule in two front-matter keys:

- `selection: targeted`, the default, or `selection: full`. A full
  regression, `selection: full`, runs only on the operator's word. A record
  with no `selection:` key is read as `full`.
- `touched: [<repo>:<path>, ...]` lists every file the change's diff from
  base to head changes, in each repo of the spec's `repos:`.

Under `selection: targeted`, a regression test is picked when either holds:

- it is script class and one of its deliverable paths (less any
  ` as <name>`) is a `touched` path of the same repo, or a folder that holds
  one;
- it is agent or live class and the plan's test map has a row whose Test
  cell is its test name (the plan names it for a risk).

Under `selection: full`, every regression test is picked. Tests in another
project's space are never picked. Where a code repo can be read, the picks
follow its diff from the go line's base to the branch head, and a record
whose `touched` leaves out a file of that diff is not green; where it cannot
(a fixture's placeholder remote), they follow `touched`. Verify runs every
picked test and gives every other regression test `not-selected`; it starts
no session for a test it does not pick.

### Cost classes

Every test has one of three cost classes: `script` (starts no agent session:
inspection checks, scripts, unit suites), `agent` (starts an agent session),
`live` (drives an interactive session or a running node). A test's cost
class is its front-matter `class:` value when it has one. Else it comes from
`mode:`: `inspect` or `script` is script class; a mode that begins `agent`
or `desk` is agent class; a mode that begins `live` is live class. A test
with neither is live class, and the evidence names it under
`## Undeclared cost class`. A test needs no edit to have a class: one with a
`mode:` has it already.

### Results and the green rule

A result is one of `pass`, `fail`, `not-run (cap <n> s)`, `harness-error`,
`not-selected` or `superseded by <key>`, where `<key>` is a result key of
this change in the same record (`R1.S1`, `I1`).

The latest evidence is green when every result verify must give is a pass,
with two results that are no bar:

- `not-selected`, when the record's `selection:` is `targeted` and the test
  is not picked (Selection, above);
- `superseded by <key>`, when `<key>` holds `pass` in the same record and
  the spec's `supersedes` lists the superseded test's requirement:
  `<change>/R<n>` for a test keyed `<change>/R<n>.S<m>`, and for a test
  keyed `<change>/I<n>` or `<change>/T<n>.TS<k>`, any requirement
  `<change>/R<n>`.

Every other result is a bar: `fail`, `not-run`, `harness-error`, a missing
result, a `not-selected` test that the selection picks, and a
`superseded by` result that lacks either condition. The two results that can
be no bar are regression-test results: on a scenario of the spec, a unit
suite, a quality check or a test in `changes/<id>/tests/`, either one is a
bar. A sharded verify applies the same rule over its shards' latest records
together (Sharded verify, below).

### Harness errors

A run that starts an agent session is aborted 120 s after launch when its
session has not reached the test's first step, and ends as `harness-error`,
naming where it stopped, with no pass or fail for its tests. The abort is a
mechanism that stops a stuck run, not a time limit on the test. A rerun
after a harness fix that changes no expected value needs no ask; the
evidence gives `harness: <space sha7>`, the space commit holding the harness
the run used. After a third harness error in one task, the task stops and
reports BLOCKED to the lead. Lead: record each one as
`T<n> harness error: <test name>, attempt <k>/3, stopped at <where>`.

### Failures and the whole-change review

**Lead.** Route each failure:

| Failure | Goes to | Carrying |
|---|---|---|
| Test agrees with the spec, code does not | a builder, as a fix task | scenario id, failing output |
| A builder says the test is wrong | the test agent, who re-derives the expectation from the spec and fixes the test or keeps it with a reason | the spec clause |
| Spec ambiguous, intent settles it | the lead, as a ruling | the clause and the reading chosen |
| Spec ambiguous or wrong, only the human can say | the human, through the spec author | a proposed edit to the spec |
| Flaky or environmental | the test agent, debugging per §13 | the runs that disagree |
| A harness error | the test agent, who fixes the harness and reruns, at most three attempts in the task | where the session stopped |

**Whole-change review.** Dispatch a fresh reviewer. In a plan whose build
tasks form one wave, as a small change's one build task does, it is the one
review: dispatch it once those build tasks report, and the doc task when
there is one, before verify, and it is their review too (§5). Otherwise
dispatch it after the first green run (for a sharded verify, the first
time its shards' records are green together, below). It reviews the whole
change: the spec, the plan, every repo's diff,
the latest evidence when there is one, and the ledger's deferred minors and
rulings. It checks completeness (every requirement has code and a test that
covers it), correctness (the code does what the spec means, edge cases
included) and coherence (the plan's decisions show in the code), and that
each builder's test of a requirement not at risk exercises its scenario
(§5). In a change with a doc task, the whole-change review also reviews the
writer's docs, against the spec and the writer's tone rules, or the docs
standard the doc brief quotes where the two differ. A trivial change has no
whole-change review. It uses the review format of
§5, under its
own task number.

For a small change, the whole-change review is its one review, and its
findings run the fix loop of §5: it reports only Critical and Important
findings, each starts a fix round, every round goes to the same builder,
and the cap is 2 rounds. It reports no Minor finding, so none is parked and
no fix wave runs. For a medium or large change, the whole-change fix
wave runs only when the whole-change review has a Critical or Important
finding, and then also takes the batched Minor findings; with none, they are
parked by one ruling and listed in the final report. The fix wave goes to
one builder, then one re-review, and its rounds count toward the cap of 3.
At either cap the lead rules on each open finding in a line that begins
`Ruling: T<n> open findings`. In a plan whose build tasks form one wave, a
fix that lands after the whole-change review, such as one routed from a
verify failure, gets a review of its fix diff only; in a small change it
gets none, and verify running again is its check.

### Sharded verify

When the plan shards verify (§4), each shard is a verify run of its own. A
test agent runs only the tests, unit suites and quality checks its shard's
brief lists, and returns one evidence record for the shard:

- named for the shard,
  `changes/<id>/evidence/<YYYYMMDDTHHMMZ>-<shard id>.md`, with
  `id: ev-<YYYYMMDDTHHMMZ>-<shard id>`;
- with two more keys: `shard: <shard id>`, and `tests: [<test name>, ...]`,
  the tests that record ran;
- with results only for what the shard ran.

The lead starts every shard at one commit set (§11). The current commit set
is each code branch's head now (a repo the spec does not name, at its pin),
with the shards' space commit: the commit that filed the last of the latest
shard briefs. A shard's latest record is at the current commit set when each
code repo's sha in it is that repo's current one, its space commit is the
shards' space commit, and neither `changes/<id>/tests/` nor `tests/` has
changed since that commit. Otherwise it is out of date: a repo moved, it ran
at another space commit, or `changes/<id>/tests/` or `tests/` changed after
that commit. Take each shard's latest record. The records are green
together only when all three hold:

- every one of them is at the current commit set;
- none of them gives a result that is a bar by the green rule (above), with
  each `superseded by <key>` result's `<key>` looked for in all of them;
- together they give a pass for every scenario, unit suite, declared
  quality check and test of the change, and for every regression test a
  pass or a result that is no bar.

The change is verified only when they are green together and the
whole-change review has no open Critical or Important finding. A shard with
no record yet leaves the change unverified.

While a shard is out of date, the change is not verified; the shard runs
again at the current commit set. Lead:

- If the commit set has moved since the shards' space commit, through a
  branch head or the tests, write every shard's brief again. Its
  `## Start from` names the new commit set under test, so its text changes.
  Dispatch every shard again as §11 says, at the new shards' space commit.
- If the commit set has not moved, dispatch a shard again from its brief,
  at the same shards' space commit. That covers a shard whose record names
  another commit set, and a shard whose run failed for a flaky or
  environmental reason.
- A shard that failed on the code or on a test runs again only once the
  fix lands, routed as the table above says. The fix moves the commit set,
  so every shard runs again.

## 8 Integrate

You are the lead, with the human. Never integrate on evidence older than the
space's current pins and `tests/`.

1. **Fresh evidence.** If `tests/` or any pin in `pod.yaml` moved since the
   latest evidence, a build task rebases each affected change branch onto
   the new `main`, and verify runs again, before any merge.
2. **Reconcile.** The spec must describe what the code does. If the code
   drifted, fix the code. If the spec was wrong and the human agrees, amend
   it; the amendment needs approval.
3. **Final report**, in chat and as `changes/<id>/report.md`, from
   `templates/records/final-report.md`: a table of scenario, test, result
   and evidence id; then every ruling made on the human's behalf with its
   cost if wrong (the list is exhaustive: every `Ruling:` line in the
   ledger); then deferred minors, each fixed in the whole-change fix wave
   or parked by a ruling; every test suggestion and its outcome; open
   questions, with each doc task's `## Not created` entries; each repo's
   branch and head; then the test cost, the tests
   kept, and the costly regression tests not run.
   - The final report's `## Test cost` gives the plan's estimate beside the
     actual wall time in s and spend in USD of the expensive runs, with the
     ratio of actual to estimate, rounded to 0.1, the total test wall time
     in s, and the counts of test agents, review agents, fix rounds and
     asks to the operator about tests. Spend that no one estimated or no one
     knows is unknown, never 0 USD: the cell gives the known sum and
     `unknown for <k> of <n> runs`, or `unknown` with none known.
   - `## Tests kept` lists each test kept, not kept or moved out, with its
     reason.
   - `## Costly regression tests not run` lists each agent-class or
     live-class regression test not run since its last pass, so the human
     can call a full regression (§7).
4. **Merge**, only on the human's word: merge each `change/<id>` and delete
   it, open a pull request, or keep the branch. Repos merge in `depends`
   order. Discard work only when the human asks in so many words, after you
   confirm.
5. **Update**, after the merge, in one space commit, so the space's
   `tests/` holds only tests of lasting behavior that is still required:
   - Promote only the change's tests the plan's test map marks `keep`: they
     move, with the fixtures they use, from `changes/<id>/tests/` into
     `tests/<id>/`, and the others stay in the change's folder, which moves
     to its archive folder below. Each kept test gives its cost class, its
     expected run time in s and the deliverables it reads (§7); one that
     does not goes back to the test agent before the move.
   - Move out of `tests/`, into the archive folder of the change that wrote
     them, under `superseded-tests/`, the tests and fixtures of each
     requirement the spec supersedes, and each test the change made stale
     that no test task updated (one that fails only because the change
     removed what it relies on), so no test left in `tests/` is known to
     fail.
   - Advance every affected pin, mark `integrated:` on the spec, and move
     the folder to `changes/archive/<yyyy-mm-dd>-<id>/`.

   The librarian makes that commit in its integrate mode (agent-mesh
   `skills/space-librarian/SKILL.md`, section 3): the moves are its
   renames, the tests' moves first and the folder's last, and each edited or
   new file is a record, named by its path after the moves. Docs that ship
   with the code are
   updated by a build task, and in a change with a doc task the user-facing
   docs by the writer, before the merge; project docs in the space
   (README, decisions) are updated by you here. Give each open plan that
   depended on this change a ledger line naming what moved.
6. **Prune** what can be regenerated, such as diff files made for review.

## 9 Sizes

Every change has a size, which sets how much process it runs. The sizes
small, medium and large are one gauge, with small the default; a spike is
outside it. Every size starts with a spec, and the size is picked when the
spec is written (§3):

| Size | When | Spec | Plan | Blind tests | Test agents | Tech writer | Reviews | Fix rounds | Human gates |
|---|---|---|---|---|---|---|---|---|---|
| trivial (on the operator's word) | one repo, one or two requirements, a fault cheap and seen at once: a typo, a rename, a one-line fix, a doc edit | Why, Requirements, Open calls, and planning instructions when given | stub, by the spec author | none | one, verify only | none | none | 2 | spec approval (also the go), merge |
| small (default) | one intent, about 3 requirements, one repo, low risk | short | terse, with the risk table; the spec author may write it | requirements the plan marks at risk | one, which writes them and runs verify | none | the whole-change review, Critical and Important findings only | 2 | spec approval (also the go), merge |
| medium | several requirements, or one repo with moderate risk | full | short, with the risk table; the spec author may write it | requirements the plan marks at risk | a test-writing task, verify, and a suggestions task when one is routed | one doc task when the spec changes what a user sees; reports a missing manual | one per wave when there is more than one wave, and the whole-change review | 3 | spec approval (also the go), merge |
| large | several repos, an interface or data-format change, anything costly to get wrong | full | full, by a fresh planner, with the risk and expensive-runs tables | requirements the plan marks at risk | as medium | as medium, and creates a missing manual | one per wave, one per build task marked at risk, and the whole-change review | 3 | spec approval, plan skim, merge |
| spike | building something throwaway is the fastest way to learn | the question and what would answer it | none | none | none | none | none | none | none |

The plan is a stub, terse, short or full as §4 says; the fix rounds are the cap
per
task (§5).

- A change is small unless its approved spec says another size. Trivial
  is below the default: the spec author may suggest it, and a change is
  trivial only when the operator confirms it. The spec
  author states the size it suggests and the reason in Open calls and asks
  the operator to confirm or name another (§3). The signs to suggest more
  than small: more than one repo, an interface or data-format change, well
  over about 3 requirements (a guide, not a cap), a fault that would be
  costly or show late, a need for agent-class or live-class tests.
- No agent changes a size. An agent that sees the change outgrow its size
  says so in one line to the lead, who tells the operator. On the
  operator's word the spec's size line is amended. Approval reopens for the
  amendment only, and the operator's word that names the new size is its
  approval: no task is held, and no `approval reopened` line is written,
  since a size line is not a requirement. The steps the new size adds are
  made from there, work already done stands, and the ledger records
  `size <old> -> <new> by <handle>`. Stepping down drops the steps not yet
  made and keeps filed records.
- Legacy names: a spec archived before `swe-pod-process@3` reads
  `size: small` as medium and `size: project` as large; archived files are
  not edited.
- Every size of the gauge keeps an approved spec before any build or test
  task, and three different fresh agents: spec author, builder and test
  agent. Every size but trivial adds a fourth, the reviewer (§10). A
  medium or large change with a doc task adds a fifth, the writer.
- A spike has one build agent, no review, and never merges. Its output is a
  write-up in `notes/`. Keeping anything it produced is a new change with
  its own spec.
- A change that needs "and also" is two changes.

## 10 Roles

Each pod role runs as an agent, local or on the mesh, where the role is
`swe.<role>`. On the mesh the task names its role (`pod_role:`, agent-mesh
PROTOCOL §5): pod roles are not node roles, and any node of the class the
placement names may run any of them. Stay in your lane:

| Role | Writes | Never |
|---|---|---|
| **human** | approvals, merges | needs a command |
| **spec** | `spec.md` | writes code or tests |
| **plan** | `plan.md` | edits the spec, code or tests |
| **lead** | ledger, briefs, rulings, final report; in a relayed spec, the intent log and the spec's `approved:` line (§3); creates each `change/<id>` branch at the go; files every record of the change through the space's librarian | writes code, tests, or the spec beyond its `approved:` line |
| **build** | code, unit tests (white-box included), shipped docs (in a change with a doc task, only the reference docs that sit with the code: API docs, docstrings and `--help` text), on `change/<id>`; test suggestions in its report | writes project-level tests or the spec; reviews its own work; creates a branch |
| **test** | project-level tests, evidence | writes code or the spec; reads implementation bodies, diffs or builder reports while writing tests |
| **review** | review records | changes what it reviews; trusts a report over the diff |
| **doc** | user-facing docs (manual, installation, the guide parts of a README) on change/<id> | writes code, tests or the spec; reads builder reports or briefs |

**Independence.** At every size of the gauge, the spec author, the builder
and the test agent are three different fresh agents, so the test agent is
never the one that wrote the spec or the code; the reviewer, at every size
but trivial, is a fourth; the writer, in a change with a doc task, is a
fifth, which wrote none of the code. For a large change the planner is a
different agent from the spec author too; for a trivial, small or medium
change the spec author may write the plan. A different agent means at
least a fresh context started from a brief or the operator's request, never
another agent's session. Independence between agents comes from a fresh
session or another node. Every role runs on Opus (§5). One node may run
several roles if each task runs as its own agent.

**Placement.** The project's placement (`placement:` in `pod.yaml`, §1) sets
where each role runs: local, or an environment class. The plan carries it
into each task's `runs` and `needs` (§4), unless a planning instruction
governs the task, and the lead dispatches by it (§11). A role with no entry
runs local. The human sets the placement and may change it at any stage
boundary; the lead files it. The usual choices:

| Role | Usually |
|---|---|
| spec | the human's session; or a local subagent or a mesh agent, the lead relaying (§3) |
| lead | local, with the human |
| plan | local, or remote for a large change |
| build | local or remote; several at once when the plan allows |
| test | remote, on a node of the environment class the checks need; agent-class and live-class tests are costly |
| review | anywhere |
| doc | local or remote, like build |

A remote build or doc task runs under a git grant (§11), which lets its
executor push only `change/<id>`.

**Single seat.** Without a mesh, one interactive session is, once the
operator asks for a pod (§2a), its spec author (or the lead relaying to a
local spec subagent, §3), planner, lead and the space's librarian, and
dispatches fresh local subagents for build, doc, test and review, or, in the
CodeAgentSwarm app, visible sessions (§11). For a large change it plans
through a fresh local subagent too, since a large change's
spec and plan must be different agents; for a trivial, small or medium
change it may write the plan itself, as spec author. Without a mesh, file
every record through agent-mesh's `space-librarian` skill. It applies the
same profile, reference and id checks a mesh librarian applies (§12) and
makes the commit. That needs the Agent Mesh product's code, but no bus,
core, lore or remote agent. The records are the same either way, so a
project can move between single-seat and mesh use at any stage boundary.

## 11 Dispatch

You are the lead. Dispatch every task from the same brief,
`changes/<id>/tasks/T<n>-brief.md`, whatever runs it (§5, §6). The brief
holds the task text, the interfaces it touches, the global constraints, any
ruling that bears on it, the commit set to start from, and where the result
goes. Machine paths never go in a brief. Each role's definition is
`agents/swe-<role>.md` in the swe-pod product.

- **Self-contained briefs.** Every agent reads its context fresh, so what it
  reads is paid for on every dispatch. A brief quotes what its task needs:
  the plan entry, the requirements and scenarios it serves, the interfaces,
  constraints and rulings. A role definition carries its role's part of
  this file. So an agent reads its brief, its role definition and the code
  it works on, and opens the spec, the plan or this file only for a
  question the brief leaves open, and then only the section it needs; no
  agent reads this file whole. The lead, the operator's own session, is the
  one reader of this file.

- **Planning instructions.** Dispatch each task as the spec's planning
  instructions say (§3). Where a plan entry departs from one, or the human
  amends one after the go, follow the instruction and record a ruling
  (§13) that names it. Tasks already dispatched are not redone.
- **`runs: local`.** Start a fresh subagent on your own node, of type
  `swe-<role>`. Its prompt holds the brief's space-relative path and, on its
  own line, the checkout paths on this node. Before the role definitions are
  installed, start a general-purpose subagent and put the definition's text
  above the same prompt. The agent writes its outputs at their final
  space-relative paths.
- **Visible sessions.** When the operator launches the pod in the
  CodeAgentSwarm app (CAS), each local member runs as its own visible
  session, one tab per task, which the operator can watch and talk to, in
  place of a subagent: the spec author, the planner and every local task,
  shard and fix round. Without CAS, dispatch is as above, and `runs: mesh`
  is the same either way. The lead's definition has the steps
  (`agents/swe-lead.md`, "Visible sessions").
  - The lead checks once per session: the app's `check_active` tool
    returns `active: true` in CAS, and a false result, a missing tool or
    any error means no CAS.
  - The lead opens each session with the app's `spawn_session`, after the
    task's dispatch line is filed, on the operator's go as the
    authorization, titled `<id> T<n> <role>`, on Opus, with the role
    definition, the brief's path and the checkout paths in its prompt.
  - Each change gets a CAS project of its own, `pod: <id>`, with a colour
    no other project has, made at its first local spawn; its members open
    in it, so their tabs show which change they serve.
  - The lead closes a member's session once its record is checked and
    filed, or sent back, and leaves open one the human is talking to.
  - A session's result does not flow back to the lead. The member writes
    its record at its path as its last step, after any commit is pushed;
    that record is how the lead learns it is done. The lead reads the
    space checkout each cycle, when the human says a member is done, and
    when the app says a session it opened has finished; it never reads a
    member's transcript. A send-back or fix round opens a new session of
    the same role, which counts as the same builder.
  - The pod's access grant, the git gate, the solver-run fence, the budget
    policy and the blind rule bind a session as they bind a subagent. A
    member reads and messages no other session. A test's own harness
    agents are not members, and still run through the Agent tool.
- **Where a task runs.** The project's placement (§1, §10) sets where
  each role runs, and the plan carries it into each task's `runs` and
  `needs` (§4); a planning instruction that governs a task wins. A role with
  no entry runs local, and you say once per session, exactly:
  `The placement has no <role> entry, so <role> tasks run local.`
  A `pod.yaml` with no `placement:` runs every role local, with no message.
- **A live node first.** A node of a class is live while its last heartbeat
  is at most 3 of its heartbeat intervals old (agent-mesh PROTOCOL §4.3).
  `<REPO>` below is the bus root; `mesh-stale.sh` is agent-mesh's
  `skills/mesh-check/mesh-stale.sh`, and `mesh-post.sh` and
  `mesh-withdraw.sh` are in its `skills/mesh-post/`.
  - Before each mesh dispatch, run `mesh-stale.sh <REPO> --live <class>`.
    With 0, post nothing and say
    `No live <class> node is registered. Run T<n> local, or wait?`;
    on "wait", record `T<n> not dispatched: no live <class> node`; on
    "local", dispatch it local. With 1 or more, post with no word to the
    human.
  - When the human sets a placement, run `--live` for each class in it, and
    before filing `pod.yaml` say
    `No live <class> node is registered for <role>.` for each with 0.
  - Single seat with no mesh, say
    `The placement puts <role> on <class>, and this pod has no mesh. Run T<n> local?`;
    on yes, an ordinary local dispatch, with the same records as any local
    task.
- **`runs: mesh`.** Post the task to its environment class, naming its pod
  role and project:
  `mesh-post.sh --to class:<class> --pod-role swe.<role> --project proj:<name>`,
  with `--git-grant` for a build or doc task. One node of that class claims
  it, accept-as-claim (PROTOCOL §6), whatever roles its own setup lists, and
  runs it as the role the task names (PROTOCOL §5). `project:` makes the
  claiming node load the space for its executor. The Context names the role
  definition, relative to the bus root, and the brief, relative to the
  space; the Goal tells the executor to read the role definition first. For
  a node that may predate the change, the Context also gives the repo URLs,
  the space commit that holds the brief, and the commit set under test, as
  separate lines.

  ```markdown
  ---
  schema_version: 1
  id: 20261102T1405-0003
  from: <lead agent id>
  to: class:linux-server
  type: task.request
  depends_on: []
  timeout_min: 120
  project: proj:fvm-vqls        # loads the space for the executor
  pod_role: swe.test            # the role the claiming node runs it as
  ---
  ## Goal
  Read the role definition named in Context before anything else. Then run
  verify for change add-vqls-backend at commit set space 5c02e1a,
  qutil 77b01d4, fvm 3f9c2ab.
  ## Context
  Project Space proj:fvm-vqls.
  Role definition: swe-pod/agents/swe-test.md
  Brief: changes/add-vqls-backend/tasks/T7-brief.md
  ## Done when
  An evidence record is in the result, with a result for every scenario, unit
  suite and declared quality check.
  ## On failure
  Return the failing output. Do not edit tests or code.
  ```

- **Lost tasks.** Each cycle, read the mesh:
  `mesh-stale.sh <REPO> --lost --project proj:<name> --bound <claim_bound_s>`.
  Tell the human each line by task and role, with no agent id: a task no
  node claimed within the bound (`UNCLAIMED`), or one whose claiming node
  has stopped (`ORPHANED`). A task you have withdrawn by a cancel
  (`CANCEL SENT`) never shows again, so you withdraw and resend each task
  once at most. On their word, run `mesh-withdraw.sh <task id>`;
  only on `WITHDRAWN` or `CANCEL SENT` resend it, local or mesh, as they
  say. On `TAKEN`, a node claimed it first: tell them and resend nothing.
  Record the withdraw, then the resend's ordinary dispatch line:
  - `T<n> withdrawn: unclaimed after <age> s, bound <bound> s; on <handle>'s word`
  - `T<n> withdrawn: its node stopped while <state>; on <handle>'s word`

  A resent build or doc task counts as the same builder, and its fix-round
  count carries on. Its brief's `## Start from` and its dispatch line's
  `base` give the branch head `git ls-remote` shows, so it starts from any
  commit the first copy pushed. One copy at most ever runs: the withdraw
  writes the first copy's status before any node does, or cancels it on its
  node.
- **Mesh executor.** If you execute a pod task from the mesh, read the role
  definition your `task.request` names before anything else, then the brief.
  Your node runs it as the task's `pod_role`, whatever roles its setup lists.
- **Build and doc tasks on the mesh.** A build task or the doc task may
  run `local` or `mesh`. A mesh executor writes no git except under a git
  grant (PROTOCOL §5). So post a mesh build or doc task with
  `pod_role: swe.build` or `swe.doc` and
  `git_grant: {repo: <repo>, branch: change/<id>}` (`mesh-post --git-grant
  <repo>:change/<id>`), naming the one repo its brief's `touches:` lie in.
  The claiming node grants git writes by the task's `pod_role` alone, never
  by its own roles, and blocks a grant on any other role.
  The task also needs `project:`, and the spec's `- approved:` line must be
  filed first: the claiming node refuses a grant for a change that is not
  approved. That node clones the branch into a checkout of its own. Its
  builder commits there and pushes only `change/<id>`; the git gate refuses
  any other ref and any force. Name the checkout in the brief as "the
  checkout your task gives you", never as a path. The builder's report
  gives the branch head it pushed, and the review and the next task start
  from it. A task whose touches span two repos is two tasks.
- **Shards.** Dispatch a sharded task's shards together, one brief per
  shard.
  - Each shard's brief holds its own plan entry and lists, in `## Task`,
    the tests or files that shard runs or touches. Write the split there
    when the plan leaves it to you. Its `## Start from` names the commit
    set under test as far as it is known when you write it: each branch
    head by sha, and the newest space commit that changed
    `changes/<id>/tests/` or `tests/`, by sha.
  - Record one dispatch line per shard, such as
    `dispatch T7a -> test (local, macos-laptop)` and
    `dispatch T7b -> test (mesh, linux-server)`. File the ledger with those
    lines first, then the briefs.
  - The librarian commits each record alone, so the commit that files the
    last brief is the last of the shard briefs and dispatch lines. It is
    the shards' space commit; with the branch heads, it is the shards'
    commit set. Start no shard before it exists, and give it to every
    shard at dispatch, on its own line in the local prompt or in the mesh
    task's Context.
  - Shards run local and mesh together, each as its entry's `runs:` and
    `needs:` say. A build shard on the mesh carries its git grant, like any
    mesh build task.
- **Results.** A mesh agent returns its files (report, tests, review,
  evidence) in its task result, listed under `files:` with each file's
  space-relative path and sha256: text only, at most 1048576 bytes each.
  Check every result, local or mesh, and file it, with your own records,
  through the Project Space's librarian, which commits. Usually your node is
  that librarian and commits directly. Builders' code reaches the others
  through the pushed `change/<id>` branches.
- **Lanes.** File only what the task's role writes (§10). Every file a test
  task changed, its report included (§12), must be under
  `changes/<id>/tests/` or `changes/<id>/evidence/`. Refuse to file anything
  else, and record `refused <space path>: lane line <n>`.
- **Ordering.** Dispatch a task once every task in its `after` list is done,
  its review included, so independent tasks run in parallel. In a review
  task or the doc task, `after: [T<k>]` means T<k> has reported and its
  commit exists; a build task T<k> is done only when the review that covers
  it closes. A wave's review lists each build
  task it covers, and each of them is done only when that review closes.
  On the mesh this is a workflow you drive (PROTOCOL §8.1), and its record
  lives in the bus. Mesh workflows do not yet take steps with `after` lists
  (PROTOCOL §8.1 advances one cursor), so until they do, follow the interim
  rule: each cycle, the lead dispatches every task whose `after` tasks are
  all done.
- **What the space records.** Record each dispatch as
  `dispatch T<n> -> <role> (<local|mesh>, <env class|any>)[, base <repo> <sha7>]`.
  The line names the role, `local` or `mesh`, and the environment class:
  `(mesh, <class>)`, or `(local, <the lead's node's class>)`, and no
  machine. Mesh task ids and agent ids stay in the bus, so the
  space can be handed to someone with no access to the mesh.
- **Fences.** Pod roles loosen no mesh fence. The git gate, the solver-run
  fence and the budget policy bind every pod agent, and heavy checks run
  under them like any solver run. Judge heaviness per check, from that
  check's own recorded expected run time alone: over 60 s is heavy, 60 s or
  less is not, whatever its cap, its label or the task's total time. A
  check that records no expected run time, such as a unit suite or a
  declared quality check, takes it from its brief or from the record of its
  last run when either gives one, and is heavy only when that time is over
  60 s. With no known time, the running agent's own fence still binds the
  run.
- **Asks about test runs.** The lead asks the operator about a test run
  only when it is an agent-class or live-class run the plan does not list,
  or when it would take the expensive runs past twice the plan's estimate
  in wall time or in spend, counting their actuals so far plus the estimate
  of the run to dispatch. Every other run the plan lists goes ahead with no
  ask. With no operator present, a run past that point is not dispatched.
  The budget policy's own ask points still hold.
  - An ask gives the operator the run, why it is asked about, and the
    expensive runs' actuals so far and what remains of twice the estimate.
    Record it as
    `ask: <handle> before T<n>: <run>; <unlisted|past twice the estimate>; spent <s> s, <USD> USD of <s> s, <USD> USD estimated`,
    and a run held for want of an operator as
    `T<n> not dispatched: <run>; past twice the estimate, no operator present`.
  - The brief of a test task quotes the plan's rows for the expensive runs
    it makes, with their caps and estimates: under `## Global constraints`
    in a test-writing brief, and in `## Task` in a verify brief. The rows
    hold nothing of the build.
  - After each test task, the lead records the actual wall time in s and
    spend in USD of its runs beside the plan's estimate, as
    `T<n> cost: actual <s> s, <USD|unknown> USD; estimate <s> s, <USD> USD`.
  - A rerun after a harness fix that changes no expected value needs no
    ask (§7).

## 12 The Project Space

The space has one branch, `main`; work in flight is kept apart by folder
(§1). A new space starts from `templates/space/` in the swe-pod product:
`new-space.sh` seeds it and makes its first commit, and the `swe-pod` skill
runs that script when the operator asks for a space in words (skill
section 6).

```
<project>-space/
  space.yaml              memory-space manifest (kind: project, shareable)
  pod.yaml                repos, pins, merge order, gates
  PROCESS.md              this process, pinned by version
  AGENTS.md               read order for an agent or human arriving cold
  standards.md            the coding, test and other standards the work meets
  STATUS.md               generated, never edited (§15)
  tests/                  regression suite: the kept tests of integrated specs
  changes/<id>/
    spec.md
    plan.md
    ledger.md
    tasks/T<n>-brief.md  T<n>-report.md  T<n>-review.md
    tests/                project-level tests for this change
    evidence/<utc>.md  <utc>-<shard id>.md  <utc>-<task id>-report.md
    report.md
  changes/archive/<yyyy-mm-dd>-<id>/
  decisions/<utc>-<slug>.md
  handoffs/<utc>-<id>.md
  notes/  lore/
```

A test task's report goes in the test lane (§11), under `evidence/`, as
`<YYYYMMDDTHHMMZ>-<task id>-report.md`. Every other task's report goes under
`tasks/`, as `T<n>-report.md`.

**Standards.** `standards.md` holds the standards the project's work is held
to: code, tests, docs or any other. Lead: expect there to be some, and look.

- Survey when the space is set up, and at the start of a pod in a space
  whose `standards.md` has no `- surveyed:` line, or that has none (make it
  from `templates/space/standards.md`). In a space already surveyed, read
  it, and tell the human in one line of any standard you find that it lacks.
- Look in the guidance loaded into your own session, the operator's
  instruction files, and in each code repo named in `pod.yaml`: its own
  instruction and contributor files, and the configuration of its linters,
  formatters and test runners.
- Record each as an entry `S<n>`. Cite one that lives in a code repo, by
  `<repo>:<path>@<sha7>`, or at a URL, by reference. Copy one that lives
  only in the operator's guidance verbatim, just the parts that bear on the
  work, within the shareable profile.
- When you find none for an area or a language the repos use, say so to the
  human in one line, and suggest that language's prevailing community
  standard, such as PEP 8 for Python. Record it as `default, unconfirmed`
  until the human confirms or declines it. Judge the languages from the
  repos; keep no list of them.
- Add `- surveyed: <handle> <UTC>` and file the record through the
  librarian. It changes later only on the human's word.
- Briefs quote the entries that bear on their task (§5, §6). Builders and
  test agents follow them, and the reviewer checks against them and cites
  the entry in a finding. A runnable standard is enforced only where a
  spec's Quality section declares its check.

**Access.** The pod writes in two places: `change/<id>` branches in the
code repos, and the space's `main`. Lead: get that access from the human
once, and check it on each node that writes.

- **What is granted.** In each code repo the grant names, the lead creates
  `change/<id>` at a go, and builders commit to it and push it. The space's
  librarian commits to the space's `main` and pushes it. Nothing else: no
  other branch, no commit to or push of a code repo's `main`, no
  force-push, and merging, or deleting a merged branch, only on the human's
  word. A pod change also counts as the human asking for its spec, plan and
  test files.
- **The grant.** Ask the human once, in one line, when the space is set up
  (the setup's yes covers it), or at the first pod in a space whose
  `decisions/` holds no `*-pod-access.md`: "The pod will create and push
  `change/<id>` branches in <repos> and commit its records to this space.
  OK?" On a yes, file `decisions/<UTC>-pod-access.md` from
  `templates/records/grant.md`. A repo added to `pod.yaml` later needs a
  new grant.
- **The check.** On each node that writes, run swe-pod's `access.sh` before
  the first write: `--write-code` with each code checkout as `--repo` on
  the lead's node, which pushes the code branches (build runs local, §11);
  `--write-space` on the node of the space's librarian. It probes read and
  write access to each remote, checks each checkout against the git gate's
  allowlist where a gate is installed, and names any permission rule that
  would stop the pod's commits. `--apply` adds missing allowlist lines;
  run it only on the human's yes. Read your own loaded guidance too, and
  name any rule in it that still forbids what the grant allows.
- **Nodes that only read.** A node that only tests or reviews needs read
  access alone. It checks it when it loads the space, with `access.sh` and
  no write flag: `mesh-load` does so in a session, and a node's poller does
  so for a task's `project:`, blocking the task when it fails.
- **When a check fails,** tell the human each MISSING line with its fix.
  Until it passes, make no commit or push on that node: give the human the
  commands, as §1 says.

**Arriving cold.** Read `AGENTS.md`, then `STATUS.md`, then the ledgers. From
the space and the code repos alone you can tell each open change's state and
its next task. Answer "where are we?" from those records, naming each open
change's state and next task.

**Writers.** Every commit to the space after its seed commit goes through
its librarian.

- The space's librarian is its only mesh writer (memory-spaces §6.3, in
  agent-mesh's `spec/memory-spaces.md`), and one librarian may manage
  several spaces. Without a mesh, the session runs agent-mesh's
  `space-librarian` itself (§10).
- What goes into a change folder comes from that change's lead; the
  librarian commits it.
- Space-wide files (`tests/`, `pod.yaml`, `changes/archive/`) change only at
  integrate, one integrate at a time. `STATUS.md` is regenerated, so it
  never conflicts.
- Decisions, handoffs and evidence are one file per event, named by UTC
  time. Any other new record id is collision-free (memory-spaces §3.4):
  `<category>-<YYYYMMDDTHHMMZ>-<4 hex>`, since more than one mesh may write
  the space.
- The librarian checks each record's header profile, references and id
  before filing it, and refuses one that fails. Record a refusal as
  `refused <space path>: <profile|reference|id|lane> line <n>`, and never
  quote the text that matched.

**Header profile.** Records use the shareable profile of the memory-spaces
concept: actors are human handles or `<handle>/<role>`, machines are
environment classes, and paths are relative to the space or are URLs. Write
no hostname, agent id, mesh task id, home path or credential name into any
record.

**The ledger**, `changes/<id>/ledger.md`, from
`templates/records/ledger.md`, is the change's log. It is what lets anyone
pick the change up after a context loss or a handoff. Trust it, and the git
logs, over memory. It is one fenced block, one event per line, as
`<YYYY-MM-DDTHH:MMZ> <event>`, with continuation lines indented 18 spaces.
The template lists every event form:

```
2026-11-02T14:05Z dispatch T3 -> build (local, any), base qutil 77b01d4
2026-11-02T14:06Z dispatch T5 -> test (mesh, linux-server)
2026-11-02T14:41Z T3 DONE, qutil 77b01d4..8e1d0c4, unit 14/14 pass
2026-11-02T14:50Z T3 review: spec ok; 1 Important qutil/linsolve/vqls.py:88
2026-11-02T15:02Z T3 fix round 1/3: 1 addressed, 0 open, 8e1d0c4..a91f2e0
2026-11-02T15:20Z T5 at base: R1.S1 fail (no VQLS backend), R1.S2 fail (flag unknown)
2026-11-02T15:31Z Ruling: flag named --vqls-ansatz, not --ansatz; existing
                  backend flags carry a prefix; rename costs one task
```

## 13 When things go wrong

- **Debugging.** Reproduce, read the whole error, check what changed. State
  one hypothesis and test it with the smallest change. Write a failing test
  before the fix. After three failed fixes, stop: the design is the likelier
  problem, and the lead takes it to the human with what was tried.
- **Disagreeing with a review.** Check the finding against the code. Push
  back with reasons when it would break something, is unneeded, or misses
  context. Never agree just to be agreeable.
- **Changing course.** Same intent, refined: edit the spec, and approval
  reopens for the edit. Narrower scope: integrate what is done and open a
  new change for the rest. Intent changed: a new change, and the old one
  marked abandoned. Code edited by hand: reconcile before integrate.
- **Rulings.** Lead: when the spec supports an answer, decide and keep
  going. A ruling is one ledger line:
  `Ruling: <what>; <why>; <cost if wrong>`. Every ruling reaches the human
  in the final report. Never drop a finding silently: fix it, or park it
  with a ruling. At a task's fix-round cap, rule on each open finding in a
  line of the form `Ruling: T<n> open findings <what>; <why>; <cost if wrong>`,
  which closes it in the status view (§5).
- **Stop and ask** only for: an irreversible or destructive action; a
  security-sensitive one; an effect outside the change's branches and
  folder (merging, pushing a shared branch, publishing, spending money or a
  shared allocation, a run past the mesh fence); a test run that needs an
  ask (§11); a question only the human can answer that changes what gets
  built; or a plan so broken that every way forward is a guess.
- **Handoff.** At any stage boundary, the giver marks done only what has
  evidence and writes `handoffs/<utc>-<id>.md` from
  `templates/records/handoff.md`: state, half-done work, open questions,
  and the next command. The receiver re-runs the latest verify before
  building on what it inherited.

## 14 Talking to the pod

There are no commands. These are examples, not syntax. Only an ask for a
pod starts one (§2a); the rest of this table speaks to a pod already asked
for.

| The human says | What happens |
|---|---|
| "Fix the typo in the README" / "Why does the solver diverge?" | No pod: ordinary work, done or answered directly, with no records (§2a) |
| "Start a pod: I want the nozzle solver to take a VQLS backend" | The spec author reads the code, plays the request back, asks the one question that matters most |
| "A trivial pod to fix the typo in the README" / "A small pod for …" | A pod at the size named: the spec's size line says it, and the spec author suggests no other (§2a, §9) |
| "Just draft it" / "Approved" | Draft with defaults listed / approval recorded |
| "Go" | The lead dispatches every task with nothing left in its `after` list; on an unapproved spec it dispatches nothing and says the spec awaits approval (§2); on a large change whose plan has not been skimmed, it dispatches nothing and says the plan awaits the operator's skim (§4) |
| "Make it medium" | The spec author amends the spec's size line on your word. Approval reopens for the amendment only, and the operator's word that names the new size is its approval: no task is held, and no `approval reopened` line is written, since a size line is not a requirement. The lead records the size event and adds the steps medium adds from there (§9) |
| "Where are we?" | Status, read from the records |
| "Run the tests on the Linux server" | The verify task goes to the mesh with `needs: linux-server` |
| "Merge it" / "Hand this to `<handle>`" / "Throw it away" | Integrate / a handoff record / confirm, then mark abandoned |

Answer the same way: plain words, one question at a time, full paths to
anything worth opening, and every load-bearing fact in the final message.

## 15 Status view

`STATUS.md` is generated, never edited by hand. Regenerate it from the specs,
plans, ledgers, evidence and handoffs whenever the lead files a record, with
the `swe-pod` skill. Regenerated from unchanged records, it gives the same
text.

- Per open change: state, owner, gate approvals with handle and time, each
  repo's branch head, each task with role, `local` or `mesh`, state and
  latest result, the latest evidence's results (for a sharded verify, each
  shard's latest record), and open review findings by severity.
- Task states are waiting, ready, dispatched, done and blocked.
- A project header lists the pins and the open changes by state.

It is Markdown, so it reads the same in a terminal, a previewer or on
GitHub, and `mesh-check` can summarize it.
