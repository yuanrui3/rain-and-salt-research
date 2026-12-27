# A frost difference returned after nine matching readings

Two synthetic ice cells gave the same frost code on steps 18 through 26. At step 27 their codes differed again, **163 versus 162**, although the rime gap shrank at every update. With half-hour steps this last disagreement came 13½ hours into a shared freeze. No new action or weather change occurred.

## A control independent of floating arithmetic

Start one cell with signed heat −2⁻⁵⁰ and rime 3/16 and the other at +2⁻⁵⁰ with no rime. Both coverage and frost codes are initially zero. For 48 steps subtract half a unit of heat per step and move rime one quarter of the remaining distance to 3/4. Both cells stay frozen after step one. At step n the rime from initial value x is

    3/4 + (x − 3/4)(3/4)ⁿ.

Coverage always agrees between cells. Once the thickness gate saturates, the value before frost rounding is 255 × (17/20) times rime. It rises toward 162.5625 in both cells. The two values cross 162.5 on different steps.

| Step | Higher start, before rounding | Lower start, before rounding | Codes |
|---|---:|---:|---|
| 26 | 162.493686 | 162.470748 | 162 and 162 |
| 27 | 162.510890 | 162.493686 | 163 and 162 |
| 28 | 162.523792 | 162.510890 | 163 and 163 |

At step 28 the lower value already exceeds 162.5 and the common limit is below 163.5. Monotonicity therefore guarantees agreement thereafter under this continued forcing. The following row gives the coverage and frost mismatch steps, then first, last and returning frost differences.

```
control () (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 15, 17, 27) (1, 27, (15, 17, 27))
```

## Returning to the shortcut

We applied the [same continuation](LiquidReturnPlan.md) to all 264 [near-zero probes](LiquidZero.md). The original geometric shortcut ran only before the continuation. On the recorded platform all seven cases with a lost rime increment produced later frost discrepancies. The iterated binary64 and exact rational references agreed at every step on both bytes.

| Step | 0 | 1 | 2 | 4 | 8 | 16 | 32 | 48 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| Coverage differences against either reference | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 |
| Frost differences against either reference | 0 | 7 | 7 | 7 | 7 | 0 | 0 | 0 |

Five probes differed at steps 1–13, 15, 17 and 27. Two differed at steps 1–12, 15 and 27. The remaining 257 never differed. All rime gaps followed contraction by 3/4 within 10⁻¹³. Reading only the listed checkpoints would miss every reappearance. A [conservative phase check](LiquidGuard.md) eliminated the discrepancies at the cost of extra iterations.

The [replay](liquid_return.py) uses the original packing function for binary64 trajectories. A [second calculation](test_liquid_return.py) evaluates closed forms and rounds by integer remainders. Run `python -B inheritance/test_liquid_return.py`. Floating decisions at the initial boundary can depend on the numerical library. The exact control illustrates a mechanism. Neither experiment establishes visible image changes or measures a natural freeze.
