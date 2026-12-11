# Verification strategy

| Layer | Required checks and failure response |
| --- | --- |
| Import and alignment | Duplicates, dropouts, timestamp/DST and time zones, meter rollover, numeric units, invalid IDs, revised booking records, missing vs measured zero. Reject incompatible data and keep audit. |
| Forecast | Strict chronological folds, feature availability, median fallback, quantile ordering, outage/drift and model version. |
| Planner and validator | Hand-calculated episode, optimal small instance against enumeration, solver timeout, infeasible job window, overlaps, minimum on/off across horizon edge, late use and essential loads. |
| Workflow | End-to-end queue, plan review and approval status. Concurrent approval and override, idempotent retries, unreadable data, keyboard and table alternatives. |
| Security | Role and tenant access checks, legacy imports, stored text escaping, secret scans, retention and audit consistency. |
| Release rehearsal | Offline start, immutable replay inputs, cold worker timing, alternate replay, and transparent backup recording. |

Sequence: validate source data and boundaries, exercise modules against independent fixtures, run replay, then stage failure and operator tests. Test engineering performance separately from comparative claims. [Benchmark protocol](../evaluation/BENCHMARK_PLAN.md) · [Security](SECURITY.md)
