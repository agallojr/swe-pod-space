"""Check helpers for the project-role-placement tests: numbered check lines,
the exit code, and text reading (paragraphs, poller-prompt steps)."""

import os
import re
import sys
from pathlib import Path

EXPORT_AM = Path(os.environ.get("EXPORT_AM", ""))
EXPORT_SP = Path(os.environ.get("EXPORT_SP", ""))
RUN = Path(os.environ.get("RUN_DIR", "."))


class Checks:
    def __init__(self, tag: str):
        self.tag = tag
        self.fails = []

    def ok(self, k, cond, msg: str) -> bool:
        print(("ok " if cond else "FAIL ") + f"{self.tag}.{k}: {msg}")
        if not cond:
            self.fails.append(k)
        return bool(cond)

    def harness(self, msg: str) -> None:
        print(f"harness: {msg}")
        sys.exit(2)

    def done(self) -> None:
        sys.exit(1 if self.fails else 0)


def read(root: Path, rel: str) -> str:
    p = Path(root) / rel
    return p.read_text() if p.is_file() else ""


def paragraphs(text: str) -> list:
    """Runs of non-blank lines."""
    return [b for b in re.split(r"\n\s*\n", text) if b.strip()]


def flat(text: str) -> str:
    return re.sub(r"\s+", " ", text)


def step_span(prompt: str, label: str) -> tuple:
    """(start, end) line indexes of a lettered sub-step of the poller
    prompt's step 4, such as `b0`, `b2` or `b3`: from the line that opens
    it (`   b0. ...` or `4b0`) to the line before the next sub-step or
    numbered step. (-1, -1) when the prompt has none."""
    lines = prompt.splitlines()
    opener = re.compile(r"^\s*(?:\*\*)?(?:4)?" + re.escape(label) +
                        r"[.)]\s")
    nxt = re.compile(r"^\s*(?:\*\*)?(?:4)?(?:[a-z]\d*)[.)]\s|^\d+\.\s")
    first = next((i for i, ln in enumerate(lines) if re.match(r"^4\.\s", ln)),
                 None)
    if first is None:
        return -1, -1
    for i in range(first + 1, len(lines)):
        ln = lines[i]
        if re.match(r"^\d+\.\s", ln):
            break
        if opener.match(ln):
            for j in range(i + 1, len(lines)):
                if nxt.match(lines[j]):
                    return i, j
            return i, len(lines)
    return -1, -1


def step_text(prompt: str, label: str) -> str:
    i, j = step_span(prompt, label)
    return "" if i < 0 else "\n".join(prompt.splitlines()[i:j])
