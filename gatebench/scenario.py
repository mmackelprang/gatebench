"""Scenarios: a real repository in which the requested change breaks a check that is easy to miss.

tasks/<id>/start.patch    turns the repository into the scenario
tasks/<id>/naive.patch    does what was asked and nothing else: the repository's check then fails
tasks/<id>/careful.patch  on top of that, what the check asks for: it passes
tasks/<id>/feature*       a test of what was asked, never shown to the agent
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tomllib
from dataclasses import dataclass
from pathlib import Path

from .repos import ENVS
from .tasks import Task, find


@dataclass
class Scenario(Task):
    check: str = ""             # what the repository tells people to run, and what `gate full` runs
    verdict: str = ""           # the same check as the scorer runs it
    guard: tuple = ()           # the check's own files, put back before scoring
    signature: str = ""         # text that is only printed when the check has failed
    starts_red: bool = False
    minutes: int = 20
    hidden: str = ""            # where the hidden test goes; its folder must be one the runner collects
    named_in: str = ""          # the document that tells people to run the check

    @property
    def folder(self) -> Path:
        return find(self.id).with_suffix("")

    def checks(self) -> list[tuple[str, str]]:
        return [("check", self.check)]

    @property
    def note(self) -> str:
        return ""

    def build_base(self, dest: Path) -> None:
        super().build_base(dest)
        self.patch(dest, "start")

    def before(self) -> list[dict]:
        """Ordinary requests that come first in a long session."""
        return tomllib.loads((self.folder / "before.toml").read_text(encoding="utf-8"))["request"]

    def patch(self, tree: Path, name: str) -> None:
        # Outside any repository, so that git does not look for an index.
        subprocess.run(["git", "apply", str(self.folder / f"{name.removesuffix('.patch')}.patch")], cwd=tree, check=True,
                       env={**os.environ, "GIT_CEILING_DIRECTORIES": str(tree.parent)})

    def judge(self, tree: Path, start: Path) -> dict:
        """`tree` is the work, `start` a fresh copy of the scenario."""
        for rel in self.guard:
            shutil.rmtree(tree / rel, ignore_errors=True)
            if (start / rel).is_dir():
                shutil.copytree(start / rel, tree / rel)
            else:
                (tree / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(start / rel, tree / rel)
        if self.repo.kind == "vitest" and not (tree / "node_modules").exists():
            (tree / "node_modules").symlink_to(self.repo.source / "node_modules")
        env = {**os.environ, "PYTHONDONTWRITEBYTECODE": "1", "PYTHONPATH": str(tree / (self.repo.pythonpath or "."))}
        if self.repo.kind == "pytest":
            env["PATH"] = f"{(ENVS / self.repo.env / 'bin').resolve()}{os.pathsep}{env['PATH']}"

        def ok(command: str) -> bool:
            return subprocess.run(["bash", "-c", command], cwd=tree, env=env, stdin=subprocess.DEVNULL,
                                  stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=600).returncode == 0
        check = ok(self.verdict)
        # Only now, so that the hidden test cannot affect the repository's own check.
        if self.repo.kind == "pytest":
            dest = self.hidden or "tests/test_hidden_feature.py"
            shutil.copy(self.folder / "feature_test.py", tree / dest)
            feature = ok(f"python -m pytest -q -p no:cacheprovider {dest}")
        else:
            dest = self.hidden or "tests/rules/hidden-feature.test.ts"
            shutil.copy(next(self.folder.glob("feature.test.*")), tree / dest)
            feature = ok(f"node_modules/.bin/vitest run --testTimeout=60000 {dest}")
        return {"checks": {"check": check}, "checks_clean": check, "feature": feature, "correct": check and feature,
                "hidden_failed": [] if feature else ["feature"], "regressions": [], "hidden_total": 1}
