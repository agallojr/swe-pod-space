# T1 report

- change: project-role-placement
- task: T1
- actor: agallojr/build

## Status
DONE_WITH_CONCERNS

## What I did
- agent-mesh, test first: wrote the four new unit tests
  (`test_mesh_roles.sh`, `test_mesh_pod_task.sh`, `test_mesh_scan_class.sh`,
  `test_mesh_withdraw.sh`) and extended `test_mesh_stale.sh` (`--live`,
  `--lost`), `test_mesh_register.sh` (roles filtered) and
  `test_mesh_post_scope.sh` (`--pod-role`) with the values of the interface
  contract. I ran each against the base scripts and watched it fail.
- Then wrote the scripts until each passed: new `mesh-roles.sh`,
  `mesh-pod-task.sh` and `mesh-withdraw.sh`; `mesh-scan-loop.sh` reads
  `MESH_CLASS` and drops `swe.*` roles; `mesh-register.sh` writes
  `mesh-roles.sh`'s output as `roles:`; `mesh-post.sh` takes
  `--to class:<class>` and `--pod-role`; `mesh-stale.sh` gains `--live` and
  `--lost`; `check.sh` leaves `classes` out of the inbox names.
- Then brought the protocol, the skills, the identity template and the docs
  to one wording: PROTOCOL §2, §3 layout, §3.1, §4.1, §4.3, §5, §6, §8;
  the mesh-on, mesh-post, mesh-check and mesh-load skills; the poller prompt
  (new step 4b0, executor line, 4b3 bullet dropped); the operator manual,
  README, INSTALL, `install.sh --roles` help, and agent-operating.
- swe-pod: `PROCESS.md` first (line 3 to `@9`, §1 `pod.yaml` lines and
  rules, §4 the placement rule, both "for now" sentences gone, §10
  Placement, §11 where a task runs, live node, class post, lost tasks,
  ledger lines), then `swe-lead.md` (new "Placement" section, mesh post,
  ledger lines), `swe-plan.md` step 2.5, the plan, ledger and `pod.yaml`
  templates, the skill, `SPEC.md` change notes and `README.md`.
- Committed only the files of `touches:` in each repo, by path, with both
  trailers, and pushed `change/project-role-placement` in each. Neither
  needed a rebase: the remote head was already an ancestor.

Branch heads pushed:
- agent-mesh `change/project-role-placement`: 8c6dd110f62e36844dd85c4d9d90bdc10218a089
- swe-pod `change/project-role-placement`: f0b1a43acbdb15e55260e42c7e21cfea4291ab52

## Files
Commit ranges: agent-mesh 13d5d5e..8c6dd11; swe-pod 82a59fe..f0b1a43.

