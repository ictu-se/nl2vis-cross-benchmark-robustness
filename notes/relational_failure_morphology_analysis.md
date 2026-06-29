# Relational Failure Morphology Analysis

Source run: `results\nvbench_viseval_scaled500_20260628\outputs.jsonl`.
This note summarizes a post-hoc analysis over the largest available compact-prompt nvBench/VisEval outputs.
It groups cases by surface cues in the query and measures whether errors concentrate in chart-type selection or field grounding.

## Highest Wrong-Field Cue Groups

- viseval / no_surface_cue: wrong-field 100.0%, wrong-chart 0.0%, full-match 0.0% over 25 outputs.
- viseval / aggregation_average: wrong-field 87.89%, wrong-chart 3.38%, full-match 9.3% over 355 outputs.
- viseval / aggregation_sum: wrong-field 80.0%, wrong-chart 3.29%, full-match 18.35% over 425 outputs.
- viseval / date_or_time: wrong-field 78.68%, wrong-chart 3.52%, full-match 19.12% over 455 outputs.
- nvbench / aggregation_average: wrong-field 77.43%, wrong-chart 5.71%, full-match 20.86% over 350 outputs.
- nvbench / color_or_stack: wrong-field 75.38%, wrong-chart 66.15%, full-match 7.69% over 65 outputs.

## Case-Level All-Model Field Failures

- viseval / no_surface_cue: 100.0% of cases had field failure from all five models (5/5 cases).
- viseval / aggregation_average: 70.42% of cases had field failure from all five models (50/71 cases).
- viseval / date_or_time: 64.84% of cases had field failure from all five models (59/91 cases).
- nvbench / color_or_stack: 61.54% of cases had field failure from all five models (8/13 cases).
- viseval / aggregation_sum: 57.65% of cases had field failure from all five models (49/85 cases).
- viseval / filtering: 56.76% of cases had field failure from all five models (84/148 cases).

## Interpretation

The cue-level view supports the main claim that relational NL2Vis robustness is not mainly limited by chart-form selection.
Across frequent cues, wrong-field rates remain much larger than wrong-chart rates, especially for queries that combine aggregation, ordering, filtering, grouping, or explicit axis comparison.
These cases are visually dangerous because the generated chart can have the expected mark type while binding the wrong database attribute or derived field.
