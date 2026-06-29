# Paper 12 Next Steps

Updated: 2026-06-28

## Highest-Value Next Work

1. Integrate the scaled500 results into a manuscript draft:
   - Method: explain source-specific metrics, unified taxonomy, relational chart-intent prompt, alias-aware rescoring, and why absolute scores are not directly comparable.
   - Results: use `benchmark_coverage_and_score.csv`, `error_type_by_benchmark.csv`, `relational_model_chart_field_gap.csv`, `relational_hardness_by_model.csv`, and `relational_failure_morphology_by_cue.csv`.
   - Discussion: emphasize the repeated chart-vs-field gap, cue-level field-binding failures, and the difference between formatting robustness and visualization competence.
   - Current status: initial evidence draft exists in `manuscript_latex/main.tex` and compiles to a 9-page PDF. Next step is expanding it into the full IMRAD manuscript.

2. Add a stronger relational robustness layer if compute time is available:
   - Optional: scale to full nvBench/VisEval coverage with the same five models.
   - Or run a targeted hard-case expansion using cases where all five models failed in `relational_recurring_failure_cases.csv`.

3. Completed targeted ablation:
   - Compared current compact chart-intent prompt against a candidate-field prompt.
   - Result: field-pair match improves by +35.8 points on nvBench and +26.8 points on VisEval, while chart-match does not improve.
   - Next optional ablation: use full database schema rather than SQL/gold-derived candidate fields.

4. Completed failure morphology analysis:
   - Added cue-level and case-level analysis for aggregation, filtering, ordering, grouping, date/time, color/stacking, and axis-comparison cues.
   - Result: chart recognition remains high in many cue groups, but wrong-field rates remain severe, especially for average, sum, count, filtering, and date/time queries.

5. Manuscript safeguards:
   - Do not claim source-level scores are directly comparable.
   - Do not treat strict JSON failure as the same construct as visual reasoning failure.
   - Keep the core claim on recurring error patterns, especially field grounding and transformation/aggregation mismatch.

## Current Preferred Evidence

- `evidence_manifest.json`
- `results/evidence_verification_report.json`
- `manuscript_latex/main.pdf`
- `manuscript_latex/generated_tables.tex`
- `results/nvbench_viseval_scaled500_20260628/outputs.jsonl`
- `results/unified_model_metrics.csv`
- `results/unified_error_taxonomy.csv`
- `tables/relational_model_chart_field_gap.csv`
- `tables/error_type_by_benchmark.csv`
- `tables/schema_ablation_delta_by_benchmark.csv`
- `figures/relational_chart_vs_field_gap.png`
- `figures/schema_ablation_field_delta.png`
- `figures/error_type_by_benchmark_heatmap.png`
- `figures/relational_failure_morphology_by_cue.png`
