# An exact archive when an event halves the film

The [unit-slope transfer](RecoveryWindow.md) handles clipped integer additions. A wash can violate that form. On inputs 0 through 4, floor division by two gives (0,0,1,1,2). Its two increases have a plateau between them.

## Equally spaced jumps

Record the lowest output l and a sequence of w unit jumps at inputs t, t+p, …, t+(w−1)p. A jump at i means the increase from i−1 to i. Use p = 1 if there are fewer than two jumps and t = 0 for a constant. These conventions make the record unique. Evaluate by adding to l the number of listed inputs no greater than the starting value.

A clipped integer addition has spacing one. Floor halving has jumps at 2,4,6 and so on. To compose f followed by g, write L = g(l_f) and W = g(l_f + w_f) − L. If W is zero return a constant. Otherwise the first jump of g above l_f is at input u = t_g + (L − l_g)p_g. The first new jump is therefore at input t_f + (u − l_f − 1)p_f. Each further jump needs another p_g jumps of f, giving spacing p_f p_g before canonicalization. The product stays a power of two. This proves closure and associativity follows from uniqueness and ordinary function composition.

For cap 255, any nontrivial spacing is at most 254. The exponent of a power of two therefore fits in three bits. Three unsigned bytes for l, w and t plus this exponent give a 27-bit upper bound when the cap is known. This is a sufficient layout, without a claim of optimality or an engine implementation. A [separate counting argument](WashWidth.md) reduces the fixed-width record to three bytes.

Floor halving is exact for an even input in the chosen integer units. It loses half a unit for an odd input relative to real division. Multiple washes can introduce rounding even if the original input was even. Never infer exact agreement with a continuous simulator from closure of the integer algebra.

Run `python contact/test_wash_transfer.py` to check reachable functions and all ordered compositions on small chains.

The [synthetic replay](WashTransferResults.md) failed the full depth check. The [diagnostic](WashTransferFailure.md) explains why the stamp contrast missed the discrepancy.
