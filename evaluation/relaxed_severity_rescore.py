#!/usr/bin/env python3
"""Post hoc re-score: severity agreement ignoring the signature-consistency rule.

Prompt-contract v2 rejects a verdict whose severity is ``ok`` unless its
signature is exactly ``none:healthy:all``, and rejects malformed signatures.
This script re-reads the retained RAW model outputs and takes the severity from
any response that is a JSON object with a recognised severity, without applying
the signature rules. It separates two questions: did the model pick the
labelled severity, and did it follow the signature contract. It makes no new
model calls and is a secondary analysis; the primary record is the strict
parser result in each arm's incident_runs.jsonl.

Usage: python evaluation/relaxed_severity_rescore.py LABEL=DIR [LABEL=DIR ...]
"""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

SEV = ["ok", "warning", "high", "critical"]
FIELDS = {"severity", "summary", "root_cause", "recommended_action", "signature"}


def relaxed(raw: str | None) -> str | None:
    try:
        obj = json.loads((raw or "").strip())
    except Exception:  # noqa: BLE001
        return None
    if not isinstance(obj, dict) or set(obj) != FIELDS:
        return None
    return obj["severity"] if obj["severity"] in SEV else None


def main() -> None:
    arms = dict(a.split("=", 1) for a in sys.argv[1:])
    for label, directory in arms.items():
        rows = [json.loads(l) for l in (Path(directory) / "incident_runs.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        strict = sum(1 for r in rows if r["parsed"].get("ok"))
        pred = [(r, relaxed((r.get("request_result") or {}).get("raw_output"))) for r in rows]
        usable = [(r, p) for r, p in pred if p]
        exact = sum(1 for r, p in usable if p == r["gold_severity"])
        hi = [(r, p) for r, p in usable if r["gold_severity"] in {"high", "critical"}]
        under = sum(1 for r, p in hi if p in {"ok", "warning"})
        conf = Counter((r["gold_severity"], p) for r, p in usable)
        print(f"== {label}: strict-valid {strict}/72 | relaxed-usable {len(usable)}/72 | exact {exact}/{len(usable)} "
              f"({100*exact/len(usable):.1f}% of usable; {100*exact/72:.1f}% of all 72) | high/critical below high {under}/{len(hi)}")
        for g in SEV:
            print("   ", g.ljust(9), [conf.get((g, p), 0) for p in SEV])


if __name__ == "__main__":
    main()
