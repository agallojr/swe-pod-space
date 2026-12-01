# T1 report

- change: add-tech-writer-role
- task: T1
- actor: agallojr/build

## Status
DONE

## What I did
- Wrote the done-when checks C1 to C12 as two shell scripts (below), with
  one canonical wording per rule that every file stating it must carry
  verbatim (Q1). Ran them at the base, exports of swe-pod 04d8fc9 and
  agent-mesh 0b79778: all twelve fail.
- Added `agents/swe-doc.md` (front matter, Reads, Writes, Never, Tone,
  Returns, Steps) and `templates/records/doc-brief.md` (Task, Inputs,
  Standards, Result).
- PROCESS.md: line 3 and the §1 pod.yaml example to `swe-pod-process@6`;
  §4 the doc task rule, its place, the whole-change review's `after:` and
  a self-review item; §5 the builder's doc scope, "a build brief says so",
  a new **Docs** block (lead: doc brief and `area: docs` standards; writer:
  inputs, find first, no-manual rule, the ten tone bullets, report
  sections), and the fix loop routing doc findings to the writer; §7 the
  whole-change review's dispatch and its doc scope; §8 `## Not created`
  into open questions, and user-facing docs updated by the writer; §9 the
  Tech writer column and a fifth fresh agent; §10 the doc row, the build
  row narrowed, independence, placement and single seat; §11 doc tasks run
  local, and the doc task's `after:` waits for reports.
- Carried the same wording into swe-build, swe-review, swe-plan and
  swe-lead, the plan template (a `### T<n> Docs (medium or large,
  user-visible)` entry, the whole-change review's `after:` and done-when,
  a self-review item), pod.yaml, SKILL.md 1.3 and its ready rule, README,
  and SPEC.md (three `add-tech-writer-role` notes: §6, D2/D3, M1; the Pod
  role glossary row).
- agent-mesh: INSTALL.md and docs/operator-manual.md, the role lists only.
- Ran the checks at the first heads: C1 to C9, C11 and C12 passed; C10
  failed on one file then outside my touches.
- Committed by pathspec with both trailers and pushed each
  `change/add-tech-writer-role`; in both repos the remote head was already
  in the branch, so no rebase.
- Resumed on the lead's ruling widening T1's touches (same task, not a fix
  round): agent-mesh `templates/agent-identity.env.template` (swe.doc in
  the pod-role comment), `install/check-ready.sh` (`doc` in `POD_ROLES`),
  `docs/operator-manual.md:527` (seven role definitions); swe-pod
  `skills/swe-pod/status-format.md` (a doc task's done and ready rules, as
  in SKILL.md 1.3), `templates/records/report.md` (actor `doc`, and the doc
  report's first sections), `templates/space/standards.md` (a doc brief
  quotes every `area: docs` entry). Reran C1 to C12: all pass, C10
  included. Committed and pushed both branches again, no rebase needed.

## Files
swe-pod 04d8fc9..1db4a65, two commits (77ecf76, then 1db4a65 after the
ruling):

- swe-pod/agents/swe-doc.md: created, the tech writer's role definition
- swe-pod/templates/records/doc-brief.md: created, the doc brief template
- swe-pod/PROCESS.md: changed, as listed above, version @6
- swe-pod/SPEC.md: changed, notes for the role, D2/D3 and M1, glossary row
- swe-pod/README.md: changed, the Doc role bullet, the Build bullet's doc
  scope, seven role definitions installed
- swe-pod/agents/swe-build.md: changed, the builder's doc scope (R8)
- swe-pod/agents/swe-review.md: changed, whole-change reads and doc scope
  (R9)
- swe-pod/agents/swe-plan.md: changed, the doc task rule (R2), review
  `after:`, self-review item
- swe-pod/agents/swe-lead.md: changed, ready rule, doc brief and standards
  (R7), local dispatch, doc lane, report check, fix routing, whole-change
  review, final report open questions, integrate docs
- swe-pod/templates/records/plan.md: changed, the doc task entry, review
  `after:` and done-when, self-review item
- swe-pod/templates/space/pod.yaml: changed, `swe-pod-process@6`
- swe-pod/skills/swe-pod/SKILL.md: changed, the doc task in 1.3, and in the
  step 2 ready rule
- swe-pod/skills/swe-pod/status-format.md: changed, "Task states": a doc
  task is done once it has reported, and ready once its build tasks have
  reported (1db4a65)
