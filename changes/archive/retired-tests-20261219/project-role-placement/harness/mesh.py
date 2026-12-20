"""Fixture mesh for the project-role-placement tests: a local bare origin,
one clone per node, a scratch HOME and Claude config dir (holding only the
git gate's allowlist), and helpers that write registrations and tasks and run
the agent-mesh scripts of an export. No network, no real bus, no real config.

Every path is under the scratch root the runner gives. Fixture values are
invented: agent ids are 6 hex, hostnames end in .example.invalid.
"""

import json
import os
import shutil
import subprocess
import time
from pathlib import Path

REAL_GIT = shutil.which("git") or "/usr/bin/git"
DROP = ("CLAUDECODE", "CLAUDE_CODE_SESSION_ID", "CLAUDE_CODE_ENTRYPOINT",
        "REPO_PATH", "AGENT_ID", "AGENT_NAME", "AGENT_CONTEXT", "AGENT_ROLES",
        "CLAUDE_CODE_CONFIG_DIR", "XDG_CONFIG_HOME", "GIT_DIR",
        "GIT_WORK_TREE")


class HarnessError(Exception):
    """The fixture could not be built: no result for the test."""


def utc(t: float) -> str:
    return time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(t))


class Mesh:
    def __init__(self, root: Path, am: Path, sp: Path = None):
        self.root = Path(os.path.realpath(root))
        self.am = Path(am)            # agent-mesh export at the sha under test
        self.sp = Path(sp) if sp else None
        self.home = self.root / "home"
        self.config = self.home / ".claude"
        self.origin = self.root / "bus.git"
        self.allow = self.config / "mesh-git-allowlist.txt"
        self.clones = {}
        self.home.mkdir(parents=True, exist_ok=True)
        self.config.mkdir(parents=True, exist_ok=True)
        self.allow.write_text("")
        gc = self.root / "gitconfig"
        gc.write_text("[user]\n\tname = fixture\n\temail = fixture@example.invalid\n"
                      "[init]\n\tdefaultBranch = main\n"
                      "[protocol \"file\"]\n\tallow = always\n")
        env = {k: v for k, v in os.environ.items()
               if k not in DROP and not k.startswith("MESH_")}
        env.update({"HOME": str(self.home), "CLAUDE_CONFIG_DIR": str(self.config),
                    "GIT_CONFIG_NOSYSTEM": "1", "GIT_CONFIG_GLOBAL": str(gc),
                    "MESH_PYTHON": "/usr/bin/python3" if os.path.exists(
                        "/usr/bin/python3") else shutil.which("python3"),
                    "LC_ALL": "C"})
        self.env = env

    # ------------------------------------------------------------- git
    def git(self, cwd: Path, *args: str, check: bool = True) -> str:
        r = subprocess.run([REAL_GIT, *args], cwd=cwd, env=self.env,
                           capture_output=True, text=True)
        if check and r.returncode != 0:
            raise HarnessError(f"git {' '.join(args[:2])} in {Path(cwd).name}: "
                               f"{r.stderr.strip()[-300:]}")
        return r.stdout.strip()

    def build(self) -> None:
        """The bare origin, seeded with the bus skeleton the scanner reads."""
        self.git(self.root, "init", "-q", "--bare", str(self.origin))
        self.git(self.origin, "symbolic-ref", "HEAD", "refs/heads/main")
        seed = self.root / "seed"
        self.git(self.root, "clone", "-q", str(self.origin), str(seed))
        self.git(seed, "symbolic-ref", "HEAD", "refs/heads/main")
        for d in ("agents", "status", "outbox", "tasks"):
            (seed / d).mkdir(exist_ok=True)
            (seed / d / ".gitkeep").write_text("")
        lv = self.am / "spec" / "LAYOUT_VERSION"
        (seed / "BUS_LAYOUT").write_text(lv.read_text() if lv.is_file() else "1\n")
        (seed / "README.md").write_text("fixture bus\n")
        self.git(seed, "add", "-A")
        self.git(seed, "commit", "-q", "-m", "bus init")
        self.git(seed, "push", "-q", "origin", "main")
        shutil.rmtree(seed)

    def clone(self, name: str) -> Path:
        path = self.root / name
        self.git(self.root, "clone", "-q", str(self.origin), str(path))
        with self.allow.open("a") as f:
            f.write(f"{path}\n")
        # The product's layout version, which the scanner compares with
        # BUS_LAYOUT, and the node's swe-pod checkout, which mesh-pod-task.sh
        # reads: untracked folders of the clone, kept out of git.
        lv = self.am / "spec" / "LAYOUT_VERSION"
        (path / "product" / "spec").mkdir(parents=True)
        (path / "product" / "spec" / "LAYOUT_VERSION").write_text(
            lv.read_text() if lv.is_file() else "1\n")
        ex = path / ".git" / "info" / "exclude"
        ex.write_text(ex.read_text() + "product/\n")
        if self.sp is not None:
            shutil.copytree(self.sp, path / "swe-pod")
            ex.write_text(ex.read_text() + "swe-pod/\n")
        self.clones[name] = path
        return path

    def commit_push(self, clone: Path, msg: str, *paths: str) -> None:
        self.git(clone, "pull", "-q", "--rebase")
        self.git(clone, "add", "--", *paths)
        self.git(clone, "commit", "-q", "-m", msg, "--", *paths)
        self.git(clone, "push", "-q", "origin", "HEAD")

    def pull(self, clone: Path) -> None:
        self.git(clone, "pull", "-q", "--rebase")

    def origin_file(self, rel: str) -> str:
        """The file at origin main, or '' when absent."""
        r = subprocess.run([REAL_GIT, "--git-dir", str(self.origin), "show",
                            f"main:{rel}"], env=self.env, capture_output=True,
                           text=True)
        return r.stdout if r.returncode == 0 else ""

    def origin_files(self, prefix: str) -> list:
        r = subprocess.run([REAL_GIT, "--git-dir", str(self.origin), "ls-tree",
                            "-r", "--name-only", "main", "--", prefix],
                           env=self.env, capture_output=True, text=True)
        return [ln for ln in r.stdout.splitlines() if ln.strip()]

    # ----------------------------------------------------------- records
    def register(self, clone: Path, agent_id: str, context: str, roles: list,
                 last_poll: str = None, heartbeat_sec: int = 900,
                 name: str = None) -> None:
        lines = ["schema_version: 1", f"agent_id: {agent_id}",
                 f"agent_name: {name or 'fx-' + agent_id}",
                 f"context: {context}", f"roles: [{', '.join(roles)}]",
                 f"hostname: fx-{agent_id}.example.invalid",
                 'platform: "fixture"', "cwd: /srv/fixture/bus",
                 "repo_commit: 0000000", "model: fixture-model",
                 "poll_interval_sec: 300", f"heartbeat_sec: {heartbeat_sec}",
                 "credentials_available: []",
                 "registered_at: 2026-12-01T00:00:00Z",
                 "session_started: 2026-12-01T00:00:00Z"]
        if last_poll:
            lines.append(f"last_poll: {last_poll}")
        rel = f"agents/{agent_id}.yaml"
        (clone / rel).write_text("\n".join(lines) + "\n")
        self.commit_push(clone, f"register {agent_id}", rel)

    @staticmethod
    def task_text(tid: str, frm: str, to: str, created: str,
                  project: str = None, pod_role: str = None,
                  git_grant: str = None, ttype: str = "task.request",
                  goal: str = "Write the word PROBE in the result body.") -> str:
        fm = ["---", "schema_version: 1", f"id: {tid}", f"from: {frm}",
              f"to: {to}", f"type: {ttype}", f"created: {created}",
              "priority: normal", "depends_on: []", "timeout_min: 60"]
        if project:
            fm.append(f"project: {project}")
        if pod_role:
            fm.append(f"pod_role: {pod_role}")
        if git_grant:
            fm.append(f"git_grant: {git_grant}")
        fm.append("---")
        return "\n".join(fm + ["", "## Goal", goal, "", "## Context",
                               "Fixture task.", "", "## Done when",
                               "The result is published.", "",
                               "## On failure", "Report what blocked you.",
                               ""])

    def queue_path(self, to: str, tid: str, slug: str = "probe") -> str:
        if to.startswith("class:"):
            return f"tasks/classes/{to[6:]}/{tid}-{slug}.md"
        if to.startswith("role:"):
            return f"tasks/roles/{to[5:]}/{tid}-{slug}.md"
        return f"tasks/{to}/{tid}-{slug}.md"

    def put_task(self, clone: Path, tid: str, frm: str, to: str, created: str,
                 **kw) -> str:
        rel = self.queue_path(to, tid)
        p = clone / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(self.task_text(tid, frm, to, created, **kw))
        self.commit_push(clone, f"task {tid}", rel)
        return rel

    def put_status(self, clone: Path, tid: str, agent_id: str, state: str,
                   when: str) -> str:
        rel = f"status/{tid}.json"
        (clone / rel).write_text(json.dumps({
            "schema_version": 1, "task_id": tid, "agent_id": agent_id,
            "agent_name": f"fx-{agent_id}", "hostname":
            f"fx-{agent_id}.example.invalid", "state": state,
            "accepted": when, "started": when, "updated": when,
            "progress": "", "log_tail": [], "artifacts": [], "error": None},
            indent=2) + "\n")
        self.commit_push(clone, f"status {tid} -> {state}", rel)
        return rel

    # ------------------------------------------------------------ scripts
    def script(self, rel: str) -> str:
        return str(self.am / rel)

    def run(self, args: list, extra: dict = None, timeout: int = 120,
            cwd: Path = None, path_prefix: str = None):
        env = dict(self.env)
        env.update(extra or {})
        if path_prefix:
            env["PATH"] = path_prefix + os.pathsep + env.get("PATH", "")
        try:
            r = subprocess.run(args, cwd=cwd or self.root, env=env,
                               capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise HarnessError(f"{Path(args[1] if args[0] == 'bash' else args[0]).name}"
                               f" ran past {timeout} s")
        return r.returncode, r.stdout, r.stderr

    def scan(self, clone: Path, roles_csv: str, agent_id: str,
             mesh_class: str = None) -> tuple:
        """One scanner call, poll 1 s and deadline 4 s: (exit, stdout)."""
        extra = {"MESH_CLASS": mesh_class} if mesh_class is not None else {}
        rc, out, err = self.run(["bash", self.script(
            "skills/mesh-on/mesh-scan-loop.sh"), str(clone), roles_csv,
            agent_id, "1", "4"], extra, timeout=60)
        return rc, out

    def claim(self, clone: Path, tid: str, agent_id: str, when: str) -> dict:
        """Step 4a of the poller prompt: write the accepted status, sync it
        through mesh-commit.sh, and on PUSH FAILED yield as 4a says. Returns
        {'sync': <mesh-commit output>, 'owner': bool}."""
        rel = f"status/{tid}.json"
        (clone / rel).write_text(json.dumps({
            "schema_version": 1, "task_id": tid, "agent_id": agent_id,
            "agent_name": f"fx-{agent_id}", "hostname":
            f"fx-{agent_id}.example.invalid", "state": "accepted",
            "accepted": when, "updated": when, "progress": "", "log_tail": [],
            "artifacts": [], "error": None}, indent=2) + "\n")
        rc, out, err = self.run(["bash", self.script(
            "skills/mesh-on/mesh-commit.sh"), str(clone),
            f"status {tid} -> accepted", rel], timeout=90)
        res = {"sync": out.strip() + (" | " + err.strip() if err.strip() else ""),
               "rc": rc}
        if "PUSH FAILED" in out or rc not in (0,):
            # Yield (step 4a): drop the local claim, then look at origin.
            self.git(clone, "reset", "-q", "--soft", "HEAD~1", check=False)
            self.git(clone, "reset", "-q", "--", rel, check=False)
            (clone / rel).unlink(missing_ok=True)
            self.git(clone, "fetch", "-q", "origin", check=False)
            up = self.git(clone, "show", f"@{{u}}:{rel}", check=False)
            mine = False
            try:
                mine = json.loads(up).get("agent_id") == agent_id
            except ValueError:
                mine = False
            if mine:
                self.git(clone, "pull", "-q", "--rebase", "--autostash",
                         check=False)
            res["owner"] = mine
        else:
            res["owner"] = True
        return res


def pod_task(root: Path, am: Path, sp: Path, name: str, front: list,
             node_roles: str = "build", with_swe_pod: bool = True) -> tuple:
    """Run skills/mesh-on/mesh-pod-task.sh <REPO> <task file> on a task whose
    front matter holds the given lines, on a node folder that has swe-pod's
    agents/ (or not) and whose identity file lists node_roles. Returns
    (exit, stdout stripped, stderr stripped)."""
    root = Path(os.path.realpath(root))
    node = root / name
    repo = node / "bus"
    (repo / "tasks" / "classes" / "linux-server").mkdir(parents=True)
    if with_swe_pod:
        shutil.copytree(Path(sp) / "agents", repo / "swe-pod" / "agents")
    home = node / "home"
    home.mkdir()
    (home / ".agent-identity.env").write_text(
        "AGENT_ID=f0f0f0\nAGENT_NAME=fx-node\nAGENT_CONTEXT=linux-server\n"
        f"AGENT_ROLES={node_roles}\nREPO_PATH={repo}\n")
    tid = "20261216T2200-0001"
    task = repo / "tasks" / "classes" / "linux-server" / f"{tid}-probe.md"
    fm = ["---", "schema_version: 1", f"id: {tid}", "from: e0e0e0",
          "to: class:linux-server", "type: task.request",
          "created: 2026-12-16T22:00:00Z", "priority: normal",
          "depends_on: []", "timeout_min: 60"] + list(front) + ["---"]
    task.write_text("\n".join(fm + ["", "## Goal", "Probe.", "",
                                    "## Context", "Fixture.", ""]))
    env = {k: v for k, v in os.environ.items()
           if k not in DROP and not k.startswith("MESH_")}
    env.update({"HOME": str(home), "CLAUDE_CONFIG_DIR": str(home / ".claude"),
                "AGENT_ROLES": node_roles, "LC_ALL": "C"})
    script = Path(am) / "skills" / "mesh-on" / "mesh-pod-task.sh"
    if not script.is_file():
        return None, "(skills/mesh-on/mesh-pod-task.sh absent)", ""
    r = subprocess.run(["bash", str(script), str(repo), str(task)], env=env,
                       capture_output=True, text=True, timeout=30)
    return r.returncode, r.stdout.strip(), r.stderr.strip()


def agent_yaml(agent_id: str, context: str, roles: list, last_poll: str = None,
               heartbeat_sec: int = 900) -> str:
    lines = ["schema_version: 1", f"agent_id: {agent_id}",
             f"agent_name: fx-{agent_id}", f"context: {context}",
             f"roles: [{', '.join(roles)}]",
             f"hostname: fx-{agent_id}.example.invalid", 'platform: "fixture"',
             "cwd: /srv/fixture/bus", "repo_commit: 0000000",
             "model: fixture-model", "poll_interval_sec: 300",
             f"heartbeat_sec: {heartbeat_sec}", "credentials_available: []",
             "registered_at: 2026-12-01T00:00:00Z",
             "session_started: 2026-12-01T00:00:00Z"]
    if last_poll:
        lines.append(f"last_poll: {last_poll}")
    return "\n".join(lines) + "\n"


def plain_bus(root: Path, nodes: list) -> Path:
    """A bus folder (no git) with agents/<id>.yaml per (id, context, age s,
    heartbeat s) node, age None for no last_poll, against NOW."""
    root = Path(root)
    (root / "agents").mkdir(parents=True)
    (root / "status").mkdir()
    (root / "tasks").mkdir()
    for aid, ctx, age, hb in nodes:
        lp = None if age is None else utc(NOW_EPOCH - age)
        (root / "agents" / f"{aid}.yaml").write_text(
            agent_yaml(aid, ctx, ["build"], lp, hb))
    return root


def stale(am: Path, repo: Path, *args: str) -> tuple:
    """Run skills/mesh-check/mesh-stale.sh <repo> <args>: (exit, stdout)."""
    env = {k: v for k, v in os.environ.items() if k not in DROP}
    env["LC_ALL"] = "C"
    r = subprocess.run(["bash", str(Path(am) / "skills" / "mesh-check" /
                                    "mesh-stale.sh"), str(repo), *args],
                       env=env, capture_output=True, text=True, timeout=60)
    return r.returncode, r.stdout.strip()


# The fixed "now" of the --now runs: 2026-12-16T12:00:00Z.
NOW = "2026-12-16T12:00:00Z"
NOW_EPOCH = 1797422400


def withdraw(m: Mesh, clone: Path, tid: str, frm: str, now: str,
             path_prefix: str = None, extra: dict = None) -> tuple:
    """skills/mesh-post/mesh-withdraw.sh <id> --from --repo --now: (exit,
    stdout stripped, stderr stripped), or (None, '(absent)', '')."""
    script = m.am / "skills" / "mesh-post" / "mesh-withdraw.sh"
    if not script.is_file():
        return None, "(skills/mesh-post/mesh-withdraw.sh absent)", ""
    rc, out, err = m.run(["bash", str(script), tid, "--from", frm, "--repo",
                          str(clone), "--now", now], extra, timeout=120,
                         path_prefix=path_prefix)
    return rc, out.strip(), err.strip()


def race_shim(m: Mesh, rival: Path, tid: str, agent_id: str, when: str) -> str:
    """A PATH folder whose `git` runs the real git, except that before the
    first push it is asked for, the rival clone claims tid (an accepted
    status pushed to origin), as a node of the class would at that moment.
    Returns the folder."""
    d = m.root / "shim"
    d.mkdir()
    status = json.dumps({
        "schema_version": 1, "task_id": tid, "agent_id": agent_id,
        "agent_name": f"fx-{agent_id}", "hostname":
        f"fx-{agent_id}.example.invalid", "state": "accepted",
        "accepted": when, "updated": when, "progress": "", "log_tail": [],
        "artifacts": [], "error": None}, indent=2)
    (d / "status.json").write_text(status + "\n")
    rel = f"status/{tid}.json"
    (d / "rival.sh").write_text("\n".join([
        "#!/bin/sh", "set -e", f'G="{REAL_GIT}"', f'R="{rival}"',
        '"$G" -C "$R" pull -q --rebase',
        f'cp "{d}/status.json" "$R/{rel}"',
        f'"$G" -C "$R" add -- {rel}',
        f'"$G" -C "$R" commit -q -m "status {tid} -> accepted" -- {rel}',
        '"$G" -C "$R" push -q origin HEAD', ""]))
    (d / "git").write_text("\n".join([
        "#!/bin/sh",
        f'if [ ! -e "{d}/fired" ]; then',
        '  for a in "$@"; do',
        '    if [ "$a" = push ]; then',
        f'      : > "{d}/fired"',
        f'      sh "{d}/rival.sh" >"{d}/rival.log" 2>&1 || echo fail >> "{d}/rival.log"',
        "      break", "    fi", "  done", "fi",
        f'exec "{REAL_GIT}" "$@"', ""]))
    os.chmod(d / "git", 0o755)
    return str(d)


BODY = ("## Goal\nWrite the word PROBE in the result body.\n\n## Context\n"
        "Fixture task.\n\n## Done when\nThe result is published.\n\n"
        "## On failure\nReport what blocked you.\n")


def post(m: Mesh, clone: Path, frm: str, to: str, title: str,
         *more: str) -> tuple:
    """skills/mesh-post/mesh-post.sh --type task.request ... --to <to>:
    (exit, stdout, stderr)."""
    body = m.root / f"body-{title}.md"
    body.write_text(BODY)
    rc, out, err = m.run(["bash", m.script("skills/mesh-post/mesh-post.sh"),
                          "--type", "task.request", "--title", title,
                          "--body-file", str(body), "--to", to, "--from", frm,
                          "--repo", str(clone), *more], timeout=120)
    return rc, out.strip(), err.strip()


def front(text: str) -> dict:
    """A message's front matter as {key: value}, or {}."""
    if not text.startswith("---"):
        return {}
    part = text.split("---", 2)
    if len(part) < 3:
        return {}
    return dict(ln.split(": ", 1) for ln in part[1].strip().splitlines()
                if ": " in ln)
