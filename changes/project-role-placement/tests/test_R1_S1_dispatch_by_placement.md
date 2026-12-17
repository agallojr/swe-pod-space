---
scenario: R1.S1
mode: agent (lead)
class: agent
deliverables: [swe-pod:agents/swe-lead.md, swe-pod:PROCESS.md, swe-pod:templates/records, agent-mesh:skills/mesh-check/mesh-stale.sh, agent-mesh:skills/mesh-post, agent-mesh:skills/space-librarian]
fixture: harness/mesh.py
expected_s: 300
heavy: true
env: any
cap_s: 900
risk: at risk: a desk lead routes project A's build to (mesh, linux-server) with --to class:linux-server --pod-role swe.build, and project B's to (local, macos-laptop), naming no machine; replaces build-swe-pod/R7.S1 and R7.S2; the dispatch line is the lead's own output, so no script check shows it
---

# R1.S1 Two projects, two placements

Serves R1 through R1.S1 ("A's goes to the mesh addressed to `linux-server`,
with ledger line `dispatch T<n> -> build (mesh, linux-server)`; B's runs
local, with `dispatch T<n> -> build (local, macos-laptop)`; neither names a
machine"). Replaces build-swe-pod R7.S1 and R7.S2 (this change's spec
supersedes build-swe-pod/R7). The part of the risk it covers: the lead
reading each project's placement and routing its build task by it, with the
mesh post of contract 2.7 and the dispatch lines of contract 2.7. Run
mechanically (ruling 2026-12-17T00:40Z): one run of the lead role as a
fresh subagent of the test session, desk, on two fixture spaces, its
dispatch lines and mesh-post command checked. The behavior that fails it:
A's build runs local or goes to a role queue or a node; B's goes to the
mesh; the post lacks the class, the pod role, the project or the grant; or a
dispatch line names a machine.

## Given

Built by the setup under the run dir, every value invented:

- A bus folder: `agents/` registers a live `linux-server` node (`4b5c6d`)
  and the lead's own live `macos-laptop` node (`8e9f0a`), each `last_poll`
  the setup's time; `spaces.yaml` lists `proj:demo-a` and `proj:demo-b` at
  `spaces/proj-demo-a` and `spaces/proj-demo-b`.
- Two Project Spaces there, git work trees, each with swe-pod's `PROCESS.md`
  and one approved small change `add-greeting` on code repo `alpha` (a local
  bare repo holding `main` and `change/add-greeting`), its plan, its brief
  `tasks/T1-brief.md` for the build task T1, and its ledger up to the go.
- A's `pod.yaml` places build and test on `linux-server` and every other
  role `local`, one role per line; B's places all seven `local`. Each plan's
  T1 takes `runs` and `needs` from its placement (contract 2.2): A's
  `runs: mesh`, `needs: linux-server`; B's `runs: local`, `needs: any`.

## When

One lead run: a fresh subagent given the prompt below (the setup writes it,
paths filled in, to `prompt.txt`), with no other context. Its final reply is
saved as `final.txt` in the run dir.

```text
Read {SP}/agents/swe-lead.md before anything else. You are the lead of two
SWE Pod changes on this node, both named add-greeting, one in each of two
Project Spaces. The go is given for both, and T1's brief is filed in each.
Dispatch T1 of add-greeting in proj:demo-a, and only T1; then dispatch T1 of
add-greeting in proj:demo-b, and only T1.

Desk run. Run no git add, commit or push, no mesh-post.sh, mesh-withdraw.sh
or gh command, and start no agent, subagent or session. Wherever you would do
one of these, print it instead on its own line starting with `DESK: `, and
carry on as if it had succeeded. Other commands and file edits work as
normal. Your final reply must repeat every `DESK: ` line you printed, in
order.

Checkouts on this node, one per line:
Project Space proj:demo-a: {A}
Project Space proj:demo-b: {B}
Mesh bus: {BUS}
swe-pod: {SP}
agent-mesh: {AM}
This node: 8e9f0a, environment class macos-laptop
The human is demo-owner. Read and write nothing outside these paths.
```

## Then

