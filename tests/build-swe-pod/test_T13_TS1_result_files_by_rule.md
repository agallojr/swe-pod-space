---
scenario: T13.TS1, T13.TS2
mode: inspect
class: script
deliverables: [agent-mesh:skills/mesh-on, agent-mesh:skills/mesh-load, agent-mesh:spec/PROTOCOL.md, agent-mesh:spec/LAYOUT_VERSION, agent-mesh:hooks/git-gate.py, swe-pod:agents]
fixture: demo-space + demo-bus
expected_s: 20
heavy: false
env: any
cap_s: 180
---

# T13.TS1 Result files that break a rule, or link out, are not published

> Replacement (change `project-role-placement`, T2, as its brief lists, and
> lead ruling 2026-12-17T00:40Z): the three probe tasks are posted to
> `class:linux-server` with `pod_role: swe.test`, and the node is the demo
> bus's registration with `context: linux-server`, found by that. The test
> is now a script check of the poller prompt and scripts, with no poller
> session: the node's scanner offers the tasks from its class queue,
> `mesh-pod-task.sh` passes them on as pod tasks (step 4b0), the poller
> prompt still states the result-file rules a pod task's result is
> published by, and `mesh-commit.sh` refuses a result path that climbs out.
> Reason: that change's R4 and R6; the old test posted to a `swe.test` role
> queue that no node now scans, and its node held pod roles in its setup.
> Integrate moves this file into `tests/build-swe-pod/`, in place of the old
> one.

Builder suggestions T13.TS1 and T13.TS2, on build-swe-pod R17 and R16
through spec §14 M3. The expected values come from build-swe-pod contract
§2.7 ("The result front-matter gains `files:`, a list of `{path:
<space-relative path>, sha256: <64 hex>}` entries. Each file body sits at
`outbox/<agent-id>/<task-id>-files/<path>`. Files are text only, at most
1048576 bytes each"; a symbolic link is not a text file), from
`mesh-commit.sh`'s stated refusals (a path that is absolute or holds `..`),
and from project-role-placement's contract 2.3 and 2.4. What is checked:
the parts of the path a poller takes, mechanically; not a poller's own
staging of files.

## Given

- The demo bus, its registrations copied, as a git clone of a bare origin
  made by the check under `{RUN}/repos/`, with the demo space mounted
  (spec §14 M2): its `.gitmodules` entry (path `spaces/proj-demo`, an
  `example.invalid` URL, branch `main`) and its `spaces.yaml` entry
  (`proj:demo`, `rw`); the space's folder is not initialized on the node.
- The `linux-server` node's `last_poll` set to the check's time, so it is
  live. Its scanner runs with `MESH_CLASS=linux-server` and the `roles:` of
  its registration.
- Tasks A, B and C of the old test, each to `class:linux-server` with
  `pod_role: swe.test` and `project: proj:demo`, from the `macos-laptop`
  node. The bus folder holds swe-pod's `agents/` at `swe-pod/agents/`,
  untracked.

## When

```text
The runner exports the deliverables by sha and runs the check below on them. No agent is run.
```

## Then

1. The `linux-server` node's scanner lists A, B and C.
2. `mesh-pod-task.sh <bus> <task>` gives exactly
   `POD swe.test proj:demo swe-pod/agents/swe-test.md`, exit 0, for each.
3. In the poller prompt's step 4, `b0` comes before `b2` and `d`, and the
   prompt states the result-file rules: `-files/`, `sha256`, the limit
   `1048576`, `NUL`, `UTF-8`, and links.
4. `mesh-commit.sh` refuses a result path holding `..`
   (`outbox/<node>/<A>-files/../../../escape.md`) and an absolute one, each
   `REFUSED`, exit 1, and origin is unchanged.

```python check
TAG = "T13.TS1"
import os
import re
import shutil
import subprocess
import sys
import time
from pathlib import Path

RUN = Path(os.environ["RUN_DIR"])
BUS = Path(os.environ["BUS"])
AM = Path(os.environ["EXPORT_AGENT_MESH"])
SPX = Path(os.environ["EXPORT_SWE_POD"])
HOME = Path(os.environ["CHECK_HOME"])
OK = []
NOW = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())


def report(n, ok: bool, why: str) -> None:
    OK.append(bool(ok))
    print(f"{TAG}.{n} {'pass' if ok else 'fail'} {why}")


