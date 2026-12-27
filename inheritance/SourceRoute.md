# Did the replay check the intended storms?

**Yes.** We matched all 328 selected histories back to their full training rows. A separate scalar calculation reproduced the batched two-second updates at 2,624 checkpoints. This [retrospective audit](SourceRoutePlan.md) expands the original [twenty-branch check](Plan.md). The storm selection, numerical settings and reported repair scores are unchanged.

## Before and after filtering

The generator returns both weather orders for each of 512 pairs. The timing study keeps only five common-block durations. A branch number after filtering can point to a different storm in the original batch. For example, filtered branch 2 came from source branch 12.

We enumerated eligible pairs directly in generator order. For each saved row we checked the initial state and all eleven fields in the first four events. The table gives the first and last retained pair per duration as zero-based branch numbers. Each pair occupies two consecutive rows.

| Minutes | Filtered branches | Source branches |
|---|---|---|
| 24 | 2, 3, 314, 315 | 12, 13, 976, 977 |
| 32 | 0, 1, 322, 323 | 0, 1, 1008, 1009 |
| 40 | 4, 5, 316, 317 | 14, 15, 982, 983 |
| 48 | 10, 11, 320, 321 | 36, 37, 992, 993 |
| 56 | 8, 9, 326, 327 | 20, 21, 1022, 1023 |

## Recomputing every branch

The [check](source_route.py) compares the forcing, site argument and starting state entering each scalar call with the expected source and handoff. It then checks both returned components against the batch. With fine steps throughout (FF), we checked the three earlier event endpoints and the unsplit end. With the coarse prefix (CF), we checked the two fine segments of each of the early and late schedules, starting from the stored coarse boundary.

| Path | Checked state returns | Largest absolute component difference on this run |
|---|---:|---:|
| FF | 1,312 | 2.27 × 10⁻¹³ |
| CF | 1,312 | 8.15 × 10⁻¹⁴ |

Each component was compared separately to the absolute tolerance of 10⁻¹⁰ in its own units. The maxima summarize numerical discrepancies in the stored coordinates. They are not physical distances and may vary with floating-point implementation.

## Why keep the source map?

Using unfiltered weather at filtered positions failed both the structural check and the source comparison. Exchanging the first and last weather pairs of the same 24-minute duration while leaving initial states in place passed the structural check. The source comparison rejected it. The structural check takes no probe indices. Exchanging two probe positions preserved their number and uniqueness but failed the independent order check.

These were deliberate changes to copies. No changed input was scored. The check supplies no independent truth for the coarse starting boundary or the physical model. It tests whether the intended histories reached the scalar solver and whether that solver reproduced the fine calculations.
