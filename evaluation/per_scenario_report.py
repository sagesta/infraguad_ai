#!/usr/bin/env python3
"""Per-scenario comparison of benchmark arms, with independently recomputed metrics.

Reads ``incident_runs.jsonl`` from one or more result directories and prints a
Markdown report: one row per scenario (gold label, the three predictions per
arm, whether the model-generated signature was identical across repeats) plus
headline metrics. Metrics are recomputed here from the raw rows, not copied
from the harness summary, so the two can be compared.

Usage:
    python evaluation/per_scenario_report.py LABEL=DIR [LABEL=DIR ...] [--out FILE]
"""

from __future__ import annotations

import argparse
import json
from collections import Counter, defaultdict
from pathlib import Path

SEVERITIES = ["ok", "warning", "high", "critical"]


def load(directory: Path) -> list[dict]:
    path = directory / "incident_runs.jsonl"
    return [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()]


def prediction(row: dict) -> str:
    parsed = row.get("parsed") or {}
    return parsed.get("severity") if parsed.get("ok") else "INVALID"


def signature(row: dict) -> str | None:
    parsed = row.get("parsed") or {}
    return parsed.get("signature") if parsed.get("ok") else None


def metrics(rows: list[dict]) -> dict:
    n = len(rows)
    valid = sum(1 for r in rows if (r.get("parsed") or {}).get("ok"))
    exact = sum(1 for r in rows if prediction(r) == r["gold_severity"])
    per_class = {}
    for sev in SEVERITIES:
        tp = sum(1 for r in rows if prediction(r) == sev and r["gold_severity"] == sev)
        fp = sum(1 for r in rows if prediction(r) == sev and r["gold_severity"] != sev)
        fn = sum(1 for r in rows if prediction(r) != sev and r["gold_severity"] == sev)
        p = tp / (tp + fp) if tp + fp else 0.0
        rec = tp / (tp + fn) if tp + fn else 0.0
        f1 = 2 * p * rec / (p + rec) if p + rec else 0.0
        per_class[sev] = (p, rec, f1, tp, tp + fn)
    by_scn = defaultdict(list)
    for r in rows:
        by_scn[r["scenario_id"]].append(r)
    stable = sum(1 for rs in by_scn.values() if len({signature(r) for r in rs}) == 1 and signature(rs[0]))
    hi = [r for r in rows if r["gold_severity"] in {"high", "critical"}]
    under = [r for r in hi if prediction(r) in {"ok", "warning", "INVALID"}]
    return {
        "runs": n,
        "scenarios": len(by_scn),
        "schema_valid": valid,
        "exact": exact,
        "macro_p": sum(v[0] for v in per_class.values()) / 4,
        "macro_r": sum(v[1] for v in per_class.values()) / 4,
        "macro_f1": sum(v[2] for v in per_class.values()) / 4,
        "recall": {k: (v[3], v[4]) for k, v in per_class.items()},
        "stable_signatures": stable,
        "high_critical_runs": len(hi),
        "under_calls": len(under),
        "under_call_scenarios": sorted({r["scenario_id"] for r in under}),
        "confusion": Counter((r["gold_severity"], prediction(r)) for r in rows),
    }


def render(arms: dict[str, list[dict]]) -> str:
    out: list[str] = []
    out.append("## Headline metrics (recomputed from raw rows)\n")
    header = "| Metric | " + " | ".join(arms) + " |\n|---|" + "---|" * len(arms)
    out.append(header)
    ms = {k: metrics(v) for k, v in arms.items()}

    def line(label: str, fn) -> None:
        out.append(f"| {label} | " + " | ".join(fn(m) for m in ms.values()) + " |")

    line("Runs / scenarios", lambda m: f"{m['runs']} / {m['scenarios']}")
    line("Schema-valid", lambda m: f"{m['schema_valid']}/{m['runs']}")
    line("Exact severity agreement", lambda m: f"{m['exact']}/{m['runs']} ({100 * m['exact'] / m['runs']:.1f}%)")
    line("Macro precision / recall / F1", lambda m: f"{m['macro_p']:.3f} / {m['macro_r']:.3f} / {m['macro_f1']:.3f}")
    for sev in SEVERITIES:
        line(f"Recall: {sev}", lambda m, s=sev: f"{m['recall'][s][0]}/{m['recall'][s][1]}")
    line("High/critical runs below high", lambda m: f"{m['under_calls']}/{m['high_critical_runs']}")
    line("Scenarios with an under-call", lambda m: ", ".join(m["under_call_scenarios"]) or "none")
    line("Scenarios with identical signature x3", lambda m: f"{m['stable_signatures']}/{m['scenarios']}")

    out.append("\n## Confusion matrices (rows = researcher label, columns = model prediction)\n")
    for label, m in ms.items():
        out.append(f"**{label}**\n")
        out.append("| label \\ predicted | ok | warning | high | critical | invalid |\n|---|---|---|---|---|---|")
        for gold in SEVERITIES:
            cells = [str(m["confusion"].get((gold, p), 0)) for p in SEVERITIES + ["INVALID"]]
            out.append(f"| {gold} | " + " | ".join(cells) + " |")
        out.append("")

    out.append("## Per-scenario predictions (repeat 1 / 2 / 3)\n")
    out.append("| Scenario | Category | Label | " + " | ".join(f"{k} predictions | {k} sig. stable" for k in arms) + " |")
    out.append("|---|---|---|" + "---|---|" * len(arms))
    index = {k: defaultdict(dict) for k in arms}
    meta: dict[str, tuple[str, str]] = {}
    for k, rows in arms.items():
        for r in rows:
            index[k][r["scenario_id"]][r["repeat"]] = r
            meta[r["scenario_id"]] = (r["category"], r["gold_severity"])
    for sid in sorted(meta):
        cells = []
        for k in arms:
            reps = index[k].get(sid, {})
            preds = " / ".join(prediction(reps[i]) if i in reps else "-" for i in (1, 2, 3))
            sigs = {signature(r) for r in reps.values()}
            cells += [preds, "yes" if len(sigs) == 1 and None not in sigs else "no"]
        out.append(f"| {sid} | {meta[sid][0]} | {meta[sid][1]} | " + " | ".join(cells) + " |")
    out.append(
        "\nRuns are three repeats of the same scenario at temperature 0, so they are nested, "
        "not independent incidents."
    )
    return "\n".join(out) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("arms", nargs="+", help="LABEL=DIRECTORY")
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    arms = {}
    for item in args.arms:
        label, _, directory = item.partition("=")
        arms[label] = load(Path(directory))
    text = render(arms)
    if args.out:
        args.out.write_text(text, encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
