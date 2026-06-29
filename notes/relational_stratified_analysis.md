# Relational Stratified Analysis

Source run: `results\nvbench_viseval_scaled500_20260628\outputs.jsonl`.
Rows analyzed: 5000.

Generated tables:
- `tables/relational_model_chart_field_gap.csv`
- `tables/relational_hardness_by_model.csv`
- `tables/relational_chart_type_by_model.csv`
- `tables/relational_recurring_failure_cases.csv`

Generated figures:
- `figures/relational_chart_vs_field_gap.png`
- `figures/relational_hardness_fullmatch_heatmap.png`

Key insight: the chart-vs-field gap is the central relational-benchmark finding. Models often infer the requested visual form, but fail to ground SQL-derived x/y fields, especially when the y field is an aggregate expression.
