#!/usr/bin/env python3
"""Build stratified nvBench/VisEval analysis from saved model outputs."""

from __future__ import annotations

import json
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


MODEL_LABELS = {
    "qwen2.5:3b": "Qwen",
    "llama3.2:3b": "Llama",
    "phi3.5:latest": "Phi",
    "codegemma:7b": "CodeGemma",
    "granite3.1-dense:2b": "Granite",
}


BENCH_LABELS = {"nvbench": "nvBench", "viseval": "VisEval"}


def latest_relational_run() -> Path:
    candidates = sorted((PAPER / "results").glob("nvbench_viseval_*/outputs.jsonl"))
    if not candidates:
        raise FileNotFoundError("No nvBench/VisEval output JSONL found.")
    return max(candidates, key=lambda p: sum(1 for _ in p.open(encoding="utf-8")))


def load_outputs(path: Path) -> pd.DataFrame:
    rows = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            row = json.loads(line)
            pred = row.get("pred") or {}
            rows.append(
                {
                    "benchmark": row.get("benchmark"),
                    "case_id": row.get("case_id"),
                    "model": row.get("model"),
                    "family": row.get("family"),
                    "db_id": row.get("db_id"),
                    "hardness": row.get("hardness") or "Unknown",
                    "gold_chart": row.get("gold_chart") or "unknown",
                    "gold_x": row.get("gold_x") or "",
                    "gold_y": row.get("gold_y") or "",
                    "query": row.get("query") or "",
                    "json_valid": bool(row.get("json_valid")),
                    "chart_match": bool(row.get("chart_match")),
                    "x_match": bool(row.get("x_match")),
                    "y_match": bool(row.get("y_match")),
                    "field_pair_match": bool(row.get("field_pair_match")),
                    "full_match": bool(row.get("full_match")),
                    "failure_tags": row.get("failure_tags") or "",
                    "pred_chart": pred.get("chart_type") if isinstance(pred, dict) else "",
                    "pred_x": pred.get("x_field") if isinstance(pred, dict) else "",
                    "pred_y": pred.get("y_field") if isinstance(pred, dict) else "",
                }
            )
    return pd.DataFrame(rows)


def pct(series: pd.Series) -> float:
    return round(100 * float(series.mean()), 2) if len(series) else 0.0


