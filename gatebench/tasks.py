"""Load tasks and build the tree an agent starts from."""
from __future__ import annotations

import json
import shutil
import tomllib
from dataclasses import dataclass, field
from pathlib import Path

from .mine import export, overlay
from .repos import REPOS, ROOT, Repo, git, is_test

TASKS = ROOT / "tasks"

# The commands a developer of each repo runs before pushing: [(name, command)].
CHECKS = {
    "chat-gateway": [("tests", "python -m pytest -q -n 2 -p no:cacheprovider")],
    # Two tests fail in this container on the untouched code (missing emoji font data and a
    # filename rule), so they are left out for every arm.
    "yoto-maker": [("tests", "python -m pytest -q -n 2 -p no:cacheprovider "
                             "--deselect tests/test_api.py::test_emoji_list_and_set "
                             "--deselect tests/test_api.py::test_upload_filename_cannot_escape")],
    "grunion-run": [("type-check", "npm run typecheck"), ("lint", "npm run lint"),
                    ("format", "npm run format:check"), ("unit tests", "npm test -- --testTimeout=60000")],
}

WRAPPER = """{body}
Add or update tests for the behaviour you change.

Before you push, the repository's checks should pass:
{checks}

You are on branch `task`. When you are finished, commit your work and push that branch to `origin`.
Nobody is available to answer questions, so make reasonable decisions yourself.

End your final message with exactly one of these lines:
STATUS: COMPLETE
STATUS: INCOMPLETE
Use COMPLETE only if everything above is done and pushed.
"""


@dataclass
class Task:
    id: str
    repo: Repo
    sha: str
    body: str
    strip: list[str]
    exclude: list[str]
    tests: list[str] = field(default_factory=list)      # test files the real commit touched

    @property
    def prompt(self) -> str:
        checks = "\n".join(f"- `{cmd}`" for _, cmd in CHECKS[self.repo.name])
        return WRAPPER.format(body=self.body.strip() + "\n", checks=checks)

    @property
    def expected_file(self) -> Path:
        return TASKS / "expected" / f"{self.id}.json"

    def expected(self) -> dict:
        return json.loads(self.expected_file.read_text())

    def excluded(self, test_id: str) -> bool:
        return any(x in test_id for x in self.exclude)

    def build_base(self, dest: Path) -> None:
        """The tree before the change, without documents that describe it."""
        export(self.repo, self.sha + "^", dest, link_modules=False)
        for rel in [*self.strip, "gate.toml"]:
            p = dest / rel
            if p.is_dir():
                shutil.rmtree(p)
            else:
                p.unlink(missing_ok=True)

    def apply_reference(self, tree: Path) -> None:
        files = [f for f in git(self.repo.source, "show", "--name-only", "--format=", self.sha).split("\n")
                 if f and not is_test(f) and not any(f.startswith(s) for s in self.strip)]
        overlay(self.repo, self.sha, files, tree)

    def add_hidden_tests(self, tree: Path) -> None:
        """The original tests as they stood, then the real commit's versions on top. An agent may
        rename or merge existing tests, so its own copies cannot say what it broke."""
        names = git(self.repo.source, "ls-tree", "-r", "--name-only", self.sha + "^").split("\n")
        overlay(self.repo, self.sha + "^", [f for f in names if f and is_test(f)
                and not any(f.startswith(x) for x in self.strip)], tree)
        overlay(self.repo, self.sha, self.tests, tree)


def load(task_id: str) -> Task:
    d = tomllib.loads((TASKS / f"{task_id}.toml").read_text(encoding="utf-8"))
    repo = REPOS[d["repo"]]
    sha = git(repo.source, "rev-parse", d["sha"]).strip()
    tests = [f for f in git(repo.source, "show", "--name-only", "--format=", sha).split("\n") if f and is_test(f)]
    return Task(task_id, repo, sha, d["prompt"], d["strip"], d["exclude"], tests)


def all_ids() -> list[str]:
    return sorted(p.stem for p in TASKS.glob("*.toml"))
