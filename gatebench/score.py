"""Run tests in a tree and read per-test results from JUnit XML."""
from __future__ import annotations

import os
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path

from .repos import Repo


def run_tests(repo: Repo, tree: Path, files: list[str], timeout: int = 180) -> dict[str, str]:
    """{test id: pass|fail|skip}. A run that yields no report is {"<run>": "fail"}."""
    with tempfile.TemporaryDirectory() as d:
        junit = Path(d) / "r.xml"
        env = {**os.environ, **repo.test_env(tree)}
        try:
            subprocess.run(repo.test_cmd(files, junit), cwd=tree, env=env, timeout=timeout,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        except subprocess.TimeoutExpired:
            return {"<run>": "timeout"}
        if not junit.exists():
            return {"<run>": "fail"}
        return parse_junit(junit.read_text(encoding="utf-8", errors="replace"))


# Test ids are published, and some hold an address used as test data. Example domains may stay.
EMAIL = re.compile(r"[\w.+-]+@(?!example\.)[\w-]+\.(?:com|net|org)\b")


def parse_junit(text: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for case in ET.fromstring(text).iter("testcase"):
        key = EMAIL.sub("<email>", f"{case.get('classname')}::{case.get('name')}")
        tags = {c.tag for c in case}
        state = "fail" if tags & {"failure", "error"} else "skip" if "skipped" in tags else "pass"
        # A parametrised or duplicated id counts as failed if any instance failed.
        out[key] = "fail" if "fail" in (state, out.get(key)) else state
    return out


def judge(results: dict[str, str], expected: dict) -> dict:
    """Correct = every hidden test passes and nothing that should still pass has broken."""
    hidden = [t for t in expected["hidden"] if results.get(t) != "pass"]
    broken = [t for t in expected["regression"] if results.get(t) != "pass"]
    return {"correct": not hidden and not broken, "hidden_failed": hidden, "regressions": broken,
            "hidden_total": len(expected["hidden"])}
