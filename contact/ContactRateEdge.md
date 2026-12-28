# The same return can force opposite conclusions

[Follow-up after the grid](ContactRateEdgePlan.md) · [Exact checks](test_contact_rate_edge.py) · [All records](ContactRate.md)

The signed reading is 80 µm at seconds 2, 3, 4 and 9 and zero otherwise. Calibration drifts by at most 1 µm/s with no reset. Physical changes are bounded by K µm/s starting with the transition from second 4 to 5. The last 80 µm reading forces resolution at second 9, since offset and residual together cannot exceed 20 µm.

| Per-channel residual allowance | Inconsistent | Only one possible outcome | Both possible |
| --- | --- | --- | --- |
| 10 µm | K < 40 | Censored for 40 ≤ K < 50 | K ≥ 50 |
| 0 µm | K < 79 | Last resolved at 9 for 79 ≤ K ≤ 80 | K > 80 |

## With 10 µm residual allowance

The offset cap is zero. True contrast must reach at least 60 at second 9 and at most 20 at second 10. Thus K must be at least 40. A quiet second 10 requires K at least 50. Both bounds are sharp. From second 4 onward take 60 at each high reading and 20 at every low reading to witness censoring. Replacing 20 with 10 gives a quiet ending. Earlier samples can equal their readings.

## With zero residual allowance

Write b for the offset. The 80-unit drop from second 4 to 5 requires K at least 79. Setting b to 1 at seconds 4 and 9 and zero elsewhere attains this limit with a quiet ending.

For K ≤ 80 the rise into second 9 forces b₉ ≥ b₈ and the fall forces b₉ ≥ b₁₀. Because b₁ = 0, we have b₈ ≥ −7 and b₉ ≤ 8. Consequently −8 ≤ b₁₀ ≤ 8. At seconds 11 and 12 the offset magnitude can reach at most 9 and 10 respectively. All three readings are zero and equality at 10 is quiet.

For any 0 < ε ≤ 1 set b₀ = 0, bᵢ = 1 − i for seconds 1 through 8, then bᵢ = 2 − i − ε. The true contrast equals the reading minus b. Its largest post-release change is 80 + ε and its final value is 10 + ε. Thus censoring becomes possible immediately above 80.

The independent check uses thousandths of a micrometre at each boundary and one step on either side. It multiplies edge lengths by 28 and subtracts one for each strict inequality. A simple cycle uses at most 27 edges, so a positive integer total stays positive. A zero cycle containing a strict inequality becomes negative. This tests strict feasibility without assigning a physical measurement tolerance to the solver.
