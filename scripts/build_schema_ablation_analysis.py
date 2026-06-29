#!/usr/bin/env python3
"""Compare compact and candidate-field prompts for relational NL2Vis."""

from __future__ import annotations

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


def main() -> None:
    tables = PAPER / "tables"
    figures = PAPER / "figures"
    notes = PAPER / "notes"
    tables.mkdir(exist_ok=True)
    figures.mkdir(exist_ok=True)
    notes.mkdir(exist_ok=True)

    compact = pd.read_csv(PAPER / "results/nvbench_viseval_scaled100_20260627/summary_by_model.csv")
    compact["prompt_variant"] = "compact"
    candidate = pd.read_csv(PAPER / "results/nvbench_viseval_candidate_ablation100_20260628/summary_by_model.csv")
    candidate["prompt_variant"] = "candidate_fields"
    combined = pd.concat([compact, candidate], ignore_index=True)
    combined.to_csv(tables / "schema_ablation_summary_by_model.csv", index=False)

    key_cols = ["benchmark", "model"]
    wide = compact.merge(candidate, on=key_cols, suffixes=("_compact", "_candidate"))
    rows = []
    for _, r in wide.iterrows():
        rows.append(
            {
                "benchmark": r["benchmark"],
                "model": r["model"],
                "family": r["family_compact"],
                "n_compact": r["n_compact"],
                "n_candidate": r["n_candidate"],
                "compact_field_pair_match_pct": r["field_pair_match_pct_compact"],
                "candidate_field_pair_match_pct": r["field_pair_match_pct_candidate"],
                "field_pair_delta_pct": round(r["field_pair_match_pct_candidate"] - r["field_pair_match_pct_compact"], 2),
                "compact_full_match_pct": r["full_match_pct_compact"],
                "candidate_full_match_pct": r["full_match_pct_candidate"],
                "full_match_delta_pct": round(r["full_match_pct_candidate"] - r["full_match_pct_compact"], 2),
                "compact_chart_match_pct": r["chart_match_pct_compact"],
                "candidate_chart_match_pct": r["chart_match_pct_candidate"],
                "chart_match_delta_pct": round(r["chart_match_pct_candidate"] - r["chart_match_pct_compact"], 2),
            }
        )
    delta = pd.DataFrame(rows)
    delta.to_csv(tables / "schema_ablation_delta_by_model.csv", index=False)

    bench = (
        delta.groupby("benchmark")
        .agg(
            models=("model", "nunique"),
            mean_field_pair_delta_pct=("field_pair_delta_pct", "mean"),
            mean_full_match_delta_pct=("full_match_delta_pct", "mean"),
            mean_chart_match_delta_pct=("chart_match_delta_pct", "mean"),
        )
        .reset_index()
    )
    for col in ["mean_field_pair_delta_pct", "mean_full_match_delta_pct", "mean_chart_match_delta_pct"]:
        bench[col] = bench[col].round(2)
    bench.to_csv(tables / "schema_ablation_delta_by_benchmark.csv", index=False)

    plot_delta = delta.copy()
    plot_delta["label"] = plot_delta.apply(
        lambda r: f"{BENCH_LABELS.get(r['benchmark'], r['benchmark'])} / {MODEL_LABELS.get(r['model'], r['model'])}",
        axis=1,
    )
    plot_delta = plot_delta.sort_values("field_pair_delta_pct")
    fig, ax = plt.subplots(figsize=(7.0, 5.2))
    y = range(len(plot_delta))
    ax.barh(y, plot_delta["field_pair_delta_pct"], color="#54A24B")
    ax.axvline(0, color="#333333", linewidth=0.8)
    ax.set_yticks(list(y))
    ax.set_yticklabels(plot_delta["label"])
    ax.set_xlabel("Field-pair gain (percentage points)")
    ax.set_title("Candidate fields improve grounding")
    for i, val in enumerate(plot_delta["field_pair_delta_pct"]):
        ax.text(float(val) + 1.0, i, f"{val:.0f}", va="center", fontsize=12)
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    fig.savefig(figures / "schema_ablation_field_delta.png", dpi=300)
    plt.close(fig)

    note = [
        "# Schema Candidate Ablation",
        "",
        "This diagnostic compares the compact relational prompt against a candidate-field prompt on the same 100-case-per-benchmark sample used by `nvbench_viseval_scaled100_20260627`.",
        "",
        "Generated tables:",
        "- `tables/schema_ablation_summary_by_model.csv`",
        "- `tables/schema_ablation_delta_by_model.csv`",
        "- `tables/schema_ablation_delta_by_benchmark.csv`",
        "",
        "Generated figure:",
        "- `figures/schema_ablation_field_delta.png`",
        "",
        "Interpretation rule: treat candidate-field prompting as a diagnostic intervention, not as the main benchmark score. It tests whether missing schema context explains part of the field-grounding gap.",
    ]
    (notes / "schema_ablation_analysis.md").write_text("\n".join(note) + "\n", encoding="utf-8")
    print({"combined_rows": len(combined), "delta_rows": len(delta), "benchmarks": len(bench)})


if __name__ == "__main__":
    main()
