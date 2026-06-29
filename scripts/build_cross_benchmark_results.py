#!/usr/bin/env python3
"""Normalize available NL2Vis robustness artifacts into shared result tables."""

from __future__ import annotations

import csv
import json
import os
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any


PAPER = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get("NL2VIS_WORKSPACE_ROOT", str(PAPER))).resolve()


def family(model: str) -> str:
    low = model.lower()
    if "qwen" in low:
        return "Qwen"
    if "llama" in low:
        return "Llama"
    if "gemma" in low:
        return "Gemma"
    if "phi" in low:
        return "Phi"
    if "deepseek" in low:
        return "DeepSeek"
    if "mistral" in low or "mixtral" in low:
        return "Mistral"
    if "granite" in low:
        return "Granite"
    return model.split(":")[0]


def read_csv(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        return []
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def pct(value: Any) -> float:
    try:
        x = float(value)
    except (TypeError, ValueError):
        return 0.0
    return x * 100 if 0 <= x <= 1 else x


def add_metric(rows: list[dict[str, Any]], benchmark: str, domain: str, source: str, model: str, n: Any, score: Any, **metrics: Any) -> None:
    row = {
        "benchmark": benchmark,
        "domain": domain,
        "source_file": source,
        "model": model,
        "family": family(model),
        "n": int(float(n or 0)),
        "primary_score_pct": round(pct(score), 3),
    }
    for key, value in metrics.items():
        row[key] = round(pct(value), 3) if isinstance(value, (int, float, str)) and str(value).replace(".", "", 1).replace("-", "", 1).isdigit() else value
    rows.append(row)


def build_model_metrics() -> list[dict[str, Any]]:
    rows: list[dict[str, Any]] = []

    # FaithBench schema-diversity stress: same sample, five model families.
    fb = ROOT / "data_benchmarks/benchmark/faithbench/results/schema_diversity_stress_20260618_full/summary_by_model_method.csv"
    for r in read_csv(fb):
        add_metric(
            rows,
            "FaithBench schema-diversity",
            "multilingual faithfulness",
            str(fb.relative_to(ROOT)),
            r["model"],
            r["n"],
            r["faithfulness_score"],
            json_valid_pct=100.0,
            execution_pct=r.get("execution_score", 0),
            grounding_pct=r.get("grounding_score", 0),
            decision_pct=r.get("decision_score", 0),
            render_ok_pct=r.get("render_ok_pct", 0),
            false_plot_pct=r.get("unsafe_plot_pct", 0),
            over_refusal_pct=r.get("unnecessary_clarification_pct", 0),
        )

    # Paper 08 temporal-statistical benchmark: use stable full intent-first rows.
    p08 = ROOT / "manuscripts/08_temporal_statistical_intent_nl2vis/reports/cross_family_summary.csv"
    p08_candidates: dict[str, dict[str, str]] = {}
    for r in read_csv(p08):
        if r.get("group") == "overall" and r.get("value") == "overall" and r.get("mode") == "intent_first":
            n = int(float(r.get("n") or 0))
            if n >= 60:
                old = p08_candidates.get(r["model"])
                if old is None or n > int(float(old.get("n") or 0)):
                    p08_candidates[r["model"]] = r
    for r in p08_candidates.values():
        n = int(float(r.get("n") or 0))
        add_metric(
            rows,
            "Temporal-statistical NL2Vis",
            "temporal/statistical intent",
            str(p08.relative_to(ROOT)),
            r["model"],
            n,
            r.get("full_intent_acc_pct", 0),
            json_valid_pct=r.get("json_ok_pct", 0),
            schema_ok_pct=r.get("schema_ok_pct", 0),
            answerability_pct=r.get("answerability_acc_pct", 0),
            chart_type_pct=r.get("chart_type_acc_pct", 0),
            field_f1_pct=100 * float(r.get("required_field_f1") or 0),
            false_plot_pct=r.get("false_plot_unanswerable_pct", 0),
            over_refusal_pct=r.get("over_refusal_pct", 0),
        )

    # Paper 10 QuantumVisBench: final expanded run.
    qv_summary = ROOT / "manuscripts/10_quantumvisbench_qse_nl2vis/results/v2_expanded_final_20260625/ollama_smoke_20260625_221806_summary.json"
    if qv_summary.exists():
        data = json.loads(qv_summary.read_text(encoding="utf-8"))
        for model, r in data.items():
            add_metric(
                rows,
                "QuantumVisBench",
                "quantum software engineering",
                str(qv_summary.relative_to(ROOT)),
                model,
                r.get("n", 0),
                r.get("full_match", 0),
                json_valid_pct=r.get("json_valid", 0),
                answerability_pct=r.get("answerability", 0),
                task_type_pct=r.get("task_type", 0),
                metric_pct=r.get("metric", 0),
                chart_type_pct=r.get("chart_type", 0),
            )

    # New nvBench/VisEval runs. Prefer the largest scaled run, fall back to smoke.
    candidate_runs = sorted((PAPER / "results").glob("nvbench_viseval_*/summary_by_model.csv"))
    nv = None
    if candidate_runs:
        def run_rows(path: Path) -> int:
            rows = read_csv(path)
            return sum(int(float(r.get("n") or 0)) for r in rows)
        nv = max(candidate_runs, key=run_rows)
    if nv is None:
        nv = PAPER / "results/nvbench_viseval_smoke/summary_by_model.csv"
    for r in read_csv(nv):
        add_metric(
            rows,
            r["benchmark"],
            "relational NL2Vis",
            str(nv.relative_to(PAPER)),
            r["model"],
            r["n"],
            r["full_match_pct"],
            json_valid_pct=r.get("json_valid_pct", 0),
            chart_type_pct=r.get("chart_match_pct", 0),
            field_pair_pct=r.get("field_pair_match_pct", 0),
            wrong_chart_type_n=r.get("wrong_chart_type_n", 0),
            wrong_field_n=r.get("wrong_field_n", 0),
            invalid_json_n=r.get("invalid_json_n", 0),
        )

    return rows


def build_error_rows(model_rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []

    # FaithBench per-output tags.
    fb = ROOT / "data_benchmarks/benchmark/faithbench/results/schema_diversity_stress_20260618_full/per_output_metrics.csv"
    tag_map = {
        "invalid_json": "invalid_json",
        "parse_error": "invalid_json",
        "wrong_chart_type": "wrong_chart_type",
        "wrong_fields": "wrong_field",
        "bad_fields": "wrong_field",
        "unsafe_plot": "false_plot",
        "unnecessary_clarification": "over_refusal",
    }
    if fb.exists():
        counts: dict[tuple[str, str], Counter[str]] = defaultdict(Counter)
        totals: Counter[tuple[str, str]] = Counter()
        for r in read_csv(fb):
            key = ("FaithBench schema-diversity", r["model"])
            totals[key] += 1
            tags = str(r.get("failure_tags", ""))
            if r.get("parse_error"):
                tags += "|parse_error"
            if r.get("unsafe_plot") == "True":
                tags += "|unsafe_plot"
            if r.get("unnecessary_clarification") == "True":
                tags += "|unnecessary_clarification"
            for tag, unified in tag_map.items():
                if tag in tags:
                    counts[key][unified] += 1
        for (benchmark, model), c in counts.items():
            n = totals[(benchmark, model)]
            for error_type, count in c.items():
                out.append({"benchmark": benchmark, "model": model, "family": family(model), "n": n, "error_type": error_type, "count": count, "pct": round(100 * count / n, 3)})

    # Paper 08 taxonomy summary.
    p08 = ROOT / "manuscripts/08_temporal_statistical_intent_nl2vis/reports/error_taxonomy_summary.csv"
    mapping = {
        "parse_or_schema_failure": "invalid_json_or_schema",
        "false_plot_unanswerable": "false_plot",
        "over_refusal": "over_refusal",
        "task_type_confusion": "wrong_task_type",
        "field_grounding_failure": "wrong_field",
        "temporal_filter_mismatch": "wrong_temporal_filter",
        "statistic_mismatch": "wrong_statistic",
        "chart_or_aggregation_mismatch": "wrong_chart_or_aggregation",
    }
    for r in read_csv(p08):
        if r.get("group") == "overall" and r.get("value") == "overall" and r.get("run_dir", "").startswith("full_"):
            model = r["run_dir"].replace("full_", "")
            model_lookup = {
                "codegemma_7b": "codegemma:7b",
                "llama32_3b": "llama3.2:3b",
                "mistral_small_24b": "mistral-small:24b",
            }
            model = model_lookup.get(model, model)
            n = int(float(r["n"]))
            for prefix, unified in mapping.items():
                count = int(float(r.get(prefix + "_n") or 0))
                out.append({"benchmark": "Temporal-statistical NL2Vis", "model": model, "family": family(model), "n": n, "error_type": unified, "count": count, "pct": round(100 * count / n, 3)})

    # QuantumVisBench failure summary.
    qv = ROOT / "manuscripts/10_quantumvisbench_qse_nl2vis/results/v2_expanded_final_20260625/ollama_smoke_20260625_221806_failure_by_model.csv"
    for r in read_csv(qv):
        model = r["model"]
        n = int(float(r["n"]))
        for col, unified in [
            ("invalid_json", "invalid_json"),
            ("false_plot", "false_plot"),
            ("over_refusal", "over_refusal"),
            ("wrong_task_type", "wrong_task_type"),
            ("wrong_metric", "wrong_metric"),
            ("wrong_group_by", "wrong_grouping"),
            ("wrong_chart_type", "wrong_chart_type"),
            ("wrong_filter", "wrong_filter"),
        ]:
            count = int(float(r.get(col) or 0))
            out.append({"benchmark": "QuantumVisBench", "model": model, "family": family(model), "n": n, "error_type": unified, "count": count, "pct": round(100 * count / n, 3)})

    # New nvBench/VisEval smoke output.
    candidate_outputs = sorted((PAPER / "results").glob("nvbench_viseval_*/outputs.jsonl"))
    smoke = None
    if candidate_outputs:
        smoke = max(candidate_outputs, key=lambda p: sum(1 for _ in p.open(encoding="utf-8")))
    if smoke is None:
        smoke = PAPER / "results/nvbench_viseval_smoke/outputs.jsonl"
    if smoke.exists():
        counts = defaultdict(Counter)
        totals = Counter()
        with smoke.open(encoding="utf-8") as f:
            for line in f:
                r = json.loads(line)
                key = (r["benchmark"], r["model"])
                totals[key] += 1
                tags = str(r.get("failure_tags", ""))
                for tag in tags.split("|"):
                    if tag:
                        counts[key][tag] += 1
        for (benchmark, model), c in counts.items():
            n = totals[(benchmark, model)]
            for error_type, count in c.items():
                out.append({"benchmark": benchmark, "model": model, "family": family(model), "n": n, "error_type": error_type, "count": count, "pct": round(100 * count / n, 3)})

    return out


def write_csv(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    if not rows:
        path.write_text("", encoding="utf-8")
        return
    keys = list(rows[0].keys())
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=keys, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(rows)


def main() -> None:
    model_rows = build_model_metrics()
    error_rows = build_error_rows(model_rows)
    write_csv(PAPER / "results/unified_model_metrics.csv", model_rows)
    write_csv(PAPER / "results/unified_error_taxonomy.csv", error_rows)

    by_benchmark = Counter(r["benchmark"] for r in model_rows)
    by_family = Counter(r["family"] for r in model_rows)
    summary = {
        "model_metric_rows": len(model_rows),
        "error_taxonomy_rows": len(error_rows),
        "benchmarks": dict(sorted(by_benchmark.items())),
        "families": dict(sorted(by_family.items())),
        "outputs": [
            "results/unified_model_metrics.csv",
            "results/unified_error_taxonomy.csv",
        ],
    }
    (PAPER / "results/cross_benchmark_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
