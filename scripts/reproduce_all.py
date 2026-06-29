#!/usr/bin/env python3
"""Run the public Paper 12 reproducibility pipeline.

By default this script rebuilds derived tables and figures from saved outputs.
Use --run-inference to rerun local Ollama inference before rebuilding results.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
CONFIG = ROOT / "config" / "experiment_config.json"


def run(cmd: list[str]) -> None:
    print("+ " + " ".join(cmd), flush=True)
    subprocess.run(cmd, cwd=ROOT, check=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--run-inference",
        action="store_true",
        help="rerun local Ollama inference before rebuilding derived artifacts",
    )
    parser.add_argument(
        "--skip-inference",
        action="store_true",
        help="rebuild from saved outputs only; this is the default",
    )
    args = parser.parse_args()

    config = json.loads(CONFIG.read_text(encoding="utf-8"))
    py = sys.executable

    if args.run_inference:
        run([py, "scripts/build_benchmark_inventory.py"])
        compact = config["runs"]["compact_scaled500"]
        run(
            [
                py,
                compact["script"],
                "--sample-size",
                str(compact["sample_size"]),
                "--run-id",
                compact["run_id"],
                "--resume",
            ]
        )
        run([py, "scripts/rescore_nvbench_viseval_outputs.py", "--run-id", compact["run_id"]])

        candidate = config["runs"]["candidate_ablation100"]
        run(
            [
                py,
                candidate["script"],
                "--sample-size",
                str(candidate["sample_size"]),
                "--run-id",
                candidate["run_id"],
                "--resume",
            ]
        )

        run([py, "scripts/build_cross_benchmark_results.py"])

    run([py, "scripts/build_tables_figures.py"])
    run([py, "scripts/build_stratified_relational_analysis.py"])
    run([py, "scripts/build_failure_morphology_analysis.py"])
    run([py, "scripts/build_schema_ablation_analysis.py"])
    run([py, "scripts/verify_public_package.py"])


if __name__ == "__main__":
    main()
