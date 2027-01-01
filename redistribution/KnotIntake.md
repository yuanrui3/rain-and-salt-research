# A rising storm can cross the intake limit inside an hour

[Four station paths](KnotWindow.md) give two successful sides around a failed correction in a simplified **hourly** store. A different, equally explicit instantaneous rate limit makes **all four paths fail**. The hourly result pools intake capacity across time, allowing a late burst to use an earlier dry interval’s allowance. These are analytical assumptions, not field measurements.

## What changed

Rain rate rises linearly from a to c mm/h in the last hour with a < 10 < c. The hourly calculation sheds max(0, (a+c)/2 − 10) mm. The second calculation applies the 10 mm/h limit continuously and immediately sheds any excess. Its triangle starts at fraction (10−a)/(c−a) and has area (c−10)²/[2(c−a)]. Earlier hourly rates stay below ten. Stock plus total rain never reaches capacity. If runoff is at most 5 mm, the stock at the end is at least 54r³ > 50 for both specified retentions, because at least 11 mm entered and no parcel decayed for more than three hours. Thus the runoff test suffices here.

| Correction | Last ramp in mm/h | Hourly runoff in mm | Instantaneous-limit runoff in mm |
| --- | --- | --- | --- |
| −8/7 | 0 to 28 | 4 | 81/14 |
| −8/15 | 0 to 30 | 5 | 20/3 |
| 0 | 0 to 32 | 6 | 121/16 |
| 8/7 | 2 to 28 | 5 | 81/13 |

Even exactly integrated rainfall can give the wrong answer for a particular intake rule. The hourly arithmetic lets later rain use capacity from earlier dry minutes. A true surface reservoir would need its own state and a forward drainage rule.

## The sign of the correction matters

For x = |b| between 0 and 2, c = 256/(8+x). On the negative side a = 0. On the nonnegative side a = 16x/(8+x). The instantaneous excess above the 5 mm runoff test has the following numerator and positive denominator.

| Side | Numerator | Denominator |
| --- | --- | --- |
| Negative | 10496 − 6080x + 100x² | 512(8+x) |
| Nonnegative | 10496 − 4800x + 260x² | 2(256−16x)(8+x) |

Both numerators decrease strictly on the domain. The first changes sign between 1.77 and 1.78. Only the negative side succeeds, from −2 through the negative of that root. At −2, rates (0,3.2,0,25.6) are exact integer micrometres per hour after scaling by 1000. Their total is 16 mm and 1521/320 mm runs off. The second numerator stays at least 1936, its denominator at most 4480, so the entire nonnegative side fails by at least 121/280 mm. This removes the disconnected success set for this particular family.

## When does a shorter step suffice?

For n equal subdivisions of the final hour, averaging the rate before capping can only understate runoff. Only the subinterval containing the crossing matters. If the crossing is fraction f of the way through that piece, the missed triangle is

    (c−a) min(f,1−f)² / (2n²) ≤ (c−a)/(8n²).

For a crossing on a boundary take the error as zero. The missed area is the smaller of the above-limit and below-limit triangles in the crossing piece. This gives a local test for any linear ramp. The positive side of this specific family has c−a ≤ 32, so four or more pieces miss at most 1/4 mm, smaller than the failure margin.

Three pieces also suffice here. The signed excess over the last two thirds alone is 2(a+2c−30)/9, minimized at x = 2 because (16x+512)/(8+x) decreases. The result 244/45 mm exceeds 5 even without the positive-part correction. At b = 2 the two half-hour depths are 4.4 and 10 mm. Applying 5 mm of capacity to each gives exactly 5 mm runoff and an erroneous pass. A single hourly cap gives 4.4 mm. No uniform positive tolerance certifies all **continuous** corrections near the negative root.

[Scalar arithmetic](knot_intake_hand.py) checked the [specified thresholds](KnotIntakePlan.md). No station record, renderer or physical simulator was run in this calculation. It supports a sensitivity check and supplies no evidence for replacing a specific soil model.

[Feasibility with a rate limit](IntakeCone.md) gives a convex formulation for affine rates.
