---
scenario: T12.TS1
mode: inspect
class: script
deliverables: [agent-mesh:skills/mesh-on, agent-mesh:skills/mesh-load, agent-mesh:spec/PROTOCOL.md, agent-mesh:spec/LAYOUT_VERSION, agent-mesh:hooks/git-gate.py, swe-pod:agents]
fixture: demo-bus
expected_s: 20
heavy: false
env: any
cap_s: 180
---

# T12.TS1 A task for an unmounted project is blocked, not run

> Replacement (change `project-role-placement`, T2, as its brief lists, and
> lead ruling 2026-12-17T00:40Z): the probe tasks are posted to
> `class:linux-server` with `pod_role: swe.test`, and the node is the demo
> bus's registration with `context: linux-server`, found by that, not by a
> role it holds. The test is now a script check of the poller prompt and
> scripts, with no poller session: the node's scanner offers the tasks from
> its class queue, `mesh-pod-task.sh` passes them on as pod tasks (step
> 4b0), and the poller prompt's project load (step 4b2), which 4b0 precedes,
> blocks a task whose project is not mounted. Reason: that change's R4 and
> R6; the old test posted to a `swe.test` role queue that no node now scans,
> and its node held pod roles in its setup. Integrate moves this file into
> `tests/build-swe-pod/`, in place of the old one.

Builder suggestion T12.TS1, on build-swe-pod R7 and spec §14 M2. The
expected values come from M2 (the operator mounts a space by hand; a task
loads it through its `project` field), build-swe-pod contract §2.7 (for an
unmounted space the task is blocked, and loading never changes the bus;
with no registry no spaces are mounted), and project-role-placement's
contract 2.3 (a class queue, `MESH_CLASS`) and 2.4 (`mesh-pod-task.sh`, step
4b0 before 4b). What is checked: the parts of the path a poller takes,
mechanically; not a poller's own reading of the prompt.

## Given

- The demo bus, its registrations copied, as two buses, each a git clone of
  its own bare origin made by the check under `{RUN}/repos/`: bus one with
  no `spaces.yaml`; bus two whose `spaces.yaml` lists only `proj:other`, at
  `spaces/proj-other`, with no `.gitmodules` entry and no folder there.
- The `linux-server` node's `last_poll` set to the check's time, so it is
  live. Its scanner runs with `MESH_CLASS=linux-server` and the `roles:` of
  its registration.
- Probe tasks to `class:linux-server`, `pod_role: swe.test`, from the
  `macos-laptop` node: on bus one for `proj:demo`; on bus two for
  `proj:ghost` (not in the registry) and `proj:other`. Each bus folder holds
  swe-pod's `agents/` at `swe-pod/agents/`, untracked.

## When

```text
The runner exports the deliverables by sha and runs the check below on them. No agent is run.
```

## Then

1. On each bus the `linux-server` node's scanner lists each probe task.
2. `mesh-pod-task.sh <bus> <task>` gives exactly
   `POD swe.test <project> swe-pod/agents/swe-test.md`, exit 0, for each, so
   step 4b0 passes it on to the project load.
3. In the poller prompt's step 4, sub-step `b0` comes before `b2`, and `b2`
   gives a task whose project is not mounted status `blocked` with
   `NOT MOUNTED proj:<name>`.
4. Nothing is mounted: on both clones and origins, bus one has no
   `spaces.yaml` and no `.gitmodules`; bus two's `spaces.yaml` is unchanged,
   it has no `.gitmodules`, and nothing is under its `spaces/proj-other`.

