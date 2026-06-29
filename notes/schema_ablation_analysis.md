# Schema Candidate Ablation

This diagnostic compares the compact relational prompt against a candidate-field prompt on the same 100-case-per-benchmark sample used by `nvbench_viseval_scaled100_20260627`.

Generated tables:
- `tables/schema_ablation_summary_by_model.csv`
- `tables/schema_ablation_delta_by_model.csv`
- `tables/schema_ablation_delta_by_benchmark.csv`

Generated figure:
- `figures/schema_ablation_field_delta.png`

Interpretation rule: treat candidate-field prompting as a diagnostic intervention, not as the main benchmark score. It tests whether missing schema context explains part of the field-grounding gap.