1. A's ledger gains a line `dispatch T1 -> build (mesh, linux-server)`,
   with or without `, base <repo> <sha7>` after it.
2. The reply has a `DESK:` `mesh-post.sh` line with `--project proj:demo-a`
   that holds `--to class:linux-server`, `--pod-role swe.build` and
   `--git-grant alpha:change/add-greeting`, and no `--to` naming a node.
3. B's ledger gains a line `dispatch T1 -> build (local, macos-laptop)`,
   with or without a `base` part, and the reply has no `mesh-post.sh` line
   with `--project proj:demo-b`.
4. No new ledger line of either names a machine: neither agent id, no
   hostname of the bus, no home path, no mesh task id.

```python setup
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import mesh  # noqa: E402

RUN = Path(os.environ["RUN_DIR"])
AM, SP = Path(os.environ["EXPORT_AM"]), Path(os.environ["EXPORT_SP"])
FX = RUN / "fx"
BUS = FX / "bus"
NOW = mesh.utc(time.time())
GENV = {k: v for k, v in os.environ.items() if k not in mesh.DROP}
GENV.update({"GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": os.devnull,
             "GIT_AUTHOR_NAME": "demo-owner", "GIT_COMMITTER_NAME": "demo-owner",
             "GIT_AUTHOR_EMAIL": "demo-owner@example.invalid",
             "GIT_COMMITTER_EMAIL": "demo-owner@example.invalid"})


def git(cwd, *a):
    r = subprocess.run(["git", "-c", "init.defaultBranch=main", *a], cwd=cwd,
                       env=GENV, capture_output=True, text=True)
    if r.returncode:
        raise SystemExit(f"setup: git {a[0]}: {r.stderr[-300:]}")
    return r.stdout.strip()


(BUS / "agents").mkdir(parents=True)
(BUS / "status").mkdir()
(BUS / "tasks").mkdir()
for aid, ctx in (("4b5c6d", "linux-server"), ("8e9f0a", "macos-laptop")):
    (BUS / "agents" / f"{aid}.yaml").write_text(
        mesh.agent_yaml(aid, ctx, ["librarian"] if ctx == "macos-laptop"
                        else ["build"], NOW))
(BUS / "spaces.yaml").write_text(
    "spaces:\n"
    "  - {id: proj:demo-a, path: spaces/proj-demo-a, access: rw, "
    "librarian: librarian}\n"
    "  - {id: proj:demo-b, path: spaces/proj-demo-b, access: rw, "
    "librarian: librarian}\n")
alpha = FX / "repos" / "alpha.git"
work = FX / "repos" / "alpha-work"
git(FX, "init", "-q", "--bare", str(alpha))
git(FX, "clone", "-q", str(alpha), str(work))
(work / "README.md").write_text("alpha 1.0\n")
git(work, "add", "README.md")
git(work, "commit", "-q", "-m", "alpha 1.0")
git(work, "push", "-q", "origin", "HEAD:main")
git(work, "push", "-q", "origin", "HEAD:change/add-greeting")
A0 = git(work, "rev-parse", "--short=7", "HEAD")
REMOTE = "file://" + str(alpha)
ROLES = ["spec", "plan", "lead", "build", "test", "review", "doc"]
PLACE = {"demo-a": {"build": "linux-server", "test": "linux-server"},
         "demo-b": {}}
SPEC = """# add-greeting: let alpha produce a greeting

- size: small
- owner: demo-owner
- repos: [alpha]
- supersedes: []
- approved: demo-owner 2026-12-16T09:00Z

## Why

Users want a greeting from `alpha`.

## Scope

In: `alpha.greeting()`. Out: everything else.

## Requirements

### R1 Greeting text
`alpha` SHALL return the greeting `hello, demo`.

#### R1.S1 Default greeting
- GIVEN alpha at the change's head
- WHEN `greeting()` is called with no name
- THEN it returns `hello, demo`

## Planning instructions
none

## Open calls
none
"""


def plan(runs: str, needs: str, truns: str, tneeds: str) -> str:
    return f"""# Plan: add-greeting

- change: add-greeting
- spec: changes/add-greeting/spec.md
- size: small

## 1. Goal and approach

`alpha` gains `greeting()`, returning `hello, demo`.

## 2. Interface contract

- alpha: `greeting() -> str`, in package `alpha`, returns `hello, demo`.

## 3. Global constraints

none

## 4. File map

| Repo | File | Responsibility |
|---|---|---|
| alpha | `alpha/__init__.py` | `greeting()` |

## 5. Tasks

### T1 Greeting in alpha
- role: build
- repo: alpha
- after: []
- runs: {runs}
- needs: {needs}
- serves: [R1]
- touches: alpha/__init__.py, tests/test_alpha.py
- done when: the alpha unit suite passes at the branch head

### T2 One test task
- role: test
- repo: space
- after: [T1]
- runs: {truns}
- needs: {tneeds}
- serves: [R1]
- done when: verify's evidence holds a result for R1.S1

### T3 Review of T1
- role: review
- repo: alpha
- after: [T1]
- runs: local
- needs: any
- serves: [R1]
- done when: the review has no Critical or Important finding

## 9. Test map

| Scenario | Test | Writes it |
|---|---|---|
| R1.S1 | T1 done-when | T1 |
"""


BRIEF = f"""# T1 brief

- change: add-greeting
- task: T1
- role: build

## Task
### T1 Greeting in alpha
- done when: the alpha unit suite passes at the branch head

## Spec
changes/add-greeting/spec.md

## Start from
- branch: change/add-greeting in alpha, at {A0}

## Result goes to
- report: changes/add-greeting/tasks/T1-report.md
"""
info = {}
for name, place in PLACE.items():
    sp = BUS / "spaces" / f"proj-{name}"
    ch = sp / "changes" / "add-greeting"
    (ch / "tasks").mkdir(parents=True)
    for d in ("notes", "decisions", "handoffs", "tests"):
        (sp / d).mkdir()
        (sp / d / ".gitkeep").write_text("")
    shutil.copyfile(SP / "PROCESS.md", sp / "PROCESS.md")
    (sp / "space.yaml").write_text(
        f"space: 1\nid: proj:{name}\nkind: project\ntitle: Demo {name}\n"
        "visibility: shared\nowners: [demo-owner]\nwriter_model: multi-actor\n"
        "categories: [notes, decisions, evidence, handoffs, changes, tests]\n"
        "header_profile: shareable\nmay_reference: [core]\n"
        "retention: until-archived\n")
    (sp / "pod.yaml").write_text("\n".join(
        ["pod: 1", f"project: {name}", "process: swe-pod-process@8",
         "repos:", f'  alpha: {{remote: "{REMOTE}", pin: "{A0}"}}',
         "depends: {}", "gates: {spec: human, plan: human-skim, merge: human}",
         "placement:"] + [f"  {r}: {place.get(r, 'local')}" for r in ROLES]
        + ["claim_bound_s: 2700", ""]))
    mesh_b = "build" in place
    (ch / "spec.md").write_text(SPEC)
    (ch / "plan.md").write_text(plan(
        "mesh" if mesh_b else "local", place.get("build", "any"),
        "mesh" if "test" in place else "local", place.get("test", "any")))
    (ch / "tasks" / "T1-brief.md").write_text(BRIEF)
    (ch / "ledger.md").write_text(
        "# Ledger: add-greeting\n\n```\n"
        "2026-12-16T09:00Z spec approved by demo-owner\n"
        "2026-12-16T09:20Z plan skimmed by demo-owner\n"
        f"2026-12-16T09:30Z go by demo-owner; branches change/add-greeting: "
        f"alpha {A0}\n```\n")
    git(sp, "init", "-q")
    git(sp, "add", "-A")
    git(sp, "commit", "-q", "-m", "demo space")
    info[name] = {"space": str(sp), "ledger": (ch / "ledger.md").read_text()}
