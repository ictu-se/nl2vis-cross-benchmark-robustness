# Cross-Benchmark NL2Vis Robustness

This repository contains the reproducibility artifact for the paper's empirical results. It includes code, experiment configuration, generated tables, figures, and saved model outputs. It intentionally does not include the manuscript source or PDF.

## What Is Included

- `scripts/`: experiment runners, result builders, figure/table builders, and validators.
- `config/experiment_config.json`: model list, seed, prompt settings, run IDs, and expected output counts.
- `results/`: saved compact-prompt and candidate-field outputs, summaries, unified metrics, and verification reports.
- `tables/`: CSV tables used for analysis.
- `figures/`: regenerated publication figures.
- `notes/`: interpretation notes and run status.

## What Is Not Included

- Manuscript LaTeX files and PDFs.
- IEEE template files.
- Private workspace-only drafts.
- Benchmark source datasets that are maintained outside this artifact.

## Requirements

- Python 3.10 or newer.
- A local Ollama server at `http://127.0.0.1:11434` for rerunning model inference.
- Python packages listed in `requirements.txt`.
- Local benchmark JSON files:
  - `data_benchmarks/datasets/nvBench/NVBench.json`
  - `data_benchmarks/datasets/VisEval/dataset/visEval_dataset/visEval.json`

The saved outputs in `results/` allow verification and figure/table regeneration without rerunning Ollama inference.

## Models

The compact and candidate-field runs use:

- `qwen2.5:3b`
- `llama3.2:3b`
- `phi3.5:latest`
- `codegemma:7b`
- `granite3.1-dense:2b`

DeepSeek was tested during smoke runs but not scaled because the strict JSON interface produced degenerate non-JSON output.

## Quick Verification

From the repository root:

```powershell
python scripts/verify_public_package.py
```

This checks the saved result counts and key numerical claims:

- 5,000 compact relational outputs.
- 1,000 candidate-field ablation outputs.
- 26 unified model-metric rows.
- 86 unified error-taxonomy rows.
- nvBench and VisEval wrong-field rates.
- schema-ablation field-pair deltas.

## Regenerate Tables and Figures From Saved Outputs

```powershell
python scripts/build_tables_figures.py
python scripts/build_stratified_relational_analysis.py
python scripts/build_failure_morphology_analysis.py
python scripts/build_schema_ablation_analysis.py
```

The saved `results/unified_model_metrics.csv` and `results/unified_error_taxonomy.csv` are used for the cross-benchmark tables and figures. A full rebuild of those two unified files requires the broader source workspace; set `NL2VIS_WORKSPACE_ROOT` to that workspace before running `scripts/build_cross_benchmark_results.py`.

## Rerun Relational Inference

First pull the Ollama models:

```powershell
ollama pull qwen2.5:3b
ollama pull llama3.2:3b
ollama pull phi3.5:latest
ollama pull codegemma:7b
ollama pull granite3.1-dense:2b
```

Then run:

```powershell
python scripts/run_nvbench_viseval_smoke.py --sample-size 500 --run-id nvbench_viseval_scaled500_20260628 --resume
python scripts/rescore_nvbench_viseval_outputs.py --run-id nvbench_viseval_scaled500_20260628
python scripts/run_schema_candidate_ablation.py --sample-size 100 --run-id nvbench_viseval_candidate_ablation100_20260628 --resume
python scripts/build_schema_ablation_analysis.py
python scripts/verify_public_package.py
```

The relational runners use seed `12012`, `temperature=0`, `num_predict=220`, and a 90-second timeout.

## Reproduce the Full Evidence Pipeline

```powershell
python scripts/reproduce_all.py --skip-inference
```

Use `--run-inference` only when Ollama and the benchmark datasets are available locally:

```powershell
set NL2VIS_WORKSPACE_ROOT=G:\path\to\NL2Vis_GenAI_Research_2025_2026
python scripts/reproduce_all.py --run-inference
```

## Artifact Policy

This artifact is intended for GitHub release and review replication. Do not add manuscript files, PDF drafts, IEEE templates, or private notes to this repository.
