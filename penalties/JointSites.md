# Seven sites can protect both measurements

**The six sites that recover displacement can still reverse the weather ranking.** All nine six-site sets that pass the [path test](../contact/Passive.md) admit a reversal of normal drift with continuous frost. Seven sites suffice for both tasks on phase 100 if chosen together. Keeping the original six locations requires two additional sites.

The [joint design](JointPlan.md) reuses known examples. The readings in the two experiments share a coordinate grid. They measure different quantities.

* **Displacement.** Identify which of 33 past shifts occurred. Read exact contrasts of rounded roughness over a known path spanning two units. Any one known site may be absent throughout that path. Check all three minimal intervals. For the [four-phase test](../contact/PanelTransfer.md) the phase is known and each has to pass separately.
* **Weather.** Compare the higher interaction weight (`both`) to the lower one (`main`) on the original 164 synthetic pairs, always on phase 100. One site may be omitted per pair, shared across methods, orders and schedules. Require higher pooled RMS drift for `both` under every such selection. Check roughness and normals with eight-bit or continuous frost. Here the rounding changes a material input.

## How many site sets work?

Each channel column counts sets that pass both the displacement test and that weather check. The last column requires all four. The search stops at the first successful size for each displacement requirement.

| Displacement phases | Sites | Displacement | Byte roughness | Byte normal | Continuous roughness | Continuous normal | All |
|---|---:|---:|---:|---:|---:|---:|---:|
| 100 | 6 | 9 | 9 | 7 | 9 | 0 | 0 |
| 100 | 7 | 401 | 401 | 369 | 401 | 102 | 102 |
| 100–103 | 8 | 34 | 34 | 34 | 34 | 16 | 16 |

At each location in a pair, subtract the squared drift under `main` from the squared drift under `both`. Discarding the largest signed contribution gives the smallest remaining mean. Average those minima over pairs. When positive, divide by an upper bound on the sum of the two pooled RMS scores to obtain a lower bound on the RMS increase. For that denominator maximize each arm separately by dropping its smallest squared drift per pair. Require the bound to exceed 10⁻⁹. An actual assignment achieving the minimum difference of mean squares need not minimize the RMS difference.

Two seven-site sets had positive continuous normal differences but failed the margin. The first used 0, 1, 2, 4, 5, 11 and 14. The second used 0, 5, 7, 9, 11, 13 and 14. Their adverse assignments gave RMS increases of 2.20844 × 10⁻¹⁰ and 1.29680 × 10⁻¹⁰, both within the tie band. All nine six-site failures had actual RMS decreases beyond the band.

## First successful choices in index order

The four bounds below use the same column order as above and original RMS units.

| Sites | Byte roughness | Byte normal | Continuous roughness | Continuous normal |
|---|---:|---:|---:|---:|
| 0 1 2 3 4 5 13 | 7.660578e-05 | 6.774568e-06 | 5.634555e-06 | 1.211320e-07 |
| 0 1 2 4 5 9 13 15 | 7.863583e-05 | 4.668552e-06 | 6.073889e-06 | 1.207775e-07 |

## If the six original sites must stay

The [extension check](ExtensionPlan.md) fixes sites 0, 1, 4, 7, 11 and 13. On phase 100 no single addition worked. Nine pairs of additions worked, starting with 2 and 12. For displacement on all four phases no two additions worked. Seventeen triples worked, starting with 2, 8 and 12.

Run `python -B penalties/test_storm_sites.py`. The [search](joint_sites.py) requires two distinguishing sites for every displacement pair before deletion. The [independent check](test_joint_sites.py) deletes sites directly and scores every omission using separately regrouped weather errors. The results describe design on these synthetic inputs. Weather transfer to other phases and performance on new storms remain untested.

[Variable site counts](PoolSites.md) explain why complete pairs and incomplete pairs should receive equal weight when estimating the average across pairs.