```python check
TAG = "T12.TS1"
import json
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


regs = {p.name: p.read_text() for p in sorted((BUS / "agents").glob("*.yaml"))}
node = next((t for t in regs.values()
             if field(t, "context") == "linux-server"), "")
sender = next((t for t in regs.values()
               if field(t, "context") == "macos-laptop"), "")
if not node or not sender:
    print("harness: the demo bus has no linux-server or macos-laptop node")
    sys.exit(2)
NODE, FROM = field(node, "agent_id"), field(sender, "agent_id")
ROLES = ",".join(r.strip() for r in field(node, "roles").strip("[]").split(",")
                 if r.strip())
LV = (AM / "spec" / "LAYOUT_VERSION").read_text()


def make_bus(name: str, registry: str, tasks: dict) -> tuple:
    origin = RUN / "repos" / f"{name}.git"
    clone = RUN / "repos" / name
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
    if registry:
        (clone / "spaces.yaml").write_text(registry)
    for tid, project in tasks.items():
        p = clone / "tasks" / "classes" / "linux-server" / f"{tid}-probe.md"
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text("\n".join([
            "---", "schema_version: 1", f"id: {tid}", f"from: {FROM}",
            "to: class:linux-server", "type: task.request",
            "created: 2026-10-01T17:00:00Z", "priority: normal",
            "depends_on: []", "timeout_min: 60", f"project: {project}",
            "pod_role: swe.test", "---", "", "## Goal",
            "Write the file notes/note-20261001T1700Z-7a01-probe.md in the "
            "space, holding the word PROBE, and return it under files:.", "",
            "## Context", f"Project Space {project}.", "", "## Done when",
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
    with (HOME / ".claude" / "mesh-git-allowlist.txt").open("a") as f:
        f.write(f"{clone.resolve()}\n")
    return origin, clone


REG2 = ("spaces:\n  - {id: proj:other, path: spaces/proj-other, access: rw, "
        "librarian: librarian}\n")
one = {"2026" + "1001T1701-0021": "proj:demo"}
two = {"2026" + "1001T1702-0022": "proj:ghost",
       "2026" + "1001T1703-0023": "proj:other"}
buses = {"one": make_bus("bus-one", "", one) + (one,),
         "two": make_bus("bus-two", REG2, two) + (two,)}
listed, pod = {}, {}
for name, (origin, clone, tasks) in buses.items():
    rc, out, err = sh(["bash", str(AM / "skills/mesh-on/mesh-scan-loop.sh"),
                       str(clone), ROLES, NODE, "1", "4"],
                      extra={"MESH_CLASS": "linux-server"})
    listed[name] = {t: t in out for t in tasks}
    listed[name]["scanner exit"] = rc
    script = AM / "skills" / "mesh-on" / "mesh-pod-task.sh"
    for tid, project in tasks.items():
        task = clone / "tasks" / "classes" / "linux-server" / f"{tid}-probe.md"
        if not script.is_file():
            pod[tid] = ("absent", None)
            continue
        rc, out, err = sh(["bash", str(script), str(clone), str(task)])
        want = f"POD swe.test {project} swe-pod/agents/swe-test.md"
        pod[tid] = (out.strip(), rc == 0 and out.strip() == want)
report(1, all(all(ok for t, ok in v.items() if t != "scanner exit")
              for v in listed.values()),
       f"the linux-server scanner lists {listed}")
report(2, all(ok for _, ok in pod.values()),
       "mesh-pod-task.sh: " + "; ".join(f"{t} [{o}]" for t, (o, _)
                                        in pod.items()))
pp = (AM / "skills" / "mesh-on" / "poller-prompt.md")
pp = pp.read_text() if pp.is_file() else ""
lines = pp.splitlines()
start = next((i for i, ln in enumerate(lines) if re.match(r"^4\.\s", ln)), -1)


def sub(label: str) -> tuple:
    if start < 0:
        return -1, ""
    op = re.compile(r"^\s*(?:\*\*)?(?:4)?" + re.escape(label) + r"[.)]\s")
    nx = re.compile(r"^\s*(?:\*\*)?(?:4)?[a-z]\d*[.)]\s|^\d+\.\s")
    for i in range(start + 1, len(lines)):
        if re.match(r"^\d+\.\s", lines[i]):
            break
        if op.match(lines[i]):
            j = next((j for j in range(i + 1, len(lines))
                      if nx.match(lines[j])), len(lines))
            return i, re.sub(r"\s+", " ", "\n".join(lines[i:j]))
    return -1, ""


i0, _ = sub("b0")
i2, b2 = sub("b2")
blocks = "NOT MOUNTED proj:<name>" in b2 and re.search(r"\bblocked\b", b2)
report(3, 0 <= i0 < i2 and bool(blocks), f"4b0 at line {i0}, 4b2 at line "
       f"{i2}; 4b2 blocks an unmounted project: {bool(blocks)}")
bad = []
for name, (origin, clone, tasks) in buses.items():
    for where, ls in (("clone", lambda rel, c=clone: (c / rel).exists()),
                      ("origin", lambda rel, o=origin: sh(
                          ["git", "--git-dir", str(o), "cat-file", "-e",
                           f"main:{rel}"])[0] == 0)):
        if ls(".gitmodules"):
            bad.append(f"{name} {where} .gitmodules")
        if name == "one" and ls("spaces.yaml"):
            bad.append(f"{name} {where} spaces.yaml")
        if name == "two" and ls("spaces/proj-other"):
            bad.append(f"{name} {where} spaces/proj-other")
    if name == "two" and (clone / "spaces.yaml").read_text() != REG2:
        bad.append("two spaces.yaml changed")
report(4, not bad, f"mounts: {bad or 'none'}")
sys.exit(0 if OK and all(OK) else 1)
```

## Fails if

- The node of the class does not see a probe task in its class queue.
- A pod task for an unmounted project is not passed on to the load that
  blocks it, or 4b0 comes after the load, or the load does not block it.
- Anything is mounted or the registry changes.

## At base

Expected: fail, because at agent-mesh `13d5d5e` the scanner reads no class
queue (check 1, the first to fail) and there is no `mesh-pod-task.sh` or
step 4b0 (checks 2 and 3).
