# Paper 12 Status

Updated: 2026-06-28

## Current State

Paper 12 now has a scaled cross-benchmark experiment layer for NL2Vis robustness. The experiment combines existing evaluated artifacts from FaithBench, Paper 08 temporal-statistical NL2Vis, and Paper 10 QuantumVisBench with new local Ollama runs on nvBench and VisEval.

## New Experiment Scripts

- `scripts/run_nvbench_viseval_smoke.py`
  - Runs local Ollama models on sampled nvBench and VisEval cases.
  - Prompts models to return compact chart-intent JSON.
  - Evaluates JSON validity, chart-type match, x/y field grounding, and full chart-plus-field match.
- `scripts/build_cross_benchmark_results.py`
  - Normalizes FaithBench, temporal-statistical, QuantumVisBench, nvBench, and VisEval outputs into shared result tables.
  - Produces a shared error taxonomy across invalid JSON/schema, false plot, over-refusal, wrong chart type, wrong field, wrong metric, wrong grouping, wrong filter, wrong temporal filter, wrong statistic, and wrong chart/aggregation.
- `scripts/build_tables_figures.py`
  - Generates manuscript-ready tables and heatmaps from the unified results.
- `scripts/run_schema_candidate_ablation.py`
  - Runs a diagnostic candidate-field prompt ablation on nvBench and VisEval.
  - Uses the same 100-case-per-benchmark sample size as the compact scaled100 run for direct comparison.
- `scripts/build_schema_ablation_analysis.py`
  - Builds ablation delta tables and a field-grounding delta figure.
- `scripts/build_failure_morphology_analysis.py`
  - Groups the largest compact relational run by query surface cues such as aggregation, ordering, filtering, date/time, grouping, color/stacking, and axis comparison.
  - Produces cue-level and case-level tables that separate wrong-field behavior from wrong-chart-type behavior.

## New Local Ollama Runs

Output folder:

- `results/nvbench_viseval_smoke/`
- `results/nvbench_viseval_scaled100_20260627/`
- `results/nvbench_viseval_scaled200_20260627/`
- `results/nvbench_viseval_scaled500_20260628/`

Configuration:

- Initial smoke: 20 sampled cases from nvBench and 20 sampled cases from VisEval.
- Scaled run: 100 sampled cases from nvBench and 100 sampled cases from VisEval.
- Larger scaled run: 200 sampled cases from nvBench and 200 sampled cases from VisEval.
- Current largest scaled run: 500 sampled cases from nvBench and 500 sampled cases from VisEval.
- Current largest scaled run model families/roles:
  - `qwen2.5:3b`
  - `llama3.2:3b`
  - `phi3.5:latest`
  - `codegemma:7b`
  - `granite3.1-dense:2b`
- Total new model outputs in the 500-case scaled run: 5,000.
- Candidate-field ablation outputs: 1,000.
- Total new model outputs across smoke, scaled100, scaled200, scaled500, and candidate ablation runs: 9,200.

Main smoke finding:

- Chart-type selection is much easier than field grounding on nvBench and VisEval.
- After alias-aware rescoring of the 500-case run, mean wrong-chart-type rates are only 8.24% on nvBench and 4.2% on VisEval, while wrong-field rates remain 69.72% and 74.36%, respectively.
- `codegemma:7b` is strongest on nvBench with 42.4% full chart-plus-field match.
- `codegemma:7b` is also strongest on VisEval with 33.6% full chart-plus-field match, followed by `llama3.2:3b` at 25.0%.
- `deepseek-r1:1.5b` degenerated for the strict JSON prompt in the initial smoke layer and was not scaled because 0% JSON-valid output showed clear formatting saturation rather than useful visualization variation.
- Stratified analysis confirms a large chart-field gap: chart-match rates range from 80.8% to 93.4% on nvBench and 83.6% to 97.0% on VisEval, but field-pair match ranges only from 15.0% to 45.6% on nvBench and 12.8% to 35.0% on VisEval.
- Candidate-field ablation explains part of the field-grounding gap: mean field-pair match improves by +35.8 percentage points on nvBench and +26.8 percentage points on VisEval, while chart-match changes slightly downward (-1.2 and -2.4 points). This suggests that missing or weak schema context is a major driver of relational NL2Vis field errors.
- Failure morphology analysis shows that field errors concentrate in semantically loaded query cues. For example, VisEval average queries reach 93.8% chart match but only 9.3% field-pair match, while VisEval date/time cues reach 94.51% chart match but only 19.34% field-pair match.

## Unified Cross-Benchmark Outputs

- `results/unified_model_metrics.csv`
  - 26 model-benchmark metric rows.
  - Covers FaithBench schema-diversity, Temporal-statistical NL2Vis, QuantumVisBench, nvBench, and VisEval.
- `results/unified_error_taxonomy.csv`
  - 86 benchmark/model/error rows.
- `results/cross_benchmark_summary.json`
  - 5 represented benchmark families.
  - 7 represented model families: DeepSeek, Gemma, Granite, Llama, Mistral, Phi, and Qwen.
  - nvBench and VisEval each now contribute 2,500 model-case rows to the unified metric layer.

