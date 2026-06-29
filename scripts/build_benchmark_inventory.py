#!/usr/bin/env python3
"""Build initial cross-benchmark inventory for Paper 12."""

from __future__ import annotations

import csv
import json
import os
from pathlib import Path


PAPER = Path(__file__).resolve().parents[1]
ROOT = Path(os.environ.get("NL2VIS_WORKSPACE_ROOT", str(PAPER))).resolve()


BENCHMARKS = [
    ("faithbench_current", "data_benchmarks/benchmark"),
    ("nvbench", "data_benchmarks/datasets/nvBench"),
    ("viseval", "data_benchmarks/datasets/VisEval"),
    ("vinl2vis_archive", "archive/vinl2vis_old_versions_20260619/huggingface/vinl2vis-faithbench"),
    ("temporal_paper08", "manuscripts/08_temporal_statistical_intent_nl2vis"),
    ("temporal_sft_paper09", "manuscripts/09_finetuned_temporal_intent_planner_nl2vis"),
    ("quantumvisbench_paper10", "manuscripts/10_quantumvisbench_qse_nl2vis"),
]


def count_ext(folder: Path, suffix: str) -> int:
    return len(list(folder.rglob(f"*{suffix}"))) if folder.exists() else 0


def main() -> None:
    rows = []
    for name, rel in BENCHMARKS:
        folder = ROOT / rel
        rows.append(
            {
                "benchmark": name,
                "path": rel,
                "exists": folder.exists(),
                "jsonl_files": count_ext(folder, ".jsonl"),
                "json_files": count_ext(folder, ".json"),
                "csv_files": count_ext(folder, ".csv"),
                "tex_files": count_ext(folder, ".tex"),
                "notes": "Candidate NL2Vis benchmark or output source.",
            }
        )

    out = PAPER / "results/benchmark_inventory.csv"
    out.parent.mkdir(parents=True, exist_ok=True)
    with out.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    summary = {"benchmarks": len(rows), "output": str(out.relative_to(PAPER))}
    (PAPER / "results/benchmark_inventory_summary.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
