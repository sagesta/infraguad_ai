#!/usr/bin/env python3
"""Replay the exact frozen August requests and compare outputs with the stored ones.

Rebuilds each request from the retained evidence: the frozen system instruction
(loaded from a copy of the historical ``agent/llm/schema.py``) and the stored
user prompt. The stored ``prompt_sha256`` of every row must equal the hash of
that rebuilt input; rows that do not match are refused. Each request is then
sent to the current model endpoint and the new raw output is compared with the
stored one. This measures reproducibility across Ollama version and hardware
for identical inputs. It is not a new benchmark.

Usage:
    python evaluation/replay_frozen_prompts.py --frozen-schema PATH/agent/llm/schema.py \
        --rows evaluation/results/qwen2.5-3b-v1/incident_runs.jsonl \
        --model qwen2.5:3b --base-url http://localhost:11434/v1 --output-dir OUT
"""

from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

EVALUATION_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(EVALUATION_DIR.parent))
sys.path.insert(0, str(EVALUATION_DIR))

import run_benchmark as rb  # noqa: E402


def load_frozen_instruction(path: Path) -> str:
    spec = importlib.util.spec_from_file_location("frozen_schema", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.VERDICT_SYSTEM_INSTRUCTION


def sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--frozen-schema", type=Path, required=True)
    parser.add_argument("--rows", type=Path, required=True)
    parser.add_argument("--model", default="qwen2.5:3b")
    parser.add_argument("--base-url", default="http://localhost:11434/v1")
    parser.add_argument("--output-dir", type=Path, required=True)
    args = parser.parse_args()

    system = load_frozen_instruction(args.frozen_schema)
    rows = [json.loads(line) for line in args.rows.read_text(encoding="utf-8").splitlines() if line.strip()]
    mismatched = [r["scenario_id"] for r in rows if sha(system + "\n" + r["prompt"]) != r["prompt_sha256"]]
    if mismatched:
        raise SystemExit(f"Refusing replay: input hash mismatch for {mismatched[:5]}")

    args.output_dir.mkdir(parents=True, exist_ok=True)
    client = rb.openai_client(args.base_url)
    info = rb.model_metadata(args.base_url, args.model)
    rows_path = args.output_dir / "replay_rows.jsonl"
    out = [json.loads(line) for line in rows_path.read_text(encoding="utf-8").splitlines() if line.strip()] if rows_path.exists() else []
    done = {(r["scenario_id"], r["repeat"]) for r in out}
    for row in rows:
        if (row["scenario_id"], row["repeat"]) in done:
            continue
        result = rb.call_model(
            client,
            model=args.model,
            messages=[{"role": "system", "content": system}, {"role": "user", "content": row["prompt"]}],
            temperature=0.0,
            max_tokens=320,
        )
        old_raw = (row.get("request_result") or {}).get("raw_output")
        new_raw = result.get("raw_output")
        new_parsed = rb.parse_verdict_text(new_raw or "") if result.get("ok") else {"ok": False}
        old_parsed = row.get("parsed") or {}
        rec = {
            "scenario_id": row["scenario_id"], "repeat": row["repeat"], "gold": row["gold_severity"],
            "old_severity": old_parsed.get("severity"), "new_severity": new_parsed.get("severity"),
            "old_signature": old_parsed.get("signature"), "new_signature": new_parsed.get("signature"),
            "raw_identical": old_raw == new_raw,
            "severity_identical": old_parsed.get("severity") == new_parsed.get("severity"),
            "signature_identical": old_parsed.get("signature") == new_parsed.get("signature"),
            "new_raw_output": new_raw, "model_digest": info.get("digest"),
        }
        out.append(rec)
        with rows_path.open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"{rec['scenario_id']} r{rec['repeat']} raw_same={rec['raw_identical']} "
              f"sev {rec['old_severity']}->{rec['new_severity']}", flush=True)

    n = len(out)
    summary = {
        "requests": n,
        "ollama_version_now": info.get("ollama_version"),
        "model_digest_now": info.get("digest"),
        "raw_output_identical": sum(r["raw_identical"] for r in out),
        "severity_identical": sum(r["severity_identical"] for r in out),
        "signature_identical": sum(r["signature_identical"] for r in out),
        "scenarios_with_any_severity_change": sorted({r["scenario_id"] for r in out if not r["severity_identical"]}),
    }
    (args.output_dir / "replay_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
