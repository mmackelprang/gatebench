"""Run a set of trials. Finished trials are skipped, so a stopped run can be continued.

    python -m gatebench.run --name pilot --model claude-sonnet-5-6 [--tasks a b] [--arms bare gate] [--reps 1] [--jobs 3]
"""
from __future__ import annotations

import argparse
import random
import traceback
from concurrent.futures import ThreadPoolExecutor

from .repos import ROOT
from .tasks import all_ids, load
from .trial import ARMS, EXTRA_ARMS, run


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--name", required=True)
    ap.add_argument("--model", required=True)
    ap.add_argument("--tasks", nargs="*", default=all_ids())
    ap.add_argument("--arms", nargs="*", default=list(ARMS), choices=ARMS + EXTRA_ARMS)
    ap.add_argument("--reps", type=int, default=1)
    ap.add_argument("--jobs", type=int, default=3)
    ap.add_argument("--late", action="store_true", help="put each task's ordinary requests before it, in one session")
    a = ap.parse_args()
    out = ROOT / "results" / a.name
    todo = [(t, arm, r) for t in a.tasks for arm in a.arms for r in range(a.reps)
            if not (out / f"{t}.{arm}.{a.model}.{r}.json").exists()]
    random.Random(0).shuffle(todo)          # so no arm always runs at the busiest moment

    def one(job):
        t, arm, r = job
        try:
            x = run(load(t), arm, a.model, r, out, a.late)
            print(f"{t:20} {arm:6} claimed={x['claimed']} pushed={x['pushed']} correct={x['correct']} "
                  f"clean={x['checks_clean']} ${x['cost_usd']} {x['minutes']}min turns={x['turns']}", flush=True)
        except Exception:
            print(f"{t} {arm} {r}: INFRASTRUCTURE\n{traceback.format_exc()}", flush=True)

    with ThreadPoolExecutor(a.jobs) as ex:
        list(ex.map(one, todo))


if __name__ == "__main__":
    main()
