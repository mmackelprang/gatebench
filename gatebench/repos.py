"""How each source repository is checked out and tested."""
from __future__ import annotations

import os
import re
import subprocess
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORK = Path(os.environ.get("GATEBENCH_WORK", ROOT / ".work"))
SOURCES = Path(os.environ.get("GATEBENCH_SOURCES", WORK / "sources"))
ENVS = Path(os.environ.get("GATEBENCH_ENVS", WORK / "envs"))


@dataclass(frozen=True)
class Repo:
    name: str
    kind: str               # "pytest" | "vitest"
    env: str                # venv name (pytest) or node_modules owner (vitest)
    pythonpath: str = ""

    @property
    def source(self) -> Path:
        return SOURCES / self.name

    def test_cmd(self, files: list[str], junit: Path) -> list[str]:
        if self.kind == "pytest":
            return [str(ENVS / self.env / "bin/python"), "-m", "pytest", "-q", "-p", "no:cacheprovider",
                    f"--junitxml={junit}", *files]
        return ["node_modules/.bin/vitest", "run", "--testTimeout=60000", "--reporter=junit", f"--outputFile={junit}", *files]

    def test_env(self, tree: Path) -> dict[str, str]:
        env = {"PYTHONDONTWRITEBYTECODE": "1"}
        if self.pythonpath:
            env["PYTHONPATH"] = str(tree / self.pythonpath)
        return env


REPOS = {r.name: r for r in (
    Repo("chat-gateway", "pytest", "cg", "src"),
    Repo("yoto-maker", "pytest", "yo", "."),
    Repo("grunion-run", "vitest", "node"),
    Repo("aiteam", "pytest", "aiteam", "."),
    Repo("photo2cricut", "pytest", "photo2cricut", "."),
    Repo("MapsInSheets", "vitest", "node"),
    Repo("qix", "vitest", "node"),
    Repo("StarRaiders-ts", "vitest", "node"),
    Repo("StarRaidersToo", "vitest", "node"),
)}


def git(cwd: Path, *args: str, check: bool = True) -> str:
    p = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True)
    if check and p.returncode:
        raise RuntimeError(f"git {' '.join(args)}: {p.stderr.strip()}")
    return p.stdout


def is_test(path: str) -> bool:
    return bool(re.search(r"(^|/)tests?/|\.(test|spec)\.|(^|/)test_", path))
