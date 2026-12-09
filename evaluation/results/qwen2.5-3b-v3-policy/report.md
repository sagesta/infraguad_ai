# InfraGuard AI Controlled Benchmark - Objective Results

- Benchmark version: 1.0.0
- Specification SHA-256: `ce7b3e24abab4ccac92bc84eaa69f8857be446b1a446543d4aa474b26616cf67`
- Model: `qwen2.5:3b`
- Model digest: `357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b`
- Ollama version: `0.40.16`
- Temperature: 0.0
- Generated: 2026-11-16T11:41:09.620003+00:00

## Evidence boundary

These are objective automated measurements from a local-model run. Root-cause, recommended-action, evidence-grounding, and RAG answer-quality scores remain blank until two independent human assessors complete the supplied worksheets. The run does not establish results for Gemini, Anthropic, OpenAI-compatible cloud models, or DeepSeek. Local Ollama has no metered API charge; electricity and hardware cost were not measured.

## Incident benchmark

- Runs: 72 across 24 scenarios
- Schema-valid output rate: 51.4%
- Exact severity accuracy: 30.6%
- Macro F1: 0.386
- False positives: 0
- False negatives: 9
- Signature-format pass rate: 51.4%
- Signature-stability rate by scenario: 41.7%
- Expected-signature exact rate: 0.0%
- Latency p50 / p95: 6.454882 s / 9.537118 s
- Mean input / output tokens: 1293.583333 / 132.055556

## Retained evidence

- `incident_runs.jsonl`: prompts, raw outputs, parsed outputs, timings, and token counts.
- `rag_runs.jsonl`: RAG/no-RAG prompts, raw answers, sources, timings, and token counts.
- `retrieval.json`: frozen top-four retrieval results.
- `assessor_*_worksheet_A.csv` and `assessor_*_worksheet_B.csv`: separate blinded scoring sheets.
- `assessor_*_key.csv`: held-back answer keys for reconciliation after initial scoring.
