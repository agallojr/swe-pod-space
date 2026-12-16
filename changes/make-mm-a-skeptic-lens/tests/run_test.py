"""Run one test of make-mm-a-skeptic-lens: extract its `python check` block
and run it with the inputs below. Every machine path is an argument.

    python3 run_test.py <test.md>... --agent-mesh <checkout> --rev <sha>
        [--swe-pod <checkout>] [--scratch <dir>] [--review <review.md>]

--agent-mesh  an agent-mesh clone, read only by `git archive` and
              `git clone --no-local`; nothing is written to it
--rev         the agent-mesh commit under test (the base, for a base run)
--swe-pod     a swe-pod clone (R5 tests: the bare swe-pod of the fixture)
--scratch     a scratch root outside every repo (default: a new temp dir)
--review      the review file the R1.S1 run wrote (R2 tests)

Prints one `RESULT <test> pass|fail|harness-error (<reason>)` line per test.
Check exit codes: 0 pass, 1 fail, 2 harness error.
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


def check_block(test: Path) -> str:
    m = re.search(r"^```python check\n(.*?)^```", test.read_text(), re.S | re.M)
    if not m:
        raise SystemExit(f"{test.name}: no python check block")
    return m.group(1)


def export(repo: Path, rev: str, dest: Path) -> None:
    dest.mkdir(parents=True)
    with tempfile.TemporaryFile() as tf:
        subprocess.run(["git", "-C", str(repo), "archive", rev], stdout=tf,
                       check=True)
        tf.seek(0)
        with tarfile.open(fileobj=tf) as tar:
            tar.extractall(dest)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("tests", nargs="+", type=Path)
    ap.add_argument("--agent-mesh", required=True, type=Path)
    ap.add_argument("--rev", required=True)
    ap.add_argument("--swe-pod", type=Path)
    ap.add_argument("--scratch", type=Path)
    ap.add_argument("--review", type=Path)
    a = ap.parse_args()
    root = Path(os.path.realpath(a.scratch or tempfile.mkdtemp(prefix="t3-")))
    root.mkdir(parents=True, exist_ok=True)
    worst = 0
    for test in a.tests:
        name = test.stem
        run = root / f"{time.strftime('%Y%m%dT%H%M%SZ', time.gmtime())}-{name}"
        run.mkdir(parents=True)
        exp = run / "export"
        export(a.agent_mesh, a.rev, exp)
        script = run / "check.py"
        script.write_text(check_block(test))
        env = dict(os.environ)
        env.update({
            "TESTS_DIR": str(HERE),
            "RUN_DIR": str(run),
            "EXPORT": str(exp),
            "AM_REPO": str(a.agent_mesh.resolve()),
            "AM_REV": a.rev,
            "SWE_POD_REPO": str(a.swe_pod.resolve()) if a.swe_pod else "",
            "REVIEW": str(a.review.resolve()) if a.review else "",
        })
        t0 = time.time()
        proc = subprocess.run([sys.executable, "-I", str(script)], env=env,
                              cwd=run, stdout=subprocess.PIPE,
                              stderr=subprocess.STDOUT, text=True)
        (run / "check.out").write_text(proc.stdout)
        lines = [ln for ln in proc.stdout.splitlines() if ln.startswith("FAIL")]
        status = CODES.get(proc.returncode, "harness-error")
        reason = lines[0] if lines else (
            "all checks pass" if status == "pass" else proc.stdout.strip()[-300:])
        print(f"RESULT {name} {status} ({reason}) [{time.time() - t0:.0f} s]")
        print(proc.stdout.rstrip())
        worst = max(worst, proc.returncode if proc.returncode in CODES else 2)
    return worst


if __name__ == "__main__":
    sys.exit(main())