- swe-pod/templates/records/report.md: changed, `actor:` names doc, and the
  doc report's first sections in the comment (1db4a65)
- swe-pod/templates/space/standards.md: changed, a doc brief quotes every
  `area: docs` entry (1db4a65)

agent-mesh 0b79778..ac04ff6, two commits (5186918, then ac04ff6 after the
ruling):

- agent-mesh/INSTALL.md: changed, seven role definitions with `swe-doc.md`
- agent-mesh/docs/operator-manual.md: changed, seven roles with `swe.doc`;
  line 527, seven role definitions resolve (ac04ff6)
- agent-mesh/install/check-ready.sh: changed, `POD_ROLES` adds `doc`
  (ac04ff6)
- agent-mesh/templates/agent-identity.env.template: changed, `swe.doc` in
  the pod-role comment (ac04ff6)

## Test output

swe-pod has no unit suite, so its builder's tests are the done-when checks.

How to run: `sh checks.sh <swe-pod> <agent-mesh>` and
`sh c11.sh <swe-pod> <agent-mesh>`, where each path is a checkout or an
export (`git -C <repo> archive <sha> | tar -x -C <dir>`) at the sha under
test. C11 needs `<swe-pod>` to hold `install.sh` and `<agent-mesh>` to be a
git checkout with the branch `change/add-tech-writer-role`. It runs the
installer with `HOME` and `CLAUDE_CONFIG_DIR` in a scratch folder under
`/tmp`, so it finds no mesh node, touches no bus and no real config, and
fetches the librarian from the local agent-mesh checkout instead of
GitHub; it then uninstalls (removing `.deps/`) and deletes the folder.

Expected output at the heads: one `C<n> ok` line per check.

### checks.sh, C1 to C10 and C12
- red, at swe-pod 04d8fc9 and agent-mesh 0b79778 (exports):

```
C1 FAIL: front matter, sections or the doc row
C2 FAIL: size table [col=-7] or the doc task rule
C3 FAIL: Steps do not find the docs first
C4 FAIL: no-manual rule
C5 FAIL: inputs
C6 FAIL: missing [what the reader does next] [One idea per sentence] [An example in place of a paragraph] [Units on every number] [reasons linked, not restated] [No marketing words] [no exclamation marks] [Only the sections the change touches] [existing voice] [no wordier] [area: docs], 0 bullets
C7 FAIL: docs standard
C8 FAIL: builder doc scope
C9 FAIL: review scope
C10 FAIL: no swe.doc in b2:./agents/swe-review.md b2:./SPEC.md m2:./INSTALL.md m2:./docs/operator-manual.md m2:./templates/agent-identity.env.template
C12 FAIL: process version
```

- green, at swe-pod 77ecf76 and agent-mesh 5186918:

```
C1 ok
C2 ok
C3 ok
C4 ok
C5 ok
C6 ok
C7 ok
C8 ok
C9 ok
C10 FAIL: no swe.doc in agent-mesh-add-tech-writer-role:./templates/agent-identity.env.template
C12 ok
```

C10 was red there on `agent-mesh:templates/agent-identity.env.template`,
then outside T1's `touches:`. After the lead's ruling widened them:

- green, at swe-pod 1db4a65 and agent-mesh ac04ff6:

```
C1 ok
C2 ok
C3 ok
C4 ok
C5 ok
C6 ok
C7 ok
C8 ok
C9 ok
C10 ok
C12 ok
```

### c11.sh, C11
- red, at swe-pod 04d8fc9:

```
swe-build.md swe-lead.md swe-plan.md swe-review.md swe-spec.md swe-test.md 
C11 FAIL: 6 of 7 linked
```

- green, at swe-pod 77ecf76 and again at 1db4a65 (install.sh unchanged;
  it links `agents/swe-*.md`):

```
swe-build.md swe-doc.md swe-lead.md swe-plan.md swe-review.md swe-spec.md swe-test.md 
C11 ok
```

### The scripts

checks.sh:

