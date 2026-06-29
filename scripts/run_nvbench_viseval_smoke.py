#!/usr/bin/env python3
"""Run a small cross-family NL2Vis smoke test on nvBench and VisEval.

The runner asks local Ollama models for a compact chart intent JSON and
evaluates chart type plus x/y field grounding against benchmark gold metadata.
It is intentionally small: the goal is to test cross-benchmark behavior before
scaling to a long run.
"""

from __future__ import annotations

import argparse
import json
import os
import random
import re
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from typing import Any


PAPER = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get("NL2VIS_WORKSPACE_ROOT", str(PAPER))).resolve()

DEFAULT_MODELS = [
    "qwen2.5:3b",
    "llama3.2:3b",
    "phi3.5:latest",
    "codegemma:7b",
    "granite3.1-dense:2b",
]


@dataclass
class Case:
    benchmark: str
    case_id: str
    query: str
    gold_chart: str
    gold_x: str
    gold_y: str
    db_id: str
    hardness: str


def normalize(value: Any) -> str:
    text = "" if value is None else str(value)
    text = text.lower().strip()
    text = re.sub(r"[^a-z0-9_*]+", "_", text)
    text = re.sub(r"_+", "_", text).strip("_")
    aliases = {
        "bar_chart": "bar",
        "line_chart": "line",
        "scatter_plot": "scatter",
        "scatter_chart": "scatter",
        "pie_chart": "pie",
        "area_chart": "area",
    }
    text = aliases.get(text, text)
    return text


def load_cases(path: Path, benchmark: str, sample_size: int, seed: int) -> list[Case]:
    data = json.loads(path.read_text(encoding="utf-8"))
    cases: list[Case] = []
    for key, rec in data.items():
        queries = rec.get("nl_queries") or []
        vis_obj = rec.get("vis_obj") or {}
        if not queries:
            continue
        cases.append(
            Case(
                benchmark=benchmark,
                case_id=str(key),
                query=str(queries[0]),
                gold_chart=normalize(vis_obj.get("chart") or rec.get("chart")),
                gold_x=normalize(vis_obj.get("x_name")),
                gold_y=normalize(vis_obj.get("y_name")),
                db_id=str(rec.get("db_id", "")),
                hardness=str(rec.get("hardness", "")),
            )
        )
    rng = random.Random(seed)
    rng.shuffle(cases)
    return cases[:sample_size]


