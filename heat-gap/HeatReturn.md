# When does the hidden difference reach ice thickness?

At the end of the [warming check](HeatAlignment.md) the two discrete schedules have saved heat pairs (0, 2/3) and (0, 8/9). Both thickness differences are zero. Apply the same cooling to each pair. The contrast from the second save eventually exceeds the contrast from the first.

| Common continuation | Difference positive after | Plateau begins at | Plateau height |
|---|---:|---:|---:|
| Exact continuous cooling | log(5/3) | log(17/9) | log(17/15) ≈ 0.12516 |
| One implicit cooling step | 2/3 | 8/9 | 2/9 ≈ 0.22222 |

Times are in units of T and thicknesses in units of S from the preceding test. At the first threshold the difference is still zero. The plateau includes its starting time.

With initial heats (0,w), the colder branch has thickness u after duration u. The warmer branch begins accumulating thickness after a delay d. With continuous cooling it reaches zero heat at d = log(1+w). For a single implicit endpoint it has positive thickness exactly when u exceeds w, so d = w. Its thickness in either case is max(0,u−d), giving a contrast of min(u,d). Subtracting the curves for delays a and b with a < b gives min(max(u−a,0),b−a).

At three quarters of a time unit, continuous cooling already shows the full difference log(17/15). A single implicit step shows 1/12. Each implicit duration here starts again at the save. Joining those endpoints as if they came from sequential updates would change the comparison.

The [code](heat_return.py) compares both constructed starts and the states produced by the earlier events against the formulas. It checks 201 grid points and the [nine specified readings](heat-return.txt), including boundaries. The [plan](HeatReturnPlan.md) uses a continuation chosen to expose the known difference. This is a constructed example, with no estimate of how often such an error occurs.
