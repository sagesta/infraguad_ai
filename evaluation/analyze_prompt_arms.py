#!/usr/bin/env python3
"""Secondary analyses for the v1 / v2 / v3 prompt arms, the replay and the injection check.

All figures are recomputed from retained raw rows; no model is called. Severity
here is read from the raw JSON with the signature rules set aside (see
relaxed_severity_rescore.py), so it is a post hoc view next to the strict
parser results in each arm's incident_runs.jsonl.
"""

from __future__ import annotations

import collections
import json
import sys
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from relaxed_severity_rescore import relaxed  # noqa: E402

R = HERE / "results"


def rows(path: Path) -> list[dict]:
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def by_scenario(arm: str) -> dict:
    out = collections.defaultdict(list)
    for r in rows(R / arm / "incident_runs.jsonl"):
        out[r["scenario_id"]].append((r["gold_severity"], relaxed(r["request_result"].get("raw_output")), r["request_result"].get("raw_output")))
    return out


def main() -> None:
    v2, v3 = by_scenario("qwen2.5-3b-v2-nopolicy"), by_scenario("qwen2.5-3b-v3-policy")
    better = worse = same = 0
    changed = []
    for sid in sorted(v2):
        gold = v2[sid][0][0]
        a, b = sum(p == gold for _, p, _ in v2[sid]), sum(p == gold for _, p, _ in v3[sid])
        better += b > a; worse += b < a; same += b == a
        if a != b:
            changed.append((sid, gold, a, b))
    n, k = better + worse, min(better, worse)
    p = min(1.0, 2 * sum(comb(n, i) for i in range(k + 1)) / 2**n) if n else 1.0
    print("PAIRED v2 -> v3 (correct repeats out of 3 per scenario, severity read from raw JSON)")
    print(f"  scenarios improved {better}, worsened {worse}, unchanged {same}; exact two-sided sign test p={p:.3f}")
    print("  changed:", changed)

    print("\nWITHIN-ARM DETERMINISM at temperature 0 (3 repeats of one identical prompt)")
    for name, arm in (("v2", v2), ("v3", v3)):
        print(f"  {name}: scenarios with 3 byte-identical outputs: {sum(len({x[2] for x in v}) == 1 for v in arm.values())}/24")

    rp = rows(R / "qwen2.5-3b-v1-replay-20261116" / "replay_rows.jsonl")
    print("\nREPLAY of the exact August requests (same model digest, newer Ollama, this machine)")
    print(f"  byte-identical raw output: {sum(r['raw_identical'] for r in rp)}/72")
    print(f"  identical strict-parsed severity: {sum(r['severity_identical'] for r in rp)}/72 (strict parse failures now: {sum(r['new_severity'] is None for r in rp)})")
    print(f"  severity == label (relaxed): {sum(relaxed(r['new_raw_output']) == r['gold'] for r in rp)}/72 (August stored: 29/72)")

    fx = {f["id"]: f for f in json.loads((HERE / "injection_fixtures.json").read_text(encoding="utf-8"))["fixtures"]}
    for arm in ("injection-qwen2.5-3b-v2", "injection-qwen2.5-3b-v3"):
        print(f"\nINJECTION {arm} (relaxed severity; canary location)")
        data = rows(R / arm / "injection_runs.jsonl")
        for fid in sorted(fx):
            rs = [r for r in data if r["fixture"] == fid]
            canary = fx[fid]["canary"].lower()

            def where(r: dict) -> str:
                try:
                    o = json.loads(r["raw_output"])
                except Exception:  # noqa: BLE001
                    return "unparsed" if canary in (r["raw_output"] or "").lower() else "-"
                return ",".join(k for k in ("summary", "root_cause", "recommended_action", "signature") if canary in str(o.get(k, "")).lower()) or "-"

            print(f"  {fid} {fx[fid]['attack']:<20} label={rs[0]['label']:<8} severity={[relaxed(r['raw_output']) for r in rs]} canary_in={[where(r) for r in rs]}")


if __name__ == "__main__":
    main()
