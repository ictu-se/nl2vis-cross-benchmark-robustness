# Data Inventory

## Core Benchmark Folders

- `../../data_benchmarks/benchmark`
- `../../data_benchmarks/datasets/nvBench`
- `../../data_benchmarks/datasets/VisEval`
- `../../archive/vinl2vis_old_versions_20260619/huggingface/vinl2vis-faithbench`
- `../08_temporal_statistical_intent_nl2vis`
- `../09_finetuned_temporal_intent_planner_nl2vis`
- `../10_quantumvisbench_qse_nl2vis`

## Useful Existing Outputs

- Paper 00 direct LLM baselines:
  - `../00_stage_aware_interactive_nl2vis_submission_latex/ollama_baselines`
- Paper 10 expanded outputs:
  - `../10_quantumvisbench_qse_nl2vis/results`
- Paper 09 temporal outputs:
  - `../09_finetuned_temporal_intent_planner_nl2vis/runs`

## First Script To Write

- `scripts/build_cross_benchmark_inventory.py`

## Generated Experiment Artifacts

- `results/nvbench_viseval_smoke/outputs.jsonl`
  - 200 new local Ollama outputs.
  - 20 nvBench cases and 20 VisEval cases.
  - Models: `qwen2.5:3b`, `llama3.2:3b`, `phi3.5:latest`, `deepseek-r1:1.5b`, `codegemma:7b`.
- `results/nvbench_viseval_scaled100_20260627/outputs.jsonl`
  - 1,000 new local Ollama outputs.
  - 100 nvBench cases and 100 VisEval cases.
  - Models: `qwen2.5:3b`, `llama3.2:3b`, `phi3.5:latest`, `codegemma:7b`, `granite3.1-dense:2b`.
- `results/nvbench_viseval_scaled100_20260627/summary_by_model.csv`
  - Alias-aware rescored JSON validity, chart match, field-pair match, full chart-plus-field match, runtime, and error counts.
- `results/nvbench_viseval_scaled200_20260627/outputs.jsonl`
  - 2,000 new local Ollama outputs.
  - 200 nvBench cases and 200 VisEval cases.
  - Models: `qwen2.5:3b`, `llama3.2:3b`, `phi3.5:latest`, `codegemma:7b`, `granite3.1-dense:2b`.
- `results/nvbench_viseval_scaled200_20260627/summary_by_model.csv`
  - Current preferred relational benchmark summary.
  - Alias-aware rescored JSON validity, chart match, field-pair match, full chart-plus-field match, runtime, and error counts.
- `results/nvbench_viseval_scaled500_20260628/outputs.jsonl`
  - 5,000 new local Ollama outputs.
  - 500 nvBench cases and 500 VisEval cases.
  - Models: `qwen2.5:3b`, `llama3.2:3b`, `phi3.5:latest`, `codegemma:7b`, `granite3.1-dense:2b`.
- `results/nvbench_viseval_scaled500_20260628/summary_by_model.csv`
  - Current preferred relational benchmark summary.
  - Alias-aware rescored JSON validity, chart match, field-pair match, full chart-plus-field match, runtime, and error counts.
- `results/nvbench_viseval_candidate_ablation100_20260628/outputs.jsonl`
  - 1,000 diagnostic candidate-field prompt outputs.
  - Same sample size and seed family as compact scaled100 for direct ablation comparison.
- `results/nvbench_viseval_candidate_ablation100_20260628/summary_by_model.csv`
  - Candidate-field prompt summary by benchmark and model.
- `results/nvbench_viseval_smoke/summary_by_model.csv`
  - JSON validity, chart match, field-pair match, full chart-plus-field match, and runtime.
- `results/unified_model_metrics.csv`
  - 26 normalized model-benchmark metric rows across FaithBench, Temporal-statistical NL2Vis, QuantumVisBench, nvBench, and VisEval.
- `results/unified_error_taxonomy.csv`
  - 86 normalized error rows across shared NL2Vis failure tags.
- `evidence_manifest.json`
  - Required-file and numeric-claim manifest for the current Paper 12 evidence package.
- `results/evidence_verification_report.json`
  - Latest automated evidence check; passed 55/55 checks.
- `tables/benchmark_coverage_and_score.csv`
- `tables/family_by_benchmark_score.csv`
- `tables/error_type_by_benchmark.csv`
- `tables/model_family_robustness_spread.csv`
- `tables/relational_model_chart_field_gap.csv`
- `tables/relational_hardness_by_model.csv`
- `tables/relational_chart_type_by_model.csv`
- `tables/relational_recurring_failure_cases.csv`
- `tables/relational_failure_morphology_by_cue.csv`
- `tables/relational_failure_morphology_by_model_cue.csv`
- `tables/relational_failure_morphology_cases.csv`
- `tables/relational_failure_morphology_case_summary.csv`
- `tables/schema_ablation_summary_by_model.csv`
- `tables/schema_ablation_delta_by_model.csv`
- `tables/schema_ablation_delta_by_benchmark.csv`
- `figures/benchmark_family_score_heatmap.png`
- `figures/error_type_by_benchmark_heatmap.png`
- `figures/relational_chart_vs_field_gap.png`
- `figures/relational_hardness_fullmatch_heatmap.png`
- `figures/schema_ablation_field_delta.png`
- `figures/relational_failure_morphology_by_cue.png`
