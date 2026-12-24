"""Score finished trials again from their kept folders, after a change to the scoring.

    python -m gatebench.rescore <run name>
"""
import json
import sys
from concurrent.futures import ThreadPoolExecutor

from .repos import ROOT, WORK
from .tasks import load
from .trial import record

KEEP = ("task", "arm", "model", "rep", "prompt", "timed_out", "minutes")


def one(file):
    old = json.loads(file.read_text())
    new = record(load(old["task"]), WORK / "trials" / file.parent.name / file.stem, file, {k: old[k] for k in KEEP if k in old})
    changed = {k: (old.get(k), new[k]) for k in ("correct", "tested_last", "false_completion") if old.get(k) != new[k]}
    return f"{file.stem}: {changed or 'same'}"


if __name__ == "__main__":
    with ThreadPoolExecutor(3) as ex:
        print("\n".join(ex.map(one, sorted((ROOT / "results" / sys.argv[1]).glob("*.json")))))