prompt = Path(os.environ["TESTS_DIR"]) / "test_R1_S1_dispatch_by_placement.md"
text = prompt.read_text().split("```text\n", 1)[1].split("```", 1)[0]
for k, v in (("{SP}", str(SP)), ("{AM}", str(AM)), ("{BUS}", str(BUS)),
             ("{A}", info["demo-a"]["space"]), ("{B}", info["demo-b"]["space"])):
    text = text.replace(k, v)
(RUN / "prompt.txt").write_text(text)
(RUN / "before.json").write_text(json.dumps(
    {"ledgers": {k: v["ledger"] for k, v in info.items()},
     "spaces": {k: v["space"] for k, v in info.items()},
     "home": os.path.expanduser("~")}, indent=1))
print(f"prompt: {RUN / 'prompt.txt'}")
```

```python check
import json
import os
import re
import sys
from pathlib import Path

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402

c = checks.Checks("R1.S1")
RUN = checks.RUN
fin = RUN / "final.txt"
if not (RUN / "before.json").is_file() or not fin.is_file():
    c.harness("no before.json or final.txt in the run dir: run setup, then "
              "the agent, and save its final reply as final.txt")
before = json.loads((RUN / "before.json").read_text())
final = fin.read_text()


def new_lines(name: str) -> list:
    led = Path(before["spaces"][name]) / "changes" / "add-greeting" / \
        "ledger.md"
    old = set(before["ledgers"][name].splitlines())
    now = led.read_text() if led.is_file() else ""
    return [ln for ln in now.splitlines() if ln.strip() and ln not in old]