def main() -> None:
    tables = PAPER / "tables"
    figures = PAPER / "figures"
    notes = PAPER / "notes"
    tables.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)
    notes.mkdir(exist_ok=True)

    path = latest_relational_run()
    df = load_outputs(path)

    model_gap = (
        df.groupby(["benchmark", "model", "family"])
        .agg(
            n=("case_id", "count"),
            json_valid_pct=("json_valid", pct),
            chart_match_pct=("chart_match", pct),
            field_pair_match_pct=("field_pair_match", pct),
            full_match_pct=("full_match", pct),
        )
        .reset_index()
    )
    model_gap["chart_field_gap_pct"] = (model_gap["chart_match_pct"] - model_gap["field_pair_match_pct"]).round(2)
    model_gap.to_csv(tables / "relational_model_chart_field_gap.csv", index=False)

    hardness = (
        df.groupby(["benchmark", "hardness", "model"])
        .agg(
            n=("case_id", "count"),
            chart_match_pct=("chart_match", pct),
            field_pair_match_pct=("field_pair_match", pct),
            full_match_pct=("full_match", pct),
        )
        .reset_index()
    )
    hardness.to_csv(tables / "relational_hardness_by_model.csv", index=False)

    chart = (
        df.groupby(["benchmark", "gold_chart", "model"])
        .agg(
            n=("case_id", "count"),
            chart_match_pct=("chart_match", pct),
            field_pair_match_pct=("field_pair_match", pct),
            full_match_pct=("full_match", pct),
        )
        .reset_index()
        .sort_values(["benchmark", "gold_chart", "model"])
    )
    chart.to_csv(tables / "relational_chart_type_by_model.csv", index=False)

    case_fail = (
        df.assign(failed=~df["full_match"])
        .groupby(["benchmark", "case_id", "db_id", "hardness", "gold_chart", "gold_x", "gold_y", "query"])
        .agg(models=("model", "nunique"), failing_models=("failed", "sum"), chart_failures=("chart_match", lambda s: int((~s).sum())), field_failures=("field_pair_match", lambda s: int((~s).sum())))
        .reset_index()
    )
    case_fail = case_fail.sort_values(["failing_models", "field_failures", "chart_failures"], ascending=False).head(40)
    case_fail.to_csv(tables / "relational_recurring_failure_cases.csv", index=False)

    # Figure 1: chart-vs-field gap by benchmark/model, optimized for one column.
    plot_gap = model_gap.copy()
    plot_gap["label"] = plot_gap.apply(
        lambda r: f"{BENCH_LABELS.get(r['benchmark'], r['benchmark'])} / {MODEL_LABELS.get(r['model'], r['model'])}",
        axis=1,
    )
    plot_gap = plot_gap.sort_values(["benchmark", "chart_field_gap_pct"])
    y = range(len(plot_gap))
    fig, ax = plt.subplots(figsize=(7.0, 5.4))
    ax.barh([i + 0.18 for i in y], plot_gap["chart_match_pct"], height=0.34, label="Chart", color="#4C78A8")
    ax.barh([i - 0.18 for i in y], plot_gap["field_pair_match_pct"], height=0.34, label="Fields", color="#F58518")
    ax.set_yticks(list(y))
    ax.set_yticklabels(plot_gap["label"])
    ax.set_xlabel("Match rate (%)")
    ax.set_xlim(0, 105)
    ax.legend(frameon=False, loc="lower right")
    ax.set_title("Chart recognition vs. field grounding")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(figures / "relational_chart_vs_field_gap.png", dpi=300)
    plt.close(fig)

    # Figure 2: full-match heatmap by hardness.
    hp = hardness.pivot_table(index=["benchmark", "hardness"], columns="model", values="full_match_pct", aggfunc="mean").fillna(0)
    fig, ax = plt.subplots(figsize=(10.5, 4.2))
    im = ax.imshow(hp.values, aspect="auto", cmap="viridis", vmin=0, vmax=max(1, hp.values.max()))
    ax.set_xticks(range(len(hp.columns)))
    ax.set_xticklabels(hp.columns, rotation=35, ha="right", fontsize=8)
    ax.set_yticks(range(len(hp.index)))
    ax.set_yticklabels([f"{a} / {b}" for a, b in hp.index], fontsize=8)
    fig.colorbar(im, ax=ax, label="Full chart+field match (%)")
    for i in range(hp.shape[0]):
        for j in range(hp.shape[1]):
            val = hp.values[i, j]
            ax.text(j, i, f"{val:.0f}", ha="center", va="center", fontsize=7, color="white" if val < hp.values.max() * 0.55 else "black")
    fig.tight_layout()
    fig.savefig(figures / "relational_hardness_fullmatch_heatmap.png", dpi=220)
    plt.close(fig)

    note = [
        "# Relational Stratified Analysis",
        "",
        f"Source run: `{path.relative_to(PAPER)}`.",
        f"Rows analyzed: {len(df)}.",
        "",
        "Generated tables:",
        "- `tables/relational_model_chart_field_gap.csv`",
        "- `tables/relational_hardness_by_model.csv`",
        "- `tables/relational_chart_type_by_model.csv`",
        "- `tables/relational_recurring_failure_cases.csv`",
        "",
        "Generated figures:",
        "- `figures/relational_chart_vs_field_gap.png`",
        "- `figures/relational_hardness_fullmatch_heatmap.png`",
        "",
        "Key insight: the chart-vs-field gap is the central relational-benchmark finding. Models often infer the requested visual form, but fail to ground SQL-derived x/y fields, especially when the y field is an aggregate expression.",
    ]
    (notes / "relational_stratified_analysis.md").write_text("\n".join(note) + "\n", encoding="utf-8")
    print({"source": str(path.relative_to(PAPER)), "rows": len(df), "tables": 4, "figures": 2})


if __name__ == "__main__":
    main()
