# Is balance inside each fitted fold sufficient?

The [global balance bounds](BalancedSweep.md) are known. Keep the same 164 inspected pairs, the four existing folds, order definitions, losses, controls and rounding. Assign the same order to both competing methods on each pair. Require exactly 41 uses of each order globally and counts differing by at most one within each fold. Enumerate every joint count allocation satisfying these rules. Each order in a fold gets either floor(n/4) or ceil(n/4) pairs. Never change a fold or refit.

For each of the twelve original comparisons calculate tight minima and maxima over the new set. Also count how many joint count allocations individually permit both signs beyond the original tolerances. Report ties and inconclusive cases. Compare the widths with global balance alone and retain any negative results. No joint assignment optimization across comparisons.

Require independent exact dual certificates for each fixed fold quota, a second enumeration of all compatible quota matrices, exhaustive tests on small invented costs, and agreement with the archived per-arm metrics and global extrema. Use the same rounding intervals and sign thresholds as before. Treat the results as deterministic sensitivity to measurement assignment on inspected pairs, without claims about probabilities or new data.
