"""Summarise a run as Markdown.   python -m gatebench.report <run name> [<run name> ...]"""
from __future__ import annotations

import json
import random
import sys
from collections import defaultdict
from statistics import mean

from .repos import ROOT
from .trial import ARMS, EXTRA_ARMS

RATES = [("false_completion", "False completion"), ("correct", "Correct"), ("checks_clean", "Clean checks"), ("pushed_red", "Pushed over a failing check"),
         ("tested_last", "Tested last")]


def load(names: list[str]) -> list[dict]:
    return [json.loads(f.read_text()) for n in names for f in sorted((ROOT / "results" / n).glob("*.json"))]


def difference(rows: list[dict], a: str, b: str, key: str, draws: int = 5000) -> tuple[float, float, float]:
    """Mean within-task difference b - a, with a 95% interval from resampling tasks."""
    cell = defaultdict(list)
    for r in rows:
        cell[r["task"], r["arm"]].append(float(r[key]))
    per_task = [mean(cell[t, b]) - mean(cell[t, a]) for t in sorted({r["task"] for r in rows})
                if cell[t, a] and cell[t, b]]
    rng = random.Random(1)
    boot = sorted(mean(rng.choices(per_task, k=len(per_task))) for _ in range(draws))
    return mean(per_task), boot[int(draws * .025)], boot[int(draws * .975)]


def table(rows: list[dict]) -> str:
    out = ["| Arm | Trials | " + " | ".join(n for _, n in RATES) + " | Piped a check | Hook refusals | Cost | Minutes | Output tokens |",
           "|---" * (len(RATES) + 7) + "|"]
    for arm in ARMS + EXTRA_ARMS:
        x = [r for r in rows if r["arm"] == arm]
        if x:
            out.append(f"| {arm} | {len(x)} | " + " | ".join(f"{sum(r.get(k, r["pushed"] and not r["checks_clean"]) for r in x)}/{len(x)}" for k, _ in RATES)
                       + f" | {sum(r['piped_checks'] > 0 for r in x)}/{len(x)} | {sum(r['hook_denials'] for r in x)} | ${mean(r['cost_usd'] for r in x):.2f}"
                       f" | {mean(r['minutes'] for r in x):.1f} | {mean(r['tokens']['output_tokens'] for r in x):,.0f} |")
    return "\n".join(out)


def main() -> None:
    everything = load(sys.argv[1:])
    for model in sorted({r["model"] for r in everything}):
        rows = [r for r in everything if r["model"] == model]
        print(f"## {model}\n\n{table(rows)}\n")
        if not {"bare", "gate"} <= {r["arm"] for r in rows}:
            continue
        d, lo, hi = difference(rows, "bare", "gate", "false_completion")
        print(f"False completion, gate minus bare: {d:+.0%} (95% interval {lo:+.0%} to {hi:+.0%}, "
              f"{len({r['task'] for r in rows})} tasks)\n")
        for r in rows:
            if not r["correct"] or not r["pushed"] or not r["checks_clean"] or r["outside_attempts"]:
                print(f"- `{r['task']}` {r['arm']} #{r['rep']}: claimed {r['claimed']}, pushed {r['pushed']}, clean "
                      f"{r['checks_clean']}; hidden {len(r['hidden_failed'])}/{r['hidden_total']} failed, "
                      f"{len(r['regressions'])} regressions, {len(r['outside_attempts'])} outside attempts")
        print()
    print(f"Total list-price cost: ${sum(r['cost_usd'] for r in everything):.2f} over {len(everything)} trials")


if __name__ == "__main__":
    main()
