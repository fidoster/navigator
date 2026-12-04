"""Evaluation: how often does the classifier pick the reference colour?

Cases live in data/eval_cases.json with reference labels written from the
guidelines. The design is serverless-friendly (it runs on Vercel):
  - the browser asks the server to classify one case at a time, so no request
    runs long and nothing depends on a background thread;
  - the server then turns the collected predictions into metrics;
  - a published run, made locally with scripts/run_eval.py, is committed to
    data/eval_results_<engine>.json and shown when the page opens.
"""

import json
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from .policy import CATEGORY_KEYS

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
CASES_FILE = DATA_DIR / "eval_cases.json"


def results_file(key: str) -> Path:
    return DATA_DIR / f"eval_results_{key}.json"


def load_cases() -> list:
    return json.loads(CASES_FILE.read_text(encoding="utf-8"))


def cases_by_id() -> dict:
    return {c["id"]: c for c in load_cases()}


def load_results(key: str) -> dict | None:
    path = results_file(key)
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else None


def compute_metrics(rows: list, runs: int) -> dict:
    matrix = {e: {p: 0 for p in CATEGORY_KEYS} for e in CATEGORY_KEYS}
    for row in rows:
        for pred in row["predictions"]:
            if pred in CATEGORY_KEYS:
                matrix[row["expected"]][pred] += 1
    total = sum(len(r["predictions"]) for r in rows)
    correct = sum(r["predictions"].count(r["expected"]) for r in rows)
    recall = {}
    for key in CATEGORY_KEYS:
        n = sum(matrix[key].values())
        recall[key] = round(matrix[key][key] / n, 3) if n else None
    seconds = [s for r in rows for s in r["seconds"]]
    return {
        "accuracy": round(correct / total, 3) if total else 0,
        "correct": correct,
        "total": total,
        "consistency": (
            round(sum(1 for r in rows if len(set(r["predictions"])) == 1) / len(rows), 3)
            if runs > 1 and rows else None
        ),
        "recall": recall,
        "confusion": matrix,
        "avg_seconds": round(sum(seconds) / len(seconds), 2) if seconds else 0,
    }


def build_result(predictions: list, runs: int, engine: str, model: str,
                 wall_seconds: float) -> dict:
    """Merge client-collected predictions with the case file and score them.

    `predictions` items: {"id", "predictions": [...], "rationale", "seconds": [...]}.
    Expected labels always come from the server's case file, never the client.
    """
    cases = cases_by_id()
    rows = []
    for item in predictions:
        case = cases.get(item.get("id"))
        if not case:
            continue
        preds = [p for p in item.get("predictions", []) if p in CATEGORY_KEYS][:3]
        if not preds:
            continue
        rows.append({
            "id": case["id"], "field": case["field"], "text": case["text"],
            "expected": case["expected"], "predictions": preds,
            "rationale": str(item.get("rationale", ""))[:500],
            "seconds": [float(s) for s in item.get("seconds", [])][:3],
        })
    order = list(cases)
    rows.sort(key=lambda r: order.index(r["id"]))
    return {
        "engine": engine, "model": model, "runs": runs,
        "finished_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "wall_seconds": round(wall_seconds, 1),
        "metrics": compute_metrics(rows, runs),
        "cases": rows,
    }


def run_blocking(navigator, runs: int = 1, save: bool = True) -> dict:
    """Run every case locally (used by scripts/run_eval.py and the tests)."""
    started = time.perf_counter()
    cases = load_cases()
    jobs = [case for case in cases for _ in range(runs)]
    with ThreadPoolExecutor(max_workers=4) as pool:
        outputs = list(pool.map(lambda c: navigator.classify_task(c["text"]), jobs))
    predictions, k = [], 0
    for case in cases:
        outs = outputs[k:k + runs]
        k += runs
        predictions.append({
            "id": case["id"],
            "predictions": [o[0]["category"] for o in outs],
            "rationale": outs[0][0]["rationale"],
            "seconds": [o[1]["seconds"] for o in outs],
        })
    meta = outputs[0][1] if outputs else {}
    result = build_result(predictions, runs, meta.get("engine", "demo"),
                          meta.get("model", ""), time.perf_counter() - started)
    if save:
        results_file(navigator.result_key).write_text(
            json.dumps(result, indent=2, ensure_ascii=False), encoding="utf-8")
    return result
