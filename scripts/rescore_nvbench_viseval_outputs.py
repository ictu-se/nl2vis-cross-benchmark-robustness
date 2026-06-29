#!/usr/bin/env python3
"""Rescore saved nvBench/VisEval Ollama outputs without calling models."""

from __future__ import annotations

import argparse
import csv
import json
import re
from pathlib import Path
from typing import Any


PAPER = Path(__file__).resolve().parents[1]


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
    return aliases.get(text, text)


def evaluate(row: dict[str, Any]) -> dict[str, Any]:
    pred = row.get("pred") or {}
    if isinstance(pred, str):
        try:
            pred = json.loads(pred)
        except json.JSONDecodeError:
            pred = {}
    if not isinstance(pred, dict) or not pred:
        return {
            "json_valid": False,
            "chart_match": False,
            "x_match": False,
            "y_match": False,
            "field_pair_match": False,
            "full_match": False,
            "failure_tags": "runtime_error" if row.get("runtime_error") else "invalid_json",
        }
    pred_chart = normalize(pred.get("chart_type"))
    pred_x = normalize(pred.get("x_field"))
    pred_y = normalize(pred.get("y_field"))
    pred_agg = json.dumps(pred.get("aggregation"), ensure_ascii=False).lower()
    gold_chart = normalize(row.get("gold_chart"))
    gold_x = normalize(row.get("gold_x"))
    gold_y = normalize(row.get("gold_y"))
    chart_match = pred_chart == gold_chart
    x_match = pred_x == gold_x
    y_match = pred_y == gold_y
    if not y_match and "count" in gold_y and ("count" in pred_agg or pred_y in {"count", "count_*", ""}):
        y_match = True
    if not y_match and gold_y.endswith(pred_y) and pred_y:
        y_match = True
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
        "field_pair_match": x_match and y_match,
        "full_match": chart_match and x_match and y_match,
        "failure_tags": "|".join(tags),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--run-id", required=True)
    args = parser.parse_args()
    out_dir = PAPER / "results" / args.run_id
    path = out_dir / "outputs.jsonl"
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            row.update(evaluate(row))
            rows.append(row)
    with path.open("w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")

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
    with (out_dir / "summary_by_model.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(summary_rows[0].keys()))
        writer.writeheader()
        writer.writerows(summary_rows)
    print(json.dumps({"run_id": args.run_id, "rows": len(rows), "summary_rows": len(summary_rows)}, indent=2))


if __name__ == "__main__":
    main()
