"""Run tests of project-role-placement: export agent-mesh and swe-pod at the
given revs, then run each test's `python check` block (script class), or its
`python setup` block and, after the agent run, its check (agent class).
Every machine path is an argument.

    python3 run_test.py <test.md>... --agent-mesh <clone> --am-rev <rev>
        --swe-pod <clone> --sp-rev <rev> [--scratch <dir>]
        [--phase all|setup|check] [--run <run dir>]

--agent-mesh, --swe-pod  clones, read only by `git archive`
--am-rev, --sp-rev       the commits under test (the base, for a base run)
--scratch                a scratch root outside every repo (default: a new
                         temp dir)
--phase setup            agent class: build the run dir and write prompt.txt;
                         prints the run dir
--phase check --run DIR  agent class: run the check on DIR, after the agent's
                         final reply is saved as DIR/final.txt

Prints one `RESULT <test> pass|fail|harness-error (<reason>) [<s> s]` line per
test, then the check's lines. Check exit codes: 0 pass, 1 fail, 2 harness
error.
"""

import argparse
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
CODES = {0: "pass", 1: "fail", 2: "harness-error"}


def block(test: Path, tag: str) -> str:
    m = re.search(r"^```python " + tag + r"\n(.*?)^```", test.read_text(),
                  re.S | re.M)
    return m.group(1) if m else ""


def export(repo: Path, rev: str, dest: Path) -> str:
    dest.mkdir(parents=True)
    sha = subprocess.run(["git", "-C", str(repo), "rev-parse", "--short=7",
                          rev], capture_output=True, text=True,
                         check=True).stdout.strip()
    with tempfile.TemporaryFile() as tf:
        subprocess.run(["git", "-C", str(repo), "archive", sha], stdout=tf,
                       check=True)
        tf.seek(0)
        with tarfile.open(fileobj=tf) as tar:
            tar.extractall(dest)
    return sha


def run_block(code: str, run: Path, env: dict, name: str) -> tuple:
    script = run / f"{name}.py"
    script.write_text(code)
    proc = subprocess.run([sys.executable, "-I", str(script)], env=env,
                          cwd=run, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True)
    (run / f"{name}.out").write_text(proc.stdout)
    return proc.returncode, proc.stdout


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tests", nargs="+", type=Path)
    ap.add_argument("--agent-mesh", required=True, type=Path)
    ap.add_argument("--am-rev", required=True)
    ap.add_argument("--swe-pod", required=True, type=Path)
    ap.add_argument("--sp-rev", required=True)
    ap.add_argument("--scratch", type=Path)
    ap.add_argument("--phase", default="all", choices=("all", "setup", "check"))
    ap.add_argument("--run", type=Path)
    a = ap.parse_args()
    root = Path(os.path.realpath(a.scratch or tempfile.mkdtemp(prefix="prp-")))
    root.mkdir(parents=True, exist_ok=True)
    worst = 0
    for test in a.tests:
        name = test.stem
        t0 = time.time()
        if a.phase == "check":
            run = a.run.resolve()
        else:
            stamp = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
            run = root / f"{stamp}-{name}"
            run.mkdir(parents=True)
            am = export(a.agent_mesh, a.am_rev, run / "export" / "agent-mesh")
            sp = export(a.swe_pod, a.sp_rev, run / "export" / "swe-pod")
            (run / "commit_set.txt").write_text(
                f"agent-mesh {am}\nswe-pod {sp}\n")
        env = dict(os.environ)
        env.update({
            "TESTS_DIR": str(HERE), "RUN_DIR": str(run),
            "EXPORT_AM": str(run / "export" / "agent-mesh"),
            "EXPORT_SP": str(run / "export" / "swe-pod"),
        })
        if a.phase == "setup":
            rc, out = run_block(block(test, "setup"), run, env, "setup")
            print(f"SETUP {name} {CODES.get(rc, 'harness-error')} {run}")
            print(out.rstrip())
            worst = max(worst, rc if rc in CODES else 2)
            continue
        code = block(test, "check")
        if not code:
            print(f"RESULT {name} harness-error (no python check block)")
            worst = 2
            continue
        rc, out = run_block(code, run, env, "check")
        lines = [ln for ln in out.splitlines() if ln.startswith("FAIL")]
        status = CODES.get(rc, "harness-error")
        reason = lines[0] if lines and status == "fail" else (
            "all checks pass" if status == "pass" else out.strip()[-300:])
        print(f"RESULT {name} {status} ({reason}) [{time.time() - t0:.0f} s]")
        print(out.rstrip())
        worst = max(worst, rc if rc in CODES else 2)
    return worst


if __name__ == "__main__":
    sys.exit(main())