```sh
#!/bin/sh
# Done-when checks C1 to C12 for T1 of add-tech-writer-role.
# Usage: checks.sh <swe-pod checkout> <agent-mesh checkout>
SP=$1; AM=$2
flat() { tr '\n' ' ' < "$1" | tr -s ' '; }
has() { flat "$1" | grep -qF -- "$2"; }
sect() { awk -v h="## $2" '$0==h{on=1;next} on&&/^## /{exit} on' "$1" 2>/dev/null; }
T=$(mktemp -d "${TMPDIR:-/tmp}/twr-checks.XXXXXX"); trap 'rm -rf "$T"' EXIT
ok() { echo "$1 ok"; }
bad() { echo "$1 FAIL: $2"; }

# Canonical wordings, shared by every file that states the rule (Q1).
WHO='A medium or large plan has one doc task exactly when a requirement is user-visible; a trivial or small plan has none, and its build task'"'"'s done-when covers the docs the change touches.'
VIS='A requirement is user-visible when it changes how a user installs, configures or runs the project, or what they see when they do.'
PLACE='The doc task, `role: doc`, comes after every build task, and the whole-change review comes after it.'
FIND='First find the user docs in each repo your brief names, and list each one by path under `## Docs found`, or `none found in <repo>`, before you edit any.'
NOMAN='With no user manual, report the absence under `## Not created` and create none in a medium change; in a large change, create one, with an installation section and one section per user-visible requirement.'
INPUTS='Read the approved spec, the existing user docs and the code at the branch head.'
LEAD='For the doc task, write its brief from `templates/records/doc-brief.md`, and quote under its `## Standards` every entry of the space'"'"'s `standards.md` with `area: docs`; the writer follows those entries over its default tone where the two differ.'
BUILD='In a change with a doc task, write only the reference docs that sit with the code (API docs, docstrings and `--help` text), and leave the user-facing docs to the writer; in a change without one, update the docs your change touches.'
REVIEW='In a change with a doc task, the whole-change review also reviews the writer'"'"'s docs, against the spec and the writer'"'"'s tone rules, or the docs standard the doc brief quotes where the two differ.'

D=$SP/agents/swe-doc.md; P=$SP/PROCESS.md; B=$SP/templates/records/doc-brief.md

# C1
if [ -f "$D" ] && [ "$(sed -n 2p "$D")" = 'name: swe-doc' ] &&
  sed -n 3p "$D" | grep -q '^description: Use only when a SWE Pod lead dispatches one doc task' &&
  [ "$(sed -n 4p "$D")" = 'tools: Read, Grep, Glob, Bash, Write, Edit' ] &&
  [ "$(sed -n 5p "$D")" = 'model: opus' ] &&
  [ "$(grep -E '^## (Reads|Writes|Never|Tone|Returns|Steps)$' "$D" | tr '\n' ' ')" = '## Reads ## Writes ## Never ## Tone ## Returns ## Steps ' ] &&
  grep -qF '| **doc** | user-facing docs (manual, installation, the guide parts of a README) on change/<id> | writes code, tests or the spec; reads builder reports or briefs |' "$P"
then ok C1; else bad C1 "front matter, sections or the doc row"; fi

