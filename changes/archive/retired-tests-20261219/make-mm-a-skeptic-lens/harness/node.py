"""Fixture node for the R5 installer tests of make-mm-a-skeptic-lens.

Builds, under a scratch root, a throwaway mesh with local bare repos only
(no network): an empty bus, empty core, lore and scratch repos, a bare
agent-mesh holding the base and the commit under test, and a bare swe-pod.
It installs a node at the base with install/install.sh, moves the bus's
product pin to the commit under test and runs the installer again. HOME and
the Claude Code config dir are inside the scratch root. Every machine path
comes in as an argument; none is written here.
"""

import os
import subprocess
from pathlib import Path
from typing import Dict, List, Optional

BASE_SHA = "13d5d5e"  # agent-mesh base of the change (T3 brief, Start from)
MM_SKILLS = ("mm", "mm-on", "mm-off")
RETIRED_HOOK = "mm-qa-gate"
LINK_DIRS = ("hooks", "skills", "agents")


class NodeError(RuntimeError):
    """A fixture step failed: a harness error, not a test result."""


class Node:
    def __init__(self, scratch: Path, am_repo: Path, swe_pod_repo: Path,
                 rev: str, bus_dir: Optional[Path] = None,
                 path_arg: Optional[Path] = None) -> None:
        self.scratch = scratch
        self.am_repo = am_repo
        self.swe_pod_repo = swe_pod_repo
        self.rev = rev
        self.remotes = scratch / "remotes"
        self.home = scratch / "home"
        self.config = self.home / ".claude"
        self.bus = bus_dir or (scratch / "node" / "agent-mesh-demo")
        self.path_arg = path_arg or self.bus
        self.log = scratch / "install.log"
        self.env = self._env()

    # environment -------------------------------------------------------
    def _env(self) -> Dict[str, str]:
        env = {
            "PATH": os.environ.get("PATH", "/usr/bin:/bin"),
            "HOME": str(self.home),
            "CLAUDE_CONFIG_DIR": str(self.config),
            "CLAUDE_CODE_CONFIG_DIR": str(self.config),
            "TMPDIR": str(self.scratch / "tmp"),
            "LANG": "C",
            "LC_ALL": "C",
            "USER": "demo-owner",
            "GIT_CONFIG_NOSYSTEM": "1",
            "GIT_TERMINAL_PROMPT": "0",
            "GH_CONFIG_DIR": str(self.home / ".config" / "gh"),
        }
        return env

    def run(self, cmd: List[str], cwd: Optional[Path] = None,
            check: bool = True) -> subprocess.CompletedProcess:
        with open(self.log, "a") as log:
            log.write("\n$ " + " ".join(cmd) + "\n")
            log.flush()
            proc = subprocess.run(cmd, cwd=cwd, env=self.env, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
                                  text=True, timeout=600)
            log.write(proc.stdout)
        if check and proc.returncode != 0:
            raise NodeError(f"exit {proc.returncode}: {' '.join(cmd[:3])} ...; "
                            f"see install.log")
        return proc

    def git(self, *args: str, cwd: Optional[Path] = None) -> str:
        return self.run(["git", *args], cwd=cwd).stdout.strip()

    # fixture -----------------------------------------------------------
    def build(self) -> None:
        for d in (self.remotes, self.home, self.scratch / "tmp",
                  self.scratch / "src"):
            d.mkdir(parents=True, exist_ok=True)
        self.bus.parent.mkdir(parents=True, exist_ok=True)
        (self.home / ".gitconfig").write_text(
            "[user]\n\tname = demo-owner\n\temail = demo-owner@example.invalid\n"
            "[init]\n\tdefaultBranch = main\n"
            "[protocol \"file\"]\n\tallow = always\n")
        am = self.remotes / "agent-mesh.git"
        self.git("clone", "-q", "--bare", "--no-local", str(self.am_repo), str(am))
        base = self.git("-C", str(am), "rev-parse", BASE_SHA + "^{commit}")
        under = self.git("-C", str(am), "rev-parse", self.rev + "^{commit}")
        self.git("-C", str(am), "update-ref", "refs/heads/main", base)
        self.git("-C", str(am), "update-ref", "refs/heads/under-test", under)
        self.git("-C", str(am), "symbolic-ref", "HEAD", "refs/heads/main")
        self.under_sha = under
        self.git("clone", "-q", "--bare", "--no-local", str(self.swe_pod_repo),
                 str(self.remotes / "swe-pod.git"))
        for name in ("agent-mesh-demo", "demo-core", "demo-lore",
                     "agent-mesh-demo-tmp"):
            self.git("init", "-q", "--bare", str(self.remotes / (name + ".git")))
        self.src = self.scratch / "src" / "agent-mesh"
        self.git("clone", "-q", str(am), str(self.src))

    def url(self, name: str) -> str:
        return "file://" + str(self.remotes / (name + ".git"))

    def flags(self) -> List[str]:
        return ["--bus", self.url("agent-mesh-demo"), "--path", str(self.path_arg),
                "--yes", "--mesh", "demo", "--owner", "demo",
                "--core-url", self.url("demo-core"),
                "--lore-url", self.url("demo-lore"),
                "--tmp-url", self.url("agent-mesh-demo-tmp"),
                "--product-url", self.url("agent-mesh"),
                "--swe-pod-url", self.url("swe-pod"),
                "--name", "demo-node", "--context", "macos-laptop"]

    def install_base(self) -> str:
        proc = self.run(["bash", str(self.src / "install" / "install.sh"),
                         *self.flags()])
        return proc.stdout

    def bump_pin(self) -> None:
        prod = self.bus / "product"
        self.git("-C", str(prod), "fetch", "-q", "origin", "under-test")
        self.git("-C", str(prod), "checkout", "-q", "--detach", self.under_sha)
        if self.git("-C", str(self.bus), "status", "--porcelain",
                    "--ignore-submodules=none", "--", "product"):
            # the bus pins product with ignore = all, so a plain add skips it
            self.git("-C", str(self.bus), "add", "--force", "product")
            self.git("-C", str(self.bus), "commit", "-q", "-m",
                     "Move product pin to the commit under test")
            self.git("-C", str(self.bus), "push", "-q", "origin", "HEAD")

    def rerun(self, path_arg: Optional[Path] = None) -> str:
        if path_arg is not None:
            self.path_arg = path_arg
        installer = self.bus / "product" / "install" / "install.sh"
        proc = self.run(["bash", str(installer), *self.flags()])
        return proc.stdout


# inspection helpers ----------------------------------------------------
def links(config: Path) -> Dict[str, str]:
    """Every symlink under the config dir: config-relative path -> raw target."""
    out = {}
    for root, dirs, files in os.walk(config, followlinks=False):
        for name in dirs + files:
            p = Path(root) / name
            if p.is_symlink():
                out[str(p.relative_to(config))] = os.readlink(p)
    return out


def resolves(config: Path, rel: str) -> bool:
    return (config / rel).exists()


def target_abs(config: Path, rel: str) -> Path:
    p = config / rel
    t = Path(os.readlink(p))
    if not t.is_absolute():
        t = p.parent / t
    return Path(os.path.normpath(str(t)))


def inside(path: Path, root: Path) -> bool:
    """True when path lies in root, compared as real paths of the folders."""
    try:
        real_root = Path(os.path.realpath(root))
        real_parent = Path(os.path.realpath(path.parent))
        cand = real_parent / path.name
        return cand == real_root or real_root in cand.parents
    except OSError:
        return False
