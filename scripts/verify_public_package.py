#!/usr/bin/env python3
"""Verify the public reproducibility package without manuscript artifacts."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]


EXPECTED = {
    "results/nvbench_viseval_scaled500_20260628/outputs.jsonl": 5000,
    "results/nvbench_viseval_candidate_ablation100_20260628/outputs.jsonl": 1000,
    "results/unified_model_metrics.csv": 26,
    "results/unified_error_taxonomy.csv": 86,
}


REQUIRED_FILES = [
    "README.md",
    "requirements.txt",
    "config/experiment_config.json",
    "tables/benchmark_coverage_and_score.csv",
    "tables/error_type_by_benchmark.csv",
    "tables/relational_model_chart_field_gap.csv",
    "tables/schema_ablation_delta_by_benchmark.csv",
    "figures/error_type_by_benchmark_heatmap.png",
    "figures/relational_chart_vs_field_gap.png",
    "figures/schema_ablation_field_delta.png",
    "figures/relational_failure_morphology_by_cue.png",
]


FORBIDDEN_DIRS = {
    "manuscript_latex",
    "manuscript_tvcg",
    "template_tvcg",
}


def count_jsonl(path: Path) -> int:
    with path.open(encoding="utf-8") as f:
        return sum(1 for line in f if line.strip())


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def approx(a: float, b: float, eps: float = 0.01) -> bool:
    return abs(a - b) <= eps


def add(report: list[dict[str, Any]], check: str, ok: bool, **extra: Any) -> None:
    report.append({"check": check, "ok": ok, **extra})


def main() -> None:
    report: list[dict[str, Any]] = []

    for rel in REQUIRED_FILES:
        path = ROOT / rel
        add(report, "required_file", path.exists() and path.stat().st_size > 0, path=rel)

    for rel, expected_rows in EXPECTED.items():
        path = ROOT / rel
        if not path.exists():
            add(report, "expected_rows", False, path=rel, expected=expected_rows, actual=None)
            continue
        actual = count_jsonl(path) if path.suffix == ".jsonl" else len(read_csv(path))
        add(report, "expected_rows", actual == expected_rows, path=rel, expected=expected_rows, actual=actual)

    forbidden_found = []
    for path in ROOT.rglob("*"):
        if any(part in FORBIDDEN_DIRS for part in path.relative_to(ROOT).parts):
            forbidden_found.append(str(path.relative_to(ROOT)))
    add(report, "no_manuscript_artifacts", not forbidden_found, found=forbidden_found[:20], count=len(forbidden_found))

    err_rows = read_csv(ROOT / "tables/error_type_by_benchmark.csv")
    lookup = {(r["benchmark"], r["error_type"]): float(r["mean_pct"]) for r in err_rows}
    add(report, "claim_nvbench_wrong_field", approx(lookup.get(("nvbench", "wrong_field"), -1), 69.72), actual=lookup.get(("nvbench", "wrong_field")))
    add(report, "claim_viseval_wrong_field", approx(lookup.get(("viseval", "wrong_field"), -1), 74.36), actual=lookup.get(("viseval", "wrong_field")))

    ab_rows = read_csv(ROOT / "tables/schema_ablation_delta_by_benchmark.csv")
    ab = {r["benchmark"]: float(r["mean_field_pair_delta_pct"]) for r in ab_rows}
    add(report, "claim_nvbench_schema_delta", approx(ab.get("nvbench", -1), 35.8), actual=ab.get("nvbench"))
    add(report, "claim_viseval_schema_delta", approx(ab.get("viseval", -1), 26.8), actual=ab.get("viseval"))

    ok = all(item["ok"] for item in report)
    out = {
        "ok": ok,
        "checks": len(report),
        "failed": [item for item in report if not item["ok"]],
        "report": report,
    }
    out_path = ROOT / "results" / "public_verification_report.json"
    out_path.parent.mkdir(exist_ok=True)
    out_path.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(json.dumps({"ok": ok, "checks": len(report), "failed": len(out["failed"]), "output": str(out_path.relative_to(ROOT))}, indent=2))
    raise SystemExit(0 if ok else 1)


if __name__ == "__main__":
    main()
