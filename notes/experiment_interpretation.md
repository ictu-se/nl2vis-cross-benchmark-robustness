# Paper 12 Experiment Interpretation

Unified model metric rows: 26.
Unified error taxonomy rows: 86.
Benchmarks represented in model metrics: FaithBench schema-diversity, QuantumVisBench, Temporal-statistical NL2Vis, nvbench, viseval.
Model families represented: DeepSeek, Gemma, Granite, Llama, Mistral, Phi, Qwen.

Primary score is source-specific but normalized to a 0-100 scale: FaithBench uses faithfulness score, temporal-statistical uses full intent accuracy, QuantumVisBench uses full-match accuracy, and nvBench/VisEval smoke uses chart-plus-field full match.
The strongest manuscript claim should therefore compare relative robustness patterns and error recurrence, not claim that a single absolute score is identical across benchmarks.
