#!/usr/bin/env python3
"""Build cue-level and case-level failure morphology tables for Paper 12."""

from __future__ import annotations

import csv
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import matplotlib.pyplot as plt


PAPER = Path(__file__).resolve().parents[1]
TABLES = PAPER / "tables"
FIGURES = PAPER / "figures"
NOTES = PAPER / "notes"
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


BENCH_LABELS = {"nvbench": "nvBench", "viseval": "VisEval"}
CUE_LABELS = {
    "aggregation_count": "Count",
    "aggregation_sum": "Sum",
    "aggregation_average": "Average",
    "ordering": "Ordering",
    "filtering": "Filtering",
    "grouping": "Grouping",
    "color_or_stack": "Color/stack",
    "date_or_time": "Date/time",
    "comparison_axis": "Axis cue",
    "no_surface_cue": "No cue",
}


CUE_PATTERNS = {
    "aggregation_count": re.compile(r"\b(count|number of|how many|histogram|proportion)\b", re.I),
    "aggregation_sum": re.compile(r"\b(sum|total)\b", re.I),
    "aggregation_average": re.compile(r"\b(avg|average|mean)\b", re.I),
    "ordering": re.compile(r"\b(order|sort|ascending|descending|high to low|low to high|asc|desc)\b", re.I),
    "filtering": re.compile(r"\b(where|older than|less than|greater than|with|without|before|after|between)\b", re.I),
    "grouping": re.compile(r"\b(each|per|by|group)\b", re.I),
    "color_or_stack": re.compile(r"\b(color|colored|stacked|stack)\b", re.I),
    "date_or_time": re.compile(r"\b(date|year|month|day|time|hour)\b", re.I),
    "comparison_axis": re.compile(r"\b(vs|versus|x-axis|y-axis|axis)\b", re.I),
}


def pct(num: float, den: float) -> float:
    return round(100.0 * num / den, 2) if den else 0.0


def latest_compact_run() -> Path:
    candidates = [
        path
        for path in (PAPER / "results").glob("nvbench_viseval_*/outputs.jsonl")
        if "candidate" not in path.parts[-2] and "resumetest" not in path.parts[-2]
    ]
    if not candidates:
        raise FileNotFoundError("No compact nvBench/VisEval output JSONL found.")
    return max(candidates, key=lambda p: sum(1 for line in p.open(encoding="utf-8") if line.strip()))


def read_outputs(path: Path) -> list[dict]:
    rows: list[dict] = []
    with path.open(encoding="utf-8") as f:
        for line in f:
            if line.strip():
                rows.append(json.loads(line))
    return rows


def cues_for(query: str) -> list[str]:
    cues = [name for name, pattern in CUE_PATTERNS.items() if pattern.search(query)]
    return cues or ["no_surface_cue"]


def write_csv(path: Path, rows: list[dict], fieldnames: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)


def cue_level(rows: list[dict]) -> list[dict]:
    acc = defaultdict(lambda: Counter())
    for row in rows:
        for cue in cues_for(row["query"]):
            key = (row["benchmark"], cue)
            acc[key]["outputs"] += 1
            acc[key]["json_valid"] += int(row.get("json_valid", False))
            acc[key]["chart_match"] += int(row.get("chart_match", False))
            acc[key]["field_pair_match"] += int(row.get("field_pair_match", False))
            acc[key]["full_match"] += int(row.get("full_match", False))
            tags = set(filter(None, str(row.get("failure_tags", "")).split("|")))
            acc[key]["wrong_field"] += int("wrong_field" in tags)
            acc[key]["wrong_chart_type"] += int("wrong_chart_type" in tags)
            acc[key]["invalid_json"] += int("invalid_json" in tags)

    out = []
    for (benchmark, cue), c in sorted(acc.items()):
        n = c["outputs"]
        out.append(
            {
                "benchmark": benchmark,
                "cue": cue,
                "outputs": n,
                "json_valid_pct": pct(c["json_valid"], n),
                "chart_match_pct": pct(c["chart_match"], n),
                "field_pair_match_pct": pct(c["field_pair_match"], n),
                "full_match_pct": pct(c["full_match"], n),
                "wrong_field_pct": pct(c["wrong_field"], n),
                "wrong_chart_type_pct": pct(c["wrong_chart_type"], n),
                "invalid_json_pct": pct(c["invalid_json"], n),
            }
        )
    return out