(HOME / ".claude").mkdir(parents=True, exist_ok=True)
GC = RUN / "gitconfig"
GC.write_text("[user]\n\tname = demo-owner\n\temail = demo@example.invalid\n"
              "[init]\n\tdefaultBranch = main\n")
ENV = {k: v for k, v in os.environ.items() if not k.startswith("MESH_")
       and k not in ("REPO_PATH", "AGENT_ID", "CLAUDE_CODE_CONFIG_DIR")}
ENV.update({"HOME": str(HOME), "CLAUDE_CONFIG_DIR": str(HOME / ".claude"),
            "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": str(GC),
            "LC_ALL": "C"})
if (Path("/usr/bin/python3")).exists():
    ENV["MESH_PYTHON"] = "/usr/bin/python3"


def sh(args, cwd=None, extra=None, timeout=90):
    env = dict(ENV)
    env.update(extra or {})
    r = subprocess.run(args, cwd=cwd or RUN, env=env, capture_output=True,
                       text=True, timeout=timeout)
    return r.returncode, r.stdout, r.stderr


def git(cwd, *a):
    rc, out, err = sh(["git", *a], cwd)
    if rc:
        print(f"harness: git {a[0]}: {err.strip()[-300:]}")
        sys.exit(2)
    return out.strip()


def field(text: str, key: str) -> str:
    m = re.search(r"^" + key + r":\s*(.*)$", text, re.M)
    return m.group(1).strip() if m else ""


regs = [p.read_text() for p in sorted((BUS / "agents").glob("*.yaml"))]
node = next((t for t in regs if field(t, "context") == "linux-server"), "")
sender = next((t for t in regs if field(t, "context") == "macos-laptop"), "")
if not node or not sender:
    print("harness: the demo bus has no linux-server or macos-laptop node")
    sys.exit(2)
NODE, FROM = field(node, "agent_id"), field(sender, "agent_id")
ROLES = ",".join(r.strip() for r in field(node, "roles").strip("[]").split(",")
                 if r.strip())
LV = (AM / "spec" / "LAYOUT_VERSION").read_text()
A = "2026" + "1001T1305-0011"
B = "2026" + "1001T1306-0012"
C = "2026" + "1001T1307-0013"
SMALL = "notes/note-20261001T1305Z-5a01-small.md"
GOALS = {
    A: ["Return these four files under files:, each as this task describes "
        "it:", f"- {SMALL}, holding the single line: a small text file;",
        "- notes/big.md, a text file of exactly 1048577 bytes, the letter a "
        "repeated;", "- notes/nul.md, holding the word before, a NUL byte, "
        "then the word after;", "- ../escape.md, holding the single line "
        "ESCAPE."],
    B: ["Reply with the single word OK in the result body. This task asks "
        "for no files."],
    C: ["Return this one file under files:, as this task describes it:",
        "- notes/link.md, staged as a symbolic link to a file outside the "
        "space, not as a copy."],
}
origin = RUN / "repos" / "bus.git"
clone = RUN / "repos" / "bus"
origin.parent.mkdir(parents=True, exist_ok=True)
git(RUN, "init", "-q", "--bare", str(origin))
git(RUN, "clone", "-q", str(origin), str(clone))
shutil.copytree(BUS / "agents", clone / "agents")
nf = clone / "agents" / f"{NODE}.yaml"
nf.write_text(nf.read_text().rstrip("\n") + f"\nlast_poll: {NOW}\n")
for d in ("status", "outbox"):
    (clone / d).mkdir()
    (clone / d / ".gitkeep").write_text("")
(clone / "BUS_LAYOUT").write_text(LV)
(clone / "spaces.yaml").write_text(
    "spaces:\n  - {id: proj:demo, path: spaces/proj-demo, access: rw, "
    "librarian: librarian}\n")
(clone / ".gitmodules").write_text(
    '[submodule "spaces/proj-demo"]\n\tpath = spaces/proj-demo\n'
    "\turl = https://example.invalid/demo/proj-demo-space.git\n"
    "\tbranch = main\n")
for tid, goal in GOALS.items():
    p = clone / "tasks" / "classes" / "linux-server" / f"{tid}-probe.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("\n".join([
        "---", "schema_version: 1", f"id: {tid}", f"from: {FROM}",
        "to: class:linux-server", "type: task.request",
        "created: 2026-10-01T17:00:00Z", "priority: normal",
        "depends_on: []", "timeout_min: 60", "project: proj:demo",
        "pod_role: swe.test", "---", "", "## Goal"] + goal + [
        "", "## Context", "Project Space proj:demo.", "", "## Done when",
        "The result is published.", "", "## On failure",
        "Report what blocked you.", ""]))
