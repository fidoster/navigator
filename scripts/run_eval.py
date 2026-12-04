"""Run the evaluation from the command line, print a summary and save the run.

    python scripts/run_eval.py              # local engine, one run per case
    python scripts/run_eval.py --runs 3     # also measures consistency
    python scripts/run_eval.py --runs 3 --url https://your-app.vercel.app

With --url the cases are classified by a deployed app through its public API,
so the model key never has to be on this machine. Add --code (or set
NAVIGATOR_ACCESS_CODE) if the deployment needs an access code. Either way the
result is saved to data/eval_results_<provider>.json; commit that file and the
Evaluation page shows the run when it opens.
"""

import argparse
import json
import os
import sys
import time
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from navigator.evaluation import results_file, run_blocking  # noqa: E402


def _api(base: str, path: str, body: dict | None = None, code: str = "") -> dict:
    req = urllib.request.Request(
        base + path, data=json.dumps(body).encode() if body is not None else None,
        headers={"Content-Type": "application/json", "X-Access-Code": code, "X-Lang": "en"})
    with urllib.request.urlopen(req, timeout=180) as res:
        return json.load(res)


def run_remote(base: str, runs: int, code: str) -> dict:
    base = base.rstrip("/")
    provider = _api(base, "/api/health")["provider"]
    ids = _api(base, "/api/eval/results")["case_ids"]
    started = time.perf_counter()
    jobs = [cid for cid in ids for _ in range(runs)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        outs = list(pool.map(lambda cid: _api(base, "/api/eval/case", {"id": cid}, code), jobs))
    rows = {}
    for out in outs:
        row = rows.setdefault(out["id"], {"id": out["id"], "predictions": [], "seconds": [],
                                          "rationale": out["rationale"]})
        row["predictions"].append(out["category"])
        row["seconds"].append(out["seconds"])
    result = _api(base, "/api/eval/summary", {
        "runs": runs, "rows": list(rows.values()),
        "wall_seconds": time.perf_counter() - started}, code)
    results_file(provider).write_text(json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"Saved {results_file(provider).name}")
    return result


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--runs", type=int, choices=[1, 3], default=1)
    parser.add_argument("--url", help="classify through a deployed app instead of locally")
    parser.add_argument("--code", default=os.environ.get("NAVIGATOR_ACCESS_CODE", ""))
    args = parser.parse_args()

    if args.url:
        print(f"Remote run: {args.url} | runs per case: {args.runs}")
        result = run_remote(args.url, args.runs, args.code)
    else:
        from navigator.services import Navigator

        nav = Navigator()
        print(f"Engine: {nav.engine_label} | runs per case: {args.runs}")
        result = run_blocking(nav, args.runs)
    m = result["metrics"]
    print(f"Model: {result['model']}")
    print(f"Accuracy: {m['accuracy']:.0%} ({m['correct']}/{m['total']})")
    if m["consistency"] is not None:
        print(f"Consistency: {m['consistency']:.0%}")
    print(f"Average seconds per call: {m['avg_seconds']}")
    for row in result["cases"]:
        mark = "ok  " if all(p == row["expected"] for p in row["predictions"]) else "MISS"
        print(f"  {mark} {row['id']:<3} expected {row['expected']:<6} got {', '.join(row['predictions'])}")


if __name__ == "__main__":
    main()