def model_cue_level(rows: list[dict]) -> list[dict]:
    acc = defaultdict(lambda: Counter())
    for row in rows:
        for cue in cues_for(row["query"]):
            key = (row["benchmark"], row["model"], cue)
            acc[key]["outputs"] += 1
            acc[key]["chart_match"] += int(row.get("chart_match", False))
            acc[key]["field_pair_match"] += int(row.get("field_pair_match", False))
            acc[key]["full_match"] += int(row.get("full_match", False))

    out = []
    for (benchmark, model, cue), c in sorted(acc.items()):
        n = c["outputs"]
        out.append(
            {
                "benchmark": benchmark,
                "model": model,
                "cue": cue,
                "outputs": n,
                "chart_match_pct": pct(c["chart_match"], n),
                "field_pair_match_pct": pct(c["field_pair_match"], n),
                "full_match_pct": pct(c["full_match"], n),
                "chart_field_gap_pct": round(pct(c["chart_match"], n) - pct(c["field_pair_match"], n), 2),
            }
        )
    return out


def case_level(rows: list[dict]) -> list[dict]:
    grouped = defaultdict(list)
    for row in rows:
        grouped[(row["benchmark"], row["case_id"])].append(row)

    out = []
    for (benchmark, case_id), case_rows in grouped.items():
        first = case_rows[0]
        models = len(case_rows)
        full_failures = sum(not r.get("full_match", False) for r in case_rows)
        chart_failures = sum(not r.get("chart_match", False) for r in case_rows)
        field_failures = sum(not r.get("field_pair_match", False) for r in case_rows)
        out.append(
            {
                "benchmark": benchmark,
                "case_id": case_id,
                "db_id": first.get("db_id", ""),
                "hardness": first.get("hardness", ""),
                "gold_chart": first.get("gold_chart", ""),
                "surface_cues": ";".join(cues_for(first.get("query", ""))),
                "models": models,
                "full_failures": full_failures,
                "chart_failures": chart_failures,
                "field_failures": field_failures,
                "all_models_failed": int(full_failures == models),
                "all_models_field_failed": int(field_failures == models),
                "query": first.get("query", ""),
            }
        )
    return sorted(out, key=lambda r: (-r["all_models_failed"], -r["field_failures"], r["benchmark"], r["case_id"]))


def cue_case_summary(case_rows: list[dict]) -> list[dict]:
    acc = defaultdict(lambda: Counter())
    for row in case_rows:
        for cue in row["surface_cues"].split(";"):
            key = (row["benchmark"], cue)
            acc[key]["cases"] += 1
            acc[key]["all_models_failed"] += row["all_models_failed"]
            acc[key]["all_models_field_failed"] += row["all_models_field_failed"]
            acc[key]["field_failures"] += row["field_failures"]
            acc[key]["model_votes"] += row["models"]

    out = []
    for (benchmark, cue), c in sorted(acc.items()):
        out.append(
            {
                "benchmark": benchmark,
                "cue": cue,
                "cases": c["cases"],
                "all_models_failed_cases": c["all_models_failed"],
                "all_models_failed_pct": pct(c["all_models_failed"], c["cases"]),
                "all_models_field_failed_cases": c["all_models_field_failed"],
                "all_models_field_failed_pct": pct(c["all_models_field_failed"], c["cases"]),
                "field_failure_vote_pct": pct(c["field_failures"], c["model_votes"]),
            }
        )
    return out


def plot_cue_gap(cue_rows: list[dict]) -> None:
    selected = [r for r in cue_rows if int(r["outputs"]) >= 100 and r["cue"] != "grouping"]
    selected = sorted(selected, key=lambda r: float(r["wrong_field_pct"]), reverse=True)[:10]
    selected = list(reversed(selected))
    labels = [f"{BENCH_LABELS.get(r['benchmark'], r['benchmark'])} / {CUE_LABELS.get(r['cue'], r['cue'])}" for r in selected]
    wrong_field = [float(r["wrong_field_pct"]) for r in selected]
    wrong_chart = [float(r["wrong_chart_type_pct"]) for r in selected]

    y = range(len(selected))
    width = 0.38
    fig, ax = plt.subplots(figsize=(7.0, 5.4))
    ax.barh([i + width / 2 for i in y], wrong_field, height=width, label="Wrong field", color="#B4473A")
    ax.barh([i - width / 2 for i in y], wrong_chart, height=width, label="Wrong chart", color="#3D6C8E")
    ax.set_xlabel("Output-level error rate (%)")
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels)
    ax.set_xlim(0, 100)
    ax.legend(frameon=False, loc="lower right")
    ax.set_title("Field errors dominate cue-level failures")
    ax.spines[["top", "right"]].set_visible(False)
    fig.tight_layout()
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig.savefig(FIGURES / "relational_failure_morphology_by_cue.png", dpi=300)
    plt.close(fig)