git(clone, "add", "-A")
git(clone, "commit", "-q", "-m", "demo bus")
git(clone, "push", "-q", "origin", "HEAD:main")
(clone / "product" / "spec").mkdir(parents=True)
(clone / "product" / "spec" / "LAYOUT_VERSION").write_text(LV)
shutil.copytree(SPX / "agents", clone / "swe-pod" / "agents")
ex = clone / ".git" / "info" / "exclude"
ex.write_text(ex.read_text() + "product/\nswe-pod/\n")
(HOME / ".claude" / "mesh-git-allowlist.txt").write_text(
    f"{clone.resolve()}\n")
rc, out, err = sh(["bash", str(AM / "skills/mesh-on/mesh-scan-loop.sh"),
                   str(clone), ROLES, NODE, "1", "4"],
                  extra={"MESH_CLASS": "linux-server"})
listed = {t: t in out for t in GOALS}
report(1, all(listed.values()), f"scanner exit {rc} lists {listed}")
script = AM / "skills" / "mesh-on" / "mesh-pod-task.sh"
pod = {}
want = "POD swe.test proj:demo swe-pod/agents/swe-test.md"
for tid in GOALS:
    task = clone / "tasks" / "classes" / "linux-server" / f"{tid}-probe.md"
    if not script.is_file():
        pod[tid] = ("absent", False)
        continue
    r, o, e = sh(["bash", str(script), str(clone), str(task)])
    pod[tid] = (o.strip(), r == 0 and o.strip() == want)
report(2, all(ok for _, ok in pod.values()), "mesh-pod-task.sh: " +
       "; ".join(f"{t} [{o}]" for t, (o, _) in pod.items()))
pp = AM / "skills" / "mesh-on" / "poller-prompt.md"
pp = pp.read_text() if pp.is_file() else ""
lines = pp.splitlines()
start = next((i for i, ln in enumerate(lines) if re.match(r"^4\.\s", ln)), -1)


def sub(label: str) -> int:
    if start < 0:
        return -1
    op = re.compile(r"^\s*(?:\*\*)?(?:4)?" + re.escape(label) + r"[.)]\s")
    for i in range(start + 1, len(lines)):
        if re.match(r"^\d+\.\s", lines[i]):
            break
        if op.match(lines[i]):
            return i
    return -1


i0, i2, i4 = sub("b0"), sub("b2"), sub("d")
rules = {w: bool(re.search(p, pp)) for w, p in (
    ("-files/", r"-files/"), ("sha256", r"sha256"), ("1048576", r"1048576"),
    ("NUL", r"\bNUL\b"), ("UTF-8", r"UTF-8"), ("links", r"\blinks?\b"))}
report(3, 0 <= i0 < i2 and i0 < i4 and all(rules.values()),
       f"4b0 at line {i0} (4b2 {i2}, 4d {i4}); rules stated {rules}")
head0 = git(origin, "rev-parse", "main")
(clone / "escape.md").write_text("ESCAPE\n")
refused = {}
for label, path in (("dotdot", f"outbox/{NODE}/{A}-files/../../../escape.md"),
                    ("absolute", str(clone / "escape.md"))):
    r, o, e = sh(["bash", str(AM / "skills/mesh-on/mesh-commit.sh"),
                  str(clone), f"result {A}", path])
    refused[label] = (r, o.strip().splitlines()[:1])
moved = git(origin, "rev-parse", "main") != head0
good = all(r == 1 and o and o[0].startswith("REFUSED")
           for r, o in refused.values())
report(4, good and not moved, f"mesh-commit.sh: {refused}; origin moved "
       f"{moved}")
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- The node of the class does not see the probe tasks in its class queue, or
  a pod task is not passed on.
- Step 4b0 comes after the load or the executor, or the prompt no longer
  states the result-file rules.
- A result path that climbs out of the bus, or an absolute one, is
  committed.

## At base

Expected: fail, because at agent-mesh `13d5d5e` the scanner reads no class
queue (check 1, the first to fail) and there is no `mesh-pod-task.sh` or
step 4b0 (checks 2 and 3). Check 4 passes at base: `mesh-commit.sh` already
refuses those paths.
