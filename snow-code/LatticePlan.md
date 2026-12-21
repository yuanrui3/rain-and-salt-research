# Can a different half-precision table meet the same error bound?

The [previous experiment](Results.md) found that a common curve for all specimens cannot fit the 700 nm readings at 1% even in real arithmetic. A separate curve for each specimen can. Storing our chosen coefficients in binary16 left S3 with a maximum error of 1.021229%. We now ask whether **any** table in that same format works. This is a retrospective diagnostic motivated by the failure. It cannot change the earlier result.

Use exactly the original nine complete red rows, three per specimen, in specimen order and ascending viewing zenith. Keep all seven sampled directions. Keep the same 1% relative bound, inclusive. Allow any finite nonnegative binary16 baseline and gain per row. Use one nondecreasing curve of binary16 values per specimen, endpoints fixed at zero and one. Allow subnormals. Use exact arithmetic after decoding. The payload remains 22 bytes per specimen. No changes to interpolation, curve count or coefficient precision are permitted.

## Controls and decisions

Reproduce the earlier [source replay](validate_source.py) and compare its output to the frozen archive. Check each specimen with its original rounded table. For every specimen search all curves and gains with those rounded baselines fixed. If necessary, continue over every other baseline tuple in ascending lexicographic order. These candidates are restricted by each first observation and by nondecreasing output. Exclude the initial tuple from the continuation. A failed fixed-baseline search leaves the full search open. A successful one proves existence for both.

Report the original rounded error, fixed-baseline decision, overall decision, tuples attempted, iterations and maximum relative error of the first passing table if one exists. Give counts per specimen. Do not optimize the passing error or interpret search order as a quality metric. A negative global decision needs exhaustion. Limit each specimen to 100,000 iterations across all tuples, counting a rejected tuple at least once. If the limit prevents a decision report inconclusive. Reuse the same decision for a passing original table if the search is inconclusive and note the distinction.

## A finite monotone search

Fix all baselines. Start every gain at zero. At an iteration find the greatest admissible shared curve given only the **upper** reading bounds at the current gains. At an interior column take the largest binary16 value at most one and no larger than any (upper − baseline)/gain for positive gains. A zero gain only constrains the baseline. Fix both endpoints. Take suffix minima to enforce order. Reject if a baseline alone violates an upper bound or the final value of one is impossible.

Now use that curve to find each row's smallest gain meeting every **lower** bound. Round upward on the finite gain grid and never decrease a gain. A positive shortfall at a zero curve value, or an unavailable gain, rules out the tuple. If nothing changes, the current table satisfies both sides. Otherwise repeat.

For any feasible solution at these baselines, the current gains are lower bounds on its gains. Thus its curve is no greater than the one just constructed. Even with this largest curve each gain must reach the new lower bound. This preserves the invariant. A strict gain increase advances on a finite grid, so the uncapped decision terminates. Checking every baseline tuple covers the full representation. This argument uses nonnegative gains and curve values and exact products. It does not apply unchanged to signed factors or rounded shader arithmetic.

## Verification

Compare decisions against exhaustive enumeration on small invented grids, including zero gain, endpoint constraints, ties and budget exhaustion. Check the full coefficient grid against the integer decoder. For every measured success serialize the proposed table as little-endian half floats and independently decode the bytes, check order and recompute the maximum relative error against all 21 readings. Archive only derived decisions, errors and effort. No original scans or fitted tables. This tests storage feasibility at the sampled angles only.

## A boundary example

Repeat the invented row (x, 1, 1, 1, 1, 1, 2) three times. To stay within 1%, the baseline has to be at least 0.99x and at most 1.01. The largest binary16 number no greater than 1.01 is 517/512 = 1.009765625. For x = 1.0200 the real interval starts at 1.0098 and contains no such number. Even searching all possible curves cannot close the gap. Yet a real baseline of 1.01, a gain of 0.99 and a curve that rises from zero to one only at the end work.

For x = 1.0190 and 1.0195, a baseline of 517/512 and a gain of 507/512 on that same step curve work in binary16. The [end-to-end test](test_lattice_study.py) checks all three cases. In the two feasible cases the earlier rounding rule fails for this invented input. Only the first requires changing the rounded baseline. These are constructed boundary cases, with no frequency interpretation.

## Independent check from above

Repeat the same baseline order with a [second implementation](lattice_dual.py) and a separate 100,000-iteration verification allowance per specimen. Start at the largest gain. Enforce the lower bounds with the smallest possible curve by rounding upward and taking prefix maxima. The curve cannot exceed any feasible curve since the gains bound all feasible gains from above. Use this curve and the upper observations to decrease the gains, rounding down. Keep both endpoints fixed and reject violated constraints that no decrease can repair. A stable feasible table proves existence. Exhaustion rules it out only if all baselines were checked.

Report the second decisions and effort separately. When both searches finish, require the same decisions and number of tuples to the first success or exhaustion. An unresolved reverse check leaves the primary result unconfirmed by that check. An unresolved primary decision stays unresolved except for a passing original table. Do not use a reverse search to select payloads. Treat disagreement as a validation failure.
