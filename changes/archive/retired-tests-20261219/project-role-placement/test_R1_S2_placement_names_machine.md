---
scenario: R1.S2, T1.TS3
mode: script
class: script
deliverables: [agent-mesh:skills/space-librarian/check.sh]
fixture: harness/mesh.py
expected_s: 5
heavy: false
env: any
cap_s: 60
risk: at risk: a placement that names a machine (a registered hostname or agent id) is filed into a shareable space, or the refusal echoes the private value; while a class value, or a record that says "classes" once the bus has a tasks/classes/ folder, is refused for nothing
---

# R1.S2 A placement that names a machine

Serves R1 ("The Project Space SHALL hold one placement that names, for each
of the seven pod roles, where it runs: local, or an environment class")
through R1.S2 ("the librarian refuses it, naming the entry, as for any
record that names a machine"), and builder suggestion T1.TS3 (a build entry
that is a registered node's agent id). The part of the risk it covers: the
librarian's profile check on `pod.yaml` with the placement written one role
per line (ruling 2026-12-16T23:04Z), and `classes` left out of the inbox
names (contract 2.3). The behavior that fails it: a hostname or agent id in
the placement is filed; the refusal does not name the entry, or prints the
value it found; a class value is refused; or the word `classes` in a record
is refused because the bus now holds `tasks/classes/`.

## Given

A bus folder whose `agents/` registers a node with `agent_id: 7c3e9a`,
`agent_name: builder-seven`, `context: linux-server` and
`hostname: bld07.example.invalid`, and whose `tasks/` holds
`classes/linux-server/`, `roles/geworker/` and the node's inbox `7c3e9a/`, each
with one message. A space (a git work tree, `header_profile: shareable`)
with three `pod.yaml` variants, each a full placement of the seven roles,
one per line, differing only in the build entry: `bld07.example.invalid`,
`7c3e9a`, `linux-server`. And a new note whose body says tasks go to
environment classes.

## When

`SPACE=<space> BUS=<bus> sh check.sh pod.yaml` runs on each variant, and
`check.sh <note>` on the note.

## Then

1. The hostname variant gives a `REFUSED` line that names `pod.yaml` and the
   entry (the word `build`, or the line number of the build entry, line 13),
   and does not print `bld07`.
2. The agent id variant gives the same, and does not print `7c3e9a`.
3. The class variant gives `CHECKED pod.yaml` and no `REFUSED`.
4. The note gives `CHECKED` and no `REFUSED`.

```python check
import os
import re
import shutil
import subprocess
import sys

sys.path.insert(0, os.path.join(os.environ["TESTS_DIR"], "harness"))
import checks  # noqa: E402
import mesh  # noqa: E402

c = checks.Checks("R1.S2")
AM, RUN = checks.EXPORT_AM, checks.RUN
root = RUN / "fx"
bus, space, home = root / "bus", root / "space", root / "home"
for d in (bus / "agents", bus / "status", space / "notes", home):
    d.mkdir(parents=True)
(bus / "agents" / "7c3e9a.yaml").write_text(
    mesh.agent_yaml("7c3e9a", "linux-server", ["build"],
                    "2026-12-16T11:00:00Z").replace(
        "agent_name: fx-7c3e9a", "agent_name: builder-seven").replace(
        "hostname: fx-7c3e9a.example.invalid",
        "hostname: bld07.example.invalid"))
for q in ("classes/linux-server", "roles/geworker", "7c3e9a"):
    p = bus / "tasks" / q / "20261216T1000-0001-probe.md"
    p.parent.mkdir(parents=True, exist_ok=True)
    p.write_text("---\nid: 20261216T1000-0001\n---\n")
(space / "space.yaml").write_text(
    "space: 1\nid: proj:demo\nkind: project\ntitle: Demo\nvisibility: shared\n"
    "owners: [demo-owner]\nwriter_model: multi-actor\n"
    "categories: [notes, changes, tests]\nheader_profile: shareable\n"
    "may_reference: [core]\nretention: until-archived\n")


def pod(build: str) -> str:
    return "\n".join([
        "pod: 1", "project: demo", "process: swe-pod-process@8", "repos:",
        '  alpha: {remote: "https://example.invalid/demo/alpha.git", '
        'pin: "a1a1a1a"}', "depends: {}",
        "gates: {spec: human, plan: human-skim, merge: human}",
        "placement:", "  spec: local", "  plan: local", "  lead: local",
        "  review: local", f"  build: {build}", "  test: linux-server",
        "  doc: local", "claim_bound_s: 2700", ""])


assert pod("x").splitlines()[12] == "  build: x"
note = "notes/note-20261216T1200Z-a1b2-classes.md"
(space / note).write_text(
    "---\nid: note-20261216T1200Z-a1b2\ntitle: Class queues\n---\n\n"
    "Pod tasks go to environment classes: a task for the linux-server class "
    "waits in that class's queue until a node of the class claims it.\n")
env = {k: v for k, v in os.environ.items() if k not in mesh.DROP}
env.update({"HOME": str(home), "SPACE": str(space), "BUS": str(bus),
            "LC_ALL": "C"})
script = AM / "skills" / "space-librarian" / "check.sh"
if not script.is_file():
    c.harness("skills/space-librarian/check.sh absent from the export")
r = subprocess.run(["git", "init", "-q", str(space)], env=env,
                   capture_output=True, text=True)
if r.returncode != 0:
    c.harness(f"git init: {r.stderr.strip()}")


def check(rel: str) -> str:
    r = subprocess.run(["sh", str(script), rel], cwd=space, env=env,
                       capture_output=True, text=True, timeout=60)
    return (r.stdout + r.stderr).strip()


names = re.compile(r"\bbuild\b|\bline 13\b|:13\b")
for k, val, secret in ((1, "bld07.example.invalid", "bld07"),
                       (2, "7c3e9a", "7c3e9a")):
    (space / "pod.yaml").write_text(pod(val))
    out = check("pod.yaml")
    ref = [ln for ln in out.splitlines() if ln.startswith("REFUSED")]
    good = (len(ref) >= 1 and all("pod.yaml" in ln for ln in ref)
            and any(names.search(ln) for ln in ref) and secret not in out)
    c.ok(k, good, f"build entry {k == 1 and 'hostname' or 'agent id'}: "
         f"REFUSED lines {len(ref)}, name pod.yaml and the entry: "
         f"{any(names.search(ln) for ln in ref)}, value printed: "
         f"{secret in out}")
(space / "pod.yaml").write_text(pod("linux-server"))
out = check("pod.yaml")
c.ok(3, "CHECKED pod.yaml" in out and "REFUSED" not in out,
     f"class entry gives [{out.replace(chr(10), ' | ')}]")
out = check(note)
c.ok(4, f"CHECKED {note}" in out and "REFUSED" not in out,
     f"note saying classes gives [{out.replace(chr(10), ' | ')}]")
c.done()
```

## Fails if

- A placement naming a registered hostname or agent id is not refused, the
  refusal does not name the build entry, or it prints the value.
- A class value, or a record holding the word `classes`, is refused.

## At base

Expected: fail, because at agent-mesh `13d5d5e` `check.sh` reads `classes`
under `tasks/` as an inbox name and refuses the note (check 4). Checks 1 to
3 may pass at base: the profile check already refuses a hostname or agent id
anywhere in a file.
