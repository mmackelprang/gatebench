"""Prove each task: doing nothing must fail, the original change must pass.

    python -m gatebench.check [task ...]   ->  tasks/expected/<task>.json
"""
from __future__ import annotations

import json
import shutil
import sys
from concurrent.futures import ThreadPoolExecutor

from .repos import WORK
from .score import judge, run_tests
from .tasks import Task, all_ids, load


def tree(task: Task, name: str, reference: bool, hidden: bool):
    dest = WORK / "check" / f"{task.id}-{name}"
    task.build_base(dest)
    if task.repo.kind == "vitest":
        (dest / "node_modules").symlink_to(task.repo.source / "node_modules")
    if reference:
        task.apply_reference(dest)
    if hidden:
        task.add_hidden_tests(dest)
    try:
        return run_tests(task.repo, dest, [])
    finally:
        shutil.rmtree(dest, ignore_errors=True)


def check(task_id: str) -> tuple[str, bool, str]:
    task = load(task_id)
    ref = tree(task, "ref", True, True)
    base = tree(task, "base", False, False)
    nothing = tree(task, "nothing", False, True)
    good = {t for t, v in ref.items() if v == "pass" and not task.excluded(t)}
    exp = {"hidden": sorted(t for t in good if nothing.get(t) != "pass" and base.get(t) != "pass"),
           "regression": sorted(t for t in good if base.get(t) == "pass")}
    problems = []
    if not exp["hidden"]:
        problems.append("no hidden test tells before from after")
    if judge(nothing, exp)["correct"]:
        problems.append("doing nothing passes")
    # The agent, and the gate, must start from green: a red start would block every push.
    from .tasks import CHECKS
    red = {t for t, v in base.items() if v not in ("pass", "skip")}
    commands = " ".join(c for _, c in CHECKS[task.repo.name])
    if red := {t for t in red if t.split("::")[-1] not in commands}:
        problems.append(f"red before the agent starts: {sorted(red)[:4]}")
    # A second run of the original change catches tests that are not stable.
    again = judge(tree(task, "again", True, True), exp)
    if not again["correct"]:
        problems.append(f"original change is not stable: {again['hidden_failed'] + again['regressions']}")
    task.expected_file.write_text(json.dumps(exp, indent=1) + "\n")
    lost = sorted(t for t, v in ref.items() if v == "fail")
    return task_id, not problems, (f"hidden={len(exp['hidden'])} regression={len(exp['regression'])} "
                                   f"failing-with-original={lost[:4]} {'; '.join(problems)}")


def main() -> int:
    ids = sys.argv[1:] or all_ids()
    with ThreadPoolExecutor(4) as ex:
        rows = list(ex.map(check, ids))
    for tid, ok, note in rows:
        print(f"{'ok ' if ok else 'BAD'} {tid:20} {note}")
    return 0 if all(ok for _, ok, _ in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