## Manuscript-Ready Tables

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

## Figures

- `figures/benchmark_family_score_heatmap.png`
- `figures/error_type_by_benchmark_heatmap.png`
- `figures/relational_chart_vs_field_gap.png`
- `figures/relational_hardness_fullmatch_heatmap.png`
- `figures/schema_ablation_field_delta.png`
- `figures/relational_failure_morphology_by_cue.png`

## Manuscript Evidence Draft

- `manuscript_latex/generated_tables.tex`
  - Auto-generated LaTeX fragments for six result tables.
- `manuscript_latex/results_sections.tex`
  - Method, Results, and Discussion text blocks tied to the current evidence.
- `manuscript_latex/main.tex`
  - Initial evidence draft, not the final submission manuscript.
- `manuscript_latex/main.pdf`
  - Builds successfully.
  - Page count: 9 pages.
  - Latest verified build: 2026-06-28 after adding scaled500 evidence.
  - Log check found no fatal errors, undefined references, or undefined citations.

## Evidence Verification

- `evidence_manifest.json`
  - Declares the required experiment runs, unified result files, tables, figures, notes, manuscript artifacts, and numeric claim checks for the current evidence package.
- `scripts/verify_evidence_package.py`
  - Verifies JSONL output counts, summary/table row counts, non-empty tables/figures/notes, PDF page count, LaTeX log health, and key reported numeric claims.
- `results/evidence_verification_report.json`
  - Latest check: passed 55/55 checks on 2026-06-28.
  - Verified key counts: 5,000 scaled relational outputs, 1,000 candidate-field ablation outputs, 26 unified model-metric rows, and 86 unified error-taxonomy rows.

## Interpretation Notes

- `notes/experiment_interpretation.md`
- `notes/relational_stratified_analysis.md`
- `notes/relational_failure_morphology_analysis.md`
- `notes/schema_ablation_analysis.md`

Important interpretation constraint:

- Primary scores are normalized to 0-100 but are source-specific. FaithBench uses faithfulness score, Paper 08 uses full intent accuracy, QuantumVisBench uses full-match accuracy, and nvBench/VisEval scaled runs use chart-plus-field full match. The manuscript should compare robustness patterns and recurring error types, not claim that these absolute scores are directly equivalent across benchmarks.

## Reproducibility Commands

From `manuscripts/12_cross_benchmark_nl2vis_robustness`:

```powershell
python scripts\build_benchmark_inventory.py
python scripts\run_nvbench_viseval_smoke.py --sample-size 20
python scripts\run_nvbench_viseval_smoke.py --sample-size 100 --run-id nvbench_viseval_scaled100_20260627 --resume
python scripts\rescore_nvbench_viseval_outputs.py --run-id nvbench_viseval_scaled100_20260627
python scripts\run_nvbench_viseval_smoke.py --sample-size 200 --run-id nvbench_viseval_scaled200_20260627 --resume
python scripts\rescore_nvbench_viseval_outputs.py --run-id nvbench_viseval_scaled200_20260627
python scripts\run_nvbench_viseval_smoke.py --sample-size 500 --run-id nvbench_viseval_scaled500_20260628 --resume
python scripts\rescore_nvbench_viseval_outputs.py --run-id nvbench_viseval_scaled500_20260628
python scripts\build_cross_benchmark_results.py
python scripts\build_tables_figures.py
python scripts\build_stratified_relational_analysis.py
python scripts\build_failure_morphology_analysis.py
python scripts\run_schema_candidate_ablation.py --sample-size 100 --run-id nvbench_viseval_candidate_ablation100_20260628 --resume
python scripts\build_schema_ablation_analysis.py
python scripts\build_latex_tables.py
cd manuscript_latex
pdflatex -interaction=nonstopmode main.tex
pdflatex -interaction=nonstopmode main.tex
cd ..
python scripts\verify_evidence_package.py
```

## Remaining Risks

- The nvBench/VisEval run is now a 500-case-per-benchmark scaled run with stratified post-hoc analysis by hardness, chart type, and query-cue morphology. A final journal manuscript can still consider full-benchmark runs if more compute time is available, but the current evidence is no longer a small smoke sample.
- The strict JSON prompt exposes formatting robustness, but it penalizes reasoning models that emit non-JSON text. This is a real pipeline risk, but the manuscript should distinguish prompt-format compliance from visualization competence.
- The candidate-field ablation is diagnostic and should not replace the compact-prompt benchmark score. It uses SQL/gold-derived candidate fields, so it estimates how much field grounding improves under stronger schema support rather than pure end-to-end NL2Vis ability.
- Temporal-statistical and QuantumVisBench metrics are inherited from their paper-specific evaluators. The unified taxonomy is useful for cross-paper analysis, but source-specific metric definitions must remain visible in the Method and Results.
- `manuscript_latex/main.pdf` is an evidence draft only. It is not yet a full 30-page paper, has not yet been expanded into a full IMRAD manuscript with related work and verified bibliography, and should not be treated as submission-ready.
