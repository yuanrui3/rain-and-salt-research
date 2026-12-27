# A second skip can invalidate an exact record format

On four sites, halve only the first site during one interval and only the second during the next. Both intervals fit the [one-exception record](LocalRecord.md). Their composition has strides (2, 2, 1, 1) at byte cap 255. Removing any one site still leaves two distinct strides. Three sites also suffice if the second operation divides by three, giving (2, 3, 1).

This is a failure of closure under composition. Every site still has an exact response function. A system combining skips must check whether the new tile fits. It can retain separate intervals or fall back to independent site records. The fallback here checks function recovery only. Any deployed format would also need to signal which layout was used. A [dry observation](WashAlias.md) can miss a discarded interval. [Adaptive depth probes](WashProbe.md) identify the response under an exact oracle. [Quantized roughness](ShadeProbe.md) can sometimes supply that oracle on a smaller grid.

## Why two exceptions suffice

Outside the union of the two designated positions, all sites share the first interval's wash sequence followed by the second's. Their separate clipped gains and losses remain admissible. Each of the at most two remaining sites has an ordinary independent history. The examples attain this bound. If the designated site stays fixed, one exception always suffices. This argument uses positions in the generating histories. Canonical storage labels can differ from those positions.

## Finite check

We tested all 26,730 ordered schedule pairs for caps 3–8 and one to five sites, retaining repeated outcomes. Of those, **668** produced an output rejected by the single-exception format. All 7,290 pairs with unchanged designated site passed. Independent site ranks recovered every rejected output exactly.

| Cap | Rejected at three sites | Four sites | Five sites |
|---|---:|---:|---:|
| 3 | 0 | 0 | 0 |
| 4 | 0 | 12 | 20 |
| 5 | 0 | 12 | 20 |
| 6 | 12 | 48 | 80 |
| 7 | 12 | 48 | 80 |
| 8 | 36 | 108 | 180 |

Each row has 729, 1,296 and 2,025 cases respectively. No one- or two-site case failed. At these caps any word of four or more divisions has product at least 16 and permits only common responses, so the finite word oracle covers every relevant class. The generator uses identity and two floor divisions without intermediate shifts. The oracle allows shifts. The counts describe this enumeration only.

See the [protocol](LocalComposePlan.md), [literal table audit](local_compose.py) and [complete counts](local-compose.txt).
