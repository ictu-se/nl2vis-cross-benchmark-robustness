# Experiment Plan

## Phase 1: Benchmark Inventory

Create `results/benchmark_inventory.csv` with:

- benchmark name
- domain
- language
- number of records
- available gold spec format
- available model outputs
- available rendered charts
- supported metrics

## Phase 2: Shared Error Taxonomy

Candidate tags:

- invalid JSON/spec
- wrong answerability
- false plot
- over-refusal
- wrong chart type
- wrong data field/metric
- wrong aggregation
- wrong filter
- wrong grouping
- wrong temporal operation
- wrong statistical operation
- unsupported transform

## Phase 3: Cross-Family Model Runs

Use local Ollama models where needed. Prefer balanced smoke runs first:

- Qwen/Qwen-Coder
- Llama
- Gemma
- Mistral
- Phi
- DeepSeek

## Phase 4: Tables/Figures

- Benchmark inventory table.
- Error taxonomy table.
- Cross-benchmark model heatmap.
- Error-type heatmap by domain.
- Case-study table of recurring failures.

