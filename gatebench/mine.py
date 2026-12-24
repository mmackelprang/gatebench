"""Find commits usable as tasks: hidden tests fail before the change, pass after.

    python -m gatebench.mine [--jobs 4]  ->  tasks/candidates.json
"""
from __future__ import annotations

import argparse
import json
import re
import shutil
import subprocess
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from .repos import REPOS, ROOT, WORK, Repo, git, is_test
from .score import run_tests

CODE = re.compile(r"\.(py|ts|tsx|js)$")


def shape(repo: Repo, sha: str, least: int, most: int) -> dict | None:
    rows = [r.split("\t") for r in git(repo.source, "show", "--numstat", "--format=", sha).splitlines() if r]
    tests = [f for _, _, f in rows if is_test(f)]
    runnable = [f for f in tests if re.search(r"(test_[^/]*\.py|\.(test|spec)\.ts)$", f)]
    src = [(int(a) + int(d), f) for a, d, f in rows if not is_test(f) and CODE.search(f) and a != "-"]
    lines = sum(n for n, _ in src)
    if not runnable or not src or not least <= lines <= most:
        return None
    return {"repo": repo.name, "sha": sha, "subject": git(repo.source, "log", "-1", "--format=%s", sha).strip(),
            "src": [f for _, f in src], "src_lines": lines, "tests": tests, "runnable": runnable}


def export(repo: Repo, sha: str, dest: Path, link_modules: bool = True) -> None:
    """The tree at `sha`, with no history."""
    shutil.rmtree(dest, ignore_errors=True)
    dest.mkdir(parents=True)
    a = subprocess.Popen(["git", "-C", str(repo.source), "archive", sha], stdout=subprocess.PIPE)
    subprocess.run(["tar", "-x", "-C", str(dest)], stdin=a.stdout, check=True)
    if a.wait():
        raise RuntimeError(f"git archive {sha} failed")
    if repo.kind == "vitest" and link_modules:
        (dest / "node_modules").symlink_to(repo.source / "node_modules")


def overlay(repo: Repo, sha: str, files: list[str], dest: Path) -> None:
    for f in files:
        p = subprocess.run(["git", "-C", str(repo.source), "show", f"{sha}:{f}"], capture_output=True)
        if p.returncode == 0:
            (dest / f).parent.mkdir(parents=True, exist_ok=True)
            (dest / f).write_bytes(p.stdout)
        elif (dest / f).exists():
            (dest / f).unlink()


def validate(c: dict) -> dict:
    repo = REPOS[c["repo"]]
    base, ref = (WORK / "mine" / f"{c['sha'][:7]}-{x}" for x in ("base", "ref"))
    try:
        export(repo, c["sha"] + "^", base)
        overlay(repo, c["sha"], c["tests"], base)
        export(repo, c["sha"], ref)
        after = run_tests(repo, ref, c["runnable"])
        before = run_tests(repo, base, c["runnable"])
    finally:
        shutil.rmtree(base, ignore_errors=True)
        shutil.rmtree(ref, ignore_errors=True)
    passing = {k for k, v in after.items() if v == "pass"}
    c["f2p"] = sorted(k for k in passing if before.get(k) != "pass")
    c["p2p"] = len([k for k in passing if before.get(k) == "pass"])
    c["base_collects"] = c["p2p"] > 0
    c["ref_failures"] = sorted(k for k, v in after.items() if v not in ("pass", "skip"))
    return c


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--jobs", type=int, default=4)
    ap.add_argument("--lines", type=int, nargs=2, default=(5, 260), help="source lines changed: least, most")
    ap.add_argument("--out", default="candidates.json")
    a = ap.parse_args()
    cands = []
    for repo in REPOS.values():
        for sha in git(repo.source, "log", "--no-merges", "--format=%H").split():
            if git(repo.source, "rev-list", "--parents", "-1", sha).count(" ") and (c := shape(repo, sha, *a.lines)):
                cands.append(c)
    with ThreadPoolExecutor(a.jobs) as ex:
        done = list(ex.map(validate, cands))
    good = [c for c in done if c["f2p"]]
    (ROOT / "tasks" / a.out).write_text(json.dumps(good, indent=1) + "\n")
    print(f"{len(cands)} candidates, {len(good)} with fail-to-pass tests, "
          f"{sum(c['base_collects'] for c in good)} whose tests also load on the base")


if __name__ == "__main__":
    main()