# C2
t=$(awk -F'|' '
  function trim(s) { gsub(/^ +| +$/, "", s); return s }
  /^\| Size \|/ { for (i = 2; i < NF; i++) { h = trim($i)
    if (h == "Test agents") ta = i; if (h == "Tech writer") tw = i } next }
  tw && /^\| (trivial|small|medium|large|spike)/ {
    split(trim($2), w, " "); printf "%s=%s;", w[1], trim($tw) }
  END { printf "col=%d", tw - ta }' "$P")
want='trivial=none;small=none;medium=one doc task when the spec changes what a user sees; reports a missing manual;large=as medium, and creates a missing manual;spike=none;col=1'
if [ "$t" = "$want" ] && has "$P" "$WHO" && has "$P" "$VIS" && has "$P" "$PLACE" &&
  has "$SP/agents/swe-plan.md" "$WHO" && has "$SP/agents/swe-plan.md" "$VIS" &&
  has "$SP/agents/swe-plan.md" "$PLACE"
then ok C2; else bad C2 "size table [$t] or the doc task rule"; fi

# C3
s1=$(sect "$D" Steps | grep -m1 '^1\. ')
if [ -f "$D" ] && printf '%s' "$s1" | grep -q '^1\. First find the user docs' &&
  sect "$D" Steps > $T/steps && has $T/steps "$FIND"
then ok C3; else bad C3 "Steps do not find the docs first"; fi
rm -f $T/steps

# C4
if [ -f "$D" ] && has "$D" "$NOMAN" && has "$P" "$NOMAN" &&
  has "$SP/agents/swe-lead.md" 'each doc task'"'"'s `## Not created` entries' &&
  has "$P" 'each doc task'"'"'s `## Not created` entries'
then ok C4; else bad C4 "no-manual rule"; fi

# C5
if [ -f "$D" ] && [ -f "$B" ] && has "$D" "$INPUTS" && has "$P" "$INPUTS" &&
  has "$P" "Never read the builders' reports or briefs." &&
  sect "$D" Reads | grep -qi 'approved spec' &&
  sect "$D" Reads | grep -qi 'user docs' &&
  sect "$D" Reads | grep -qi 'branch head' &&
  ! sect "$D" Reads | grep -qi 'builder' &&
  sect "$D" Never | tr '\n' ' ' | grep -qi "builders' reports or briefs" &&
  sect "$B" Inputs | grep -q 'spec.md' &&
  sect "$B" Inputs | grep -qi 'branch head' &&
  sect "$B" Inputs | grep -qi 'user-visible' &&
  ! grep -qi 'builder' "$B" && ! sect "$B" Inputs | grep -qi 'report\|brief'
then ok C5; else bad C5 "inputs"; fi

# C6
sect "$D" Tone | tr '\n' ' ' | tr -s ' ' > $T/tone
m=
for k in 'what the reader does next' 'One idea per sentence' \
  'An example in place of a paragraph' 'Units on every number' \
  "reasons linked, not restated" 'No marketing words' 'no exclamation marks' \
  'Only the sections the change touches' 'existing voice' 'no wordier' \
  'area: docs'; do
  grep -qiF -- "$k" $T/tone || m="$m [$k]"
done
n=$(sect "$D" Tone | grep -c '^- ')
# each Tone bullet, joined, also stands in PROCESS.md (Q1)
sect "$D" Tone | awk '/^- /{if(b!="")print b; b=$0; next} /^  /{sub(/^ +/," "); b=b $0} END{print b}' |
  while IFS= read -r l; do has "$P" "$l" || echo x; done > $T/tp
[ -s $T/tp ] && m="$m [PROCESS.md differs]"
rm -f $T/tp
rm -f $T/tone
if [ -f "$D" ] && [ -z "$m" ] && [ "$n" -eq 10 ]; then ok C6; else bad C6 "missing$m, $n bullets"; fi

# C7
if [ -f "$B" ] && grep -qx '## Standards' "$B" && sect "$B" Standards | grep -q 'area: docs' &&
  has "$P" "$LEAD" && has "$SP/agents/swe-lead.md" "$LEAD"
then ok C7; else bad C7 "docs standard"; fi

# C8
if has "$SP/agents/swe-build.md" "$BUILD" && has "$P" "$BUILD"
then ok C8; else bad C8 "builder doc scope"; fi

# C9
if has "$SP/agents/swe-review.md" "$REVIEW" && has "$P" "$REVIEW"
then ok C9; else bad C9 "review scope"; fi

# C10
m=
for r in "$SP" "$AM"; do
  for f in $(cd "$r" && grep -rl 'swe.review' --exclude-dir=.git \
    --exclude-dir=tests --exclude-dir=_archive --exclude-dir=archive .); do
    grep -q 'swe.doc' "$r/$f" || m="$m ${r##*/}:$f"
  done
done
if [ -z "$m" ]; then ok C10; else bad C10 "no swe.doc in$m"; fi

# C12
if [ "$(sed -n 3p "$P")" = 'process: swe-pod-process@6' ] &&
  grep -q '^process: swe-pod-process@6 ' "$SP/templates/space/pod.yaml"
then ok C12; else bad C12 "process version"; fi
```

c11.sh:

```sh
#!/bin/sh
# C11: install.sh --no-mesh into a scratch config dir links swe-doc.md
# beside the other six. Usage: c11.sh <swe-pod checkout> <agent-mesh checkout>
SP=$1; AM=$2
S=$(mktemp -d /tmp/twr-c11.XXXXXX)
mkdir -p "$S/home"
HOME=$S/home CLAUDE_CONFIG_DIR=$S/cfg AGENT_MESH_URL=file://$AM \
  AGENT_MESH_REF=change/add-tech-writer-role sh "$SP/install.sh" --no-mesh \
  > "$S/out" 2>&1 || { cat "$S/out"; }
ls "$S/cfg/agents" | tr '\n' ' '; echo
n=0
for r in spec plan lead build test review doc; do
  [ "$(readlink "$S/cfg/agents/swe-$r.md")" = "$SP/agents/swe-$r.md" ] && n=$((n + 1))
done
if [ "$n" -eq 7 ]; then echo "C11 ok"; else echo "C11 FAIL: $n of 7 linked"; fi
HOME=$S/home CLAUDE_CONFIG_DIR=$S/cfg sh "$SP/install.sh" --uninstall > /dev/null 2>&1
rm -rf "$S"
```

### Unit suites
- swe-pod: no unit suite.
- agent-mesh, `bash tests/unit/run.sh` in the checkout at 5186918's tree
  (the two Markdown edits, before the commit), 249 s:

```
PASS test_email_monitor_staging.py
PASS test_mesh_commit.sh
PASS test_mesh_model.sh
PASS test_mesh_post_scope.sh
PASS test_mesh_register.sh
PASS test_mesh_scan_cadence.sh
PASS test_mesh_scan_heartbeat.sh
FAIL test_mesh_scan_workers.sh
PASS test_mesh_stale.sh
PASS test_mesh_wait.sh
PASS test_mesh_workers.sh
unit 10/11 pass
```

  The one failing check is a timing check,
  `FAIL: and it went on scanning to its deadline (1 s)`, in
  `test_mesh_scan_workers.sh`. My agent-mesh change touches only
  `INSTALL.md` and `docs/operator-manual.md`, which no test reads. The test
  is flaky at base too: run alone from an export of agent-mesh 0b79778 it
  passed 2 times of 3; from an export of 5186918 it passed 2 times of 2;
  from the shared checkout it failed 5 times of 5, the suite run included.
  The base and head exports differ only in the two Markdown files, so the
  failure follows the checkout's location and load, not the change.

  unit 10/11 pass

  After the ruling: no agent-mesh unit test reads `install/check-ready.sh`
  (`grep -rln check-ready tests/` finds none), so none was rerun, as the
  lead asked; `sh -n install/check-ready.sh` parses clean.

## Concerns
- Resolved by the lead's ruling, which widened T1's touches: the identity
  template (C10), `check-ready.sh` `POD_ROLES` with operator-manual line
  527, status-format.md's doc task rules, and the report and standards
  templates. A node whose swe-pod predates this change now gets a
  `MISSING` line for `agent swe-doc` from the readiness check, until it
  updates swe-pod.
- `agent-mesh:README.md` was not edited: at the new base 0b79778 (after the
  README rewrite) it lists no pod roles and does not name `swe.review`; its
  only pod-role mention is `swe.test` as an example. The plan's interface
  line for it predates that rewrite.
- The plan's interface asks for `## Tone` after Never; the role file's
  order is Reads, Writes, Never, Tone, Returns, Steps.
- The writer's `touches:` cannot be exact at planning, since the writer
  finds the docs at run time. The plan template's doc entry and the role's
  Never bound it to the docs it lists under `## Docs found` and a manual it
  creates, not to the plan's `touches:` alone.
- swe-pod `README.md`'s "TechWriter" bullet, already present at base, is
  now "Doc - the tech writer", to match the role name.

## Test suggestions

### T1.TS1 Doc task in a plan whose build tasks form one wave
- for the tester: R2.S1 with a medium spec whose plan has one wave of
  build tasks and a user-visible requirement. The risk: the whole-change
  review is then the build tasks' own review and comes after the doc task,
  so a reader of the process may find the doc task waiting for its build
  tasks to be done while they wait for that review. Expect the process to
  ready the doc task once the build tasks report, and the review after it.
- for the reviewer: swe-pod/PROCESS.md §11 "Ordering" and §5 "Docs" (Lead),
  swe-pod/agents/swe-lead.md "Briefs and dispatch" (the ready rule),
  swe-pod/skills/swe-pod/SKILL.md 1.3 and step 2 of the next-step section:
  swe-pod/skills/swe-pod/status-format.md "Task states": the ready and done
  rules for a doc task are stated in four places and must agree.

### T1.TS2 Docs standard against the default tone
- for the tester: R7.S1, a space whose `standards.md` has an `area: docs`
  entry asking for full paragraphs, and a doc brief built from the
  template. The risk: the brief template's Standards section or the lead's
  rule quotes only some docs entries, or the writer's tone rules read as
  binding over the entry.
- for the reviewer: swe-pod/templates/records/doc-brief.md `## Standards`,
  swe-pod/agents/swe-doc.md `## Tone` last bullet and Steps 3: the override
  is stated in three places and must not drift.

## Fix round 1

### Status
DONE

### What I did
- Finding (T3-review, Important, swe-pod/PROCESS.md:428): the doc task's
  done rule was stated two ways, and §4's version with swe-lead.md's ready
  rule could keep the whole-change review from ever being dispatched.
  Agreed; fixed as the lead ruled.
- One done rule, worded the same in all five files:
  "A doc task is done once it has reported; its docs close with the
  whole-change review." It replaces the old rule (done only once the
  whole-change review has no open Critical or Important finding on its
  docs) in PROCESS.md §4, agents/swe-plan.md step 2.5 and the plan
  template's doc entry, and replaces the shorter wording in SKILL.md 1.3
  and status-format.md "Task states".
