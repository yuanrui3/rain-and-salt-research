# A fifth lamp helps when only roughness differs

The same vertical lamp that added no separation in the [matched material comparison](RingLocal.md) increased the threshold in **all 96 comparisons** when the two materials shared their normal and only roughness changed. This happened with either source of normals. When only the normal changed, adding the lamp never increased the threshold.

At each registered site we took the normal and roughness independently from the reference (R) or neural (N) output. The first letter names the normal source. The second names the roughness source. For example, RR/RN changes roughness and holds the reference normal fixed. RN and NR are synthetic combinations. No model was retrained.

The threshold is the smallest relative error allowance that lets both sets of readings agree with one unknown gain ratio at that site. A larger threshold means that more error is needed to obscure the distinction. The medians below are in parts per million of relative error.

| Pair | What changes | Four lamps | Five lamps | Sites with an increase out of 96 |
|---|---|---:|---:|---:|
| RR/NN | Both, original pairing | 89.75 | 89.75 | 0 |
| RN/NR | Both, exchanged roughness | 99.32 | 99.32 | 16 |
| RR/RN | Roughness | 3.95 | 17.05 | 96 |
| NR/NN | Roughness | 3.90 | 17.03 | 96 |
| RR/NR | Normal | 96.10 | 96.10 | 0 |
| RN/NN | Normal | 96.12 | 96.12 | 0 |

The vertical ratio fell outside the original four-lamp range in every roughness-only case, half above and half below for either normal source. It stayed inside for every normal-only case and every original pair. Exchanging roughness produced 13 ratios below the range and three above, with at least one increase in each of the six panels. No ratio tied a boundary to within 10⁻¹¹.

These comparisons show why the original negative result cannot establish that the vertical lamp is insensitive to roughness. The gain threshold depends on the extremes of the ratios. Changing which normal goes with each roughness can change those extremes. Differences between the rows do not give additive contributions of each parameter.

[Plan](RingSwapPlan.md) · [Code](ring_swap.py) · [All results](ring-swap.txt). The output uses fractional units and reports the first maximum in schedule, history and UV order, including the first zero when all changes vanish. Each row reuses the same 16 UVs in six panels. All 96 flat controls passed. No inference about new sites or measured lamps follows.