def ollama_generate(model: str, prompt: str, timeout: int) -> tuple[str, float, str]:
    payload = {
        "model": model,
        "prompt": prompt,
        "stream": False,
        "options": {"temperature": 0, "num_predict": 220},
    }
    req = urllib.request.Request(
        "http://127.0.0.1:11434/api/generate",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    start = time.time()
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            obj = json.loads(resp.read().decode("utf-8", errors="replace"))
        return str(obj.get("response", "")), time.time() - start, ""
    except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as exc:
        return "", time.time() - start, str(exc)


def extract_json(text: str) -> dict[str, Any] | None:
    text = re.sub(r"<think>.*?</think>", "", text, flags=re.DOTALL | re.IGNORECASE)
    decoder = json.JSONDecoder()
    starts = [m.start() for m in re.finditer(r"\{", text)]
    for start in starts:
        try:
            obj, _ = decoder.raw_decode(text[start:])
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    return None


def build_prompt(case: Case) -> str:
    return (
        "You are evaluating a natural-language-to-visualization query. "
        "Return only one JSON object with these keys: chart_type, x_field, y_field, aggregation, filters. "
        "Use null when a field is not specified. Do not include prose.\n\n"
        f"Query: {case.query}\n"
        "JSON:"
    )


def evaluate(pred: dict[str, Any] | None, case: Case, error: str) -> dict[str, Any]:
    if pred is None:
        return {
            "json_valid": False,
            "chart_match": False,
            "x_match": False,
            "y_match": False,
            "field_pair_match": False,
            "full_match": False,
            "failure_tags": "invalid_json" if not error else "runtime_error",
        }
    pred_chart = normalize(pred.get("chart_type"))
    pred_x = normalize(pred.get("x_field"))
    pred_y = normalize(pred.get("y_field"))
    pred_agg = json.dumps(pred.get("aggregation"), ensure_ascii=False).lower()
    chart_match = pred_chart == case.gold_chart
    x_match = pred_x == case.gold_x
    y_match = pred_y == case.gold_y
    if not y_match and "count" in case.gold_y and ("count" in pred_agg or pred_y in {"count", "count_*", ""}):
        y_match = True
    if not y_match and case.gold_y.endswith(pred_y) and pred_y:
        y_match = True
    field_pair_match = x_match and y_match
    tags = []
    if not chart_match:
        tags.append("wrong_chart_type")
    if not x_match or not y_match:
        tags.append("wrong_field")
    return {
        "json_valid": True,
        "chart_match": chart_match,
        "x_match": x_match,
        "y_match": y_match,
        "field_pair_match": field_pair_match,
        "full_match": chart_match and field_pair_match,
        "failure_tags": "|".join(tags),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sample-size", type=int, default=20)
    parser.add_argument("--seed", type=int, default=12012)
    parser.add_argument("--timeout", type=int, default=90)
    parser.add_argument("--run-id", default="nvbench_viseval_smoke")
    parser.add_argument("--resume", action="store_true")
    parser.add_argument("--models", nargs="*", default=DEFAULT_MODELS)
    args = parser.parse_args()

    out_dir = PAPER / "results" / args.run_id
    out_dir.mkdir(parents=True, exist_ok=True)
    out_jsonl = out_dir / "outputs.jsonl"

    sources = [
        (ROOT / "data_benchmarks/datasets/nvBench/NVBench.json", "nvbench"),
        (ROOT / "data_benchmarks/datasets/VisEval/dataset/visEval_dataset/visEval.json", "viseval"),
    ]
    cases: list[Case] = []
    for path, name in sources:
        cases.extend(load_cases(path, name, args.sample_size, args.seed))

    rows = []
    completed: set[tuple[str, str, str]] = set()
    if args.resume and out_jsonl.exists():
        with out_jsonl.open(encoding="utf-8") as f:
            for line in f:
                try:
                    row = json.loads(line)
                except json.JSONDecodeError:
                    continue
                key = (str(row.get("benchmark")), str(row.get("case_id")), str(row.get("model")))
                completed.add(key)
                rows.append(row)

    mode = "a" if args.resume and out_jsonl.exists() else "w"
    with out_jsonl.open(mode, encoding="utf-8") as f:
        for model in args.models:
            for case in cases:
                key = (case.benchmark, case.case_id, model)
                if key in completed:
                    continue
                response, elapsed, error = ollama_generate(model, build_prompt(case), args.timeout)
                pred = extract_json(response)
                metrics = evaluate(pred, case, error)
                row = {
                    "benchmark": case.benchmark,
                    "case_id": case.case_id,
                    "model": model,
                    "family": model.split(":")[0].split("-")[0],
                    "query": case.query,
                    "db_id": case.db_id,
                    "hardness": case.hardness,
                    "gold_chart": case.gold_chart,
                    "gold_x": case.gold_x,
                    "gold_y": case.gold_y,
                    "raw_response": response,
                    "elapsed_sec": round(elapsed, 3),
                    "runtime_error": error,
                    "pred": pred or {},
                    **metrics,
                }
                rows.append(row)
                f.write(json.dumps(row, ensure_ascii=False) + "\n")
                f.flush()

    summary: dict[str, Any] = {
        "run_id": args.run_id,
        "models": args.models,
        "sample_size_per_benchmark": args.sample_size,
        "rows": len(rows),
        "completed_before_resume": len(completed),
    }
    by_key: dict[tuple[str, str], list[dict[str, Any]]] = {}
    for row in rows:
        by_key.setdefault((row["benchmark"], row["model"]), []).append(row)
    summary_rows = []
    for (benchmark, model), group in sorted(by_key.items()):
        n = len(group)
        summary_rows.append(
            {
                "benchmark": benchmark,
                "model": model,
                "family": group[0]["family"],
                "n": n,
                "json_valid_pct": round(100 * sum(bool(r["json_valid"]) for r in group) / n, 2),
                "chart_match_pct": round(100 * sum(bool(r["chart_match"]) for r in group) / n, 2),
                "field_pair_match_pct": round(100 * sum(bool(r["field_pair_match"]) for r in group) / n, 2),
                "full_match_pct": round(100 * sum(bool(r["full_match"]) for r in group) / n, 2),
                "mean_elapsed_sec": round(sum(float(r["elapsed_sec"]) for r in group) / n, 3),
                "wrong_chart_type_n": sum("wrong_chart_type" in str(r["failure_tags"]) for r in group),
                "wrong_field_n": sum("wrong_field" in str(r["failure_tags"]) for r in group),
                "invalid_json_n": sum(not bool(r["json_valid"]) for r in group),
            }
        )

    import csv

    with (out_dir / "summary_by_model.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)
    (out_dir / "summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
