# A strict positive test admitted 16 exact ties

The [liquid shortcut](LiquidProduct.md) relies on a positive endpoint. Evaluating the geometric formula with ordinary floating arithmetic can change the decision close to zero. Among 88 invented starts with a mathematically zero final heat, 16 passed the strict positive test on the recorded run. Seven starts immediately below their exact tie also passed. Those seven lost a final rime increment. During a [later freeze](LiquidReturn.md) the frost code difference disappeared and returned even as the rime error shrank.

We solved backward from zero with exact fractions, then tested the two adjacent binary64 starts around each solution. The [design](LiquidZeroPlan.md) uses a constant negative forcing. The final step alone decides whether ice forms. If it does, even a tiny negative heat receives a finite increment because the discrete solver uses the entire last step for rime. The new ice is too thin to produce a nonzero coverage or frost byte here.

Rows give trial count, geometric admissions, then four counts against exact arithmetic and again against iterated binary64. Each group reports false admissions, missed admissions, differing rime and differing byte pairs.

```
below 88 7 7 0 7 0 7 0 7 0
tie 88 16 16 0 0 0 16 0 0 0
above 88 46 0 42 0 0 0 42 0 0
```

A missed admission falls back to iteration. It costs work but preserves that reference. The [diagnostic](liquid_zero.py) leaves the original rule unchanged. Last-bit decisions can depend on math libraries and hardware. These are boundary probes, not rates on natural weather or a bound on later rime error.

Run `python -B inheritance/test_liquid_zero.py`. The [test](test_liquid_zero.py) reconstructs the final residue independently, verifies that both bytes vanish and checks the archived arithmetic. It prints current platform counts without requiring identical last-bit decisions.