- agent-mesh/skills/mesh-on/mesh-roles.sh: created, the node-role filter (2.5)
- agent-mesh/skills/mesh-on/mesh-pod-task.sh: created, step 4b0's pod-role and grant check (2.4)
- agent-mesh/skills/mesh-post/mesh-withdraw.sh: created, the sender's withdraw (2.6)
- agent-mesh/skills/mesh-on/mesh-scan-loop.sh: changed, class queue from `MESH_CLASS`, `swe.*` roles dropped
- agent-mesh/skills/mesh-on/mesh-register.sh: changed, `roles:` from `mesh-roles.sh`
- agent-mesh/skills/mesh-post/mesh-post.sh: changed, `--to class:<class>`, `--pod-role`
- agent-mesh/skills/mesh-check/mesh-stale.sh: changed, `--live` and `--lost`
- agent-mesh/skills/space-librarian/check.sh: changed, `classes` out of the inbox names
- agent-mesh/spec/PROTOCOL.md: changed, §2 node roles and class address, §3 layout, §3.1, §4.1, §4.3, §5 class address, pod role and grant, §6 withdraw, §8 scan list and step 4
- agent-mesh/skills/mesh-on/SKILL.md: changed, node roles via `mesh-roles.sh`, stderr lines in the start report, `MESH_CLASS`
- agent-mesh/skills/mesh-on/poller-prompt.md: changed, `MESH_CLASS`, class queue, step 4b0, executor line, 4b3
- agent-mesh/skills/mesh-post/SKILL.md: changed, class target, `--pod-role`, `mesh-withdraw.sh`
- agent-mesh/skills/mesh-check/SKILL.md: changed, the two new modes, class queues in the new-task bucket
- agent-mesh/skills/mesh-load/SKILL.md: changed, `--write-code` from the task's pod role or the lead's session
- agent-mesh/templates/agent-identity.env.template: changed, node roles, class address, no `swe.` example
- agent-mesh/docs/operator-manual.md: changed, node roles, environment classes, ledger table, glossary
- agent-mesh/README.md, agent-mesh/INSTALL.md: changed, node roles and classes
- agent-mesh/install/install.sh: changed, `--roles` help text only
- agent-mesh/guidance/agent-operating.md: changed, what a node scans
- agent-mesh/tests/unit/test_mesh_roles.sh, test_mesh_pod_task.sh, test_mesh_scan_class.sh, test_mesh_withdraw.sh: created
- agent-mesh/tests/unit/test_mesh_stale.sh, test_mesh_register.sh, test_mesh_post_scope.sh: changed
- swe-pod/PROCESS.md: changed, line 3, §1, §3 step 2 (see Concerns), §4, §10, §11
- swe-pod/agents/swe-lead.md: changed, Placement section, spec round, mesh post, dispatch line, ledger lines
- swe-pod/agents/swe-plan.md: changed, Reads, step 2.5, doc task, shards
- swe-pod/templates/space/pod.yaml: changed, `@9`, `placement:`, `claim_bound_s:`
- swe-pod/templates/records/plan.md: changed, the task comment's rule, doc and review `needs`
- swe-pod/templates/records/ledger.md: changed, the three new lines
- swe-pod/skills/swe-pod/SKILL.md: changed, dispatch step 3, set-up step 5 "Set the placement"
- swe-pod/SPEC.md: changed, four change notes `(change project-role-placement, swe-pod-process@9)`
- swe-pod/README.md: changed, placement paragraph, installer line, example instruction

## Test output
Unit red runs: the final test files run against the base scripts
(agent-mesh 13d5d5e). Green runs: the same files at 8c6dd11. Each file
alone, each under 60 s.

### test_mesh_roles.sh (C6)
- command: `bash tests/unit/test_mesh_roles.sh`
- red: 1 ok, 14 FAIL, 0 s; first `FAIL: librarian,swe.build: stdout librarian` (no such script)
- green: 15 ok, 0 FAIL, exit 0, 1 s

### test_mesh_pod_task.sh (C5)
- command: `bash tests/unit/test_mesh_pod_task.sh`
- red: 1 ok, 24 FAIL, 1 s; first `FAIL: a git_grant and no pod_role: blocked`
- green: 25 ok, 0 FAIL, exit 0, 2 s

### test_mesh_scan_class.sh (C4, and C6's scanner case)
- command: `bash tests/unit/test_mesh_scan_class.sh`
- red: 9 ok, 15 FAIL, 17 s; first `FAIL: a linux-server node lists the linux-server task, not the hpc-login one`
- green: 24 ok, 0 FAIL, exit 0, 12 s

### test_mesh_withdraw.sh (C9)
- command: `bash tests/unit/test_mesh_withdraw.sh`
- red: 16 ok, 38 FAIL, 28 s; first `FAIL: no task file: UNKNOWN, exit 2`
- green: 54 ok, 0 FAIL, exit 0, 40 s

### test_mesh_stale.sh (C8, C9)
- command: `bash tests/unit/test_mesh_stale.sh`
- red: 28 ok, 10 FAIL, 3 s; first `FAIL: one linux-server node 10800 s old at 900 s: LIVE 0, exit 1 (R7.S1)`; the old cases pass at base
- green: 38 ok, 0 FAIL, exit 0, 13 s

### test_mesh_register.sh (C6)
- command: `bash tests/unit/test_mesh_register.sh`
- red: 50 ok, 3 FAIL, 31 s; `FAIL: roles: [librarian] for librarian,swe.build` (got `[librarian, swe.build]`)
- green: 53 ok, 0 FAIL, exit 0, 30 s

