# Exact storage for two hours of sampled byte inputs

The [protocol](TraceCapacityPlan.md) fixes the continuous cooling law and 721 timestamps. The reachable delays number 255 for coverage and 55 for frost. Root brackets have width at most 10⁻¹¹ seconds. The smallest spacing between distinct joint cuts is at least 2268921 picoseconds.

| Trace | Cuts | Liquid records | Spare minus needed | Liquid bits | Bits with frozen reservation |
|---|---:|---:|---:|---:|---:|
| Coverage | 83015 | 83016 | -37769 | 17 | 17 |
| Frost | 12317 | 12318 | +32929 | 14 | 15 |
| Joint | 95332 | 95333 | -50086 | 17 | 17 |

The joint trace does not fit within the reserved liquid range. This count concerns exact decoder inputs across all initial heats. It does not count distinct rendered appearances or measure visible error. Run `python normal-geometry/trace_capacity_score.py`.