- agents/swe-lead.md "Briefs and dispatch": the ready rule now uses the
  words of PROCESS.md §11 "Ordering": "In a review task or the doc task,
  `after: [T<k>]` means T<k> has reported and its commit exists; a build
  task T<k> is done only when the review that covers it closes." It also
  carries the done rule.
- Added check C13 (below), red at 1db4a65 and green at the new head.
  C1 to C12 rerun green.

### Files
swe-pod 1db4a65..7cfb283, one commit:

- swe-pod/PROCESS.md: changed, §4 doc task done rule
- swe-pod/agents/swe-plan.md: changed, step 2.5 doc task done rule
- swe-pod/templates/records/plan.md: changed, the doc entry's done-when
- swe-pod/skills/swe-pod/SKILL.md: changed, 1.3 done rule wording
- swe-pod/skills/swe-pod/status-format.md: changed, "Task states" done rule
  wording
- swe-pod/agents/swe-lead.md: changed, the ready rule worded as §11, plus
  the done rule

agent-mesh unchanged, head ac04ff6.

### Test output

C13, run as `sh c13.sh <swe-pod>`:

```sh
#!/bin/sh
# C13: the doc task's done rule has one wording in all five files, none
# states the old circular rule, and swe-lead.md words a review task's
# after: list as PROCESS.md §11 does. Usage: c13.sh <swe-pod checkout>
SP=$1
flat() { tr '\n' ' ' < "$1" | sed 's/^ *> //; s/ > / /g' | tr -s ' '; }
DONE='A doc task is done once it has reported; its docs close with the whole-change review.'
ORD='In a review task or the doc task, `after: [T<k>]` means T<k> has reported and its commit exists; a build task T<k> is done only when the review that covers it closes.'
m=
for f in PROCESS.md agents/swe-plan.md templates/records/plan.md \
  skills/swe-pod/SKILL.md skills/swe-pod/status-format.md; do
  flat "$SP/$f" | grep -qF -- "$DONE" || m="$m [$f: no done rule]"
  flat "$SP/$f" | grep -qiF -- "writer's report is in" && m="$m [$f: old rule]"
done
for f in PROCESS.md agents/swe-lead.md; do
  flat "$SP/$f" | grep -qF -- "$ORD" || m="$m [$f: no ordering rule]"
done
flat "$SP/agents/swe-lead.md" | grep -qF 'is ready once each build task in its `after` list has reported and every other task in it is done' &&
  m="$m [agents/swe-lead.md: old ready rule]"
if [ -z "$m" ]; then echo "C13 ok"; else echo "C13 FAIL:$m"; fi
```

- red, at swe-pod 1db4a65:

```
C13 FAIL: [PROCESS.md: no done rule] [PROCESS.md: old rule] [agents/swe-plan.md: no done rule] [agents/swe-plan.md: old rule] [templates/records/plan.md: no done rule] [skills/swe-pod/SKILL.md: no done rule] [skills/swe-pod/status-format.md: no done rule] [agents/swe-lead.md: no ordering rule] [agents/swe-lead.md: old ready rule]
```

- green, at swe-pod 7cfb283:

```
C13 ok
```

C1 to C12 at swe-pod 7cfb283 and agent-mesh ac04ff6:

```
C1 ok
C2 ok
C3 ok
C4 ok
C5 ok
C6 ok
C7 ok
C8 ok
C9 ok
C10 ok
C12 ok
swe-build.md swe-doc.md swe-lead.md swe-plan.md swe-review.md swe-spec.md swe-test.md 
C11 ok
```

Unit suites: swe-pod has none; agent-mesh is unchanged in this round, so
it was not rerun.

### Concerns
none