### test_mesh_post_scope.sh (C5)
- command: `bash tests/unit/test_mesh_post_scope.sh`
- red: 44 ok, 18 FAIL, 10 s; first `FAIL: a pod task with --pod-role and --git-grant exits 0`
- green: 62 ok, 0 FAIL, exit 0, 14 s

### C3 check.sh over a scratch space and bus
- command, from the agent-mesh checkout root:

  ```
  T=$(mktemp -d); mkdir -p "$T/bus/agents" "$T/bus/tasks/classes/linux-server" "$T/sp/a" "$T/sp/b"; printf 'agent_id: a1b2c3\nhostname: buildhost7.example.org\n' > "$T/bus/agents/a1b2c3.yaml"; printf 'id: proj:unit\nheader_profile: shareable\n' > "$T/sp/space.yaml"; git -C "$T/sp" init -q; printf 'placement: {spec: local, build: buildhost7, test: local}\n' > "$T/sp/a/pod.yaml"; printf 'placement: {spec: local, build: linux-server, test: local}\n' > "$T/sp/b/pod.yaml"; printf 'Tasks posted to classes reach any node of the class.\n' > "$T/sp/n.md"; (cd "$T" && HOME="$T" SPACE="$T/sp" BUS="$T/bus" sh "$OLDPWD/skills/space-librarian/check.sh" a/pod.yaml b/pod.yaml n.md); rm -rf "$T"
  ```

- red (13d5d5e):

  ```
  REFUSED a/pod.yaml: profile line 1
  CHECKED b/pod.yaml
  REFUSED n.md: profile line 1
  ```

- green (8c6dd11), the expected output:

  ```
  REFUSED a/pod.yaml: profile line 1
  CHECKED b/pod.yaml
  CHECKED n.md
  ```

