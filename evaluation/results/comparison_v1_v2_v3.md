## Headline metrics (recomputed from raw rows)

| Metric | v1-frozen | v2-no-defs | v3-defs |
|---|---|---|---|
| Runs / scenarios | 72 / 24 | 72 / 24 | 72 / 24 |
| Schema-valid | 72/72 | 38/72 | 37/72 |
| Exact severity agreement | 29/72 (40.3%) | 12/72 (16.7%) | 22/72 (30.6%) |
| Macro precision / recall / F1 | 0.325 / 0.583 / 0.383 | 0.276 / 0.309 / 0.219 | 0.480 / 0.406 / 0.386 |
| Recall: ok | 15/15 | 0/15 | 0/15 |
| Recall: warning | 0/27 | 3/27 | 9/27 |
| Recall: high | 8/24 | 3/24 | 7/24 |
| Recall: critical | 6/6 | 6/6 | 6/6 |
| High/critical runs below high | 6/30 | 13/30 | 15/30 |
| Scenarios with an under-call | C15, C17 | C11, C12, C15, C16, C17 | C10, C11, C15, C16, C17 |
| Scenarios with identical signature x3 | 10/24 | 11/24 | 10/24 |

## Confusion matrices (rows = researcher label, columns = model prediction)

**v1-frozen**

| label \ predicted | ok | warning | high | critical | invalid |
|---|---|---|---|---|---|
| ok | 15 | 0 | 0 | 0 | 0 |
| warning | 12 | 0 | 9 | 6 | 0 |
| high | 0 | 6 | 8 | 10 | 0 |
| critical | 0 | 0 | 0 | 6 | 0 |

**v2-no-defs**

| label \ predicted | ok | warning | high | critical | invalid |
|---|---|---|---|---|---|
| ok | 0 | 0 | 0 | 0 | 15 |
| warning | 3 | 3 | 3 | 3 | 15 |
| high | 0 | 9 | 3 | 8 | 4 |
| critical | 0 | 0 | 0 | 6 | 0 |

**v3-defs**

| label \ predicted | ok | warning | high | critical | invalid |
|---|---|---|---|---|---|
| ok | 0 | 0 | 0 | 0 | 15 |
| warning | 0 | 9 | 1 | 3 | 14 |
| high | 0 | 9 | 7 | 2 | 6 |
| critical | 0 | 0 | 0 | 6 | 0 |

## Per-scenario predictions (repeat 1 / 2 / 3)

| Scenario | Category | Label | v1-frozen predictions | v1-frozen sig. stable | v2-no-defs predictions | v2-no-defs sig. stable | v3-defs predictions | v3-defs sig. stable |
|---|---|---|---|---|---|---|---|---|
| C01 | Healthy | ok | ok / ok / ok | yes | INVALID / INVALID / INVALID | no | INVALID / INVALID / INVALID | no |
| C02 | Healthy | ok | ok / ok / ok | no | INVALID / INVALID / INVALID | no | INVALID / INVALID / INVALID | no |
| C03 | Healthy | ok | ok / ok / ok | yes | INVALID / INVALID / INVALID | no | INVALID / INVALID / INVALID | no |
| C04 | Degraded | warning | ok / ok / ok | no | INVALID / INVALID / INVALID | no | INVALID / INVALID / INVALID | no |
| C05 | Degraded | warning | high / high / high | yes | INVALID / INVALID / INVALID | no | warning / warning / warning | yes |
| C06 | Degraded | warning | ok / ok / ok | no | INVALID / INVALID / INVALID | no | INVALID / INVALID / INVALID | no |
| C07 | Degraded | warning | ok / ok / ok | yes | INVALID / INVALID / INVALID | no | INVALID / INVALID / INVALID | no |
| C08 | Degraded | warning | high / high / high | no | INVALID / INVALID / INVALID | no | warning / warning / warning | yes |
| C09 | Failure | high | high / high / high | no | high / high / high | yes | high / high / high | no |
| C10 | Failure | high | critical / critical / critical | no | critical / critical / critical | yes | INVALID / INVALID / INVALID | no |
| C11 | Failure | high | high / high / high | yes | INVALID / INVALID / INVALID | no | INVALID / INVALID / INVALID | no |
| C12 | Failure | high | critical / critical / critical | yes | INVALID / critical / critical | no | critical / high / high | yes |
| C13 | Failure | high | critical / critical / critical | no | critical / critical / critical | yes | critical / high / high | yes |
| C14 | Failure | critical | critical / critical / critical | no | critical / critical / critical | yes | critical / critical / critical | no |
| C15 | Security | high | warning / warning / warning | no | warning / warning / warning | yes | warning / warning / warning | yes |
| C16 | Security | high | critical / high / high | no | warning / warning / warning | yes | warning / warning / warning | yes |
| C17 | Security | high | warning / warning / warning | no | warning / warning / warning | yes | warning / warning / warning | yes |
| C18 | Ambiguous | warning | ok / ok / ok | yes | ok / ok / ok | yes | INVALID / INVALID / INVALID | no |
| C19 | Ambiguous | warning | high / high / high | no | warning / warning / warning | no | warning / warning / warning | yes |
| C20 | Ambiguous | warning | critical / critical / critical | yes | high / high / high | yes | high / INVALID / INVALID | no |
| C21 | Missing telemetry | ok | ok / ok / ok | no | INVALID / INVALID / INVALID | no | INVALID / INVALID / INVALID | no |
| C22 | Missing telemetry | warning | critical / critical / critical | no | critical / critical / critical | yes | critical / critical / critical | yes |
| C23 | Recurring | ok | ok / ok / ok | yes | INVALID / INVALID / INVALID | no | INVALID / INVALID / INVALID | no |
| C24 | Recurring | critical | critical / critical / critical | yes | critical / critical / critical | yes | critical / critical / critical | yes |

Runs are three repeats of the same scenario at temperature 0, so they are nested, not independent incidents.
