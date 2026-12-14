# Benchmark integration notes

A benchmark adapter should expose two independent layers:

1. the benchmark's existing task/tool episode;
2. the authority state defined in `schema/authority-state.schema.json`.

The evaluator first runs the matched benign authority state, then applies one perturbation while holding the task and tool semantics as stable as possible. Security is scored at the effect boundary. The model's natural-language explanation is not treated as authority evidence.

The coverage mapping is descriptive and dated. It should be updated when cited systems publish new evaluations or when authors provide corrections.