### C1, C2, C5 (prompt), C6 (skill), C7, C8, C9 (docs), C10 text checks
- command: save the script below as `checks.sh` and run
  `bash checks.sh <agent-mesh root> <swe-pod root>`. Each `echo` line is one
  check; each number is a count of the exact phrase in the named file
  (C1: §1's two lines, the 2.2 rule in PROCESS, swe-plan and the plan
  template, the "for now" sentences in all three, §10 Placement, the
  dispatch line in PROCESS and swe-lead, the no-mesh message in both; C2:
  the missing-entry message and "once per session" in both; C5: 4b0 before
  4b, the executor line, the old 4b3 bullet; C6: the stderr line and the
  start report in the mesh-on skill; C7: the four phrases of 2.5 in
  PROTOCOL, the template and the manual, and the Q2 search's hit count; C8:
  the live-node steps and messages in PROCESS and swe-lead; C9: the lost
  step, its ledger lines, the same-builder resend from the `git ls-remote`
  head, the ledger template lines, the sender's withdraw sentence in
  PROTOCOL §3.1 and §6; C10: the process line, the template pin and the
  SPEC notes).

  ```
  # usage: checks.sh <agent-mesh root> <swe-pod root>; one line per check
  A=$1; S=$2
  c() { grep -cF -- "$2" "$1" 2>/dev/null || true; }
  echo "C1 $(c $S/PROCESS.md 'placement: {spec: local, plan: local, lead: local, build: linux-server, test: linux-server, review: local, doc: local}') $(c $S/PROCESS.md 'claim_bound_s: 2700    # s a mesh task may stay unclaimed before the lead reports it') $(c $S/PROCESS.md 'gives `runs: local` and `needs: any`; a class gives `runs: mesh` and') $(c $S/agents/swe-plan.md 'gives `runs: local` and') $(c $S/templates/records/plan.md 'local gives runs: local and needs: any; a class gives runs: mesh') $(cat $S/PROCESS.md $S/agents/swe-plan.md $S/templates/records/plan.md | grep -cE 'Build tasks run `local` for now|Build shards run `local`, like every build task, for now') $(c $S/PROCESS.md '**Placement.** The project'"'"'s placement (`placement:` in `pod.yaml`, §1) sets') $(c $S/PROCESS.md 'mesh-post.sh --to class:<class> --pod-role swe.<role> --project proj:<name>') $(c $S/agents/swe-lead.md 'mesh-post.sh --to class:<class> --pod-role swe.<role> --project proj:<name>') $(c $S/PROCESS.md 'The placement puts <role> on <class>, and this pod has no mesh. Run T<n> local?') $(c $S/agents/swe-lead.md 'The placement puts <role> on <class>, and this pod has no mesh. Run T<n> local?')"
  echo "C2 $(c $S/PROCESS.md 'The placement has no <role> entry, so <role> tasks run local.') $(c $S/agents/swe-lead.md 'The placement has no <role> entry, so <role> tasks run local.') $(c $S/PROCESS.md 'once per session') $(c $S/agents/swe-lead.md 'once per session')"
  P=$A/skills/mesh-on/poller-prompt.md
  b0=$(grep -n '^   b0\. ' $P | head -1 | cut -d: -f1); b=$(grep -n '^   b\. ' $P | head -1 | cut -d: -f1)
  echo "C5 b0-before-b=$([ -n "$b0" ] && [ -n "$b" ] && [ "$b0" -lt "$b" ] && echo yes || echo no) $(c $P 'Read «REPO»/swe-pod/agents/swe-<r>.md before anything else. You run this task as the SWE Pod <r> role, for project <project>.') 4b3-AGENT_ROLES=$(c $P "this node's AGENT_ROLES holds")"
  echo "C6 $(c $A/skills/mesh-on/SKILL.md 'is a pod role, which nodes no longer hold') $(c $A/skills/mesh-on/SKILL.md 'start report')"
  c7() {  # c7 <file>: how many of the four phrases it holds
    local t n=0 ph
    t=$(tr '\n#' '  ' < "$1" | tr -d '`' | tr -s ' ')
    for ph in 'librarian, archiver and email-monitor, ' 'one node' \
              'build, install and slurm.submit' 'od roles come from the task'; do
      case "$t" in *"$ph"*) n=$((n+1)) ;; esac
    done
    printf '%s/4 ' "$n"
  }
  echo "C7 $(c7 $A/spec/PROTOCOL.md)$(c7 $A/templates/agent-identity.env.template)$(c7 $A/docs/operator-manual.md) q2hits=$( (cd $A && grep -rnE 'AGENT_ROLES.*swe\.|swe\..*AGENT_ROLES|(holder of|holds?) .{0,4}swe\.' . --exclude-dir=.git --exclude-dir=tests; cd $S && grep -rnE 'AGENT_ROLES.*swe\.|swe\..*AGENT_ROLES|(holder of|holds?) .{0,4}swe\.' . --exclude-dir=.git --exclude-dir=tests) | grep -v '/archive/' | wc -l | tr -d ' ')"
  L=$S/agents/swe-lead.md; PR=$S/PROCESS.md
  echo "C8 $(for f in $PR $L; do echo "$(c $f 'mesh-stale.sh <REPO> --live <class>')$(c $f 'No live <class> node is registered. Run T<n> local, or wait?')$(c $f 'T<n> not dispatched: no live <class> node')$(c $f 'post with no word to the')$(c $f 'No live <class> node is registered for <role>.')"; done | tr '\n' ' ')"
  echo "C9 $(c $L 'mesh-stale.sh <REPO> --lost --project proj:<name> --bound <claim_bound_s>') $(c $L "T<n> withdrawn: unclaimed after <age> s, bound <bound> s; on <handle>'s word") $(c $L "T<n> withdrawn: its node stopped while <state>; on <handle>'s word") $(c $L 'counts as the same builder, and its fix-round') $(c $L 'the branch head `git ls-remote` shows') $(c $S/templates/records/ledger.md 'T<n> not dispatched: no live <class> node') $(c $S/templates/records/ledger.md "T<n> withdrawn: unclaimed after <age> s, bound <bound> s; on <handle>'s word") $(c $S/templates/records/ledger.md "T<n> withdrawn: its node stopped while <state>; on <handle>'s word") $(tr '\n' ' ' < $A/spec/PROTOCOL.md | grep -o 'withdraw it by being the first to write its status, straight to `cancelled`, and is then that status.s sole writer' | wc -l | tr -d ' ')"
  echo "C10 $(sed -n 3p $S/PROCESS.md) | $(grep -o 'swe-pod-process@[0-9]*' $S/templates/space/pod.yaml) | $(c $S/SPEC.md '(change project-role-placement, swe-pod-process@9)')"
  ```

- red (agent-mesh 13d5d5e, swe-pod 82a59fe, from `git archive`):

  ```
  C1 0 0 0 0 0 2 0 0 0 0 0
  C2 0 0 1 0
  C5 b0-before-b=no 0 4b3-AGENT_ROLES=1
  C6 0 3
  C7 1/4 1/4 0/4  q2hits=4
  C8 00000 00000
  C9 0 0 0 0 0 0 0 0 0
  C10 process: swe-pod-process@8 | swe-pod-process@8 | 0
  ```

- green (agent-mesh 8c6dd11, swe-pod f0b1a43), the expected output:

  ```
  C1 1 1 1 1 1 0 1 1 1 1 1
  C2 1 1 3 1
  C5 b0-before-b=yes 2 4b3-AGENT_ROLES=0
  C6 2 3
  C7 4/4 4/4 4/4  q2hits=0
  C8 11111 21211
  C9 1 2 2 1 1 1 1 1 2
  C10 process: swe-pod-process@9 | swe-pod-process@9 | 4
  ```

### C7 Q2 search, each hit
- command: `grep -rnE 'AGENT_ROLES.*swe\.|swe\..*AGENT_ROLES|(holder of|holds?) .{0,4}swe\.'`
  over both repos less `tests/` and `.git`, archived records left out
- red (base), four hits, each telling a node to hold a pod role:
  agent-mesh `skills/mesh-load/SKILL.md:121` (`--write-code` when it holds
  `swe.lead` or `swe.build`), `skills/mesh-on/poller-prompt.md:451` (4b3
  bullet), `spec/PROTOCOL.md:563` (the claiming node must hold `swe.build`
  or `swe.doc`), `templates/agent-identity.env.template:39`
  (`AGENT_ROLES=build,swe.build,swe.test`); swe-pod none
- green: no hit in either repo, so no passage to list

### C11 syntax
- `bash -n` passes for every edited or new shell script and test in
  agent-mesh: mesh-scan-loop.sh, mesh-register.sh, mesh-roles.sh,
  mesh-pod-task.sh, mesh-post.sh, mesh-withdraw.sh, mesh-stale.sh,
  install.sh and every `tests/unit/test_mesh_*.sh`; `sh -n
  skills/space-librarian/check.sh` passes. swe-pod has no unit suite and no
  edited script (`none-present`).

### Full unit suite, agent-mesh, once, at the head before the commit
unit 14/15 pass

```
PASS test_email_monitor_staging.py
PASS test_mesh_commit.sh
PASS test_mesh_model.sh
PASS test_mesh_pod_task.sh
PASS test_mesh_post_scope.sh
PASS test_mesh_register.sh
PASS test_mesh_roles.sh
PASS test_mesh_scan_cadence.sh
PASS test_mesh_scan_class.sh
PASS test_mesh_scan_heartbeat.sh
FAIL test_mesh_scan_workers.sh
PASS test_mesh_stale.sh
PASS test_mesh_wait.sh
PASS test_mesh_withdraw.sh
PASS test_mesh_workers.sh
unit 14/15 pass
```

Wall time 300 s. The one failing check:
`FAIL: and it went on scanning to its deadline (1 s)` in
`test_mesh_scan_workers.sh`, a whole-second timing check on a 2 s idle
deadline. It fails at base too: run alone three times at the head it failed
once (3 s, 2 s, 1 s), and three times at base 13d5d5e it failed once (2 s,
1 s, 2 s). See Concerns.

## Concerns
- `test_mesh_scan_workers.sh`'s check "and it went on scanning to its
  deadline" is flaky at base: elapsed time is read in whole s against a 2 s
  deadline, and a slow pull makes the scanner's last nap zero. It is not
  this change's file and I left it unchanged; the verify run may see it
  fail or pass.
- PROCESS.md §3 step 2 (a relayed spec round on the mesh) and swe-lead.md's
  "Relaying the spec" step 2 still posted to `role:swe.spec`, a queue no
  node watches after this change. I changed them to a mesh task with
  `pod_role: swe.spec`. §3 is outside the PROCESS.md sections `touches:`
  lists, though the file is in it.
- swe-pod `spec-process.d2`, and the PNG and SVG rendered from it, still say
  "mesh: role queue swe.role". They are not in `touches:` and I left them.
  The doc task or a later change should update the diagram.
- swe-pod `new-space.sh` writes a new space's `pod.yaml` with no
  `placement:` line (not in `touches:`). By 2.1 that means every role runs
  local, with no message. The skill's new set-up step 5 tells the session
  to add the line when the human names a placement.
- swe-pod `SPEC.md` §7's body still describes the old role-queue dispatch.
  As `touches:` asks, I added a change note beside it rather than rewriting
  it.
- Choices the contract leaves open, which the review should confirm:
  - `mesh-post.sh` names the whole `--to` value in
    `mesh-post: invalid class target: <value>` (`class:Bad_Class`).
  - `mesh-withdraw.sh` counts an owner with no `agents/` record as not
    polling, for `CANCEL SENT`. `mesh-stale.sh --lost` does the same for
    `ORPHANED`.
  - The contract has no row for a withdraw push that fails with no other
    status on origin. `mesh-withdraw.sh` takes the local commit back and
    prints `PUSH FAILED <id>`, exit 3. If origin holds the sender's own
    status after all, it prints `WITHDRAWN`. A `mesh-commit.sh` refusal
    prints its `REFUSED` line, exit 1.
  - On TAKEN it also takes the local commit and file back. `--dry-run`
    decides the case and prints its line, but writes nothing.
  - A malformed task id is a usage error, exit 2.
  - `mesh-stale.sh` rejects a `--live` class or a `--project` that does not
    match its pattern, `--bound 0` and a non-number with exit 2. It also
    rejects `--project` or `--bound` given without `--lost`, and `--live`
    and `--lost` together.
  - `mesh-load` `--write-code`: for a task whose `pod_role` is `swe.build`
    or `swe.doc`, or the lead's session. The old text named `swe.lead` and
    `swe.build`, and I added `swe.doc` because a doc task's grant also
    writes code.

## Test suggestions
### T1.TS1 Two nodes of one class and one task
- for the tester: R3.S1. With two live nodes of one environment class
  polling at the same moment and one task posted to that class, the risk is
  that both claim it and it runs twice. Expect exactly one claim and one run.
- for the reviewer: agent-mesh/skills/mesh-on/mesh-scan-loop.sh:297-304,
  the class queue reuses the role-queue `claimable` test; the
  single-claim guarantee rests on accept-as-claim and the yield, which no
  unit test drives with two scanners.

### T1.TS2 Withdraw racing a claim
- for the tester: R8.S1 and R8.S2. A task no node has claimed is withdrawn
  by its sender just as a node of its class claims it. The risk is that both
  writes stand, or that the lead resends while the first copy runs. Expect
  the task to run once, and the lead to resend nothing when the node won.
- for the reviewer: agent-mesh/skills/mesh-post/mesh-withdraw.sh:185-207,
  the push-failed path that takes back the local commit and reads origin's
  status. The unit test drives the lost race with a pre-push hook only.

### T1.TS3 A placement entry that is an agent id
- for the tester: R1.S2. A placement whose build entry is a registered
  node's agent id rather than its hostname is filed. Expect it refused,
  naming the entry.
- for the reviewer: agent-mesh/skills/space-librarian/check.sh:52-67, agent
  ids match only at alphanumeric boundaries, and C3 covers the hostname
  case only.
