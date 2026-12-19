# Rounding amplified the pooled drift increase

**The direction survived without rounding. The size depended on the material input.** We changed only the precision of the predicted frost entering the frozen neural material. The 164 training pairs, estimated states, reference cover gates, detail seed and registered sites stayed fixed. This is a follow-up to a known result. The [comparison rules](Packing.md) preceded the unrounded calculation.

## Change with the higher interaction weight

Each value is the root mean square change across schedules of the signed wet-first minus dry-first response. Normal drift is a vector distance, not an angle. Divide the difference by the lower-weight value within each row to get the relative increase.

| Material channel | Frost input | Lower weight | Higher weight | Difference | Relative increase |
|---|---|---:|---:|---:|---:|
| Roughness | Eight bits | 0.000660494 | 0.000769804 | 0.000109310 | 16.55% |
| Roughness | Continuous | 0.000332406 | 0.000342775 | 0.000010369 | 3.12% |
| Normal | Eight bits | 0.000101932 | 0.000120338 | 0.000018405 | 18.06% |
| Normal | Continuous | 0.000055255 | 0.000057101 | 0.000001846 | 3.34% |

The absolute increase was 10.54 times as large for roughness and 9.97 times as large for normals with byte rounding. Those ratios compare differences between weights. They do not describe the total drift. The scaled control fell between the two weights on both channels at both precisions. The coarse solver had zero packed drift and continuous drift below 2e−17.

## Why the two changes cannot simply be added

At each site write the packed signed change as the continuous change plus a residual. Its mean square equals the two mean squares plus twice their mean inner product. The [complete report](packing.txt) shows that the cross term for roughness is negative at the lower weight and positive at the higher one. Treating rounding as independent noise would discard that term.

Run `python -B penalties/packing.py` from the repository root. The [calculation](packing.py) checked the original byte inputs and drift values, recomputed the RMS with a separate loop and verified the identity on the byte grid. It leaves the original accuracy result and failed joint decision unchanged. This comparison measures schedule sensitivity on a synthetic material. It does not establish greater accuracy, perceptibility or an optimal storage format.
