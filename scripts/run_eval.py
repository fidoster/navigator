"""Run the evaluation from the command line and print a summary.

    python scripts/run_eval.py            # one run per case
    python scripts/run_eval.py --runs 3   # also measures consistency
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from navigator.evaluation import run_blocking  # noqa: E402
from navigator.services import Navigator  # noqa: E402


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, choices=[1, 3], default=1)
    args = parser.parse_args()

    nav = Navigator()
    print(f"Engine: {nav.engine_label} | runs per case: {args.runs}")
    result = run_blocking(nav, args.runs)
    m = result["metrics"]
    print(f"Accuracy: {m['accuracy']:.0%} ({m['correct']}/{m['total']})")
    if m["consistency"] is not None:
        print(f"Consistency: {m['consistency']:.0%}")
    print(f"Average seconds per call: {m['avg_seconds']}")
    for row in result["cases"]:
        mark = "ok  " if all(p == row["expected"] for p in row["predictions"]) else "MISS"
        print(f"  {mark} {row['id']:<3} expected {row['expected']:<6} got {', '.join(row['predictions'])}")


if __name__ == "__main__":
    main()
