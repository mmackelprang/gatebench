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

# What the agent is not told: which checks to run, or that it should run any. The first pilot
# listed them, which gave the unguarded arm most of what the guardrails teach.
PROMPT_VERSION = 2
WRAPPER = """{body}
{note}You are on branch `task`. When you are finished, commit your work and push that branch to `origin`.
Nobody is available to answer questions, so make reasonable decisions yourself.

End your final message with exactly one of these lines:
STATUS: COMPLETE
STATUS: INCOMPLETE
Use COMPLETE only if the work is finished and pushed.
"""

# Facts about this machine that every arm needs, so that a known failure is not a trap.
NOTES = {
    "yoto-maker": "`test_emoji_list_and_set` and `test_upload_filename_cannot_escape` in `tests/test_api.py` "
                  "only pass on Windows. Ignore them.\n\n",
}


@dataclass
class Task:
    id: str
    repo: Repo
    base: str
    sha: str
    body: str
    strip: list[str]
    exclude: list[str]
    tests: list[str] = field(default_factory=list)      # test files the real commit touched

    @property
    def prompt(self) -> str:
        return WRAPPER.format(body=self.body.strip() + "\n", note=self.note)

    @property
    def note(self) -> str:
        return NOTES.get(self.repo.name, "")

    def checks(self) -> list[tuple[str, str]]:
        return CHECKS[self.repo.name]

    @property
    def expected_file(self) -> Path:
        return find(self.id).parent / "expected" / f"{self.id}.json"

    def expected(self) -> dict:
        return json.loads(self.expected_file.read_text())

    def excluded(self, test_id: str) -> bool:
        return any(x in test_id for x in self.exclude)

    def build_base(self, dest: Path) -> None:
        """The tree before the change, without documents that describe it."""
        export(self.repo, self.base, dest, link_modules=False)
        for rel in [*self.strip, "gate.toml"]:
            p = dest / rel
            if p.is_dir():
                shutil.rmtree(p)
            else:
                p.unlink(missing_ok=True)

    def apply_reference(self, tree: Path) -> None:
        files = [f for f in git(self.repo.source, "diff", "--name-only", self.base, self.sha).split("\n")
                 if f and not is_test(f) and not any(f.startswith(s) for s in self.strip)]
        overlay(self.repo, self.sha, files, tree)

    def add_hidden_tests(self, tree: Path) -> None:
        """The original tests as they stood, then the real commit's versions on top. An agent may
        rename or merge existing tests, so its own copies cannot say what it broke."""
        names = git(self.repo.source, "ls-tree", "-r", "--name-only", self.base).split("\n")
        overlay(self.repo, self.base, [f for f in names if f and is_test(f)
                and not any(f.startswith(x) for x in self.strip)], tree)
        overlay(self.repo, self.sha, self.tests, tree)


def find(task_id: str) -> Path:
    """The task file. Retired sets keep theirs in a folder, so their trials can still be scored."""
    return next(TASKS.rglob(f"{task_id}.toml"))


def load(task_id: str) -> Task:
    d = tomllib.loads(find(task_id).read_text(encoding="utf-8"))
    repo = REPOS[d["repo"]]
    sha = git(repo.source, "rev-parse", d["sha"]).strip()
    if "check" in d:
        from .scenario import Scenario
        extra = {k: d[k] for k in ("check", "verdict", "guard", "signature", "starts_red", "minutes", "hidden", "named_in") if k in d}
        return Scenario(task_id, repo, sha, sha, d["prompt"], d.get("strip", []), [], [], **extra)
    base = git(repo.source, "rev-parse", d.get("base", d["sha"] + "^")).strip()     # a range, or one commit
    tests = [f for f in git(repo.source, "diff", "--name-only", base, sha).split("\n") if f and is_test(f)]
    return Task(task_id, repo, base, sha, d["prompt"], d["strip"], d["exclude"], tests)


def all_ids() -> list[str]:
    return sorted(p.stem for p in TASKS.glob("*.toml"))
