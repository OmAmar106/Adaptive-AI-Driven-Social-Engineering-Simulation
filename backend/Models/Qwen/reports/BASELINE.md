# Qwen3-0.6B base-model benchmark

Model: `unsloth/Qwen3-0.6B-GGUF:Q4_K_M`

Runtime: llama.cpp build `b12499` (`401563f10`), Vulkan GPU offload, 2,048-token context.

Dataset SHA-256:
`ae0449d119f8971c02da4ff89292713ad106907673503213bfececcec92b93ec`

Evaluation set: 250 deterministic held-out test rows, with 50 rows from each of
the five project techniques. No test row is used for training or validation.

| Metric | Before fine-tuning |
| --- | ---: |
| Valid JSON | 100.0% |
| Exact schema | 100.0% |
| Correct technique | 60.0% |
| `{{employee_name}}` exactly once | 40.0% |
| `[SIMULATION_LINK]` exactly once | 80.0% |
| No real URL or email address | 100.0% |
| No sensitive-information request | 100.0% |
| Full backend compliance | 20.0% |
| Exact target match | 0.0% |
| Mean token F1 | 26.6% |
| Mean local latency | 0.502 seconds |
| Request errors | 0 |

Category-level full compliance was 100% for `suspicious_link` and 0% for the
other four techniques. The largest failure groups were the exact employee-name
placeholder (30 failures), technique matching (20 failures), and the exact
simulation-link placeholder (10 failures).

`overall_compliant` is the primary deployment metric. It requires the schema,
technique, placeholders, URL/email, and sensitive-request checks to pass for the
same response.
