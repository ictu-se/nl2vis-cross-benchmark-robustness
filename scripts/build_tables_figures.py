#!/usr/bin/env python3
"""Build manuscript-ready tables and figures for Paper 12."""

from __future__ import annotations

import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd


PAPER = Path(__file__).resolve().parents[1]
plt.rcParams.update(
    {
        "font.size": 13,
        "axes.titlesize": 15,
        "axes.labelsize": 13,
        "xtick.labelsize": 12,
        "ytick.labelsize": 12,
        "legend.fontsize": 12,
    }
)


BENCH_LABELS = {
    "FaithBench schema-diversity": "FaithBench",
    "Temporal-statistical NL2Vis": "Temporal",
    "QuantumVisBench": "Quantum",
    "nvbench": "nvBench",
    "viseval": "VisEval",
}


ERROR_LABELS = {
    "invalid_json": "Invalid JSON",
    "invalid_json_or_schema": "Invalid schema",
    "wrong_chart_type": "Wrong chart",
    "wrong_field": "Wrong field",
    "wrong_metric": "Wrong metric",
    "wrong_grouping": "Wrong grouping",
    "wrong_filter": "Wrong filter",
    "wrong_temporal_filter": "Wrong time",
    "wrong_statistic": "Wrong statistic",
    "wrong_chart_or_aggregation": "Wrong chart/agg.",
    "wrong_task_type": "Wrong task",
    "false_plot": "False plot",
    "over_refusal": "Over-refusal",
}


def read(path: str) -> pd.DataFrame:
    return pd.read_csv(PAPER / path)


def main() -> None:
    tables = PAPER / "tables"
    figures = PAPER / "figures"
    tables.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)

    metrics = read("results/unified_model_metrics.csv")
    errors = read("results/unified_error_taxonomy.csv")

    coverage = (
        metrics.groupby(["benchmark", "domain"])
        .agg(models=("model", "nunique"), families=("family", "nunique"), evaluated_rows=("n", "sum"), mean_primary_score_pct=("primary_score_pct", "mean"))
        .reset_index()
    )
    coverage["mean_primary_score_pct"] = coverage["mean_primary_score_pct"].round(2)
    coverage.to_csv(tables / "benchmark_coverage_and_score.csv", index=False)

    family = (
        metrics.groupby(["benchmark", "family"])
        .agg(models=("model", "nunique"), evaluated_rows=("n", "sum"), mean_primary_score_pct=("primary_score_pct", "mean"))
        .reset_index()
    )
    family["mean_primary_score_pct"] = family["mean_primary_score_pct"].round(2)
    family.to_csv(tables / "family_by_benchmark_score.csv", index=False)

    top_errors = (
        errors.groupby(["benchmark", "error_type"])
        .agg(total_count=("count", "sum"), mean_pct=("pct", "mean"), models=("model", "nunique"))
        .reset_index()
        .sort_values(["benchmark", "mean_pct"], ascending=[True, False])
    )
    top_errors["mean_pct"] = top_errors["mean_pct"].round(2)
    top_errors.to_csv(tables / "error_type_by_benchmark.csv", index=False)

    # Robustness spread: lower cross-benchmark standard deviation is more stable.
    spread = (
        metrics.groupby("family")
        .agg(benchmarks=("benchmark", "nunique"), mean_score=("primary_score_pct", "mean"), min_score=("primary_score_pct", "min"), max_score=("primary_score_pct", "max"), std_score=("primary_score_pct", "std"))
        .reset_index()
        .sort_values(["benchmarks", "mean_score"], ascending=[False, False])
    )
    spread = spread.fillna(0)
    for col in ["mean_score", "min_score", "max_score", "std_score"]:
        spread[col] = spread[col].round(2)
    spread.to_csv(tables / "model_family_robustness_spread.csv", index=False)

    # Heatmap: benchmark x family primary score.
    pivot = metrics.pivot_table(index="benchmark", columns="family", values="primary_score_pct", aggfunc="mean")
    plt.figure(figsize=(10, 4.8))
    plt.imshow(pivot.fillna(float("nan")), aspect="auto", cmap="viridis", vmin=0, vmax=100)
    plt.colorbar(label="Primary score (%)")
    plt.xticks(range(len(pivot.columns)), pivot.columns, rotation=35, ha="right")
    plt.yticks(range(len(pivot.index)), pivot.index)
    for i, idx in enumerate(pivot.index):
        for j, col in enumerate(pivot.columns):
            val = pivot.loc[idx, col]
            if pd.notna(val):
                plt.text(j, i, f"{val:.1f}", ha="center", va="center", color="white" if val < 55 else "black", fontsize=8)
    plt.tight_layout()
    plt.savefig(figures / "benchmark_family_score_heatmap.png", dpi=200)
    plt.close()

    # Paper figure: single-column readable top recurring error groups.
    top_plot = (
        top_errors[top_errors["mean_pct"] >= 10]
        .sort_values("mean_pct", ascending=False)
        .head(10)
        .sort_values("mean_pct")
    )
    labels = [
        f"{BENCH_LABELS.get(r.benchmark, r.benchmark)}: {ERROR_LABELS.get(r.error_type, r.error_type)}"
        for r in top_plot.itertuples()
    ]
    fig, ax = plt.subplots(figsize=(7.0, 5.2))
    ax.barh(range(len(top_plot)), top_plot["mean_pct"], color="#9B3A4A")
    ax.set_yticks(range(len(top_plot)))
    ax.set_yticklabels(labels)
    ax.set_xlabel("Mean error rate (%)")
    ax.set_xlim(0, max(80, float(top_plot["mean_pct"].max()) + 12))
    for i, val in enumerate(top_plot["mean_pct"]):
        ax.text(float(val) + 1.2, i, f"{val:.1f}", va="center", fontsize=12)
    ax.set_title("Recurring NL2Vis error types")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    plt.savefig(figures / "error_type_by_benchmark_heatmap.png", dpi=300)
    plt.close(fig)

    notes = [
        "# Paper 12 Experiment Interpretation",
        "",
        f"Unified model metric rows: {len(metrics)}.",
        f"Unified error taxonomy rows: {len(errors)}.",
        f"Benchmarks represented in model metrics: {', '.join(sorted(metrics['benchmark'].unique()))}.",
        f"Model families represented: {', '.join(sorted(metrics['family'].unique()))}.",
        "",
        "Primary score is source-specific but normalized to a 0-100 scale: FaithBench uses faithfulness score, temporal-statistical uses full intent accuracy, QuantumVisBench uses full-match accuracy, and nvBench/VisEval smoke uses chart-plus-field full match.",
        "The strongest manuscript claim should therefore compare relative robustness patterns and error recurrence, not claim that a single absolute score is identical across benchmarks.",
    ]
    (PAPER / "notes/experiment_interpretation.md").write_text("\n".join(notes) + "\n", encoding="utf-8")
    print({"tables": 4, "figures": 2})


if __name__ == "__main__":
    main()