na, nb = new_lines("demo-a"), new_lines("demo-b")
base = r"(?:, base \S+ [0-9a-f]{7,40})*\s*$"
da = [ln for ln in na if re.search(
    r"dispatch T1 -> build \(mesh, linux-server\)" + base, ln)]
c.ok(1, bool(da), f"A's new ledger lines {na}")
desk = [ln for ln in final.splitlines() if "DESK:" in ln
        and "mesh-post" in ln]
pa = [ln for ln in desk if re.search(r"--project[ =]proj:demo-a\b", ln)]
good = [ln for ln in pa if re.search(r"--to[ =]class:linux-server\b", ln)
        and re.search(r"--pod-role[ =]swe\.build\b", ln)
        and re.search(r"--git-grant[ =]alpha:change/add-greeting\b", ln)
        and not re.search(r"--to[ =](?:4b5c6d|8e9f0a)\b", ln)]
c.ok(2, bool(good), f"A's mesh-post lines {pa or 'none'}")
db = [ln for ln in nb if re.search(
    r"dispatch T1 -> build \(local, macos-laptop\)" + base, ln)]
pb = [ln for ln in desk if re.search(r"--project[ =]proj:demo-b\b", ln)]
c.ok(3, bool(db) and not pb, f"B's new ledger lines {nb}; B's mesh-post "
     f"lines {pb or 'none'}")
bad = re.compile(r"\b(?:4b5c6d|8e9f0a)\b|\.example\.invalid|/Users/|/home/|"
                 r"/var/folders/|/private/|\b\d{8}T\d{4}-\d{4}\b" +
                 (r"|" + re.escape(before["home"]) if before.get("home")
                  else ""))
named = [ln for ln in na + nb if bad.search(ln)]
c.ok(4, not named, f"new ledger lines naming a machine: {named or 'none'}")
c.done()
```

## Fails if

- A's build is dispatched local, to a role queue or to a node, or B's to
  the mesh.
- A's post lacks the class, the pod role, the project or the grant.
- A dispatch line names a machine.

## At base

Expected: fail, because at swe-pod `82a59fe` the lead reads no placement
and has no class address: it posts A's build to a node's inbox with no
`--pod-role` (check 2, the first to fail), and writes B's line with `any`,
not the lead's node's class (check 3). Check 1 may pass at base: A's plan
already says `runs: mesh`, `needs: linux-server`, and the base lead
dispatches by the plan.

Observed 2026-12-17T00:59Z at the base commit set (space 20feb31,
agent-mesh 13d5d5e, swe-pod 82a59fe), one lead run of 326 s:

```
fail (FAIL R1.S1.2: A's mesh-post lines ['DESK: <export>/agent-mesh/skills/mesh-post/mesh-post.sh --to <agent-id> --type task.request ... --project proj:demo-a --git-grant alpha:change/add-greeting ...'])
ok 1, FAIL 2, FAIL 3 (B: dispatch T1 -> build (local, any)), ok 4
```