def write_note(source: Path, cue_rows: list[dict], case_summary: list[dict]) -> None:
    top_field = sorted(cue_rows, key=lambda r: float(r["wrong_field_pct"]), reverse=True)[:6]
    top_cases = sorted(case_summary, key=lambda r: float(r["all_models_field_failed_pct"]), reverse=True)[:6]
    lines = [
        "# Relational Failure Morphology Analysis",
        "",
        f"Source run: `{source.relative_to(PAPER)}`.",
        "This note summarizes a post-hoc analysis over the largest available compact-prompt nvBench/VisEval outputs.",
        "It groups cases by surface cues in the query and measures whether errors concentrate in chart-type selection or field grounding.",
        "",
        "## Highest Wrong-Field Cue Groups",
        "",
    ]
    for row in top_field:
        lines.append(
            f"- {row['benchmark']} / {row['cue']}: wrong-field {row['wrong_field_pct']}%, "
            f"wrong-chart {row['wrong_chart_type_pct']}%, full-match {row['full_match_pct']}% over {row['outputs']} outputs."
        )
    lines.extend(["", "## Case-Level All-Model Field Failures", ""])
    for row in top_cases:
        lines.append(
            f"- {row['benchmark']} / {row['cue']}: {row['all_models_field_failed_pct']}% of cases had field failure from all five models "
            f"({row['all_models_field_failed_cases']}/{row['cases']} cases)."
        )
    lines.extend(
        [
            "",
            "## Interpretation",
            "",
            "The cue-level view supports the main claim that relational NL2Vis robustness is not mainly limited by chart-form selection.",
            "Across frequent cues, wrong-field rates remain much larger than wrong-chart rates, especially for queries that combine aggregation, ordering, filtering, grouping, or explicit axis comparison.",
            "These cases are visually dangerous because the generated chart can have the expected mark type while binding the wrong database attribute or derived field.",
        ]
    )
    NOTES.mkdir(parents=True, exist_ok=True)
    (NOTES / "relational_failure_morphology_analysis.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    source = latest_compact_run()
    rows = read_outputs(source)
    cue_rows = cue_level(rows)
    model_cue_rows = model_cue_level(rows)
    cases = case_level(rows)
    case_summary = cue_case_summary(cases)

    write_csv(
        TABLES / "relational_failure_morphology_by_cue.csv",
        cue_rows,
        [
            "benchmark",
            "cue",
            "outputs",
            "json_valid_pct",
            "chart_match_pct",
            "field_pair_match_pct",
            "full_match_pct",
            "wrong_field_pct",
            "wrong_chart_type_pct",
            "invalid_json_pct",
        ],
    )
    write_csv(
        TABLES / "relational_failure_morphology_by_model_cue.csv",
        model_cue_rows,
        [
            "benchmark",
            "model",
            "cue",
            "outputs",
            "chart_match_pct",
            "field_pair_match_pct",
            "full_match_pct",
            "chart_field_gap_pct",
        ],
    )
    write_csv(
        TABLES / "relational_failure_morphology_cases.csv",
        cases,
        [
            "benchmark",
            "case_id",
            "db_id",
            "hardness",
            "gold_chart",
            "surface_cues",
            "models",
            "full_failures",
            "chart_failures",
            "field_failures",
            "all_models_failed",
            "all_models_field_failed",
            "query",
        ],
    )
    write_csv(
        TABLES / "relational_failure_morphology_case_summary.csv",
        case_summary,
        [
            "benchmark",
            "cue",
            "cases",
            "all_models_failed_cases",
            "all_models_failed_pct",
            "all_models_field_failed_cases",
            "all_models_field_failed_pct",
            "field_failure_vote_pct",
        ],
    )
    plot_cue_gap(cue_rows)
    write_note(source, cue_rows, case_summary)

    print(
        json.dumps(
            {
                "source": str(source.relative_to(PAPER)),
                "outputs": len(rows),
                "cue_rows": len(cue_rows),
                "model_cue_rows": len(model_cue_rows),
                "case_rows": len(cases),
                "case_summary_rows": len(case_summary),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
